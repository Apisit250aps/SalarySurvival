#!/usr/bin/env python3
"""Play seeded runs through the same command interface as the Ren'Py screens."""
import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game" / "python-packages"))

from salary.content import load_content
from salary.engine import Engine
from salary.model import State

STRATEGIES = ("random", "conservative", "aggressive", "deck_thinning", "money_saving")
REWARD_VALUE = {"DESTROY_CARD": 1.6, "GAIN_MONEY": 1.4, "DOUBLE_POWER": 0.8, "DRAW_CARDS": 0.6}


def risk(game, cid):
    power = game._raw_power(cid)
    if game.has_effect(cid, "STOP_FREE_DRAW") and game.free_draw_remaining:
        return -5
    if game.has_effect(cid, "NULLIFY_HIGHEST_POWER"):
        return min(power, -3)
    if game.has_effect(cid, "LOSE_MONEY"):
        return min(power, -2)
    return power


class Strategy:
    def __init__(self, name, seed):
        self.name = name
        self.random = Random(seed)

    def pick(self, cards, score, maximize=False):
        if self.name == "random":
            return self.random.choice(cards)
        return (max if maximize else min)(cards, key=score)

    def command(self, game, command, *args):
        result = game.dispatch(command, *args)
        if not result.success:
            raise RuntimeError((command, args, result.error_code))
        return result

    def ordinary_choice(self, game, cid):
        card = game.definition(cid)
        reward = REWARD_VALUE.get(card.effects[0].id, 0)
        weight = 1.6 if self.name == "deck_thinning" else 1
        return game.encounter_difficulty(cid) - card.free_draw * .6 - weight * (card.base_power * .5 + reward)

    def crisis_choice(self, game, cid):
        difficulty, free, rule = game.crisis_preview(cid)
        if rule and rule.id == "STRESS_SCALING":
            return -100
        if rule and rule.id == "POWER_PER_ACTIVE_CARD":
            free *= 2
        if rule and rule.id == "HALF_CARDS_COUNT":
            free *= .7
        return difficulty - free * 1.1

    def act(self, game):
        phase, battle = game.run.current_state, game.battle
        command = lambda name, *args: self.command(game, name, *args)
        if phase == State.OPENING_CINEMATIC:
            command("begin")
        elif phase == State.ENCOUNTER_SELECTION:
            cid = self.pick(game.run.encounter_offer, lambda c: self.ordinary_choice(game, c))
            command("select_encounter", cid)
        elif phase == State.CRISIS_SELECTION:
            cid = self.pick(game.run.available_crises, lambda c: self.crisis_choice(game, c))
            command("select_crisis", cid)
        elif phase == State.WEEK_TRANSITION:
            command("continue_week")
        elif phase == State.ENCOUNTER_CLEANUP:
            command("continue_result")
        elif phase == State.CARD_REMOVAL_SELECTION:
            eligible = [cid for cid in game.live_cards if game.removal_cost(cid) <= game.removal_remaining]
            trim = self.name == "deck_thinning"
            eligible = [cid for cid in eligible if risk(game, cid) < 0 or (trim and game._raw_power(cid) == 0 and not game.active_effect(cid))]
            while eligible:
                chosen = self.pick(eligible, lambda cid: risk(game, cid) / game.removal_cost(cid))
                command("select_removal_card", chosen)
                eligible = [cid for cid in eligible if cid != chosen and game.removal_cost(cid) <= game.removal_remaining]
            command("confirm_removal")
        elif phase == State.EFFECT_RESOLUTION:
            command("draw_effect_card")
        elif phase == State.EFFECT_TARGET_SELECTION:
            pending = battle.pending_effect
            effect = pending.effect.id

            def score(cid):
                if effect == "COPY_EFFECT":
                    copied = game.active_effect(cid)
                    return -REWARD_VALUE.get(copied.id, 0)
                if effect == "DOUBLE_POWER":
                    return -game._raw_power(cid)
                return risk(game, cid)

            cid = self.pick(battle.pending_targets, score)
            if self.name != "random" and effect in ("DESTROY_CARD", "EXCHANGE_CARD", "MOVE_TO_BOTTOM", "DOUBLE_POWER"):
                undesirable = score(cid) >= 0
                if undesirable:
                    command("finish_effect" if pending.committed else "cancel_target_selection")
                    return
            command("select_target", cid)
            command("confirm_effect")
        elif phase == State.CARD_SORTING:
            cards = battle.pending_effect.sort_cards
            worst = min(cards, key=lambda cid: risk(game, cid))
            if risk(game, worst) < 0:
                command("set_sort_discard", worst)
            for cid in sorted((cid for cid in cards if cid != battle.pending_effect.sort_discard),
                              key=lambda cid: game._raw_power(cid), reverse=True):
                command("sort_next", cid)
            command("confirm_sort_order")
        elif phase in (State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION):
            if battle.resolution_input == "half_count":
                _, eligible, slots = game.half_count()
                for cid in sorted(eligible, key=game.effective_card_power, reverse=True)[:slots]:
                    command("toggle_counted_card", cid)
                command("confirm_counted_cards")
            else:
                command("resolve_choice", battle.pending_targets[0])
        elif phase == State.PLAYER_ACTION:
            self.player_action(game)
        else:
            raise RuntimeError(f"Unhandled simulation state: {phase}")

    def player_action(self, game):
        battle = game.battle
        gap = battle.effective_difficulty - game.current_power
        command = lambda name, *args: self.command(game, name, *args)
        effects = [cid for cid in game.live_cards if game.can_activate(cid)]
        if self.name == "random":
            options = [("activate_effect", cid) for cid in effects]
            if game.can_draw_free:
                options.extend([("draw_free_card",)] * 4)
            if game.can_draw_paid and gap > 0:
                options.append(("draw_paid_card",))
            options.extend([("end_encounter",)] * (3 if gap <= 0 else 1))
            command(*self.random.choice(options))
            return

        # Hold effects that improve the field until there are useful targets.
        for cid in effects:
            effect = game.active_effect(cid)
            if effect.id == "GAIN_MONEY" and game.run.current_money >= game.run.maximum_money:
                continue
            if effect.id in ("DRAW_CARDS", "SORT_TOP_CARDS") and gap <= 0 and self.name != "aggressive":
                continue
            targets = game._targets_for(effect, cid)
            if effect.id in ("DESTROY_CARD", "EXCHANGE_CARD", "MOVE_TO_BOTTOM"):
                if not any(risk(game, target) < 0 for target in targets):
                    continue
            if effect.id == "DOUBLE_POWER" and not any(game._raw_power(target) > 0 for target in targets):
                continue
            if effect.id == "COPY_EFFECT" and all(game.active_effect(target).id == "GAIN_MONEY" for target in targets):
                if game.run.current_money >= game.run.maximum_money:
                    continue
            command("activate_effect", cid)
            if game.battle.pending_effect and game.run.current_state == State.EFFECT_TARGET_SELECTION:
                # A copied targeting step can stop without changing the field.
                self.act(game)
            if not game.battle.pending_effect and cid not in game.battle.used_effects:
                continue
            return

        early = len(game.owned_cards) < 22
        if game.can_draw_free and (gap > 0 or self.name == "aggressive" or (early and not game.in_crisis)):
            command("draw_free_card")
            return
        if game.can_draw_paid and gap > 0:
            limit = {"conservative": 2, "aggressive": 6, "deck_thinning": 1, "money_saving": 0}[self.name]
            can_afford_loss = gap * game.config["money_per_point"] + game.passive_penalty <= game.run.current_money
            if game.in_crisis or (not can_afford_loss and game.run.current_money > game.paid_draw_cost):
                limit = 24
            if battle.paid_draw_count < limit:
                command("draw_paid_card")
                return
        command("end_encounter")


def play(seed, difficulty, strategy, content):
    game = Engine(seed, difficulty, content)
    driver = Strategy(strategy, seed)
    for _ in range(1800):
        if game.run.is_victory or game.run.is_game_over:
            game.validate()
            return game
        driver.act(game)
    raise RuntimeError(f"Simulation did not terminate: {difficulty}/{strategy}/{seed}")


def measure(games):
    runs = [g.run for g in games]
    failures = Counter(r.failure_reason for r in runs if r.is_game_over)
    crisis_attempts = sum(e.event_type == "CRISIS_SELECTED" for r in runs for e in r.events)
    weeks = {}
    for number in range(1, games[0].config["total_weeks"] + 1):
        outcomes = [
            next((summary["encounters"] for summary in r.weekly_summaries if summary["week"] == number),
                 r.encounters_resolved_this_week if r.current_week == number and r.completed_weeks < number else None)
            for r in runs
        ]
        entered = [count for count in outcomes if count is not None]
        weeks[number] = round(mean(entered), 2) if entered else None
    return {
        "runs": len(runs),
        "wins": sum(r.is_victory for r in runs),
        "win_rate": round(sum(r.is_victory for r in runs) / len(runs), 4),
        "average_remaining_money": round(mean(r.current_money for r in runs), 2),
        "average_encounters_per_week": weeks,
        "average_deck_size": round(mean(len(g.owned_cards) for g in games), 2),
        "average_stress_count": round(mean(g.retained_stress for g in games), 2),
        "average_paid_draws": round(mean(r.paid_draws for r in runs), 2),
        "average_removal_count": round(mean(len(r.destroyed_cards) for r in runs), 2),
        "failure_reasons": dict(failures.most_common()),
        "crisis_attempts": crisis_attempts,
        "crisis_win_rate": round(sum(r.crises_defeated for r in runs) / max(1, crisis_attempts), 4),
        "ending_tiers": dict(Counter(g.ending_tier for g in games if g.run.is_victory)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=1000, help="runs per difficulty, divided among selected strategies")
    parser.add_argument("--seed", type=int, default=20261201)
    parser.add_argument("--strategy", choices=STRATEGIES, action="append")
    parser.add_argument("--difficulty", choices=("easy", "normal", "hard", "expert"), action="append")
    args = parser.parse_args()
    strategies = args.strategy or STRATEGIES
    if args.runs < len(strategies):
        parser.error("--runs must include at least one run per selected strategy")
    content = load_content()
    output = {"starting_seed": args.seed, "results": {}}
    for level in args.difficulty or content[1]:
        by_strategy = {name: [] for name in strategies}
        for index in range(args.runs):
            name = strategies[index % len(strategies)]
            by_strategy[name].append(play(args.seed + index, level, name, content))
        output["results"][level] = {
            "overall": measure([game for samples in by_strategy.values() for game in samples]),
            "strategies": {name: measure(samples) for name, samples in by_strategy.items()},
        }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
