# Implementation progress

## Plan

1. Reuse the Ren’Py 8.6.1 template’s navigation, preferences and save slots. Build the deterministic Python engine and content loader first.
2. Implement encounter flow, card effects, week progression, crisis rules and scoring, then exercise them with unit and integration tests.
3. Bind gameplay commands to Ren’Py screens and add the opening and endings with prototype assets.
4. Verify both terminal outcomes, Ren’Py save/load, and run seeded balance simulations across all four difficulties.
5. Record decisions, evidence and outstanding work in the game documentation.

## Rules requiring interpretation

- A failed ordinary encounter counts toward the weekly minimum once its penalty is paid.
- The first offer is filled from the remaining encounter draw pile if it has one card. The encounter discard pile is reshuffled when a later offer starts with an empty draw pile.
- A final crisis shortfall ends the run. Only passive stress charges apply in crises, and the result reports the shortfall separately.
- A card’s once-per-encounter effect and doubling history survive leaving and re-entering the field. Its active power modifier expires when it leaves.

- Difficulty modifiers for Hard and Expert start later in the month based on the first balance run. The capped remaining-encounter crisis applies its cap to the final difficulty after the profile adjustment.
- Source media follows Try's production layout with the requested plural folder name `assets/`. Development media loads as optional overlays with playable Ren’Py fallbacks.

## Prototype 0.1.0

| Check | Result |
| --- | --- |
| Game loop | Title, four difficulty profiles, opening, 18 starting cards, 30 encounters, 11 stress cards, 10 crisis definitions, four weeks, two endings and restart implemented |
| Python tests | 40 passed, covering the engine, effect sequencing, game flow and serializing state |
| Ren’Py 8.6.1 tests | 5 passed, 25 assertions. The suite clicks real screens, saves and loads Ren’Py slots, checks a pending target and partial sort order, and opens both endings |
| Ren’Py lint | Passed from the renamed `SalarySurvival` folder |
| macOS distribution | `SalarySurvival-0.1.0-mac.zip` built. Archive checks verified engine, JSON, Thai font license and prototype audio and verified exclusion of project production and test assets. The extracted app passed lint and opened a game window on macOS |
| Balance | 4,000 seeded runs across four difficulties and five strategies. See [balance](balance.md) |
| Production | Draft briefs in [productions](../productions/README.md) with source and runtime paths for room, character expressions, menu, card art, ambience, music and sound effects |

## Next production work

Produce the room plate and three worker expressions using the briefs. Review the exports in the opening and both endings, then produce the remaining card art and audio. The prototype still uses drawn shapes and synthesized cues. Balance results are from scripted strategies and await human playtesting. Platform checks were on macOS.
