init python:
    SALARY_ZONE_LABELS = {"free": "เขตจั่วฟรี", "additional": "เขตจั่วเพิ่ม"}
    SALARY_POPUPS = {"owned": "กองการ์ดของคุณ", "discard": "กองทิ้ง", "destroyed": "การ์ดที่กำจัด", "rules": "วิธีเล่น", "crises": "วิกฤตปลายเดือน", "history": "ประวัติการเล่น"}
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

    def salary_deck_stats(game, tab):
        cards = {"owned": game.owned_cards, "discard": game.run.player_discard_pile, "destroyed": game.run.destroyed_cards}[tab]
        counts = {kind: sum(game.card_kind(cid) == kind for cid in cards) for kind in SALARY_KINDS}
        average = sum(game.definition(cid).base_power for cid in cards) / max(1, len(cards))
        return sorted(cards, key=lambda cid: (game.display_name(cid), cid)), counts, average


screen salary_table():
    $ g = salary_game
    $ run = g.run
    $ battle = g.battle
    $ phase = run.current_state
    frame:
        style "salary_chrome"
        background Solid(SALARY_WEEK_BACKGROUNDS[min(run.current_week - 1, len(SALARY_WEEK_BACKGROUNDS) - 1)])
        padding (56, 28)
        vbox:
            spacing 18
            use salary_hud(g)
            if phase == State.ENCOUNTER_SELECTION or phase == State.CRISIS_SELECTION:
                use salary_offer(g, phase == State.CRISIS_SELECTION)
            elif phase == State.WEEK_TRANSITION:
                use salary_week(g)
            elif phase == State.VICTORY or phase == State.GAME_OVER:
                use salary_terminal(g)
            elif battle:
                use salary_battle(g)
    if salary_popup:
        use salary_overlay(g, salary_popup)

screen salary_hud(g):
    $ run = g.run
    $ week = "{} / {}".format(run.current_week, g.config["total_weeks"])
    frame:
        style "salary_panel"
        hbox:
            spacing 34
            vbox:
                text "เงินคงเหลือ" style "salary_label"
                text salary_cash(run.current_money) style "salary_heading"
            vbox:
                text "สัปดาห์" style "salary_label"
                text week style "salary_heading"
            vbox:
                text "กองจั่ว / กองทิ้ง" style "salary_label"
                text ("{} / {}".format(len(run.player_draw_pile), len(run.player_discard_pile))) style "salary_heading"
            vbox:
                text "เคยได้รับความเครียด" style "salary_label"
                text str(run.stress_cards_introduced) style "salary_heading"
            null width 12
            hbox:
                yalign .5
                spacing 8
                textbutton "กองการ์ด" style "salary_button" action SetVariable("salary_popup", "owned")
                textbutton "กองทิ้ง" style "salary_button" action SetVariable("salary_popup", "discard")
                textbutton "วิกฤต" style "salary_button" action SetVariable("salary_popup", "crises")
                textbutton "วิธีเล่น" style "salary_button" action SetVariable("salary_popup", "rules")
                textbutton "บันทึก" style "salary_button" action ShowMenu("save")
                textbutton "เมนู" style "salary_button" action ShowMenu("preferences")

screen salary_offer(g, crisis):
    $ offers = g.run.available_crises if crisis else g.run.encounter_offer
    $ title = "วิกฤตก่อนวันเงินเดือนออก" if crisis else "เลือกเหตุการณ์"
    $ prompt = "เลือกวิกฤตที่จะรับมือก่อน" if crisis and len(offers) > 1 else ("รับมือวิกฤตใบสุดท้าย" if crisis else ("เหลือเหตุการณ์นี้เพียงใบเดียว" if len(offers) == 1 else "เลือกหนึ่งใบ อีกใบจะเข้ากองทิ้งเหตุการณ์"))
    text title style "salary_title"
    text prompt style "salary_muted"
    viewport:
        ysize 720
        mousewheel True
        draggable True
        vbox:
            spacing 16
            for first in range(0, len(offers), 2):
                hbox:
                    spacing 22
                    for index, cid in enumerate(offers[first:first+2], start=first):
                        use salary_offer_card(g, cid, crisis, offer_id="salary_offer_{}".format(index))

screen salary_offer_card(g, cid, crisis, choose=True, offer_id=None):
    $ d = g.definition(cid)
    $ diff, free, rule = g.crisis_preview(cid) if crisis else (g.encounter_difficulty(cid), d.free_draw, None)
    $ art = salary_asset(d.artwork_path)
    frame:
        style "salary_panel"
        xsize 655
        vbox:
            spacing 12
            fixed:
                xsize 607
                ysize 152
                if art:
                    add art fit "cover" xysize (607, 152)
                else:
                    add Solid("#51374c" if crisis else "#203f53")
                    add Solid("#d3a2cf" if crisis else "#80dfbd") xsize 10
                    text ("วิกฤต" if crisis else "เหตุการณ์") style "salary_heading" align (.5, .5)
            text d.name style "salary_heading"
            text d.description style "salary_body"
            text ("เป้าหมาย {}  ·  จั่วฟรี {}".format(diff, free)) style "salary_label"
            if rule:
                text effect_text(rule) style "salary_muted"
            if not crisis:
                text ("ทักษะที่ได้  ·  {}  {:+d}".format(d.reward_name, d.base_power)) style "salary_body"
                for effect in d.effects:
                    text effect_text(effect) style "salary_muted"
            if choose:
                textbutton ("รับมือวิกฤต" if crisis else "เลือกเหตุการณ์"):
                    style "salary_primary"
                    id offer_id
                    action salary_button("select_crisis" if crisis else "select_encounter", cid)

screen salary_battle(g):
    $ b = g.battle
    $ phase = g.run.current_state
    $ d = g.definition(b.card_id)
    $ art = salary_asset(d.artwork_path)
    $ power = b.result["power"] if b.result else g.current_power
    $ is_half_preview = b.crisis_rule and b.crisis_rule.id == "HALF_CARDS_COUNT" and not b.result
    frame:
        style "salary_panel"
        hbox:
            spacing 26
            fixed:
                xysize (170, 135)
                if art:
                    add art fit "cover" xysize (170, 135)
                else:
                    add Solid("#51374c" if g.in_crisis else "#203f53")
                    text ("วิกฤต" if g.in_crisis else "เหตุการณ์") style "salary_label" align (.5, .5)
            vbox:
                xsize 850
                spacing 3
                text d.name style "salary_heading"
                text d.description style "salary_muted"
                if b.crisis_rule:
                    text effect_text(b.crisis_rule) style "salary_label"
            vbox:
                spacing 3
                text ("พลัง{}  {} / {}".format("ประมาณ" if is_half_preview else "", power, b.effective_difficulty)) style "salary_heading"
                text ("จั่วฟรีเหลือ {}{}".format(g.free_draw_remaining, " · ถูกความเครียดหยุดไว้" if g.free_blocked else "")) style "salary_muted"
                if g.passive_penalty:
                    text ("ความเครียดเรียกเก็บ " + salary_cash(g.passive_penalty)) style "salary_label"
    hbox:
        spacing 20
        viewport:
            xsize 1160
            ysize 670
            mousewheel True
            draggable True
            scrollbars "vertical"
            vscrollbar_xsize 8
            vscrollbar_unscrollable "hide"
            vscrollbar_base_bar Solid("#1d3043")
            vscrollbar_thumb Solid("#4d7285")
            vbox:
                spacing 14
                for placement, title in SALARY_ZONE_LABELS.items():
                    $ zone = [cid for cid in b.active_cards if g.run.cards[cid].placement_type == placement]
                    text (title + " · " + str(len(zone))) style "salary_label"
                    if not zone:
                        text "ยังไม่มีการ์ด" style "salary_muted"
                    for index in range(0, len(zone), 3):
                        hbox:
                            spacing 12
                            for cid in zone[index:index+3]:
                                use salary_active_card(g, cid)
        frame:
            style "salary_panel"
            xsize 605
            viewport:
                ysize 630
                mousewheel True
                draggable True
                scrollbars "vertical"
                vscrollbar_xsize 8
                vscrollbar_unscrollable "hide"
                vscrollbar_base_bar Solid("#1d3043")
                vscrollbar_thumb Solid("#4d7285")
                vbox:
                    xsize 530
                    spacing 12
                    if phase == State.PLAYER_ACTION:
                        text "ตัดสินใจ" style "salary_heading"
                        textbutton "จั่วฟรี" style "salary_primary" sensitive g.can_draw_free action salary_button("draw_free_card")
                        textbutton ("จ่าย " + salary_cash(g.paid_draw_cost) + " เพื่อจั่ว") style "salary_button" sensitive g.can_draw_paid action salary_button("draw_paid_card")
                        null height 6
                        text ("เป้าหมาย {} · พลัง {}".format(b.effective_difficulty, g.current_power)) style "salary_muted"
                        if not g.in_crisis:
                            $ estimate = max(0, b.effective_difficulty - g.current_power) * g.config["money_per_point"] + g.passive_penalty
                            text ("คาดว่าต้องจ่าย " + salary_cash(estimate)) style "salary_muted"
                        elif g.current_power < b.effective_difficulty:
                            text "พลังต่ำกว่าเป้า การยืนยันจะจบเกม" style "salary_muted"
                        textbutton "ยืนยันจบเหตุการณ์" style "salary_danger" action salary_button("end_encounter")
                    elif phase == State.EFFECT_TARGET_SELECTION:
                        use salary_target_controls(g)
                    elif phase == State.EFFECT_RESOLUTION:
                        $ pending = b.pending_effect
                        text "จั่วจากความสามารถ" style "salary_heading"
                        text ("จั่วได้อีก {} ใบ".format(pending.remaining)) style "salary_body"
                        textbutton "จั่วการ์ด" style "salary_primary" sensitive g.can_draw action salary_button("draw_effect_card")
                        textbutton ("จบความสามารถ" if pending.committed else "ยกเลิก") style "salary_button" action salary_button("finish_effect" if pending.committed else "cancel_target_selection")
                    elif phase == State.CARD_SORTING:
                        use salary_sort(g)
                    elif phase in (State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION):
                        if b.resolution_input == "half_count":
                            $ required_stress, eligible, slots = g.half_count()
                            text "เลือกการ์ดที่จะนับพลัง" style "salary_heading"
                            text ("เลือกแล้ว {} จาก {} ใบ · ความเครียด {} ใบนับอัตโนมัติ".format(len(b.counted_choices), slots, len(required_stress))) style "salary_body"
                            textbutton "ยืนยันการนับพลัง" style "salary_primary" sensitive (len(b.counted_choices) == slots) action salary_button("confirm_counted_cards")
                        else:
                            text "เลือกการ์ดที่จะกลายเป็น 0" style "salary_heading"
                            text ("{} ทำให้พลังบวกสูงสุดหนึ่งใบเป็นศูนย์".format(g.display_name(b.resolution_input))) style "salary_body"
                    elif phase == State.CARD_REMOVAL_SELECTION:
                        use salary_result(b.result)
                        text ("แต้มกำจัดเหลือ {}".format(g.removal_remaining)) style "salary_label"
                        text "เลือกใบที่ต้องการกำจัดถาวรบนสนาม" style "salary_muted"
                        textbutton ("ยืนยันกำจัด {} ใบ".format(len(b.removal_selection)) if b.removal_selection else "ไปต่อโดยเก็บการ์ดไว้") style "salary_primary" action salary_button("confirm_removal")
                    elif phase == State.ENCOUNTER_CLEANUP:
                        use salary_result(b.result)
                        textbutton "ไปต่อ" style "salary_primary" action salary_button("continue_result")
                    textbutton "ประวัติการเล่น" style "salary_button" action SetVariable("salary_popup", "history")

screen salary_active_card(g, cid):
    $ card = g.run.cards[cid]
    $ b = g.battle
    $ phase = g.run.current_state
    $ d = g.definition(cid)
    $ kind = g.card_kind(cid)
    $ marker = SALARY_KINDS[kind]
    $ power = g.effective_card_power(cid)
    frame:
        style "salary_panel"
        background Solid("#2b1d31" if kind == "stress" else "#172c41")
        padding (15, 12)
        xsize 356
        vbox:
            spacing 4
            if card.is_destroyed:
                text "คว่ำ · กำจัดแล้ว" style "salary_label"
                text g.display_name(cid) style "salary_muted"
            else:
                text ("{}  ·  พลัง {:+d}".format(marker, power)) style "salary_label" color ("#f0b2cc" if kind == "stress" else "#8de4bb")
                text g.display_name(cid) style "salary_body"
                text ("พื้นฐาน {:+d}{}".format(d.base_power, " · ×2" if card.temporary_modifiers else "")) style "salary_muted" size 20
                for effect in d.effects:
                    text effect_text(effect) style "salary_muted" size 19
                if card.effect_used:
                    text "ใช้ความสามารถแล้ว" style "salary_muted" size 19
                if phase == State.PLAYER_ACTION and g.active_effect(cid):
                    textbutton "ใช้ความสามารถ" style "salary_button" sensitive g.can_activate(cid) action salary_button("activate_effect", cid)
                elif phase == State.EFFECT_TARGET_SELECTION:
                    textbutton "เลือกเป็นเป้าหมาย" style "salary_button" selected (cid == b.pending_effect.selected) sensitive (cid in b.pending_targets) action salary_button("select_target", cid)
                elif phase == State.CARD_REMOVAL_SELECTION:
                    $ chosen = cid in b.removal_selection
                    textbutton (("เลือกแล้ว" if chosen else "เลือกกำจัด") + " · " + str(g.removal_cost(cid))) style "salary_button" selected chosen sensitive (chosen or g.removal_cost(cid) <= g.removal_remaining) action salary_button("select_removal_card", cid)
                elif phase in (State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION):
                    if b.resolution_input == "half_count":
                        $ stress, eligible, slots = g.half_count()
                        $ chosen = cid in b.counted_choices
                        if cid in stress:
                            text "นับอัตโนมัติ" style "salary_label"
                        else:
                            textbutton ("นับใบนี้" if not chosen else "นับแล้ว") style "salary_button" selected chosen sensitive (chosen or len(b.counted_choices) < slots) action salary_button("toggle_counted_card", cid)
                    elif cid in b.pending_targets:
                        textbutton "เลือกให้พลังเป็น 0" style "salary_button" action salary_button("resolve_choice", cid)

screen salary_target_controls(g):
    $ p = g.battle.pending_effect
    text "เลือกเป้าหมาย" style "salary_heading"
    text effect_text(p.effect) style "salary_body"
    text ("เหลือ {} ครั้ง".format(p.remaining)) style "salary_muted"
    if p.selected:
        text g.target_preview(p.selected) style "salary_label"
    textbutton ("ยืนยันกำจัดถาวร" if p.effect.id == "DESTROY_CARD" else "ยืนยันเป้าหมาย") style "salary_primary" sensitive bool(p.selected) action salary_button("confirm_effect")
    textbutton ("จบความสามารถ" if p.committed else "ยกเลิก") style "salary_button" action salary_button("finish_effect" if p.committed else "cancel_target_selection")

screen salary_sort(g):
    $ p = g.battle.pending_effect
    text "จัดลำดับกองจั่ว" style "salary_heading"
    text "เลือกทิ้งได้หนึ่งใบ แล้วกดการ์ดจากใบที่จะจั่วก่อน" style "salary_muted"
    for cid in p.sort_cards:
        $ place = "ทิ้ง" if p.sort_discard == cid else ("ลำดับ {}".format(p.sort_order.index(cid) + 1) if cid in p.sort_order else "ยังไม่จัด")
        text ("{} · {}".format(g.display_name(cid), place)) style "salary_body"
        hbox:
            spacing 10
            textbutton "ต่อคิว" style "salary_button" sensitive (cid not in p.sort_order and cid != p.sort_discard) action salary_button("sort_next", cid)
            textbutton ("เก็บใบนี้" if p.sort_discard == cid else "ทิ้งใบนี้") style "salary_button" action salary_button("set_sort_discard", "" if p.sort_discard == cid else cid)
    textbutton "เริ่มจัดใหม่" style "salary_button" sensitive bool(p.sort_order) action salary_button("reset_sort_order")
    textbutton "ยืนยันลำดับ" style "salary_primary" sensitive (len(p.sort_order) == len(p.sort_cards) - bool(p.sort_discard)) action salary_button("confirm_sort_order")
    textbutton ("จบความสามารถ" if p.committed else "ยกเลิก") style "salary_button" action salary_button("finish_effect" if p.committed else "cancel_target_selection")

screen salary_result(result):
    $ heading = "ผ่านวิกฤต" if result["crisis"] and result["won"] else ("ผ่านเหตุการณ์" if result["won"] else "พลาดเป้าหมาย")
    text heading style "salary_heading"
    text ("พลัง {} / {} · ขาด {} แต้ม".format(result["power"], result["difficulty"], result["shortfall"])) style "salary_body"
    text ("ค่าแต้มที่ขาด {} + ความเครียด {}".format(salary_cash(result["penalty"]), salary_cash(result["passive"]))) style "salary_muted"
    text ("ยอดที่ต้องจ่าย {} · จ่ายจริง {}".format(salary_cash(result["total"]), salary_cash(result["paid"]))) style "salary_label"
    if result["reward"]:
        text ("ทักษะใหม่  ·  " + result["reward"]) style "salary_body"
    if result["reward_money"]:
        text ("เงินรางวัล  ·  " + salary_cash(result["reward_money"])) style "salary_label"

screen salary_week(g):
    $ summary = g.run.weekly_summaries[-1]
    $ label_week = SALARY_WEEKS[min(summary["week"] - 1, len(SALARY_WEEKS) - 1)]
    frame:
        style "salary_panel"
        xsize 1000
        vbox:
            spacing 14
            text ("ผ่านสัปดาห์ {} · {}".format(summary["week"], label_week)) style "salary_title"
            text ("รับมือ {} เหตุการณ์ · เหลือเงิน {}".format(summary["encounters"], salary_cash(summary["money"]))) style "salary_body"
            text ("กองการ์ด {} ใบ · เคยได้รับความเครียด {} ใบ".format(summary["deck_size"], summary["stress"])) style "salary_muted"
            textbutton ("เข้าสู่วิกฤต" if g.run.completed_weeks == g.config["total_weeks"] else "เริ่มสัปดาห์ถัดไป") style "salary_primary" action salary_button("continue_week")

screen salary_terminal(g):
    frame:
        style "salary_panel"
        xsize 1080
        vbox:
            spacing 14
            text ("ถึงวันเงินเดือนออกแล้ว" if g.run.is_victory else "เดือนนี้ไปต่อไม่ไหว") style "salary_title"
            if g.run.failure_reason:
                text SALARY_FAILURES[g.run.failure_reason] style "salary_label"
            if g.run.last_result:
                use salary_result(g.run.last_result)
            textbutton "ดูฉากจบและสถิติ" style "salary_primary" action Return("ending")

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
                textbutton "เริ่มเดือนใหม่" style "salary_primary" action Return("restart")
                textbutton "กลับเมนูหลัก" style "salary_button" action Return("menu")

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
            hbox:
                spacing 18
                text SALARY_POPUPS[tab] style "salary_heading" xsize 1090
                textbutton "ปิด" style "salary_button" action SetVariable("salary_popup", "")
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
                                    use salary_offer_card(g, cid, True, choose=False)
                    else:
                        use salary_deck_view(g, tab)

screen salary_deck_view(g, tab):
    hbox:
        spacing 12
        for choice in ("owned", "discard", "destroyed"):
            textbutton SALARY_POPUPS[choice] style "salary_button" selected (tab == choice) action SetVariable("salary_popup", choice)
    $ cards, counts, avg = salary_deck_stats(g, tab)
    text ("รวม {} ใบ · นิสัย {} · ทักษะ {} · ความเครียด {} · พลังเฉลี่ย {:.2f}".format(len(cards), counts["habit"], counts["skill"], counts["stress"], avg)) style "salary_label"
    if tab == "owned":
        text ("กองจั่ว {} ใบ · เรียงรายการตามชื่อ".format(len(g.run.player_draw_pile))) style "salary_muted"
    for cid in cards:
        $ d = g.definition(cid)
        $ desc = " · ".join(effect_text(effect) for effect in d.effects)
        text ("{} {:+d}{}".format(g.display_name(cid), d.base_power, " · " + desc if desc else "")) style "salary_body"

screen salary_rules(g):
    text "เลือกเหตุการณ์ แล้วจั่วฟรี ใช้ทักษะ หรือจ่ายเงินจั่วเพิ่มตามที่ต้องการ" style "salary_body"
    text ("จั่วเพิ่มครั้งละ {} · เมื่อยืนยันจบเหตุการณ์ จ่าย {} ต่อแต้มที่ขาด".format(salary_cash(g.config["paid_draw_cost"]), salary_cash(g.config["money_per_point"]))) style "salary_body"
    text "ชนะแล้วการ์ดเหตุการณ์จะกลายเป็นทักษะในกองทิ้ง แพ้แล้วใช้แต้มที่ขาดกำจัดการ์ดบนสนามได้" style "salary_body"
    text "จั่วจากกองว่างแล้วสับกองทิ้งพร้อมเพิ่มความเครียดเมื่อยังมีเหลือ" style "salary_body"
    text ("สัปดาห์จะเปลี่ยนหลังจบเหตุการณ์ ถ้ามีการสับกองผู้เล่นระหว่างเหตุการณ์นั้นและรับมือครบอย่างน้อย {} เหตุการณ์แล้ว".format(g.config["minimum_encounters_per_week"])) style "salary_body"
    text ("ผ่านครบ {} สัปดาห์ แล้วรับมือวิกฤต {} ใบเพื่อชนะ".format(g.config["total_weeks"], g.config["required_crisis_count"])) style "salary_body"
    text "เงินเหลือ 0 ยังเล่นต่อได้ เกมจบเมื่อชำระรายการบังคับไม่ไหวหรือพลังไม่ถึงเป้าวิกฤต" style "salary_body"
