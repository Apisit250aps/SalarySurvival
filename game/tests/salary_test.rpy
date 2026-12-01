# Runs with the Ren'Py CLI test command. Excluded from player builds.
init python:
    def salary_test_fixture(mode):
        global salary_game
        salary_game = Engine(120, "normal", salary_content)
        g = salary_game
        g.dispatch("begin")
        encounter = "rain:1"
        if encounter not in g.run.encounter_offer:
            g._move(encounter, "encounter_offer")
        assert g.dispatch("select_encounter", encounter).success
        field = {"target": ("latte:1", "coffee:1", "side_job:1"), "sort": ("cod:1",)}[mode]
        for cid in field:
            g._move(cid, "active_cards")
            g.run.cards[cid].placement_type = "additional"
        if mode == "target":
            assert g.dispatch("activate_effect", "side_job:1").success
            assert g.dispatch("activate_effect", "latte:1").success
            assert g.dispatch("select_target", "coffee:1").success
        else:
            assert g.dispatch("activate_effect", "cod:1").success
            assert g.dispatch("sort_next", g.battle.pending_effect.sort_cards[-1]).success
        renpy.restart_interaction()

    def salary_test_replay(difficulty, policy):
        import sys
        from pathlib import Path
        tools = str(Path(config.basedir) / "tools")
        sys.path.insert(0, tools)
        try:
            from simulate import Strategy
        finally:
            sys.path.remove(tools)
        global salary_game
        salary_game = Engine(20261201, difficulty, salary_content)
        driver = Strategy(policy, salary_game.run.seed)
        for _ in range(1800):
            if salary_game.run.is_victory or salary_game.run.is_game_over:
                salary_game.validate()
                renpy.restart_interaction()
                return
            driver.act(salary_game)
        raise AssertionError("Run did not end")

label salary_test_target:
    $ salary_test_fixture("target")
    call screen salary_table
    return

label salary_test_sort:
    $ salary_test_fixture("sort")
    call screen salary_table
    return

testsuite salary:
    before testcase:
        if not screen "main_menu":
            run MainMenu(confirm=False)
        click "เริ่มเกมใหม่"
        pause until screen "salary_difficulty"
        click "มนุษย์เงินเดือน"
        advance until screen "salary_table"
        assert eval (salary_game.run.current_money == 3000)
        assert eval (len(salary_game.run.available_crises) == 2)

    testcase draw_and_save:
        click id "salary_offer_0"
        click "จั่วฟรี"
        click "จ่าย 150 บาท เพื่อจั่ว"
        assert eval (salary_game.run.current_money == 2850 and len(salary_game.battle.active_cards) == 2)
        click "กองการ์ด"
        click "ปิด"
        click "บันทึก"
        pause until screen "save"
        run FileSave(1, confirm=False, page="salary-smoke")
        click "Return"
        pause until not screen "save"
        pause until screen "salary_table"
        click "จ่าย 150 บาท เพื่อจั่ว"
        assert eval (salary_game.run.current_money == 2700)
        run FileLoad(1, confirm=False, page="salary-smoke")
        assert eval (salary_game.run.current_money == 2850 and len(salary_game.battle.active_cards) == 2)
        click "ยืนยันจบเหตุการณ์"
        assert eval (salary_game.battle.result is not None)

    testcase pending_target_reload:
        run Jump("salary_test_target")
        pause until screen "salary_table"
        assert eval (salary_game.battle.pending_effect.selected == "coffee:1")
        click "บันทึก"
        pause until screen "save"
        run FileSave(2, confirm=False, page="salary-smoke")
        click "Return"
        pause until not screen "save"
        click "ยืนยันกำจัดถาวร"
        assert eval salary_game.run.cards["coffee:1"].is_destroyed
        run FileLoad(2, confirm=False, page="salary-smoke")
        assert eval (salary_game.battle.pending_effect.selected == "coffee:1")
        assert eval (not salary_game.run.cards["coffee:1"].is_destroyed)
        assert eval (salary_game.run.cards["side_job:1"].effect_used and salary_game.run.current_money == 3300)
        click "ยืนยันกำจัดถาวร"
        assert eval salary_game.run.cards["coffee:1"].is_destroyed

    testcase sort_reload:
        run Jump("salary_test_sort")
        pause until screen "salary_table"
        assert eval (len(salary_game.battle.pending_effect.sort_order) == 1)
        click "บันทึก"
        pause until screen "save"
        run FileSave(3, confirm=False, page="salary-smoke")
        click "Return"
        pause until not screen "save"
        click "เริ่มจัดใหม่"
        assert eval (len(salary_game.battle.pending_effect.sort_order) == 0)
        run FileLoad(3, confirm=False, page="salary-smoke")
        assert eval (salary_game.run.current_state == State.CARD_SORTING and len(salary_game.battle.pending_effect.sort_order) == 1)

    testcase victory_ending:
        run Function(salary_test_replay, "easy", "deck_thinning")
        assert eval (salary_game.run.is_victory and salary_game.run.crises_defeated == 2)
        click "ดูฉากจบและสถิติ"
        advance until screen "salary_summary"
        click "เริ่มเดือนใหม่"
        pause until screen "salary_difficulty"

    testcase game_over_ending:
        run Function(salary_test_replay, "expert", "random")
        assert eval salary_game.run.is_game_over
        click "ดูฉากจบและสถิติ"
        advance until screen "salary_summary"
        click "กลับเมนูหลัก"
        pause until screen "main_menu"
