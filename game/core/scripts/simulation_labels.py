"""Shared display labels for the simulator and its charts."""
from pathlib import Path

THAI_FONT_PATH = Path(__file__).resolve().parents[2] / "fonts" / "Itim-Regular.ttf"

STRATEGY_LABELS = {
    "random": "สุ่มตัดสินใจ",
    "conservative": "เล่นแบบระวัง",
    "aggressive": "เล่นเชิงรุก",
    "deck_thinning": "คัดการ์ดอ่อนออก",
    "money_saving": "เน้นประหยัดเงิน",
    "learned": "ใช้โมเดลที่เรียนรู้",
}


def strategy_label(strategy):
    return STRATEGY_LABELS.get(strategy, strategy.replace("_", " "))
