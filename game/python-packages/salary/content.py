"""Load JSON catalogs through the filesystem or Ren'Py's archive API."""
import json
from pathlib import Path

from .model import Definition, Effect

DATA = Path(__file__).with_name("data")

EFFECT_TEXT = {
    "GAIN_MONEY": "รับเงิน {n} บาท ภายในเพดานเงิน",
    "DRAW_CARDS": "จั่วเพิ่มฟรีได้สูงสุด {n} ใบ",
    "DESTROY_CARD": "เลือกทำลายการ์ดใบอื่นได้สูงสุด {n} ใบ",
    "DOUBLE_POWER": "คูณพลังของการ์ดใบอื่น ×2 ใบละหนึ่งครั้งต่อเหตุการณ์",
    "COPY_EFFECT": "ใช้ความสามารถของการ์ดใบอื่นที่มีความสามารถแบบกดใช้",
    "REDUCE_DIFFICULTY_STEP": "ลดขั้นความยาก {n} สัปดาห์ ต่ำสุดสัปดาห์ 1",
    "SORT_TOP_CARDS": "ดู {n} ใบบนสุด ทิ้งได้หนึ่งใบ แล้วจัดลำดับใหม่",
    "EXCHANGE_CARD": "เปลี่ยนการ์ดบนสนามได้สูงสุด {n} ครั้ง",
    "MOVE_TO_BOTTOM": "ส่งการ์ดใบอื่นลงใต้กอง จั่วทดแทนเมื่อส่งจากเขตจั่วฟรี",
    "NEGATIVE_POWER": "หักพลัง {n} แต้ม",
    "NULLIFY_HIGHEST_POWER": "ทำให้การ์ดพลังบวกสูงสุดหนึ่งใบเป็น 0",
    "STOP_FREE_DRAW": "หยุดการจั่วฟรีขณะอยู่ในเขตจั่วฟรี",
    "LOSE_MONEY": "จ่าย {n} บาทเมื่อจบเหตุการณ์",
    "DOUBLE_DRAW_COST": "ค่าจั่วแบบเสียเงินเพิ่มเป็นสองเท่า",
    "HALF_CARDS_COUNT": "นับพลังครึ่งสนาม ปัดขึ้น นับความเครียดก่อน",
    "POWER_PER_ACTIVE_CARD": "พลังรวมเพิ่ม {n} ต่อการ์ดบนสนาม รวมใบคว่ำ",
    "REMAINING_ENCOUNTERS": "เป้าหมายและจั่วฟรีขึ้นกับเหตุการณ์ที่ยังค้าง",
    "STRESS_SCALING": "เป้าหมายเพิ่ม {n} ต่อความเครียดที่เคยได้รับก่อนเริ่มวิกฤต",
}


def effect_text(effect):
    return EFFECT_TEXT[effect.id].format(n=effect.amount)


def load_content(reader=None):
    def read(name):
        if reader:
            with reader("python-packages/salary/data/" + name + ".json") as stream:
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
