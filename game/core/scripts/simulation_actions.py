"""Choices and observations available to the player at a simulator decision."""
from collections import Counter

from salary.model import State


def choices_for(game):
    run, battle = game.run, game.battle
    match run.current_state:
        case State.OPENING_CINEMATIC:
            return [("begin",)]
        case State.ENCOUNTER_SELECTION:
            return [("select_encounter", cid) for cid in run.encounter_offer]
        case State.CRISIS_SELECTION:
            return [("select_crisis", cid) for cid in run.available_crises]
        case State.WEEK_TRANSITION:
            return [("continue_week",)]
        case State.ENCOUNTER_CLEANUP:
            return [("continue_result",)]
        case State.PLAYER_ACTION:
            if game.first_free_draw_required:
                return [("draw_free_card",)]
            choices = [("end_encounter",)]
            if game.can_draw_free:
                choices.append(("draw_free_card",))
            elif game.can_draw_paid:
                choices.append(("draw_paid_card",))
            choices.extend(("activate_effect", cid) for cid in game.live_cards if game.can_activate(cid))
            return choices
        case State.EFFECT_TARGET_SELECTION:
            pending = battle.pending_effect
            if pending.selected:
                return [("confirm_effect",)]
            choices = [("select_target", cid) for cid in battle.pending_targets]
            if pending.committed:
                choices.append(("finish_effect",))
            return choices
        case State.EFFECT_RESOLUTION:
            choices = [("draw_effect_card",)] if game.can_draw else []
            if battle.pending_effect.committed:
                choices.append(("finish_effect",))
            return choices
        case State.CARD_SORTING:
            pending = battle.pending_effect
            remaining = [
                cid for cid in pending.sort_cards
                if cid != pending.sort_discard and cid not in pending.sort_order
            ]
            if not remaining:
                return [("confirm_sort_order",)]
            choices = [("sort_next", cid) for cid in remaining]
            if not pending.sort_order and not pending.sort_discard:
                choices.extend(("set_sort_discard", cid) for cid in remaining)
            return choices
        case State.CARD_REMOVAL_SELECTION:
            available = game.removal_remaining + run.current_money // game.config["money_per_point"]
            return [("confirm_removal",)] + [
                ("select_removal_card", cid) for cid in game.live_cards
                if cid not in battle.removal_selection and game.removal_cost(cid) <= available
            ]
        case State.ENCOUNTER_RESOLUTION | State.CRISIS_RESOLUTION:
            if battle.resolution_input == "half_count":
                _, eligible, slots = game.half_count()
                if len(battle.counted_choices) == slots:
                    return [("confirm_counted_cards",)]
                return [("toggle_counted_card", cid) for cid in eligible if cid not in battle.counted_choices]
            return [("resolve_choice", cid) for cid in battle.pending_targets]
        case _:
            return []


def _cards_in(game, features, prefix, cards):
    counts = Counter(game.run.cards[cid].definition_id for cid in cards)
    for definition_id, count in sorted(counts.items()):
        features[f"{prefix}.{definition_id}"] = count


def observe(game):
    run, battle = game.run, game.battle
    features = {
        "phase": run.current_state.value,
        "difficulty": run.difficulty_level,
        "week": run.current_week,
        "money": run.current_money,
        "money_capacity": run.maximum_money - run.current_money,
        "resolved_this_week": run.encounters_resolved_this_week,
        "encounters_won": run.encounters_won,
        "encounters_lost": run.encounters_lost,
        "stress_received": run.stress_cards_introduced,
        "stress_destroyed": run.stress_cards_destroyed,
        "crises_defeated": run.crises_defeated,
        "draw_count": len(run.player_draw_pile),
        "discard_count": len(run.player_discard_pile),
        "encounter_draw_count": len(run.encounter_draw_pile),
        "encounter_discard_count": len(run.encounter_discard_pile),
        "stress_draw_count": len(run.stress_draw_pile),
        "is_crisis": int(game.in_crisis),
    }
    # The player can inspect the owned and discarded cards. Counts preserve composition without draw order.
    _cards_in(game, features, "draw", run.player_draw_pile)
    _cards_in(game, features, "discard", run.player_discard_pile)
    _cards_in(game, features, "offer", run.encounter_offer)
    _cards_in(game, features, "crises", run.available_crises)
    if not battle:
        return features

    power = game.current_power
    features.update(
        encounter=game.definition(battle.card_id).definition_id,
        step=battle.difficulty_step,
        power=power,
        target=battle.effective_difficulty,
        gap=battle.effective_difficulty - power,
        free_draws_left=game.free_draw_remaining,
        paid_draws=battle.paid_draw_count,
        paid_draw_cost=game.paid_draw_cost,
        effect_draws=battle.effect_draw_count,
        stress_penalty=game.passive_penalty,
        free_draw_blocked=int(game.free_blocked),
        field_count=len(battle.active_cards),
        refill_this_encounter=int(battle.deck_exhausted),
        removal_remaining=game.removal_remaining,
        removal_fee=game.removal_fee,
        removal_selected=len(battle.removal_selection),
        counted_selected=len(battle.counted_choices),
    )
    if battle.crisis_rule:
        features["crisis_rule"] = battle.crisis_rule.id
    _cards_in(game, features, "field", game.live_cards)
    _cards_in(game, features, "used", battle.used_effects)
    _cards_in(game, features, "doubled", battle.doubled)
    _cards_in(game, features, "remove", battle.removal_selection)
    _cards_in(game, features, "counted", battle.counted_choices)
    pending = battle.pending_effect
    if pending:
        features.update(
            pending_effect=pending.effect.id,
            pending_remaining=pending.remaining,
            pending_committed=int(pending.committed),
            pending_source=game.definition(pending.source_id).definition_id,
        )
        if pending.selected:
            features["pending_target"] = game.definition(pending.selected).definition_id
        if pending.sort_discard:
            features["sort_discard"] = game.definition(pending.sort_discard).definition_id
        # These cards are already face up in the sort dialog.
        for index, cid in enumerate(pending.sort_cards):
            features[f"revealed.{index}"] = game.definition(cid).definition_id
        for index, cid in enumerate(pending.sort_order):
            features[f"ordered.{index}"] = game.definition(cid).definition_id
    return features


def action_features(game, action):
    command, *args = action
    features = {"action": command}
    if command == "end_encounter":
        totals = game.resolution_totals()
        features.update(action_payment=totals["total"], action_pass=int(totals["won"]))
    elif command == "draw_paid_card":
        features["action_payment"] = game.paid_draw_cost
    elif command == "confirm_removal":
        features["action_payment"] = game.removal_fee

    if not args:
        return features
    cid = args[0]
    card = game.run.cards[cid]
    definition = game.definition(cid)
    features.update(
        action_card=definition.definition_id,
        action_card_kind=game.card_kind(cid),
        action_base_power=definition.base_power,
        action_placement=card.placement_type,
        action_effect_used=int(card.effect_used),
    )
    for effect in definition.effects:
        features[f"action_effect.{effect.id}"] = effect.amount
    if command == "select_encounter":
        features.update(action_target=game.encounter_difficulty(cid), action_free_draws=definition.free_draw)
    elif command == "select_crisis":
        target, draws, _ = game.crisis_preview(cid)
        features.update(action_target=target, action_free_draws=draws)
    else:
        features["action_current_power"] = game._raw_power(cid)
        if command == "select_removal_card":
            features["action_removal_cost"] = game.removal_cost(cid)
    return features


def decision_for(game, choices):
    return observe(game), [(action, action_features(game, action)) for action in choices]
