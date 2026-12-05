################################################################################
## Initialization
################################################################################

init offset = -1


################################################################################
## Styles
################################################################################

style default:
    properties gui.text_properties()
    language gui.language

style input:
    properties gui.text_properties("input", accent=True)
    adjust_spacing False

style hyperlink_text:
    properties gui.text_properties("hyperlink", accent=True)
    hover_underline True

style gui_text:
    properties gui.text_properties("interface")
    color "#e5edf5"


style button:
    properties gui.button_properties("button")

style button_text is gui_text:
    properties gui.text_properties("button")
    yalign 0.5


style label_text is gui_text:
    properties gui.text_properties("label", accent=True)

style prompt_text is gui_text:
    properties gui.text_properties("prompt")


style bar:
    ysize gui.bar_size
    left_bar Frame("gui/bar/left.png", gui.bar_borders, tile=gui.bar_tile)
    right_bar Frame("gui/bar/right.png", gui.bar_borders, tile=gui.bar_tile)

style vbar:
    xsize gui.bar_size
    top_bar Frame("gui/bar/top.png", gui.vbar_borders, tile=gui.bar_tile)
    bottom_bar Frame("gui/bar/bottom.png", gui.vbar_borders, tile=gui.bar_tile)

style scrollbar:
    ysize gui.scrollbar_size
    base_bar Frame("gui/scrollbar/horizontal_[prefix_]bar.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)
    thumb Frame("gui/scrollbar/horizontal_[prefix_]thumb.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)

style vscrollbar:
    xsize gui.scrollbar_size
    base_bar Frame("gui/scrollbar/vertical_[prefix_]bar.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)
    thumb Frame("gui/scrollbar/vertical_[prefix_]thumb.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)

style slider:
    ysize gui.slider_size
    base_bar Frame("gui/slider/horizontal_[prefix_]bar.png", gui.slider_borders, tile=gui.slider_tile)
    thumb "gui/slider/horizontal_[prefix_]thumb.png"

style vslider:
    xsize gui.slider_size
    base_bar Frame("gui/slider/vertical_[prefix_]bar.png", gui.vslider_borders, tile=gui.slider_tile)
    thumb "gui/slider/vertical_[prefix_]thumb.png"


style frame:
    padding gui.frame_borders.padding
    background Frame("gui/frame.png", gui.frame_borders, tile=gui.frame_tile)



################################################################################
## In-game screens
################################################################################


## Say screen ##################################################################
##
## The say screen is used to display dialogue to the player. It takes two
## parameters, who and what, which are the name of the speaking character and
## the text to be displayed, respectively. (The who parameter can be None if no
## name is given.)
##
## This screen must create a text displayable with id "what", as Ren'Py uses
## this to manage text display. It can also create displayables with id "who"
## and id "window" to apply style properties.
##
## https://www.renpy.org/doc/html/screen_special.html#say

screen say(who, what):
    if renpy.get_screen("salary_room"):
        use salary_ending_dialogue(who, what)
    else:
        window:
            id "window"

            if who is not None:

                window:
                    id "namebox"
                    style "namebox"
                    text who id "who"

            text what id "what"


        ## If there's a side image, display it above the text. Do not display on the
        ## phone variant - there's no room.
        if not renpy.variant("small"):
            add SideImage() xalign 0.0 yalign 1.0

## Make the namebox available for styling through the Character object.
init python:
    config.character_id_prefixes.append('namebox')

style window is default
style say_label is default
style say_dialogue is default
style say_thought is say_dialogue

style namebox is default
style namebox_label is say_label


style window:
    xalign 0.5
    xfill True
    yalign gui.textbox_yalign
    ysize gui.textbox_height

    background Image("gui/textbox.png", xalign=0.5, yalign=1.0)

style namebox:
    xpos gui.name_xpos
    xanchor gui.name_xalign
    xsize gui.namebox_width
    ypos gui.name_ypos
    ysize gui.namebox_height

    background Frame("gui/namebox.png", gui.namebox_borders, tile=gui.namebox_tile, xalign=gui.name_xalign)
    padding gui.namebox_borders.padding

style say_label:
    properties gui.text_properties("name", accent=True)
    xalign gui.name_xalign
    yalign 0.5

style say_dialogue:
    properties gui.text_properties("dialogue")

    xpos gui.dialogue_xpos
    xsize gui.dialogue_width
    ypos gui.dialogue_ypos

    adjust_spacing False

## Input screen ################################################################
##
## This screen is used to display renpy.input. The prompt parameter is used to
## pass a text prompt in.
##
## This screen must create an input displayable with id "input" to accept the
## various input parameters.
##
## https://www.renpy.org/doc/html/screen_special.html#input

screen input(prompt):
    style_prefix "input"

    window:

        vbox:
            xanchor gui.dialogue_text_xalign
            xpos gui.dialogue_xpos
            xsize gui.dialogue_width
            ypos gui.dialogue_ypos

            text prompt style "input_prompt"
            input id "input"

style input_prompt is default

style input_prompt:
    xalign gui.dialogue_text_xalign
    properties gui.text_properties("input_prompt")

style input:
    xalign gui.dialogue_text_xalign
    xmaximum gui.dialogue_width


## Choice screen ###############################################################
##
## This screen is used to display the in-game choices presented by the menu
## statement. The one parameter, items, is a list of objects, each with caption
## and action fields.
##
## https://www.renpy.org/doc/html/screen_special.html#choice

screen choice(items):
    style_prefix "choice"

    vbox:
        for i in items:
            textbutton i.caption action i.action


style choice_vbox is vbox

style choice_vbox:
    xalign 0.5
    ypos 405
    yanchor 0.5

    spacing gui.choice_spacing

style choice_button is salary_system_button:
    padding (18, 7)

style choice_button_text is salary_system_button_text:
    size 30


## Quick Menu screen ###########################################################
##
## The quick menu is displayed in-game to provide easy access to the out-of-game
## menus.

screen quick_menu():
    zorder 100
    if quick_menu and not renpy.get_screen("salary_room") and not renpy.get_screen("salary_summary"):
        textbutton "เมนู":
            style "salary_folder_action"
            align (.98, .98)
            action ShowMenu("preferences")

init python:
    config.overlay_screens.append("quick_menu")

default quick_menu = True


screen navigation():
    use salary_folder_rail(CurrentScreenName())


screen main_menu():
    tag menu
    use salary_main

screen game_menu(title, scroll=None, yinitial=0.0, spacing=0, subtitle=None):
    add Solid("#172d27")
    add "images/gui/main-menu.webp" fit "cover" xysize (1920, 1080)
    add Solid("#142b263e")
    use navigation

    frame:
        id "salary_folder_paper"
        background salary_folder_paper()
        xpos 510
        ypos 72
        xysize (1340, 936)
        padding (40, 30)
        vbox:
            xsize 1240
            spacing 12
            vbox:
                spacing 5
                text title style "salary_folder_title"
                if subtitle:
                    text subtitle style "salary_folder_note"
            use salary_folder_rule()
            if scroll in ("viewport", "vpgrid"):
                viewport:
                    id "salary_folder_content"
                    xysize (1235, 732)
                    yinitial yinitial
                    mousewheel True
                    draggable True
                    pagekeys True
                    scrollbars "vertical"
                    vscrollbar_xsize 9
                    vscrollbar_unscrollable "hide"
                    vscrollbar_base_bar Solid("#e5d8bd")
                    vscrollbar_thumb Solid("#779b85")
                    vbox:
                        spacing spacing
                        transclude
            else:
                transclude

    if main_menu:
        key "game_menu" action ShowMenu("main_menu")


screen about():
    tag menu
    use game_menu(_("เกี่ยวกับเกม"), scroll="viewport"):
        vbox:
            xsize 1140
            spacing 15
            text "[config.name!t]" style "salary_folder_heading"
            text ("เวอร์ชัน " + config.version) style "salary_folder_note"
            text "ใช้ภาพประกอบและตัวละครของ Salary Survivor · ฟอนต์ Itim" style "salary_folder_ink"
            if gui.about:
                text "[gui.about!t]" style "salary_folder_ink"
            use salary_folder_rule()
            text ("พัฒนาด้วย {a=https://www.renpy.org/}Ren’Py{/a} " + renpy.version_only) style "salary_folder_ink"
            text renpy.license style "salary_folder_note" substitute False


screen save():
    tag menu
    use game_menu(_("บันทึกรอบเล่น"), subtitle=_("เก็บเงินและความคืบหน้าของรอบนี้ไว้เล่นต่อ")):
        use salary_folder_slots(False)

screen load():
    tag menu
    use game_menu(_("โหลดรอบเล่น"), subtitle=_("เลือกช่องที่มีรอบบันทึกไว้เพื่อเล่นต่อ")):
        use salary_folder_slots(True)

screen preferences():
    tag menu
    on "hide" action [Stop("salary_menu_music_sample"), Stop("salary_menu_sound_sample")]
    on "replaced" action [Stop("salary_menu_music_sample"), Stop("salary_menu_sound_sample")]
    use game_menu(_("ตั้งค่าเกม"), scroll="viewport", spacing=20):
        use salary_folder_settings


screen history():
    tag menu
    predict False
    use game_menu(_("บทสนทนาที่ผ่านมา"), scroll="viewport", yinitial=1.0, spacing=13):
        for entry in _history_list:
            vbox:
                xsize 1140
                spacing 5
                if entry.who:
                    text entry.who style "salary_folder_heading" size 29 substitute False
                text renpy.filter_text_tags(entry.what, allow=gui.history_allow_tags) style "salary_folder_ink" substitute False
                use salary_folder_rule()
        if not _history_list:
            text "ยังไม่มีบทสนทนา" style "salary_folder_note"

define gui.history_allow_tags = { "alt", "noalt", "rt", "rb", "art" }

screen help():
    tag menu
    default controls = "keyboard"
    use game_menu(_("การควบคุม"), scroll="viewport", spacing=16):
        hbox:
            spacing 10
            textbutton "แป้นพิมพ์" style "salary_folder_action" selected controls == "keyboard" action SetScreenVariable("controls", "keyboard")
            textbutton "เมาส์" style "salary_folder_action" selected controls == "mouse" action SetScreenVariable("controls", "mouse")
            textbutton "สัมผัส" style "salary_folder_action" selected controls == "touch" action SetScreenVariable("controls", "touch")
            if GamepadExists():
                textbutton "จอย" style "salary_folder_action" selected controls == "gamepad" action SetScreenVariable("controls", "gamepad")
        use salary_folder_rule()
        $ bindings = {
            "keyboard": (("ปุ่มลูกศร", "ย้ายโฟกัสระหว่างปุ่ม"), ("Enter", "กดปุ่มที่โฟกัส"), ("Space", "อ่านบทสนทนาต่อ"), ("Esc", "เปิดเมนูหรือปิดหน้าต่าง"), ("Shift+A", "เปิดเมนูการเข้าถึง"), ("V", "สลับเสียงอ่านหน้าจอ")),
            "mouse": (("คลิกซ้าย", "กดปุ่มหรือเปิดรายละเอียดการ์ด"), ("คลิกขวา", "เปิดเมนูหรือปิดหน้าต่าง"), ("ล้อเมาส์", "เลื่อนรายการ")),
            "touch": (("แตะ", "กดปุ่มหรือเปิดรายละเอียดการ์ด"), ("ลาก", "เลื่อนรายการหรือโต๊ะการ์ด"), ("ปุ่มปิด", "กลับจากหน้ารายละเอียด")),
            "gamepad": (("D-pad", "ย้ายโฟกัสระหว่างปุ่ม"), ("A / กากบาท", "กดปุ่มหรืออ่านต่อ"), ("B / วงกลม", "เปิดเมนูหรือปิดหน้าต่าง")),
        }[controls]
        for key_name, meaning in bindings:
            hbox:
                spacing 14
                text key_name style "salary_folder_ink" xsize 310 color "#284c3f"
                text meaning style "salary_folder_note" xmaximum 800


screen confirm(message, yes_action, no_action, copy=None, confirm_style="salary_folder_danger"):
    modal True
    zorder 200
    add Solid("#13241dbd")
    $ title, detail, accept, cancel = copy if copy is not None else salary_confirmation_copy(message)
    $ file_data = salary_confirmation_slot(yes_action)
    frame:
        background salary_folder_paper()
        align (.5, .5)
        xsize 820
        padding (36, 28)
        vbox:
            spacing 15
            hbox:
                spacing 12
                add salary_icon("alert", 39, "#863c32") yalign .5
                text title style "salary_folder_heading" xmaximum 675 language "anywhere" yalign .5
            if detail:
                text detail style "salary_folder_ink" xmaximum 730 language "anywhere"
            if file_data:
                frame:
                    id "salary_folder_confirm_record"
                    background salary_card_corner(8, "#f0e5cf")
                    xfill True
                    padding (14, 10)
                    vbox:
                        $ snapshot = file_data.get("salary_run")
                        text (snapshot["title"] if snapshot else file_data.get("_save_name") or "รอบที่บันทึกไว้") style "salary_folder_ink"
                        if snapshot:
                            text ("สัปดาห์ {} · ฿{:,}".format(snapshot["week"], snapshot["money"])) style "salary_folder_note"
            use salary_folder_rule()
            hbox:
                spacing 13
                xalign 1.0
                textbutton cancel:
                    id "salary_folder_confirm_cancel"
                    style "salary_folder_action"
                    default_focus True
                    action no_action
                textbutton accept:
                    id "salary_folder_confirm_accept"
                    style confirm_style
                    action yes_action
    key "game_menu" action no_action


screen skip_indicator():

    zorder 100
    style_prefix "skip"

    frame:

        hbox:
            spacing 9

            text _("Skipping")

            text "▸" at delayed_blink(0.0, 1.0) style "skip_triangle"
            text "▸" at delayed_blink(0.2, 1.0) style "skip_triangle"
            text "▸" at delayed_blink(0.4, 1.0) style "skip_triangle"


## This transform is used to blink the arrows one after another.
transform delayed_blink(delay, cycle):
    alpha .5

    pause delay

    block:
        linear .2 alpha 1.0
        pause .2
        linear .2 alpha 0.5
        pause (cycle - .4)
        repeat


style skip_frame is empty
style skip_text is gui_text
style skip_triangle is skip_text

style skip_frame:
    ypos gui.skip_ypos
    background Frame("gui/skip.png", gui.skip_frame_borders, tile=gui.frame_tile)
    padding gui.skip_frame_borders.padding

style skip_text:
    size gui.notify_text_size

style skip_triangle:
    ## We have to use a font that has the BLACK RIGHT-POINTING SMALL TRIANGLE
    ## glyph in it.
    font "DejaVuSans.ttf"


## Notify screen ###############################################################
##
## The notify screen is used to show the player a message. (For example, when
## the game is quicksaved or a screenshot has been taken.)
##
## https://www.renpy.org/doc/html/screen_special.html#notify-screen

screen notify(message):
    zorder 100
    style_prefix "notify"

    frame at notify_appear:
        ypos (gui.notify_ypos if renpy.get_screen("salary_table") else 24)
        text "[message!tq]"

    timer 4 action Hide("notify")


transform notify_appear:
    on show:
        alpha 0.0
        xoffset 16
        easeout .18 alpha 1.0 xoffset 0
    on hide:
        easeout .18 alpha 0.0


style notify_frame is salary_panel:
    xpos (config.screen_width - 64)
    xanchor 1.0
    xsize 450
    padding (24, 17)

style notify_text is salary_body:
    size max(27, gui.notify_text_size)
    color "#fff8eb"
    xmaximum 402
    line_spacing 4
    language "anywhere"


## NVL screen ##################################################################
##
## This screen is used for NVL-mode dialogue and menus.
##
## https://www.renpy.org/doc/html/screen_special.html#nvl


screen nvl(dialogue, items=None):

    window:
        style "nvl_window"

        has vbox:
            spacing gui.nvl_spacing

        ## Displays dialogue in either a vpgrid or the vbox.
        if gui.nvl_height:

            vpgrid:
                cols 1
                yinitial 1.0

                use nvl_dialogue(dialogue)

        else:

            use nvl_dialogue(dialogue)

        ## Displays the menu, if given. The menu may be displayed incorrectly if
        ## config.narrator_menu is set to True.
        for i in items:

            textbutton i.caption:
                action i.action
                style "nvl_button"

    add SideImage() xalign 0.0 yalign 1.0


screen nvl_dialogue(dialogue):

    for d in dialogue:

        window:
            id d.window_id

            fixed:
                yfit gui.nvl_height is None

                if d.who is not None:

                    text d.who:
                        id d.who_id

                text d.what:
                    id d.what_id


## This controls the maximum number of NVL-mode entries that can be displayed at
## once.
define config.nvl_list_length = gui.nvl_list_length

style nvl_window is default
style nvl_entry is default

style nvl_label is say_label
style nvl_dialogue is say_dialogue

style nvl_button is button
style nvl_button_text is button_text

style nvl_window:
    xfill True
    yfill True

    background "gui/nvl.png"
    padding gui.nvl_borders.padding

style nvl_entry:
    xfill True
    ysize gui.nvl_height

style nvl_label:
    xpos gui.nvl_name_xpos
    xanchor gui.nvl_name_xalign
    ypos gui.nvl_name_ypos
    yanchor 0.0
    xsize gui.nvl_name_width
    min_width gui.nvl_name_width
    textalign gui.nvl_name_xalign

style nvl_dialogue:
    xpos gui.nvl_text_xpos
    xanchor gui.nvl_text_xalign
    ypos gui.nvl_text_ypos
    xsize gui.nvl_text_width
    min_width gui.nvl_text_width
    textalign gui.nvl_text_xalign
    layout ("subtitle" if gui.nvl_text_xalign else "tex")

style nvl_thought:
    xpos gui.nvl_thought_xpos
    xanchor gui.nvl_thought_xalign
    ypos gui.nvl_thought_ypos
    xsize gui.nvl_thought_width
    min_width gui.nvl_thought_width
    textalign gui.nvl_thought_xalign
    layout ("subtitle" if gui.nvl_text_xalign else "tex")

style nvl_button:
    properties gui.button_properties("nvl_button")
    xpos gui.nvl_button_xpos
    xanchor gui.nvl_button_xalign

style nvl_button_text:
    properties gui.text_properties("nvl_button")


## Bubble screen ###############################################################
##
## The bubble screen is used to display dialogue to the player when using speech
## bubbles. The bubble screen takes the same parameters as the say screen, must
## create a displayable with the id of "what", and can create displayables with
## the "namebox", "who", and "window" ids.
##
## https://www.renpy.org/doc/html/bubble.html#bubble-screen

screen bubble(who, what):
    style_prefix "bubble"

    window:
        id "window"

        if who is not None:

            window:
                id "namebox"
                style "bubble_namebox"

                text who:
                    id "who"

        text what:
            id "what"

        default ctc = None
        showif ctc:
            add ctc

style bubble_window is empty
style bubble_namebox is empty
style bubble_who is default
style bubble_what is default

style bubble_window:
    xpadding 30
    top_padding 5
    bottom_padding 5

style bubble_namebox:
    xalign 0.5

style bubble_who:
    xalign 0.5
    textalign 0.5
    color "#000"

style bubble_what:
    align (0.5, 0.5)
    text_align 0.5
    layout "subtitle"
    color "#000"

define bubble.frame = Frame("gui/bubble.png", 55, 55, 55, 95)
define bubble.thoughtframe = Frame("gui/thoughtbubble.png", 55, 55, 55, 55)

define bubble.properties = {
    "bottom_left" : {
        "window_background" : Transform(bubble.frame, xzoom=1, yzoom=1),
        "window_bottom_padding" : 27,
    },

    "bottom_right" : {
        "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=1),
        "window_bottom_padding" : 27,
    },

    "top_left" : {
        "window_background" : Transform(bubble.frame, xzoom=1, yzoom=-1),
        "window_top_padding" : 27,
    },

    "top_right" : {
        "window_background" : Transform(bubble.frame, xzoom=-1, yzoom=-1),
        "window_top_padding" : 27,
    },

    "thought" : {
        "window_background" : bubble.thoughtframe,
    }
}

define bubble.expand_area = {
    "bottom_left" : (0, 0, 0, 22),
    "bottom_right" : (0, 0, 0, 22),
    "top_left" : (0, 22, 0, 0),
    "top_right" : (0, 22, 0, 0),
    "thought" : (0, 0, 0, 0),
}



################################################################################
## Mobile Variants
################################################################################

style pref_vbox:
    variant "medium"
    xsize 675

style window:
    variant "small"
    background "gui/phone/textbox.png"

style nvl_window:
    variant "small"
    background "gui/phone/nvl.png"

style main_menu_frame:
    variant "small"
    background "gui/phone/overlay/main_menu.png"

style bar:
    variant "small"
    ysize gui.bar_size
    left_bar Frame("gui/phone/bar/left.png", gui.bar_borders, tile=gui.bar_tile)
    right_bar Frame("gui/phone/bar/right.png", gui.bar_borders, tile=gui.bar_tile)

style vbar:
    variant "small"
    xsize gui.bar_size
    top_bar Frame("gui/phone/bar/top.png", gui.vbar_borders, tile=gui.bar_tile)
    bottom_bar Frame("gui/phone/bar/bottom.png", gui.vbar_borders, tile=gui.bar_tile)

style scrollbar:
    variant "small"
    ysize gui.scrollbar_size
    base_bar Frame("gui/phone/scrollbar/horizontal_[prefix_]bar.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)
    thumb Frame("gui/phone/scrollbar/horizontal_[prefix_]thumb.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)

style vscrollbar:
    variant "small"
    xsize gui.scrollbar_size
    base_bar Frame("gui/phone/scrollbar/vertical_[prefix_]bar.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)
    thumb Frame("gui/phone/scrollbar/vertical_[prefix_]thumb.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)

style slider:
    variant "small"
    ysize gui.slider_size
    base_bar Frame("gui/phone/slider/horizontal_[prefix_]bar.png", gui.slider_borders, tile=gui.slider_tile)
    thumb "gui/phone/slider/horizontal_[prefix_]thumb.png"

style vslider:
    variant "small"
    xsize gui.slider_size
    base_bar Frame("gui/phone/slider/vertical_[prefix_]bar.png", gui.vslider_borders, tile=gui.slider_tile)
    thumb "gui/phone/slider/vertical_[prefix_]thumb.png"
