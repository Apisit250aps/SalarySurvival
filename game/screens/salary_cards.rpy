define SALARY_CARD_THEMES = {
    "encounter": ("เหตุการณ์", "#a4dfcd", "#20483e"),
    "crisis": ("วิกฤต", "#ffb7a8", "#672d32"),
    "habit": ("นิสัย", "#bfdef1", "#29435d"),
    "skill": ("ทักษะ", "#f7db9b", "#573a21"),
    "stress": ("ความเครียด", "#ecc1db", "#56314c"),
    "removed": ("เลิกแล้ว", "#d1ccc7", "#555253"),
}

define SALARY_EFFECT_ICONS = {
    "GAIN_MONEY": ("wallet", "รับเงิน"),
    "DRAW_CARDS": ("skill-draw", "จั่วเพิ่ม"),
    "DESTROY_CARD": ("skill-trash", "เลิกใช้การ์ด"),
    "DOUBLE_POWER": ("skill-double", "คูณพลัง"),
    "COPY_EFFECT": ("skill-copy", "คัดลอก"),
    "REDUCE_DIFFICULTY_STEP": ("skill-target", "ลดเป้า"),
    "SORT_TOP_CARDS": ("skill-sort", "จัดลำดับ"),
    "EXCHANGE_CARD": ("skill-swap", "สลับการ์ด"),
    "MOVE_TO_BOTTOM": ("skill-bottom", "ย้ายไปท้ายกอง"),
}

define SALARY_UNAVAILABLE_EFFECTS = {
    "DRAW_CARDS": "ไม่มีการ์ดให้จั่ว",
    "DESTROY_CARD": "ต้องมีการ์ดใบอื่นให้เลือก",
    "DOUBLE_POWER": "ต้องมีการ์ดที่ยังไม่เคยคูณพลังในเหตุการณ์นี้",
    "COPY_EFFECT": "ไม่มีทักษะให้คัดลอกตอนนี้",
    "SORT_TOP_CARDS": "ไม่มีการ์ดให้เรียง",
    "EXCHANGE_CARD": "ไม่มีการ์ดให้จั่วมาแทน",
    "MOVE_TO_BOTTOM": "ต้องมีการ์ดใบอื่นให้ย้ายไปท้ายกอง",
}

# Optional line breaks for Thai copy shown in narrow card layouts.
define SALARY_CARD_WRAP_POINTS = {
    marked.replace("|", ""): marked.replace("|", "\u200b")
    for marked in (
        "ข้าวแกง|หน้าปากซอย",
        "เก็บค่าทำงาน|วันหยุด",
        "เลือกเป็น|เป้าหมาย",
        "ครบจำนวน|ที่เลือกได้",
        "เลือกให้พลัง|เป็น 0",
        "เมนูแรกที่พนักงานชี้|มีชื่อยาวพอ ๆ กับราคา",
        "ป้ายหน้าร้าน|ทำให้ของที่ไม่ได้ตั้งใจซื้อ|มีกำไรขึ้นมา",
        "แอปขึ้นราคาช่วงเร่งด่วน|พร้อมข้อความจากหัวหน้า",
        "น้ำยาล้างจานหยดสุดท้าย|หมดก่อนจานสุดท้าย",
        "สินค้าที่ค้างในตะกร้า|ดูเข้าใจคุณกว่าหัวหน้า",
        "ข้อความขอโทษที่รบกวน|มาพร้อมไฟล์ห้าไฟล์",
        "ร้านส่งแจ้งเตือนโปรสุดท้าย|เป็นวันที่สามติดกัน",
        "บัญชีขอเวลาเคลียร์เรื่อง|ที่ยังค้างอีกหนึ่งรอบ",
        "เสียงเคาะประตูดังขึ้น|ก่อนเสียงเงินเดือนเข้า",
        "ของที่ซื้อตุนไว้เริ่มละลาย|พร้อมแผนประหยัด",
        "สายจากบ้านมา|ตอนที่คุณเพิ่งดูยอดคงเหลือ",
        "งานที่ยังไม่ได้กดเซฟ|เหลือเพียงหน้าจอสีดำ",
        "ป้ายราคาสีแดง|อยู่ตรงระดับสายตาพอดี",
        "คนส่งถามยอดที่คุณ|จำไม่ได้ว่าเคยกดสั่ง",
        "ยอดขั้นต่ำสูงกว่า|ราคาจานเดียวที่อยากกิน",
        "หัวหน้าพิมพ์ว่าแป๊บเดียว|ตอนหกโมงเย็น",
        "ป้ายเขียนว่าหยุดหนึ่งวัน|ในวันที่คุณหิวที่สุด",
        "อีเมลขอบคุณมาเร็วกว่า|ที่คุณจะกดยกเลิก",
        "รถเที่ยวสุดท้ายออกไป|ตอนคุณลงบันได",
        "บัตรเชิญสวยจนซองด้านใน|ดูบางไปทันที",
        "คูณพลังการ์ดที่เลือกด้วย 2 การ์ดแต่ละใบ|ถูกคูณได้ครั้งเดียว|ต่อเหตุการณ์",
    )
}

init python:
    def salary_card_text(text):
        return SALARY_CARD_WRAP_POINTS.get(text, text)

    def salary_card_scale():
        return max(1.0, preferences.font_size)

    def salary_card_art_size(width):
        units = width // 4
        return units * 4, units * 3

    def salary_hand_tile_size(width=None):
        scale = salary_card_scale()
        width = width or round(178 * scale)
        return width, salary_card_art_size(width - 16)[1] + 124 + round(96 * (scale - 1))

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

    def salary_card_window(art, width, height, radius, fit="contain"):
        size = (width, height)
        image = Transform(art, fit=fit, xysize=size, align=(.5, .5))
        return AlphaMask(Fixed(image, xysize=size), salary_card_corner(radius, size=size))

    def salary_calendar_cell(tint):
        return Frame(Transform("images/gui/calendar/event-calendar-cell.png", matrixcolor=TintMatrix(tint)), 12, 12)

style salary_card_ink is salary_body:
    language "unicode"
    color "#302729"

style salary_card_title is salary_card_ink:
    color "#282025"

style salary_card_note is salary_card_ink:
    color "#655257"

style salary_offer_button is salary_button:
    activate_sound None
    background salary_card_corner(8, "#fffaf1")
    hover_background salary_card_corner(8, "#f6f4d9")
    selected_background salary_card_corner(8, "#e2efd2")
    selected_hover_background salary_card_corner(8, "#d2e7bc")
    insensitive_background salary_card_corner(8, "#fffaf1")
    padding (10, 8)

style salary_offer_confirm is salary_primary:
    insensitive_background salary_button_surface("#d1d7bd")

style salary_offer_confirm_text is salary_primary_text:
    insensitive_color "#3f5142"

style salary_calendar_offer is salary_offer_button:
    background salary_calendar_cell("#fffaf0")
    hover_background salary_calendar_cell("#fff0cf")
    selected_idle_background salary_calendar_cell("#cce7cb")
    selected_hover_background salary_calendar_cell("#b9ddbc")
    insensitive_background salary_calendar_cell("#fffaf0")

style salary_calendar_offer_vscrollbar is vscrollbar:
    xsize 8
    unscrollable "hide"
    base_bar Solid("#f1e4c8")
    thumb Solid("#5e826f")

define SALARY_CARD_KIND_ICON = {
    "habit": "calendar", "skill": "skill-target", "stress": "stress", "removed": "skill-trash",
}

define SALARY_DRAW_ICON = {
    "free": "skill-draw", "paid": "wallet", "effect": "skill-draw",
    "exchange": "skill-swap", "bottom_replacement": "skill-bottom",
}

transform salary_card_placed:
    xoffset 42
    yoffset -14
    alpha .45
    easeout .24 xoffset 0 yoffset 0 alpha 1.0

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
        xysize (width, round((30 if compact else 47) * salary_card_scale()))
        padding (10 if compact else 16, 3)
        fixed:
            hbox:
                yalign .5
                spacing (6 if compact else 9)
                if skill:
                    add salary_icon(skill[0], 20 if compact else 29, "#fff8eb") yalign .5
                $ kind_label = skill[1] if compact and skill else label
                if kind_label:
                    text kind_label style "salary_card_title" size (17 if compact else 24) color "#fff8eb" yalign .5
            if value is not None:
                frame:
                    xalign 1.0
                    yalign .5
                    background salary_card_corner(4 if compact else 6, accent)
                    padding (9 if compact else 12, 2)
                    text ("{}  {}".format(metric, value) if metric else value) style "salary_card_title" size (17 if compact else 24) color ink

screen salary_card_picture(definition, width, kind, compact=False, widget_id=None):
    $ art_width, art_height = salary_card_art_size(width)
    $ radius = 6 if compact else 8
    $ label, accent, ink = SALARY_CARD_THEMES[kind]
    $ art = salary_card_art(definition)
    if art and kind == "removed":
        $ art = Transform(art, matrixcolor=SaturationMatrix(.25))
    fixed:
        xysize (art_width, art_height)
        xalign .5
        if art:
            add salary_card_window(art, art_width, art_height, radius) id widget_id
        else:
            add salary_card_corner(radius, accent)
            if kind != "removed":
                text label style "salary_card_ink" color ink size (18 if width < 220 else 25) align (.5, .5)

screen salary_card_face(definition, kind, name, metric, value, width, compact=False, skill=None):
    vbox:
        xsize width
        spacing (4 if compact else 12)
        use salary_card_topline(kind, width, metric, value, compact, skill)
        use salary_card_picture(definition, width, kind, compact)
        text salary_card_text(name):
            style "salary_card_title"
            size (20 if compact else 34)
            xmaximum width

screen salary_card_rule(width):
    add Frame("gui/salary-card-rule.png", 0, 0, tile=True) xysize (width, 3)

screen salary_deck_card(g, cid, tab):
    $ definition = g.definition(cid)
    $ active = g.active_effect(cid)
    $ skill = SALARY_EFFECT_ICONS.get(active.id) if active else None
    $ width = round(254 * salary_card_scale())
    $ power = g.effective_card_power(cid) if tab in SALARY_LANE_TITLES else definition.base_power
    button:
        id ("salary_deck_card_" + cid)
        style "salary_hand_tile"
        xysize (width, salary_card_art_size(width - 24)[1] + 104 + round(76 * (salary_card_scale() - 1)))
        action Show("salary_card_dialog", cid=cid, collection=tab)
        use salary_card_face(definition, g.card_kind(cid), g.display_name(cid), "", "{:+d}".format(power), width - 24, compact=True, skill=skill)

screen salary_offer_metric(icon, label, value, accent="#d9eadc", limit=460):
    hbox:
        spacing 7
        frame:
            background salary_card_corner(6, accent)
            padding (5, 5)
            add salary_icon(icon, 24, "#29443a")
        if label:
            text label style "salary_card_note" size 21 yalign .5
        text salary_card_text(str(value)) style "salary_card_title" size 24 xmaximum limit yalign .5

screen salary_offer_card(g, cid, index, crisis, operation, chosen=False, compact=False, calendar_page=False):
    $ definition = g.definition(cid)
    $ target, free, rule = g.crisis_preview(cid) if crisis else (g.encounter_difficulty(cid), definition.free_draw, None)
    $ defeated = cid in g.run.defeated_crises
    $ width, art_height = salary_card_art_size(368 if compact else 488)
    button:
        id ("salary_offer_{}".format(index))
        style ("salary_calendar_offer" if calendar_page else "salary_offer_button")
        xsize (width + 20)
        action operation
        selected chosen
        alt ("{} · เป้า {} · ฟรี {}{}".format(definition.name, target, free, " · เลือกแล้ว" if chosen else ""))
        at ([salary_fade_arrive] if renpy.game.preferences.transitions else [])
        vbox:
            xsize width
            spacing 6
            fixed:
                xysize (width, art_height)
                use salary_card_picture(definition, width, "crisis" if crisis else "encounter")
                if calendar_page and chosen:
                    frame:
                        id "salary_ui_event_calendar_selected"
                        background salary_card_corner(8, "#265744")
                        xalign 1.0
                        xoffset -13
                        ypos 13
                        padding (12, 5)
                        text "{font=DejaVuSans.ttf}✓{/font} เลือกแล้ว" style "salary_card_title" size 24 color "#fffaf1"
                else:
                    frame:
                        background salary_card_corner(8, "#265744" if chosen or defeated else "#fffaf1")
                        xysize (44, 44)
                        xalign 1.0
                        xoffset -13
                        ypos 13
                        padding (0, 0)
                        text ("✓" if chosen or defeated else "…" if crisis else "○") font "DejaVuSans.ttf" size 25 color ("#fffaf1" if chosen or defeated else "#265744") align (.5, .5)
            text salary_card_text(definition.name) style "salary_card_title" size 33 xmaximum width
            if defeated:
                use salary_offer_metric("skill-target", "", "รับมือแล้ว")
            else:
                hbox:
                    xsize width
                    box_wrap True
                    spacing 14
                    use salary_offer_metric("skill-target", "เป้า", target)
                    use salary_offer_metric("calendar", "ฟรี", free, "#e5ebc2")
                    # The description below already names the reward; the chip only wraps the row.
                    if not crisis and not calendar_page:
                        use salary_offer_metric("reward", "", definition.reward_name, "#f6dfb6", limit=272)
            if calendar_page:
                viewport:
                    id ("salary_ui_offer_description_{}".format(index))
                    xysize (width, 147 if compact else 119)
                    mousewheel "change"
                    draggable True
                    scrollbars "vertical"
                    style_prefix "salary_calendar_offer"
                    vbox:
                        xmaximum (width - 16)
                        spacing 4
                        text salary_card_text(definition.description) style "salary_card_ink" size 23 xmaximum (width - 16)
                        text ("{} {:+d} พลัง".format(salary_card_text(definition.reward_name), definition.base_power)) style "salary_card_ink" size 22 xmaximum (width - 16)
                        for effect in definition.effects:
                            text salary_card_text(effect_text(effect)) style "salary_card_note" size 21 xmaximum (width - 16)


screen salary_situation_detail(g, cid, pick=None):
    modal True
    zorder 110
    $ close = Hide("salary_situation_detail")
    key "game_menu" action close
    $ d = g.definition(cid)
    $ crisis = d.card_type == "crisis"
    $ current = g.battle and cid == g.battle.card_id
    $ defeated = cid in g.run.defeated_crises
    $ width = 762 if renpy.variant("small") else 690
    $ content_width = width - 14
    $ target, free, rule = g.crisis_preview(cid) if crisis else (
        (g.battle.effective_difficulty, g.battle.free_draw_limit, None) if current
        else (g.encounter_difficulty(cid), d.free_draw, None))

    button:
        background Solid("#091b1ed0")
        xfill True
        yfill True
        at salary_bleed
        keyboard_focus False
        action close
    frame:
        background salary_card_corner(8, "#f8f2e6")
        xsize (width + 36)
        align (.5, .5)
        padding (18, 18)
        at ([salary_panel_arrive] if renpy.game.preferences.transitions else [])
        vbox:
            xsize width
            spacing 10
            viewport:
                xsize width
                ymaximum 830
                viewport_yfill False
                mousewheel "change"
                draggable True
                scrollbars "vertical"
                style_prefix "salary_calendar_offer"
                vbox:
                    xsize content_width
                    spacing 10
                    use salary_card_picture(d, content_width, "crisis" if crisis else "encounter")
                    text salary_card_text(d.name) style "salary_card_title" size 39 xmaximum content_width
                    hbox:
                        xsize content_width
                        box_wrap True
                        spacing 20
                        if defeated:
                            use salary_offer_metric("skill-target", "", "รับมือแล้ว")
                        else:
                            use salary_offer_metric("skill-target", "เป้า", target)
                            use salary_offer_metric("calendar", "ฟรี", free, "#e5ebc2")
                            if not crisis:
                                use salary_offer_metric("reward", "", d.reward_name, "#f6dfb6")
                    text salary_card_text(d.description) style "salary_card_ink" size (32 if renpy.variant("small") else 25) xmaximum content_width
                    if not crisis and d.effects:
                        text "ทักษะของการ์ดรางวัล" style "salary_card_ink"
                        for effect in d.effects:
                            text effect_text(effect) style "salary_card_note" xmaximum content_width
                    if rule and not defeated:
                        use salary_offer_metric("stress", "", effect_text(rule), "#f3d2c8", limit=(content_width - 48))
                    if crisis and not defeated:
                        text "ถ้าพลังไม่ถึงเป้าหรือจ่ายค่าใช้จ่ายไม่ได้ เกมจะจบ" style "salary_card_note" size 22
            hbox:
                xalign 1.0
                spacing 10
                textbutton "ปิด":
                    id "salary_ui_close_situation_detail"
                    style "salary_button"
                    yminimum (96 if renpy.variant("small") else 56)
                    action close
                if pick is not None:
                    use salary_labeled_button("skill-target", "เลือกเรื่องนี้", [close, pick], "salary_ui_pick_situation", "salary_primary", touch_target=True)

screen salary_current_situation(g, guide=None, compact=False):
    $ b = g.battle
    $ d = g.definition(b.card_id)
    $ power = b.result["power"] if b.result else g.current_power
    $ partly_counted = b.crisis_rule and b.crisis_rule.id == "HALF_CARDS_COUNT" and not b.result and len(b.counted_choices) < g.half_count()[2]
    $ ratio = "{}{} / {}".format("≈ " if partly_counted else "", power, b.effective_difficulty)
    $ width = 232 if compact else 328
    button:
        id "salary_ui_current_situation"
        style "salary_offer_button"
        xsize (width + 20)
        action (Show("salary_situation_detail", g=g, cid=b.card_id) if guide is None else None)
        alt ("รายละเอียด {} · {}".format(d.name, ratio))
        at ([salary_panel_arrive] if renpy.game.preferences.transitions else [])
        vbox:
            xsize width
            spacing 7
            use salary_card_picture(d, width, "crisis" if g.in_crisis else "encounter", widget_id="salary_ui_current_situation_art")
            text salary_card_text(d.name) style "salary_card_title" size 32 xmaximum width
            hbox:
                spacing 10
                use salary_offer_metric("skill-target", "", ratio)
                if not compact:
                    text "กำลังรับมือ" style "salary_card_note" size 21 yalign .5


screen salary_hand_card(g, cid, power, cause, animate=False, guide=None, removal_width=None):
    $ card = g.run.cards[cid]
    $ b = g.battle
    $ phase = g.run.current_state
    $ d = g.definition(cid)
    $ kind = "removed" if card.is_destroyed else g.card_kind(cid)
    $ kind_icon = (SALARY_CARD_KIND_ICON[kind], "")
    $ origin_icon = SALARY_DRAW_ICON.get(cause, "skill-draw")
    $ origin = SALARY_DRAW_LABELS.get(cause, SALARY_ZONE_LABELS.get(card.placement_type, "บนโต๊ะ"))
    $ available = g.can_activate(cid)
    $ selected = False
    $ pick = None
    $ status = "เลิกแล้ว" if card.is_destroyed else ("ใช้แล้ว" if card.effect_used else ("ใช้ทักษะได้" if available else origin))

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
            $ status = ("เลือก {} แต้ม" if selected else "เลิก {} แต้ม").format(cost)
        elif phase in (State.ENCOUNTER_RESOLUTION, State.CRISIS_RESOLUTION):
            if b.resolution_input == "half_count":
                $ stress, eligible, slots = g.half_count()
                $ selected = cid in b.counted_choices
                if cid in stress:
                    $ status = "นับอัตโนมัติ"
                elif cid in eligible:
                    if selected or len(b.counted_choices) < slots:
                        $ pick = salary_button("toggle_counted_card", cid)
                        $ status = "นับแล้ว" if selected else "นับรายการนี้"
                    else:
                        $ status = "ครบจำนวนที่เลือกได้"
            elif cid in b.pending_targets:
                $ pick = salary_button("resolve_choice", cid)
                $ status = "เลือกให้พลังเป็น 0"
        elif guide is None:
            $ pick = Show("salary_card_dialog", cid=cid)
        else:
            $ pick = guide.action("inspect_card", cid)

    $ score = "–" if power is None else "{:+d}".format(power) if power else "0"
    $ title = g.display_name(cid)
    $ width, tile_height = salary_hand_tile_size(removal_width)
    $ inner_width = width - 16
    button:
        id ("salary_hand_" + cid)
        style ("salary_removal_tile" if phase == State.CARD_REMOVAL_SELECTION else "salary_hand_tile")
        activate_sound (SALARY_UI_CLICK if isinstance(pick, Show) else None)
        xysize (width, tile_height)
        padding (8, 7)
        at ([salary_card_placed] if animate and renpy.game.preferences.transitions else [])
        alt ("{} · {} · {} · {}".format(title, SALARY_CARD_THEMES[kind][0], score, status))
        tooltip ("{}  {}  {}".format(title, SALARY_CARD_THEMES[kind][0], origin) if pick and guide is None and removal_width is None else None)
        action (pick or NullAction())
        sensitive (pick is not None)
        selected selected
        vbox:
            xsize inner_width
            spacing 3
            use salary_card_face(d, kind, title, "", score, inner_width, compact=True, skill=kind_icon)
            if not card.is_destroyed:
                if phase == State.CARD_REMOVAL_SELECTION:
                    frame:
                        background salary_card_corner(6, "#9e3841" if selected else "#ffc2b4")
                        padding (8, 3)
                        xsize inner_width
                        hbox:
                            spacing 6
                            $ ink = "#fff8eb" if selected else "#52252a"
                            add salary_icon("skill-trash", 19, ink) yalign .5
                            text salary_card_text(status) style "salary_card_title" color ink size 17 xmaximum (inner_width - 41) yalign .5
                else:
                    hbox:
                        spacing 4
                        add salary_icon("skill-target" if available else origin_icon, 16, "#46574a") yalign .5
                        text salary_card_text(status) style "salary_card_note" size 16 xmaximum (inner_width - 20) yalign .5

screen salary_card_dialog(cid, cause=None, collection=None):
    modal True
    zorder 110
    key "game_menu" action Hide("salary_card_dialog")
    $ g = salary_game
    if g and (collection is not None or cid in g.live_cards):
        button:
            background Solid("#070f1bd0")
            xfill True
            yfill True
            at salary_bleed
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
    $ inspecting_lane = collection in SALARY_LANE_TITLES
    $ base_power = inspecting_deck and not inspecting_lane
    $ usable = not inspecting_deck and g.can_activate(cid)
    $ power = d.base_power if base_power else g.effective_card_power(cid)
    $ source_label = SALARY_LANE_TITLES[collection] if inspecting_lane else (SALARY_POPUPS[collection] if inspecting_deck else SALARY_DRAW_LABELS.get(cause, "การ์ดบนโต๊ะ"))
    $ held = g.run.cards[cid]
    $ small = renpy.variant("small")
    $ width = 718 if small else 634
    $ content_width = width - 14
    $ body_size = 32 if small else 24
    frame:
        background salary_card_stock()
        xsize (width + 76)
        align (.5, .5)
        padding (38, 34)
        at ([] if guide else [salary_card_pop()])
        vbox:
            xsize width
            spacing 12
            viewport:
                xsize width
                ymaximum 790
                viewport_yfill False
                mousewheel "change"
                draggable True
                scrollbars "vertical"
                style_prefix "salary_calendar_offer"
                vbox:
                    xsize content_width
                    spacing 10
                    text source_label style "salary_card_note" size 24
                    use salary_card_face(d, kind, g.display_name(cid), ("พลังพื้นฐาน" if base_power else "พลัง"), "{:+d}".format(power), content_width, skill=skill)
                    use salary_card_rule(content_width)
                    for effect in d.effects:
                        text effect_text(effect) style "salary_card_ink" size body_size xmaximum content_width
                    if inspecting_deck:
                        if d.flavor_text:
                            text salary_card_text(d.flavor_text) style "salary_card_note" size (body_size - 2) xmaximum content_width
                    elif active and held.effect_used:
                        text "ใช้ทักษะของการ์ดใบนี้แล้ว" style "salary_card_note" size 22
                    elif active and not usable:
                        if g.run.current_state != State.PLAYER_ACTION:
                            text "ใช้ทักษะได้ก่อนกดสรุปผล" style "salary_card_note" size 22
                        elif active.id == "REDUCE_DIFFICULTY_STEP":
                            text ("ทักษะนี้ใช้ลดเป้าวิกฤตไม่ได้" if g.in_crisis else "เป้าหมายต่ำสุดแล้ว") style "salary_card_note" size 22
                        else:
                            text SALARY_UNAVAILABLE_EFFECTS.get(active.id, "ใช้ทักษะไม่ได้ในตอนนี้") style "salary_card_note" size 22
                    elif not active and d.effects:
                        text "การ์ดใบนี้มีผลอัตโนมัติ" style "salary_card_note" size 22
                    elif d.flavor_text:
                        text salary_card_text(d.flavor_text) style "salary_card_note" size 22 xmaximum content_width
            hbox:
                xalign 1.0
                spacing 10
                textbutton "ปิดรายละเอียด":
                    id ("salary_ui_close_deck_card" if inspecting_deck else "salary_ui_close_card")
                    style "salary_button"
                    yminimum (96 if small else 56)
                    action (guide.action("close_card") if guide else Hide("salary_card_dialog"))
                if usable:
                    use salary_labeled_button("reward", "ใช้ทักษะ", salary_button("activate_effect", cid, dismiss_card=True, guide=guide),
                        "salary_ui_use_card", "salary_primary", sound=None, touch_target=True)
