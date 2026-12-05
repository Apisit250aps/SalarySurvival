style salary_body is default:
    font gui.interface_text_font
    size 26
    color "#e5edf5"

style salary_muted is salary_body:
    size 23
    color "#a8b9ca"

style salary_label is salary_body:
    size 22
    color "#8de4bb"

style salary_title is salary_body:
    size 55
    color "#f7f5e9"

style salary_heading is salary_body:
    size 34
    color "#f7f5e9"

style salary_panel is empty:
    background Frame(Transform("gui/salary-panel.png", xysize=(78, 78)), 27, 27)
    padding (24, 18)
    xfill True

init -1 python:
    def salary_button_surface(color):
        return Frame(Transform("gui/salary-button.png", matrixcolor=TintMatrix(color)), 25, 25)

style salary_button is button:
    activate_sound SALARY_UI_CLICK
    background salary_button_surface("#a7d8f0")
    hover_background salary_button_surface("#d2edf8")
    selected_background salary_button_surface("#7fcdbb")
    selected_hover_background salary_button_surface("#a4e5d3")
    insensitive_background salary_button_surface("#555f62")
    padding (18, 10)
    yminimum 56
    keyboard_focus True

style salary_button_text is salary_body:
    size 26
    align (.5, .5)
    text_align .5
    color "#2b2118"
    hover_color "#241c16"
    selected_color "#241c16"
    insensitive_color "#e0e6e7"

style salary_primary is salary_button:
    background salary_button_surface("#7fcdbb")
    hover_background salary_button_surface("#b7edda")

style salary_primary_text is salary_button_text

style salary_danger is salary_button:
    background salary_button_surface("#f4978e")
    hover_background salary_button_surface("#ffc1b6")

style salary_danger_text is salary_button_text

style salary_system_button is salary_button:
    background salary_button_surface("#fff6e9")
    hover_background salary_button_surface("#a7d8f0")
    selected_idle_background salary_button_surface("#7fcdbb")
    selected_hover_background salary_button_surface("#a4e5d3")
    insensitive_background salary_button_surface("#a7aeaf")
    padding (18, 7)

style salary_system_button_text is salary_button_text:
    size 30
    insensitive_color "#3f4849"

style window:
    background Solid("#101e2dd4")

style namebox:
    background Solid("#1e3547")

style say_dialogue:
    color "#e5edf5"

transform salary_title_motion:
    alpha 0.0
    yoffset 14
    easeout .45 alpha 1.0 yoffset 0
    block:
        ease 1.9 yoffset -6
        ease 1.9 yoffset 0
        repeat

screen salary_main():
    add Solid("#0a1422") at salary_bleed
    $ menu_art = salary_asset("images/gui/main-menu.webp")
    if menu_art:
        use salary_backdrop(menu_art)
    else:
        add Solid("#13283a") xpos 1190 xsize 730
        add Solid("#274858") xpos 1260 ypos 190 xsize 525 ysize 635
        add Solid("#153349") xpos 1276 ypos 206 xsize 493 ysize 603
        add Solid("#91e4b6") xpos 1276 ypos 206 xsize 12 ysize 603
        vbox:
            xpos 1340
            ypos 323
            spacing 14
            text "เงินหลังหักบิล" style "salary_label"
            text "฿3,000" style "salary_title" size 94
            text "อีก 4 สัปดาห์ถึงเงินเดือนออก" style "salary_muted"
    vbox:
        xpos 132
        yalign .51
        spacing 18
        fixed:
            xysize (720, 312)
            add "images/gui/salary-wordmark.webp":
                xysize (720, 312)
                fit "contain"
                at salary_title_motion
        null height 16
        use salary_labeled_button("calendar", "เริ่มเกมใหม่", Start(), "salary_ui_start_game", "salary_primary", width=367, content_xalign=0.0)
        use salary_labeled_button("skill-target", "วิธีเล่น", ShowMenu("salary_tutorial", _transition=None), "salary_ui_tutorial", width=367, content_xalign=0.0)
        use salary_labeled_button("save", "โหลดเกม", ShowMenu("load"), width=367, content_xalign=0.0)
        use salary_labeled_button("settings", "ตั้งค่า", ShowMenu("preferences"), width=367, content_xalign=0.0)
        use salary_labeled_button("history", "ออกจากเกม", Quit(confirm=True), width=367, content_xalign=0.0)

define SALARY_DIFFICULTY_ART = {
    "easy": ("#ffd79b", "เริ่มงานใหม่ มีเงินสำรองให้ลองผิดลองถูก"),
    "normal": ("#9ae8cd", "ชีวิตคนทำงานในกรุงเทพฯ จัดเงินให้พอถึงสิ้นเดือน"),
    "hard": ("#ffae9b", "เงินสำรองน้อยลง สัปดาห์ท้ายรับมือยากขึ้น"),
    "expert": ("#b3ccf4", "มีภาระที่บ้าน เงินสำรองน้อยและวิกฤตหนักขึ้น"),
}

screen salary_difficulty():
    on "show" action Function(salary_music, "main-menu")
    default preview = "normal"
    $ config_data, profiles = salary_content[:2]
    $ profile = profiles[preview]
    $ accent, caption = SALARY_DIFFICULTY_ART[preview]
    $ starting = min(config_data["maximum_money"], config_data["starting_money"] + profile["starting_money_offset"])
    $ modifiers = profile["encounter_modifiers"]
    $ adjustment = "{:+d}".format(modifiers[0]) if min(modifiers) == max(modifiers) else "{:+d} ถึง {:+d}".format(min(modifiers), max(modifiers))
    $ art = salary_asset("images/gui/difficulty/{}.webp".format(preview))
    $ preview_size = (688, 596)

    add Solid("#101b24") at salary_bleed
    $ backdrop = salary_asset("images/gui/difficulty-background.webp")
    if backdrop:
        use salary_backdrop(backdrop)
        add Solid("#101b2440") at salary_bleed
    hbox:
        xalign .5
        yalign .5
        spacing 120
        vbox:
            xsize 640
            spacing 16
            yalign .5
            text "เริ่มเดือนใหม่" style "salary_title" size 68
            text "เลือกระดับความยาก" style "salary_muted" size 30
            null height 20
            for level, item in profiles.items():
                textbutton item["name"]:
                    style "salary_difficulty_choice"
                    action [SetScreenVariable("preview", level), Function(salary_cue, "difficulty-" + level, "salary_ui")]
                    selected (level == preview)
                    xsize 610
            null height 18
            textbutton "กลับเมนูหลัก" style "salary_button" action MainMenu(confirm=False)
        frame:
            background salary_button_surface("#fef5e6")
            xsize 720
            padding (16, 16)
            vbox:
                spacing 16
                fixed:
                    xysize preview_size
                    if art:
                        add salary_card_window(art, *preview_size, radius=18, fit="cover")
                    else:
                        add salary_card_corner(18, accent, size=preview_size)
                        text profile["name"] style "salary_heading" color "#182630" align (.5, .5)
                vbox:
                    xalign .5
                    xsize 640
                    spacing 5
                    text profile["name"] style "salary_heading" size 42 color "#222a30"
                    text caption style "salary_body" size 24 color "#37454c"
                    text ("เงินเริ่มต้น {}    ความเครียด {} รายการ".format(salary_cash(starting), profile["starting_stress"])) style "salary_body" size 24 color "#243d39"
                    text ("เป้าเหตุการณ์ {}    เป้าวิกฤต {:+d}".format(adjustment, profile["crisis_modifier"])) style "salary_body" size 22 color "#4a5660"
                textbutton "ยืนยันความยาก":
                    id "salary_ui_confirm_difficulty"
                    style "salary_primary"
                    action Return(preview)
                    xalign .5
                    xsize 330

style salary_difficulty_choice is salary_button:
    activate_sound None
    background salary_button_surface("#fff6e9")
    hover_background salary_button_surface("#a7d8f0")
    selected_background salary_button_surface("#ffc98b")
    selected_hover_background salary_button_surface("#ffdcad")
    padding (24, 15)

style salary_difficulty_choice_text is salary_button_text:
    size 30
