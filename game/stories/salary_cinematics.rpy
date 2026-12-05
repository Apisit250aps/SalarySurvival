define worker = Character("มนุษย์เงินเดือน", color="#315747")
define bank = Character("แจ้งเตือนธนาคาร", color="#794a23")

screen salary_room(clock, balance, mood, calendar=False):
    $ room_art = salary_asset("images/backgrounds/rental-room.webp")
    $ person = salary_asset("images/characters/worker/{}.webp".format(mood))
    zorder -5
    if room_art:
        use salary_backdrop(room_art)
    else:
        add Solid("#1b3243") at salary_bleed
        add Solid("#304e58") xpos 1090 ypos 90 xysize (600, 540)
        add Solid("#d5b180") xpos 1110 ypos 110 xysize (560, 490)
        add Solid("#f4d5a0") xpos 1135 ypos 135 xysize (510, 440)
        add Solid("#527278") xpos 1378 ypos 110 xysize (20, 490)
        add Solid("#243747") ypos 690 ysize 390
        add Solid("#3c5963") xpos 0 ypos 620 xysize (790, 40)
    if mood == "tired":
        add Solid("#182840a6") at salary_bleed
    if person:
        add person fit "contain" xysize (750, 960) xpos 70 ypos 25
    else:
        frame:
            background Solid("#243e54")
            align (.17, .46)
            xysize (470, 510)
            fixed:
                add Solid("#bf8268") xpos 126 ypos 54 xysize (168, 166)
                add Solid("#252d3b") xpos 112 ypos 35 xysize (194, 64)
                add Solid("#618e92") xpos 86 ypos 236 xysize (249, 214)
                $ eye_height = 20 if mood == "shocked" else 7
                add Solid("#252d3b") xpos 160 ypos 122 xysize (20, eye_height)
                add Solid("#252d3b") xpos 234 ypos 122 xysize (20, eye_height)
                if mood == "happy":
                    add Solid("#754c49") xpos 184 ypos 166 xysize (48, 10)
                elif mood == "shocked":
                    add Solid("#754c49") xpos 194 ypos 164 xysize (26, 23)
                else:
                    add Solid("#754c49") xpos 188 ypos 174 xysize (38, 6)
                $ phone_top = 130 if mood == "tired" else 252
                add Solid("#1a2536") xpos 276 ypos phone_top xysize (69, 112)
                add Solid("#536b7a") xpos 283 ypos (phone_top + 9) xysize (55, 78)
                add Solid("#bf8268") xpos 258 ypos (phone_top + 66) xysize (50, 30)
                text ("ดีใจ" if mood == "happy" else ("ตกใจ" if mood == "shocked" else "หมดแรง")) style "salary_label" xalign .5 ypos 456
    frame:
        background salary_folder_paper()
        xpos 1310
        ypos 166
        xysize (468, 252)
        padding (32, 24)
        vbox:
            spacing 8
            text (clock + " บัญชีเงินเดือน") style "salary_folder_note"
            use salary_folder_rule()
            text "ยอดคงเหลือ" style "salary_folder_meta"
            text balance style "salary_folder_title"
    if calendar:
        frame:
            background Solid("#e6c382")
            xpos 1205
            ypos 614
            xysize (495, 105)
            padding (26, 17)
            vbox:
                text "ปฏิทินเงินเดือน" style "salary_body" size 21 color "#402e27"
                text "อีก 4 สัปดาห์" style "salary_heading" color "#332534"

define SALARY_PAYDAY_STATEMENT = (
    ("เงินเดือนเข้า", 25000),
    ("ค่าเช่าห้อง", -6500),
    ("ค่าผ่อนรถ", -7000),
    ("บัตรเครดิต", -4500),
    ("ค่าน้ำ ค่าไฟ อินเทอร์เน็ต", -1500),
    ("PayLater", -2500),
)

init python:
    def salary_payday_statement(opening_budget):
        before_debt = sum(amount for _, amount in SALARY_PAYDAY_STATEMENT[:-1])
        debt_label, usual_debt = SALARY_PAYDAY_STATEMENT[-1]
        if opening_budget < before_debt:
            return SALARY_PAYDAY_STATEMENT[:-1] + ((debt_label, opening_budget - before_debt),)

        # Keep the final entry a debit if a custom budget exceeds the usual balance before debt.
        salary_label, usual_salary = SALARY_PAYDAY_STATEMENT[0]
        salary = usual_salary + opening_budget - (before_debt + usual_debt)
        return ((salary_label, salary),) + SALARY_PAYDAY_STATEMENT[1:]

transform salary_transaction_enter:
    alpha 0.0
    yoffset -16
    easeout .26 alpha 1.0 yoffset 0

screen salary_phone():
    on "show" action Function(salary_start_payday_audio)
    default step = 0
    $ statement = salary_payday_statement(salary_game.run.current_money)
    $ last_step = len(statement) - 1
    $ balance = sum(amount for _, amount in statement[:step+1])
    $ room_art = salary_asset("images/backgrounds/rental-room.webp")

    add Solid("#122031") at salary_bleed
    if room_art:
        use salary_backdrop(room_art)
        add Solid("#0b192a80") at salary_bleed
    frame:
        background Frame(Transform("gui/salary-phone-shell.png", xysize=(132, 132)), 62, 62)
        xysize (450, 975)
        align (.5, .5)
        padding (28, 40)
        fixed:
            xysize (394, 895)
            add Solid("#06090d") xalign .5 ypos 7 xysize (96, 12)
            vbox:
                xfill True
                ypos 44
                spacing 8
                text ("08:30" if step < last_step else "08:31") style "salary_body" size 20 color "#9ca9b5"
                text "บัญชีเงินเดือน" style "salary_heading" size 38
                null height 18
                text "ยอดคงเหลือ" style "salary_muted"
                text ("฿{:,}".format(balance)) id "salary_ui_payday_balance" style "salary_title" size 69
                null height 10
                for index, (name, amount) in enumerate(statement):
                    if index <= step:
                        frame:
                            background salary_card_corner(8, "#27383c" if index == step else "#1c242e")
                            xfill True
                            ysize 58
                            padding (12, 8)
                            at salary_transaction_enter
                            fixed:
                                text name style "salary_body" size 23 yalign .5
                                text ("{:+,}".format(amount)) id ("salary_ui_payday_amount_{}".format(index)) style "salary_body" size 23 xalign 1.0 yalign .5 color ("#a2e8bd" if amount > 0 else "#ffb4a5")
                if step == last_step:
                    frame:
                        id "salary_ui_payday_budget"
                        background salary_card_corner(8, "#253932")
                        xfill True
                        padding (12, 8)
                        text ("งบเริ่มเล่น  {}".format(salary_cash(balance))) style "salary_body" size 27 color "#a4e8c0"
            if step < last_step:
                textbutton "ข้ามไปยอดคงเหลือ":
                    style "salary_button"
                    xsize 290
                    xalign .5
                    ypos 801
                    action [SetScreenVariable("step", last_step), Function(renpy.music.stop, channel="salary_notification", fadeout=0)]
            else:
                textbutton "ออกไปเริ่มวัน":
                    id "salary_ui_payday_leave"
                    style "salary_primary"
                    xsize 290
                    xalign .5
                    ypos 801
                    action [Function(renpy.music.stop, channel="salary_notification", fadeout=0), Return()]
            add Solid("#59616c") xalign .5 ypos 870 xysize (115, 4)
    if step < last_step:
        timer 1.35 repeat True action [SetScreenVariable("step", step + 1), Function(salary_cue, "debit", "salary_notification")]

screen salary_new_month(g):
    on "show" action Function(salary_start_first_week_audio)
    $ art = salary_asset("images/backgrounds/bangkok-morning.webp")
    $ budget = salary_cash(g.run.current_money)
    add Solid("#203940") at salary_bleed
    if art:
        use salary_backdrop(art)
    add Solid("#0a141a44") at salary_bleed
    frame:
        xpos 1810
        xanchor 1.0
        ypos 982
        yanchor 1.0
        xsize 980
        background salary_folder_paper()
        padding (36, 31)
        vbox:
            spacing 12
            text "กรุงเทพฯ เช้าวันแรกของเดือน" style "salary_folder_heading" size 44
            text "กลิ่นข้าวแกงลอยมาจากปากซอย วินมอเตอร์ไซค์เริ่มเรียกคนไปขึ้นรถไฟฟ้า ส่วนคุณกำลังคิดว่ามื้อเที่ยงวันนี้จะกินอะไรดี" style "salary_folder_ink"
            use salary_folder_rule()
            text ("งบเริ่มเล่น  {}        อีก 4 สัปดาห์ถึงเงินเดือนออก".format(budget)) style "salary_folder_ink" color "#315747"
            textbutton "เริ่มวันแรก" style "salary_folder_primary" xalign 1.0 action Return()

label salary_opening:
    $ salary_cue("credit", "salary_notification")
    call screen salary_phone
    $ salary_room_ambient()
    call screen salary_new_month(salary_game)
    $ renpy.music.stop(channel="salary_ambient", fadeout=.3)
    $ salary_music("week-01")
    return

label salary_ending:
    if salary_game.run.is_victory:
        $ salary_music("victory", loop=False)
        $ payday_balance = "฿{:,}".format(salary_game.run.current_money + 25000)
        $ after_rent = "฿{:,}".format(salary_game.run.current_money + 18500)
        show screen salary_room("08:30", payday_balance, "happy")
        $ salary_cue("credit", "salary_notification")
        bank "เงินเดือนเข้า +25,000 บาท"
        worker "รอดแล้ว! เดือนนี้เราเก่งกว่าที่คิดนะ"
        $ salary_cue("debit", "salary_notification")
        show screen salary_room("08:31", after_rent, "shocked")
        bank "ค่าเช่าห้อง −6,500 บาท"
        worker "เดี๋ยว ขอให้ดีใจครบหนึ่งนาทีก่อนได้ไหม"
        centered "{size=52}ยินดีด้วย คุณปลดล็อกเดือนถัดไปแล้ว{/size}"
    else:
        $ salary_music("game-over", loop=False)
        $ remaining = "฿{:,}".format(salary_game.run.current_money)
        show screen salary_room("22:47", remaining, "tired")
        "คุณเปิดรายชื่อผู้ติดต่อ เลื่อนลงไปแล้วเลื่อนกลับมาที่ชื่อเดิม"
        worker "แม่... เดือนนี้ขอยืมก่อนนะ"
        "ปลายสายเงียบไปครู่หนึ่ง ก่อนถามว่ากินข้าวหรือยัง"
    hide screen salary_room
    return
