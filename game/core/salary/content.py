"""Load JSON catalogs through the filesystem or Ren'Py's archive API."""
import json
from pathlib import Path

from .model import Definition, Effect

DATA = Path(__file__).with_name("data")

EFFECT_TEXT = {
    "GAIN_MONEY": "รับเงิน {n} บาท ยอดรวมจะไม่เกินเพดานเงิน",
    "DRAW_CARDS": "จั่วการ์ดฟรีเพิ่มได้สูงสุด {n} ใบ",
    "DESTROY_CARD": "เลือกเลิกใช้การ์ดอื่นได้สูงสุด {n} ใบ",
    "DOUBLE_POWER": "คูณพลังการ์ดที่เลือกด้วย 2 การ์ดแต่ละใบถูกคูณได้ครั้งเดียวต่อเหตุการณ์",
    "COPY_EFFECT": "ใช้ทักษะของการ์ดที่เลือก",
    "REDUCE_DIFFICULTY_STEP": "ลดเป้าลง {n} ขั้น จนถึงขั้นต่ำสุด",
    "SORT_TOP_CARDS": "ดูการ์ดบนสุดได้สูงสุด {n} ใบ พักได้ 1 ใบ แล้วเรียงใบที่เหลือ",
    "EXCHANGE_CARD": "จั่วการ์ดมาแทนการ์ดบนโต๊ะได้สูงสุด {n} ครั้ง",
    "MOVE_TO_BOTTOM": "ย้ายการ์ดอื่นไปท้ายกองจั่ว ถ้าใบเดิมจั่วฟรี เกมจะจั่วใบใหม่มาแทนเมื่อมีการ์ดให้จั่ว",
    "NEGATIVE_POWER": "หักพลัง {n} แต้ม",
    "NULLIFY_HIGHEST_POWER": "ทำให้การ์ดที่มีพลังบวกสูงสุด 1 ใบเหลือพลัง 0",
    "STOP_FREE_DRAW": "ถ้าจั่วใบนี้ด้วยสิทธิ์ฟรี จะจั่วฟรีต่อไม่ได้ตราบใดที่การ์ดใบนี้ยังมีผล",
    "LOSE_MONEY": "จ่าย {n} บาทเมื่อจบเหตุการณ์",
    "DOUBLE_DRAW_COST": "ค่าจั่วแบบเสียเงินเพิ่มเป็นสองเท่า",
    "HALF_CARDS_COUNT": "นับการ์ดความเครียดทุกใบก่อน แล้วเลือกใบอื่นให้ครบครึ่งหนึ่งของการ์ดทั้งหมด (ปัดขึ้น)",
    "POWER_PER_ACTIVE_CARD": "เพิ่มพลังรวม {n} แต้มต่อการ์ดบนโต๊ะ 1 ใบ รวมใบที่เลิกใช้แล้ว",
    "REMAINING_ENCOUNTERS": "เป้ากับจำนวนครั้งที่จั่วฟรีขึ้นอยู่กับเหตุการณ์ที่ยังรับมือไม่สำเร็จ",
    "STRESS_SCALING": "เป้าเพิ่ม {n} แต้มต่อการ์ดความเครียดที่เคยได้รับก่อนเริ่มวิกฤต 1 ใบ",
}


def effect_text(effect):
    return EFFECT_TEXT[effect.id].format(n=effect.amount)


def load_content(reader=None):
    def read(name):
        if reader:
            with reader("core/salary/data/" + name + ".json") as stream:
                return json.load(stream)
        with (DATA / (name + ".json")).open(encoding="utf-8") as stream:
            return json.load(stream)

    config = read("game_config")
    profiles = read("difficulties")
    definitions = {}
    for name, kind, count_key in (
        ("starting_cards", "habit", "starting_deck_size"),
        ("encounters", "encounter", "encounter_deck_size"),
        ("stress_cards", "stress", "stress_deck_size"),
        ("crises", "crisis", "crisis_deck_size"),
    ):
        rows = read(name)
        if sum(row.get("quantity", 1) for row in rows) != config[count_key]:
            raise ValueError(f"Invalid {name} deck size")
        for row in rows:
            card_id = row["definition_id"]
            if card_id in definitions:
                raise ValueError(f"Duplicate definition {card_id}")
            effects = tuple(Effect(*item) for item in row.pop("effects", []))
            for effect in effects:
                if effect.id not in EFFECT_TEXT:
                    raise ValueError(f"Unknown effect {effect.id}")
            row["tags"] = tuple(row.get("tags", []))
            row["difficulties"] = tuple(row.get("difficulties", []))
            if kind in ("encounter", "crisis") and not row["difficulties"]:
                raise ValueError(f"Missing difficulty for {card_id}")
            definitions[card_id] = Definition(**row, effects=effects, card_type=kind)
    return config, profiles, definitions


def difficulty_for(definition, week):
    """Additional configured weeks reuse the last authored difficulty step."""
    return definition.difficulties[min(week, len(definition.difficulties)) - 1]
