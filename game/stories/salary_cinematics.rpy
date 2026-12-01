define worker = Character("มนุษย์เงินเดือน", color="#99edbf")
define bank = Character("แจ้งเตือนธนาคาร", color="#f9d38d")

screen salary_room(clock, balance, mood, calendar=False):
    $ room_art = salary_asset("images/backgrounds/rental-room.webp")
    $ person = salary_asset("images/characters/worker/{}.webp".format(mood))
    zorder -5
    if room_art:
        add room_art fit "cover" xysize (1920, 1080)
    else:
        add Solid("#1b3243")
        add Solid("#304e58") xpos 1090 ypos 90 xysize (600, 540)
        add Solid("#d5b180") xpos 1110 ypos 110 xysize (560, 490)
        add Solid("#f4d5a0") xpos 1135 ypos 135 xysize (510, 440)
        add Solid("#527278") xpos 1378 ypos 110 xysize (20, 490)
        add Solid("#243747") ypos 690 ysize 390
        add Solid("#3c5963") xpos 0 ypos 620 xysize (790, 40)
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
        background Solid("#132435")
        xpos 1205
        ypos 210
        xysize (495, 400)
        padding (40, 35)
        vbox:
            spacing 20
            text clock style "salary_label"
            text "ยอดคงเหลือ" style "salary_muted"
            text balance style "salary_title" size 71
            text "บัญชีเงินเดือน" style "salary_label"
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

label salary_opening:
    $ salary_room_ambient()
    show screen salary_room("08:30", "฿25,000", "happy")
    $ salary_cue("credit", "salary_notification")
    bank "เงินเดือนเข้า +25,000 บาท"
    worker "เดือนนี้แหละ จะเริ่มเก็บเงินจริงจังสักที"
    show screen salary_room("08:30", "฿18,500", "happy")
    $ salary_cue("debit", "salary_notification")
    bank "ค่าเช่าห้อง −6,500 บาท"
    show screen salary_room("08:30", "฿11,500", "shocked")
    $ salary_cue("debit", "salary_notification")
    bank "ค่าผ่อนรถ −7,000 บาท"
    show screen salary_room("08:30", "฿7,000", "shocked")
    $ salary_cue("debit", "salary_notification")
    bank "บัตรเครดิต −4,500 บาท"
    show screen salary_room("08:30", "฿5,500", "shocked")
    $ salary_cue("debit", "salary_notification")
    bank "ค่าน้ำ ค่าไฟ อินเทอร์เน็ต −1,500 บาท"
    show screen salary_room("08:31", "฿3,000", "shocked")
    $ salary_cue("debit", "salary_notification")
    bank "หนี้เดือนที่แล้ว −2,500 บาท"
    worker "เดี๋ยวนะ... นี่เพิ่งผ่านไปนาทีเดียวเอง"
    show screen salary_room("08:31", "฿3,000", "shocked", calendar=True)
    "คุณหันไปดูปฏิทินบนโต๊ะ แล้วนับสัปดาห์ใหม่อีกครั้ง"
    worker "โอเค เดือนนี้เริ่มจากเก็บใบเสร็จก่อนก็ได้"
    centered "{size=52}MISSION: SURVIVE UNTIL PAYDAY{/size}"
    if salary_game.run.difficulty_level != "normal":
        $ run_cash = salary_cash(salary_game.run.current_money)
        "งบที่ใช้เล่นตามระดับที่เลือก [run_cash]"
    hide screen salary_room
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
        $ salary_cue("fail", "salary_notification")
        "คุณเปิดรายชื่อผู้ติดต่อ เลื่อนลงไปแล้วเลื่อนกลับมาที่ชื่อเดิม"
        worker "แม่... เดือนนี้ขอยืมก่อนนะ"
        "ปลายสายเงียบไปครู่หนึ่ง ก่อนถามว่ากินข้าวหรือยัง"
    hide screen salary_room
    return
