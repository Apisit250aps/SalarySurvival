"""Arrange a reproducible practice run using the normal game catalog."""

from .engine import Engine


def new_tutorial_game(content):
    game = Engine(0, "normal", content)
    offers = ("forgot:1", "flash:1", "latte:1", "car:1")
    draws = ("side_job:1", "coffee:1", "routine:1", "lunchbox:1")
    for deck, cards in (("encounter_draw_pile", offers), ("player_draw_pile", draws)):
        for cid in reversed(cards):
            game._move(cid, deck, 0)
    game.dispatch("begin")
    return game
