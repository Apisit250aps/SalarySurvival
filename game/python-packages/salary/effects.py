"""Active effect registry and resumable targeting/ordering commands."""
from dataclasses import dataclass

from .model import PendingEffect, State


@dataclass(frozen=True)
class Handler:
    execute: str
    targets: str = ""
    condition: str = ""


REGISTRY = {
    "GAIN_MONEY": Handler("_effect_gain"),
    "DRAW_CARDS": Handler("_offer_effect_draw", condition="_effect_can_draw"),
    "DESTROY_CARD": Handler("_effect_destroy", "_other_cards"),
    "DOUBLE_POWER": Handler("_effect_double", "_undoubled_cards"),
    "COPY_EFFECT": Handler("_effect_copy", "_copyable_cards"),
    "REDUCE_DIFFICULTY_STEP": Handler("_effect_reduce", condition="_effect_can_reduce"),
    "SORT_TOP_CARDS": Handler("_offer_sort", condition="_effect_can_sort"),
    "EXCHANGE_CARD": Handler("_effect_exchange", "_exchange_targets"),
    "MOVE_TO_BOTTOM": Handler("_effect_bottom", "_other_cards"),
}


class Effects:
    def active_effect(self, cid):
        return next((effect for effect in self.definition(cid).effects if effect.id in REGISTRY), None)

    def _other_cards(self, source):
        return [cid for cid in self.live_cards if cid != source]

    def _undoubled_cards(self, source):
        return [cid for cid in self._other_cards(source) if cid not in self.battle.doubled]

    def _exchange_targets(self, source):
        return self.live_cards if self.can_draw else []

    def _copyable_cards(self, source):
        choices = []
        for cid in self._other_cards(source):
            effect = self.active_effect(cid)
            if effect and effect.id != "COPY_EFFECT" and self._effect_executable(effect, source):
                choices.append(cid)
        return choices

    def _targets_for(self, effect, source):
        method = REGISTRY[effect.id].targets
        return getattr(self, method)(source) if method else []

    def _effect_executable(self, effect, source):
        handler = REGISTRY[effect.id]
        if handler.targets:
            return bool(self._targets_for(effect, source))
        return not handler.condition or getattr(self, handler.condition)()

    def can_activate(self, cid):
        if self.run.current_state != State.PLAYER_ACTION or cid not in self.live_cards or cid in self.battle.used_effects:
            return False
        effect = self.active_effect(cid)
        return bool(effect and self._effect_executable(effect, cid))

    def _effect_can_draw(self):
        return self.can_draw

    def _effect_can_reduce(self):
        return not self.in_crisis and self.battle.difficulty_step > 1

    def _effect_can_sort(self):
        return bool(self.run.player_draw_pile)

    def _activate_effect(self, cid):
        if not self.can_activate(cid):
            self._reject("EFFECT_UNAVAILABLE", "ใช้ความสามารถของการ์ดใบนี้ไม่ได้")
        effect = self.active_effect(cid)
        self.battle.pending_effect = PendingEffect(cid, effect, effect.amount)
        self._start_pending()

    def _start_pending(self):
        effect = self.battle.pending_effect
        handler = REGISTRY[effect.effect.id]
        if handler.targets:
            self._offer_targets()
        else:
            getattr(self, handler.execute)()

    def _offer_targets(self):
        battle, pending = self.battle, self.battle.pending_effect
        battle.pending_targets = self._targets_for(pending.effect, pending.source_id)
        pending.selected = ""
        if battle.pending_targets:
            self._state(State.EFFECT_TARGET_SELECTION)
        else:
            self._clear_pending()

    def _commit_effect(self):
        battle, pending = self.battle, self.battle.pending_effect
        if not pending.committed:
            pending.committed = True
            battle.used_effects.add(pending.source_id)
            self.run.cards[pending.source_id].effect_used = True
            own = self.active_effect(pending.source_id)
            self._event("EFFECT_ACTIVATED", pending.source_id, effect=own.id, amount=own.amount)
        self._state(State.EFFECT_RESOLUTION)

    def _clear_pending(self, outcome="resolved"):
        pending = self.battle.pending_effect
        self.battle.pending_effect = None
        self.battle.pending_targets = []
        self._event("EFFECT_RESOLVED", pending.source_id, effect=pending.effect.id, outcome=outcome)
        self._state(State.PLAYER_ACTION)

    def _select_target(self, cid):
        if cid not in self.battle.pending_targets:
            self._reject("INVALID_TARGET", "การ์ดใบนี้เป็นเป้าหมายไม่ได้")
        self.battle.pending_effect.selected = cid

    def _confirm_effect(self):
        pending = self.battle.pending_effect
        cid = pending.selected
        if cid not in self.battle.pending_targets:
            self._reject("INVALID_TARGET", "เลือกเป้าหมายก่อนยืนยัน")
        self._commit_effect()
        getattr(self, REGISTRY[pending.effect.id].execute)(cid)

    def _cancel_effect(self):
        if self.battle.pending_effect.committed:
            self._reject("EFFECT_COMMITTED", "ความสามารถเริ่มทำงานแล้ว เลือกจบขั้นตอนที่เหลือได้")
        self._clear_pending("cancelled")

    def _finish_effect(self):
        pending = self.battle.pending_effect
        if not pending.committed:
            self._reject("EFFECT_NOT_COMMITTED", "ยืนยันหรือยกเลิกการเลือกก่อน")
        self._clear_pending("stopped")

    def _effect_gain(self):
        pending = self.battle.pending_effect
        self._commit_effect()
        self._gain(pending.effect.amount, pending.source_id)
        self._clear_pending()

    def _offer_effect_draw(self):
        self.battle.pending_targets = []
        self._state(State.EFFECT_RESOLUTION)

    def _draw_effect(self):
        pending = self.battle.pending_effect
        if pending.effect.id != "DRAW_CARDS" or not self.can_draw:
            self._reject("EFFECT_DRAW_UNAVAILABLE", "ไม่มีการ์ดให้จั่วเพิ่ม")
        self._commit_effect()
        self._draw("additional", "effect")
        self.battle.effect_draw_count += 1
        pending.remaining -= 1
        if not pending.remaining or not self.can_draw:
            self._clear_pending()

    def _after_target(self):
        pending = self.battle.pending_effect
        pending.remaining -= 1
        if pending.remaining:
            self._offer_targets()
        else:
            self._clear_pending()

    def _effect_destroy(self, cid):
        self._destroy(cid, self.battle.pending_effect.source_id, "effect")
        self._after_target()

    def _effect_double(self, cid):
        self.battle.doubled.add(cid)
        self.run.cards[cid].temporary_modifiers["double"] = 2
        self._event("POWER_DOUBLED", self.battle.pending_effect.source_id, cid, power=self._raw_power(cid))
        self._after_target()

    def _effect_copy(self, cid):
        pending = self.battle.pending_effect
        pending.effect = self.active_effect(cid)
        pending.remaining = pending.effect.amount
        pending.selected = ""
        self.battle.pending_targets = []
        self._event("EFFECT_COPIED", pending.source_id, cid, effect=pending.effect.id)
        self._start_pending()

    def _effect_reduce(self):
        battle, pending = self.battle, self.battle.pending_effect
        self._commit_effect()
        battle.difficulty_step = max(1, battle.difficulty_step - pending.effect.amount)
        battle.effective_difficulty = self.encounter_difficulty(battle.card_id, battle.difficulty_step)
        self._event("DIFFICULTY_REDUCED", pending.source_id, difficulty=battle.effective_difficulty)
        self._clear_pending()

    def _offer_sort(self):
        pending = self.battle.pending_effect
        pending.sort_cards = self.run.player_draw_pile[:pending.effect.amount]
        self._state(State.CARD_SORTING)

    def _set_sort_discard(self, cid):
        pending = self.battle.pending_effect
        if cid and cid not in pending.sort_cards:
            self._reject("INVALID_TARGET", "เลือกจากการ์ดที่เปิดดู")
        pending.sort_discard = cid
        pending.sort_order.clear()

    def _sort_next(self, cid):
        pending = self.battle.pending_effect
        if cid not in pending.sort_cards or cid == pending.sort_discard or cid in pending.sort_order:
            self._reject("INVALID_TARGET", "การ์ดใบนี้อยู่ในลำดับแล้วหรือกำลังจะถูกทิ้ง")
        pending.sort_order.append(cid)

    def _reset_sort(self):
        self.battle.pending_effect.sort_order.clear()

    def _confirm_sort(self):
        pending = self.battle.pending_effect
        needed = len(pending.sort_cards) - bool(pending.sort_discard)
        if len(pending.sort_order) != needed:
            self._reject("INPUT_INCOMPLETE", "จัดลำดับการ์ดที่เหลือให้ครบ")
        self._commit_effect()
        if pending.sort_discard:
            self._move(pending.sort_discard, "player_discard_pile")
        self.run.player_draw_pile[:needed] = pending.sort_order
        self._event("CARDS_SORTED", pending.source_id, pending.sort_discard, order=pending.sort_order[:])
        self._clear_pending()

    def _effect_exchange(self, cid):
        position = self.battle.active_cards.index(cid)
        placement = self.run.cards[cid].placement_type
        replacement = self._draw(placement, "exchange", position)
        if not replacement:
            self._clear_pending("draw_unavailable")
            return
        self._move(cid, "player_discard_pile")
        self._event("CARD_EXCHANGED", self.battle.pending_effect.source_id, cid, replacement=replacement)
        self._after_target()

    def _effect_bottom(self, cid):
        position = self.battle.active_cards.index(cid)
        replace = self.run.cards[cid].placement_type == "free"
        pile_ready = self._refill()
        self._move(cid, "player_draw_pile")
        self._event("CARD_MOVED_TO_BOTTOM", self.battle.pending_effect.source_id, cid)
        if replace and pile_ready:
            self._draw("free", "bottom_replacement", position)
        self._after_target()

    def target_preview(self, cid):
        effect = self.battle.pending_effect.effect.id
        name = self.display_name(cid)
        if effect == "DOUBLE_POWER":
            power = self._raw_power(cid)
            suffix = " · พลังติดลบเพิ่มขึ้น" if power < 0 else ""
            return f"{name} {power:+d} → {power * 2:+d}{suffix}"
        if effect == "DESTROY_CARD":
            return f"กำจัด {name} ถาวร และยกเลิกผลต่อเนื่องของใบนี้"
        if effect == "COPY_EFFECT":
            from .content import effect_text
            return effect_text(self.active_effect(cid))
        if effect == "MOVE_TO_BOTTOM":
            return f"ส่ง {name} ลงใต้กอง" + (" และจั่วทดแทนถ้ามีการ์ด" if self.run.cards[cid].placement_type == "free" else "")
        return f"เปลี่ยน {name} กับการ์ดใบใหม่ในตำแหน่งเดิม"
