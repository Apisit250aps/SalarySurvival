"""Collect per-game activity and render human-readable batch reports."""
from collections import Counter, defaultdict
from statistics import mean, median

CARD_EVENTS = {
    "CARD_DRAWN": "cards_drawn",
    "CARD_DESTROYED": "cards_destroyed",
    "STRESS_ADDED": "stress_added",
    "ENCOUNTER_SELECTED": "encounters_selected",
    "ENCOUNTER_WON": "rewards_earned",
    "ENCOUNTER_LOST": "encounters_lost",
    "CRISIS_SELECTED": "crises_selected",
    "CRISIS_DEFEATED": "crises_defeated",
}
SECTIONS = (
    ("commands_used", "คำสั่งที่ใช้จริง"),
    ("commands_available", "คำสั่งที่มีให้เลือก"),
    ("decision_sources", "ที่มาของการตัดสินใจ"),
    ("effects_seen", "ความสามารถที่พบจากการ์ดที่จั่ว"),
    ("effects_used", "ความสามารถที่เริ่มทำงาน"),
    ("effects_copied", "ความสามารถที่คัดลอก"),
    ("effects_in_offers", "ความสามารถของรางวัลที่เปิดให้เห็น"),
    ("crisis_rules", "กติกาพิเศษของวิกฤตที่เล่น"),
    ("cards_drawn", "การ์ดที่จั่ว"),
    ("draw_causes", "จั่วจาก"),
    ("cards_destroyed", "การ์ดที่กำจัด"),
    ("stress_added", "Stress ที่เพิ่มเข้ากอง"),
    ("encounters_offered", "เหตุการณ์ที่เปิดให้เลือก"),
    ("encounters_selected", "เหตุการณ์ที่เลือก"),
    ("encounters_lost", "เหตุการณ์ที่ไม่ผ่าน"),
    ("rewards_earned", "การ์ดทักษะที่ได้รับ"),
    ("crises_offered", "วิกฤตที่เปิดให้เลือก"),
    ("crises_selected", "วิกฤตที่เลือก"),
    ("crises_defeated", "วิกฤตที่ผ่าน"),
    ("deck_shuffles", "การสับกอง"),
    ("spent_by_reason", "เงินจ่ายแยกตามสาเหตุ (บาท)"),
)
REWARD_NAMES = {"cards_drawn", "cards_destroyed", "rewards_earned"}
CARD_SECTIONS = {*CARD_EVENTS.values(), "encounters_offered", "crises_offered"}
MONEY_FIELDS = (
    ("starting", "เงินเริ่มต้น"), ("received", "เงินที่ได้รับ"),
    ("spent", "เงินที่ใช้"), ("remaining", "เงินคงเหลือ"),
)


def episode_stats(game, episode):
    run = game.run
    totals = defaultdict(Counter, episode.activity)
    totals["decision_sources"] = episode.selections
    totals["money"] = Counter(
        starting=run.current_money + run.total_money_spent - run.total_money_earned,
        received=run.total_money_earned,
        spent=run.total_money_spent,
        remaining=run.current_money,
    )
    for event in run.events:
        kind, payload = event.event_type, event.payload
        if kind in CARD_EVENTS:
            card_id = event.target_id if kind == "CARD_DESTROYED" else event.source_id
            card = game.definition(card_id)
            totals[CARD_EVENTS[kind]][card.definition_id] += 1
            if kind == "CARD_DRAWN":
                totals["draw_causes"][payload["cause"]] += 1
                totals["effects_seen"].update(effect.id for effect in card.effects)
            elif kind == "CRISIS_SELECTED":
                totals["crisis_rules"].update(effect.id for effect in card.effects)
        elif kind == "EFFECT_ACTIVATED":
            totals["effects_used"][payload["effect"]] += 1
        elif kind == "EFFECT_COPIED":
            totals["effects_copied"][payload["effect"]] += 1
        elif kind == "DECK_SHUFFLED":
            totals["deck_shuffles"][payload["deck"]] += 1
        elif kind == "MONEY_SPENT":
            totals["spent_by_reason"][payload["reason"]] += payload["amount"]
    return totals


def combine_stats(target, source):
    for section, counts in source.items():
        target[section].update(counts)


def performance_summary(games, activity):
    runs = [game.run for game in games]
    funds = [run.current_money for run in runs]
    wins = sum(run.is_victory for run in runs)
    return {
        "runs": len(runs),
        "wins": wins,
        "win_rate": wins / len(runs),
        "median_money": median(funds),
        "minimum_money": min(funds),
        "maximum_money": max(funds),
        "reached_first_crisis": sum(any(event.event_type == "CRISIS_SELECTED" for event in run.events) for run in runs),
        "crisis_attempts": activity["crises_selected"].total(),
        "crisis_passes": activity["crises_defeated"].total(),
        "endings": Counter(game.ending_tier for game in games if game.run.is_victory),
        "weeks_completed": {week: sum(run.completed_weeks >= week for run in runs)
                            for week in range(1, games[0].config["total_weeks"] + 1)},
        "average_deck_size": mean(len(game.owned_cards) for game in games),
        "average_stress_count": mean(game.retained_stress for game in games),
        "failure_reasons": Counter(run.failure_reason for run in runs if run.is_game_over),
        "activity": activity,
    }


def _counts(counts, *, section=None, definitions=None, limit=None):
    if not counts:
        return "—"
    ordered = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    parts = []
    for key, number in ordered[:limit]:
        label = key
        if section in CARD_SECTIONS:
            card = definitions[key]
            name = (card.reward_name or card.name) if section in REWARD_NAMES else card.name
            label = f"{name} [{key}]"
        parts.append(f"{label} {number:,}")
    if limit is not None and len(ordered) > limit:
        parts.append(f"อีก {len(ordered) - limit:,} รายการในไฟล์ log")
    if limit is None and len(parts) > 4:
        return "\n    ".join(" · ".join(parts[index:index + 4]) for index in range(0, len(parts), 4))
    return " · ".join(parts)


def _performance(stats, definitions, full):
    runs, wins = stats["runs"], stats["wins"]
    activity = stats["activity"]
    lines = [
        f"เล่น {runs:,} เกม | ชนะ {wins:,} | แพ้ {runs - wins:,} | อัตราชนะ {stats['win_rate']:.2%}",
        f"ถึงวิกฤต {stats['reached_first_crisis']:,}/{runs:,} เกม | "
        + " · ".join(f"ผ่านสัปดาห์ {week} {count:,}/{runs:,}" for week, count in stats["weeks_completed"].items()),
    ]
    for metric, label in MONEY_FIELDS:
        amount = activity["money"][metric]
        lines.append(f"{label}รวม {amount:,} บาท | เฉลี่ย {amount / runs:,.2f} บาท/เกม")
    lines.append(
        f"เงินคงเหลือมัธยฐาน {stats['median_money']:,.2f} บาท | "
        f"ต่ำสุด {stats['minimum_money']:,} | สูงสุด {stats['maximum_money']:,}"
    )
    if full:
        lines.append(f"วิกฤตที่ผ่าน {stats['crisis_passes']:,}/{stats['crisis_attempts']:,} ครั้ง")
        lines.append("ฉายาตอนชนะ — " + _counts(stats["endings"]))
        lines.append(f"กองการ์ดตอนจบเฉลี่ย {stats['average_deck_size']:.2f} ใบ | Stress เฉลี่ย {stats['average_stress_count']:.2f} ใบ")
    lines.append("สาเหตุที่แพ้ — " + _counts(stats["failure_reasons"]))
    for section, label in SECTIONS:
        if full or section in {"commands_used", "commands_available", "decision_sources", "effects_seen",
                               "effects_used", "cards_drawn", "spent_by_reason"}:
            lines.append(f"{label} — " + _counts(activity.get(section), section=section, definitions=definitions,
                                                limit=None if full else 4))
    return lines


def render_report(output, definitions, *, full):
    lines = [
        f"Salary Survival · {output['batch']}",
        f"โหมด {output['mode']} | seed เริ่มต้น {output['starting_seed']} | กติกา {output['rules']}",
        f"โมเดลที่ใช้เล่น {output['model_used'] or '—'} | ผลจากการจำลอง",
        f"เริ่ม {output['started']} | เสร็จ {output['finished']}",
    ]
    levels = output.get("results", {})
    total_games = sum(level["overall"]["runs"] for level in levels.values())
    if total_games:
        wins = sum(level["overall"]["wins"] for level in levels.values())
        money = Counter()
        for level in levels.values():
            money.update(level["overall"]["activity"]["money"])
        lines.append(f"เล่นจบรวม {total_games:,} เกม | ชนะ {wins:,} | อัตราชนะ {wins / total_games:.2%}")
        lines.append(f"เงินที่ใช้รวม {money['spent']:,} บาท | เงินคงเหลือรวม {money['remaining']:,} บาท")
    else:
        lines.append("เล่นจบรวม 0 เกม")
    if output.get("holdout_seeds"):
        seeds = output["holdout_seeds"]
        lines.append(f"ประเมินด้วย {len(seeds):,} seed เดียวกันต่อคู่กลยุทธ์")
        if full:
            lines.append("Seed ประเมิน — " + ", ".join(map(str, seeds)))
    if full and levels:
        lines.extend((
            "คำสั่งที่มีให้เลือกนับแต่ละชนิดครั้งเดียวต่อจังหวะ แม้เลือกเป้าหมายได้หลายใบ",
            "การจั่วและการพบความสามารถนับทุกครั้ง รวมการ์ดเดิมที่วนกลับมา",
        ))

    for level, result in levels.items():
        lines += ["", f"[{level.title()}]"]
        if len(result["strategies"]) == 1:
            lines.append(f"กลยุทธ์ {next(iter(result['strategies']))}")
        else:
            lines.append("รวมทุกกลยุทธ์")
        lines.extend(_performance(result["overall"], definitions, full))
        if len(result["strategies"]) > 1:
            for strategy, stats in result["strategies"].items():
                lines += ["", f"กลยุทธ์ {strategy}", *_performance(stats, definitions, full)]
        if result.get("paired_wins"):
            lines.append("ผลชนะรายคู่ — " + _counts(result["paired_wins"]))
        if result.get("chart"):
            lines.append(f"กราฟ {result['chart']}")

    training = output.get("training")
    lines += ["", "[ข้อมูล train]"]
    if training and training["status"] == "trained":
        lines.append(
            f"โมเดลใหม่ {training['model']} | ใช้ {training['episodes']:,} เกม "
            f"({training['episode_wins']:,} ชนะ) | {training['decisions']:,} การตัดสินใจ | "
            f"{training['feature_count']:,} features | fit {training['iterations']} รอบ"
        )
        for difficulty, values in training["by_difficulty"].items():
            lines.append(
                f"{difficulty} — {values['episodes']:,} เกม | ชนะ {values['wins']:,} | "
                f"{values['decisions']:,} การตัดสินใจ"
            )
        lines.append("คำสั่งที่พบในแถว train — " + _counts(training["actions"], limit=None if full else 4))
    elif training:
        lines.append(f"ข้ามการ train — {training['reason']}")
    else:
        lines.append("รอบนี้เก็บประวัติการเล่น ไม่มีการ fit โมเดล")

    directory = output["experience_dir"]
    lines.extend((
        f"สถานะ ตัวเลือก คำสั่ง และสถานะถัดไปสำหรับ train — {directory / 'decisions.csv'}",
        f"ผลชนะ–แพ้และข้อมูลกำกับต่อเกม — {directory / 'episodes.csv'}",
        f"ยอดเงินและสถิติคำสั่ง การ์ด และความสามารถต่อเกม — {directory / 'episode_stats.csv'}",
        "FQI ใช้สถานะและคำสั่งจากจังหวะตัดสินใจกับผลชนะ–แพ้ สถิติรวมใช้วิเคราะห์ผลการเล่น",
    ))
    return "\n".join(lines) + "\n"


def save_report(output, definitions, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_report(output, definitions, full=True), encoding="utf-8")
    return path.resolve()
