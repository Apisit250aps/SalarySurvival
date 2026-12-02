init python:
    from collections import namedtuple
    from functools import partial
    from salary.tutorial import new_tutorial_game

    SalaryTutorialStep = namedtuple("SalaryTutorialStep", "target command title explanation")

    class SalaryTutorial:
        def __init__(self, content):
            self.content = content
            settings, _, cards = content
            point = salary_cash(settings["money_per_point"])
            draw = salary_cash(settings["paid_draw_cost"])
            income = salary_cash(cards["side_job"].effects[0].amount)
            self.steps = (
                SalaryTutorialStep("salary_offer_0", ("select_encounter", "forgot:1"), "เลือกเหตุการณ์",
                    "กด «ลืมเอาข้าวกล่อง»\nเทียบเป้าพลังกับจำนวนจั่วฟรี\nเลือกได้ทีละใบ อีกใบเข้ากองทิ้ง"),
                SalaryTutorialStep("salary_ui_draw_free", ("draw_free_card",), "จั่วฟรีใบแรก",
                    "กด «จั่วฟรี» การ์ดจะเข้ามือและนับพลังทันที เหตุการณ์ที่จั่วฟรีได้ต้องจั่วใบแรกก่อนสรุปผล แม้เป้าพลังจะเป็น 0"),
                SalaryTutorialStep("salary_ui_use_card", ("activate_effect", "side_job:1"), "ใช้ความสามารถ",
                    "กด «ใช้ความสามารถ» เพื่อรับ {}\nคุณต้องกดใช้เอง และใช้ใบเดิมได้\nครั้งเดียวต่อเหตุการณ์".format(income)),
                SalaryTutorialStep("salary_ui_end", ("end_encounter",), "ผ่านเหตุการณ์",
                    "กด «ผ่านเหตุการณ์» ทางซ้ายแสดงพลัง 0 / 0\nพลังรวมถึงเป้าแล้ว คุณเลือกจบได้เลย"),
                SalaryTutorialStep("salary_ui_continue_result", ("continue_result",), "เก็บการ์ดรางวัล",
                    "กด «ไปต่อ» เพื่อเก็บสนาม การ์ดเหตุการณ์ที่ชนะจะกลายเป็นทักษะในกองทิ้งของคุณ และมีโอกาสจั่วได้หลังสับกอง"),
                SalaryTutorialStep("salary_offer_0", ("select_encounter", "latte:1"), "ลองเหตุการณ์ที่พลังขาด",
                    "กด «กาแฟแก้วละร้อย»\nรอบนี้ต้องการพลัง 1 แต้ม\nมาลองรับมือเมื่อจั่วได้พลังติดลบ"),
                SalaryTutorialStep("salary_ui_draw_free", ("draw_free_card",), "เริ่มจากโควตาจั่วฟรี",
                    "กด «จั่วฟรี» เพื่อเปิดใบแรก จำนวนที่จั่วฟรีได้ขึ้นกับเหตุการณ์ที่เลือก ดูโควตาที่เหลือได้ทางซ้าย"),
                SalaryTutorialStep("salary_tutorial_close_card", ("close_card",), "อ่านพลังบนการ์ด",
                    "ใบ «ติดกาแฟ» มีพลังติดลบ พลังรวมจึงลดทันทีที่จั่ว กด «ปิดการ์ด» เพื่อกลับไปดูพลังรวมบนโต๊ะ"),
                SalaryTutorialStep("salary_ui_draw_free", ("draw_free_card",), "ใช้โควตาที่เหลือ",
                    "กด «จั่วฟรี» อีกครั้ง เผื่อได้พลังเพิ่มโดยไม่เสียเงิน หลังจั่วฟรีใบแรกแล้ว ในเกมจริงคุณเลือกได้ว่าจะจั่วต่อหรือสรุปผล"),
                SalaryTutorialStep("salary_tutorial_close_card", ("close_card",), "การ์ดพลัง 0",
                    "ใบ «ใช้ชีวิตตามปกติ» พลัง 0 จึงไม่เปลี่ยนพลังรวม กด «ปิดการ์ด» เพื่อกลับไปตัดสินใจ"),
                SalaryTutorialStep("salary_ui_draw_paid", ("draw_paid_card",), "จ่ายเพื่อจั่วเพิ่ม",
                    "โควตาจั่วฟรีหมดแล้ว ลองกด «จั่วเพิ่ม» เพื่อจ่าย {} แลกกับการ์ดหนึ่งใบ พลังที่ได้ขึ้นกับการ์ดที่จั่ว".format(draw)),
                SalaryTutorialStep("salary_tutorial_close_card", ("close_card",), "พลังบวกช่วยลดส่วนที่ขาด",
                    "ใบ «พกข้าวกล่อง» เพิ่มพลังรวม แต่รอบนี้ยังไม่ถึงเป้า กด «ปิดการ์ด» แล้วดูยอดเงินที่ต้องจ่ายข้างปุ่มยอมแพ้"),
                SalaryTutorialStep("salary_ui_end", ("end_encounter",), "ยอมแพ้แล้วเล่นต่อ",
                    "กด «ยอมแพ้» รอบนี้ขาด 1 แต้ม จึงจ่าย {}\nเกมคิดค่าพลังที่ขาดต่อแต้มและค่าความเครียดตามการ์ด\nถ้าเงินพอจ่าย คุณเล่นต่อได้".format(point)),
                SalaryTutorialStep("salary_hand_coffee:1", ("select_removal_card", "coffee:1"), "เลือกใบที่จะกำจัด",
                    "แต้มพลังที่ขาดกลายเป็นโควตาลบการ์ดของรอบนี้ กด «ติดกาแฟ» ในมือเพื่อเลือกกำจัด เพราะใบนี้ลดพลังทุกครั้งที่จั่ว"),
                SalaryTutorialStep("salary_ui_confirm_removal", ("confirm_removal",), "ยืนยันลบถาวร",
                    "กด «ลบถาวร 1 ใบ» การ์ดที่เลือกจะออกจากกองถาวร นิสัยและทักษะใช้ {} แต้มต่อใบ ความเครียดใช้ {} แต้ม หากใช้เกินโควตาจะจ่ายเพิ่ม {} ต่อแต้ม".format(
                        settings["normal_card_removal_cost"], settings["stress_card_removal_cost"], point)),
            )
            self.reset()

        def reset(self):
            self.game = new_tutorial_game(self.content)
            self.step_index = 0
            self.preview = None

        @property
        def step(self):
            if self.step_index < len(self.steps):
                return self.steps[self.step_index]
            return None

        def action(self, *command):
            if self.step and command == self.step.command:
                return Function(self.advance, *command)
            return None

        def advance(self, command, *args):
            if not self.step or (command,) + args != self.step.command:
                return
            if command == "close_card":
                self.preview = None
                salary_cue("ui-click", "salary_ui")
            else:
                result = self.game.dispatch(command, *args)
                if not result.success:
                    renpy.notify(result.message)
                    return
                salary_play_event_cues(result.game_events)
                draw = next((event for event in result.game_events if event.event_type == "CARD_DRAWN"), None)
                self.preview = (draw.source_id, draw.payload["cause"]) if draw else None
            self.step_index += 1

    class SalaryTutorialSpotlight(renpy.Displayable):
        def __init__(self, target, child):
            super().__init__()
            self.child = child
            self.target = target
            self.shade = Solid("#07101abd")
            self.outline = Solid("#ffe48e")

        def visit(self):
            return [self.child, self.shade, self.outline]

        def event(self, ev, x, y, st):
            return self.child.event(ev, x, y, st)

        def render(self, width, height, st, at):
            board = renpy.render(self.child, width, height, st, at)
            result = renpy.Render(width, height)
            result.blit(board, (0, 0))

            # Read the button's rendered focus rectangle, including alignment and viewport clipping.
            button = renpy.get_displayable("salary_tutorial", self.target, base=True) if self.target else None
            focuses = []
            if button is not None:
                board.take_focuses(0, 0, width, height, renpy.display.render.IDENTITY, None, focuses)
            focus = next((item for item in focuses if item.widget is button and item.w and item.h), None)
            if focus is None:
                result.blit(renpy.render(self.shade, width, height, st, at), (0, 0), focus=False)
                return result

            margin, stroke = 5, 3
            left = max(0, int(focus.x) - margin)
            top = max(0, int(focus.y) - margin)
            right = min(width, int(focus.x + focus.w) + margin)
            bottom = min(height, int(focus.y + focus.h) + margin)
            for x, y, w, h in (
                (0, 0, width, top),
                (0, bottom, width, height - bottom),
                (0, top, left, bottom - top),
                (right, top, width - right, bottom - top),
            ):
                if w > 0 and h > 0:
                    result.blit(renpy.render(self.shade, w, h, st, at), (x, y), focus=False)
            for x, y, w, h in (
                (left, top, right - left, stroke),
                (left, bottom - stroke, right - left, stroke),
                (left, top + stroke, stroke, bottom - top - 2 * stroke),
                (right - stroke, top + stroke, stroke, bottom - top - 2 * stroke),
            ):
                result.blit(renpy.render(self.outline, w, h, st, at), (x, y), focus=False)
            return result

screen salary_tutorial():
    tag menu
    modal True
    default guide = SalaryTutorial(salary_content)
    $ step = guide.step
    $ leave = ShowMenu("main_menu") if main_menu else Return()
    key "game_menu" action leave

    fixed:
        at partial(SalaryTutorialSpotlight, step.target if step else None)
        use salary_board(guide.game, guide)
        if guide.preview:
            add Solid("#070f1b90")
            use salary_card_preview(guide.game, *guide.preview, guide=guide)

    if step:
        textbutton "ออกจากโหมดฝึก" id "salary_tutorial_exit":
            style "salary_tutorial_leave"
            xpos 1856
            xanchor 1.0
            ypos 44
            action leave
        $ choosing = guide.game.run.current_state == State.ENCOUNTER_SELECTION
        frame:
            style "salary_tutorial_panel"
            xpos (64 if choosing else 1340 if guide.preview else 514)
            ypos (302 if choosing else 270 if guide.preview else 310)
            xsize (414 if choosing else 516 if guide.preview else 670)
            vbox:
                spacing 10
                text ("วิธีเล่น  ·  ขั้นที่ {} / {}".format(guide.step_index + 1, len(guide.steps))) style "salary_label"
                text step.title style "salary_heading" language "anywhere"
                text step.explanation style "salary_tutorial_body"
    else:
        use salary_tutorial_complete(guide, leave)

screen salary_tutorial_complete(guide, leave):
    frame:
        style "salary_tutorial_panel"
        align (.5, .5)
        xsize 1030
        padding (40, 34)
        vbox:
            spacing 14
            text "จบการฝึกแล้ว" style "salary_title"
            text "ก่อนเริ่มเดือนจริง" style "salary_label"
            text "เมื่อจั่วจากกองว่าง เกมสับกองทิ้งและเพิ่มการ์ดความเครียดถ้ายังมีเหลือ ความเครียดแต่ละใบมีผลต่างกัน เช่น ลดพลังหรือเรียกเก็บเงิน" style "salary_tutorial_body"
            text ("สัปดาห์จะเปลี่ยนหลังจบเหตุการณ์ที่มีการสับกองผู้เล่น และรับมือมาแล้วอย่างน้อย {} เหตุการณ์ในสัปดาห์นั้น".format(guide.game.config["minimum_encounters_per_week"])) style "salary_tutorial_body"
            text ("เมื่อครบ {} สัปดาห์ หรือชนะเหตุการณ์ครบทุกใบ ให้เลือกเล่นวิกฤต {} ใบ แต่ละใบมีกติกาของตัวเอง ถ้าพลังไม่ถึงเป้าหรือจ่ายค่าบังคับไม่ไหว เกมจะจบ".format(
                guide.game.config["total_weeks"], guide.game.config["required_crisis_count"])) style "salary_tutorial_body"
            null height 8
            hbox:
                spacing 12
                if main_menu:
                    textbutton "เริ่มเกมใหม่" id "salary_tutorial_start_game" style "salary_primary" action Start()
                textbutton "ฝึกใหม่" id "salary_tutorial_restart" style "salary_button" action Function(guide.reset)
                textbutton ("กลับเมนูหลัก" if main_menu else "กลับไปเล่นต่อ") id "salary_tutorial_done" style "salary_button" action leave

style salary_tutorial_panel is salary_panel:
    padding (26, 20)

style salary_tutorial_leave is salary_button:
    background salary_button_surface("#516576")
    hover_background salary_button_surface("#6a8295")

style salary_tutorial_leave_text is salary_button_text:
    color "#f0f5f8"
    hover_color "#ffffff"

style salary_tutorial_body is salary_body:
    size 27
    language "anywhere"
