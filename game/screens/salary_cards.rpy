define SALARY_CARD_THEMES = {
    "encounter": ("เหตุการณ์", "#a4dfcd", "#20483e"),
    "crisis": ("วิกฤต", "#ffb7a8", "#672d32"),
    "habit": ("นิสัย", "#bfdef1", "#29435d"),
    "skill": ("ทักษะ", "#f7db9b", "#573a21"),
    "stress": ("ความเครียด", "#ecc1db", "#56314c"),
    "removed": ("กำจัดแล้ว", "#d1ccc7", "#555253"),
}

define SALARY_EFFECT_ICONS = {
    "GAIN_MONEY": ("wallet", "รับเงิน"),
    "DRAW_CARDS": ("skill-draw", "จั่วเพิ่ม"),
    "DESTROY_CARD": ("skill-trash", "ลบการ์ด"),
    "DOUBLE_POWER": ("skill-double", "คูณพลัง"),
    "COPY_EFFECT": ("skill-copy", "คัดลอก"),
    "REDUCE_DIFFICULTY_STEP": ("skill-target", "ลดเป้า"),
    "SORT_TOP_CARDS": ("skill-sort", "จัดกอง"),
    "EXCHANGE_CARD": ("skill-swap", "แลกการ์ด"),
    "MOVE_TO_BOTTOM": ("skill-bottom", "ส่งใต้กอง"),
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
    activate_sound None
    background None
    hover_background None
    padding (0, 0)

transform salary_offer_bounce:
    on hover:
        easeout .10 yoffset -12
        easein .11 yoffset -5
        easeout .08 yoffset -7
    on idle:
        easeout .13 yoffset 0

style salary_hand_tile is salary_button:
    background salary_card_stock(compact=True)
    hover_background salary_card_stock("#ffedc9", compact=True)
    selected_idle_background salary_card_stock("#c9efdf", compact=True)
    selected_hover_background salary_card_stock("#d8f6e4", compact=True)
    insensitive_background salary_card_stock("#d6d2ce", compact=True)
    padding (12, 10)

style salary_removal_tile is salary_hand_tile:
    selected_idle_background salary_card_stock("#ffcabc", compact=True)
    selected_hover_background salary_card_stock("#ffded3", compact=True)

screen salary_card_topline(kind, width, metric, value, compact=False, skill=None):
    $ label, accent, ink = SALARY_CARD_THEMES[kind]
    frame:
        background salary_card_corner(6 if compact else 8, ink)
        xysize (width, 30 if compact else 47)
        padding (10 if compact else 16, 3)
        fixed:
            hbox:
                yalign .5
                spacing (6 if compact else 9)
                if skill:
                    add salary_icon(skill[0], 20 if compact else 29, "#fff8eb") yalign .5
                text (skill[1] if compact and skill else label) style "salary_card_title" size (17 if compact else 24) color "#fff8eb" yalign .5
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

screen salary_card_face(definition, kind, name, metric, value, art_size, compact=False, skill=None):
    $ width, height = art_size
    vbox:
        xsize width
        spacing (6 if compact else 12)
        use salary_card_topline(kind, width, metric, value, compact, skill)
        use salary_card_picture(definition, width, height, kind, compact)
        text name:
            style "salary_card_title"
            size (20 if compact else 34)
            xmaximum width
            language "anywhere"

screen salary_card_rule(width):
    add Frame("gui/salary-card-rule.png", 0, 0, tile=True) xysize (width, 3)

screen salary_deck_card(g, cid, tab):
    $ definition = g.definition(cid)
    $ active = g.active_effect(cid)
    $ skill = SALARY_EFFECT_ICONS.get(active.id) if active else None
    button:
        id ("salary_deck_card_" + cid)
        style "salary_hand_tile"
        xysize (254, 232)
        action Show("salary_card_dialog", cid=cid, collection=tab)
        use salary_card_face(definition, g.card_kind(cid), g.display_name(cid), "", "{:+d}".format(definition.base_power), (230, 128), compact=True, skill=skill)

screen salary_offer_card(g, cid, index, crisis, guide=None):
    $ definition = g.definition(cid)
    $ target, free, rule = g.crisis_preview(cid) if crisis else (g.encounter_difficulty(cid), definition.free_draw, None)
    $ kind = "crisis" if crisis else "encounter"
    $ _, _, ink = SALARY_CARD_THEMES[kind]
    button:
        id ("salary_offer_{}".format(index))
        style "salary_offer_button"
        xsize 430
        action salary_button("select_crisis" if crisis else "select_encounter", cid, guide=guide)
        at ([] if guide else [salary_card_pop(.08 + index * .09)])
        vbox:
            at ([] if guide else [salary_offer_bounce])
            spacing 14
            frame:
                background salary_card_stock()
                xsize 430
                padding (22, 20)
                fixed:
                    xysize (386, 412)
                    use salary_card_face(definition, kind, definition.name, "เป้าหมาย", str(target), (386, 229))
                    vbox:
                        xsize 386
                        yalign 1.0
                        spacing 10
                        use salary_card_rule(386)
                        fixed:
                            xysize (386, 48)
                            text ("จั่วฟรี {} ใบ".format(free)) style "salary_card_title" color ink size 24 yalign .5
            frame:
                style "salary_panel"
                xsize 430
                padding (22, 16)
                vbox:
                    xsize 386
                    spacing 7
                    text definition.description style "salary_body" size 24 xmaximum 386 language "anywhere"
                    if crisis:
                        if rule:
                            text effect_text(rule) style "salary_muted" size 21 xmaximum 386 language "anywhere"
                    else:
                        text ("ทักษะเมื่อผ่าน · {} {:+d}".format(definition.reward_name, definition.base_power)) style "salary_label" size 22 xmaximum 386 language "anywhere"
                        for effect in definition.effects:
                            $ skill = SALARY_EFFECT_ICONS.get(effect.id)
                            hbox:
                                spacing 8
                                if skill:
                                    add salary_icon(skill[0], 24, "#f7db9b") yalign .5
                                text effect_text(effect) style "salary_muted" size 21 xmaximum (354 if skill else 386) language "anywhere"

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

screen salary_hand_card(g, cid, guide=None):
    $ card = g.run.cards[cid]
    $ b = g.battle
    $ phase = g.run.current_state
    $ d = g.definition(cid)
    $ kind = g.card_kind(cid)
    $ active = g.active_effect(cid) if not card.is_destroyed else None
    $ skill = SALARY_EFFECT_ICONS.get(active.id) if active else None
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
            $ pick = salary_button("select_removal_card", cid, guide=guide)
            $ status = ("เลือก · {} แต้ม" if selected else "ลบ · {} แต้ม").format(cost)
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
        elif guide is None:
            $ pick = Show("salary_card_dialog", cid=cid)

    $ power = None if card.is_destroyed else "{:+d}".format(g.effective_card_power(cid))
    $ title = g.display_name(cid)
    button:
        id ("salary_hand_" + cid)
        style ("salary_removal_tile" if phase == State.CARD_REMOVAL_SELECTION else "salary_hand_tile")
        activate_sound (SALARY_UI_CLICK if isinstance(pick, Show) else None)
        xysize (208, 200)
        action (pick or NullAction())
        sensitive (pick is not None)
        selected selected
        vbox:
            xsize 184
            spacing 6
            use salary_card_face(d, "removed" if card.is_destroyed else kind, title, "", power, (184, 62 if phase == State.CARD_REMOVAL_SELECTION else 84), compact=True, skill=skill)
            if not card.is_destroyed:
                if phase == State.CARD_REMOVAL_SELECTION:
                    frame:
                        background salary_card_corner(6, "#9e3841" if selected else "#ffc2b4")
                        padding (8, 3)
                        xsize 184
                        hbox:
                            spacing 6
                            $ ink = "#fff8eb" if selected else "#52252a"
                            add salary_icon("skill-trash", 19, ink) yalign .5
                            text status style "salary_card_title" color ink size 17 yalign .5
                else:
                    text status style "salary_card_note" size 18 xmaximum 184 language "anywhere"

screen salary_card_dialog(cid, cause=None, collection=None):
    modal True
    zorder 90
    key "game_menu" action Hide("salary_card_dialog")
    $ g = salary_game
    if g and (collection is not None or cid in g.live_cards):
        button:
            background Solid("#070f1bd0")
            xfill True
            yfill True
            keyboard_focus False
            action Hide("salary_card_dialog")
        use salary_card_preview(g, cid, cause, collection=collection)
    else:
        timer 0.01 action Hide("salary_card_dialog")

screen salary_card_preview(g, cid, cause, guide=None, collection=None):
    $ d = g.definition(cid)
    $ kind = g.card_kind(cid)
    $ active = g.active_effect(cid)
    $ skill = SALARY_EFFECT_ICONS.get(active.id) if active else None
    $ inspecting_deck = collection is not None
    $ usable = not inspecting_deck and g.can_activate(cid)
    $ power = d.base_power if inspecting_deck else g.effective_card_power(cid)
    $ held = g.run.cards[cid]
    frame:
        background salary_card_stock()
        xsize 694
        align (.5, .5)
        padding (38, 34)
        at ([] if guide else [salary_card_pop()])
        vbox:
            xsize 618
            spacing 12
            text (SALARY_POPUPS[collection] if inspecting_deck else SALARY_DRAW_LABELS.get(cause, "การ์ดในมือ")) style "salary_card_note" size 24
            use salary_card_face(d, kind, g.display_name(cid), ("พลังพื้นฐาน" if inspecting_deck else "พลัง"), "{:+d}".format(power), (618, 392), skill=skill)
            use salary_card_rule(618)
            for effect in d.effects:
                text effect_text(effect) style "salary_card_ink" size 24 xmaximum 618 language "anywhere"
            if inspecting_deck:
                if d.flavor_text:
                    text d.flavor_text style "salary_card_note" size 22 xmaximum 618 language "anywhere"
                textbutton "ปิดการ์ด" id "salary_ui_close_deck_card" style "salary_button" xalign 1.0 action Hide("salary_card_dialog")
            elif active and held.effect_used:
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
            if usable:
                textbutton "ใช้ความสามารถ" id "salary_ui_use_card" style "salary_primary" xalign 1.0 xminimum 156 activate_sound None action salary_button("activate_effect", cid, dismiss_card=True, guide=guide)
            if guide is not None and not usable:
                textbutton "ปิดการ์ด" id "salary_tutorial_close_card" style "salary_primary" xalign 1.0 action guide.action("close_card")
