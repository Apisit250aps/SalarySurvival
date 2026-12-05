init python:
    SALARY_ZONE_LABELS = {"free": "ฟรี", "additional": "จั่วเพิ่ม"}
    SALARY_TABLE_LANES = (
        ("gain", "+", "เพิ่มพลัง", "#aedbc1", "ยังไม่มีการ์ดเพิ่มพลัง"),
        ("neutral", "0", "คงเดิม", "#e5dac3", "ยังไม่มีการ์ดพลัง 0"),
        ("loss", "−", "ลดพลัง", "#f0b3a9", "ยังไม่มีการ์ดลดพลัง"),
    )
    SALARY_LANE_TITLES = {key: title for key, _, title, _, _ in SALARY_TABLE_LANES}
    SALARY_LANE_EMPTY = {key: empty for key, _, _, _, empty in SALARY_TABLE_LANES}

    def salary_table_cards(game):
        lanes = {key: [] for key in SALARY_LANE_TITLES}
        removed = []
        for cid in reversed(game.battle.active_cards):
            if game.run.cards[cid].is_destroyed:
                removed.append((cid, None))
                continue
            power = game.effective_card_power(cid)
            key = "gain" if power > 0 else "loss" if power < 0 else "neutral"
            lanes[key].append((cid, power))
        lanes["neutral"].extend(removed)
        return lanes

    def salary_board_worker_mood(game):
        result = game.battle.result
        if result:
            if result["paid"] < result["total"]:
                return "shocked"
            return "happy" if result["won"] else "tired"

        totals = game.resolution_totals()
        if not game.first_free_draw_required:
            if totals["total"] > game.run.current_money:
                return "shocked"
            if totals["won"]:
                return "happy"
        if game.in_crisis or totals["passive"] or totals["power"] < 0:
            return "tired"
        return "focused"

    def salary_table_draws(game):
        draws = {}
        for event in reversed(game.run.events):
            if event.event_type in ("ENCOUNTER_SELECTED", "CRISIS_SELECTED"):
                break
            if event.event_type == "CARD_DRAWN":
                draws.setdefault(event.source_id, event)
        return draws

    SALARY_DRAW_LABELS = {
        "free": "ฟรี",
        "paid": "มีค่าใช้จ่าย",
        "effect": "จากทักษะ",
        "exchange": "จั่วมาแทน",
        "bottom_replacement": "จั่วมาแทน",
    }
    SALARY_POPUPS = {
        "owned": "กิจวัตร", "ready": "กองจั่ว", "active": "บนโต๊ะ", "discard": "กองพัก",
        "destroyed": "เลิกแล้ว", "rules": "วิธีเล่น",
        "history": "ประวัติ",
    }
    SALARY_LIFE_TABS = (("owned", "ทั้งหมด"), ("ready", "กองจั่ว"),
                        ("active", "บนโต๊ะ"), ("discard", "กองพัก"), ("destroyed", "เลิกแล้ว"))
    SALARY_DECK_DESCRIPTIONS = {
        "owned": "นิสัย ทักษะ และความเครียดที่ยังอยู่ในเดือนนี้",
        "ready": "การ์ดที่จั่วได้เมื่อกด «ใช้ชีวิตต่อ»",
        "active": "การ์ดที่อยู่บนโต๊ะในเหตุการณ์นี้",
        "discard": "เกมจะสับการ์ดเหล่านี้กลับเมื่อกองจั่วหมด",
        "destroyed": "การ์ดที่เลิกใช้แล้วสำหรับเดือนนี้",
    }
    SALARY_PHASES = ("ช่วงเขียว", "ช่วงเหลือง", "ช่วงแดง")
    SALARY_WEEK_BACKGROUNDS = ("#0a1422", "#0d1926", "#161924", "#201925")
    SALARY_FAILURES = {"unaffordable_penalty": "เงินไม่พอชำระค่าใช้จ่าย", "crisis_shortfall": "พลังไม่ถึงเป้าวิกฤต", "no_legal_action": "ไม่มีเหตุการณ์ให้เล่นต่อ"}
    SALARY_EVENT_LABELS = {
        "CARD_DRAWN": "จั่วการ์ด", "DECK_SHUFFLED": "สับการ์ดกลับเข้ากองจั่ว", "STRESS_ADDED": "เพิ่มความเครียด",
        "MONEY_GAINED": "เงินเข้า", "MONEY_SPENT": "เงินออก", "CARD_DESTROYED": "เลิกถาวร",
        "EFFECT_ACTIVATED": "ใช้ทักษะ", "EFFECT_COPIED": "ใช้ทักษะแบบเดียวกัน",
        "CARD_EXCHANGED": "สลับการ์ด", "CARD_MOVED_TO_BOTTOM": "ย้ายการ์ดไปท้ายกอง",
        "ENCOUNTER_WON": "รับมือเหตุการณ์สำเร็จ", "ENCOUNTER_LOST": "แพ้เหตุการณ์",
        "WEEK_COMPLETED": "จบสัปดาห์", "CRISIS_DEFEATED": "ผ่านวิกฤต",
        "CRISIS_SELECTED": "เลือกวิกฤต", "ENCOUNTER_SELECTED": "เลือกเหตุการณ์",
        "DAY_ADVANCED": "บันทึกวัน", "GAME_STARTED": "เริ่มเดือน", "GAME_OVER": "จบเกม", "GAME_WON": "ถึงวันเงินเดือนออก",
        "DIFFICULTY_REDUCED": "ลดเป้าหมาย", "POWER_NULLIFIED": "พลังเป็นศูนย์",
        "POWER_DOUBLED": "คูณพลัง", "EFFECT_RESOLVED": "หยุดใช้ทักษะ", "CARDS_SORTED": "จัดลำดับการ์ดในกองจั่ว",
    }

    def salary_event_line(game, event):
        title = SALARY_EVENT_LABELS.get(event.event_type, event.event_type)
        cards = " → ".join(game.display_name(cid) for cid in (event.source_id, event.target_id) if cid in game.run.cards)
        data = event.payload
        details = ""
        if event.event_type == "GAME_STARTED":
            details = "ระดับ {}".format(game.profile["name"])
        elif "balance" in data:
            sign = "−" if event.event_type == "MONEY_SPENT" else "+"
            details = "{}{} คงเหลือ {}".format(sign, salary_cash(data["amount"]), salary_cash(data["balance"]))
        elif "shortfall" in data:
            details = "พลัง {} / {} จ่าย {}".format(data["power"], data["difficulty"], salary_cash(data["paid"]))
        elif "difficulty" in data:
            details = "เป้าหมาย {}".format(data["difficulty"])
        elif "day" in data:
            details = "วันที่ {}".format(data["day"])
        elif "week" in data:
            details = "สัปดาห์ {}".format(data["week"])
        return "  ".join(str(item) for item in (event.sequence_number, title, cards, details) if item)

    def salary_end_choice(g, totals):
        total = totals["total"]
        if total > g.run.current_money:
            return "จบเกม", "salary_danger", "ต้องจ่าย {} แต่เงินไม่พอ เกมจะจบ".format(salary_cash(total))
        if totals["won"]:
            return "สรุปผล", "salary_primary", ("จ่ายค่าความเครียด " + salary_cash(total)) if total else ""
        if g.in_crisis:
            detail = "พลังไม่ถึงเป้า เกมจะจบ"
            if total:
                detail = "จ่ายค่าความเครียด {} แล้วเกมจะจบ".format(salary_cash(total))
            return "จบเหตุการณ์", "salary_danger", detail
        return "จบเหตุการณ์", "salary_danger", "จ่าย {} แล้วเล่นต่อ".format(salary_cash(total))

    def salary_end_confirmation(g, command, label, tone, detail, guide=None):
        back_label = "กลับไปเลือกการ์ด" if command == "confirm_counted_cards" else "กลับไปเล่นต่อ"
        copy = (label + "?", detail or "บันทึกผลของ «{}»".format(g.display_name(g.battle.card_id)), label, back_label)
        confirm_style = "salary_folder_danger" if tone == "salary_danger" else "salary_folder_primary"
        return Confirm(label, salary_button(command, guide=guide), copy=copy, confirm_style=confirm_style)

    def salary_deck_items(game, tab):
        cards = {
            "owned": game.owned_cards, "ready": game.run.player_draw_pile, "active": game.live_cards,
            "discard": game.run.player_discard_pile, "destroyed": game.run.destroyed_cards,
        }[tab]
        return sorted(cards, key=lambda cid: (game.display_name(cid), cid))

    def salary_ledger_paper():
        return Frame("images/gui/results/ledger-paper.png", 20, 20)


transform salary_card_pop(delay=0.0):
    alpha 0.0
    yoffset 34
    zoom .96
    pause delay
    easeout .27 alpha 1.0 yoffset -7 zoom 1.01
    easein .13 yoffset 0 zoom 1.0

transform salary_panel_arrive:
    alpha .35
    yoffset 16
    easeout .24 alpha 1.0 yoffset 0

transform salary_fade_arrive:
    alpha .15
    easeout .40 alpha 1.0

screen salary_table():
    default offer_pick = None
    default road_week = None
    use salary_board(salary_game, popup=salary_popup, offer_pick=offer_pick, road_week=road_week)
    use salary_tooltip("salary_table")

screen salary_board(g, guide=None, popup="", offer_pick=None, road_week=None):
    $ run = g.run
    $ phase = run.current_state
    $ choosing = phase in (State.ENCOUNTER_SELECTION, State.CRISIS_SELECTION)
    $ ended = phase in (State.VICTORY, State.GAME_OVER)
    $ changing_week = phase == State.WEEK_TRANSITION
    $ selection_sheet = choosing or changing_week or popup in ("calendar", "crises")
    add Solid(SALARY_WEEK_BACKGROUNDS[min(run.current_week - 1, len(SALARY_WEEK_BACKGROUNDS) - 1)]) at salary_bleed
    if selection_sheet:
        use salary_backdrop("images/backgrounds/bangkok-morning.webp")
        add Solid("#14291e77") at salary_bleed
    elif g.battle and not ended:
        $ battle_art = salary_event_background(g.definition(g.battle.card_id))
        if battle_art:
            use salary_backdrop(battle_art)
            add "gui/salary-scene-shade.png" at salary_bleed

    if popup and popup not in ("calendar", "crises"):
        use salary_overlay(g, popup)
    else:
        if not ended:
            use salary_hud(g, locked=(guide is not None or bool(popup)), overlay_open=bool(popup))
        if selection_sheet:
            $ mode = popup or ("calendar" if changing_week else "")
            use salary_offer(g, mode, guide, offer_pick, road_week, bool(popup)) id ("salary_sheet_" + mode + phase.value)
        elif ended:
            use salary_terminal(g)
        elif g.battle:
            use salary_battle(g, guide) id ("salary_board_" + g.battle.card_id)

screen salary_hud(g, locked=False, overlay_open=False):
    $ run = g.run
    $ at_crisis = g.in_crisis or run.current_state == State.CRISIS_SELECTION
    $ week_label = "สัปดาห์ {} / {}".format(run.current_week, g.config["total_weeks"])
    if at_crisis:
        $ week_label += " วิกฤต"
    frame:
        id "salary_ui_hud"
        background "images/gui/hud/folder-spine.png"
        xysize (1792, 96)
        padding (40, 13)
        xpos 64
        ypos 24
        fixed:
            hbox:
                yalign .5
                spacing 8
                use salary_icon_value("wallet", "฿{:,}".format(run.current_money), "เงินคงเหลือ " + salary_cash(run.current_money), not locked)
                use salary_icon_value("calendar", week_label, week_label, not locked,
                    [SetScreenVariable("road_week", None), SetVariable("salary_popup", "calendar")])
                use salary_icon_value("stress", run.stress_cards_introduced, "พบความเครียด {} ครั้ง".format(run.stress_cards_introduced), not locked)
            if not overlay_open:
                hbox:
                    xalign 1.0
                    yalign .5
                    spacing 8
                    use salary_labeled_button("deck", "กิจวัตร", (None if locked else SetVariable("salary_popup", "owned")), "salary_ui_owned")
                    use salary_labeled_button("alert", "ประกาศฉุกเฉิน", (None if locked else SetVariable("salary_popup", "crises")), "salary_ui_emergency")
                    use salary_labeled_button("help", "วิธีเล่น", (None if locked else SetVariable("salary_popup", "rules")), "salary_ui_help")
                    $ save = None if locked else ShowMenu("save")
                    $ preferences = None if locked else ShowMenu("preferences")
                    if renpy.variant("small"):
                        use salary_labeled_button("save", "บันทึก", save, "salary_ui_save")
                        use salary_labeled_button("settings", "ตั้งค่า", preferences, "salary_ui_settings")
                    else:
                        use salary_icon_button("save", "บันทึกเกม", save)
                        use salary_icon_button("settings", "ตั้งค่าเกม", preferences)

screen salary_event_calendar_header(g, road, close=None):
    fixed:
        xysize (1264, 65)
        fixed:
            id "salary_ui_event_calendar_binding"
            xysize (1264, 58)
            ypos -48
            for ring in range(8):
                add "images/gui/calendar/event-calendar-ring.png" xpos (65 + ring * 155)
        vbox:
            xpos 12
            yalign .5
            spacing -4
            text ("เส้นทางถึงวันเงินเดือนออก" if road else "ปฏิทินเหตุการณ์") style "salary_card_title" size 42
            if not road:
                text "เลือกเหตุการณ์ที่จะรับมือ" style "salary_card_note" size 24
        hbox:
            align (1.0, .5)
            spacing 14
            frame:
                id "salary_ui_event_calendar_week"
                background salary_calendar_cell("#efdfbb")
                padding (16, 10)
                yalign .5
                hbox:
                    spacing 9
                    add salary_icon("calendar", 27, "#305044") yalign .5
                    text ("สัปดาห์ {} / {}".format(g.run.current_week, g.config["total_weeks"])) style "salary_card_title" size 29 yalign .5
            if close:
                textbutton "ปิด" id "salary_ui_close_overlay" style "salary_folder_action" yalign .5 action close

screen salary_offer(g, mode, guide=None, offer_pick=None, road_week=None, can_close=False):
    $ phase = g.run.current_state
    $ calendar = mode == "calendar"
    $ crisis = mode == "crises" or phase == State.CRISIS_SELECTION
    $ choosing = phase == (State.CRISIS_SELECTION if crisis else State.ENCOUNTER_SELECTION)
    $ event_calendar = choosing and not crisis
    $ command = "select_crisis" if crisis else "select_encounter"
    $ title = "เส้นทางถึงวันเงินเดือนออก" if calendar else "ประกาศฉุกเฉิน" if crisis else "เลือกเหตุการณ์ที่จะรับมือ"
    if choosing and crisis and not calendar and g.encounter_weeks < g.config["total_weeks"]:
        $ title = "สัปดาห์ {} วิกฤต".format(g.run.current_week)
    $ emblem = "calendar" if calendar else "alert" if crisis else "skill-target"
    $ close = [SetScreenVariable("road_week", None), SetVariable("salary_popup", "")] if calendar else SetVariable("salary_popup", "")
    $ offers = g.run.available_crises if crisis else g.run.encounter_offer
    if mode == "crises" and not choosing:
        $ offers = g.run.available_crises + ([g.battle.card_id] if g.in_crisis else []) + g.run.defeated_crises
    $ picked = offer_pick if choosing and offer_pick in offers else None

    if can_close:
        key "game_menu" action close
    if event_calendar:
        $ offer_background = Frame("images/gui/calendar/event-calendar-stock.png", 36, 62, 36, 34)
    elif crisis:
        $ offer_background = Frame("images/gui/board/crisis-docket.png", 24, 24)
    else:
        $ offer_background = salary_card_corner(8, "#f8f2e6")
    frame:
        id "salary_ui_offer_dialog"
        background offer_background
        xsize 1300
        xalign .5
        yalign (.85 if event_calendar and calendar else .54)
        padding ((18, 48, 18, 24) if event_calendar else (18, 16))
        at ([salary_fade_arrive] if renpy.game.preferences.transitions else [])
        vbox:
            spacing 10
            if event_calendar:
                use salary_event_calendar_header(g, calendar, close if can_close else None)
                use salary_folder_rule()
            else:
                frame:
                    id ("salary_ui_crisis_heading" if crisis else None)
                    background ("images/gui/board/crisis-heading.png" if crisis else salary_card_corner(8, "#233f36"))
                    xsize 1264
                    padding (20, 10)
                    fixed:
                        xysize (1224, 53)
                        hbox:
                            spacing 12
                            yalign .5
                            add salary_icon(emblem, 34, "#ffceaf" if crisis else "#e1eab6") yalign .5
                            text title style "salary_title" size 42 yalign .5
                        if can_close:
                            textbutton "ปิด" id "salary_ui_close_overlay" style "salary_button" action close align (1.0, .5)
            if calendar:
                use salary_payday_road(g, road_week, interactive=True)
                if choosing:
                    text ("ประกาศฉุกเฉิน" if crisis else "เลือกเหตุการณ์ถัดไป") style "salary_card_title" size 27
            if crisis and choosing:
                text "ถ้าพลังไม่ถึงเป้าหรือจ่ายค่าใช้จ่ายไม่ได้ เกมจะจบ" style "salary_card_note" size 24 color "#772f36"
            if offers:
                $ groups = [offers[first:first+2] for first in range(0, len(offers), 2)]
                for row in groups:
                    hbox:
                        xalign .5
                        spacing 12
                        for cid index cid in row:
                            $ pick = SetScreenVariable("offer_pick", cid) if choosing else None
                            if pick is not None and guide:
                                $ next_step = guide.action("preview_encounter", cid)
                                $ pick = [pick, next_step] if next_step is not None else None
                            if crisis and guide is None:
                                $ choose_from_detail = Function(renpy.set_screen_variable, "offer_pick", cid, screen="salary_table") if choosing else None
                                $ operation = Show("salary_situation_detail", g=g, cid=cid, pick=choose_from_detail)
                            else:
                                $ operation = pick
                            use salary_offer_card(g, cid, offers.index(cid), crisis, operation,
                                chosen=(cid == picked), compact=calendar, calendar_page=event_calendar)
            elif calendar and g.battle:
                hbox:
                    spacing 24
                    use salary_current_situation(g, guide, compact=True)
                    text "กำลังรับมือ" style "salary_card_title" size 30 yalign .5
            elif choosing or crisis:
                text "ไม่มีสถานการณ์ให้เลือก" style "salary_card_title" size 28 xalign .5

            if choosing:
                $ accept = salary_button(command, picked, guide=guide) if picked is not None else None
                $ clear_offer = [SetScreenVariable("offer_pick", None)]
                if guide is None:
                    $ clear_offer.append(SetScreenVariable("road_week", None))
                $ confirm_offer = clear_offer + [accept] if accept is not None else None
                hbox:
                    xalign 1.0
                    use salary_labeled_button("skill-target", "รับมือเรื่องนี้", confirm_offer,
                        "salary_ui_confirm_offer", "salary_offer_confirm", width=236, sound=None)
            elif phase == State.WEEK_TRANSITION:
                use salary_labeled_button("calendar", "เลือกสถานการณ์", salary_button("continue_week"),
                    tone="salary_primary", sound=None)


style salary_scene_body is salary_body:
    color "#fffaf2"
    outlines [(1, "#09111fbd", 0, 1)]

style salary_scene_heading is salary_scene_body:
    size 36

style salary_scene_muted is salary_scene_body:
    size 23
    color "#ecedf2"

style salary_scene_label is salary_scene_body:
    size 22
    color "#fff2d6"

screen salary_battle(g, guide=None):
    $ phase = g.run.current_state
    $ resolving = phase in (State.CARD_REMOVAL_SELECTION, State.ENCOUNTER_CLEANUP)
    $ tile_height = salary_hand_tile_size()[1]
    $ hand_extra = tile_height - 184 + round(44 * (salary_card_scale() - 1))
    $ mood = salary_board_worker_mood(g)
    $ worker = salary_asset("images/characters/worker/{}.webp".format(mood))

    if worker:
        add worker:
            id ("salary_ui_worker_" + mood)
            xpos 1856
            xanchor 1.0
            ypos (130 if resolving else 202)
            xysize (386, 250 if resolving else 306)
            fit "contain"

    vbox:
        xpos 64
        ypos 144
        xsize 410
        spacing 8
        use salary_current_situation(g, guide)
        if phase == State.PLAYER_ACTION:
            $ warning = ""
            if not g.can_draw:
                $ warning = "ไม่มีการ์ดให้จั่ว"
            elif g.free_draw_remaining and g.free_blocked:
                $ warning = "การ์ดความเครียด|ขัดขวาง|การจั่วฟรี"
            elif not g.can_draw_free and not g.can_draw_paid:
                $ warning = "เงินไม่พอ|ใช้ชีวิตต่อ"
            if warning or g.passive_penalty:
                frame:
                    background salary_card_corner(8, "#202f31ec")
                    padding (13, 8)
                    vbox:
                        xsize 384
                        spacing 4
                        if warning:
                            use salary_help_row("stress", warning)
                        if g.passive_penalty:
                            use salary_help_row("wallet", "ความเครียด ฿{:,}".format(g.passive_penalty))

    fixed:
        xpos 64
        ypos (708 - hand_extra)
        xysize (190 if renpy.variant("small") else 60, 56)
        $ history = None if guide else ShowMenu("salary_run_history")
        if renpy.variant("small"):
            use salary_labeled_button("history", "ประวัติ", history, "salary_ui_history")
        else:
            use salary_icon_button("history", "ประวัติการเล่น", history)

    if not resolving:
        frame:
            style "salary_panel"
            xpos 1856
            xanchor 1.0
            ypos (764 - hand_extra)
            yanchor 1.0
            xfill False
            xmaximum 586
            padding (22, 16)
            vbox:
                spacing 10
                if phase == State.CARD_SORTING:
                    viewport:
                        xsize 530
                        ymaximum 416
                        yfill False
                        mousewheel ("change" if guide is None else False)
                        draggable (guide is None)
                        scrollbars "vertical"
                        vscrollbar_xsize 6
                        vscrollbar_unscrollable "hide"
                        vscrollbar_base_bar Solid("#ffffff28")
                        vscrollbar_thumb Solid("#fff3deaa")
                        vbox:
                            xsize 506
                            spacing 10
                            use salary_action_controls(g, guide)
                else:
                    use salary_action_controls(g, guide)

    if phase != State.CARD_REMOVAL_SELECTION:
        use salary_hand(g, guide, hand_extra, tile_height)
    if resolving:
        use salary_result_sheet(g, guide)


screen salary_hand(g, guide, hand_extra, tile_height):
    $ cards = g.battle.active_cards
    $ lanes = salary_table_cards(g)
    $ draws = salary_table_draws(g)
    $ new_draw = salary_new_draw if guide is None else guide.latest_draw
    frame:
        id "salary_ui_hand_trays"
        style "salary_panel"
        xpos 64
        ypos (780 - hand_extra)
        xysize (1792, 276 + hand_extra)
        padding (16, 9)
        vbox:
            spacing 4
            hbox:
                spacing 16
                add salary_icon("skill-target", 22, "#dce9bd") yalign .5
                text "การ์ดบนโต๊ะ" style "salary_scene_label"
                text str(len(cards)) style "salary_scene_muted" size 18 yalign .5
            hbox:
                spacing 10
                for key, mark, label, accent, empty_text index key in SALARY_TABLE_LANES:
                    $ entries = lanes[key]
                    $ arriving = new_draw if new_draw and any(cid == new_draw.source_id for cid, _ in entries) else None
                    use salary_hand_lane(g, key, mark, label, accent, empty_text, entries, draws, arriving, guide, tile_height)

style salary_lane_browse is button:
    background salary_card_corner(8, "#ffe39a")
    hover_background salary_card_corner(8, "#fff0bc")
    activate_sound SALARY_UI_CLICK
    padding (0, 0)
    keyboard_focus True

screen salary_hand_lane(g, key, mark, label, accent, empty_text, entries, draws, arriving, guide, tile_height):
    frame:
        id ("salary_ui_lane_" + key)
        background Frame("images/gui/board/lane-{}.png".format(key), 16, 38, 16, 16)
        xysize (580, tile_height + 46 + round(25 * (salary_card_scale() - 1)))
        padding (8, 5)
        vbox:
            spacing 2
            fixed:
                xysize (564, 34)
                hbox:
                    yalign .5
                    spacing 10
                    text (mark + "  " + label) style "salary_scene_label" size 24 color accent
                    text str(sum(power is not None for _, power in entries)) style "salary_scene_label" size 22 color "#f7f5e9" yalign .5
                    if arriving:
                        text "จั่วล่าสุด" style "salary_scene_label" size 21 yalign .5
                    $ removed = sum(power is None for _, power in entries)
                    if removed:
                        text ("เลิกใช้แล้ว {}".format(removed)) style "salary_scene_muted" size 17 yalign .5
                if guide is None:
                    button:
                        id ("salary_ui_open_lane_" + key)
                        style "salary_lane_browse"
                        xysize (76, 34)
                        align (1.0, .5)
                        alt ("ดูการ์ด" + label)
                        action Show("salary_lane_dialog", lane=key)
                        add salary_icon("deck", 24, "#3d2c1d") align (.5, .5)
            if entries:
                $ newest = max((draws[cid].sequence_number for cid, _ in entries if cid in draws), default=0)
                viewport:
                    id ("salary_lane_scroll_{}_{}".format(key, newest))
                    xysize (564, tile_height)
                    mousewheel ("horizontal-change" if guide is None else False)
                    arrowkeys False
                    draggable (guide is None)
                    scrollbars "horizontal"
                    scrollbar_ysize 6
                    scrollbar_unscrollable "hide"
                    scrollbar_base_bar Solid("#ffffff28")
                    scrollbar_thumb Solid("#fff3deaa")
                    hbox:
                        spacing 8
                        for cid, power index cid in entries:
                            $ animate = arriving is not None and cid == arriving.source_id
                            $ cause = draws[cid].payload["cause"] if cid in draws else None
                            use salary_hand_card(g, cid, power, cause, animate, guide)
            else:
                fixed:
                    xysize (564, tile_height)
                    hbox:
                        align (.5, .45)
                        spacing 9
                        add salary_icon("deck", 23, accent) yalign .5
                        text empty_text id ("salary_ui_lane_empty_" + key) style "salary_scene_label" size 23 color accent yalign .5


screen salary_player_actions(g, guide=None):
    $ first_draw_required = g.first_free_draw_required
    $ pending, _ = g.next_resolution_choice()
    $ advance = "รับมือต่อ" if g.in_crisis else "ใช้ชีวิตต่อ"
    $ free = g.free_draw_remaining
    if first_draw_required:
        $ label, tone, detail = "", "salary_primary", ("กด «{}» ก่อนสรุป".format(advance))
    elif pending == "half_count":
        $ label, tone, detail = "เลือกการ์ดที่จะนับพลัง", "salary_primary", "เลือกการ์ดก่อนสรุปผล"
    elif pending:
        $ label, tone, detail = "เลือกการ์ดพลังสูงสุด", "salary_primary", "เลือกการ์ดที่จะลดพลังเหลือ 0"
    else:
        $ label, tone, detail = salary_end_choice(g, g.resolution_totals())
    $ power_label = "พลัง {}{} / เป้า {}".format("≈ " if pending == "half_count" else "", g.current_power, g.battle.effective_difficulty)
    hbox:
        spacing 10
        add salary_icon("skill-target", 28, "#f5d99b") yalign .5
        text power_label id "salary_ui_action_power" style "salary_scene_heading" size 32 yalign .5
    if detail:
        text detail style "salary_scene_muted" xmaximum 542
    hbox:
        spacing 10
        $ draw_tone = "salary_primary" if first_draw_required or tone == "salary_danger" else "salary_button"
        if g.can_draw_free:
            use salary_labeled_button("advance", advance, salary_button("draw_free_card", guide=guide),
                "salary_ui_draw_free", draw_tone, "ฟรี {}".format(free), sound=None, touch_target=True)
        elif g.can_draw_paid:
            use salary_labeled_button("advance", advance, salary_button("draw_paid_card", guide=guide),
                "salary_ui_draw_paid", draw_tone, "฿{:,}".format(g.paid_draw_cost), sound=None, touch_target=True)
        if not first_draw_required:
            $ end_action = salary_button("end_encounter", guide=guide) if pending else salary_end_confirmation(g, "end_encounter", label, tone, detail, guide=guide)
            use salary_labeled_button("wallet" if tone == "salary_danger" else "skill-target", label,
                end_action, "salary_ui_end", tone, sound=None, touch_target=True)

screen salary_action_controls(g, guide=None):
    $ b = g.battle
    $ phase = g.run.current_state
    if phase == State.PLAYER_ACTION:
        use salary_player_actions(g, guide)
    elif phase == State.EFFECT_TARGET_SELECTION:
        use salary_target_controls(g)
    elif phase == State.EFFECT_RESOLUTION:
        $ pending = b.pending_effect
        text ("ใช้ทักษะได้อีก {} ครั้ง".format(pending.remaining) if g.can_draw else "ตอนนี้จั่วเพิ่มไม่ได้") style "salary_scene_body"
        hbox:
            spacing 10
            if g.can_draw:
                textbutton "ใช้ทักษะต่อ" id "salary_ui_draw_effect" style "salary_primary" activate_sound None action salary_button("draw_effect_card")
            use salary_finish_effect(pending)
    elif phase in (State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION):
        if b.resolution_input == "half_count":
            $ required_stress, eligible, slots = g.half_count()
            text "เลือกการ์ดที่จะนับพลัง" style "salary_scene_heading"
            text ("เลือก {} / {} นับความเครียด {} อัตโนมัติ".format(len(b.counted_choices), slots, len(required_stress))) style "salary_scene_body"
            if len(b.counted_choices) == slots:
                $ label, tone, detail = salary_end_choice(g, g.resolution_totals())
                if detail:
                    text detail style "salary_scene_muted" xmaximum 542
                textbutton label id "salary_ui_confirm_count" style tone activate_sound None action salary_end_confirmation(g, "confirm_counted_cards", label, tone, detail)
        else:
            text "เลือกการ์ดที่จะลดพลังเหลือ 0" style "salary_scene_heading"
            text ("{} ทำให้การ์ดพลังบวกสูงสุดเหลือพลัง 0".format(g.display_name(b.resolution_input))) style "salary_scene_body"
    elif phase == State.CARD_SORTING:
        use salary_sort(g)
screen salary_result_sheet(g, guide=None):
    $ removing = g.run.current_state == State.CARD_REMOVAL_SELECTION
    frame:
        id "salary_ui_result_sheet"
        background salary_ledger_paper()
        xsize 932
        xpos 1856
        xanchor 1.0
        yalign .43
        padding (20, 16)
        at ([salary_panel_arrive] if renpy.game.preferences.transitions else [])
        vbox:
            xsize 892
            spacing 10
            use salary_result(g.battle.result, g.removal_fee if removing else 0, show_costs=True, guide=guide)
            if removing:
                use salary_removal_choices(g, guide)
            else:
                hbox:
                    xalign 1.0
                    use salary_labeled_button("calendar", "ไปต่อ", salary_button("continue_result", guide=guide),
                        "salary_ui_continue_result", "salary_primary", sound=None)

screen salary_removal_choices(g, guide=None):
    $ selected = len(g.battle.removal_selection)
    $ used = g.battle.removal_budget - g.removal_remaining
    $ affordable = g.removal_fee <= g.run.current_money
    $ tile_width, tile_height = salary_hand_tile_size(round(210 * salary_card_scale()))
    $ columns = max(1, min(4, 892 // (tile_width + 8)))
    if g.live_cards:
        fixed:
            xysize (892, 43)
            hbox:
                spacing 8
                yalign .5
                add salary_icon("skill-trash", 28, "#672d32") yalign .5
                text "เลือกเลิกกิจวัตร" style "salary_card_title" size 28 yalign .5
            text ("ใช้ {} / {} แต้ม".format(used, g.battle.removal_budget)) style "salary_card_title" size 23 align (1.0, .5)
        vpgrid:
            cols columns
            transpose False
            xysize (892, min(428, 2 * tile_height + 12) if len(g.live_cards) > columns else tile_height + 10)
            spacing 8
            mousewheel "change"
            draggable True
            pagekeys True
            scrollbars "vertical"
            vscrollbar_xsize 7
            vscrollbar_unscrollable "hide"
            vscrollbar_base_bar Solid("#ded8c8")
            vscrollbar_thumb Solid("#7a9481")
            for cid index cid in g.live_cards:
                use salary_hand_card(g, cid, g.effective_card_power(cid), None, guide=guide, removal_width=tile_width)
    hbox:
        xalign 1.0
        spacing 10
        $ confirm = salary_button("confirm_removal", guide=guide)
        if selected:
            if affordable:
                text ("เหลือ {}".format(salary_cash(g.run.current_money - g.removal_fee))) id "salary_ui_removal_balance" style "salary_card_title" size 25 yalign .5
            else:
                text "เงินไม่พอ ลดรายการ" id "salary_ui_removal_balance" style "salary_card_title" size 23 color "#772f36" yalign .5
            use salary_labeled_button("skill-trash", "เลิกถาวร {} รายการ".format(selected), confirm,
                "salary_ui_confirm_removal", "salary_danger", badge="จ่าย ฿{:,}".format(g.removal_fee),
                enabled=affordable, sound=None, touch_target=True)
            use salary_labeled_button("calendar", "ข้าม", salary_button("confirm_removal", True, guide=guide),
                "salary_ui_skip_removal", sound=None)
        else:
            use salary_labeled_button("calendar", "ไปต่อ", confirm, tone="salary_button", sound=None)

screen salary_target_controls(g):
    $ p = g.battle.pending_effect
    $ removing = p.effect.id == "DESTROY_CARD"
    hbox:
        spacing 7
        add salary_icon("skill-target", 27, "#e8d894") yalign .5
        text "เลือกเป้าหมายของทักษะ" style "salary_scene_heading"
    text effect_text(p.effect) style "salary_scene_body"
    text ("เลือกได้อีก {} ครั้ง".format(p.remaining)) style "salary_scene_muted"
    $ selected = p.selected in g.battle.pending_targets
    if selected:
        text g.target_preview(p.selected) style "salary_scene_label"
    else:
        text "แตะการ์ดที่ต้องการเลือก" style "salary_scene_muted"
    hbox:
        spacing 10
        if selected:
            textbutton ("ยืนยันการเลิกใช้" if removing else "ยืนยันเป้าหมาย") id "salary_ui_confirm_effect" style ("salary_danger" if removing else "salary_primary") activate_sound None action salary_button("confirm_effect")
        use salary_finish_effect(p)

screen salary_finish_effect(p):
    textbutton ("หยุดใช้ทักษะ" if p.committed else "ยกเลิก") style "salary_button" activate_sound None action salary_button("finish_effect" if p.committed else "cancel_target_selection")

screen salary_sort(g):
    $ p = g.battle.pending_effect
    text "เรียงการ์ดในกองจั่ว" style "salary_scene_heading"
    text "พักได้ 1 ใบ แล้วเรียงการ์ดที่เหลือ" style "salary_scene_muted"
    for cid index cid in p.sort_cards:
        $ resting = p.sort_discard == cid
        $ ordered = cid in p.sort_order
        $ place = "พักไว้" if resting else ("ลำดับ {}".format(p.sort_order.index(cid) + 1) if ordered else "ยังไม่จัด")
        frame:
            background salary_ledger_paper()
            xysize (506, 76)
            padding (8, 6)
            fixed:
                hbox:
                    spacing 9
                    yalign .5
                    fixed:
                        id ("salary_ui_sort_art_" + cid)
                        xysize (68, 51)
                        use salary_card_picture(g.definition(cid), 68, g.card_kind(cid), compact=True)
                    vbox:
                        xsize 210
                        yalign .5
                        spacing 1
                        text salary_card_text(g.display_name(cid)) style "salary_card_title" size 22 xmaximum 210
                        text place style "salary_card_note" size 19 color ("#7a4238" if resting else "#30594a" if ordered else "#655257")
                hbox:
                    align (1.0, .5)
                    spacing 6
                    if not ordered and not resting:
                        textbutton "ต่อคิว":
                            id ("salary_ui_sort_next_" + cid)
                            style "salary_primary"
                            text_size 24
                            activate_sound None
                            action salary_button("sort_next", cid)
                    textbutton ("เก็บไว้" if resting else "พักไว้"):
                        id ("salary_ui_sort_discard_" + cid)
                        style "salary_button"
                        text_size 24
                        activate_sound None
                        action salary_button("set_sort_discard", "" if resting else cid)
    hbox:
        spacing 8
        if p.sort_order:
            textbutton "เริ่มจัดใหม่" id "salary_ui_reset_sort" style "salary_button" activate_sound None action salary_button("reset_sort_order")
        if len(p.sort_order) == len(p.sort_cards) - bool(p.sort_discard):
            textbutton "ยืนยันลำดับ" id "salary_ui_confirm_sort" style "salary_primary" activate_sound None action salary_button("confirm_sort_order")
        use salary_finish_effect(p)

screen salary_result_metric(icon, label, value, accent="#e4ecd9", width=238, widget_id=None):
    frame:
        id widget_id
        background salary_card_corner(8, accent)
        xsize width
        padding (12, 8)
        hbox:
            spacing 10
            add salary_icon(icon, 32, "#29443a") yalign .5
            vbox:
                spacing 1
                text label style "salary_card_note" size 21
                text value style "salary_card_title" size 31

screen salary_result(result, extra_fee=0, show_costs=False, guide=None):
    $ won = result["won"]
    $ unpaid = result["total"] - result["paid"]
    $ removal_paid = result.get("removal_fee", 0)
    frame:
        background salary_card_corner(8, "#233f36" if won else "#633a42")
        xfill True
        padding (13, 9)
        fixed:
            ysize 55
            hbox:
                yalign .5
                spacing 12
                if won:
                    add "images/gui/results/result-cleared.webp" fit "contain" xysize (76, 56) yalign .5
                else:
                    add salary_icon("alert", 33, "#fff0cb") yalign .5
                text ("ผ่าน" if won else "เงินไม่พอ" if unpaid else "พลาดเป้า") style "salary_title" size 40 yalign .5
                text "สรุปผล" style "salary_label" size 23 yalign .5
            if show_costs and (result["total"] or extra_fee):
                hbox:
                    align (1.0, .5)
                    use salary_labeled_button("wallet", "ค่าใช้จ่าย", (None if guide else Show("salary_result_costs", result=result, extra_fee=extra_fee)),
                        "salary_ui_result_costs")
    hbox:
        spacing 10
        use salary_result_metric("skill-target", "พลัง / เป้า", "{} / {}".format(result["power"], result["difficulty"]))
        use salary_result_metric("wallet", "จ่ายแล้ว", "฿{:,}".format(result["paid"] - removal_paid), "#eee6d4", widget_id="salary_ui_result_paid")
        if extra_fee or removal_paid or unpaid:
            $ label = "ค้างจ่าย" if unpaid else "จ่ายเพิ่มแล้ว" if removal_paid else "จ่ายเพิ่ม"
            use salary_result_metric("wallet", label, "฿{:,}".format(unpaid or removal_paid or extra_fee), "#f3d2c8", widget_id="salary_ui_result_extra")
    if result["reward"] or result["reward_money"]:
        hbox:
            id "salary_ui_result_reward"
            spacing 12
            if result["reward"]:
                use salary_offer_metric("reward", "ทักษะใหม่", result["reward"], "#f6dfb6")
            if result["reward_money"]:
                use salary_offer_metric("wallet", "", "+฿{:,}".format(result["reward_money"]), "#e4ecd9")

screen salary_result_costs(result, extra_fee=0):
    modal True
    zorder 110
    $ close = Hide("salary_result_costs")
    key "game_menu" action close
    button:
        background Solid("#091b1ed0")
        xfill True
        yfill True
        at salary_bleed
        keyboard_focus False
        action close
    frame:
        background salary_ledger_paper()
        xsize 666
        align (.5, .5)
        padding (26, 21)
        at ([salary_panel_arrive] if renpy.game.preferences.transitions else [])
        vbox:
            xfill True
            spacing 12
            text "รายละเอียดค่าใช้จ่าย" style "salary_card_title" size 34
            if result["penalty"]:
                use salary_offer_metric("skill-target", "ขาด {} แต้ม".format(result["shortfall"]), "฿{:,}".format(result["penalty"]))
            if result["passive"]:
                use salary_offer_metric("stress", "ความเครียด", "฿{:,}".format(result["passive"]), "#f3d2c8")
            if extra_fee or result.get("removal_fee"):
                use salary_offer_metric("wallet", "เกินโควตา", "฿{:,}".format(extra_fee or result["removal_fee"]), "#f3d2c8")
            textbutton "ปิด" style "salary_button" action close xalign 1.0

screen salary_payday_road(g, selected_week=None, interactive=False):
    $ encounter_weeks = g.encounter_weeks
    $ boss_slot = encounter_weeks + 1
    $ run = g.run
    $ width = 1240 if interactive else 968
    $ at_crisis = g.in_crisis or run.current_state == State.CRISIS_SELECTION
    $ progress = 1.0 if at_crisis or run.is_victory else run.completed_weeks / encounter_weeks
    $ shown_week = selected_week or (boss_slot if at_crisis else run.current_week)
    $ week_summary = next((summary for summary in run.weekly_summaries if summary["week"] == shown_week), None)
    $ step_spacing = width // boss_slot
    $ marker_width = step_spacing - 6
    frame:
        id "salary_ui_payday_road"
        background Frame("images/gui/calendar/payday-road.png", 20, 20)
        xsize (width + 20)
        padding (10, 7)
        vbox:
            xsize width
            spacing 3
            fixed:
                xysize (width, 41)
                if at_crisis:
                    use salary_offer_metric("alert", "", "ตอนนี้ ช่วงวิกฤต")
                else:
                    use salary_offer_metric("calendar", "ผ่านช่วงเหตุการณ์", "{} / {}".format(run.completed_weeks, encounter_weeks))
                hbox:
                    xalign 1.0
                    use salary_offer_metric("wallet", "", "฿{:,}".format(run.current_money), "#f6dfb6")
                # The week note sits in the row's empty middle so the road stays short.
                if interactive and week_summary:
                    text ("ปิดสัปดาห์ {} เหลือ {} รับมือ {} เรื่อง".format(shown_week, salary_cash(week_summary["money"]), week_summary["encounters"])) style "salary_card_note" size 23 align (.5, .5)
                elif interactive and shown_week <= encounter_weeks:
                    $ steps = g.config.get("encounter_difficulty_steps") or range(1, encounter_weeks + 1)
                    $ phase_label = SALARY_PHASES[min(steps[shown_week - 1], len(SALARY_PHASES)) - 1]
                    text ("สัปดาห์ {} ใช้เป้า{}".format(shown_week, phase_label)) style "salary_card_note" size 21 align (.5, .5)
                elif interactive:
                    text ("เงินเดือนเข้าแล้ว" if run.is_victory else "ผ่านวิกฤต {} เรื่อง".format(g.config["required_crisis_count"])) style "salary_card_note" size 21 align (.5, .5)
            fixed:
                xysize (width, 78)
                $ line_width = step_spacing * encounter_weeks
                $ line_x = (width - step_spacing * boss_slot) // 2 + marker_width // 2
                add Solid("#a8b49b") xpos line_x ypos 23 xysize (line_width, 5)
                if progress:
                    add Solid("#426653"):
                        xpos line_x
                        ypos 23
                        xysize (max(1, round(line_width * progress)), 5)
                        at ([salary_fade_arrive] if renpy.game.preferences.transitions else [])
                hbox:
                    xalign .5
                    spacing 6
                    for week index week in range(1, boss_slot + 1):
                        $ boss = week == boss_slot
                        $ done = run.is_victory if boss else week <= run.completed_weeks
                        $ current = not done and not run.is_game_over and (at_crisis if boss else week == run.current_week and not at_crisis)
                        $ focused = selected_week == week
                        $ label = "สัปดาห์ {}".format(week)
                        if boss:
                            $ label = label + " วิกฤต" if boss_slot <= g.config["total_weeks"] else "วิกฤตปลายเดือน"
                        button:
                            id ("salary_ui_road_week_{}".format(week))
                            background (salary_card_corner(8, "#d5e2c3") if focused else None)
                            hover_background salary_card_corner(8, "#d2dfc5")
                            xysize (marker_width, 76)
                            padding (0, 0)
                            action (SetScreenVariable("road_week", week) if interactive else None)
                            alt label
                            vbox:
                                xalign .5
                                spacing 2
                                frame:
                                    background salary_card_corner(8, "#2e5747" if current else "#c6d9b7" if done else "#f8f2e6")
                                    xysize (49, 48)
                                    padding (0, 0)
                                    xalign .5
                                    if boss:
                                        if done:
                                            add "images/gui/calendar/payday-marker.webp" fit "contain" xysize (44, 44) align (.5, .5)
                                        else:
                                            add salary_icon("alert", 30, "#fff8eb" if current else "#29443a") align (.5, .5)
                                    else:
                                        text ("{font=DejaVuSans.ttf}✓{/font}" if done else str(week)) style "salary_card_title" size 29 color ("#fff8eb" if current else "#29443a") align (.5, .46)
                                text (label + " ตอนนี้" if current else label) style "salary_card_note" size 20 xalign .5

screen salary_terminal(g):
    frame:
        background salary_folder_paper()
        align (.5, .5)
        xsize 1080
        padding (36, 28)
        at ([salary_fade_arrive] if renpy.game.preferences.transitions else [])
        vbox:
            spacing 14
            use salary_ending_heading(g)
            if g.run.last_result:
                use salary_result(g.run.last_result, show_costs=True)
            textbutton "ดูฉากจบและสถิติ" id "salary_ui_terminal" style "salary_folder_primary" action Return("ending")

screen salary_summary(g):
    add Solid("#0a1422") at salary_bleed
    use salary_backdrop("images/backgrounds/rental-room.webp")
    add Solid("#19352bd0") at salary_bleed
    frame:
        background salary_folder_paper()
        xsize 1120
        align (.5, .5)
        padding (46, 38)
        at ([salary_panel_arrive] if renpy.game.preferences.transitions else [])
        vbox:
            spacing 14
            use salary_ending_heading(g)
            use salary_folder_rule()
            text ("เงินเหลือ {} คะแนน {}".format(salary_cash(g.run.current_money), g.score)) style "salary_folder_heading"
            use salary_payday_road(g)
            text ("ผ่าน {} เรื่อง วิกฤต {}".format(g.run.encounters_won, g.run.crises_defeated)) style "salary_folder_ink"
            text ("รายรับ {} รายจ่าย {}".format(salary_cash(g.run.total_money_earned), salary_cash(g.run.total_money_spent))) style "salary_folder_note"
            hbox:
                spacing 12
                textbutton "เริ่มเดือนใหม่" id "salary_ui_restart" style "salary_folder_primary" action Return("restart")
                textbutton "กลับเมนูหลัก" id "salary_ui_return_menu" style "salary_folder_action" action Return("menu")

screen salary_ending_heading(g):
    $ won = g.run.is_victory
    hbox:
        spacing 22
        add ("images/gui/results/result-payday.webp" if won else "images/gui/results/result-stopped.webp") fit "contain" xysize (224, 168) yalign .5
        vbox:
            spacing 7
            yalign .5
            text ("ถึงวันเงินเดือนออกแล้ว" if won else "เดือนนี้ไปต่อไม่ไหว") style "salary_folder_title"
            if g.run.failure_reason:
                text SALARY_FAILURES[g.run.failure_reason] style "salary_folder_ink" color "#863c32"
            elif g.ending_tier:
                text g.ending_tier style "salary_folder_note" color "#315747"

screen salary_overlay(g, tab):
    modal True
    key "game_menu" action SetVariable("salary_popup", "")
    button:
        background Solid("#041019ee")
        xfill True
        yfill True
        at salary_bleed
        keyboard_focus False
        action NullAction()
    $ pane_width = 1376
    frame:
        style "salary_panel"
        xsize (pane_width + 64)
        ysize 890
        at ([salary_fade_arrive] if renpy.game.preferences.transitions else [])
        align (.5, .5)
        padding (32, 26)
        vbox:
            spacing 14
            fixed:
                xysize (pane_width, 56)
                text SALARY_POPUPS[tab] style "salary_heading" yalign .5
                hbox:
                    align (1.0, .5)
                    spacing 10
                    if tab == "rules":
                        textbutton "ฝึกทีละขั้น" id "salary_ui_practice" style "salary_primary" action ShowMenu("salary_tutorial")
                    textbutton "ปิด" id "salary_ui_close_overlay" style "salary_button" action SetVariable("salary_popup", "")
            if tab in ("owned", "ready", "active", "discard", "destroyed"):
                use salary_deck_view(g, tab)
            else:
                viewport:
                    xsize 1370
                    ysize 755
                    mousewheel True
                    draggable True
                    scrollbars "vertical"
                    vscrollbar_xsize 8
                    vscrollbar_unscrollable "hide"
                    vscrollbar_base_bar Solid("#1d3043")
                    vscrollbar_thumb Solid("#4d7285")
                    vbox:
                        xsize 1336
                        spacing 10
                        if tab == "rules":
                            use salary_rules(g)
                        elif tab == "history":
                            use salary_run_history_entries(g)


screen salary_lane_dialog(lane):
    modal True
    zorder 100
    $ close = Hide("salary_lane_dialog")
    key "game_menu" action close
    $ g = salary_game
    if g and g.battle:
        $ cards = [cid for cid, power in salary_table_cards(g)[lane] if power is not None]
        button:
            background Solid("#070f1bd0")
            xfill True
            yfill True
            at salary_bleed
            keyboard_focus False
            action close
        frame:
            style "salary_panel"
            align (.5, .5)
            xsize 1440
            padding (36, 28)
            vbox:
                spacing 18
                fixed:
                    xysize (1370, 56)
                    text ("การ์ด" + SALARY_LANE_TITLES[lane]) style "salary_heading" yalign .5
                    textbutton "ปิด" id "salary_ui_close_lane_dialog" style "salary_button" align (1.0, .5) action close
                if cards:
                    use salary_collection_grid(g, lane, cards)
                else:
                    text SALARY_LANE_EMPTY[lane] id "salary_ui_lane_dialog_empty" style "salary_body" xalign .5
    else:
        timer 0.01 action close


screen salary_deck_view(g, tab):
    $ cards = salary_deck_items(g, tab)
    vbox:
        spacing 16
        hbox:
            spacing 12
            for choice, label in SALARY_LIFE_TABS:
                textbutton (label):
                    id ("salary_ui_deck_" + choice)
                    style "salary_button"
                    selected (tab == choice)
                    action SetVariable("salary_popup", choice)
        text "{} {}".format(len(cards), SALARY_DECK_DESCRIPTIONS[tab]) style "salary_body" size 24
        if cards:
            use salary_collection_grid(g, tab, cards)
        else:
            vbox:
                spacing 16
                xalign .5
                if tab in ("discard", "destroyed"):
                    add ("images/gui/life/resting.webp" if tab == "discard" else "images/gui/life/retired.webp") fit "contain" xysize (260, 195) xalign .5
                text {
                    "ready": "กองจั่วยังว่าง",
                    "active": "ยังไม่มีการ์ดบนโต๊ะ",
                    "discard": "กองพักยังว่าง",
                    "destroyed": "ยังไม่มีรายการที่เลิกถาวร",
                }.get(tab, "ยังไม่มีรายการ") id "salary_ui_empty_deck" style "salary_body" xalign .5

screen salary_collection_grid(g, tab, cards):
    vpgrid:
        id ("salary_deck_grid_" + tab)
        xysize (1370, 598)
        cols 5
        transpose False
        spacing 14
        mousewheel True
        draggable True
        pagekeys True
        scrollbars "vertical"
        vscrollbar_xsize 8
        vscrollbar_unscrollable "hide"
        vscrollbar_base_bar Solid("#1d3043")
        vscrollbar_thumb Solid("#4d7285")
        for cid index cid in cards:
            use salary_deck_card(g, cid, tab)


screen salary_rules(g):
    use salary_help_row("skill-target", "เลือกภาพ แล้วกดรับมือเพื่อยืนยัน")
    use salary_help_row("calendar", "กด «ใช้ชีวิตต่อ» เพื่อจั่วการ์ด สัปดาห์จะจบ|เมื่อรับมือเหตุการณ์|จากคู่สุดท้ายเสร็จ")
    use salary_help_row("skill-target", "แตะการ์ดบนโต๊ะ|เพื่ออ่านรายละเอียด|หรือใช้ทักษะ")
    use salary_help_row("wallet", "ค่าจั่วเริ่มที่ {} ต่อใบ ดูราคาที่ปุ่มก่อนกด".format(salary_cash(g.config["paid_draw_cost"])))
    use salary_help_row("stress", "ถ้าเงินไม่พอ|จ่ายค่าใช้จ่าย หรือพลังไม่ถึง|เป้าวิกฤต เกมจะจบ")

screen salary_help_row(icon, label):
    hbox:
        spacing 10
        add salary_icon(icon, 27, "#e8d894") yalign .5
        text salary_guide_text(label) style "salary_body" xmaximum 1275 language "unicode" layout "greedy" yalign .5
