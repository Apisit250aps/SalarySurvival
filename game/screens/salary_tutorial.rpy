init python:
    from collections import namedtuple
    from functools import partial
    from salary.tutorial import new_tutorial_game

    SalaryTutorialStep = namedtuple("SalaryTutorialStep", "target command title explanation")

    def salary_guide_text(text):
        # The guide marks optional breaks where Thai has no visible space.
        return text.replace("|", "\u200b")

    class SalaryTutorial:
        def __init__(self, content):
            self.content = content
            settings, _, cards = content
            point = salary_cash(settings["money_per_point"])
            draw = salary_cash(settings["paid_draw_cost"])
            income = salary_cash(cards["side_job"].effects[0].amount)
            self.steps = (
                SalaryTutorialStep("salary_offer_0", ("preview_encounter", "forgot:1"), "เลือกเรื่อง",
                    "แตะ «ลืมเอา|ข้าวกล่อง» แล้วดูเป้า|กับสิทธิ์ฟรี"),
                SalaryTutorialStep("salary_ui_confirm_offer", ("select_encounter", "forgot:1"), "ยืนยันเรื่อง",
                    "กด «รับมือเรื่องนี้» เพื่อเริ่ม|เหตุการณ์"),
                SalaryTutorialStep("salary_ui_draw_free", ("draw_free_card",), "ใช้ชีวิตต่อ",
                    "กด «ใช้ชีวิตต่อ» เพื่อจั่วฟรี 1 ใบ แม้เป้าเป็น 0 ก็ต้องจั่ว|ก่อนสรุปผล"),
                SalaryTutorialStep("salary_hand_side_job:1", ("inspect_card", "side_job:1"), "ดูรายละเอียด|การ์ด",
                    "แตะการ์ด|ที่เพิ่งจั่ว เพื่อดูพลัง|และทักษะ"),
                SalaryTutorialStep("salary_ui_use_card", ("activate_effect", "side_job:1"), "ใช้ทักษะ",
                    "กด «ใช้ทักษะ» เพื่อรับ {} ใช้ได้หนึ่งครั้ง|ต่อเหตุการณ์".format(income)),
                SalaryTutorialStep("salary_ui_end", ("end_encounter",), "สรุปผล",
                    "พลังถึงเป้าแล้ว กด «สรุปผล» แล้วตรวจผล|ก่อนยืนยัน"),
                SalaryTutorialStep("salary_ui_continue_result", ("continue_result",), "ไปต่อ",
                    "การ์ดทักษะใหม่|เข้าไปอยู่ในกองพัก เมื่อกองจั่วหมด เกมจะสับกลับมา|พร้อมการ์ดใบอื่น"),
                SalaryTutorialStep("salary_offer_0", ("preview_encounter", "latte:1"), "เลือกเรื่อง|ถัดไป",
                    "แตะ «กาแฟ|แก้วละร้อย» รอบนี้|ต้องการ 1 แต้ม"),
                SalaryTutorialStep("salary_ui_confirm_offer", ("select_encounter", "latte:1"), "เริ่มรับมือ",
                    "กด «รับมือเรื่องนี้» เพื่อเริ่ม|เหตุการณ์"),
                SalaryTutorialStep("salary_ui_draw_free", ("draw_free_card",), "ใช้สิทธิ์ฟรี",
                    "กด «ใช้ชีวิตต่อ» เพื่อจั่ว|การ์ดฟรี"),
                SalaryTutorialStep("salary_hand_coffee:1", ("inspect_card", "coffee:1"), "อ่านผลติดลบ",
                    "แตะ «ติดกาแฟ» ในช่องลดพลัง เพื่อดูว่า|พลังลดลง|เท่าไร"),
                SalaryTutorialStep("salary_ui_close_card", ("close_card",), "ผลติดลบ",
                    "«ติดกาแฟ» ทำให้พลังลด กด «ปิดรายละเอียด» เพื่อกลับไป|ดูโต๊ะ"),
                SalaryTutorialStep("salary_ui_draw_free", ("draw_free_card",), "ใช้ฟรีอีกครั้ง",
                    "ดูป้ายฟรี|ข้างปุ่ม «ใช้ชีวิตต่อ»"),
                SalaryTutorialStep("salary_hand_routine:1", ("inspect_card", "routine:1"), "อ่านผล|คงเดิม",
                    "แตะ «ใช้ชีวิต|ตามปกติ» ในช่องคงเดิม"),
                SalaryTutorialStep("salary_ui_close_card", ("close_card",), "ผลคงเดิม",
                    "«ใช้ชีวิต|ตามปกติ» มีค่า 0 กดปิดรายละเอียด|แล้วดูพลังรวม"),
                SalaryTutorialStep("salary_ui_draw_paid", ("draw_paid_card",), "ดูราคาก่อนกด",
                    "สิทธิ์ฟรีหมดแล้ว ใช้ชีวิตต่อ|ครั้งนี้จ่าย {}".format(draw)),
                SalaryTutorialStep("salary_hand_lunchbox:1", ("inspect_card", "lunchbox:1"), "อ่านผลบวก",
                    "แตะ «พกข้าวกล่อง» ในช่องเพิ่มพลัง แล้วดูพลัง|ที่เพิ่มขึ้น"),
                SalaryTutorialStep("salary_ui_close_card", ("close_card",), "ผลบวก",
                    "«พกข้าวกล่อง» เพิ่มพลัง กด «ปิดรายละเอียด» เพื่อกลับไป|ดูพลังรวม"),
                SalaryTutorialStep("salary_ui_end", ("end_encounter",), "จบเหตุการณ์",
                    "รอบนี้ขาด 1 แต้ม กด «จบเหตุการณ์» แล้วตรวจยอด {} ก่อนยืนยัน".format(point)),
                SalaryTutorialStep("salary_hand_coffee:1", ("select_removal_card", "coffee:1"), "ปรับกิจวัตร",
                    "แตะภาพ «ติดกาแฟ» ในหน้าสรุป เพื่อเลือก|เลิกนิสัยนี้"),
                SalaryTutorialStep("salary_ui_confirm_removal", ("confirm_removal",), "เลิกถาวร",
                    "นิสัยและทักษะ|ใช้ {} แต้ม ความเครียด|ใช้ {} แต้ม เกินโควตา|จ่าย {} ต่อแต้ม".format(
                        settings["normal_card_removal_cost"], settings["stress_card_removal_cost"], point)),
            )
            self.reset()

        def reset(self):
            self.game = new_tutorial_game(self.content)
            self.step_index = 0
            self.preview = None
            self.latest_draw = None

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
            if command == "inspect_card":
                self.preview = (args[0], self.latest_draw.payload["cause"])
                salary_cue("ui-click", "salary_ui")
            elif command == "close_card":
                self.preview = None
                salary_cue("ui-click", "salary_ui")
            elif command != "preview_encounter":
                result = self.game.dispatch(command, *args)
                if not result.success:
                    renpy.notify(result.message)
                    return
                salary_play_event_cues(result.game_events)
                self.latest_draw = next((event for event in result.game_events if event.event_type == "CARD_DRAWN"), None)
                self.preview = None
            self.step_index += 1

    class SalaryTutorialSpotlight(renpy.Displayable):
        def __init__(self, target, preview_open, child):
            super().__init__()
            self.child = child
            self.target = target
            self.shade = Solid("#07101a52" if preview_open else "#07101aa5")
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
            # Wide or tall canvases put the board in a centered frame; the shade also covers the bleed.
            px, py = salary_bleed_x, salary_bleed_y
            if focus is None:
                result.blit(renpy.render(self.shade, width + 2 * px, height + 2 * py, st, at), (-px, -py), focus=False)
                return result

            margin, stroke = 5, 3
            left = max(0, int(focus.x) - margin)
            top = max(0, int(focus.y) - margin)
            right = min(width, int(focus.x + focus.w) + margin)
            bottom = min(height, int(focus.y + focus.h) + margin)
            for x, y, w, h in (
                (-px, -py, width + 2 * px, top + py),
                (-px, bottom, width + 2 * px, height - bottom + py),
                (-px, top, left + px, bottom - top),
                (right, top, width - right + px, bottom - top),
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
    default offer_pick = None
    $ step = guide.step
    $ leave = ShowMenu("main_menu") if main_menu else Return()
    key "game_menu" action leave

    fixed:
        at partial(SalaryTutorialSpotlight, step.target if step else None, bool(guide.preview))
        use salary_board(guide.game, guide, offer_pick=offer_pick)
        if guide.preview:
            add Solid("#070f1bd0") at salary_bleed
            use salary_card_preview(guide.game, *guide.preview, guide=guide)

    if step:
        textbutton "ออกจากโหมดฝึก" id "salary_tutorial_exit":
            style "salary_tutorial_leave"
            xpos 1856
            xanchor 1.0
            ypos 130
            action leave
        $ choosing = guide.game.run.current_state == State.ENCOUNTER_SELECTION
        $ resolving = guide.game.run.current_state in (State.ENCOUNTER_CLEANUP, State.CARD_REMOVAL_SELECTION)
        $ small_preview = guide.preview and renpy.variant("small")
        frame:
            style "salary_tutorial_panel"
            xpos (42 if choosing else 64 if resolving else 1480 if small_preview else 1340 if guide.preview else 514)
            ypos (260 if choosing else 490 if resolving else 270 if guide.preview else 310)
            xsize (330 if choosing else 560 if resolving else 376 if small_preview else 516 if guide.preview else 670)
            vbox:
                spacing 10
                text ("ขั้นที่ {} / {}".format(guide.step_index + 1, len(guide.steps))) style "salary_label"
                text salary_guide_text(step.title) style "salary_tutorial_heading"
                text salary_guide_text(step.explanation) style "salary_tutorial_body" size (25 if choosing or small_preview else 27)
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
            text salary_guide_text("กด «ใช้ชีวิตต่อ» เพื่อจั่วการ์ด แตะการ์ดบนโต๊ะ|เพื่อดูทักษะ") style "salary_tutorial_body"
            text salary_guide_text("เมื่อจบสัปดาห์ เลือกเหตุการณ์ถัดไป|ในหน้าเส้นทาง|ถึงวันเงินเดือนออก") style "salary_tutorial_body"
            text salary_guide_text("ปลายเดือน รับมือวิกฤต {} เรื่อง ถ้าพลาดเป้า|หรือจ่ายไม่ไหว เกมจะจบ".format(
                guide.game.config["required_crisis_count"])) style "salary_tutorial_body"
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

style salary_tutorial_heading is salary_heading:
    language "unicode"
    layout "greedy"

style salary_tutorial_body is salary_body:
    size 27
    language "unicode"
    layout "greedy"
