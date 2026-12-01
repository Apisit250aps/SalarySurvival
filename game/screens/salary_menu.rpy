style salary_body is default:
    font "fonts/NotoSansThai.ttf"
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

style salary_chrome is empty:
    background Solid("#0a1422")
    xfill True
    yfill True

style salary_panel is empty:
    background Solid("#142438")
    padding (24, 18)
    xfill True

style salary_button is button:
    background Solid("#21374c")
    hover_background Solid("#36536d")
    selected_background Solid("#395e51")
    insensitive_background Solid("#172638")
    padding (16, 9)
    keyboard_focus True

style salary_button_text is salary_body:
    size 24
    hover_color "#ffffff"
    selected_color "#b9ffdb"
    insensitive_color "#8292a0"

style salary_primary is salary_button:
    background Solid("#9aebbd")
    hover_background Solid("#c4ffda")

style salary_primary_text is salary_button_text:
    color "#0d271e"
    hover_color "#0d271e"

style salary_danger is salary_button:
    background Solid("#583645")
    hover_background Solid("#774659")

style salary_danger_text is salary_button_text:
    color "#ffe5ea"
    hover_color "#ffffff"

style window:
    background Solid("#101e2ded")

style namebox:
    background Solid("#1e3547")

style say_dialogue:
    color "#e5edf5"

screen salary_main():
    add Solid("#0a1422")
    $ menu_art = salary_asset("images/gui/main-menu.webp")
    if menu_art:
        add menu_art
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
        spacing 24
        text "SALARY SURVIVOR" style "salary_title" size 94
        text "สิ้นเดือนสิ้นใจ" style "salary_heading" size 54
        null height 10
        text "เงินมีเท่านี้ แต่เดือนยังอีกยาว" style "salary_muted" size 32
        null height 28
        textbutton "เริ่มเกมใหม่" style "salary_primary" action Start() xsize 367
        textbutton "โหลดเกม" style "salary_button" action ShowMenu("load") xsize 367
        textbutton "ตั้งค่า" style "salary_button" action ShowMenu("preferences") xsize 367
        textbutton "ออกจากเกม" style "salary_button" action Quit(confirm=True) xsize 367

screen salary_difficulty():
    add Solid("#0a1422")
    frame:
        style "salary_panel"
        xsize 1120
        align (.5, .5)
        padding (46, 38)
        vbox:
            spacing 16
            text "เริ่มเดือนใหม่" style "salary_title"
            text "เลือกภาระที่ต้องรับมือในเดือนนี้" style "salary_muted"
            for level, profile in salary_content[1].items():
                $ starting = min(salary_content[0]["maximum_money"], salary_content[0]["starting_money"] + profile["starting_money_offset"])
                $ stress_desc = " · ความเครียดเริ่มต้น {}".format(profile["starting_stress"]) if profile["starting_stress"] else ""
                $ profile_desc = "{} · {}{}".format(profile["name"], salary_cash(starting), stress_desc)
                $ modifiers = profile["encounter_modifiers"]
                $ modifiers_label = "{:+d}".format(modifiers[0]) if modifiers[0] == modifiers[-1] else "{:+d} ถึง {:+d}".format(modifiers[0], modifiers[-1])
                $ adjustment = "เหตุการณ์ {} · วิกฤต {:+d}".format(modifiers_label, profile["crisis_modifier"])
                hbox:
                    spacing 22
                    textbutton profile_desc style ("salary_primary" if level == "normal" else "salary_button") action Return(level) xsize 650
                    text adjustment style "salary_muted" yalign .5
            textbutton "กลับเมนูหลัก" style "salary_button" action MainMenu(confirm=False)
