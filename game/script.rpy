init python:
    from secrets import randbits
    from salary.content import effect_text, load_content
    from salary.engine import Engine
    from salary.model import State

    salary_content = load_content(renpy.file)
    config.rollback_enabled = False

    def salary_command(command, *args, dismiss_card=False):
        global salary_new_draw, salary_popup
        result = salary_game.dispatch(command, *args)
        if result.success:
            if dismiss_card:
                renpy.hide_screen("salary_card_dialog")
            events = result.game_events
            if command in ("select_encounter", "select_crisis"):
                salary_popup = ""
            if command == "continue_week" or salary_game.run.current_state == State.WEEK_TRANSITION:
                salary_popup = "calendar"
                # Prepare actual offers before displaying the road.
                if salary_game.run.current_state == State.WEEK_TRANSITION:
                    continuation = salary_game.dispatch("continue_week")
                    events += continuation.game_events
            salary_play_events(events)
            salary_new_draw = next((event for event in events if event.event_type == "CARD_DRAWN"), None)
            message = salary_action_notice(events)
            if message:
                renpy.notify(message)
        else:
            renpy.notify(result.message)
            salary_blocked_cue()
        renpy.restart_interaction()

    def salary_action_notice(events):
        messages = []
        income = sum(event.payload["amount"] for event in events if event.event_type == "MONEY_GAINED")
        spending = [event for event in events if event.event_type == "MONEY_SPENT"]
        if income:
            messages.append("รับเงิน +" + salary_cash(income))
        elif any(event.event_type == "MONEY_GAINED" for event in events):
            messages.append("เงินคงเหลือถึงเพดานแล้ว")
        if spending:
            reason = spending[0].payload["reason"]
            label = {"paid_draw": "ค่าใช้ชีวิต", "removal_over_budget": "ค่าเลิกถาวร"}.get(reason, "หักเงิน")
            messages.append(label + " −" + salary_cash(sum(event.payload["amount"] for event in spending)))

        stress = sum(event.event_type == "STRESS_ADDED" for event in events)
        if any(event.event_type == "DECK_SHUFFLED" and event.payload["deck"] == "player" for event in events):
            summary = "สับการ์ดกลับเข้ากองจั่ว"
            if stress:
                summary += " · เพิ่มการ์ดความเครียด {} ใบ".format(stress)
            messages.append(summary)
        removed = sum(event.event_type == "CARD_DESTROYED" for event in events)
        if removed:
            messages.append("เลิกถาวร {} รายการ".format(removed))
        if any(event.event_type == "POWER_DOUBLED" for event in events):
            messages.append("เพิ่มพลังแล้ว")
        for event in events:
            if event.event_type == "DIFFICULTY_REDUCED":
                messages.append("ลดเป้าหมายเหลือ {} แต้ม".format(event.payload["difficulty"]))
        return "\n".join(messages)

    def salary_button(command, *args, dismiss_card=False, guide=None):
        if guide is not None:
            return guide.action(command, *args)
        return Function(salary_command, command, *args, dismiss_card=dismiss_card)

    def salary_new_game(difficulty):
        return Engine(randbits(63), difficulty, salary_content)

    def salary_cash(value):
        return "{:,} บาท".format(value)

    def salary_asset(path):
        return path if path and renpy.loadable(path) else None

default salary_game = None
default salary_popup = ""
default salary_new_draw = None

label start:
    $ quick_menu = False
    call screen salary_difficulty
    $ salary_game = salary_new_game(_return)
    $ salary_popup = ""
    $ salary_new_draw = None
    call salary_opening from _call_salary_opening
    $ salary_game.dispatch("begin")
    scene black
    call screen salary_table
    $ quick_menu = True
    if _return == "ending":
        call salary_ending from _call_salary_ending
        scene black
        $ quick_menu = False
        call screen salary_summary(salary_game)
        $ quick_menu = True
    if _return == "restart":
        jump start
    return

label after_load:
    $ salary_new_draw = None
    if salary_game is not None:
        $ salary_game.validate()
        $ salary_game.restore_pending_offer()
        if salary_game.run.current_state == State.WEEK_TRANSITION:
            $ salary_command("continue_week")
        $ salary_resume_audio(salary_game)
    return
