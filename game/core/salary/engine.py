"""Command boundary, decks, money, encounter resolution and progression."""
from dataclasses import asdict
from random import Random

from .content import difficulty_for, load_content
from .effects import Effects
from .model import Card, CommandResult, Encounter, Event, Run, State


class Rejected(ValueError):
    """An unavailable command, before any game state mutation."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class Engine(Effects):
    COMMANDS = {
        "begin": ((State.OPENING_CINEMATIC,), "_begin"),
        "select_encounter": ((State.ENCOUNTER_SELECTION,), "_select_encounter"),
        "select_crisis": ((State.CRISIS_SELECTION,), "_select_crisis"),
        "draw_free_card": ((State.PLAYER_ACTION,), "_draw_free"),
        "draw_paid_card": ((State.PLAYER_ACTION,), "_draw_paid"),
        "activate_effect": ((State.PLAYER_ACTION,), "_activate_effect"),
        "select_target": ((State.EFFECT_TARGET_SELECTION,), "_select_target"),
        "confirm_effect": ((State.EFFECT_TARGET_SELECTION,), "_confirm_effect"),
        "cancel_target_selection": ((State.EFFECT_TARGET_SELECTION, State.CARD_SORTING, State.EFFECT_RESOLUTION), "_cancel_effect"),
        "draw_effect_card": ((State.EFFECT_RESOLUTION,), "_draw_effect"),
        "finish_effect": ((State.EFFECT_RESOLUTION, State.EFFECT_TARGET_SELECTION), "_finish_effect"),
        "set_sort_discard": ((State.CARD_SORTING,), "_set_sort_discard"),
        "sort_next": ((State.CARD_SORTING,), "_sort_next"),
        "reset_sort_order": ((State.CARD_SORTING,), "_reset_sort"),
        "confirm_sort_order": ((State.CARD_SORTING,), "_confirm_sort"),
        "end_encounter": ((State.PLAYER_ACTION,), "_end_encounter"),
        "resolve_choice": ((State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION), "_resolve_choice"),
        "toggle_counted_card": ((State.CRISIS_RESOLUTION,), "_toggle_counted"),
        "confirm_counted_cards": ((State.CRISIS_RESOLUTION,), "_confirm_counted"),
        "select_removal_card": ((State.CARD_REMOVAL_SELECTION,), "_toggle_removal"),
        "confirm_removal": ((State.CARD_REMOVAL_SELECTION,), "_confirm_removal"),
        "continue_result": ((State.ENCOUNTER_CLEANUP,), "_cleanup_encounter"),
        "continue_week": ((State.WEEK_TRANSITION,), "_offer_encounters"),
    }

    def __init__(self, seed, difficulty="normal", content=None):
        self.config, self.profiles, self.definitions = load_content() if content is None else content
        maximum = self.config["maximum_money"]
        starting = self.config["starting_money"] + self.profiles[difficulty]["starting_money_offset"]
        self.run = Run(difficulty, seed, min(maximum, max(0, starting)), maximum, Random(seed).getstate())
        self._setup()

    @property
    def battle(self):
        return self.run.current_encounter

    @property
    def profile(self):
        return self.profiles[self.run.difficulty_level]

    @property
    def encounter_weeks(self):
        steps = self.config.get("encounter_difficulty_steps")
        return len(steps) if steps else self.config["total_weeks"]

    def dispatch(self, command, *args):
        previous_state = self.run.current_state
        previous_money = self.run.current_money
        offset = len(self.run.events)
        handler = self.COMMANDS.get(command)
        try:
            if not handler or previous_state not in handler[0]:
                self._reject("INVALID_STATE", "คำสั่งนี้ใช้ไม่ได้ในสถานะปัจจุบัน")
            getattr(self, handler[1])(*args)
        except Rejected as error:
            return CommandResult(False, error.code, str(error), {}, ())
        changes = {}
        if previous_state != self.run.current_state:
            changes["current_state"] = self.run.current_state.value
        if previous_money != self.run.current_money:
            changes["current_money"] = self.run.current_money
        return CommandResult(True, "", "", changes, tuple(self.run.events[offset:]))

    @staticmethod
    def _reject(code, message):
        raise Rejected(code, message)

    def _event(self, kind, source="", target="", **payload):
        events = self.run.events
        events.append(Event(kind, len(events) + 1, source, target, payload))

    def _state(self, state):
        self.run.current_state = state

    def _shuffle(self, cards):
        generator = Random(0)
        generator.setstate(self.run.random_state)
        generator.shuffle(cards)
        self.run.random_state = generator.getstate()

    def _setup(self):
        groups = {kind: [] for kind in ("habit", "encounter", "crisis", "normal", "severe")}
        for definition in self.definitions.values():
            kind = definition.card_type
            if kind == "stress":
                kind = "severe" if "severe" in definition.tags else "normal"
            for number in range(1, definition.quantity + 1):
                cid = f"{definition.definition_id}:{number}"
                self.run.cards[cid] = Card(cid, definition.definition_id, "")
                groups[kind].append(cid)
        for cards in groups.values():
            self._shuffle(cards)
        self._event("GAME_STARTED", seed=self.run.seed, difficulty=self.run.difficulty_level)
        for cid in groups["habit"]:
            self._place(cid, "player_draw_pile")
        for cid in groups["encounter"]:
            self._place(cid, "encounter_draw_pile")
        for cid in groups["normal"] + groups["severe"]:
            self._place(cid, "stress_draw_pile")
        for index, cid in enumerate(groups["crisis"]):
            self._place(cid, "available_crises" if index < self.config["required_crisis_count"] else "unselected_crises")
        for _ in range(self.profile["starting_stress"]):
            self._introduce_stress()
        if self.run.player_discard_pile:
            for cid in self.run.player_discard_pile[:]:
                self._move(cid, "player_draw_pile")
            self._shuffle(self.run.player_draw_pile)
        self._state(State.OPENING_CINEMATIC)

    def definition(self, cid):
        return self.definitions[self.run.cards[cid].definition_id]

    def display_name(self, cid):
        definition = self.definition(cid)
        if definition.card_type == "encounter" and self.run.cards[cid].current_zone in (
            "player_draw_pile", "player_discard_pile", "active_cards", "destroyed_cards",
        ):
            return definition.reward_name
        return definition.name

    def card_kind(self, cid):
        kind = self.definition(cid).card_type
        if kind == "encounter" and self.run.cards[cid].current_zone in (
            "player_draw_pile", "player_discard_pile", "active_cards", "destroyed_cards",
        ):
            return "skill"
        return kind

    def _zone(self, zone):
        if zone == "active_cards":
            return self.battle.active_cards
        return getattr(self.run, zone)

    def _place(self, cid, zone, position=None):
        card = self.run.cards[cid]
        card.current_zone = zone
        if zone == "current_encounter":
            return
        pile = self._zone(zone)
        if position is None:
            pile.append(cid)
        else:
            pile.insert(position, cid)

    def _move(self, cid, zone, position=None):
        card = self.run.cards[cid]
        if card.current_zone != "current_encounter":
            self._zone(card.current_zone).remove(cid)
        if card.current_zone == "active_cards":
            card.placement_type = ""
            card.temporary_modifiers.clear()
        self._place(cid, zone, position)

    def _begin(self):
        self._offer_encounters()

    def _offer_encounters(self):
        run = self.run
        if run.completed_weeks >= self.encounter_weeks:
            self._offer_crises()
            return
        if not run.encounter_draw_pile and run.encounter_discard_pile:
            for cid in run.encounter_discard_pile[:]:
                self._move(cid, "encounter_draw_pile")
            self._shuffle(run.encounter_draw_pile)
            self._event("DECK_SHUFFLED", deck="encounter")
        self._fill_encounter_offer()
        if not run.encounter_offer:
            run.early_completion = True
            self._offer_crises()
            return
        self._state(State.ENCOUNTER_SELECTION)

    def _fill_encounter_offer(self):
        run = self.run
        for cid in run.encounter_draw_pile[:2 - len(run.encounter_offer)]:
            self._move(cid, "encounter_offer")
        if len(run.encounter_offer) == 1:
            skipped = [cid for cid in run.encounter_discard_pile if run.cards[cid].encounter_skipped is not False]
            if skipped:
                self._shuffle(skipped)
                self._move(skipped[0], "encounter_offer")
                self._event("DECK_SHUFFLED", deck="encounter", cards=len(skipped))

    def restore_pending_offer(self):
        """Fill a one-item choice from a save created before pair completion."""
        if self.run.current_state == State.ENCOUNTER_SELECTION and len(self.run.encounter_offer) == 1:
            self._fill_encounter_offer()

    def encounter_difficulty_step(self):
        week = self.run.current_week
        steps = self.config.get("encounter_difficulty_steps")
        return steps[min(week, len(steps)) - 1] if steps else week

    def encounter_difficulty(self, cid, step=None):
        current_step = self.encounter_difficulty_step()
        step = current_step if step is None else step
        modifier_week = self.run.current_week - (current_step - step)
        modifiers = self.profile["encounter_modifiers"]
        adjustment = modifiers[min(modifier_week, len(modifiers)) - 1]
        return max(0, difficulty_for(self.definition(cid), step) + adjustment)

    def _select_encounter(self, cid):
        if cid not in self.run.encounter_offer:
            self._reject("INVALID_ENCOUNTER", "เลือกเหตุการณ์ที่เปิดอยู่")
        self._state(State.ENCOUNTER_SETUP)
        for other in self.run.encounter_offer[:]:
            if other != cid:
                self.run.cards[other].encounter_skipped = True
                self._move(other, "encounter_discard_pile")
        self.run.cards[cid].encounter_skipped = False
        week = self.run.current_week
        definition = self.definition(cid)
        difficulty = self.encounter_difficulty(cid)
        step = self.encounter_difficulty_step()
        self._move(cid, "current_encounter")
        self.run.current_encounter = Encounter(cid, week, step, difficulty, difficulty, definition.free_draw)
        self._event("ENCOUNTER_SELECTED", cid, difficulty=difficulty, week=week)
        self._state(State.PLAYER_ACTION)

    def _offer_crises(self):
        if self.encounter_weeks < self.config["total_weeks"]:
            self.run.current_week = self.config["total_weeks"]
        if len(self.run.defeated_crises) >= self.config["required_crisis_count"]:
            self._state(State.VICTORY)
            self._event("GAME_WON", money=self.run.current_money, score=self.score)
        elif self.run.available_crises:
            self._state(State.CRISIS_SELECTION)
        else:
            self._fail("no_legal_action")

    @property
    def in_crisis(self):
        return bool(self.battle and self.definition(self.battle.card_id).card_type == "crisis")

    def crisis_preview(self, cid):
        if self.in_crisis and self.battle.card_id == cid:
            return self.battle.effective_difficulty, self.battle.free_draw_limit, self.battle.crisis_rule
        card = self.definition(cid)
        difficulty = card.difficulties[0]
        free_draw = card.free_draw
        rule = next(iter(card.effects), None)
        if rule and rule.id == "REMAINING_ENCOUNTERS":
            remaining = self.run.encounter_draw_pile + self.run.encounter_discard_pile + self.run.encounter_offer
            steps = self.config.get("encounter_difficulty_steps")
            final_step = steps[-1] if steps else self.encounter_weeks
            difficulty = sum(difficulty_for(self.definition(other), final_step) for other in remaining)
            free_draw = sum(self.definition(other).free_draw for other in remaining)
            difficulty += self.profile["crisis_modifier"]
            difficulty = min(difficulty, self.config.get("remaining_crisis_max_difficulty", difficulty))
            free_draw = min(free_draw, self.config.get("remaining_crisis_max_free_draw", free_draw))
            return max(0, difficulty), free_draw, rule
        elif rule and rule.id == "STRESS_SCALING":
            difficulty += self.run.stress_cards_introduced * rule.amount
        return max(0, difficulty + self.profile["crisis_modifier"]), free_draw, rule

    def _select_crisis(self, cid):
        if cid not in self.run.available_crises:
            self._reject("INVALID_CRISIS", "เลือกวิกฤตที่ยังไม่ได้ผ่าน")
        self._state(State.CRISIS_SETUP)
        difficulty, free_draw, rule = self.crisis_preview(cid)
        week = self.run.current_week
        self._move(cid, "current_encounter")
        self.run.current_encounter = Encounter(
            cid, week, week, max(0, self.definition(cid).difficulties[0] + self.profile["crisis_modifier"]),
            difficulty, free_draw, rule, self.run.stress_cards_introduced,
        )
        self._event("CRISIS_SELECTED", cid, difficulty=difficulty, free_draw=free_draw)
        self._state(State.PLAYER_ACTION)

    def _introduce_stress(self):
        if self.run.stress_draw_pile:
            cid = self.run.stress_draw_pile[0]
            self._move(cid, "player_discard_pile")
            self.run.stress_cards_introduced += 1
            self._event("STRESS_ADDED", cid)

    @property
    def can_draw(self):
        run = self.run
        return bool(run.player_draw_pile or run.player_discard_pile or run.stress_draw_pile)

    def _refill(self):
        run = self.run
        if run.player_draw_pile:
            return True
        if not self.can_draw:
            return False
        self._introduce_stress()
        for cid in run.player_discard_pile[:]:
            self._move(cid, "player_draw_pile")
        self._shuffle(run.player_draw_pile)
        run.deck_cycles += 1
        self._event("DECK_SHUFFLED", deck="player", cards=len(run.player_draw_pile), cycle=run.deck_cycles)
        self.battle.deck_exhausted = True
        return True

    def _draw(self, placement, cause, position=None):
        if not self._refill():
            return None
        cid = self.run.player_draw_pile[0]
        self._move(cid, "active_cards", position)
        self.run.cards[cid].placement_type = placement
        self.run.cards[cid].effect_used = cid in self.battle.used_effects
        self._event("CARD_DRAWN", cid, placement=placement, cause=cause)
        return cid

    @property
    def live_cards(self):
        if not self.battle:
            return []
        return [cid for cid in self.battle.active_cards if not self.run.cards[cid].is_destroyed]

    def has_effect(self, cid, effect_id):
        return any(effect.id == effect_id for effect in self.definition(cid).effects)

    @property
    def free_blocked(self):
        return any(
            self.run.cards[cid].placement_type == "free" and self.has_effect(cid, "STOP_FREE_DRAW")
            for cid in self.live_cards
        )

    @property
    def free_draw_remaining(self):
        return max(0, self.battle.free_draw_limit - self.battle.free_draw_used) if self.battle else 0

    @property
    def paid_draw_cost(self):
        cost = self.config["paid_draw_cost"]
        rule = self.battle.crisis_rule if self.battle else None
        return cost * rule.amount if rule and rule.id == "DOUBLE_DRAW_COST" else cost

    @property
    def can_draw_free(self):
        return bool(self.run.current_state == State.PLAYER_ACTION and self.free_draw_remaining and not self.free_blocked and self.can_draw)

    @property
    def first_free_draw_required(self):
        return self.config.get("require_first_free_draw", False) and self.can_draw_free and self.battle.free_draw_used == 0

    @property
    def can_draw_paid(self):
        return (
            self.run.current_state == State.PLAYER_ACTION
            and not self.first_free_draw_required
            and self.run.current_money >= self.paid_draw_cost
            and self.can_draw
        )

    def _draw_free(self):
        if not self.can_draw_free:
            self._reject("FREE_DRAW_UNAVAILABLE", "ใช้สิทธิ์ฟรีไม่ได้ในขณะนี้")
        self._draw("free", "free")
        self.battle.free_draw_used += 1

    def _draw_paid(self):
        if self.first_free_draw_required:
            self._reject("FIRST_FREE_DRAW_REQUIRED", "ใช้สิทธิ์ฟรีก่อนจ่ายเพิ่ม")
        if not self.can_draw_paid:
            self._reject("PAID_DRAW_UNAVAILABLE", "ใช้ชีวิตต่อไม่ได้")
        cid = self._draw("additional", "paid")
        self._spend(self.paid_draw_cost, "paid_draw", cid)
        self.run.paid_draws += 1
        self.battle.paid_draw_count += 1

    def _gain(self, amount, source):
        run = self.run
        actual = min(amount, run.maximum_money - run.current_money)
        run.current_money += actual
        run.total_money_earned += actual
        self._event("MONEY_GAINED", source, amount=actual, requested=amount, balance=run.current_money)

    def _spend(self, amount, reason, source):
        if not amount:
            return
        self.run.current_money -= amount
        self.run.total_money_spent += amount
        self._event("MONEY_SPENT", source, amount=amount, reason=reason, balance=self.run.current_money)

    def _destroy(self, cid, source, reason):
        card = self.run.cards[cid]
        card.is_destroyed = card.is_face_down = True
        card.temporary_modifiers.clear()
        if self.card_kind(cid) == "stress":
            self.run.stress_cards_destroyed += 1
        self._event("CARD_DESTROYED", source, cid, reason=reason)

    def _raw_power(self, cid):
        if self.run.cards[cid].is_destroyed:
            return 0
        definition = self.definition(cid)
        power = definition.base_power - sum(effect.amount for effect in definition.effects if effect.id == "NEGATIVE_POWER")
        return power * self.run.cards[cid].temporary_modifiers.get("double", 1)

    def _powers(self, require_choices=False):
        powers = {cid: self._raw_power(cid) for cid in self.live_cards}
        for source in self.live_cards:
            if not self.has_effect(source, "NULLIFY_HIGHEST_POWER"):
                continue
            highest = max(powers.values(), default=0)
            if highest <= 0:
                break
            choices = [cid for cid, power in powers.items() if power == highest]
            if len(choices) > 1 and choices and require_choices and self.battle.passive_choices.get(source) not in choices:
                return powers, (source, choices)
            chosen = self.battle.passive_choices.get(source)
            powers[chosen if chosen in choices else choices[0]] = 0
        return powers, None

    def effective_card_power(self, cid):
        return self._powers()[0].get(cid, 0)

    def half_count(self):
        live = self.live_cards
        stress = [cid for cid in live if self.card_kind(cid) == "stress"]
        eligible = [cid for cid in live if cid not in stress]
        slots = max(0, (len(live) + 1) // 2 - len(stress))
        return stress, eligible, slots

    def _global_power(self):
        rule = self.battle.crisis_rule
        return rule.amount * len(self.battle.active_cards) if rule and rule.id == "POWER_PER_ACTIVE_CARD" else 0

    @property
    def current_power(self):
        if not self.battle:
            return 0
        powers, _ = self._powers()
        rule = self.battle.crisis_rule
        if rule and rule.id == "HALF_CARDS_COUNT":
            stress, eligible, slots = self.half_count()
            chosen = self.battle.counted_choices[:]
            if len(chosen) < slots:
                chosen += sorted((cid for cid in eligible if cid not in chosen), key=powers.get, reverse=True)[:slots - len(chosen)]
            return sum(powers[cid] for cid in stress + chosen)
        return sum(powers.values()) + self._global_power()

    @property
    def passive_penalty(self):
        return sum(effect.amount for cid in self.live_cards for effect in self.definition(cid).effects if effect.id == "LOSE_MONEY")

    def _end_encounter(self):
        if self.first_free_draw_required:
            self._reject("FIRST_FREE_DRAW_REQUIRED", "ใช้สิทธิ์ฟรีหนึ่งครั้งก่อนสรุป")
        self._state(State.CRISIS_RESOLUTION if self.in_crisis else State.ENCOUNTER_RESOLUTION)
        self._resolution_step()

    def next_resolution_choice(self):
        """Return the choice required before the encounter can be scored."""
        _, pending = self._powers(require_choices=True)
        if pending:
            return pending
        rule = self.battle.crisis_rule
        if rule and rule.id == "HALF_CARDS_COUNT" and self.half_count()[2]:
            return "half_count", []
        return "", []

    def _resolution_step(self):
        battle = self.battle
        battle.resolution_input, battle.pending_targets = self.next_resolution_choice()
        if not battle.resolution_input:
            self._resolve()

    def _resolve_choice(self, cid):
        battle = self.battle
        if cid not in battle.pending_targets:
            self._reject("INVALID_TARGET", "เลือกผลที่มีพลังสูงสุด")
        source = battle.resolution_input
        battle.passive_choices[source] = cid
        self._event("POWER_NULLIFIED", source, cid)
        self._resolution_step()

    def _toggle_counted(self, cid):
        battle = self.battle
        if battle.resolution_input != "half_count":
            self._reject("INVALID_STATE", "ยังไม่ถึงขั้นเลือกผลที่จะนับ")
        _, eligible, slots = self.half_count()
        if cid not in eligible:
            self._reject("INVALID_TARGET", "ความเครียดจะถูกนับอัตโนมัติ")
        if cid in battle.counted_choices:
            battle.counted_choices.remove(cid)
        elif len(battle.counted_choices) < slots:
            battle.counted_choices.append(cid)
        else:
            self._reject("LIMIT_REACHED", "เลือกครบแล้ว")

    def _confirm_counted(self):
        if self.battle.resolution_input != "half_count" or len(self.battle.counted_choices) != self.half_count()[2]:
            self._reject("INPUT_INCOMPLETE", "เลือกผลให้ครบก่อน")
        self.battle.resolution_input = ""
        self._resolve()

    def resolution_totals(self):
        """Calculate the result with the current power and choices, without spending."""
        power = self.current_power
        shortfall = max(0, self.battle.effective_difficulty - power)
        passive = self.passive_penalty
        penalty = 0 if self.in_crisis else shortfall * self.config["money_per_point"]
        total = penalty + passive
        return {
            "power": power, "shortfall": shortfall, "penalty": penalty, "passive": passive,
            "total": total, "won": shortfall == 0 and total <= self.run.current_money,
        }

    def _resolve(self):
        run, battle = self.run, self.battle
        cid = battle.card_id
        totals = self.resolution_totals()
        shortfall, penalty, total = totals["shortfall"], totals["penalty"], totals["total"]
        battle.result = run.last_result = {
            "card_id": cid, "name": self.definition(cid).name, "difficulty": battle.effective_difficulty,
            **totals,
            "paid": 0, "crisis": self.in_crisis, "reward": "", "reward_money": 0,
        }
        if total > run.current_money:
            self._fail("unaffordable_penalty")
            return
        self._spend(penalty, "encounter_shortfall", cid)
        for source in self.live_cards:
            for effect in self.definition(source).effects:
                if effect.id == "LOSE_MONEY":
                    self._spend(effect.amount, "stress_penalty", source)
        battle.result["paid"] = total
        if self.in_crisis:
            if shortfall:
                self._fail("crisis_shortfall")
                return
            self._event("CRISIS_DEFEATED", cid, **battle.result)
        else:
            run.total_encounters_resolved += 1
            run.encounters_resolved_this_week += 1
            if shortfall:
                run.encounters_lost += 1
                battle.removal_budget = shortfall
                self._event("ENCOUNTER_LOST", cid, **battle.result)
                self._state(State.CARD_REMOVAL_SELECTION)
                return
            run.encounters_won += 1
            reward = self.definition(cid)
            battle.result["reward"] = reward.reward_name
            if reward.money_reward:
                before = run.current_money
                self._gain(reward.money_reward, cid)
                battle.result["reward_money"] = run.current_money - before
            self._event("ENCOUNTER_WON", cid, **battle.result)
        self._state(State.ENCOUNTER_CLEANUP)

    def removal_cost(self, cid):
        key = "stress_card_removal_cost" if self.card_kind(cid) == "stress" else "normal_card_removal_cost"
        return self.config[key]

    @property
    def removal_remaining(self):
        return self.battle.removal_budget - sum(map(self.removal_cost, self.battle.removal_selection))

    @property
    def removal_fee(self):
        return max(0, -self.removal_remaining) * self.config["money_per_point"]

    def _toggle_removal(self, cid):
        if cid not in self.live_cards:
            self._reject("INVALID_TARGET", "เลือกได้เฉพาะสิ่งที่ยังส่งผล")
        selected = self.battle.removal_selection
        if cid in selected:
            selected.remove(cid)
        else:
            selected.append(cid)

    def _confirm_removal(self, skip=False):
        if skip:
            self.battle.removal_selection.clear()
        fee = self.removal_fee
        if fee > self.run.current_money:
            self._reject("INSUFFICIENT_REMOVAL_FUNDS", "เงินไม่พอสำหรับแต้มลบที่เกินโควตา")
        battle = self.battle
        if fee:
            self._spend(fee, "removal_over_budget", battle.card_id)
            battle.result["removal_fee"] = fee
            battle.result["total"] += fee
            battle.result["paid"] += fee
        for cid in battle.removal_selection:
            self._destroy(cid, "", "loss_removal")
        battle.removal_selection.clear()
        battle.removal_budget = 0
        self._cleanup_encounter()

    def _clean_field(self):
        for cid in self.battle.active_cards[:]:
            card = self.run.cards[cid]
            self._move(cid, "destroyed_cards" if card.is_destroyed else "player_discard_pile")
        for cid in self.battle.used_effects:
            self.run.cards[cid].effect_used = False

    def _cleanup_encounter(self):
        run, battle = self.run, self.battle
        crisis = self.in_crisis
        cid = battle.card_id
        won = battle.result["won"]
        self._clean_field()
        if crisis:
            self._move(cid, "defeated_crises")
        else:
            self._move(cid, "player_discard_pile" if won else "encounter_discard_pile")
        run.current_encounter = None
        if crisis:
            self._offer_crises()
        elif not run.encounter_draw_pile:
            self._complete_week()
        else:
            self._offer_encounters()

    def _complete_week(self):
        run = self.run
        run.completed_weeks += 1
        summary = dict(week=run.current_week, encounters=run.encounters_resolved_this_week, money=run.current_money,
                       stress=run.stress_cards_introduced, deck_size=len(self.owned_cards))
        run.weekly_summaries.append(summary)
        self._event("WEEK_COMPLETED", **summary)
        run.current_week = min(run.current_week + 1, self.config["total_weeks"])
        run.encounters_resolved_this_week = 0
        self._state(State.WEEK_TRANSITION)

    def _fail(self, reason):
        run = self.run
        run.failure_reason = reason
        if self.battle:
            self._clean_field()
            self._move(self.battle.card_id, "available_crises" if self.in_crisis else "encounter_discard_pile")
            run.current_encounter = None
        self._state(State.GAME_OVER)
        self._event("GAME_OVER", reason=reason, money=run.current_money)

    @property
    def owned_cards(self):
        return self.run.player_draw_pile + self.run.player_discard_pile + self.live_cards

    @property
    def retained_stress(self):
        return sum(self.card_kind(cid) == "stress" for cid in self.owned_cards)

    @property
    def score(self):
        run = self.run
        score = self.config["score"]
        boss_week_completed = run.is_victory and self.encounter_weeks < self.config["total_weeks"]
        return (
            run.current_money // self.config["money_per_point"] * score["money"]
            + run.encounters_won * score["encounter"]
            + run.crises_defeated * score["crisis"]
            + (run.completed_weeks + boss_week_completed) * score["week"]
            + run.stress_cards_destroyed * score["stress_destroyed"]
            + self.retained_stress * score["stress_retained"]
        )

    @property
    def ending_tier(self):
        if not self.run.is_victory:
            return ""
        return next(tier for minimum, tier in self.config["ending_tiers"] if self.run.current_money >= minimum)

    def snapshot(self):
        """Structured copy for diagnostics and save/load tests."""
        return asdict(self.run)

    def validate(self):
        """Verify accounting, zone ownership and saved engine invariants."""
        run = self.run
        zones = (
            "player_draw_pile", "player_discard_pile", "encounter_draw_pile", "encounter_discard_pile",
            "stress_draw_pile", "available_crises", "defeated_crises", "unselected_crises",
            "destroyed_cards", "encounter_offer",
        )
        indexed = {}
        for name in zones + ("active_cards", "current_encounter"):
            if name in ("active_cards", "current_encounter") and not self.battle:
                continue
            cards = [self.battle.card_id] if name == "current_encounter" else self._zone(name)
            for cid in cards:
                if cid in indexed or cid not in run.cards or run.cards[cid].current_zone != name:
                    raise ValueError(f"Inconsistent card location: {cid} in {name}")
                indexed[cid] = name
        if set(indexed) != set(run.cards):
            raise ValueError("Unplaced card")
        if type(run.current_money) is not int or not 0 <= run.current_money <= run.maximum_money:
            raise ValueError("Invalid money")
        if not 1 <= run.current_week <= self.config["total_weeks"]:
            raise ValueError("Invalid week")
        if run.encounters_won + run.encounters_lost != run.total_encounters_resolved:
            raise ValueError("Invalid encounter accounting")
        for cid, card in run.cards.items():
            if card.is_destroyed != card.is_face_down or (
                (card.current_zone == "destroyed_cards" and not card.is_destroyed)
                or (card.is_destroyed and card.current_zone not in ("active_cards", "destroyed_cards"))
            ):
                raise ValueError(f"Invalid destruction flags: {cid}")
        return True
