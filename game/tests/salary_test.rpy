# Runs with the Ren'Py CLI test command. Excluded from player builds.
init python:
    from salary.model import Event

    def salary_test_rect(name):
        # Focus rects are in canvas coordinates; layouts are checked inside the centered 1920 × 1080 frame.
        rect = GetFocusRect(name)
        if rect is None:
            # Not rendered yet: NaN fails every comparison, so the assert retries instead of raising.
            return (float("nan"),) * 4
        x, y, w, h = rect
        return (x - salary_bleed_x, y - salary_bleed_y, w, h)

    def salary_test_backdrop_sharp_edges():
        image = renpy.display.draw.screenshot(renpy.game.interface.surftree)
        width, height = image.get_size()
        rows = range(height // 3, 2 * height // 3, 3)
        columns = range(width // 3, 2 * width // 3, 3)
        edges = (
            [(12, y) for y in rows],
            [(width - 13, y) for y in rows],
            [(x, 12) for x in columns],
            [(x, height - 13) for x in columns],
        )
        # A blurred or uncovered edge cannot show both tones of the reference checks.
        levels = [[image.get_at(pixel)[0] for pixel in edge] for edge in edges]
        return all(min(values) < 16 and max(values) > 239 for values in levels)

    def salary_test_rail_overlaps_footer():
        focuses = renpy.display.focus.focus_list
        footer = [focus for focus in focuses if isinstance(getattr(focus.widget, "clicked", None), MainMenu)]
        navigation = [focus for focus in focuses if isinstance(getattr(focus.widget, "clicked", None), ShowMenu)
                      and focus.widget.clicked.screen in ("help", "about")]
        return any(a.x < b.x + b.w and b.x < a.x + a.w and a.y < b.y + b.h and b.y < a.y + a.h
                   for a in navigation for b in footer if a.x is not None and b.x is not None)

    def salary_test_add_weekend_reward():
        salary_test_fixture("draw")
        salary_game._move("weekend:1", "active_cards")
        salary_game.run.cards["weekend:1"].placement_type = "additional"
        renpy.restart_interaction()

    def salary_test_rendered_title_lines(displayable, title):
        from renpy.text.text import Text

        if isinstance(displayable, Text) and displayable.get_all_text().replace("\u200b", "") == title:
            return [
                "".join(chr(glyph.character) for glyph in line.glyphs if glyph.character)
                for line in displayable.get_layout().lines
            ]
        for child in displayable.visit():
            lines = salary_test_rendered_title_lines(child, title)
            if lines:
                return lines
        return []

    def salary_test_cues(*events):
        return salary_event_cues([
            Event(kind, sequence, payload=payload)
            for sequence, (kind, payload) in enumerate(events, 1)
        ])

    def salary_test_fixture(mode, encounter="rain:1", week=1):
        global salary_game
        if mode != "target":
            salary_game = Engine(120, "normal", salary_content)
            salary_game.run.current_week = week
            salary_game.run.completed_weeks = week - 1
            salary_game.dispatch("begin")
        g = salary_game
        assert g.run.current_state == State.ENCOUNTER_SELECTION
        if encounter not in g.run.encounter_offer:
            g._move(encounter, "encounter_offer")
        assert g.dispatch("select_encounter", encounter).success
        if mode in ("draw", "effect_draw", "zero_draw", "week_boundary"):
            g._move("routine:1" if mode in ("zero_draw", "week_boundary") else "side_job:1", "player_draw_pile", 0)
            if mode == "week_boundary":
                for cid in g.run.encounter_draw_pile[:]:
                    g._move(cid, "encounter_discard_pile")
            if mode == "effect_draw":
                g._move("forgot:1", "active_cards")
                g.run.cards["forgot:1"].placement_type = "additional"
                assert g.dispatch("activate_effect", "forgot:1").success
            renpy.restart_interaction()
            return
        if mode == "lanes":
            for cid in ("coffee:1", "routine:1", "cook:1"):
                g._move(cid, "player_draw_pile", 0)
            renpy.restart_interaction()
            return
        if mode == "removal":
            g._move("routine:1", "player_draw_pile", 0)
            assert g.dispatch("draw_free_card").success
            for cid in ("routine:2", "routine:3"):
                g._move(cid, "active_cards")
                g.run.cards[cid].placement_type = "additional"
            renpy.restart_interaction()
            return
        if mode == "unaffordable":
            for cid in ("give_up:1", "snack_stress:1"):
                g._move(cid, "active_cards")
                g.run.cards[cid].placement_type = "free"
            g.battle.free_draw_used = 2
            g.run.current_money = 0
            renpy.restart_interaction()
            return
        field = {"target": ("latte:1", "coffee:1", "side_job:1"), "sort": ("cod:1",)}[mode]
        for cid in field:
            g._move(cid, "active_cards")
            g.run.cards[cid].placement_type = "additional"
        if mode == "target":
            assert g.dispatch("activate_effect", "side_job:1").success
            assert g.dispatch("activate_effect", "latte:1").success
        else:
            assert g.dispatch("activate_effect", "cod:1").success
            assert g.dispatch("sort_next", g.battle.pending_effect.sort_cards[-1]).success
        renpy.restart_interaction()

    def salary_test_crisis(cid, select=True):
        global salary_game
        salary_game = Engine(120, "normal", salary_content)
        g = salary_game
        if cid not in g.run.available_crises:
            g._move(g.run.available_crises[-1], "unselected_crises")
            g._move(cid, "available_crises")
        g.run.completed_weeks = g.encounter_weeks
        assert g.dispatch("begin").success
        if not select:
            renpy.restart_interaction()
            return
        assert g.dispatch("select_crisis", cid).success
        if cid == "illness:1":
            g._move("give_up:1", "player_draw_pile", 0)
        else:
            g._move("flash:1", "player_draw_pile", 0)
            assert g.dispatch("draw_free_card").success
            # Keep this UI fixture winnable with three counted cards.
            g.battle.effective_difficulty = 10
            for card in ("bogo:1", "wedding:1", "coffee:1", "routine:1", "scroll:1"):
                g._move(card, "active_cards")
                g.run.cards[card].placement_type = "additional"
        renpy.restart_interaction()

    def salary_test_replay(difficulty, policy, seed=20261201):
        from scripts.simulate import Strategy
        global salary_game
        salary_game = Engine(seed, difficulty, salary_content)
        driver = Strategy(policy, salary_game.run.seed)
        for _ in range(1800):
            if salary_game.run.is_victory or salary_game.run.is_game_over:
                salary_game.validate()
                renpy.restart_interaction()
                return
            driver.act(salary_game)
        raise AssertionError("Run did not end")

label salary_test_sort:
    $ salary_test_fixture("sort")
    call screen salary_table
    return

label salary_test_draw(mode, encounter="rain:1"):
    $ salary_test_fixture(mode, encounter)
    call screen salary_table
    return

screen salary_test_sync_finished():
    textbutton "ทดสอบเสร็จ" action Return()

label salary_test_sync_progress:
    show screen sync_progress
    $ renpy.pause(0)
    hide screen sync_progress
    call screen salary_test_sync_finished
    return

screen salary_test_backdrop_grid():
    zorder 200
    $ white = Solid("#fff", xysize=(32, 32))
    $ black = Solid("#000", xysize=(32, 32))
    $ checks = Composite((64, 64), (0, 0), white, (32, 0), black, (0, 32), black, (32, 32), white)
    $ art = Transform(Tile(checks), xysize=(1920, 1080))
    use salary_backdrop(art)

testsuite salary:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)
        click id "salary_ui_start_game"
        pause until screen "salary_difficulty"
        click "เสาหลักของบ้าน"
        assert eval (renpy.get_screen_variable("preview", "salary_difficulty") == "expert" and salary_game is None)
        click "มนุษย์เงินเดือน"
        click "ยืนยันความยาก"
        pause until screen "salary_phone"
        click "ข้ามไปยอดคงเหลือ"
        click "ออกไปเริ่มวัน"
        pause until screen "salary_new_month"
        click "เริ่มวันแรก"
        pause until screen "salary_table"
        assert eval (salary_game.run.current_money == 3000 and salary_game.run.current_week == 1)
        assert eval (len(salary_game.run.available_crises) == 2)

    testcase backdrop_stays_sharp_at_canvas_edges:
        run Show("salary_test_backdrop_grid")
        pause 0.5
        assert eval salary_test_backdrop_sharp_edges()
        run Hide("salary_test_backdrop_grid")

    testcase calendar_road_and_life_tabs:
        click id "salary_offer_0"
        click id "salary_ui_confirm_offer"
        click "ใช้ชีวิตต่อ"
        assert eval (salary_game.run.current_week == 1)
        click id "salary_ui_calendar"
        assert eval (salary_popup == "calendar")
        click id "salary_ui_close_overlay"
        click id "salary_ui_owned"
        click id "salary_ui_deck_active"
        assert eval (salary_popup == "active" and len(salary_game.live_cards) == 1)
        assert id "salary_deck_grid_active"

    testcase folder_save_overwrite_and_load:
        click id "salary_ui_save"
        pause until screen "save"
        assert id "salary_folder_paper"
        run FilePage(23801)
        assert eval not FileLoadable(1)
        click id "salary_folder_slot_1"
        assert eval (FileJson(1, "salary_run")["money"] == 3000)
        click id "salary_folder_slot_1"
        pause until screen "confirm"
        assert id "salary_folder_confirm_cancel"
        keysym "K_ESCAPE"
        pause until not screen "confirm"
        assert id "salary_folder_slot_1"
        click id "salary_folder_slot_1"
        pause until screen "confirm"
        assert id "salary_folder_confirm_record"
        click id "salary_folder_confirm_accept"
        pause until not screen "confirm"
        assert eval (FileJson(1, "salary_run")["difficulty"] == "มนุษย์เงินเดือน")
        click id "salary_folder_nav_load"
        pause until screen "load"
        click id "salary_folder_slot_1"
        pause until screen "confirm"
        click id "salary_folder_confirm_accept"
        pause until screen "salary_table"
        assert eval (salary_game.run.current_money == 3000 and salary_game.run.current_week == 1)
        run FileDelete(1, confirm=False)
        run FilePage(1)

    testcase folder_sync_shows_readable_thai_prompts:
        click id "salary_ui_settings"
        pause until screen "preferences"
        click id "salary_folder_nav_load"
        pause until screen "load"
        click "รับเซฟจากอุปกรณ์อื่น"
        pause until screen "sync_prompt"
        assert id "salary_sync_submit"
        keysym "K_a"
        click id "salary_sync_submit"
        pause until screen "sync_error"
        assert eval renpy.get_displayable("sync_error", "salary_sync_error_message").get_all_text().startswith("รูปแบบรหัสเซฟไม่ถูกต้อง")
        keysym "K_ESCAPE"
        pause until not screen "sync_error"
        click id "salary_folder_nav_save"
        pause until screen "save"
        click "แชร์เซฟไปอุปกรณ์อื่น"
        pause until screen "sync_confirm"
        click id "salary_sync_cancel"
        pause until not screen "sync_confirm"
        assert id "salary_folder_close"

    testcase folder_sync_progress_allows_fetch_to_finish:
        run Call("salary_test_sync_progress")
        pause until screen "salary_test_sync_finished"
        click "ทดสอบเสร็จ"

    testcase folder_settings_use_live_preferences:
        click id "salary_ui_settings"
        pause until screen "preferences"
        assert id "salary_folder_paper"
        run Preference("music volume", .4)
        run Preference("sound volume", .6)
        run Preference("all mute", "disable")
        click id "salary_folder_mute"
        assert eval (preferences.get_mute("music") and preferences.get_mute("sfx"))
        click id "salary_folder_transitions"
        assert eval (preferences.transitions == 0)
        run Preference("auto-forward", "disable")
        click id "salary_folder_auto_read"
        assert eval preferences.afm_enable
        click id "salary_folder_reset_settings"
        assert eval (not preferences.get_mute("music") and not preferences.get_mute("sfx"))
        assert eval (preferences.get_mixer("music") == config.default_music_volume and preferences.get_mixer("sfx") == config.default_sfx_volume)
        assert eval (preferences.transitions == 2)
        assert eval not preferences.afm_enable
        click id "salary_folder_close"
        pause until screen "salary_table"

    testcase folder_navigation_keeps_return_controls_clear:
        click id "salary_ui_settings"
        pause until screen "preferences"
        pause .5
        assert eval not salary_test_rail_overlaps_footer()
        run Preference("font size", 1.4)
        pause .5
        assert eval not salary_test_rail_overlaps_footer()
        run Preference("font size", 1.0)
        click id "salary_folder_nav_about"
        pause until screen "about"
        click id "salary_folder_close"
        pause until screen "salary_table"

    testcase interactive_audio_preserves_distinct_feedback:
        assert eval (salary_test_cues(("MONEY_SPENT", {"amount": 150}), ("CARD_DRAWN", {}), ("DECK_SHUFFLED", {})) == {"salary_notification": ["debit"], "salary_card": ["draw"], "salary_shuffle": ["shuffle"]})
        assert eval (salary_test_cues(("MONEY_SPENT", {"amount": 300}), ("MONEY_SPENT", {"amount": 150}), ("MONEY_GAINED", {"amount": 100}), ("ENCOUNTER_WON", {})) == {"salary_notification": ["debit", "credit"], "salary_outcome": ["pass"]})
        assert eval (salary_test_cues(("MONEY_SPENT", {"amount": 150}), ("CARD_DESTROYED", {}), ("CARD_DESTROYED", {})) == {"salary_notification": ["debit"], "salary_effect": ["destroy"]})
        assert eval (salary_test_cues(("MONEY_GAINED", {"amount": 0})) == {"salary_ui": ["ui-click"]})
        assert eval (salary_test_cues(("ENCOUNTER_LOST", {}), ("GAME_OVER", {})) == {"salary_outcome": ["run-ended"]})
        assert eval (salary_test_cues(("CRISIS_DEFEATED", {}), ("GAME_WON", {})) == {"salary_outcome": ["payday-reached"]})
        assert eval all(renpy.loadable("audio/sfx/{}.ogg".format(cue)) for cue in SALARY_CUES.values())

    testcase compare_offer_requires_confirmation:
        assert id "salary_ui_offer_dialog"
        assert id "salary_ui_event_calendar_binding"
        assert id "salary_ui_event_calendar_week"
        assert id "salary_ui_offer_description_0"
        assert id "salary_ui_offer_description_1"
        assert eval (renpy.get_displayable("salary_table", "salary_ui_offer_details") is None)
        run SetVariable("salary_test_offer_choice", salary_game.run.encounter_offer[1])
        click id "salary_ui_offer_description_1"
        assert id "salary_ui_event_calendar_selected"
        assert eval (salary_game.run.current_state == State.ENCOUNTER_SELECTION and salary_game.battle is None)
        move id "salary_ui_confirm_offer"
        run CaptureFocus("salary_offer_footer")
        assert eval (sum(salary_test_rect("salary_offer_footer")[1::2]) <= 1080)
        click id "salary_ui_confirm_offer"
        assert eval (salary_game.run.current_state == State.PLAYER_ACTION and salary_game.battle.card_id == salary_test_offer_choice)

    testcase payday_road_presents_real_next_situations:
        run Function(salary_test_fixture, "week_boundary", "cod:1")
        assert id "salary_ui_current_situation_art"
        click id "salary_ui_current_situation"
        pause until screen "salary_situation_detail"
        assert eval (renpy.get_screen_variable("cid", "salary_situation_detail") == "cod:1")
        click id "salary_ui_close_situation_detail"
        click id "salary_ui_calendar"
        assert id "salary_ui_payday_road"
        assert eval (renpy.get_displayable("salary_table", "salary_ui_confirm_offer") is None)
        click id "salary_ui_close_overlay"
        click id "salary_ui_draw_free"
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        assert id "salary_ui_result_paid"
        assert id "salary_ui_result_reward"
        click id "salary_ui_continue_result"
        assert eval (salary_popup == "calendar" and salary_game.run.current_state == State.ENCOUNTER_SELECTION)
        assert eval (salary_game.run.current_week == 2 and salary_game.run.completed_weeks == 1)
        assert id "salary_ui_event_calendar_week"
        assert id "salary_ui_offer_description_0"
        assert id "salary_ui_offer_description_1"
        click id "salary_ui_road_week_1"
        assert eval (salary_game.run.current_week == 2 and salary_game.battle is None)
        run SetVariable("salary_test_offer_choice", salary_game.run.encounter_offer[1])
        click id "salary_offer_1"
        move id "salary_ui_confirm_offer"
        run CaptureFocus("salary_offer_footer")
        assert eval (sum(salary_test_rect("salary_offer_footer")[1::2]) <= 1080)
        click id "salary_ui_confirm_offer"
        assert eval (salary_popup == "" and salary_game.battle.card_id == salary_test_offer_choice)
        run Function(salary_game.validate)

    testcase calendar_enters_boss_week_four_after_red_phase:
        run Function(salary_test_fixture, "week_boundary", "cod:1", 3)
        assert eval (salary_game.battle.difficulty_step == 3)
        run Function(setattr, salary_game.battle, "effective_difficulty", 0)
        click id "salary_ui_draw_free"
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        click id "salary_ui_continue_result"
        assert eval (salary_game.run.current_state == State.CRISIS_SELECTION and salary_game.run.current_week == 4)
        assert id "salary_ui_road_week_4"
        assert eval (renpy.get_displayable("salary_table", "salary_ui_road_week_5") is None)
        click id "salary_offer_0"
        click id "salary_ui_pick_situation"
        click id "salary_ui_confirm_offer"
        assert eval (salary_game.in_crisis and salary_game.battle.week == 4)

    testcase emergency_preview_cannot_replace_an_active_situation:
        run Function(salary_test_fixture, "zero_draw", "cod:1")
        click id "salary_ui_emergency"
        assert id "salary_ui_offer_dialog"
        click id "salary_offer_0"
        pause until screen "salary_situation_detail"
        assert eval (renpy.get_displayable("salary_situation_detail", "salary_ui_pick_situation") is None)
        click id "salary_ui_close_situation_detail"
        click id "salary_ui_close_overlay"
        assert eval (salary_game.battle.card_id == "cod:1" and salary_game.run.current_money == 3000)

    testcase compare_popup_offers_remaining_crisis:
        run Function(salary_test_crisis, "illness:1", False)
        run Function(salary_game._move, next(cid for cid in salary_game.run.available_crises if cid != "illness:1"), "defeated_crises")
        assert id "salary_ui_offer_dialog"
        assert id "salary_ui_crisis_heading"
        assert eval (renpy.get_displayable("salary_table", "salary_offer_1") is None)
        click id "salary_offer_0"
        pause until screen "salary_situation_detail"
        click id "salary_ui_close_situation_detail"
        assert eval (salary_game.run.current_state == State.CRISIS_SELECTION)
        click id "salary_offer_0"
        click id "salary_ui_pick_situation"
        click id "salary_ui_confirm_offer"
        assert eval (salary_game.in_crisis and salary_game.battle.card_id == "illness:1")

    testcase drawn_cards_go_directly_to_effect_lanes:
        run Call("salary_test_draw", "lanes", "latte:1")
        pause until screen "salary_table"
        assert id "salary_ui_action_power"
        assert id "salary_ui_lane_empty_gain"
        assert id "salary_ui_lane_empty_neutral"
        assert id "salary_ui_lane_empty_loss"
        click id "salary_ui_draw_free"
        assert eval (renpy.get_screen("salary_card_dialog") is None and salary_game.live_cards == ["cook:1"])
        click id "salary_ui_draw_free"
        click id "salary_ui_draw_paid"
        assert eval (renpy.get_screen("salary_card_dialog") is None and salary_game.run.current_money == 2850)
        assert id "salary_ui_lane_gain"
        assert id "salary_ui_lane_neutral"
        assert id "salary_ui_lane_loss"
        assert eval (renpy.get_displayable("salary_table", "salary_ui_lane_empty_gain") is None)
        move id "salary_hand_cook:1"
        run CaptureFocus("salary_gain_position")
        move id "salary_hand_routine:1"
        run CaptureFocus("salary_neutral_position")
        move id "salary_hand_coffee:1"
        run CaptureFocus("salary_loss_position")
        assert eval (salary_test_rect("salary_gain_position")[0] < salary_test_rect("salary_neutral_position")[0] < salary_test_rect("salary_loss_position")[0])
        click id "salary_hand_coffee:1"
        pause until screen "salary_card_dialog"
        assert eval (renpy.get_screen_variable("cid", "salary_card_dialog") == "coffee:1")

    testcase lane_buttons_open_filtered_read_only_cards:
        run Call("salary_test_draw", "lanes", "latte:1")
        pause until screen "salary_table"
        click id "salary_ui_open_lane_gain"
        pause until screen "salary_lane_dialog"
        assert id "salary_ui_lane_dialog_empty"
        click id "salary_ui_close_lane_dialog"
        assert id "salary_ui_worker_focused"

        click id "salary_ui_draw_free"
        assert id "salary_ui_worker_happy"
        click id "salary_ui_draw_free"
        click id "salary_ui_draw_paid"
        click id "salary_ui_open_lane_gain"
        assert id "salary_deck_card_cook:1"
        assert eval renpy.get_displayable("salary_lane_dialog", "salary_deck_card_routine:1") is None
        click id "salary_deck_card_cook:1"
        pause until screen "salary_card_dialog"
        assert eval renpy.get_screen_variable("collection", "salary_card_dialog") == "gain"
        assert eval renpy.get_displayable("salary_card_dialog", "salary_ui_use_card") is None
        keysym "K_ESCAPE"
        pause until not screen "salary_card_dialog"
        assert id "salary_ui_close_lane_dialog"
        click id "salary_ui_close_lane_dialog"

        click id "salary_ui_open_lane_neutral"
        assert id "salary_deck_card_routine:1"
        assert eval renpy.get_displayable("salary_lane_dialog", "salary_deck_card_coffee:1") is None
        click id "salary_ui_close_lane_dialog"
        click id "salary_ui_open_lane_loss"
        assert id "salary_deck_card_coffee:1"
        assert eval renpy.get_displayable("salary_lane_dialog", "salary_deck_card_cook:1") is None
        click id "salary_ui_close_lane_dialog"
        assert eval (salary_game.run.current_money == 2850 and salary_game.live_cards == ["cook:1", "routine:1", "coffee:1"])

    testcase board_worker_reacts_to_crisis_and_unaffordable_costs:
        run Function(salary_test_crisis, "illness:1")
        assert id "salary_ui_worker_tired"
        run Function(salary_test_fixture, "unaffordable")
        assert id "salary_ui_worker_shocked"

    testcase compact_card_wraps_at_thai_word_boundary:
        run Function(salary_test_add_weekend_reward)
        pause .5
        assert eval salary_test_rendered_title_lines(renpy.get_displayable("salary_table", "salary_hand_weekend:1"), "เก็บค่าทำงานวันหยุด")[-1] == "วันหยุด"
        click id "salary_hand_weekend:1"
        pause until screen "salary_card_dialog"
        click id "salary_ui_close_card"

    testcase draw_and_save:
        click id "salary_offer_0"
        click id "salary_ui_confirm_offer"
        pause until eval (salary_game.run.current_state == State.PLAYER_ACTION)
        move id "salary_ui_wallet"
        pause until eval (GetTooltip("salary_table") == "เงินคงเหลือ 3,000 บาท")
        keysym "K_RIGHT" id "salary_ui_wallet"
        pause until eval (GetTooltip("salary_table") == "สัปดาห์ 1 / 4")
        assert eval (renpy.get_displayable("salary_table", "salary_ui_draw_paid") is None)
        assert eval (renpy.get_displayable("salary_table", "salary_ui_end") is None)
        move id "salary_ui_draw_free"
        run CaptureFocus("salary_test_action")
        assert eval (GetTooltip("salary_table") is None)
        assert eval (salary_test_rect("salary_test_action")[0] > 1200 and 0 < renpy.get_displayable("salary_table", "salary_ui_hand_trays").style.ypos - sum(salary_test_rect("salary_test_action")[1::2]) <= 60)
        assert eval (not renpy.variant("small") or salary_test_rect("salary_test_action")[3] >= 96)
        click id "salary_ui_draw_free"
        assert eval (renpy.get_screen("salary_card_dialog") is None and salary_new_draw.payload["cause"] == "free" and salary_game.run.current_week == 1)
        assert eval (renpy.get_displayable("salary_table", "salary_ui_end") is not None)
        assert eval ((renpy.get_displayable("salary_table", "salary_ui_draw_paid") is None) == salary_game.can_draw_free)
        while eval (salary_game.can_draw_free):
            click id "salary_ui_draw_free"
        assert eval (salary_game.free_draw_remaining == 0)
        pause until eval (renpy.get_displayable("salary_table", "salary_ui_draw_free") is None)
        click id "salary_ui_draw_paid"
        assert eval (renpy.get_screen("salary_card_dialog") is None and salary_new_draw.payload["cause"] == "paid")
        assert eval (renpy.get_screen_variable("message", "notify") == "ค่าใช้ชีวิต −150 บาท")
        assert eval (salary_game.run.current_money == 2850 and len(salary_game.battle.active_cards) == salary_game.battle.free_draw_limit + 1)
        click id "salary_ui_owned"
        click id "salary_ui_close_overlay"
        if not eval renpy.variant("small"):
            move id "salary_ui_history"
            pause until eval (GetTooltip("salary_table") == "ประวัติการเล่น")
            assert eval (salary_test_rect("tooltip")[0] - salary_bleed_x < 200 and 0 < renpy.get_displayable("salary_table", "salary_ui_hand_trays").style.ypos - sum(salary_test_rect("tooltip")[1::2]) <= 40)
        click id "salary_ui_history"
        pause until screen "salary_run_history"
        click id "salary_folder_close"
        click id "salary_ui_save"
        pause until screen "save"
        run FileSave(1, confirm=False, page="salary-smoke")
        click id "salary_folder_close"
        pause until not screen "save"
        pause until screen "salary_table"
        click id "salary_ui_draw_paid"
        assert eval (salary_game.run.current_money == 2700)
        run FileLoad(1, confirm=False, page="salary-smoke")
        pause until eval (salary_game.run.current_money == 2850 and len(salary_game.battle.active_cards) == salary_game.battle.free_draw_limit + 1)
        assert eval (salary_game.run.current_week == 1)
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        assert eval (salary_game.battle.result is not None)

    testcase inspect_deck_grid:
        run Call("salary_test_draw", "draw")
        click id "salary_ui_draw_free"
        assert eval salary_game.can_activate("side_job:1")

        click id "salary_ui_owned"
        move id "salary_deck_card_no_cook:1"
        run CaptureFocus("salary_deck_first")
        move id "salary_deck_card_curry:1"
        run CaptureFocus("salary_deck_second")
        move id "salary_deck_card_coffee:2"
        run CaptureFocus("salary_deck_next_row")
        assert eval (salary_test_rect("salary_deck_first")[1] == salary_test_rect("salary_deck_second")[1])
        assert eval (salary_test_rect("salary_deck_first")[0] == salary_test_rect("salary_deck_next_row")[0])
        assert eval (salary_test_rect("salary_deck_first")[1] < salary_test_rect("salary_deck_next_row")[1])

        click id "salary_deck_card_side_job:1"
        pause until screen "salary_card_dialog"
        assert eval (renpy.get_screen_variable("collection", "salary_card_dialog") == "owned")
        assert eval (renpy.get_displayable("salary_card_dialog", "salary_ui_use_card") is None)
        click id "salary_ui_close_deck_card"
        scroll amount 8 pos (1100, 690)
        click id "salary_deck_card_routine:2"
        pause until screen "salary_card_dialog"
        assert eval (renpy.get_screen_variable("cid", "salary_card_dialog") == "routine:2")
        keysym "K_ESCAPE"
        pause until not screen "salary_card_dialog"
        click id "salary_ui_deck_discard"
        assert id "salary_ui_empty_deck"
        click id "salary_ui_deck_owned"
        move id "salary_deck_card_no_cook:1"
        click id "salary_ui_close_overlay"
        assert eval (salary_game.run.current_money == 3000 and salary_game.can_activate("side_job:1"))

    testcase end_confirmation_can_return_without_settling:
        run Function(salary_test_fixture, "zero_draw", "bbq:1")
        click id "salary_ui_draw_free"
        run SetVariable("salary_before_end", salary_game.snapshot())
        click id "salary_ui_end"
        assert screen "confirm"
        assert eval (salary_game.snapshot() == salary_before_end)
        click id "salary_folder_confirm_cancel"
        assert eval (salary_game.snapshot() == salary_before_end)
        click id "salary_ui_end"
        keysym "K_ESCAPE"
        assert eval (salary_game.snapshot() == salary_before_end)
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        assert eval (salary_game.run.current_state == State.CARD_REMOVAL_SELECTION and salary_game.run.current_money == 2700)

    testcase pass_and_surrender:
        run SetVariable("salary_test_offer_choice", salary_game.run.encounter_offer[1])
        click id "salary_offer_1"
        click id "salary_ui_confirm_offer"
        pause until eval (salary_game.run.current_state == State.PLAYER_ACTION)
        assert eval (salary_game.battle.card_id == salary_test_offer_choice)
        run Call("salary_test_draw", "zero_draw")
        pause until screen "salary_table"
        assert eval (renpy.get_displayable("salary_table", "salary_ui_end") is None)
        click id "salary_ui_draw_free"
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        assert eval (salary_game.battle.result["won"] and salary_game.battle.result["power"] == 0)
        run Call("salary_test_draw", "zero_draw", "bbq:1")
        pause until screen "salary_table"
        assert eval (renpy.get_displayable("salary_table", "salary_ui_end") is None)
        click id "salary_ui_draw_free"
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        assert eval (salary_game.run.current_state == State.CARD_REMOVAL_SELECTION and salary_game.run.current_money == 2700)
        click "ไปต่อ"
        pause until eval (salary_game.run.current_state == State.ENCOUNTER_SELECTION)

    testcase removal_can_exceed_the_free_quota:
        run Call("salary_test_draw", "removal", "bbq:1")
        pause until screen "salary_table"
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        click id "salary_hand_routine:1"
        click id "salary_hand_routine:2"
        click id "salary_hand_routine:3"
        assert eval (salary_game.removal_fee == 150 and salary_game.run.current_money == 2700)
        assert id "salary_ui_result_extra"
        assert id "salary_ui_removal_balance"
        click id "salary_ui_result_costs"
        pause until screen "salary_result_costs"
        keysym "K_ESCAPE"
        pause until not screen "salary_result_costs"
        click id "salary_hand_routine:3"
        assert eval (salary_game.removal_fee == 0 and renpy.get_displayable("salary_table", "salary_ui_result_extra") is None)
        click id "salary_hand_routine:3"
        click id "salary_ui_confirm_removal"
        pause until eval (salary_game.run.current_state == State.ENCOUNTER_SELECTION)
        assert eval (salary_game.run.current_money == 2550)
        assert eval ("ค่าเลิกถาวร −150 บาท" in renpy.get_screen_variable("message", "notify"))
        assert eval (set(("routine:1", "routine:2", "routine:3")).issubset(salary_game.run.destroyed_cards))
        click id "salary_ui_owned"
        click id "salary_ui_deck_destroyed"
        click id "salary_deck_card_routine:1"
        pause until screen "salary_card_dialog"
        assert eval (renpy.get_screen_variable("collection", "salary_card_dialog") == "destroyed")
        click id "salary_ui_close_deck_card"
        click id "salary_ui_close_overlay"

    testcase mandatory_cost_ends_game:
        run Function(salary_test_fixture, "unaffordable")
        pause until eval (salary_game.run.current_money == 0)
        assert eval (salary_game.resolution_totals()["shortfall"] == 0)
        assert eval (renpy.get_displayable("salary_table", "salary_ui_draw_free") is None)
        assert eval (renpy.get_displayable("salary_table", "salary_ui_draw_paid") is None)
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        assert eval (salary_game.run.failure_reason == "unaffordable_penalty" and salary_game.run.last_result["total"] == 150)

    testcase removal_cannot_charge_an_unaffordable_extra_fee:
        run Function(salary_test_fixture, "removal", "bbq:1")
        run Function(salary_game._spend, 2700, "fixture", "bbq:1")
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        click id "salary_hand_routine:1"
        click id "salary_hand_routine:2"
        click id "salary_hand_routine:3"
        assert eval (salary_game.run.current_money == 0 and salary_game.removal_fee == 150)
        assert id "salary_ui_removal_balance"
        assert eval (not renpy.get_displayable("salary_table", "salary_ui_confirm_removal").is_sensitive())
        click id "salary_ui_skip_removal"
        assert eval (salary_game.run.current_money == 0 and not salary_game.run.destroyed_cards)

    testcase skipping_removal_keeps_selected_habits_and_pays_no_extra:
        run Function(salary_test_fixture, "removal", "bbq:1")
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        click id "salary_hand_routine:1"
        click id "salary_hand_routine:2"
        click id "salary_hand_routine:3"
        assert eval (salary_game.removal_fee == 150)
        click id "salary_ui_skip_removal"
        assert eval (salary_game.run.current_state == State.ENCOUNTER_SELECTION and salary_game.run.current_money == 2700)
        assert eval (all(not salary_game.run.cards[cid].is_destroyed for cid in ("routine:1", "routine:2", "routine:3")))

    testcase crisis_draw_and_surrender:
        run Function(salary_test_crisis, "illness:1")
        assert eval (renpy.get_displayable("salary_table", "salary_ui_end") is None)
        click id "salary_ui_draw_free"
        assert eval (renpy.get_screen("salary_card_dialog") is None and not salary_game.can_activate("give_up:1"))
        assert eval (salary_game.free_draw_remaining > 0 and salary_game.free_blocked)
        assert eval (renpy.get_displayable("salary_table", "salary_ui_draw_free") is None)
        click id "salary_ui_draw_paid"
        assert eval (salary_game.run.current_money == 2700)
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        assert eval (salary_game.run.failure_reason == "crisis_shortfall")

    testcase crisis_count_then_pass:
        run Function(salary_test_crisis, "broken_phone:1")
        click id "salary_ui_end"
        assert eval (renpy.get_displayable("salary_table", "salary_ui_confirm_count") is None)
        click id "salary_hand_flash:1"
        click id "salary_hand_bogo:1"
        click id "salary_hand_wedding:1"
        click id "salary_ui_confirm_count"
        click id "salary_folder_confirm_cancel"
        assert eval (salary_game.battle.result is None and len(salary_game.battle.counted_choices) == 3)
        click id "salary_ui_confirm_count"
        click id "salary_folder_confirm_accept"
        assert eval (salary_game.battle.base_difficulty == 22 and salary_game.battle.result["won"] and salary_game.battle.result["power"] == 10)

    testcase draw_and_use_from_table:
        run Call("salary_test_draw", "draw")
        pause until screen "salary_table"
        click id "salary_ui_draw_free"
        assert eval (renpy.get_screen("salary_card_dialog") is None and salary_new_draw.source_id == "side_job:1")
        assert eval (salary_game.run.current_money == 3000 and salary_game.can_activate("side_job:1"))
        click id "salary_hand_side_job:1"
        pause until screen "salary_card_dialog"
        assert eval (renpy.get_screen_variable("cause", "salary_card_dialog") is None)
        click id "salary_ui_use_card"
        pause until not screen "salary_card_dialog"
        assert eval (salary_game.run.current_money == 3300 and salary_game.run.cards["side_job:1"].effect_used)
        assert eval (renpy.get_screen_variable("message", "notify") == "รับเงิน +300 บาท")

    testcase effect_draw_places_card_on_table:
        run Call("salary_test_draw", "effect_draw")
        pause until screen "salary_table"
        click id "salary_ui_draw_effect"
        assert eval (renpy.get_screen("salary_card_dialog") is None and salary_new_draw.payload["cause"] == "effect" and salary_game.can_activate("side_job:1"))
        click id "salary_hand_side_job:1"
        pause until screen "salary_card_dialog"
        click id "salary_ui_use_card"
        pause until not screen "salary_card_dialog"
        assert eval (salary_game.run.current_money == 3300 and salary_game.run.cards["side_job:1"].effect_used)

    testcase pending_target_reload:
        run Function(salary_test_fixture, "target")
        pause until screen "salary_table"
        assert eval (renpy.get_displayable("salary_table", "salary_ui_confirm_effect") is None)
        click id "salary_hand_coffee:1"
        assert eval (salary_game.battle.pending_effect.selected == "coffee:1")
        click id "salary_ui_save"
        pause until screen "save"
        run FileSave(2, confirm=False, page="salary-smoke")
        click id "salary_folder_close"
        pause until not screen "save"
        click id "salary_ui_confirm_effect"
        assert eval salary_game.run.cards["coffee:1"].is_destroyed
        run FileLoad(2, confirm=False, page="salary-smoke")
        assert eval (salary_game.battle.pending_effect.selected == "coffee:1")
        assert eval (not salary_game.run.cards["coffee:1"].is_destroyed)
        assert eval (salary_game.run.cards["side_job:1"].effect_used and salary_game.run.current_money == 3300)
        click id "salary_ui_confirm_effect"
        assert eval salary_game.run.cards["coffee:1"].is_destroyed

    testcase sort_reload:
        run Jump("salary_test_sort")
        pause until screen "salary_table"
        assert eval (len(salary_game.battle.pending_effect.sort_order) == 1)
        click id "salary_ui_save"
        pause until screen "save"
        run FileSave(3, confirm=False, page="salary-smoke")
        click id "salary_folder_close"
        pause until not screen "save"
        click id "salary_ui_reset_sort"
        assert eval (len(salary_game.battle.pending_effect.sort_order) == 0)
        run FileLoad(3, confirm=False, page="salary-smoke")
        assert eval (salary_game.run.current_state == State.CARD_SORTING and len(salary_game.battle.pending_effect.sort_order) == 1)
        $ incoming = salary_game.battle.pending_effect.sort_cards[:]
        assert eval (renpy.get_displayable("salary_table", "salary_ui_sort_art_" + incoming[0]) is not None)
        click id ("salary_ui_sort_discard_" + incoming[2])
        assert eval (salary_game.battle.pending_effect.sort_discard == incoming[2])
        assert eval (not salary_game.battle.pending_effect.sort_order)
        click id ("salary_ui_sort_next_" + incoming[1])
        click id ("salary_ui_sort_next_" + incoming[0])
        move id "salary_ui_confirm_sort"
        run CaptureFocus("salary_sort_confirmation")
        assert eval (salary_test_rect("salary_sort_confirmation")[0] >= 1260 and sum(salary_test_rect("salary_sort_confirmation")[1::2]) <= 764)
        click id "salary_ui_confirm_sort"
        assert eval (salary_game.run.current_state == State.PLAYER_ACTION and salary_game.run.player_draw_pile[:2] == [incoming[1], incoming[0]])
        assert eval (incoming[2] in salary_game.run.player_discard_pile)

    testcase victory_ending:
        run Function(salary_test_replay, "easy", "deck_thinning", 20261203)
        assert eval (salary_game.run.is_victory and salary_game.run.crises_defeated == 2)
        click id "salary_ui_terminal"
        pause until id "salary_ending_continue"
        click id "salary_ending_continue"
        click id "salary_ending_continue"
        click id "salary_ending_continue"
        click id "salary_ending_continue"
        click id "salary_ending_continue"
        pause until screen "salary_summary"
        click id "salary_ui_restart"
        pause until screen "salary_difficulty"

    testcase game_over_ending:
        run Function(salary_test_replay, "expert", "random")
        assert eval salary_game.run.is_game_over
        click id "salary_ui_terminal"
        pause until id "salary_ending_continue"
        click id "salary_ending_continue"
        click id "salary_ending_continue"
        click id "salary_ending_continue"
        pause until screen "salary_summary"
        click id "salary_ui_return_menu"
        pause until screen "main_menu"

    testcase payday_auto_progress:
        run MainMenu(confirm=False)
        pause until screen "main_menu"
        click id "salary_ui_start_game"
        pause until screen "salary_difficulty"
        click "เด็กจบใหม่"
        move id "salary_ui_confirm_difficulty"
        run CaptureFocus("salary_test_difficulty_confirm")
        assert eval (salary_test_rect("salary_test_difficulty_confirm")[0] > 960 and salary_test_rect("salary_test_difficulty_confirm")[1] > 750)
        click id "salary_ui_confirm_difficulty"
        pause until screen "salary_phone"
        assert eval (salary_game.run.difficulty_level == "easy")
        pause until eval (renpy.get_screen_variable("step", "salary_phone") == len(SALARY_PAYDAY_STATEMENT) - 1) timeout 12
        assert eval (renpy.get_screen_variable("balance", "salary_phone") == 3600)
        assert id "salary_ui_payday_budget"
        assert id "salary_ui_payday_leave"
        assert eval (renpy.get_displayable("salary_phone", "salary_ui_payday_amount_5").get_all_text() == "-1,900")
        click id "salary_ui_payday_leave"
        pause until screen "salary_new_month"
        assert eval (salary_game.run.current_money == 3600)
        click "เริ่มวันแรก"
        pause until screen "salary_table"

    testcase payday_skip_preserves_each_difficulty_budget:
        parameter (difficulty, label, budget, debt) = [
            ("easy", "เด็กจบใหม่", 3600, -1900), ("normal", "มนุษย์เงินเดือน", 3000, -2500),
            ("hard", "ภาระเยอะ", 2700, -2800), ("expert", "เสาหลักของบ้าน", 2400, -3100)]
        run MainMenu(confirm=False)
        pause until screen "main_menu"
        click id "salary_ui_start_game"
        pause until screen "salary_difficulty"
        click text label
        click id "salary_ui_confirm_difficulty"
        pause until screen "salary_phone"
        click "ข้ามไปยอดคงเหลือ"
        assert id "salary_ui_payday_budget"
        assert eval (renpy.get_screen_variable("balance", "salary_phone") == budget)
        assert eval (renpy.get_displayable("salary_phone", "salary_ui_payday_balance").get_all_text() == "฿{:,}".format(budget))
        assert eval (renpy.get_displayable("salary_phone", "salary_ui_payday_amount_5").get_all_text() == "{:+,}".format(debt))
        click "ออกไปเริ่มวัน"
        pause until screen "salary_new_month"
        assert eval (salary_game.run.difficulty_level == difficulty and salary_game.run.current_money == budget)

    testcase complete_guided_practice_from_menu:
        run MainMenu(confirm=False)
        pause until screen "main_menu"
        click id "salary_ui_tutorial"
        pause until screen "salary_tutorial"
        click pos (1600, 500)
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").step_index == 0)
        assert id "salary_ui_hud"
        assert id "salary_ui_owned"
        click id "salary_offer_0"
        assert eval (renpy.get_screen_variable("offer_pick", "salary_tutorial") == "forgot:1")
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").game.run.current_state == State.ENCOUNTER_SELECTION)
        click id "salary_ui_confirm_offer"
        click id "salary_ui_draw_free"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").preview is None)
        click id "salary_hand_side_job:1"
        click id "salary_ui_use_card"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").game.run.current_money == 3300)
        click id "salary_ui_end"
        click id "salary_folder_confirm_cancel"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").game.run.current_state == State.PLAYER_ACTION)
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        click id "salary_ui_continue_result"
        assert eval ("forgot:1" in renpy.get_screen_variable("guide", "salary_tutorial").game.run.player_discard_pile)
        click id "salary_offer_0"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").game.run.current_state == State.ENCOUNTER_SELECTION)
        click id "salary_ui_confirm_offer"
        click id "salary_ui_draw_free"
        click id "salary_hand_coffee:1"
        click id "salary_ui_close_card"
        click id "salary_ui_draw_free"
        click id "salary_hand_routine:1"
        click id "salary_ui_close_card"
        click id "salary_ui_draw_paid"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").game.run.current_money == 3150)
        click id "salary_hand_lunchbox:1"
        click id "salary_ui_close_card"
        click id "salary_ui_end"
        click id "salary_folder_confirm_accept"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").game.battle.removal_budget == 1)
        click id "salary_hand_coffee:1"
        click id "salary_ui_confirm_removal"
        assert eval ("coffee:1" in renpy.get_screen_variable("guide", "salary_tutorial").game.run.destroyed_cards)
        assert eval renpy.get_screen_variable("guide", "salary_tutorial").game.validate()
        assert eval (salary_game is None)
        click id "salary_tutorial_restart"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").step_index == 0)
        click id "salary_tutorial_exit"
        pause until screen "main_menu"

    testcase guided_practice_returns_to_current_game:
        click "วิธีเล่น"
        click id "salary_ui_practice"
        pause until screen "salary_tutorial"
        click id "salary_offer_0"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").game.run.current_state == State.ENCOUNTER_SELECTION)
        click id "salary_ui_confirm_offer"
        click id "salary_ui_draw_free"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").preview is None)
        click id "salary_hand_side_job:1"
        click id "salary_ui_use_card"
        assert eval (renpy.get_screen_variable("guide", "salary_tutorial").game.run.current_money == 3300)
        keysym "K_ESCAPE"
        pause until not screen "salary_tutorial"
        pause until screen "salary_table"
        assert eval (salary_popup == "rules" and salary_game.run.current_state == State.ENCOUNTER_SELECTION)
        assert eval (salary_game.run.current_money == 3000 and not salary_game.battle)
        click id "salary_ui_close_overlay"
        pause until id "salary_offer_0"
        click id "salary_offer_0"
        assert eval (renpy.get_screen_variable("offer_pick", "salary_table") == salary_game.run.encounter_offer[0])
        click id "salary_ui_confirm_offer"
        assert eval (salary_game.run.current_state == State.PLAYER_ACTION)
