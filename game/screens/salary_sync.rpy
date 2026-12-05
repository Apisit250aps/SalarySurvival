init python:
    def salary_submit_sync_code():
        field = renpy.get_displayable("sync_prompt", "input")
        return field.content.strip() or None

style salary_sync_input is salary_folder_ink:
    color "#244840"
    adjust_spacing False

screen salary_sync_panel(title):
    add Solid("#13241dd9") at salary_bleed
    frame:
        background salary_folder_paper()
        align (.5, .5)
        xsize (1100 if renpy.variant("small") else 920)
        padding (42, 34)
        vbox:
            xfill True
            spacing 16
            text title style "salary_folder_heading"
            use salary_folder_rule()
            transclude

screen sync_confirm():
    modal True
    layer config.interface_layer
    zorder 100
    use salary_sync_panel("ส่งเซฟไปอุปกรณ์อื่น"):
        text "เกมจะส่งเซฟล่าสุดไปที่ Ren’Py Sync เพื่อสร้างรหัสสำหรับใช้บนอีกอุปกรณ์" style "salary_folder_ink"
        hbox:
            xalign 1.0
            spacing 12
            textbutton "ยกเลิก":
                id "salary_sync_cancel"
                style "salary_folder_action"
                action Return(False)
            textbutton "ส่งเซฟ" style "salary_folder_primary" action Return(True)
    key "game_menu" action Return(False)

screen sync_prompt(prompt):
    modal True
    layer config.interface_layer
    zorder 100
    use salary_sync_panel("รับเซฟจากอุปกรณ์อื่น"):
        text prompt style "salary_folder_ink"
        frame:
            background salary_card_corner(8, "#e5eddb")
            xfill True
            padding (18, 12)
            input:
                id "input"
                alt "รหัสเซฟ"
                style "salary_sync_input"
        hbox:
            xalign 1.0
            spacing 12
            textbutton "ยกเลิก" style "salary_folder_action" action Return("")
            textbutton "รับเซฟ":
                id "salary_sync_submit"
                style "salary_folder_primary"
                action Function(salary_submit_sync_code, _update_screens=False)
    key "game_menu" action Return("")

screen sync_success(sync_id):
    modal True
    layer config.interface_layer
    zorder 100
    use salary_sync_panel("ส่งเซฟสำเร็จ"):
        text "นำรหัสนี้ไปกรอกในหน้า «รับเซฟจากอุปกรณ์อื่น» รหัสหมดอายุใน 1 ชั่วโมง" style "salary_folder_ink"
        frame:
            background salary_card_corner(8, "#e5eddb")
            xfill True
            padding (18, 12)
            text sync_id style "salary_folder_heading" color "#244840"
        textbutton "เสร็จสิ้น" style "salary_folder_primary" xalign 1.0 action Return(True)
    key "game_menu" action Return(False)

screen sync_error(message):
    modal True
    layer config.interface_layer
    zorder 100
    use salary_sync_panel("รับหรือส่งเซฟไม่สำเร็จ"):
        text renpy.translate_string(message) id "salary_sync_error_message" style "salary_folder_ink" substitute False
        textbutton "ตกลง" style "salary_folder_primary" xalign 1.0 action Return(True)
    key "game_menu" action Return(False)

screen sync_progress():
    # Ren’Py fetch yields through pause(0) while the transfer runs.
    layer config.interface_layer
    zorder 100
    use salary_sync_panel("กำลังโอนเซฟ…"):
        bar value FetchProgressValue() style "salary_folder_progress"
    key "game_menu" action NullAction()
