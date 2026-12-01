init python:
    from secrets import randbits
    from salary.content import effect_text, load_content
    from salary.engine import Engine
    from salary.model import State

    salary_content = load_content(renpy.file)
    config.rollback_enabled = False

    def salary_command(command, *args):
        result = salary_game.dispatch(command, *args)
        if result.success:
            salary_play_events(result.game_events)
        else:
            renpy.notify(result.message)
        renpy.restart_interaction()

    def salary_button(command, *args):
        return Function(salary_command, command, *args)

    def salary_new_game(difficulty):
        return Engine(randbits(63), difficulty, salary_content)

    def salary_cash(value):
        return "{:,} บาท".format(value)

    def salary_asset(path):
        return path if path and renpy.loadable(path) else None

default salary_game = None
default salary_popup = ""

label start:
    call screen salary_difficulty
    $ salary_game = salary_new_game(_return)
    $ salary_popup = ""
    call salary_opening
    $ salary_game.dispatch("begin")
    scene black
    $ quick_menu = False
    call screen salary_table
    $ quick_menu = True
    if _return == "ending":
        call salary_ending
        scene black
        call screen salary_summary(salary_game)
    if _return == "restart":
        jump start
    return

label after_load:
    if salary_game is not None:
        $ salary_game.validate()
        $ salary_resume_audio(salary_game)
    return
