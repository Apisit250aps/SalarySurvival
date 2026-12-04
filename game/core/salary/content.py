"""Load JSON catalogs through the filesystem or Ren'Py's archive API."""
import json
from pathlib import Path

from .model import Definition, Effect

DATA = Path(__file__).with_name("data")

EFFECT_TEXT = {
    "GAIN_MONEY": "รับเงิน {n} บาท ภายในเพดานเงิน",
    "DRAW_CARDS": "พบผลเพิ่มฟรีได้สูงสุด {n} ครั้ง",
    "DESTROY_CARD": "เลือกเลิกถาวรได้ {n} รายการ",
    "DOUBLE_POWER": "คูณพลัง ×2 ได้หนึ่งครั้งต่อรายการต่อเรื่อง",
    "COPY_EFFECT": "ใช้งานแบบเดียวกับทักษะที่เลือก",
    "REDUCE_DIFFICULTY_STEP": "ลดเป้าหมายลง {n} ขั้นความยาก ต่ำสุดขั้นแรก",
    "SORT_TOP_CARDS": "ดู {n} รายการถัดไป พักได้หนึ่งรายการ แล้วจัดลำดับใหม่",
    "EXCHANGE_CARD": "แทนที่ผลบนโต๊ะได้สูงสุด {n} ครั้ง",
    "MOVE_TO_BOTTOM": "เลื่อนผลอื่นไปท้ายลำดับ ผลจากสิทธิ์ฟรีจะมีผลใหม่ทดแทน",
    "NEGATIVE_POWER": "หักพลัง {n} แต้ม",
    "NULLIFY_HIGHEST_POWER": "ทำให้ผลบวกสูงสุดหนึ่งรายการเป็น 0",
    "STOP_FREE_DRAW": "พักสิทธิ์ฟรีตราบที่ผลนี้ยังทำงานและมาจากสิทธิ์ฟรี",
    "LOSE_MONEY": "จ่าย {n} บาทเมื่อจบเหตุการณ์",
    "DOUBLE_DRAW_COST": "ค่าเดินเรื่องเป็นสองเท่า",
    "HALF_CARDS_COUNT": "นับผลครึ่งหนึ่ง ปัดขึ้น และนับความเครียดก่อน",
    "POWER_PER_ACTIVE_CARD": "พลังรวมเพิ่ม {n} ต่อรายการบนโต๊ะ รวมรายการที่เลิกแล้ว",
    "REMAINING_ENCOUNTERS": "เป้าและสิทธิ์ฟรีขึ้นกับเรื่องที่ยังค้าง",
    "STRESS_SCALING": "เป้าหมายเพิ่ม {n} ต่อความเครียดที่เคยได้รับก่อนเริ่มวิกฤต",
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
