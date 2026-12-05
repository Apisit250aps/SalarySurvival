init python:
    def salary_folder_paper():
        return Frame("images/gui/folder/folder-paper.png", 48, 48)

    def salary_save_metadata(data):
        game = salary_game
        if game is None:
            return
        data["salary_run"] = {
            "week": game.run.current_week,
            "money": game.run.current_money,
            "difficulty": game.profile["name"],
            "title": game.display_name(game.battle.card_id) if game.battle else "เส้นทางถึงวันเงินเดือนออก",
        }

    config.save_json_callbacks.append(salary_save_metadata)

    def salary_confirmation_copy(message):
        return {
            layout.OVERWRITE_SAVE: ("บันทึกทับช่องนี้?", "รอบที่อยู่ในช่องนี้จะถูกแทนด้วยรอบที่กำลังเล่น", "บันทึกทับ", "เก็บรอบเดิม"),
            layout.DELETE_SAVE: ("ลบบันทึกนี้?", "ช่องนี้จะกลับมาว่างและจะโหลดรอบเดิมไม่ได้", "ลบบันทึก", "เก็บไว้"),
            layout.LOADING: ("โหลดรอบที่เลือก?", "ความคืบหน้าของรอบปัจจุบันที่ยังไม่ได้บันทึกจะหายไป", "โหลดรอบนี้", "เล่นต่อ"),
            layout.MAIN_MENU: ("กลับหน้าแรกหรือไม่?", "ความคืบหน้าหลังบันทึกครั้งล่าสุดจะหายไป", "กลับหน้าแรก", "เล่นต่อ"),
            layout.QUIT: ("ออกจากเกมหรือไม่?", "บันทึกรอบเล่นก่อนออก หากต้องการกลับมาเล่นต่อ", "ออกจากเกม", "อยู่ต่อ"),
            layout.CONTINUE: ("เล่นรอบเดิมต่อ?", "", "เล่นต่อ", "กลับ"),
            layout.END_REPLAY: ("จบการดูซ้ำ?", "", "จบการดูซ้ำ", "ดูต่อ"),
            layout.FAST_SKIP_SEEN: ("ข้ามบทสนทนาไปยังตัวเลือกถัดไป?", "", "ข้ามบท", "อ่านต่อ"),
            layout.FAST_SKIP_UNSEEN: ("ข้ามบทสนทนาที่ยังไม่ได้อ่าน?", "", "ข้ามบท", "อ่านต่อ"),
            layout.SLOW_SKIP: ("เริ่มข้ามบทสนทนา?", "", "ข้ามบท", "อ่านต่อ"),
        }.get(message, (_(message), "", "ยืนยัน", "ยกเลิก"))

    def salary_confirmation_slot(actions):
        for operation in actions if isinstance(actions, (list, tuple)) else (actions,):
            if isinstance(operation, (FileSave, FileLoad, FileDelete)):
                return FileJson(operation.name, page=operation.page, slot=operation.slot)
        return None

style salary_folder_ink is salary_card_ink:
    size 30

style salary_folder_note is salary_card_note:
    size 25

style salary_folder_title is salary_card_title:
    size 58

style salary_folder_heading is salary_card_title:
    size 36

style salary_folder_meta is salary_card_note:
    size 23

style salary_folder_nav is salary_button:
    background None
    hover_background salary_card_corner(8, "#426658")
    selected_idle_background salary_card_corner(8, "#dfe9ca")
    selected_hover_background salary_card_corner(8, "#e9efd8")
    insensitive_background None
    left_padding 14
    yminimum 48

style salary_folder_nav_text is salary_body:
    color "#fff6e9"
    hover_color "#fff6e9"
    selected_color "#263f36"
    insensitive_color "#c4caba"
    size 28

style salary_folder_action is salary_system_button:
    background salary_button_surface("#fff8e9")
    hover_background salary_button_surface("#eedebd")
    selected_idle_background salary_button_surface("#b8dcc2")
    selected_hover_background salary_button_surface("#d1edd6")
    insensitive_background salary_button_surface("#e8dfcc")

style salary_folder_action_text is salary_system_button_text:
    size 26

style salary_folder_primary is salary_folder_action:
    background salary_button_surface("#244840")
    hover_background salary_button_surface("#346052")

style salary_folder_primary_text is salary_folder_action_text:
    color "#fff6e9"
    hover_color "#fff6e9"

style salary_folder_danger is salary_folder_action:
    background salary_button_surface("#943f37")
    hover_background salary_button_surface("#a94d42")

style salary_folder_danger_text is salary_folder_primary_text

style salary_folder_slot is button:
    background salary_card_stock(compact=True)
    hover_background salary_card_stock("#f0dcb8", compact=True)
    insensitive_background salary_card_stock("#ded4c1", compact=True)
    padding (12, 12)
    activate_sound SALARY_UI_CLICK

style salary_folder_progress is bar:
    ysize 32
    xfill True
    bar_resizing False
    left_bar salary_button_surface("#84b193")
    right_bar salary_button_surface("#d8c4a0")

style salary_folder_slider is salary_folder_progress:
    # The 32 px thumb overlaps the seam without clipping at either end.
    left_gutter 16
    right_gutter 16
    thumb_offset 16
    thumb Transform("gui/salary-button.png", xysize=(32, 32), fit="fill", matrixcolor=TintMatrix("#ffd19f"))
    hover_thumb Transform("gui/salary-button.png", xysize=(32, 32), fit="fill", matrixcolor=TintMatrix("#ffe8bc"))

screen salary_folder_rule():
    frame:
        background Frame("images/gui/folder/folder-rule.png", 0, 0, tile=True)
        xfill True
        ysize 5
        padding (0, 0)

screen salary_folder_nav_row(label, glyph, target, active):
    button:
        id ("salary_folder_nav_" + target)
        style "salary_folder_nav"
        xfill True
        action ShowMenu(target)
        selected target == active
        hbox:
            spacing 11
            yalign .5
            add salary_icon(glyph, 26, "#d3e6c3" if target != active else "#29493d") yalign .5
            text label style "salary_folder_nav_text" color ("#263f36" if target == active else "#fff6e9") yalign .5

screen salary_folder_rail(active):
    side "c b":
        xpos 108
        yalign .5
        xysize (362, 894)
        spacing 12

        viewport:
            mousewheel "change"
            draggable True
            scrollbars "vertical"
            vscrollbar_xsize 8
            vscrollbar_unscrollable "hide"
            vscrollbar_base_bar Solid("#ffffff28")
            vscrollbar_thumb Solid("#a4d3ae")

            vbox:
                xfill True
                spacing 9
                add "images/gui/salary-wordmark.webp" xysize (261, 112) fit "contain"
                if not main_menu and salary_game is not None:
                    text "เงินคงเหลือในรอบนี้" style "salary_label"
                    text ("฿{:,}".format(salary_game.run.current_money)) style "salary_title" size 69
                    hbox:
                        spacing 6
                        for week in range(salary_game.config["total_weeks"]):
                            add salary_card_corner(4, "#a4d3ae" if week < salary_game.run.current_week else "#567167", size=(51, 8))
                    text ("สัปดาห์ {} / {}".format(salary_game.run.current_week, salary_game.config["total_weeks"])) style "salary_body" size 26
                null height 10
                if not main_menu and not _in_replay:
                    use salary_folder_nav_row("บันทึกเกม", "save", "save", active)
                if not _in_replay:
                    use salary_folder_nav_row("โหลดเกม", "deck", "load", active)
                use salary_folder_nav_row("ตั้งค่า", "settings", "preferences", active)
                if not main_menu and salary_game is not None:
                    use salary_folder_nav_row("ประวัติการเล่น", "history", "salary_run_history", active)
                if not main_menu:
                    use salary_folder_nav_row("บทสนทนาที่ผ่านมา", "history", "history", active)
                use salary_folder_nav_row("การควบคุม", "help", "help", active)
                use salary_folder_nav_row("เกี่ยวกับเกม", "help", "about", active)

        vbox:
            xfill True
            spacing 8
            if _in_replay:
                textbutton "จบการดูซ้ำ" style "salary_folder_action" action EndReplay(confirm=True)
            elif not main_menu:
                textbutton "กลับเมนูหลัก" style "salary_folder_action" action MainMenu()
            textbutton ("กลับหน้าแรก" if main_menu else "กลับไปเล่น"):
                id "salary_folder_close"
                style "salary_folder_primary"
                action Return()

screen salary_folder_slots(loading):
    default page_name_value = FilePageNameInputValue(pattern=_("หน้า {}"), auto=_("บันทึกอัตโนมัติ"), quick=_("บันทึกด่วน"))
    $ cols = 2 if renpy.variant("small") else 3
    $ tile_width = 568 if cols == 2 else 360
    $ page_kind = FilePageName(auto="auto", quick="quick")
    $ auto_page = page_kind == "auto"
    vbox:
        spacing 13
        hbox:
            spacing 10
            button:
                style "salary_folder_action"
                key_events True
                action page_name_value.Toggle()
                input:
                    style "salary_folder_action_text"
                    value page_name_value
            if config.has_autosave:
                textbutton "อัตโนมัติ" style "salary_folder_action" action FilePage("auto")
            if config.has_quicksave:
                textbutton "ด่วน" style "salary_folder_action" action FilePage("quick")
            if page_kind == "quick":
                textbutton ("โหลดด่วนล่าสุด" if loading else "บันทึกด่วนตอนนี้"):
                    id "salary_folder_quick_action"
                    style "salary_folder_primary"
                    action (QuickLoad() if loading else QuickSave("บันทึกด่วนแล้ว"))
        viewport:
            xysize (1212, 597)
            draggable True
            mousewheel True
            scrollbars "vertical"
            vscrollbar_xsize 9
            vscrollbar_unscrollable "hide"
            vscrollbar_base_bar Solid("#e5d8bd")
            vscrollbar_thumb Solid("#779b85")
            vbox:
                spacing 12
                for first in range(1, 7, cols):
                    hbox:
                        spacing 13
                        for slot index slot in range(first, first + cols):
                            use salary_folder_slot(loading, auto_page, slot, tile_width)
        use salary_folder_rule()
        hbox:
            spacing 8
            ysize 59
            textbutton "‹" style "salary_folder_action" alt "หน้าก่อน" action FilePagePrevious()
            key "save_page_prev" action FilePagePrevious()
            # Slide the 9 numbers with the open page; FilePageNext has no upper limit.
            $ first_page = max(1, int(page_kind) - 4) if page_kind.isdigit() else 1
            for page in range(first_page, first_page + 9):
                textbutton str(page) style "salary_folder_action" action FilePage(page)
            textbutton "›" style "salary_folder_action" alt "หน้าถัดไป" action FilePageNext()
            key "save_page_next" action FilePageNext()
            if config.has_sync:
                textbutton ("รับเซฟจากอุปกรณ์อื่น" if loading else "แชร์เซฟไปอุปกรณ์อื่น"):
                    style "salary_folder_action"
                    action (DownloadSync() if loading else UploadSync())
        if auto_page and not loading:
            text "เลือกหน้าหมายเลขเพื่อบันทึกรอบด้วยตนเอง" style "salary_folder_meta"

screen salary_folder_slot(loading, auto_page, slot, width):
    $ populated = FileLoadable(slot)
    $ snapshot = FileJson(slot, "salary_run")
    $ title = snapshot["title"] if snapshot else (FileSaveName(slot) or "รอบที่บันทึกไว้")
    $ action_label = "โหลดรอบนี้" if loading else "บันทึกทับ" if populated else "บันทึกที่นี่"
    $ thumbnail_width = width - 24
    $ thumbnail_height = thumbnail_width * 9 // 16
    button:
        id ("salary_folder_slot_" + str(slot))
        style "salary_folder_slot"
        xysize (width, thumbnail_height + 174 + round(140 * (salary_card_scale() - 1)))
        action FileAction(slot)
        alt "{} · ช่อง {} · {}".format(action_label, slot, title if populated else "ช่องว่าง")
        if populated:
            key "save_delete" action FileDelete(slot)
        vbox:
            xsize (width - 24)
            spacing 4
            fixed:
                xysize (thumbnail_width, thumbnail_height)
                if populated:
                    add salary_card_window(FileScreenshot(slot), thumbnail_width, thumbnail_height, 6, fit="cover")
                else:
                    add salary_card_corner(8, "#efe4cb", size=(thumbnail_width, thumbnail_height))
                    add salary_icon("save", 43, "#876f53") align (.5, .5)
                frame:
                    background salary_card_corner(6, "#ffd19f")
                    padding (8, 3)
                    xpos 6
                    ypos 6
                    text "ช่อง {}".format(slot) style "salary_folder_meta" size 20
            if populated:
                text salary_card_text(title) style "salary_folder_ink" size 27 xmaximum (width - 24) min_width (width - 24)
                text ("สัปดาห์ {} {}".format(snapshot["week"], snapshot["difficulty"]) if snapshot else "เซฟจากเวอร์ชันก่อน") style "salary_folder_meta" size 21
                hbox:
                    xfill True
                    box_wrap True
                    spacing 10
                    if snapshot:
                        text ("฿{:,}".format(snapshot["money"])) style "salary_folder_ink" color "#244840" size 23
                    text FileTime(slot, format="%d/%m/%Y %H:%M", empty="") style "salary_folder_meta" size 20
            else:
                text "ช่องว่าง" style "salary_folder_ink" size 26
                text "ยังไม่เคยบันทึก" style "salary_folder_meta"
            if loading and not populated:
                text "ยังโหลดไม่ได้" style "salary_folder_meta"
            elif auto_page and not loading:
                text "เกมบันทึกอัตโนมัติ" style "salary_folder_meta"
            else:
                text action_label style "salary_folder_ink" size 23 color "#244840"

screen salary_folder_audio_level(label, name, mixer, channel, sample):
    vbox:
        xsize 548
        spacing 6
        hbox:
            spacing 14
            text label style "salary_folder_ink" yalign .5
            text ("{}%".format(round(preferences.get_mixer(mixer) * 100))) style "salary_folder_note" yalign .5
            textbutton "ฟังตัวอย่าง" style "salary_folder_action" action Play(channel, sample, loop=False)
        bar value Preference(name) style "salary_folder_slider" xsize 525

screen salary_folder_settings():
    hbox:
        spacing 40
        vbox:
            xsize 548
            spacing 14
            text "เสียง" style "salary_folder_heading"
            use salary_folder_rule()
            if config.has_music:
                use salary_folder_audio_level("เพลงประกอบ", "music volume", "music", "salary_menu_music_sample", "<to 3.5>audio/music/main-menu.ogg")
            if config.has_sound:
                use salary_folder_audio_level("เสียงเอฟเฟกต์", "sound volume", "sfx", "salary_menu_sound_sample", "audio/sfx/draw.ogg")
            textbutton "ปิดเสียงทั้งหมด" id "salary_folder_mute" style "salary_folder_action" action Preference("all mute", "toggle")
        vbox:
            xsize 548
            spacing 12
            text "ภาพและบทสนทนา" style "salary_folder_heading"
            use salary_folder_rule()
            if renpy.variant("pc") or renpy.variant("web"):
                hbox:
                    spacing 10
                    textbutton "โหมดหน้าต่าง" style "salary_folder_action" action Preference("display", "any window")
                    textbutton "เต็มจอ" style "salary_folder_action" action Preference("display", "fullscreen")
            textbutton "ภาพเคลื่อนไหวตอนเปลี่ยนหน้า":
                id "salary_folder_transitions"
                style "salary_folder_action"
                selected (preferences.transitions != 0)
                action Preference("transitions", "none" if preferences.transitions else "all")
            text "ความเร็วการแสดงข้อความ" style "salary_folder_ink"
            bar value Preference("text speed") style "salary_folder_slider" xsize 525
            textbutton "เลื่อนบทสนทนาอัตโนมัติ" id "salary_folder_auto_read" style "salary_folder_action" action Preference("auto-forward", "toggle")
            text "เวลารอก่อนเลื่อนไปข้อความถัดไป" style "salary_folder_ink"
            bar value Preference("auto-forward time") style "salary_folder_slider" xsize 525
            textbutton "ข้ามบทที่ยังไม่เคยอ่าน" style "salary_folder_action" action Preference("skip", "toggle")
            textbutton "ข้ามต่อหลังเลือกคำตอบ" style "salary_folder_action" action Preference("after choices", "toggle")
    use salary_folder_rule()
    textbutton "คืนค่าเสียง ภาพ และบทสนทนา":
        id "salary_folder_reset_settings"
        style "salary_folder_action"
        action [
            Preference("all mute", "disable"),
            Preference("music volume", config.default_music_volume),
            Preference("sound volume", config.default_sfx_volume),
            Preference("text speed", 0),
            Preference("auto-forward", "disable"),
            Preference("auto-forward time", 15),
            Preference("transitions", "all"),
            Preference("skip", "seen"),
            Preference("after choices", "stop"),
        ]

screen salary_run_history():
    tag menu
    predict False
    use game_menu(_("ประวัติการเล่น"), scroll="viewport", spacing=12):
        if salary_game:
            use salary_run_history_entries(salary_game)

screen salary_run_history_entries(g):
    for event in reversed(g.run.events):
        frame:
            background salary_card_corner(8, "#f0e5cf")
            padding (14, 10)
            xfill True
            hbox:
                spacing 12
                add salary_icon("wallet" if "balance" in event.payload else "history", 25, "#557a65") yalign .5
                text salary_event_line(g, event) style "salary_folder_ink" size 25 xmaximum 1080 language "anywhere"

style salary_folder_dialogue is empty:
    background salary_folder_paper()
    xpos 1840
    xanchor 1.0
    ypos 1010
    yanchor 1.0
    xsize 1000
    padding (36, 26)

screen salary_ending_dialogue(who, what):
    key "K_SPACE" action QueueEvent("dismiss_unfocused")
    frame:
        id "salary_ending_paper"
        style "salary_folder_dialogue"
        vbox:
            xfill True
            spacing 10
            if who is not None:
                text who id "who":
                    style "salary_folder_heading"
                    color "#315747"
                    size 30
                    xpos 0
                    ypos 0
            text what id "what":
                style "salary_folder_ink"
                size 39
                color "#292923"
                pos (0, 0)
                anchor (0, 0)
                xsize 928
            use salary_folder_rule()
            hbox:
                spacing 10
                xalign 1.0
                textbutton "เมนู" style "salary_folder_action" action ShowMenu("preferences")
                textbutton "อ่านต่อ" id "salary_ending_continue" style "salary_folder_primary" action QueueEvent("dismiss_unfocused")
