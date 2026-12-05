"""Build graphical summaries from a completed run or a saved text report."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from scripts.simulation_history import BANGKOK, DIFFICULTIES, MODE_LABELS
from scripts.simulation_labels import THAI_FONT_PATH, strategy_label
from scripts.simulation_plots import PLOT_LOCK
from scripts.simulation_report import MONEY_FIELDS, SECTIONS

INK = "#172635"
MUTED = "#4d6174"
BLUE = "#1766a6"
ORANGE = "#b94c16"
GREEN = "#087968"
PALETTE = (BLUE, ORANGE, GREEN, "#795195", "#846216", "#6e4e3c")
CASH_SERIES = (("starting", "ตั้งต้น"), ("received", "ได้รับ"), ("spent", "ใช้ไป"), ("remaining", "เหลือ"))

COMMAND_LABELS = {
    "activate_effect": "ใช้ความสามารถ", "draw_free_card": "จั่วฟรี", "draw_paid_card": "จั่วเพิ่ม",
    "draw_effect_card": "จั่วด้วยความสามารถ", "end_encounter": "สรุปเหตุการณ์",
    "select_encounter": "เลือกเหตุการณ์", "select_crisis": "เลือกวิกฤต", "select_target": "เลือกเป้าหมาย",
    "continue_result": "ไปต่อหลังสรุปผล", "select_removal_card": "เลือกการ์ดกำจัด",
    "confirm_removal": "ยืนยันการกำจัด", "confirm_effect": "ยืนยันใช้ความสามารถ",
    "sort_next": "เลือกใบถัดไปตอนจัดกอง",
}
EFFECT_LABELS = {
    "GAIN_MONEY": "รับเงิน", "LOSE_MONEY": "เสียเงิน", "DRAW_CARDS": "จั่วเพิ่ม", "DESTROY_CARD": "กำจัดการ์ด",
    "EXCHANGE_CARD": "แลกการ์ด", "DOUBLE_POWER": "คูณพลัง", "COPY_EFFECT": "คัดลอกความสามารถ",
    "SORT_TOP_CARDS": "จัดกองจั่ว", "MOVE_TO_BOTTOM": "ส่งการ์ดลงใต้กอง",
    "REDUCE_DIFFICULTY_STEP": "ลดขั้นความยาก", "STOP_FREE_DRAW": "หยุดจั่วฟรี",
    "NULLIFY_HIGHEST_POWER": "พลังสูงสุดกลายเป็น 0",
}
SPEND_LABELS = {
    "encounter_shortfall": "พลังขาด", "paid_draw": "จ่ายเพื่อจั่ว",
    "removal_over_budget": "กำจัดเกินแต้ม", "stress_penalty": "ค่า Stress",
}
CARD_METRICS = {"cards_drawn", "encounters_offered", "encounters_selected"}
ACTIVITY_METRICS = {
    *CARD_METRICS, "commands_used", "commands_available", "effects_seen", "effects_used", "spent_by_reason",
    "decision_sources",
}


@dataclass
class LevelSummary:
    runs: int
    wins: int
    money: dict
    reach: dict
    by_strategy: dict = field(default_factory=dict)


@dataclass
class VisualSummary:
    mode: str
    started: str
    seed: str
    levels: dict[str, LevelSummary] = field(default_factory=dict)
    activity: dict[str, Counter] = field(default_factory=lambda: defaultdict(Counter))
    training: dict = field(default_factory=dict)


def summary_from_output(output, definitions):
    summary = VisualSummary(output["mode"], output["started"], str(output["starting_seed"]))
    for level, data in output.get("results", {}).items():
        overall = data["overall"]
        activity = overall["activity"]
        reached = {f"week{week}": count for week, count in overall["weeks_completed"].items()}
        reached.update(crisis=overall["reached_first_crisis"], victory=overall["wins"])
        strategies = {name: (stats["runs"], stats["wins"]) for name, stats in data["strategies"].items()}
        summary.levels[level] = LevelSummary(overall["runs"], overall["wins"], dict(activity["money"]), reached, strategies)
        for metric in ACTIVITY_METRICS:
            for key, count in activity.get(metric, {}).items():
                if metric in CARD_METRICS and key in definitions:
                    card = definitions[key]
                    key = (card.reward_name or card.name) if metric == "cards_drawn" else card.name
                summary.activity[metric][key] += count
    summary.training = output.get("training", {})
    return summary


def _int(value):
    return int(value.replace(",", ""))


def _counts(block, label):
    line = re.search(rf"^{re.escape(label)} — ([^\n]+(?:\n[ \t]+[^\n]+)*)", block, flags=re.MULTILINE)
    if not line:
        return
    for row in line[1].splitlines():
        for entry in row.split(" · "):
            match = re.fullmatch(r"(.+?)\s+([\d,]+)", entry.strip())
            if match:
                yield re.sub(r" \[[^\]]+\]$", "", match[1]), _int(match[2])


def summary_from_log(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    mode = re.search(r"^โหมด (\S+) \| seed เริ่มต้น (-?\d+)", text, flags=re.MULTILINE)
    time = re.search(r"^เริ่ม (\S+)", text, flags=re.MULTILINE)
    summary = VisualSummary(
        mode[1] if mode else "", time[1] if time else "", mode[2] if mode else "",
    )
    blocks = re.split(r"^\[(Easy|Normal|Hard|Expert|ข้อมูล train)\][ \t]*$", text, flags=re.MULTILINE)
    for level, body in zip(blocks[1::2], blocks[2::2], strict=True):
        if level == "ข้อมูล train":
            trained = re.search(r"โมเดลใหม่ \S+ \| ใช้ ([\d,]+) เกม \(([\d,]+) ชนะ\) \| ([\d,]+) การตัดสินใจ", body)
            if trained:
                summary.training = {
                    "status": "trained", "episodes": _int(trained[1]), "episode_wins": _int(trained[2]),
                    "decisions": _int(trained[3]),
                    "by_difficulty": {
                        name: {"decisions": _int(count)}
                        for name, count in re.findall(r"^(easy|normal|hard|expert) — .* \| ([\d,]+) การตัดสินใจ", body,
                                                      flags=re.MULTILINE)
                    },
                }
            elif "ข้ามการ train" in body:
                summary.training = {"status": "skipped"}
            continue
        result = re.search(r"^เล่น ([\d,]+) เกม \| ชนะ ([\d,]+)", body, flags=re.MULTILINE)
        if not result:
            continue
        # A comparison report repeats the metrics per strategy below its aggregate.
        aggregate = re.split(r"^กลยุทธ์ ", body[result.start():], maxsplit=1, flags=re.MULTILINE)[0]
        money = {}
        for key, label in MONEY_FIELDS:
            amount = re.search(rf"^{re.escape(label)}รวม ([\d,]+) บาท", aggregate, flags=re.MULTILINE)
            if amount:
                money[key] = _int(amount[1])
        reach = {f"week{week}": _int(count)
                 for week, count in re.findall(r"ผ่านสัปดาห์ (\d+) ([\d,]+)/[\d,]+", aggregate)}
        crisis = re.search(r"^ถึงวิกฤต ([\d,]+)/[\d,]+", aggregate, flags=re.MULTILINE)
        if crisis:
            reach["crisis"] = _int(crisis[1])
        reach["victory"] = _int(result[2])
        strategies = {
            name: (_int(runs), _int(wins))
            for name, runs, wins in re.findall(
                r"^กลยุทธ์ ([^\n]+)\nเล่น ([\d,]+) เกม \| ชนะ ([\d,]+)", body, flags=re.MULTILINE,
            )
        }
        summary.levels[level.lower()] = LevelSummary(_int(result[1]), _int(result[2]), money, reach, strategies)
        for metric, label in SECTIONS:
            if metric in ACTIVITY_METRICS:
                amounts = dict(_counts(aggregate, label))
                if not amounts and metric == "spent_by_reason":
                    amounts = dict(_counts(aggregate, "เงินจ่ายแยกตามสาเหตุ"))
                summary.activity[metric].update(amounts)
    return summary


def existing_visuals(directory):
    return {name: path for name in ("summary", "activity") if (path := directory / f"{name}.png").is_file()}


def _figure(summary, title):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.font_manager import FontProperties

    thai = FontProperties(fname=THAI_FONT_PATH)
    figure = Figure(figsize=(12.8, 8.6), dpi=145, facecolor="#f4f7fb")
    FigureCanvasAgg(figure)
    figure.text(.06, .95, title, fontproperties=thai, fontsize=29, color=INK)
    subtitle = [MODE_LABELS.get(summary.mode, summary.mode)]
    if summary.started:
        started = datetime.fromisoformat(summary.started).astimezone(BANGKOK)
        subtitle.append(started.strftime("%Y-%m-%d  %H:%M:%S") + " ICT")
    if summary.seed:
        subtitle.append(f"Seed {summary.seed}")
    figure.text(.06, .913, "  ·  ".join(part for part in subtitle if part), fontproperties=thai, fontsize=14, color=MUTED)
    return figure, thai


def _axis(axis, title, thai, *, grid="y"):
    axis.set_title(title, loc="left", fontproperties=thai, fontsize=18, color=INK, pad=12)
    axis.set_axisbelow(True)
    axis.grid(axis=grid, color="#e2e9f2", linewidth=.8)
    axis.spines[["top", "right", "left", "bottom"]].set_visible(False)
    axis.tick_params(length=0, pad=5, labelsize=11, colors=MUTED)
    axis.set_facecolor("#ffffff")


def _top_bars(axis, title, first, second, thai, *, labels=None, legend=None, cap=5, unit="ครั้ง"):
    _axis(axis, title, thai, grid="x")
    order = sorted(set(first) | set(second), key=lambda key: (-max(first.get(key, 0), second.get(key, 0)), key))[:cap]
    if not order:
        axis.set_xticks([])
        axis.set_yticks([])
        axis.text(.5, .5, "ไม่มีข้อมูล", ha="center", va="center", transform=axis.transAxes,
                  fontproperties=thai, fontsize=15, color=MUTED)
        return
    from matplotlib.ticker import StrMethodFormatter

    positions = list(range(len(order)))
    values = [first.get(key, 0) for key in order]
    comparison = [second.get(key, 0) for key in order]
    positions_first = [position - .18 for position in positions] if second else positions
    bars = axis.barh(positions_first, values, height=.32 if second else .57, color=BLUE, label=legend[0] if legend else None)
    axis.bar_label(bars, labels=[f"{value:,}" if value else "" for value in values], padding=4, fontsize=10, color=INK)
    if second:
        bars = axis.barh([position + .18 for position in positions], comparison, height=.32,
                         color=ORANGE, hatch="//", label=legend[1])
        axis.bar_label(bars, labels=[f"{value:,}" if value else "" for value in comparison], padding=4,
                       fontsize=10, color=INK)
    axis.set_yticks(positions, [(labels or {}).get(key, key.replace("_", " ")) for key in order],
                    fontproperties=thai, fontsize=12)
    axis.set_xlim(0, max(*values, *comparison, 1) * 1.28)
    axis.invert_yaxis()
    axis.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axis.set_xlabel(unit, fontproperties=thai, fontsize=12, color=MUTED)
    if second:
        axis.set_ylim(len(order) - .48, -1.1)
        axis.legend(frameon=False, loc="upper left", ncols=2, prop=thai)


def _kpis(figure, thai, items):
    for index, (label, value) in enumerate(items):
        area = figure.add_axes((.06 + index * .23, .798, .205, .083), facecolor="#ffffff")
        area.set_xticks([])
        area.set_yticks([])
        area.spines[:].set_visible(False)
        area.text(.07, .65, label, transform=area.transAxes, fontproperties=thai, fontsize=14, color=MUTED)
        area.text(.07, .11, value, transform=area.transAxes, fontsize=23, fontweight="bold", color=INK)


def _overview(summary, path):
    from matplotlib.ticker import PercentFormatter, StrMethodFormatter

    figure, thai = _figure(summary, "สรุปผลการจำลอง")
    amounts = {
        key: sum(row.money[key] for row in summary.levels.values()) if
        all(key in row.money for row in summary.levels.values()) else None
        for key in ("spent", "remaining")
    }
    total = sum(row.runs for row in summary.levels.values())
    wins = sum(row.wins for row in summary.levels.values())
    money = lambda key: "—" if amounts[key] is None else f"{amounts[key]:,}"
    _kpis(figure, thai, (
        ("เกมที่เล่น", f"{total:,}"), ("อัตราชนะ", f"{wins / total:.1%}" if total else "—"),
        ("ใช้ไปทั้งหมด (บาท)", money("spent")), ("คงเหลือทั้งหมด (บาท)", money("remaining")),
    ))
    grid = figure.add_gridspec(2, 2, left=.11, right=.95, bottom=.11, top=.736, wspace=.59, hspace=.57)
    win_axis = figure.add_subplot(grid[0, 0])
    cash_axis = figure.add_subplot(grid[0, 1])
    reach_axis = figure.add_subplot(grid[1, 0])
    spend_axis = figure.add_subplot(grid[1, 1])
    levels = [level for level in DIFFICULTIES if level in summary.levels]
    labels = [level.title() for level in levels]
    data = [summary.levels[level] for level in levels]

    _axis(win_axis, "อัตราชนะตามระดับ", thai)
    strategies = list(dict.fromkeys(name for row in data for name in row.by_strategy))
    if len(strategies) > 1:
        width = .72 / len(strategies)
        for index, strategy in enumerate(strategies):
            metrics = [row.by_strategy.get(strategy) for row in data]
            positions = [i + (index - (len(strategies) - 1) / 2) * width for i in range(len(data))]
            bars = win_axis.bar(
                positions, [item[1] / item[0] if item else float("nan") for item in metrics],
                width=width * .94, color=PALETTE[index % len(PALETTE)],
                hatch=("", "//", "..", "xx")[index % 4], label=strategy_label(strategy),
            )
            if len(strategies) == 2:
                win_axis.bar_label(bars, labels=[f"{item[1]}/{item[0]}" if item else "" for item in metrics],
                                   padding=3, fontsize=9, color=INK)
        win_axis.set_xticks(range(len(labels)), labels)
        win_axis.legend(frameon=False, ncols=2, prop=thai, loc="best")
    else:
        bars = win_axis.bar(labels, [row.wins / row.runs for row in data], width=.57, color=BLUE)
        win_axis.bar_label(bars, labels=[f"{row.wins}/{row.runs}" for row in data], padding=5, fontsize=10, color=INK)
    win_axis.set_ylim(0, 1.15)
    win_axis.set_yticks([0, .25, .5, .75, 1])
    win_axis.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))

    _axis(cash_axis, "เงินเฉลี่ยต่อเกมตามระดับ", thai)
    for index, (key, label) in enumerate(CASH_SERIES):
        cash_axis.bar([pos + (index - 1.5) * .19 for pos in range(len(data))],
                      [row.money.get(key, float("nan")) / row.runs for row in data],
                      width=.17, color=PALETTE[index], hatch="//" if index == 2 else None, label=label)
    cash_axis.set_xticks(range(len(labels)), labels)
    cash_axis.set_ylim(bottom=0)
    cash_axis.set_ylabel("บาท", fontproperties=thai, fontsize=12)
    cash_axis.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    cash_axis.legend(frameon=False, ncols=4, loc="upper center", bbox_to_anchor=(.5, -.15), prop=thai)

    _axis(reach_axis, "สัดส่วนเกมที่ไปถึงแต่ละช่วง", thai)
    legacy = any("week4" in row.reach for row in data)
    week_markers = [("week1", "สัปดาห์ 1"), ("week2", "2"), ("week3", "3")]
    if legacy:
        week_markers.append(("week4", "4"))
    milestones = week_markers + [("crisis", "วิกฤต" if legacy else "4 · วิกฤต"), ("victory", "ชนะ")]
    for index, (level, row) in enumerate(zip(labels, data, strict=True)):
        points = [row.reach.get(key, float("nan")) / row.runs for key, _ in milestones]
        reach_axis.plot(range(len(milestones)), points, color=PALETTE[index], marker=("o", "s", "D", "^")[index],
                        linestyle=("-", "--", "-.", ":")[index], linewidth=2, label=level)
    reach_axis.set_xticks(range(len(milestones)), [label for _, label in milestones], fontproperties=thai)
    reach_axis.set_ylim(-.06, 1.06)
    reach_axis.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    reach_axis.legend(frameon=False, loc="best", ncols=2, fontsize=9)

    _top_bars(spend_axis, "เงินจ่ายตามสาเหตุ", summary.activity.get("spent_by_reason", {}), {},
              thai, labels=SPEND_LABELS, unit="บาท")
    training = summary.training
    note = "สัปดาห์นับเกมที่ผ่านช่วงนั้น ผู้เล่นอาจไปถึงวิกฤตได้ก่อนเมื่ออุปสรรคหมด"
    if training.get("status") == "trained":
        note += f"   ·   train {training['episodes']:,} เกม / {training['decisions']:,} การตัดสินใจ"
    figure.text(.06, .023, note, fontproperties=thai, fontsize=12, color=MUTED)
    _publish(figure, path)


def _activity(summary, path):
    figure, thai = _figure(summary, "คำสั่ง ความสามารถ และการ์ด")
    grid = figure.add_gridspec(2, 2, left=.18, right=.96, bottom=.145, top=.82, wspace=.65, hspace=.55)
    panels = (
        ("คำสั่งที่ใช้และที่มีให้เลือก", "commands_used", "commands_available", COMMAND_LABELS, ("ใช้", "มีให้เลือก")),
        ("ความสามารถที่พบและใช้", "effects_seen", "effects_used", EFFECT_LABELS, ("พบจากการจั่ว", "เริ่มทำงาน")),
        ("การ์ดที่จั่วบ่อย", "cards_drawn", "", None, None),
        ("เหตุการณ์ที่พบและเลือก", "encounters_offered", "encounters_selected", None, ("เปิดให้เลือก", "เลือก")),
    )
    for index, (title, first, second, labels, legend) in enumerate(panels):
        axis = figure.add_subplot(grid[index // 2, index % 2])
        _top_bars(axis, title, summary.activity.get(first, {}), summary.activity.get(second, {}),
                  thai, labels=labels, legend=legend)
    source_labels = {"learned": "โมเดล", "fallback": "กลยุทธ์สำรอง", "heuristic": "กลยุทธ์เดิม", "explore": "สุ่มสำรวจ"}
    sources = summary.activity.get("decision_sources", {})
    if sources:
        total = sum(sources.values())
        breakdown = "   ·   ".join(
            f"{source_labels.get(key, key)} {count:,} ({count / total:.1%})"
            for key, count in sorted(sources.items(), key=lambda entry: -entry[1])
        )
        figure.text(.06, .065, breakdown, fontproperties=thai, fontsize=12, color=INK)
    figure.text(.06, .038, "แสดงหัวข้อละ 5 รายการที่พบบ่อยที่สุด รวมทุกระดับและกลยุทธ์ในรอบนี้",
                fontproperties=thai, fontsize=13, color=MUTED)
    _publish(figure, path)


def _training(summary, path):
    figure, thai = _figure(summary, "สรุปการ train")
    training = summary.training
    if training.get("status") == "trained":
        _kpis(figure, thai, (
            ("เกมที่ใช้ train", f"{training['episodes']:,}"),
            ("เกมชนะในชุด train", f"{training['episode_wins']:,}"),
            ("การตัดสินใจที่ใช้", f"{training['decisions']:,}"),
            ("รอบ fit", str(training.get("iterations", "—"))),
        ))
        axis = figure.add_axes((.22, .23, .71, .45))
        counts = {level.title(): row["decisions"] for level, row in training.get("by_difficulty", {}).items()}
        _top_bars(axis, "ข้อมูล train แยกตามระดับ", counts, {}, thai, unit="การตัดสินใจ")
    else:
        figure.text(.5, .54, "รอบนี้ยังไม่มีข้อมูลพอสำหรับ train" if training.get("status") == "skipped" else
                    "รอบนี้ไม่มีผลการเล่น", fontproperties=thai, fontsize=23, color=MUTED, ha="center")
    _publish(figure, path)


def _publish(figure, path):
    with NamedTemporaryFile(dir=path.parent, suffix=".png", delete=False) as file:
        temporary = Path(file.name)
    try:
        figure.savefig(temporary)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def save_visuals(summary, directory):
    with PLOT_LOCK:
        directory.mkdir(parents=True, exist_ok=True)
        if summary.levels:
            _overview(summary, directory / "summary.png")
            if any(summary.activity.get(metric) for metric in ACTIVITY_METRICS - {"spent_by_reason"}):
                _activity(summary, directory / "activity.png")
        else:
            _training(summary, directory / "summary.png")
    return existing_visuals(directory)


def prepare_legacy_visuals(log_path, directory):
    with PLOT_LOCK:
        visuals = existing_visuals(directory)
        if "summary" in visuals:
            return visuals
        return save_visuals(summary_from_log(log_path), directory)
