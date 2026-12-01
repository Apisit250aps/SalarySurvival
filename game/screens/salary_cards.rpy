define SALARY_CARD_THEMES = {
    "encounter": ("เหตุการณ์", "#a4dfcd", "#20483e"),
    "crisis": ("วิกฤต", "#ffb7a8", "#672d32"),
    "habit": ("นิสัย", "#bfdef1", "#29435d"),
    "skill": ("ทักษะ", "#f7db9b", "#573a21"),
    "stress": ("ความเครียด", "#ecc1db", "#56314c"),
    "removed": ("กำจัดแล้ว", "#d1ccc7", "#555253"),
}

define SALARY_UNAVAILABLE_EFFECTS = {
    "DRAW_CARDS": "ไม่มีการ์ดให้จั่ว",
    "DESTROY_CARD": "ต้องมีการ์ดใบอื่นให้กำจัด",
    "DOUBLE_POWER": "ต้องมีการ์ดใบอื่นที่ยังไม่ถูกคูณพลัง",
    "COPY_EFFECT": "ไม่มีความสามารถที่คัดลอกและใช้ได้ตอนนี้",
    "SORT_TOP_CARDS": "กองจั่วว่าง",
    "EXCHANGE_CARD": "ไม่มีการ์ดให้จั่วมาแลก",
    "MOVE_TO_BOTTOM": "ต้องมีการ์ดใบอื่นให้ส่งลงใต้กอง",
}

init -1 python:
    def salary_card_stock(tint=None, compact=False):
        texture = "gui/salary-card-stock-compact.png" if compact else "gui/salary-card-stock.png"
        border = 20 if compact else 34
        if tint:
            texture = Transform(texture, matrixcolor=TintMatrix(tint))
        return Frame(texture, border, border)

    def salary_card_corner(radius, color=None, size=None):
        texture = "gui/salary-card-corner-{}.png".format(radius)
        if color:
            texture = Transform(texture, matrixcolor=TintMatrix(color))
        if size is None:
            return Frame(texture, radius, radius)
        return Frame(texture, radius, radius, xysize=size)

    def salary_card_window(art, width, height, radius):
        size = (width, height)
        image = Transform(art, fit="cover", xysize=size)
        return AlphaMask(image, salary_card_corner(radius, size=size))

style salary_card_ink is salary_body:
    color "#302729"

style salary_card_title is salary_card_ink:
    color "#282025"

style salary_card_note is salary_card_ink:
    color "#655257"

style salary_offer_button is salary_button:
    background salary_card_stock()
    hover_background salary_card_stock("#fff0d5")
    padding (22, 22)

style salary_hand_tile is salary_button:
    background salary_card_stock(compact=True)
    hover_background salary_card_stock("#ffedc9", compact=True)
    selected_idle_background salary_card_stock("#c9efdf", compact=True)
    selected_hover_background salary_card_stock("#d8f6e4", compact=True)
    insensitive_background salary_card_stock("#d6d2ce", compact=True)
    padding (12, 10)

screen salary_card_topline(kind, width, metric, value, compact=False):
    $ label, accent, ink = SALARY_CARD_THEMES[kind]
    frame:
        background salary_card_corner(6 if compact else 8, ink)
        xysize (width, 30 if compact else 47)
        padding (10 if compact else 16, 3)
        fixed:
            text label style "salary_card_title" size (17 if compact else 24) color "#fff8eb" yalign .5
            if value is not None:
                frame:
                    xalign 1.0
                    yalign .5
                    background salary_card_corner(4 if compact else 6, accent)
                    padding (9 if compact else 12, 2)
                    text ("{}  {}".format(metric, value) if metric else value) style "salary_card_title" size (17 if compact else 24) color ink

screen salary_card_picture(definition, width, height, kind, compact=False):
    $ radius = 6 if compact else 8
    $ label, accent, ink = SALARY_CARD_THEMES[kind]
    $ art = salary_card_art(definition) if kind != "removed" else None
    fixed:
        xysize (width, height)
        if art:
            add salary_card_window(art, width, height, radius)
        else:
            add salary_card_corner(radius, accent)
            if kind != "removed":
                text label style "salary_card_ink" color ink size (18 if width < 220 else 25) align (.5, .5)

screen salary_card_face(definition, kind, name, metric, value, art_size, compact=False):
    $ width, height = art_size
    vbox:
        xsize width
        spacing (6 if compact else 12)
        use salary_card_topline(kind, width, metric, value, compact)
        use salary_card_picture(definition, width, height, kind, compact)
        text name:
            style "salary_card_title"
            size (20 if compact else 34)
            xmaximum width
            language "anywhere"

screen salary_card_rule(width):
    add Frame("gui/salary-card-rule.png", 0, 0, tile=True) xysize (width, 3)

screen salary_offer_card(g, cid, index, crisis):
    $ definition = g.definition(cid)
    $ target, free, _ = g.crisis_preview(cid) if crisis else (g.encounter_difficulty(cid), definition.free_draw, None)
    $ kind = "crisis" if crisis else "encounter"
    $ _, accent, ink = SALARY_CARD_THEMES[kind]
    $ verb = "รับมือวิกฤต" if crisis else "เลือกเหตุการณ์"
    button:
        id ("salary_offer_{}".format(index))
        style "salary_offer_button"
        xysize (390, 488)
        action salary_button("select_crisis" if crisis else "select_encounter", cid)
        at salary_card_pop(.08 + index * .09)
        fixed:
            xysize (346, 444)
            use salary_card_face(definition, kind, definition.name, "เป้าหมาย", str(target), (346, 243))
            vbox:
                xsize 346
                yalign 1.0
                spacing 10
                use salary_card_rule(346)
                fixed:
                    xysize (346, 48)
                    text ("จั่วฟรี {} ใบ".format(free)) style "salary_card_title" color ink size 24 yalign .5
                    frame:
                        background salary_button_surface(accent)
                        align (1.0, .5)
                        padding (16, 9)
                        text verb style "salary_button_text" size 24

screen salary_crisis_details(g, cid):
    $ d = g.definition(cid)
    $ diff, free, rule = g.crisis_preview(cid)
    frame:
        style "salary_panel"
        xsize 655
        hbox:
            spacing 16
            use salary_card_picture(d, 196, 147, "crisis")
            vbox:
                xsize 356
                spacing 4
                text d.name style "salary_heading" size 27 xmaximum 356 language "anywhere"
                text ("เป้าหมาย {}  ·  จั่วฟรี {} ใบ".format(diff, free)) style "salary_muted" size 20
                text d.description style "salary_body" size 20 xmaximum 356 language "anywhere"
                if rule:
                    text effect_text(rule) style "salary_muted" size 19 xmaximum 356 language "anywhere"

screen salary_hand_card(g, cid):
    $ card = g.run.cards[cid]
    $ b = g.battle
    $ phase = g.run.current_state
    $ d = g.definition(cid)
    $ kind = g.card_kind(cid)
    $ available = g.can_activate(cid)
    $ selected = False
    $ pick = None
    $ status = "กำจัดแล้ว" if card.is_destroyed else ("ใช้แล้ว" if card.effect_used else ("ใช้ความสามารถได้" if available else SALARY_ZONE_LABELS[card.placement_type]))

    if not card.is_destroyed:
        if phase == State.EFFECT_TARGET_SELECTION:
            $ selected = cid == b.pending_effect.selected
            if cid in b.pending_targets:
                $ pick = salary_button("select_target", cid)
                $ status = "เลือกแล้ว" if selected else "เลือกเป็นเป้าหมาย"
        elif phase == State.CARD_REMOVAL_SELECTION:
            $ selected = cid in b.removal_selection
            $ cost = g.removal_cost(cid)
            if selected or cost <= g.removal_remaining:
                $ pick = salary_button("select_removal_card", cid)
                $ status = ("เลือกแล้ว · {} แต้ม" if selected else "กำจัด · {} แต้ม").format(cost)
            else:
                $ status = "ต้องใช้ {} แต้ม".format(cost)
        elif phase in (State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION):
            if b.resolution_input == "half_count":
                $ stress, eligible, slots = g.half_count()
                $ selected = cid in b.counted_choices
                if cid in stress:
                    $ status = "นับอัตโนมัติ"
                elif cid in eligible:
                    if selected or len(b.counted_choices) < slots:
                        $ pick = salary_button("toggle_counted_card", cid)
                        $ status = "นับแล้ว" if selected else "นับใบนี้"
                    else:
                        $ status = "ครบจำนวนที่เลือกได้"
            elif cid in b.pending_targets:
                $ pick = salary_button("resolve_choice", cid)
                $ status = "เลือกให้พลังเป็น 0"
        else:
            $ pick = Show("salary_card_dialog", cid=cid)

    $ power = None if card.is_destroyed else "{:+d}".format(g.effective_card_power(cid))
    $ title = g.display_name(cid)
    button:
        id ("salary_hand_" + cid)
        style "salary_hand_tile"
        xysize (208, 200)
        action (pick or NullAction())
        sensitive (pick is not None)
        selected selected
        vbox:
            xsize 184
            spacing 6
            use salary_card_face(d, "removed" if card.is_destroyed else kind, title, "", power, (184, 84), compact=True)
            if not card.is_destroyed:
                text status style "salary_card_note" size 18 xmaximum 184 language "anywhere"

screen salary_card_dialog(cid, cause=None):
    modal True
    zorder 90
    key "game_menu" action Hide("salary_card_dialog")
    $ g = salary_game
    if g and cid in g.live_cards:
        $ d = g.definition(cid)
        $ kind = g.card_kind(cid)
        $ active = g.active_effect(cid)
        $ usable = g.can_activate(cid)
        $ held = g.run.cards[cid]
        add Solid("#070f1bd0")
        frame:
            background salary_card_stock()
            xsize 694
            align (.5, .5)
            padding (38, 34)
            at salary_card_pop()
            vbox:
                xsize 618
                spacing 12
                text SALARY_DRAW_LABELS.get(cause, "การ์ดในมือ") style "salary_card_note" size 24
                use salary_card_face(d, kind, g.display_name(cid), "พลัง", "{:+d}".format(g.effective_card_power(cid)), (618, 392))
                use salary_card_rule(618)
                for effect in d.effects:
                    text effect_text(effect) style "salary_card_ink" size 24 xmaximum 618 language "anywhere"
                if active and held.effect_used:
                    text "ใช้ความสามารถของใบนี้แล้ว" style "salary_card_note" size 22
                elif active and not usable:
                    if g.run.current_state != State.PLAYER_ACTION:
                        text "ใช้ความสามารถได้ระหว่างตัดสินใจก่อนสรุปผล" style "salary_card_note" size 22
                    elif active.id == "REDUCE_DIFFICULTY_STEP":
                        text ("ลดเป้าหมายวิกฤตด้วยใบนี้ไม่ได้" if g.in_crisis else "เป้าหมายต่ำสุดแล้ว") style "salary_card_note" size 22
                    else:
                        text SALARY_UNAVAILABLE_EFFECTS.get(active.id, "ใช้ความสามารถไม่ได้ในตอนนี้") style "salary_card_note" size 22
                elif not active and d.effects:
                    text "ผลของการ์ดทำงานอัตโนมัติตามเงื่อนไข" style "salary_card_note" size 22
                elif d.flavor_text:
                    text d.flavor_text style "salary_card_note" size 22 xmaximum 618 language "anywhere"
                hbox:
                    xalign 1.0
                    spacing 12
                    if usable:
                        textbutton "ใช้ความสามารถ" id "salary_ui_use_card" style "salary_primary" xminimum 156 action salary_button("activate_effect", cid, dismiss_card=True)
                    textbutton ("เก็บไว้ในมือ" if cause else "ปิด") id "salary_ui_keep_card" style ("salary_button" if usable else "salary_primary") xminimum 156 action Hide("salary_card_dialog")
    else:
        timer 0.01 action Hide("salary_card_dialog")

