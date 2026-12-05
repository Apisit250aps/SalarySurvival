init -1 python:
    def salary_icon(icon, size, color):
        return Transform(
            "gui/icons/{}.png".format(icon),
            xysize=(size, size),
            matrixcolor=TintMatrix(color),
        )

style salary_icon_control is salary_button:
    padding (12, 9)
    xminimum 60
    yminimum 56

style salary_icon_readout is salary_icon_control:
    activate_sound None
    background None
    hover_background salary_card_corner(8, "#2c4658")
    padding (9, 3)
    xminimum 52
    yminimum 42

screen salary_icon_button(icon, label, operation):
    button:
        id ("salary_ui_" + icon)
        style "salary_icon_control"
        action operation
        alternate (Notify(label) if operation is not None else None)
        tooltip (label if operation is not None else None)
        alt label
        add salary_icon(icon, 32, "#241e27") align (.5, .5)

screen salary_icon_value(icon, value, hint, interactive=True, operation=None):
    button:
        id ("salary_ui_" + icon)
        style "salary_icon_readout"
        action ((operation or Notify(hint)) if interactive else None)
        tooltip (hint if interactive else None)
        alt hint
        hbox:
            spacing 7
            yalign .5
            add salary_icon(icon, 30, "#f5d99b") yalign .5
            text str(value) style "salary_scene_heading" size 27 yalign .5

screen salary_tooltip(screen_name):
    $ hint = GetTooltip(screen_name)
    $ anchor = GetFocusRect("tooltip")
    if hint and anchor:
        $ below = anchor[1] < config.screen_height / 2
        nearrect:
            # Focus rects are in canvas coordinates; screens sit in a centered frame offset by the bleed.
            rect (anchor[0] - salary_bleed_x, anchor[1] - salary_bleed_y, anchor[2], anchor[3])
            preferred_side ("bottom" if below else "top")
            invert_offsets True
            frame:
                style "salary_panel"
                xfill False
                xmaximum 570
                padding (18, 10)
                xalign .5
                yoffset (8 if below else -8)
                text hint style "salary_scene_body" size 22 xmaximum 528 language "anywhere"

screen salary_labeled_button(icon, label, operation, widget_id=None, tone="salary_button", badge=None, enabled=True, width=None, sound=SALARY_UI_CLICK, touch_target=False, content_xalign=.5):
    button:
        id widget_id
        style tone
        action operation
        sensitive (enabled and operation is not None)
        xsize width
        yminimum (96 if touch_target and renpy.variant("small") else 56)
        activate_sound sound
        alt (label + (" · " + badge if badge else ""))
        hbox:
            spacing 6
            align (content_xalign, .5)
            add salary_icon(icon, 23, "#29493d") yalign .5
            text label style (tone + "_text") size (27 if touch_target and renpy.variant("small") else 22) yalign .5
            if badge:
                frame:
                    background salary_card_corner(6, "#fff8e8")
                    padding (6, 2)
                    yalign .5
                    text badge style "salary_card_title" size (24 if touch_target and renpy.variant("small") else 18)
