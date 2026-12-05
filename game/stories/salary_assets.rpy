define SALARY_UI_CLICK = "audio/sfx/ui-click.ogg"

init python:
    from time import monotonic

    renpy.music.register_channel("salary_ambient", mixer="music", loop=True)
    SALARY_SFX_CHANNELS = ("salary_card", "salary_shuffle", "salary_notification",
                           "salary_effect", "salary_outcome", "salary_ui")
    for channel in SALARY_SFX_CHANNELS:
        renpy.music.register_channel(channel, mixer="sfx")
    config.play_channel = "salary_ui"
    renpy.music.register_channel("salary_victory", mixer="music")
    renpy.music.register_channel("salary_failure", mixer="music")
    renpy.music.register_channel("salary_menu_music_sample", mixer="music")
    renpy.music.register_channel("salary_menu_sound_sample", mixer="sfx")

    SALARY_SCORE_CHANNELS = ("music", "salary_victory", "salary_failure")
    config.main_menu_stop_channels.extend((*SALARY_SCORE_CHANNELS, *SALARY_SFX_CHANNELS,
                                           "salary_ambient", "salary_menu_music_sample", "salary_menu_sound_sample"))
    salary_last_blocked_sound = float("-inf")

    SALARY_CUES = {
        "ENCOUNTER_SELECTED": "ui-click",
        "CRISIS_SELECTED": "ui-click",
        "CARD_DRAWN": "draw",
        "DECK_SHUFFLED": "shuffle",
        "EFFECT_ACTIVATED": "effect",
        "CARD_DESTROYED": "destroy",
        "ENCOUNTER_WON": "pass",
        "ENCOUNTER_LOST": "fail",
        "CRISIS_DEFEATED": "pass",
        "WEEK_COMPLETED": "week",
        "MONEY_GAINED": "credit",
        "MONEY_SPENT": "debit",
        "GAME_OVER": "run-ended",
        "GAME_WON": "payday-reached",
    }

    SALARY_CUE_CHANNELS = {
        "ui-click": "salary_ui",
        "shuffle": "salary_shuffle",
        "credit": "salary_notification",
        "debit": "salary_notification",
        "effect": "salary_effect",
        "destroy": "salary_effect",
        "week": "salary_effect",
        "pass": "salary_outcome",
        "fail": "salary_outcome",
        "run-ended": "salary_outcome",
        "payday-reached": "salary_outcome",
    }

    SALARY_EVENT_SCENES = {
        card_id: scene
        for scene, card_ids in {
            "events/office": ("ot", "weekend", "late_work", "delayed_pay", "body", "blackout", "delivery_error"),
            "events/eatery": ("bbq", "latte", "wedding", "birthday", "shop_closed", "delivery", "department", "inflation"),
            "events/shop": ("phone", "bogo", "supplies", "clearance", "mall", "today"),
            "events/clinic": ("illness",),
            "rental-room": ("flash", "forgot", "shipping", "subscription", "loan", "comfort", "cod", "sew", "broken_phone", "rent", "fridge", "family"),
            "bangkok-morning": ("car", "rain", "trip", "late", "fuel", "urgent_ride"),
        }.items()
        for card_id in card_ids
    }

    def salary_event_background(definition):
        card_id = definition.definition_id
        exact = "images/backgrounds/events/{}.webp".format(card_id)
        location = SALARY_EVENT_SCENES.get(card_id, "bangkok-morning")
        return (
            salary_asset(exact)
            or salary_asset("images/backgrounds/{}.webp".format(location))
            or salary_asset("images/backgrounds/bangkok-morning.webp")
        )

    def salary_card_art(definition):
        path = definition.artwork_path
        if not path and definition.card_type in ("habit", "stress"):
            path = "images/cards/{}/{}.webp".format(definition.card_type, definition.definition_id)
        return salary_asset(path)

    def salary_cue_asset(name):
        return salary_asset("audio/sfx/{}.ogg".format(name)) or salary_asset("audio/prototype/{}.wav".format(name))

    def salary_cue(name, channel="salary_card"):
        path = salary_cue_asset(name)
        if path:
            renpy.music.play(path, channel=channel, loop=False, fadeout=0)

    def salary_blocked_cue():
        global salary_last_blocked_sound
        now = monotonic()
        if now - salary_last_blocked_sound >= .25:
            salary_last_blocked_sound = now
            salary_cue("action-blocked", "salary_ui")

    def salary_music(name, loop=True):
        path = salary_asset("audio/music/{}.ogg".format(name))
        channel = {"victory": "salary_victory", "game-over": "salary_failure"}.get(name, "music")
        for other in SALARY_SCORE_CHANNELS:
            if other != channel or not path:
                renpy.music.stop(channel=other, fadeout=.4)
        if path:
            renpy.music.play(path, channel=channel, loop=loop, fadein=.4, if_changed=True)

    def salary_stop_score():
        for channel in SALARY_SCORE_CHANNELS:
            renpy.music.stop(channel=channel, fadeout=.3)

    def salary_start_payday_audio():
        salary_stop_score()
        salary_room_ambient()

    def salary_room_ambient():
        path = salary_asset("audio/ambience/rental-room.ogg")
        if path:
            renpy.music.play(path, channel="salary_ambient", if_changed=True)

    def salary_start_first_week_audio():
        renpy.music.stop(channel="salary_ambient", fadeout=.3)
        salary_music("week-01")

    def salary_resume_audio(game):
        global salary_last_blocked_sound
        salary_last_blocked_sound = float("-inf")
        for channel in SALARY_SFX_CHANNELS:
            renpy.music.stop(channel=channel, fadeout=0)
        if game.run.current_state == State.OPENING_CINEMATIC:
            if renpy.get_screen("salary_new_month"):
                salary_start_first_week_audio()
            else:
                salary_start_payday_audio()
        elif game.run.current_state == State.VICTORY or game.run.current_state == State.GAME_OVER:
            renpy.music.stop(channel="salary_ambient")
        else:
            renpy.music.stop(channel="salary_ambient")
            salary_music("crisis" if game.in_crisis or game.run.current_state == State.CRISIS_SELECTION else "week-{:02d}".format(game.run.current_week))

    def salary_event_cues(events):
        cues = {}
        terminal = any(event.event_type in ("GAME_OVER", "GAME_WON") for event in events)
        for event in events:
            cue = SALARY_CUES.get(event.event_type)
            if not cue or (terminal and cue in ("pass", "fail", "week")):
                continue
            if cue == "credit" and event.payload["amount"] <= 0:
                continue
            channel = SALARY_CUE_CHANNELS.get(cue, "salary_card")
            names = cues.setdefault(channel, [])
            if cue not in names:
                names.append(cue)
        return cues or {"salary_ui": ["ui-click"]}

    def salary_play_event_cues(events):
        for channel, names in salary_event_cues(events).items():
            paths = [path for name in names if (path := salary_cue_asset(name))]
            if paths:
                renpy.music.play(paths, channel=channel, loop=False, fadeout=0)

    def salary_play_events(events):
        salary_play_event_cues(events)
        if salary_game.run.current_state in (State.GAME_OVER, State.VICTORY):
            salary_stop_score()
        elif salary_game.run.current_state == State.CRISIS_SELECTION or any(event.event_type == "CRISIS_SELECTED" for event in events):
            salary_music("crisis")
        elif any(event.event_type == "WEEK_COMPLETED" for event in events):
            salary_music("week-{:02d}".format(salary_game.run.current_week))
