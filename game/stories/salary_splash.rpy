transform salary_splash_arrive(delay=0.0):
    alpha 0.0
    yoffset 18
    pause delay
    easeout .42 alpha 1.0 yoffset 0

transform salary_splash_hold:
    pause 1.86
    easeout .24 alpha 0.0

screen salary_splash():
    add Solid("#122938") at salary_bleed

    vbox:
        at salary_splash_hold
        align (.5, .48)
        spacing 26
        add "images/gui/salary-app-icon.png":
            xsize 206
            ysize 206
            xalign .5
            at salary_splash_arrive()
        add "images/gui/salary-wordmark.webp":
            xysize (520, 225)
            fit "contain"
            xalign .5
            at salary_splash_arrive(.14)

    timer 2.12 action Return()
    key "dismiss" action Return()
    key "game_menu" action Return()

label splashscreen:
    $ salary_cue("splash", "salary_ui")
    call screen salary_splash
    $ renpy.music.stop(channel="salary_ui", fadeout=.12)
    return
