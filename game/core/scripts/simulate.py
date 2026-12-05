#!/usr/bin/env python3
"""Play seeded runs through the same command interface as the Ren'Py screens."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from salary.content import load_content
from salary.engine import Engine
from salary.model import State
from scripts.simulation_actions import action_features, choices_for, decision_for
from scripts.simulation_data import EXPERIENCE_DIR, Episode, ExperienceStore, holdout_seeds, rules_fingerprint
from scripts.simulation_history import BANGKOK, DIFFICULTIES, save_metadata
from scripts.simulation_learning import TrainingUnavailable, load_model, train_model
from scripts.simulation_plots import PLOT_LOCK, milestone_statistics, save_chart
from scripts.simulation_report import combine_stats, episode_stats, performance_summary, render_report, save_report
from scripts.simulation_summary import save_visuals, summary_from_output

STRATEGIES = ("random", "conservative", "aggressive", "deck_thinning", "money_saving")
REWARD_VALUE = {"DESTROY_CARD": 1.6, "GAIN_MONEY": 1.4, "DOUBLE_POWER": 0.8, "DRAW_CARDS": 0.6}


@dataclass(frozen=True)
class Progress:
    stage: str
    completed: int = 0
    total: int = 0
    wins: int = 0
    difficulty: str = ""
    strategy: str = ""
    remaining_money: int | None = None
    game_won: bool | None = None


@dataclass(frozen=True)
class RunResult:
    summary: str
    log_path: Path
    charts: dict[str, Path]


def risk(game, cid):
    power = game._raw_power(cid)
    if game.has_effect(cid, "STOP_FREE_DRAW") and game.free_draw_remaining:
        return -5
    if game.has_effect(cid, "NULLIFY_HIGHEST_POWER"):
        return min(power, -3)
    if game.has_effect(cid, "LOSE_MONEY"):
        return min(power, -2)
    return power


class Strategy:
    def __init__(self, name, seed, *, episode=None, model=None, exploration=0.0):
        self.name = "deck_thinning" if name == "learned" else name
        self.random = Random(seed)
        self.exploration_random = Random(seed ^ 0x5A1A7)
        self.episode = episode
        self.model = model
        self.exploration = exploration
        self.cancelled_effects = set()
        self.default_selection = "fallback" if name == "learned" else "heuristic"

    def choices(self, game):
        return [
            action for action in choices_for(game)
            if action[0] != "activate_effect" or action[1] not in self.cancelled_effects
        ]

    def pick(self, cards, score, maximize=False):
        if self.name == "random":
            return self.random.choice(cards)
        return (max if maximize else min)(cards, key=score)

    def command(self, game, command, *args, frame=None, selection=None):
        action = (command, *args)
        phase_before, money_before = game.run.current_state, game.run.current_money
        options = set()
        cancelled = game.battle.pending_effect.source_id if command == "cancel_target_selection" else None
        if self.episode is not None and frame is None:
            choices = self.choices(game)
            options = {choice[0] for choice in choices}
            if action in choices:
                if len(choices) > 1:
                    frame = decision_for(game, choices)
            elif choices:
                state, alternatives = decision_for(game, choices)
                alternatives.append((action, {**action_features(game, action), "heuristic_only": 1}))
                frame = state, alternatives

        result = game.dispatch(command, *args)
        if not result.success:
            raise RuntimeError((command, args, result.error_code))
        if cancelled:
            self.cancelled_effects.add(cancelled)
        elif command in {"select_encounter", "select_crisis", "draw_free_card", "draw_paid_card",
                         "draw_effect_card", "confirm_effect", "confirm_sort_order"}:
            self.cancelled_effects.clear()
        if self.episode is not None:
            if frame is not None:
                state, alternatives = frame
                options = {choice[0] for choice, features in alternatives if not features.get("heuristic_only")}
                self.episode.add_decision(
                    state, alternatives, action, selection or self.default_selection, game, result, money_before,
                )
            self.episode.record_command(command, options, phase_before, game)
        return result

    def step(self, game):
        if self.model is not None or self.exploration:
            choices = self.choices(game)
            if len(choices) > 1:
                if self.exploration and self.exploration_random.random() < self.exploration:
                    self.command(game, *self.exploration_random.choice(choices), selection="explore")
                    return
                if self.model is not None:
                    frame = decision_for(game, choices)
                    action = self.model.choose(*frame)
                    if action:
                        self.command(game, *action, frame=frame, selection="learned")
                        return
        self.act(game)

    def ordinary_choice(self, game, cid):
        card = game.definition(cid)
        reward = sum(REWARD_VALUE.get(effect.id, 0) for effect in card.effects)
        weight = 1.6 if self.name == "deck_thinning" else 1
        return game.encounter_difficulty(cid) - card.free_draw * .6 - weight * (card.base_power * .5 + reward)

    def crisis_choice(self, game, cid):
        difficulty, free, rule = game.crisis_preview(cid)
        if rule and rule.id == "STRESS_SCALING":
            return -100
        if rule and rule.id == "POWER_PER_ACTIVE_CARD":
            free *= 2
        if rule and rule.id == "HALF_CARDS_COUNT":
            free *= .7
        return difficulty - free * 1.1

    def act(self, game):
        phase, battle = game.run.current_state, game.battle
        command = lambda name, *args: self.command(game, name, *args)
        if phase == State.OPENING_CINEMATIC:
            command("begin")
        elif phase == State.ENCOUNTER_SELECTION:
            cid = self.pick(game.run.encounter_offer, lambda c: self.ordinary_choice(game, c))
            command("select_encounter", cid)
        elif phase == State.CRISIS_SELECTION:
            cid = self.pick(game.run.available_crises, lambda c: self.crisis_choice(game, c))
            command("select_crisis", cid)
        elif phase == State.WEEK_TRANSITION:
            command("continue_week")
        elif phase == State.ENCOUNTER_CLEANUP:
            command("continue_result")
        elif phase == State.CARD_REMOVAL_SELECTION:
            eligible = [
                cid for cid in game.live_cards
                if cid not in battle.removal_selection and game.removal_cost(cid) <= game.removal_remaining
            ]
            trim = self.name == "deck_thinning"
            eligible = [cid for cid in eligible if risk(game, cid) < 0 or (trim and game._raw_power(cid) == 0 and not game.active_effect(cid))]
            while eligible:
                chosen = self.pick(eligible, lambda cid: risk(game, cid) / game.removal_cost(cid))
                command("select_removal_card", chosen)
                eligible = [cid for cid in eligible if cid != chosen and game.removal_cost(cid) <= game.removal_remaining]
            command("confirm_removal")
        elif phase == State.EFFECT_RESOLUTION:
            command("draw_effect_card")
        elif phase == State.EFFECT_TARGET_SELECTION:
            pending = battle.pending_effect
            if pending.selected:
                command("confirm_effect")
                return
            effect = pending.effect.id

            def score(cid):
                if effect == "COPY_EFFECT":
                    copied = game.active_effect(cid)
                    return -REWARD_VALUE.get(copied.id, 0)
                if effect == "DOUBLE_POWER":
                    return -game._raw_power(cid)
                return risk(game, cid)

            cid = self.pick(battle.pending_targets, score)
            if self.name != "random" and effect in ("DESTROY_CARD", "EXCHANGE_CARD", "MOVE_TO_BOTTOM", "DOUBLE_POWER"):
                undesirable = score(cid) >= 0
                if undesirable:
                    command("finish_effect" if pending.committed else "cancel_target_selection")
                    return
            command("select_target", cid)
            command("confirm_effect")
        elif phase == State.CARD_SORTING:
            pending = battle.pending_effect
            if not pending.sort_order and not pending.sort_discard:
                worst = min(pending.sort_cards, key=lambda cid: risk(game, cid))
                if risk(game, worst) < 0:
                    command("set_sort_discard", worst)
            remaining = [cid for cid in pending.sort_cards if cid != pending.sort_discard and cid not in pending.sort_order]
            for cid in sorted(remaining, key=game._raw_power, reverse=True):
                command("sort_next", cid)
            command("confirm_sort_order")
        elif phase in (State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION):
            if battle.resolution_input == "half_count":
                _, eligible, slots = game.half_count()
                remaining = [cid for cid in eligible if cid not in battle.counted_choices]
                slots_left = slots - len(battle.counted_choices)
                for cid in sorted(remaining, key=game.effective_card_power, reverse=True)[:slots_left]:
                    command("toggle_counted_card", cid)
                command("confirm_counted_cards")
            else:
                command("resolve_choice", battle.pending_targets[0])
        elif phase == State.PLAYER_ACTION:
            self.player_action(game)
        else:
            raise RuntimeError(f"Unhandled simulation state: {phase}")

    def player_action(self, game):
        if game.first_free_draw_required:
            self.command(game, "draw_free_card")
            return
        battle = game.battle
        gap = battle.effective_difficulty - game.current_power
        command = lambda name, *args: self.command(game, name, *args)
        effects = [cid for cid in game.live_cards if cid not in self.cancelled_effects and game.can_activate(cid)]
        if self.name == "random":
            options = [("activate_effect", cid) for cid in effects]
            if game.can_draw_free:
                options.extend([("draw_free_card",)] * 4)
            if game.can_draw_paid and gap > 0:
                options.append(("draw_paid_card",))
            options.extend([("end_encounter",)] * (3 if gap <= 0 else 1))
            command(*self.random.choice(options))
            return

        # Hold effects that improve the field until there are useful targets.
        for cid in effects:
            effect = game.active_effect(cid)
            if effect.id == "GAIN_MONEY" and game.run.current_money >= game.run.maximum_money:
                continue
            if effect.id in ("DRAW_CARDS", "SORT_TOP_CARDS") and gap <= 0 and self.name != "aggressive":
                continue
            targets = game._targets_for(effect, cid)
            if effect.id in ("DESTROY_CARD", "EXCHANGE_CARD", "MOVE_TO_BOTTOM"):
                if not any(risk(game, target) < 0 for target in targets):
                    continue
            if effect.id == "DOUBLE_POWER" and not any(game._raw_power(target) > 0 for target in targets):
                continue
            if effect.id == "COPY_EFFECT" and all(game.active_effect(target).id == "GAIN_MONEY" for target in targets):
                if game.run.current_money >= game.run.maximum_money:
                    continue
            command("activate_effect", cid)
            if game.battle.pending_effect and game.run.current_state == State.EFFECT_TARGET_SELECTION:
                # A copied targeting step can stop without changing the field.
                self.act(game)
            if not game.battle.pending_effect and cid not in game.battle.used_effects:
                continue
            return

        early = len(game.owned_cards) < 22
        if game.can_draw_free and (gap > 0 or self.name == "aggressive" or (early and not game.in_crisis)):
            command("draw_free_card")
            return
        if game.can_draw_paid and gap > 0:
            limit = {"conservative": 2, "aggressive": 6, "deck_thinning": 1, "money_saving": 0}[self.name]
            can_afford_loss = gap * game.config["money_per_point"] + game.passive_penalty <= game.run.current_money
            if game.in_crisis or (not can_afford_loss and game.run.current_money > game.paid_draw_cost):
                limit = 24
            if battle.paid_draw_count < limit:
                command("draw_paid_card")
                return
        command("end_encounter")


def play(seed, difficulty, strategy, content, *, store=None, model=None, exploration=0.0, activity=None, batch_id=""):
    game = Engine(seed, difficulty, content)
    episode = Episode(strategy, model.id if model else "heuristic", batch_id) if store is not None else None
    driver = Strategy(strategy, seed, episode=episode, model=model, exploration=exploration)
    status = "aborted"
    try:
        for _ in range(1800):
            if game.run.is_victory or game.run.is_game_over:
                break
            driver.step(game)
        if not (game.run.is_victory or game.run.is_game_over):
            raise RuntimeError(f"Simulation did not terminate: {difficulty}/{strategy}/{seed}")
        game.validate()
        status = "complete"
    finally:
        if store is not None:
            stats = episode_stats(game, episode)
            store.append(episode, game, status, stats)
            if activity is not None:
                combine_stats(activity, stats)
    return game


def simulate_batch(args, content, store, model, batch_id, notify):
    output = {"results": {}}
    strategies = args.strategies
    evaluation_seeds = holdout_seeds(args.seed, args.runs) if args.evaluate else []
    levels = tuple(dict.fromkeys(args.difficulty or content[1]))
    total = len(levels) * args.runs * (len(strategies) if args.evaluate else 1)
    completed = wins = 0
    notify(Progress("simulation", total=total))
    for level in levels:
        by_strategy = {name: [] for name in strategies}
        activity = {name: defaultdict(Counter) for name in strategies}
        if args.evaluate:
            jobs = ((seed, name) for seed in evaluation_seeds for name in strategies)
        else:
            jobs = ((args.seed + index, strategies[index % len(strategies)]) for index in range(args.runs))
        for seed, name in jobs:
            exploration = args.exploration
            if exploration is None:
                exploration = 0.08 if name == "learned" and not args.evaluate else 0.0
            game = play(
                seed, level, name, content, store=store, exploration=exploration,
                model=model if name == "learned" else None, activity=activity[name], batch_id=batch_id,
            )
            by_strategy[name].append(game)
            completed += 1
            wins += game.run.is_victory
            notify(Progress("simulation", completed, total, wins, level, name,
                            game.run.current_money, game.run.is_victory))
        total_activity = defaultdict(Counter)
        for counts in activity.values():
            combine_stats(total_activity, counts)
        games = [game for samples in by_strategy.values() for game in samples]
        level_result = {
            "overall": performance_summary(games, total_activity),
            "strategies": {
                name: performance_summary(samples, activity[name]) for name, samples in by_strategy.items()
            },
        }
        if args.evaluate:
            learned, baseline = by_strategy["learned"], by_strategy[args.baseline]
            pairs = [(learner.run.is_victory, reference.run.is_victory)
                     for learner, reference in zip(learned, baseline, strict=True)]
            level_result["paired_wins"] = {
                "learned_only": pairs.count((True, False)),
                "baseline_only": pairs.count((False, True)),
                "both": pairs.count((True, True)),
                "neither": pairs.count((False, False)),
            }
        if args.plots:
            level_result["milestones"] = milestone_statistics(by_strategy, games[0].encounter_weeks)
        output["results"][level] = level_result
    if evaluation_seeds:
        output["holdout_seeds"] = evaluation_seeds
    return output


def parse_args(argv=None, *, desktop=False):
    parser = argparse.ArgumentParser(description=__doc__)
    if desktop:
        parser.add_argument("--headless", action="store_true", help="run without opening the desktop window")
    parser.add_argument("--runs", type=int, default=1000, help="runs per difficulty, or matched seeds per difficulty with --evaluate")
    parser.add_argument("--seed", type=int, default=20261201)
    parser.add_argument("--strategy", choices=(*STRATEGIES, "learned"), action="append")
    parser.add_argument("--difficulty", choices=DIFFICULTIES, action="append")
    parser.add_argument("--experience-dir", type=Path, default=EXPERIENCE_DIR)
    parser.add_argument("--plots", action=argparse.BooleanOptionalAction, default=desktop, help="save one PNG per difficulty")
    parser.add_argument("--exploration", type=float, help="probability of trying an available alternative")
    parser.add_argument("--iterations", type=int, default=4, help="number of Fitted Q Iteration fits")
    parser.add_argument("--baseline", choices=STRATEGIES, default="deck_thinning", help="strategy to compare with the model")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--train", action="store_true", help="train after appending this simulation batch")
    modes.add_argument("--train-only", action="store_true", help="train from existing history")
    modes.add_argument("--evaluate", action="store_true", help="compare learned and baseline on reserved seeds")
    args = parser.parse_args(argv)
    try:
        validate_args(args)
    except ValueError as error:
        parser.error(str(error))
    return parser, args


def validate_args(args):
    strategies = ("learned", args.baseline) if args.evaluate else tuple(dict.fromkeys(args.strategy or STRATEGIES))
    if args.runs < 1 or (not args.evaluate and not args.train_only and args.runs < len(strategies)):
        raise ValueError("--runs must include at least one run per selected strategy")
    if args.iterations < 1:
        raise ValueError("--iterations must be at least 1")
    if args.exploration is not None and not 0 <= args.exploration <= 1:
        raise ValueError("--exploration must be between 0 and 1")
    if args.evaluate and (args.strategy or args.exploration):
        raise ValueError("--evaluate uses --baseline and runs without exploration")
    args.strategies = strategies


def run_simulation(args, on_progress=None):
    def notify(progress):
        if on_progress is not None:
            on_progress(progress)

    notify(Progress("prepare"))
    started = datetime.now(BANGKOK)
    content = load_content()
    store = ExperienceStore(args.experience_dir, rules_fingerprint(content))
    mode = "evaluation" if args.evaluate else "train-only" if args.train_only else "simulation+train" if args.train else "simulation"
    batch_id = f"{started:%Y-%m-%d_%H-%M-%S-%f}_{mode}"
    result_dir = store.directory.resolve() / "runs" / started.strftime("%Y-%m-%d") / f"{started:%H-%M-%S-%f}_{mode}"
    try:
        model = load_model(store) if "learned" in args.strategies and not args.train_only else None
        if args.evaluate and model is None:
            raise ValueError("No model for the current rules. Collect experience and run --train first.")
        output = {} if args.train_only else simulate_batch(args, content, store, model, batch_id, notify)
        output.update(
            batch=batch_id, mode=mode, starting_seed=args.seed, experience_dir=store.directory.resolve(),
            rules=store.rules, model_used=model.id if model else None, started=started.isoformat(timespec="seconds"),
        )
        if args.train or args.train_only:
            notify(Progress("training"))
            try:
                trained = train_model(store, iterations=args.iterations, random_seed=args.seed)
            except TrainingUnavailable as error:
                output["training"] = {"status": "skipped", "reason": str(error)}
            else:
                output["training"] = {"status": "trained", "model": trained.id, **trained.metadata}

        charts = {}
        if args.plots:
            notify(Progress("charts"))
            with PLOT_LOCK:
                save_visuals(summary_from_output(output, content[2]), result_dir)
                for level, level_result in output.get("results", {}).items():
                    chart_path = result_dir / "plots" / f"{level}.png"
                    save_chart(chart_path, level, level_result.pop("milestones"), paired=args.evaluate,
                               ceiling=content[0]["maximum_money"])
                    level_result["chart"] = charts[level] = chart_path
    except ModuleNotFoundError as error:
        if error.name not in {"sklearn", "numpy", "joblib", "matplotlib"}:
            raise
        raise ValueError(
            "Install game/core/scripts/requirements.txt in the project .venv to train, use a model, or render charts."
        ) from error

    notify(Progress("report"))
    output["finished"] = datetime.now(BANGKOK).isoformat(timespec="seconds")
    path = save_report(output, content[2], result_dir / "summary.log")
    save_metadata(output, path)
    return RunResult(render_report(output, content[2], full=False), path, charts)


def print_result(result):
    print(result.summary, end="")
    print(f"\nไฟล์ log ฉบับเต็ม {result.log_path}", flush=True)


def run_console(parser, args):
    try:
        result = run_simulation(args)
    except ValueError as error:
        parser.error(str(error))
    print_result(result)


def main(argv=None):
    parser, args = parse_args(argv)
    run_console(parser, args)


if __name__ == "__main__":
    main()
