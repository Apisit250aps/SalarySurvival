"""Summarize and plot cash and progression at comparable simulation milestones."""
from statistics import median, quantiles
from threading import RLock

from scripts.simulation_labels import THAI_FONT_PATH, strategy_label

PLOT_LOCK = RLock()


def milestone_cash(run, weeks):
    start = run.current_money + run.total_money_spent - run.total_money_earned
    summaries = {summary["week"]: summary["money"] for summary in run.weekly_summaries}
    crisis_cash = None
    cash = start
    for event in run.events:
        if event.event_type == "CRISIS_SELECTED":
            crisis_cash = cash
            break
        if event.event_type == "MONEY_SPENT":
            cash -= event.payload["amount"]
        elif event.event_type == "MONEY_GAINED":
            cash += event.payload["amount"]
    return [
        start,
        *(summaries.get(week) for week in range(1, weeks + 1)),
        crisis_cash,
        run.current_money if run.is_victory else None,
    ]


def milestone_statistics(by_strategy, weeks):
    labels = ["Start", *(f"Week {week} complete" for week in range(1, weeks + 1)), "First crisis", "Victory"]
    statistics = {}
    for strategy, games in by_strategy.items():
        snapshots = [milestone_cash(game.run, weeks) for game in games]
        rows = []
        for label, values in zip(labels, zip(*snapshots, strict=True), strict=True):
            reached = [value for value in values if value is not None]
            lower, upper = None, None
            if len(reached) == 1:
                lower = upper = reached[0]
            elif reached:
                lower, _, upper = quantiles(reached, n=4, method="inclusive")
            rows.append({
                "milestone": label,
                "runs": len(games),
                "reached": len(reached),
                "reach_rate": len(reached) / len(games),
                "cash_median": median(reached) if reached else None,
                "cash_q1": lower,
                "cash_q3": upper,
            })
        statistics[strategy] = rows
    return statistics


def save_chart(path, difficulty, statistics, *, paired, ceiling):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.font_manager import FontProperties
    from matplotlib.ticker import PercentFormatter, StrMethodFormatter

    path.parent.mkdir(parents=True, exist_ok=True)
    figure = Figure(figsize=(10.5, 7.3), dpi=160, facecolor="#ffffff")
    FigureCanvasAgg(figure)
    money, progression = figure.subplots(2, 1, sharex=True)
    figure.subplots_adjust(left=.105, right=.96, top=.77, bottom=.16, hspace=.37)
    figure.text(.105, .955, f"{difficulty.title()} difficulty", fontsize=22, weight="bold", color="#172635")
    mode = "Paired evaluation on reserved seeds" if paired else "Simulation batch"
    figure.text(.105, .915, f"Salary Survival  /  {mode}", fontsize=11, color="#4d6174")

    colors = ("#1464a0", "#b94c16", "#087968", "#795195", "#846216", "#6e4e3c")
    lines = ("-", "--", "-.", ":", "--", "-.")
    markers = ("o", "s", "D", "^", "v", "P")
    legend = []
    show_band = len(statistics) <= 2
    for index, (strategy, rows) in enumerate(statistics.items()):
        points = range(len(rows))
        color = colors[index % len(colors)]
        style = {
            "color": color, "linestyle": lines[index % len(lines)],
            "marker": markers[index % len(markers)], "linewidth": 2.1, "markersize": 5.5,
        }
        label = strategy_label(strategy)
        line, = money.plot(points, [row["cash_median"] for row in rows], **style,
                           label=f"{label} (n={rows[0]['runs']})")
        legend.append(line)
        if show_band:
            lower = [row["cash_q1"] if row["cash_q1"] is not None else float("nan") for row in rows]
            upper = [row["cash_q3"] if row["cash_q3"] is not None else float("nan") for row in rows]
            money.fill_between(points, lower, upper, color=color, alpha=.12, linewidth=0)
        progression.plot(points, [row["reach_rate"] for row in rows], **style)

    figure.legend(handles=legend, loc="upper left", bbox_to_anchor=(.092, .899),
                  ncols=min(3, len(legend)), frameon=False, prop=FontProperties(fname=THAI_FONT_PATH, size=11))
    money.set_title("Cash at each milestone", loc="left", fontsize=13, weight="bold", color="#172635")
    money.set_ylabel("Cash (THB)", fontsize=10)
    money.set_ylim(0, ceiling * 1.06)
    money.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    progression.set_title("Runs reaching each milestone", loc="left", fontsize=13, weight="bold", color="#172635")
    progression.set_ylim(-.045, 1.045)
    progression.set_yticks([0, .25, .5, .75, 1])
    progression.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    labels = [row["milestone"].replace(" complete", "\ncomplete").replace("First crisis", "First\ncrisis") for row in rows]
    progression.set_xticks(range(len(labels)), labels)

    for axis in (money, progression):
        axis.set_axisbelow(True)
        axis.grid(axis="y", color="#dce4ec", linewidth=.85)
        axis.spines[["top", "right", "left"]].set_visible(False)
        axis.spines["bottom"].set_color("#c0ccd8")
        axis.tick_params(length=0, pad=7, labelsize=10, colors="#4d6174")
        axis.margins(x=.035)
    band = " Shading shows the middle 50%." if show_band else ""
    figure.text(.105, .065, "Cash shows the median among runs reaching each milestone." + band,
                fontsize=9, color="#4d6174")
    figure.text(.105, .035, "Progression uses every run as the denominator. A crisis can start before Week 4 is complete.",
                fontsize=9, color="#4d6174")
    figure.savefig(path)
