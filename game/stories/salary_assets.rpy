init python:
    renpy.music.register_channel("salary_ambient", mixer="music", loop=True)
    renpy.music.register_channel("salary_card", mixer="sfx")
    renpy.music.register_channel("salary_shuffle", mixer="sfx")
    renpy.music.register_channel("salary_notification", mixer="sfx")
    renpy.music.register_channel("salary_ui", mixer="sfx")
    renpy.music.register_channel("salary_victory", mixer="music")
    renpy.music.register_channel("salary_failure", mixer="music")

    SALARY_CUES = {
        "ENCOUNTER_SELECTED": "select",
        "CRISIS_SELECTED": "select",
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
    }

    SALARY_CUE_CHANNELS = {
        "select": "salary_ui",
        "shuffle": "salary_shuffle",
        "credit": "salary_notification",
        "debit": "salary_notification",
    }

    def salary_cue(name, channel="salary_card"):
        path = salary_asset("audio/sfx/{}.ogg".format(name)) or salary_asset("audio/prototype/{}.wav".format(name))
        if path:
            renpy.music.play(path, channel=channel, loop=False)

    def salary_music(name, loop=True):
        path = salary_asset("audio/music/{}.ogg".format(name))
        channel = {"victory": "salary_victory", "game-over": "salary_failure"}.get(name, "music")
        for other in ("music", "salary_victory", "salary_failure"):
            if other != channel or not path:
                renpy.music.stop(channel=other, fadeout=.4)
        if path:
            renpy.music.play(path, channel=channel, loop=loop, fadein=.4, if_changed=True)

    def salary_room_ambient():
        path = salary_asset("audio/ambience/rental-room.ogg")
        if path:
            renpy.music.play(path, channel="salary_ambient", if_changed=True)

    def salary_resume_audio(game):
        if game.run.current_state == State.OPENING_CINEMATIC:
            salary_room_ambient()
        elif game.run.current_state == State.VICTORY or game.run.current_state == State.GAME_OVER:
            renpy.music.stop(channel="salary_ambient")
        else:
            renpy.music.stop(channel="salary_ambient")
            salary_music("crisis" if game.in_crisis or game.run.current_state == State.CRISIS_SELECTION else "week-{:02d}".format(game.run.current_week))

    def salary_play_events(events):
        for event in events:
            cue = SALARY_CUES.get(event.event_type)
            if cue:
                salary_cue(cue, SALARY_CUE_CHANNELS.get(cue, "salary_card"))
            if event.event_type == "WEEK_COMPLETED":
                salary_music("week-{:02d}".format(salary_game.run.current_week))
            elif event.event_type == "CRISIS_SELECTED":
                salary_music("crisis")
