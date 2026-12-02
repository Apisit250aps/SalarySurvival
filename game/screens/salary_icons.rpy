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
        alternate Notify(label)
        tooltip label
        alt label
        add salary_icon(icon, 32, "#241e27") align (.5, .5)

screen salary_icon_value(icon, value, hint, interactive=True):
    button:
        id ("salary_ui_" + icon)
        style "salary_icon_readout"
        action (Notify(hint) if interactive else None)
        tooltip (hint if interactive else None)
        alt hint
        hbox:
            spacing 7
            yalign .5
            add salary_icon(icon, 30, "#f5d99b") yalign .5
            text str(value) style "salary_scene_heading" size 30 yalign .5

screen salary_tooltip(screen_name):
    $ hint = GetTooltip(screen_name)
    $ anchor = GetFocusRect("tooltip")
    if hint and anchor:
        $ below = anchor[1] < config.screen_height / 2
        nearrect:
            focus "tooltip"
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
