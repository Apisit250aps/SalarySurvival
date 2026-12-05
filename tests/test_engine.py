"""Regression tests for rules, effect sequencing, persistence and complete runs."""
from collections import Counter
import pickle
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game" / "core"))

from salary.content import load_content
from salary.engine import Engine
from salary.model import State
from scripts.simulate import play


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.g = Engine(120)
        self.r = self.g.run

    def action(self, command, *args):
        result = self.g.dispatch(command, *args)
        self.assertTrue(result.success, result)
        self.assertTrue(self.g.validate())
        return result

    def denied(self, command, *args):
        before = self.g.snapshot()
        result = self.g.dispatch(command, *args)
        self.assertFalse(result.success)
        self.assertEqual(before, self.g.snapshot())
        return result.error_code

    def battle(self, encounter=None):
        self.action("begin")
        if encounter and encounter not in self.r.encounter_offer:
            self.g._move(encounter, "encounter_offer")
        self.action("select_encounter", encounter or self.r.encounter_offer[0])
        return self.g.battle

    def crisis(self, name):
        cid = name + ":1"
        if cid not in self.r.available_crises:
            self.g._move(self.r.available_crises[1], "unselected_crises")
            self.g._move(cid, "available_crises")
        self.r.completed_weeks = self.g.encounter_weeks
        self.r.current_week = self.g.config["total_weeks"]
        self.action("begin")
        self.action("select_crisis", cid)
        return self.g.battle

    def put(self, *names, placement="additional"):
        cards = []
        for name in names:
            cid = name if ":" in name else name + ":1"
            self.g._move(cid, "active_cards")
            self.r.cards[cid].placement_type = placement
            cards.append(cid)
        self.g.validate()
        return cards

    def empty_player(self, *, discard=True, stress=False):
        for cid in self.r.player_draw_pile[:]:
            self.g._move(cid, "player_discard_pile" if discard else "active_cards")
            if not discard:
                self.r.cards[cid].placement_type = "additional"
        if stress:
            for cid in self.r.stress_draw_pile[:]:
                self.g._move(cid, "active_cards")
                self.r.cards[cid].placement_type = "additional"

    def target(self, source, target):
        self.action("activate_effect", source)
        self.action("select_target", target)
        self.action("confirm_effect")

    def draw_first(self, card="routine:1"):
        self.g._move(card, "player_draw_pile", 0)
        self.action("draw_free_card")

    def test_setup_counts_identity_stress_order_and_crises(self):
        self.assertTrue(self.g.validate())
        self.assertEqual((len(self.r.player_draw_pile), len(self.r.encounter_draw_pile),
                          len(self.r.stress_draw_pile), len(self.r.available_crises)), (18, 30, 11, 2))
        severe = ["severe" in self.g.definition(cid).tags for cid in self.r.stress_draw_pile]
        self.assertEqual(severe, [False] * 8 + [True] * 3)
        self.assertEqual(self.r.current_money, 3000)
        self.assertEqual(Engine(120, "easy").run.current_money, 3600)
        self.assertEqual(Engine(120, "hard").run.stress_cards_introduced, 1)
        self.assertEqual(Engine(120, "expert").run.stress_cards_introduced, 2)

    def test_encounter_catalog_matches_reference_distribution(self):
        cards = [self.g.definition(cid) for cid in self.r.encounter_draw_pile]
        self.assertEqual(Counter((card.free_draw, card.difficulties) for card in cards), {
            (1, (0, 1, 3)): 10,
            (2, (1, 3, 6)): 8,
            (3, (2, 5, 8)): 6,
            (4, (4, 7, 11)): 4,
            (5, (5, 9, 14)): 2,
        })
        self.assertEqual(Counter(card.base_power for card in cards), {0: 10, 1: 6, 2: 8, 3: 4, 4: 2})
        self.assertEqual(Counter((card.free_draw, card.base_power) for card in cards), {
            (1, 0): 10, (2, 1): 6, (2, 2): 2, (3, 2): 6, (4, 3): 4, (5, 4): 2,
        })
        self.assertEqual(Counter((effect.id, effect.amount) for card in cards for effect in card.effects), {
            ("GAIN_MONEY", 150): 5,
            ("DESTROY_CARD", 1): 4,
            ("EXCHANGE_CARD", 1): 2,
            ("EXCHANGE_CARD", 2): 2,
            ("DRAW_CARDS", 1): 2,
            ("DRAW_CARDS", 2): 2,
            ("MOVE_TO_BOTTOM", 1): 2,
            ("SORT_TOP_CARDS", 3): 2,
            ("DOUBLE_POWER", 1): 2,
            ("COPY_EFFECT", 1): 2,
            ("REDUCE_DIFFICULTY_STEP", 1): 1,
        })
        for name in ("flash", "bogo"):
            card = self.g.definitions[name]
            self.assertEqual((card.base_power, card.effects), (4, ()))
        for name in ("shipping", "inflation"):
            card = self.g.definitions[name]
            self.assertEqual(card.base_power, 0)
            self.assertEqual([(effect.id, effect.amount) for effect in card.effects], [("EXCHANGE_CARD", 2)])

    def test_crisis_catalog_matches_printed_targets_and_draws(self):
        cards = [card for card in self.g.definitions.values() if card.card_type == "crisis"]
        self.assertEqual(sorted((card.difficulties[0], card.free_draw) for card in cards if not card.effects),
                         [(20, 6), (25, 7), (30, 8), (35, 9), (40, 10)])
        self.assertEqual({card.effects[0].id: (card.difficulties[0], card.free_draw) for card in cards if card.effects}, {
            "DOUBLE_DRAW_COST": (16, 7), "HALF_CARDS_COUNT": (22, 9), "POWER_PER_ACTIVE_CARD": (52, 10),
            "STRESS_SCALING": (0, 5), "REMAINING_ENCOUNTERS": (0, 0),
        })

    def test_legacy_save_allows_paid_draw_before_free(self):
        del self.g.config["require_first_free_draw"]
        self.battle()
        self.reload()
        self.assertEqual(len(self.r.encounter_discard_pile), 1)
        first = self.r.player_draw_pile[0]
        self.assertFalse(self.g.first_free_draw_required)
        self.action("draw_paid_card")
        self.assertEqual(self.r.current_money, 2850)
        self.assertEqual(self.r.cards[first].placement_type, "additional")
        self.assertEqual(self.g.battle.free_draw_used, 0)
        self.action("draw_free_card")
        self.assertEqual(self.g.battle.free_draw_used, 1)
        self.assertEqual(self.r.current_money, 2850)

    def test_last_card_only_refills_on_next_draw(self):
        b = self.battle("bbq:1")
        survivor = self.r.player_draw_pile[0]
        for cid in self.r.player_draw_pile[1:]:
            self.g._move(cid, "player_discard_pile")
        discarded = set(self.r.player_discard_pile)
        stress = self.r.stress_draw_pile[0]
        self.action("draw_free_card")
        self.assertEqual(self.r.deck_cycles, 0)
        self.action("draw_free_card")
        self.assertEqual(self.r.deck_cycles, 1)
        self.assertEqual(self.r.stress_cards_introduced, 1)
        self.assertEqual(set(self.r.player_draw_pile) | {b.active_cards[-1]}, discarded | {stress})
        self.assertNotIn(survivor, self.r.player_draw_pile)

    def test_refill_ignores_destroyed_and_can_finish_with_empty_stress(self):
        b = self.battle()
        source, victim = self.put("bbq", "coffee")
        self.target(source, victim)
        self.empty_player(stress=True)
        self.action("draw_free_card")
        self.assertEqual(self.r.deck_cycles, 1)
        self.assertNotIn(victim, self.r.player_draw_pile)
        self.assertIn(victim, b.active_cards)
        self.assertEqual(self.r.stress_cards_introduced, 0)

    def test_empty_all_player_piles_does_not_charge_or_shuffle(self):
        self.battle()
        self.empty_player(discard=False, stress=True)
        self.denied("draw_paid_card")
        self.denied("draw_free_card")
        self.assertEqual(self.r.deck_cycles, 0)

    def test_optional_cost_rejected_at_zero_and_zero_can_win(self):
        b = self.battle("rain:1")
        self.assertEqual(b.effective_difficulty, 0)
        self.assertEqual(self.denied("end_encounter"), "FIRST_FREE_DRAW_REQUIRED")
        self.assertEqual(self.denied("draw_paid_card"), "FIRST_FREE_DRAW_REQUIRED")
        self.r.current_money = 0
        self.draw_first()
        self.assertFalse(self.g.first_free_draw_required)
        self.assertEqual(self.denied("draw_paid_card"), "PAID_DRAW_UNAVAILABLE")
        self.action("end_encounter")
        self.assertEqual(b.result["power"], 0)
        self.assertTrue(b.result["won"])
        self.action("continue_result")
        self.assertFalse(self.r.is_game_over)

    def test_shortfall_and_passives_charge_once_then_removal(self):
        b = self.battle("bbq:1")
        weak, stress, cash = self.put("coffee", "sleepy", "snack_stress")
        self.draw_first()
        self.action("end_encounter")
        self.assertEqual(b.result["power"], -2)
        self.assertEqual(b.removal_budget, 4)
        self.assertEqual(b.result["total"], 4 * 150 + 150)
        self.assertEqual(self.r.current_money, 2250)
        self.denied("end_encounter")
        self.action("select_removal_card", stress)
        self.assertEqual(self.g.removal_remaining, 2)
        self.action("select_removal_card", cash)
        self.assertEqual(self.g.removal_fee, 0)
        self.action("confirm_removal")
        self.assertIn(weak, self.r.player_discard_pile)
        self.assertIn(stress, self.r.destroyed_cards)
        self.assertIn("bbq:1", self.r.encounter_discard_pile)
        self.assertEqual(self.r.stress_cards_destroyed, 2)

    def test_removal_overflow_requires_cash_before_destroying(self):
        self.battle("bbq:1")
        self.r.current_money = 450
        self.draw_first()
        cards = ["routine:1", *self.put("routine:2", "routine:3", "routine:4")]
        self.action("end_encounter")
        self.assertEqual(self.r.current_money, 150)
        for cid in cards:
            self.action("select_removal_card", cid)
        self.assertEqual(self.g.removal_fee, 300)
        self.assertEqual(self.denied("confirm_removal"), "INSUFFICIENT_REMOVAL_FUNDS")

        self.action("select_removal_card", cards[-1])
        self.assertEqual(self.g.removal_fee, 150)
        self.action("confirm_removal")
        self.assertEqual(self.r.current_money, 0)
        self.assertEqual(self.r.last_result["removal_fee"], 150)
        self.assertEqual(self.r.last_result["paid"], 450)
        self.assertTrue(set(cards[:3]).issubset(self.r.destroyed_cards))
        self.assertIn(cards[-1], self.r.player_discard_pile)
        self.denied("confirm_removal")

    def test_unaffordable_penalty_is_atomic_and_terminal(self):
        self.battle("bbq:1")
        self.r.current_money = 100
        self.draw_first()
        self.action("end_encounter")
        self.assertTrue(self.r.is_game_over)
        self.assertEqual(self.r.failure_reason, "unaffordable_penalty")
        self.assertEqual(self.r.current_money, 100)
        self.assertEqual(self.r.last_result["paid"], 0)
        self.denied("continue_result")

    def test_reward_only_enters_its_one_player_zone(self):
        b = self.battle("bbq:1")
        self.draw_first()
        self.put("cook", "curry")
        self.action("end_encounter")
        self.assertGreater(b.result["power"], b.effective_difficulty)
        self.action("continue_result")
        self.assertEqual(self.g.card_kind("bbq:1"), "skill")
        self.assertEqual(self.r.player_discard_pile.count("bbq:1"), 1)
        self.assertNotIn("bbq:1", self.r.encounter_draw_pile)

    def test_gain_respects_cap_and_destroy_does_not_revoke_it(self):
        self.battle()
        source, destroy = self.put("side_job", "latte")
        self.r.current_money = 3500
        self.action("activate_effect", source)
        self.denied("activate_effect", source)
        self.target(destroy, source)
        self.assertTrue(self.r.cards[source].is_face_down)
        self.assertEqual(self.r.current_money, 3600)
        self.assertEqual(self.r.total_money_earned, 100)

    def test_draw_effect_refills_then_can_stop_before_limit(self):
        b = self.battle()
        (source,) = self.put("late")
        self.empty_player()
        self.action("activate_effect", source)
        self.denied("end_encounter")
        self.action("draw_effect_card")
        self.assertEqual((self.r.deck_cycles, b.free_draw_used, b.effect_draw_count), (1, 0, 1))
        self.assertEqual(b.pending_effect.remaining, 1)
        self.denied("cancel_target_selection")
        self.action("finish_effect")
        self.assertIn(source, b.used_effects)

    def test_destroy_revokes_passive_and_excludes_target(self):
        self.battle()
        destroy, cost, exchange = self.put("latte", "retail_stress", "mall")
        self.assertEqual(self.g.passive_penalty, 300)
        self.target(destroy, cost)
        self.assertEqual(self.g.passive_penalty, 0)
        self.action("activate_effect", exchange)
        self.denied("select_target", cost)

    def test_double_positive_negative_and_no_stack(self):
        self.battle("rain:1")
        source, source2, positive, negative = self.put("birthday", "department", "cook", "coffee")
        self.target(source, positive)
        self.assertEqual(self.g.effective_card_power(positive), 4)
        self.action("activate_effect", source2)
        self.denied("select_target", positive)
        self.action("select_target", negative)
        self.assertIn("ติดลบ", self.g.target_preview(negative))
        self.action("confirm_effect")
        self.assertEqual(self.g.effective_card_power(negative), -2)

    def test_copy_can_use_spent_source_and_never_recurse(self):
        self.battle()
        copy, copy2, source = self.put("wedding", "fuel", "side_job")
        self.r.current_money = 2500
        self.action("activate_effect", source)
        self.action("activate_effect", copy)
        self.denied("select_target", copy2)
        self.action("select_target", source)
        self.action("confirm_effect")
        self.assertEqual(self.r.current_money, 3100)
        self.assertTrue(self.r.cards[source].effect_used)
        self.denied("activate_effect", copy)

    def test_copy_targeting_uses_copy_card_as_source(self):
        b = self.battle()
        copy, destroy, passive = self.put("wedding", "latte", "give_up")
        self.target(copy, destroy)
        self.assertEqual(b.pending_effect.effect.id, "DESTROY_CARD")
        self.denied("select_target", copy)
        self.action("select_target", passive)
        self.action("confirm_effect")
        self.assertTrue(self.r.cards[passive].is_destroyed)
        self.assertFalse(self.r.cards[destroy].effect_used)

    def test_reduce_stops_at_first_stage_without_altering_quota(self):
        self.r.current_week = 2
        b = self.battle("bbq:1")
        (source,) = self.put("trip")
        free = b.free_draw_limit
        self.action("activate_effect", source)
        self.assertFalse(self.g._effect_can_reduce())
        self.assertEqual((b.base_difficulty, b.effective_difficulty, b.free_draw_limit, self.r.current_week),
                         (5, 2, free, 2))

    def test_reduce_in_week_three_starts_from_the_last_printed_stage(self):
        self.r.current_week = 3
        battle = self.battle("bbq:1")
        (source,) = self.put("trip")
        self.assertEqual((battle.difficulty_step, battle.effective_difficulty), (3, 8))
        self.action("activate_effect", source)
        self.assertEqual((battle.difficulty_step, battle.effective_difficulty, self.r.current_week), (2, 5, 3))

    def test_reduce_cannot_activate_in_crisis(self):
        self.crisis("rent")
        (one,) = self.put("trip")
        self.denied("activate_effect", one)

    def test_sort_uses_only_existing_top_and_saves_mid_order(self):
        self.battle()
        (source,) = self.put("cod")
        for cid in self.r.player_draw_pile[2:]:
            self.g._move(cid, "player_discard_pile")
        first, second = self.r.player_draw_pile
        self.action("activate_effect", source)
        self.action("set_sort_discard", first)
        self.denied("confirm_sort_order")
        self.action("sort_next", second)
        self.reload()
        self.action("confirm_sort_order")
        self.assertEqual(self.r.player_draw_pile, [second])
        self.assertIn(first, self.r.player_discard_pile)
        self.assertEqual(self.r.deck_cycles, 0)

    def test_sort_without_discard_changes_actual_draw_order(self):
        self.battle()
        (source,) = self.put("cod")
        first_three = self.r.player_draw_pile[:3]
        self.action("activate_effect", source)
        for cid in reversed(first_three):
            self.action("sort_next", cid)
        self.action("confirm_sort_order")
        self.assertEqual(self.r.player_draw_pile[:3], list(reversed(first_three)))
        self.action("draw_free_card")
        self.assertEqual(self.g.battle.active_cards[-1], first_three[-1])

    def test_exchange_source_and_replacement_keep_slot_without_extra_quota(self):
        b = self.battle("bbq:1")
        source, stable = self.put("shipping", "cook", placement="free")
        replacement = self.r.player_draw_pile[0]
        self.target(source, source)
        self.assertEqual(b.active_cards, [replacement, stable])
        self.assertEqual(self.r.cards[replacement].placement_type, "free")
        self.assertFalse(self.r.cards[replacement].effect_used)
        self.assertIn(source, self.r.player_discard_pile)
        self.action("select_target", replacement)
        self.action("confirm_effect")
        self.assertIn(replacement, self.r.player_discard_pile)
        self.assertEqual(b.free_draw_used, 0)

    def test_bottom_free_gets_replacement_and_additional_does_not(self):
        b = self.battle()
        first, second, additional = self.put("car", "loan", "coffee")
        (free,) = self.put("routine", placement="free")
        replacement = self.r.player_draw_pile[0]
        self.target(first, free)
        self.assertEqual(b.active_cards[-1], replacement)
        self.assertEqual(self.r.cards[replacement].placement_type, "free")
        self.assertEqual(self.r.player_draw_pile[-1], free)
        self.target(second, additional)
        self.assertEqual(len(b.active_cards), 3)
        self.assertEqual(self.r.player_draw_pile[-1], additional)
        self.assertEqual(b.free_draw_used, 0)

    def test_bottom_when_no_replacement_does_not_draw_it_back(self):
        self.battle()
        (source,) = self.put("car")
        (free,) = self.put("routine", placement="free")
        self.empty_player(discard=False, stress=True)
        self.target(source, free)
        self.assertEqual(self.r.player_draw_pile, [free])
        self.assertNotIn(free, self.g.battle.active_cards)

    def test_stop_free_only_in_free_zone_and_recovers_after_exchange(self):
        self.battle("rain:1")
        (blocker,) = self.put("give_up", placement="free")
        (exchange,) = self.put("mall")
        self.assertTrue(self.g.free_blocked)
        self.denied("draw_free_card")
        self.action("draw_paid_card")
        self.target(exchange, blocker)
        self.assertFalse(self.g.free_blocked)
        self.put(blocker)
        self.assertFalse(self.g.free_blocked)
        self.action("draw_free_card")

    def test_multiple_nullifiers_after_double_prompt_for_each_tie(self):
        b = self.battle("rain:1")
        doubler, cook, bonus, bus, curry, lunchbox, first, second = self.put(
            "birthday", "cook", "bbq", "bus", "curry", "lunchbox", "brain_fog:1", "brain_fog:2"
        )
        self.draw_first()
        self.target(doubler, bus)
        self.action("end_encounter")
        self.assertEqual(set(b.pending_targets), {cook, bus, bonus})
        self.action("resolve_choice", bus)
        self.assertEqual(set(b.pending_targets), {cook, bonus})
        self.action("resolve_choice", cook)
        self.assertEqual(b.result["power"], 4)
        self.assertTrue(b.result["won"])

    def test_week_one_has_fifteen_pairs_and_week_two_fills_the_eighth_pair(self):
        self.action("begin")
        first_week = set()
        for _ in range(15):
            self.assertEqual(self.r.current_week, 1)
            self.assertEqual(len(self.r.encounter_offer), 2)
            first_week.update(self.r.encounter_offer)
            self.win_current_offer()
        self.assertEqual(len(first_week), 30)
        self.assertEqual((self.r.current_state, self.r.completed_weeks), (State.WEEK_TRANSITION, 1))
        self.assertEqual(len(self.r.encounter_discard_pile), 15)

        self.action("continue_week")
        for _ in range(7):
            self.assertEqual(self.r.current_week, 2)
            self.assertEqual(len(self.r.encounter_offer), 2)
            last_in_pile = self.r.encounter_draw_pile[-1]
            self.win_current_offer()
        self.assertEqual(len(self.r.encounter_offer), 2)
        self.assertEqual(self.r.encounter_offer[0], last_in_pile)
        self.assertEqual(self.r.encounter_draw_pile, [])
        self.assertEqual(len(self.r.encounter_discard_pile), 6)
        self.win_current_offer()
        self.assertEqual((self.r.current_state, self.r.completed_weeks), (State.WEEK_TRANSITION, 2))
        self.assertEqual([entry["encounters"] for entry in self.r.weekly_summaries], [15, 8])

    def win_current_offer(self):
        self.action("select_encounter", self.r.encounter_offer[0])
        self.g.battle.effective_difficulty = 0
        self.draw_first("cook:1")
        self.action("end_encounter")
        self.assertTrue(self.g.battle.result["won"])
        self.action("continue_result")

    def test_player_refills_add_stress_without_advancing_the_week(self):
        b = self.battle("rain:1")
        self.r.encounters_resolved_this_week = 3
        self.empty_player()
        self.action("draw_free_card")
        self.empty_player()
        self.action("draw_paid_card")
        self.assertEqual(self.r.deck_cycles, 2)
        self.action("end_encounter")
        self.action("confirm_removal" if b.result["shortfall"] else "continue_result")
        self.assertEqual((self.r.stress_cards_introduced, self.r.completed_weeks), (2, 0))

    def test_last_offer_can_stand_alone_when_nothing_is_left_to_fill_it(self):
        for cid in self.r.encounter_draw_pile[1:]:
            self.g._move(cid, "player_discard_pile")
        self.action("begin")
        self.assertEqual(len(self.r.encounter_offer), 1)
        self.win_current_offer()
        self.assertEqual(self.r.current_state, State.WEEK_TRANSITION)
        self.action("continue_week")
        self.assertEqual(self.r.current_state, State.CRISIS_SELECTION)
        self.assertTrue(self.r.early_completion)

    def test_odd_offer_uses_a_skipped_situation_and_keeps_a_failed_one_in_reserve(self):
        self.battle("bbq:1")
        skipped = set(self.r.encounter_discard_pile)
        for cid in self.r.encounter_draw_pile[1:]:
            self.g._move(cid, "player_discard_pile")
        last = self.r.encounter_draw_pile[0]
        self.draw_first()
        self.action("end_encounter")
        self.action("confirm_removal")
        self.assertEqual(self.r.encounter_offer[0], last)
        self.assertIn(self.r.encounter_offer[1], skipped)
        self.assertIn("bbq:1", self.r.encounter_discard_pile)

    def test_legacy_single_offer_is_completed_once_on_load(self):
        self.action("begin")
        original, spare = self.r.encounter_offer
        self.g._move(spare, "encounter_discard_pile")
        for cid in self.r.encounter_draw_pile[:]:
            self.g._move(cid, "player_discard_pile")
        self.reload()
        self.g.restore_pending_offer()
        self.assertEqual(self.r.encounter_offer, [original, spare])
        first = self.g.snapshot()
        self.g.restore_pending_offer()
        self.assertEqual(self.g.snapshot(), first)

    def test_last_pair_of_week_three_enters_boss_week_four(self):
        self.r.current_week = 3
        self.r.completed_weeks = self.r.current_week - 1
        for cid in self.r.encounter_draw_pile[2:]:
            self.g._move(cid, "encounter_discard_pile")
        self.action("begin")
        self.win_current_offer()
        self.assertEqual(self.r.current_state, State.WEEK_TRANSITION)
        self.action("continue_week")
        self.assertEqual(self.r.current_state, State.CRISIS_SELECTION)
        self.assertEqual((self.r.completed_weeks, self.r.current_week), (3, 4))
        self.assertEqual(self.r.encounter_offer, [])
        self.assertEqual([summary["week"] for summary in self.r.weekly_summaries], [3])
        self.assertTrue(self.r.encounter_discard_pile)

    def test_legacy_save_keeps_its_four_encounter_weeks(self):
        self.g.config["encounter_difficulty_steps"] = [1, 1, 2, 3]
        self.r.current_week = 3
        self.r.completed_weeks = 2
        for cid in self.r.encounter_draw_pile[2:]:
            self.g._move(cid, "encounter_discard_pile")
        self.action("begin")
        self.reload()
        self.win_current_offer()
        self.action("continue_week")
        self.assertEqual((self.r.current_week, self.r.current_state), (4, State.ENCOUNTER_SELECTION))
        self.assertEqual(self.g.encounter_difficulty_step(), 3)

    def test_exhausted_encounters_trigger_early_crises(self):
        for cid in self.r.encounter_draw_pile[:]:
            self.g._move(cid, "player_discard_pile")
        self.action("begin")
        self.assertEqual(self.r.current_state, State.CRISIS_SELECTION)
        self.assertTrue(self.r.early_completion)
        self.assertEqual(self.r.completed_weeks, 0)
        self.assertEqual(self.r.current_week, 4)

    def test_crisis_cost_and_failed_crisis_are_terminal(self):
        self.crisis("illness")
        self.assertEqual(self.g.paid_draw_cost, 300)
        self.assertEqual(self.denied("end_encounter"), "FIRST_FREE_DRAW_REQUIRED")
        self.draw_first()
        self.action("draw_paid_card")
        self.assertEqual(self.r.current_money, 2700)
        self.action("end_encounter")
        self.assertTrue(self.r.is_game_over)
        self.assertEqual(self.r.failure_reason, "crisis_shortfall")
        self.assertEqual(self.r.last_result["penalty"], 0)

    def test_half_count_rounds_up_and_enforces_stress_first(self):
        self.crisis("broken_phone")
        self.draw_first("sleepy:1")
        cost, *normal = self.put("snack_stress", "cook", "bus", "curry", "lunchbox", "routine")
        stress = "sleepy:1"
        self.assertEqual(self.g.half_count(), ([stress, cost], normal, 2))
        self.action("end_encounter")
        self.denied("toggle_counted_card", stress)
        self.action("toggle_counted_card", normal[0])
        self.denied("confirm_counted_cards")
        self.action("toggle_counted_card", normal[1])
        self.action("confirm_counted_cards")
        self.assertEqual(self.r.last_result["power"], 2)
        self.assertEqual(self.r.last_result["passive"], 150)

    def test_half_counts_all_stress_when_above_quota(self):
        self.crisis("broken_phone")
        self.draw_first("sleepy:1")
        self.put("insomnia:1", "insomnia:2", "cook")
        self.assertEqual(self.g.half_count()[2], 0)
        self.action("end_encounter")
        self.assertEqual(self.r.last_result["power"], -5)

    def test_power_per_active_includes_face_down_cards(self):
        self.crisis("late_work")
        source, other = self.put("bbq", "coffee")
        self.target(source, other)
        self.assertEqual(self.g.current_power, self.g.definition(source).base_power + 2)

    def test_stress_scaling_snapshots_lifetime_stress(self):
        self.r.stress_cards_introduced = 4
        self.r.stress_cards_destroyed = 2
        b = self.crisis("body")
        self.assertEqual((b.effective_difficulty, b.free_draw_limit), (8, 5))
        self.empty_player()
        self.action("draw_free_card")
        self.assertEqual(self.r.stress_cards_introduced, 5)
        self.assertEqual(b.stress_snapshot, 4)
        self.assertEqual(b.effective_difficulty, 8)
        self.assertEqual(self.g.crisis_preview(b.card_id)[:2], (8, b.free_draw_limit))
        self.assertEqual(self.r.completed_weeks, 3)

    def test_remaining_encounters_sum_red_targets_and_free_draws(self):
        for cid in self.r.encounter_draw_pile[:-1]:
            self.g._move(cid, "player_discard_pile")
        last = self.r.encounter_draw_pile[0]
        self.g._move(last, "encounter_discard_pile")
        diff, free, _ = self.g.crisis_preview("delayed_pay:1")
        self.assertEqual((diff, free), (self.g.definition(last).difficulties[-1], self.g.definition(last).free_draw))
        self.g._move(last, "player_discard_pile")
        self.assertEqual(self.g.crisis_preview("delayed_pay:1")[:2], (0, 0))
        fresh = Engine(120)
        self.assertEqual(fresh.crisis_preview("delayed_pay:1")[:2], (198, 70))
        fresh.config.update(remaining_crisis_max_difficulty=16, remaining_crisis_max_free_draw=10)
        self.assertEqual(fresh.crisis_preview("delayed_pay:1")[:2], (16, 10))
        battle = self.crisis("delayed_pay")
        self.assertFalse(self.g.first_free_draw_required)
        self.action("end_encounter")
        self.assertTrue(battle.result["won"])

    def test_first_crisis_is_not_victory_second_can_win_at_zero(self):
        one = "rent:1"
        first = self.crisis("rent")
        second = self.r.available_crises[0]
        self.r.current_money = 0
        self.draw_first("cook:1")
        self.put("flash", "bogo", "car", "trip", "urgent_ride", "weekend", "bbq", "phone")
        self.action("end_encounter")
        self.assertTrue(first.result["won"])
        self.action("continue_result")
        self.assertEqual(self.r.defeated_crises, [one])
        self.assertEqual(self.r.current_state, State.CRISIS_SELECTION)
        self.assertEqual(self.r.current_week, 4)
        self.action("select_crisis", second)
        self.g.battle.effective_difficulty = 0
        if self.g.first_free_draw_required:
            self.draw_first()
        self.action("end_encounter")
        self.action("continue_result")
        self.assertTrue(self.r.is_victory)
        self.assertEqual(self.r.crises_defeated, 2)
        self.assertEqual(self.r.current_week, 4)
        self.assertEqual(self.g.ending_tier, "ผู้รอดชีวิตในตำนาน")

    def reload(self):
        previous = self.g.snapshot()
        self.g = pickle.loads(pickle.dumps(self.g))
        self.r = self.g.run
        self.assertEqual(self.g.snapshot(), previous)
        self.g.validate()

    def test_save_after_effect_and_pending_target(self):
        self.battle()
        gain, destroy, target = self.put("side_job", "latte", "coffee")
        self.action("activate_effect", gain)
        self.action("activate_effect", destroy)
        self.action("select_target", target)
        self.reload()
        self.assertEqual(self.g.battle.pending_effect.selected, target)
        self.action("confirm_effect")
        self.denied("activate_effect", gain)
        self.assertEqual(self.r.current_money, 3300)

    def test_save_then_repeat_shuffle_and_commands_matches_snapshot(self):
        self.battle()
        self.empty_player()
        old = self.g
        self.reload()
        for engine in (old, self.g):
            self.assertTrue(engine.dispatch("draw_free_card").success)
        self.assertEqual(old.snapshot(), self.g.snapshot())

    def test_same_seed_and_actions_repeat(self):
        a = Engine(731)
        b = Engine(731)
        for engine in (a, b):
            engine.dispatch("begin")
            engine.dispatch("select_encounter", engine.run.encounter_offer[0])
            engine.dispatch("draw_free_card")
        self.assertEqual(a.snapshot(), b.snapshot())

    def test_seeded_complete_victory_and_game_over(self):
        content = load_content()
        victory = play(20261203, "easy", "deck_thinning", content)
        self.assertTrue(victory.run.is_victory)
        self.assertEqual((victory.run.completed_weeks, victory.run.current_week, victory.run.crises_defeated), (3, 4, 2))
        loss = play(20261201, "expert", "random", content)
        self.assertTrue(loss.run.is_game_over)


if __name__ == "__main__":
    unittest.main()
