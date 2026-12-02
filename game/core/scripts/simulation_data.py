"""Append-only decision and episode history for the local simulator."""
from collections import Counter, defaultdict
from contextlib import contextmanager
import csv
from dataclasses import asdict
from hashlib import sha256
from itertools import groupby
import json
import os
from pathlib import Path
from uuid import uuid4

from salary.model import State

SCHEMA_VERSION = "1"
EXPERIENCE_DIR = Path(__file__).resolve().parents[3] / ".simulation"
DECISION_FIELDS = (
    "episode_id", "step", "state", "alternatives", "action", "selection",
    "next_step", "next_phase", "money_delta", "events",
)
EPISODE_FIELDS = (
    "episode_id", "schema", "rules", "seed", "difficulty", "strategy", "policy",
    "split", "status", "decisions", "won", "week", "weeks_completed",
    "crises_defeated", "money", "failure",
)

STAT_FIELDS = ("batch_id", "episode_id", "difficulty", "strategy", "metric", "item", "value")


def _json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def rules_fingerprint(content):
    config, profiles, cards = content
    definitions = [asdict(card) for card in cards.values()]
    digest = sha256(json.dumps((config, profiles, definitions), sort_keys=True).encode())
    core = Path(__file__).resolve().parents[1] / "salary"
    for filename in ("engine.py", "effects.py", "model.py"):
        digest.update((core / filename).read_bytes())
    return digest.hexdigest()[:20]


def seed_split(seed):
    # Keep all difficulties and replays of the same seed in the same split.
    digest = sha256(f"salary-simulation:{seed}".encode()).digest()
    return "holdout" if digest[0] < 51 else "train"


def holdout_seeds(start, count):
    seeds = []
    while len(seeds) < count:
        if seed_split(start) == "holdout":
            seeds.append(start)
        start += 1
    return seeds


class Episode:
    def __init__(self, strategy, policy, batch_id=""):
        self.id = uuid4().hex
        self.batch_id = batch_id
        self.strategy = strategy
        self.policy = policy
        self.decisions = []
        self.selections = Counter()
        self.activity = defaultdict(Counter)

    def record_command(self, command, options, phase_before, game):
        self.activity["commands_used"][command] += 1
        self.activity["commands_available"].update(options)
        phase = game.run.current_state
        if phase == phase_before:
            return
        if phase == State.ENCOUNTER_SELECTION:
            for cid in game.run.encounter_offer:
                card = game.definition(cid)
                self.activity["encounters_offered"][card.definition_id] += 1
                self.activity["effects_in_offers"].update(effect.id for effect in card.effects)
        elif phase == State.CRISIS_SELECTION:
            self.activity["crises_offered"].update(game.definition(cid).definition_id for cid in game.run.available_crises)

    def add_decision(self, state, alternatives, action, selection, game, result, money_before):
        self.selections[selection] += 1
        self.decisions.append({
            "episode_id": self.id,
            "step": len(self.decisions),
            "state": _json(state),
            "alternatives": _json(alternatives),
            "action": _json(action),
            "selection": selection,
            "next_phase": game.run.current_state.value,
            "money_delta": game.run.current_money - money_before,
            "events": _json([asdict(event) for event in result.game_events
                             if event.event_type != "STATE_CHANGED"]),
        })


class ExperienceStore:
    def __init__(self, directory, rules):
        self.directory = Path(directory)
        self.rules = rules
        self.decisions_path = self.directory / "decisions.csv"
        self.episodes_path = self.directory / "episodes.csv"
        self.stats_path = self.directory / "episode_stats.csv"

    @contextmanager
    def _locked(self):
        self.directory.mkdir(parents=True, exist_ok=True)
        with (self.directory / "history.lock").open("a+b") as lock:
            if os.name == "nt":
                from msvcrt import LK_LOCK, locking
                lock.seek(0)
                locking(lock.fileno(), LK_LOCK, 1)
            else:
                from fcntl import LOCK_EX, flock
                flock(lock.fileno(), LOCK_EX)
            yield

    @staticmethod
    def _append(path, fields, rows):
        # If a process was interrupted mid-row, retain it and put new rows on a fresh line.
        size = path.stat().st_size if path.exists() else 0
        trailing_newline = True
        if size:
            with path.open("rb") as previous:
                previous.seek(-1, os.SEEK_END)
                trailing_newline = previous.read(1) == b"\n"
        with path.open("a", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fields, lineterminator="\n")
            if not size:
                writer.writeheader()
            elif not trailing_newline:
                stream.write("\n")
            writer.writerows(rows)

    def append(self, episode, game, status, stats):
        run = game.run
        decisions = episode.decisions
        for index, row in enumerate(decisions):
            row["next_step"] = index + 1 if index + 1 < len(decisions) else ""
        metadata = {
            "episode_id": episode.id,
            "schema": SCHEMA_VERSION,
            "rules": self.rules,
            "seed": run.seed,
            "difficulty": run.difficulty_level,
            "strategy": episode.strategy,
            "policy": episode.policy,
            "split": seed_split(run.seed),
            "status": status,
            "decisions": len(decisions),
            "won": int(run.is_victory),
            "week": run.current_week,
            "weeks_completed": run.completed_weeks,
            "crises_defeated": run.crises_defeated,
            "money": run.current_money,
            "failure": run.failure_reason,
        }
        stats_rows = (
            dict(zip(STAT_FIELDS, (episode.batch_id, episode.id, run.difficulty_level,
                                   episode.strategy, metric, item, value), strict=True))
            for metric, counts in stats.items() for item, value in sorted(counts.items())
        )
        with self._locked():
            self._append(self.decisions_path, DECISION_FIELDS, decisions)
            self._append(self.stats_path, STAT_FIELDS, stats_rows)
            # The summary is written last so incomplete histories are ineligible for training.
            self._append(self.episodes_path, EPISODE_FIELDS, [metadata])

    @staticmethod
    def _rows(path, fields):
        if not path.exists():
            return
        with path.open("r", encoding="utf-8", errors="replace", newline="") as stream:
            header = next(csv.reader([stream.readline()]), [])
            if tuple(header) != fields:
                raise ValueError(f"Unexpected CSV header in {path}")
            for line in stream:
                # JSON payloads escape newline characters, so damaged lines cannot consume later records.
                try:
                    values = next(csv.reader([line], strict=True))
                except (csv.Error, StopIteration):
                    continue
                if len(values) == len(fields):
                    yield dict(zip(fields, values, strict=True))

    def training_episodes(self):
        with self._locked():
            summaries = {
                row["episode_id"]: row for row in self._rows(self.episodes_path, EPISODE_FIELDS)
                if row["schema"] == SCHEMA_VERSION and row["rules"] == self.rules
                and row["status"] == "complete" and row["split"] == "train"
                and seed_split(int(row["seed"])) == "train"
            }
            rows = self._rows(self.decisions_path, DECISION_FIELDS)
            for episode_id, group in groupby(rows, key=lambda row: row["episode_id"]):
                summary = summaries.get(episode_id)
                if not summary:
                    continue
                decisions = list(group)
                if not decisions or len(decisions) != int(summary["decisions"]):
                    continue
                if any(row["step"] != str(step) or row["next_step"] != (
                    str(step + 1) if step + 1 < len(decisions) else ""
                ) for step, row in enumerate(decisions)):
                    continue
                yield summary, decisions
