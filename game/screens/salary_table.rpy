init python:
    SALARY_ZONE_LABELS = {"free": "จั่วฟรี", "additional": "จั่วเพิ่ม"}
    SALARY_DRAW_LABELS = {
        "free": "จั่วฟรี",
        "paid": "จ่ายเงินจั่วเพิ่ม",
        "effect": "จั่วจากความสามารถ",
        "exchange": "จั่วจากการแลกการ์ด",
        "bottom_replacement": "จั่วทดแทน",
    }
    SALARY_POPUPS = {"owned": "กองการ์ดของคุณ", "discard": "กองทิ้ง", "destroyed": "การ์ดที่กำจัด", "rules": "วิธีเล่น", "crises": "วิกฤตปลายเดือน", "history": "ประวัติการเล่น"}
    SALARY_DECK_DESCRIPTIONS = {
        "owned": "การ์ดทั้งหมดที่คุณยังมี รวมกองจั่ว กองทิ้ง และการ์ดในมือ",
        "discard": "การ์ดที่พักไว้ จะสับกลับเข้ากองจั่วเมื่อจั่วจากกองว่าง",
        "destroyed": "การ์ดที่ถูกนำออกจากการเล่นถาวรในรอบนี้",
    }
    SALARY_KINDS = {"habit": "นิสัย", "skill": "ทักษะ", "stress": "ความเครียด"}
    SALARY_WEEKS = ("ต้นเดือน", "เริ่มประหยัด", "เงินเริ่มร่อยหรอ", "ก่อนเงินเดือนออก")
    SALARY_WEEK_BACKGROUNDS = ("#0a1422", "#0d1926", "#161924", "#201925")
    SALARY_FAILURES = {"unaffordable_penalty": "เงินไม่พอชำระค่าใช้จ่าย", "crisis_shortfall": "พลังไม่ถึงเป้าวิกฤต", "no_legal_action": "ไม่มีเหตุการณ์ให้เล่นต่อ"}
    SALARY_EVENT_LABELS = {
        "CARD_DRAWN": "จั่วการ์ด", "DECK_SHUFFLED": "สับกอง", "STRESS_ADDED": "เพิ่มความเครียด",
        "MONEY_GAINED": "เงินเข้า", "MONEY_SPENT": "เงินออก", "CARD_DESTROYED": "กำจัดการ์ด",
        "EFFECT_ACTIVATED": "ใช้ความสามารถ", "EFFECT_COPIED": "คัดลอกความสามารถ",
        "CARD_EXCHANGED": "เปลี่ยนการ์ด", "CARD_MOVED_TO_BOTTOM": "ส่งการ์ดลงใต้กอง",
        "ENCOUNTER_WON": "ผ่านเหตุการณ์", "ENCOUNTER_LOST": "แพ้เหตุการณ์",
        "WEEK_COMPLETED": "ผ่านสัปดาห์", "CRISIS_DEFEATED": "ผ่านวิกฤต",
        "CRISIS_SELECTED": "เลือกวิกฤต", "ENCOUNTER_SELECTED": "เลือกเหตุการณ์",
        "GAME_STARTED": "เริ่มเดือน", "GAME_OVER": "จบเกม", "GAME_WON": "ถึงวันเงินเดือนออก",
        "DIFFICULTY_REDUCED": "ลดเป้าหมาย", "POWER_NULLIFIED": "พลังเป็นศูนย์",
        "POWER_DOUBLED": "คูณพลัง", "EFFECT_RESOLVED": "จบความสามารถ", "CARDS_SORTED": "จัดกองจั่ว",
    }

    def salary_event_line(game, event):
        title = SALARY_EVENT_LABELS.get(event.event_type, event.event_type)
        cards = " → ".join(game.display_name(cid) for cid in (event.source_id, event.target_id) if cid in game.run.cards)
        data = event.payload
        details = ""
        if "balance" in data:
            details = "{} · คงเหลือ {}".format(salary_cash(data["amount"]), salary_cash(data["balance"]))
        elif "shortfall" in data:
            details = "พลัง {} / {} · จ่าย {}".format(data["power"], data["difficulty"], salary_cash(data["paid"]))
        elif "difficulty" in data:
            details = "เป้าหมาย {}".format(data["difficulty"])
        elif "week" in data:
            details = "สัปดาห์ {}".format(data["week"])
        return " · ".join(str(item) for item in (event.sequence_number, title, cards, details) if item)

    def salary_end_choice(g, totals):
        total = totals["total"]
        if total > g.run.current_money:
            return "จบเกม", "salary_danger", "ต้องจ่าย {} แต่เงินไม่พอ เกมจะจบ".format(salary_cash(total))
        if totals["won"]:
            label = "ผ่านวิกฤต" if g.in_crisis else "ผ่านเหตุการณ์"
            return label, "salary_primary", ("จ่ายค่าความเครียด " + salary_cash(total)) if total else ""
        if g.in_crisis:
            detail = "พลังไม่ถึงเป้า เกมจะจบ"
            if total:
                detail = "จ่ายค่าความเครียด {} แล้วเกมจะจบ".format(salary_cash(total))
            return "ยอมแพ้วิกฤต", "salary_danger", detail
        return "ยอมแพ้", "salary_danger", "จ่าย {} แล้วเล่นต่อ".format(salary_cash(total))

    def salary_deck_stats(game, tab):
        cards = {"owned": game.owned_cards, "discard": game.run.player_discard_pile, "destroyed": game.run.destroyed_cards}[tab]
        counts = {kind: sum(game.card_kind(cid) == kind for cid in cards) for kind in SALARY_KINDS}
        average = sum(game.definition(cid).base_power for cid in cards) / max(1, len(cards))
        return sorted(cards, key=lambda cid: (game.display_name(cid), cid)), counts, average


transform salary_card_pop(delay=0.0):
    alpha 0.0
    yoffset 34
    zoom .96
    pause delay
    easeout .27 alpha 1.0 yoffset -7 zoom 1.01
    easein .13 yoffset 0 zoom 1.0

screen salary_table():
    use salary_board(salary_game, popup=salary_popup)
    use salary_tooltip("salary_table")

screen salary_board(g, guide=None, popup=""):
    $ run = g.run
    $ phase = run.current_state
    $ choosing = phase in (State.ENCOUNTER_SELECTION, State.CRISIS_SELECTION)
    $ ended = phase in (State.VICTORY, State.GAME_OVER)
    $ playing = bool(g.battle) and not (choosing or ended or phase == State.WEEK_TRANSITION)
    add Solid(SALARY_WEEK_BACKGROUNDS[min(run.current_week - 1, len(SALARY_WEEK_BACKGROUNDS) - 1)])
    if choosing:
        $ selection_art = salary_asset("images/backgrounds/events/office.webp" if phase == State.CRISIS_SELECTION else "images/backgrounds/bangkok-morning.webp")
        if selection_art:
            add selection_art fit "cover" xysize (1920, 1080)
            add Solid("#0a172583")
    elif playing:
        $ battle_art = salary_event_background(g.definition(g.battle.card_id))
        if battle_art:
            add battle_art fit "cover" xysize (1920, 1080)
            add "gui/salary-scene-shade.png" xysize (1920, 1080)
    if popup:
        use salary_overlay(g, popup)
    else:
        use salary_hud(g, guide is not None)
        if choosing:
            use salary_offer(g, phase == State.CRISIS_SELECTION, guide)
        elif phase == State.WEEK_TRANSITION:
            use salary_week(g)
        elif ended:
            use salary_terminal(g)
        elif playing:
            use salary_battle(g, guide)

screen salary_hud(g, practicing=False):
    $ run = g.run
    $ week = "{} / {}".format(run.current_week, g.config["total_weeks"])
    frame:
        style "salary_panel"
        xysize (1792, 96)
        padding (24, 16)
        xpos 64
        ypos 24
        fixed:
            hbox:
                yalign .5
                spacing 20
                $ draw_count = len(run.player_draw_pile)
                $ discard_count = len(run.player_discard_pile)
                use salary_icon_value("wallet", "฿{:,}".format(run.current_money), "เงินคงเหลือ " + salary_cash(run.current_money), not practicing)
                use salary_icon_value("calendar", week, "สัปดาห์ " + week, not practicing)
                use salary_icon_value("deck", "{} / {}".format(draw_count, discard_count), "กองจั่ว {} ใบ · กองทิ้ง {} ใบ".format(draw_count, discard_count), not practicing)
                use salary_icon_value("stress", run.stress_cards_introduced, "ความเครียดที่เคยได้รับ {} ใบ".format(run.stress_cards_introduced), not practicing)
            if not practicing:
                hbox:
                    xalign 1.0
                    yalign .5
                    spacing 10
                    textbutton "กองการ์ด" id "salary_ui_owned" style "salary_button" action SetVariable("salary_popup", "owned")
                    textbutton "กองทิ้ง" style "salary_button" action SetVariable("salary_popup", "discard")
                    textbutton "วิกฤต" style "salary_button" action SetVariable("salary_popup", "crises")
                    textbutton "วิธีเล่น" style "salary_button" action SetVariable("salary_popup", "rules")
                    use salary_icon_button("save", "บันทึกเกม", ShowMenu("save"))
                    use salary_icon_button("settings", "ตั้งค่าเกม", ShowMenu("preferences"))

screen salary_offer(g, crisis, guide=None):
    $ offers = g.run.available_crises if crisis else g.run.encounter_offer
    $ title = "วิกฤตก่อนวันเงินเดือนออก" if crisis else "เหตุการณ์สัปดาห์ {}".format(g.run.current_week)
    $ prompt = "เลือกวิกฤตที่จะรับมือก่อน" if crisis and len(offers) > 1 else ("รับมือวิกฤตใบสุดท้าย" if crisis else ("เหลือเหตุการณ์นี้เพียงใบเดียว" if len(offers) == 1 else "เลือกหนึ่งใบ อีกใบจะเข้ากองทิ้งเหตุการณ์"))
    vbox:
        xalign .5
        ypos 170
        spacing 2
        text title style "salary_scene_heading" size 55 xalign .5
        text prompt style "salary_scene_muted" xalign .5

    hbox:
        xalign .5
        ypos 292
        spacing 49
        for index, cid index cid in enumerate(offers):
            use salary_offer_card(g, cid, index, crisis, guide)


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
    $ b = g.battle
    $ d = g.definition(b.card_id)
    $ power = b.result["power"] if b.result else g.current_power
    $ is_half_preview = b.crisis_rule and b.crisis_rule.id == "HALF_CARDS_COUNT" and not b.result and len(b.counted_choices) < g.half_count()[2]

    frame:
        style "salary_panel"
        xpos 64
        ypos 144
        xsize 416
        vbox:
            xfill True
            spacing 10
            text d.name style "salary_scene_heading" xmaximum 368 language "anywhere"
            text d.description style "salary_scene_body" size 26 xmaximum 368 language "anywhere"
            null height 1
            add Solid("#f3eee150") xysize (368, 1)
            text ("พลัง{} {} / {}".format("ประมาณ" if is_half_preview else "", power, b.effective_difficulty)) style "salary_scene_heading" size 32
            if g.run.current_state == State.PLAYER_ACTION:
                if g.can_draw_free:
                    text ("จั่วฟรีเหลือ {} ใบ".format(g.free_draw_remaining)) style "salary_scene_muted"
                elif g.free_draw_remaining and g.free_blocked:
                    text "ความเครียดระงับการจั่วฟรี" style "salary_scene_label"
                if not g.can_draw:
                    text "ไม่มีการ์ดให้จั่ว" style "salary_scene_muted"
                elif not g.can_draw_free and not g.can_draw_paid:
                    text "เงินไม่พอจั่วเพิ่ม" style "salary_scene_muted"
            if g.passive_penalty:
                text ("ความเครียดเรียกเก็บ " + salary_cash(g.passive_penalty)) style "salary_scene_label"
            if b.crisis_rule:
                text effect_text(b.crisis_rule) style "salary_scene_body" size 24 xmaximum 368 language "anywhere"

    if guide is None:
        fixed:
            xpos 64
            ypos 708
            xysize (60, 56)
            use salary_icon_button("history", "ประวัติการเล่น", SetVariable("salary_popup", "history"))

    frame:
        style "salary_panel"
        xpos 1856
        xanchor 1.0
        ypos 764
        yanchor 1.0
        xfill False
        xmaximum 586
        padding (22, 16)
        vbox:
            spacing 10
            if g.run.current_state in (State.CARD_SORTING, State.CARD_REMOVAL_SELECTION):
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

    use salary_hand(g, guide)

screen salary_hand(g, guide=None):
    $ cards = g.battle.active_cards
    $ free = sum(g.run.cards[cid].placement_type == "free" for cid in cards)
    frame:
        style "salary_panel"
        xpos 64
        ypos 780
        xysize (1792, 276)
        padding (24, 16)
        vbox:
            spacing 8
            hbox:
                spacing 18
                text ("การ์ดในมือ · {} ใบ".format(len(cards))) style "salary_scene_label"
                if cards:
                    text ("จั่วฟรี {} · จั่วเพิ่ม {}".format(free, len(cards) - free)) style "salary_scene_muted" size 20 yalign .5
            if cards:
                viewport:
                    xysize (1744, 208)
                    mousewheel ("horizontal-change" if guide is None else False)
                    draggable (guide is None)
                    scrollbars "horizontal"
                    scrollbar_ysize 6
                    scrollbar_unscrollable "hide"
                    scrollbar_base_bar Solid("#ffffff28")
                    scrollbar_thumb Solid("#fff3deaa")
                    hbox:
                        spacing 10
                        for cid index cid in cards:
                            use salary_hand_card(g, cid, guide)
            else:
                text "การ์ดที่จั่วจะมาอยู่ตรงนี้" style "salary_scene_muted"

screen salary_player_actions(g, guide=None):
    $ first_draw_required = g.first_free_draw_required
    $ pending, _ = g.next_resolution_choice()
    if first_draw_required:
        $ label, tone, detail = "", "salary_primary", "จั่วฟรี 1 ใบก่อนสรุปผล"
    elif pending == "half_count":
        $ label, tone, detail = "เลือกการ์ดนับพลัง", "salary_primary", "เลือกการ์ดก่อนสรุปผลวิกฤต"
    elif pending:
        $ label, tone, detail = "เลือกการ์ดพลังสูงสุด", "salary_primary", "เลือกใบที่จะถูกลดพลังเป็น 0 ก่อนสรุปผล"
    else:
        $ label, tone, detail = salary_end_choice(g, g.resolution_totals())
    if detail:
        text detail style "salary_scene_muted" xmaximum 542
    hbox:
        spacing 10
        $ draw_tone = "salary_primary" if first_draw_required or tone == "salary_danger" else "salary_button"
        if g.can_draw_free:
            textbutton "จั่วฟรี" id "salary_ui_draw_free" style draw_tone activate_sound None action salary_button("draw_free_card", guide=guide)
        elif g.can_draw_paid:
            textbutton ("จั่วเพิ่ม ฿{:,}".format(g.paid_draw_cost)) id "salary_ui_draw_paid" style draw_tone activate_sound None action salary_button("draw_paid_card", guide=guide)
        if not first_draw_required:
            textbutton label id "salary_ui_end" style tone activate_sound None action salary_button("end_encounter", guide=guide)

screen salary_action_controls(g, guide=None):
    $ b = g.battle
    $ phase = g.run.current_state
    if phase == State.PLAYER_ACTION:
        use salary_player_actions(g, guide)
    elif phase == State.EFFECT_TARGET_SELECTION:
        use salary_target_controls(g)
    elif phase == State.EFFECT_RESOLUTION:
        $ pending = b.pending_effect
        text ("จั่วจากความสามารถได้อีก {} ใบ".format(pending.remaining) if g.can_draw else "ไม่มีการ์ดให้จั่วจากความสามารถ") style "salary_scene_body"
        hbox:
            spacing 10
            if g.can_draw:
                textbutton "จั่วจากความสามารถ" id "salary_ui_draw_effect" style "salary_primary" activate_sound None action salary_button("draw_effect_card")
            use salary_finish_effect(pending)
    elif phase in (State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION):
        if b.resolution_input == "half_count":
            $ required_stress, eligible, slots = g.half_count()
            text "เลือกการ์ดที่จะนับพลัง" style "salary_scene_heading"
            text ("เลือกแล้ว {} จาก {} ใบ · ความเครียด {} ใบนับอัตโนมัติ".format(len(b.counted_choices), slots, len(required_stress))) style "salary_scene_body"
            if len(b.counted_choices) == slots:
                $ label, tone, detail = salary_end_choice(g, g.resolution_totals())
                if detail:
                    text detail style "salary_scene_muted" xmaximum 542
                textbutton label id "salary_ui_confirm_count" style tone activate_sound None action salary_button("confirm_counted_cards")
        else:
            text "เลือกการ์ดที่จะกลายเป็น 0" style "salary_scene_heading"
            text ("{} ทำให้พลังบวกสูงสุดหนึ่งใบเป็นศูนย์".format(g.display_name(b.resolution_input))) style "salary_scene_body"
    elif phase == State.CARD_SORTING:
        use salary_sort(g)
    elif phase == State.CARD_REMOVAL_SELECTION:
        use salary_removal_controls(g, guide)
    elif phase == State.ENCOUNTER_CLEANUP:
        use salary_result(b.result)
        textbutton "ไปต่อ" id "salary_ui_continue_result" style "salary_primary" activate_sound None action salary_button("continue_result", guide=guide)

screen salary_removal_controls(g, guide=None):
    $ selected = len(g.battle.removal_selection)
    $ fee = g.removal_fee
    $ affordable = fee <= g.run.current_money
    use salary_result(g.battle.result)
    if g.live_cards:
        text ("แต้มลบฟรีเหลือ {} จาก {}".format(max(0, g.removal_remaining), g.battle.removal_budget)) style "salary_scene_label"
        if fee:
            text ("เกินโควตา {} แต้ม · จ่ายเพิ่ม {}".format(-g.removal_remaining, salary_cash(fee))) style "salary_scene_label" color "#ffd0c4"
        if not affordable:
            text "เงินไม่พอ แตะใบที่เลือกเพื่อเอาออก" style "salary_scene_muted"
        elif not selected:
            text "แตะการ์ดในมือเพื่อเลือกลบถาวร" style "salary_scene_muted"
    else:
        text "ไม่มีการ์ดในมือให้ลบ" style "salary_scene_muted"
    if selected:
        $ confirm = salary_button("confirm_removal", guide=guide)
        textbutton ("ลบถาวร {} ใบ".format(selected)) id "salary_ui_confirm_removal" style "salary_danger" activate_sound None sensitive (affordable and confirm is not None) action confirm
    else:
        textbutton "ไปต่อ" style "salary_button" activate_sound None action salary_button("confirm_removal", guide=guide)

screen salary_target_controls(g):
    $ p = g.battle.pending_effect
    $ removing = p.effect.id == "DESTROY_CARD"
    text "เลือกเป้าหมาย" style "salary_scene_heading"
    text effect_text(p.effect) style "salary_scene_body"
    text ("เลือกได้อีก {} ครั้ง".format(p.remaining)) style "salary_scene_muted"
    $ selected = p.selected in g.battle.pending_targets
    if selected:
        text g.target_preview(p.selected) style "salary_scene_label"
    else:
        text "เลือกการ์ดจากมือด้านล่าง" style "salary_scene_muted"
    hbox:
        spacing 10
        if selected:
            textbutton ("ยืนยันกำจัดถาวร" if removing else "ยืนยันเป้าหมาย") id "salary_ui_confirm_effect" style ("salary_danger" if removing else "salary_primary") activate_sound None action salary_button("confirm_effect")
        use salary_finish_effect(p)

screen salary_finish_effect(p):
    textbutton ("จบความสามารถ" if p.committed else "ยกเลิก") style "salary_button" activate_sound None action salary_button("finish_effect" if p.committed else "cancel_target_selection")

screen salary_sort(g):
    $ p = g.battle.pending_effect
    text "จัดลำดับกองจั่ว" style "salary_scene_heading"
    text "เลือกทิ้งได้หนึ่งใบ แล้วกดการ์ดจากใบที่จะจั่วก่อน" style "salary_scene_muted"
    for cid in p.sort_cards:
        $ place = "ทิ้ง" if p.sort_discard == cid else ("ลำดับ {}".format(p.sort_order.index(cid) + 1) if cid in p.sort_order else "ยังไม่จัด")
        hbox:
            spacing 9
            vbox:
                xsize 226
                text g.display_name(cid) style "salary_scene_body" size 20 xmaximum 226 language "anywhere"
                text place style "salary_scene_muted" size 18
            if cid not in p.sort_order and cid != p.sort_discard:
                textbutton "ต่อคิว" style "salary_button" activate_sound None action salary_button("sort_next", cid)
            textbutton ("เก็บใบนี้" if p.sort_discard == cid else "ทิ้งใบนี้") style "salary_button" activate_sound None action salary_button("set_sort_discard", "" if p.sort_discard == cid else cid)
    hbox:
        spacing 8
        if p.sort_order:
            textbutton "เริ่มจัดใหม่" id "salary_ui_reset_sort" style "salary_button" activate_sound None action salary_button("reset_sort_order")
        if len(p.sort_order) == len(p.sort_cards) - bool(p.sort_discard):
            textbutton "ยืนยันลำดับ" style "salary_primary" activate_sound None action salary_button("confirm_sort_order")
        use salary_finish_effect(p)

screen salary_result(result):
    $ heading = "ผ่านวิกฤต" if result["crisis"] and result["won"] else ("ผ่านเหตุการณ์" if result["won"] else "พลาดเป้าหมาย")
    text heading style "salary_scene_heading"
    text ("พลัง {} / {} · ขาด {} แต้ม".format(result["power"], result["difficulty"], result["shortfall"])) style "salary_scene_body"
    text ("ค่าแต้มที่ขาด {} + ความเครียด {}".format(salary_cash(result["penalty"]), salary_cash(result["passive"]))) style "salary_scene_muted"
    if result.get("removal_fee"):
        text ("ค่าลบการ์ดเพิ่ม " + salary_cash(result["removal_fee"])) style "salary_scene_muted"
    text ("ยอดที่ต้องจ่าย {} · จ่ายจริง {}".format(salary_cash(result["total"]), salary_cash(result["paid"]))) style "salary_scene_label"
    if result["reward"]:
        text ("ทักษะใหม่ · " + result["reward"]) style "salary_scene_body"
    if result["reward_money"]:
        text ("เงินรางวัล · " + salary_cash(result["reward_money"])) style "salary_scene_label"

screen salary_week(g):
    $ summary = g.run.weekly_summaries[-1]
    $ label_week = SALARY_WEEKS[min(summary["week"] - 1, len(SALARY_WEEKS) - 1)]
    frame:
        style "salary_panel"
        align (.5, .5)
        xsize 1000
        vbox:
            spacing 14
            text ("ผ่านสัปดาห์ {} · {}".format(summary["week"], label_week)) style "salary_title"
            text ("รับมือ {} เหตุการณ์ · เหลือเงิน {}".format(summary["encounters"], salary_cash(summary["money"]))) style "salary_body"
            text ("กองการ์ด {} ใบ · เคยได้รับความเครียด {} ใบ".format(summary["deck_size"], summary["stress"])) style "salary_muted"
            textbutton ("เข้าสู่วิกฤต" if g.run.completed_weeks == g.config["total_weeks"] else "เริ่มสัปดาห์ถัดไป") style "salary_primary" activate_sound None action salary_button("continue_week")

screen salary_terminal(g):
    frame:
        style "salary_panel"
        align (.5, .5)
        xsize 1080
        vbox:
            spacing 14
            text ("ถึงวันเงินเดือนออกแล้ว" if g.run.is_victory else "เดือนนี้ไปต่อไม่ไหว") style "salary_title"
            if g.run.failure_reason:
                text SALARY_FAILURES[g.run.failure_reason] style "salary_label"
            if g.run.last_result:
                use salary_result(g.run.last_result)
            textbutton "ดูฉากจบและสถิติ" id "salary_ui_terminal" style "salary_primary" action Return("ending")

screen salary_summary(g):
    add Solid("#0a1422")
    frame:
        style "salary_panel"
        xsize 1120
        align (.5, .5)
        padding (46, 38)
        vbox:
            spacing 14
            text (g.ending_tier or "เดือนนี้ไปต่อไม่ไหว") style "salary_title"
            if g.run.failure_reason:
                text SALARY_FAILURES[g.run.failure_reason] style "salary_label"
            text ("เงินเหลือ {} · คะแนน {}".format(salary_cash(g.run.current_money), g.score)) style "salary_heading"
            text ("ผ่าน {} สัปดาห์ · ชนะ {} เหตุการณ์ · แพ้ {} เหตุการณ์ · ผ่าน {} วิกฤต".format(g.run.completed_weeks, g.run.encounters_won, g.run.encounters_lost, g.run.crises_defeated)) style "salary_body"
            text ("กำจัดการ์ด {} ใบ · ความเครียดคงเหลือ {} ใบ · จ่ายเงินจั่ว {} ครั้ง".format(len(g.run.destroyed_cards), g.retained_stress, g.run.paid_draws)) style "salary_body"
            text ("รายรับ {} · รายจ่าย {} · Seed {}".format(salary_cash(g.run.total_money_earned), salary_cash(g.run.total_money_spent), g.run.seed)) style "salary_muted"
            hbox:
                spacing 12
                textbutton "เริ่มเดือนใหม่" id "salary_ui_restart" style "salary_primary" action Return("restart")
                textbutton "กลับเมนูหลัก" id "salary_ui_return_menu" style "salary_button" action Return("menu")

screen salary_overlay(g, tab):
    modal True
    key "game_menu" action SetVariable("salary_popup", "")
    button:
        background Solid("#041019ee")
        xfill True
        yfill True
        keyboard_focus False
        action NullAction()
    frame:
        style "salary_panel"
        xsize 1440
        ysize 890
        align (.5, .5)
        padding (32, 26)
        vbox:
            spacing 14
            fixed:
                xysize (1376, 56)
                text SALARY_POPUPS[tab] style "salary_heading" yalign .5
                hbox:
                    align (1.0, .5)
                    spacing 10
                    if tab == "rules":
                        textbutton "ฝึกทีละขั้น" id "salary_ui_practice" style "salary_primary" action ShowMenu("salary_tutorial")
                    textbutton "ปิด" id "salary_ui_close_overlay" style "salary_button" action SetVariable("salary_popup", "")
            if tab in ("owned", "discard", "destroyed"):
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
                            for event in reversed(g.run.events):
                                text salary_event_line(g, event) style "salary_body"
                        elif tab == "crises":
                            $ crises = g.run.available_crises + g.run.defeated_crises + ([g.battle.card_id] if g.in_crisis else [])
                            for first in range(0, len(crises), 2):
                                hbox:
                                    spacing 12
                                    for cid in crises[first:first+2]:
                                        use salary_crisis_details(g, cid)

screen salary_deck_view(g, tab):
    $ cards, counts, avg = salary_deck_stats(g, tab)
    vbox:
        spacing 16
        hbox:
            spacing 12
            for choice in ("owned", "discard", "destroyed"):
                textbutton SALARY_POPUPS[choice]:
                    id ("salary_ui_deck_" + choice)
                    style "salary_button"
                    selected (tab == choice)
                    action SetVariable("salary_popup", choice)
        $ summary = "รวม {} ใบ · นิสัย {} · ทักษะ {} · ความเครียด {} · พลังเฉลี่ย {:.2f}".format(len(cards), counts["habit"], counts["skill"], counts["stress"], avg)
        if tab == "owned":
            $ summary += " · กองจั่ว {} ใบ".format(len(g.run.player_draw_pile))
        vbox:
            spacing 4
            text SALARY_DECK_DESCRIPTIONS[tab] style "salary_body" size 24
            text summary style "salary_label"
        if cards:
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
        else:
            text "ยังไม่มีการ์ดในกองนี้" id "salary_ui_empty_deck" style "salary_muted"

screen salary_rules(g):
    text "ชี้ไอคอนด้านบนหรือไอคอนประวัติเพื่ออ่านชื่อ ใช้ปุ่มลูกศรเลื่อนโฟกัสได้" style "salary_body"
    text "การ์ดเข้ามือและนับพลังทันทีที่จั่ว แตะการ์ดหรือพื้นที่ว่างเพื่อปิดป๊อปอัป แล้วเปิดจากมือเพื่อใช้ความสามารถภายหลังในเหตุการณ์นั้น" style "salary_body"
    text ("เมื่อจั่วฟรีไม่ได้และมีเงินพอ จะจั่วเพิ่มได้ครั้งละ {} บางวิกฤตเปลี่ยนราคานี้".format(salary_cash(g.config["paid_draw_cost"]))) style "salary_body"
    text ("พลังถึงเป้าให้กดผ่านเหตุการณ์ ถ้าพลังขาดจะยอมแพ้ได้โดยจ่าย {} ต่อแต้มที่ขาด และจ่ายค่าความเครียดตามการ์ด".format(salary_cash(g.config["money_per_point"]))) style "salary_body"
    text "ชนะแล้วได้การ์ดทักษะ แพ้แล้วใช้แต้มที่ขาดลบการ์ดในมือ แต้มลบส่วนเกินจ่ายเพิ่มในอัตราเดียวกับค่าแต้มที่ขาด" style "salary_body"
    text "จั่วจากกองว่างแล้วสับกองทิ้งพร้อมเพิ่มความเครียดเมื่อยังมีเหลือ" style "salary_body"
    text ("สัปดาห์จะเปลี่ยนหลังจบเหตุการณ์ ถ้ามีการสับกองผู้เล่นระหว่างเหตุการณ์นั้นและรับมือครบอย่างน้อย {} เหตุการณ์แล้ว".format(g.config["minimum_encounters_per_week"])) style "salary_body"
    text ("ผ่านครบ {} สัปดาห์ แล้วรับมือวิกฤต {} ใบเพื่อชนะ".format(g.config["total_weeks"], g.config["required_crisis_count"])) style "salary_body"
    text "เงินเหลือ 0 ยังเล่นต่อได้ เกมจบเมื่อชำระรายการบังคับไม่ไหวหรือพลังไม่ถึงเป้าวิกฤต" style "salary_body"
