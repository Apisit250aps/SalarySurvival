"""Saved-run metadata and a reader for both current and earlier report layouts."""
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re

BANGKOK = timezone(timedelta(hours=7), "ICT")
DIFFICULTIES = ("easy", "normal", "hard", "expert")
MODE_LABELS = {
    "simulation": "จำลอง",
    "simulation+train": "จำลอง + train",
    "evaluation": "ประเมิน",
    "train-only": "train อย่างเดียว",
}
METADATA_FIELDS = ("started", "mode", "seed", "games", "wins", "difficulties")


@dataclass(frozen=True)
class SavedRun:
    started: datetime
    mode: str
    seed: str
    games: int | None
    wins: int | None
    difficulties: tuple[str, ...]
    log_path: Path | None
    charts: dict[str, Path]
    name: str

    @property
    def key(self):
        return str(self.log_path or next(iter(self.charts.values())).parent)


def save_metadata(output, log_path):
    results = output.get("results", {})
    values = {
        "started": output["started"],
        "mode": output["mode"],
        "seed": output["starting_seed"],
        "games": sum(level["overall"]["runs"] for level in results.values()),
        "wins": sum(level["overall"]["wins"] for level in results.values()),
        "difficulties": ",".join(results),
    }
    with log_path.with_name("run.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, METADATA_FIELDS)
        writer.writeheader()
        writer.writerow(values)


def _charts(directory):
    return {level: path for level in DIFFICULTIES if (path := directory / f"{level}.png").is_file()}


def _legacy_metadata(log_path):
    # Older summaries used prose headers; the first summary after each difficulty is its aggregate.
    text = log_path.read_text(encoding="utf-8", errors="replace")
    started = re.search(r"^เริ่ม (\S+)", text, flags=re.MULTILINE)
    mode = re.search(r"^โหมด (\S+) \| seed เริ่มต้น (-?\d+)", text, flags=re.MULTILINE)
    totals = re.search(r"^เล่นจบรวม ([\d,]+) เกม(?: \| ชนะ ([\d,]+))?", text, flags=re.MULTILINE)
    levels = re.split(r"^\[(Easy|Normal|Hard|Expert)\][ \t]*$", text, flags=re.MULTILINE)
    wins = []
    for body in levels[2::2]:
        result = re.search(r"^เล่น [\d,]+ เกม \| ชนะ ([\d,]+)", body, flags=re.MULTILINE)
        if result:
            wins.append(int(result[1].replace(",", "")))
    return {
        "started": started[1] if started else "",
        "mode": mode[1] if mode else "",
        "seed": mode[2] if mode else "",
        "games": totals[1] if totals else "",
        "wins": (totals[2] if totals and totals[2] else
                 str(sum(wins)) if len(wins) == len(levels[1::2]) and wins else ""),
        "difficulties": ",".join(level.lower() for level in levels[1::2]),
    }


def _number(value):
    value = value.replace(",", "")
    return int(value) if value.isdecimal() else None


def _read_run(log_path, charts):
    metadata = log_path.with_name("run.csv") if log_path.name == "summary.log" else None
    values = None
    if metadata and metadata.is_file():
        with metadata.open(newline="", encoding="utf-8") as stream:
            values = next(csv.DictReader(stream), None)
    if not values or any(values.get(field) is None for field in METADATA_FIELDS):
        values = _legacy_metadata(log_path)
    started = (datetime.fromisoformat(values["started"]) if values["started"] else
               datetime.fromtimestamp(log_path.stat().st_mtime, BANGKOK))
    return SavedRun(
        started.astimezone(BANGKOK), values["mode"], values["seed"],
        _number(values["games"]), _number(values["wins"]),
        tuple(level for level in values["difficulties"].split(",") if level in DIFFICULTIES) or tuple(charts),
        log_path, charts, log_path.parent.name if log_path.name == "summary.log" else log_path.stem,
    )


def read_history(directory):
    directory = Path(directory).resolve()
    runs = []
    legacy_ids = set()
    for log_path in (directory / "runs").glob("*/*/summary.log"):
        try:
            runs.append(_read_run(log_path, _charts(log_path.parent / "plots")))
        except (OSError, csv.Error, ValueError, TypeError):
            continue
    for log_path in (directory / "reports").glob("*.log"):
        try:
            runs.append(_read_run(log_path, _charts(directory / "plots" / log_path.stem)))
        except (OSError, csv.Error, ValueError, TypeError):
            continue
        legacy_ids.add(log_path.stem)

    # Some earlier batches saved charts before summary logging was added.
    for folder in (directory / "plots").glob("*"):
        charts = _charts(folder)
        if folder.name in legacy_ids or not charts:
            continue
        try:
            started = datetime.fromtimestamp(min(path.stat().st_mtime for path in charts.values()), BANGKOK)
        except OSError:
            continue
        mode, _, suffix = folder.name.partition("-")
        seed, _, _ = suffix.partition("-")
        runs.append(SavedRun(started, mode, seed, None, None, tuple(charts), None, charts, folder.name))
    return sorted(runs, key=lambda run: (run.started, run.key), reverse=True)
