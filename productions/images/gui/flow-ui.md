# UI และภาพประกอบตามภาพร่าง

ใช้ Wayu Arts `basic-style` จากสกิล artist เป็นแนวทาง ภาพคนเป็นชิบิหัวโต แก้มชมพู ตาจุดหรือขีดโค้ง เส้นเข้มปลายมน ใช้พื้นที่สีเรียบและเงาน้อย ภาพสิ่งของคงน้ำหนักเส้นเดียวกัน พาเลตใช้ครีม `#FFF6E9`, มิ้นต์ `#7FCDBB`, ฟ้า `#A7D8F0`, คอรัล `#F4978E`, พีช `#FFC98B` และเส้นสีถ่าน `#2B2118`

ปุ่มใช้ขอบมนเส้นเข้มและสีชุดเดียวกัน โดย Ren’Py วาดข้อความ สีเมื่อโฟกัสหรือเลือก และสถานะกดไม่ได้ ใช้กับเมนูหลัก หน้าเล่น แถบเลือกเหตุการณ์ ป๊อปอัปการ์ด โทรศัพท์ บันทึก โหลด ตั้งค่า และกล่องยืนยัน

## เลือกความยาก

ปุ่มสี่ระดับอยู่ทางซ้าย แผ่นภาพสีครีมอยู่ทางขวา เปลี่ยนภาพและรายละเอียดเมื่อกดระดับ กดยืนยันที่ใต้ภาพและรายละเอียดฝั่งขวาเพื่อเริ่มรอบเล่นและไปยังโทรศัพท์

ผลิตภาพเต็มกรอบ 1200 × 1040 โดยให้องค์ประกอบหลักอยู่ในพื้นที่กลาง 80% ต้นฉบับ `assets/images/gui/difficulty/<level>.png` และส่งออก `game/images/gui/difficulty/<level>.webp` แยกสี่ไฟล์

ใช้พรอมป์ฐานตามด้วยคำอธิบายหนึ่งแถวต่อภาพ เมื่อเลือกรูปแรกแล้วใช้เป็นอ้างอิงทรงผม เสื้อ และสัดส่วนสำหรับภาพอื่น

```text
Original Thai slice-of-life game illustration in Wayu Arts basic-style.
Draw the same young adult Thai office worker with an oversized round chibi
head about as tall as the rest of the body, short wavy dark hair swept to
one side, simple black dot or curved eyes, coral cheeks and mitten-like
hands. Pale teal rolled-sleeve collared shirt and a navy crossbody bag when
outside. Use bold rounded charcoal outlines, flat warm cream, soft teal,
pastel blue, peach and coral, and very light shading. Keep the figure
clearly separated from a simple Bangkok setting. One full-bleed composition
at 1200×1040. Keep face, hands and key prop in the central 80%. No captions,
signage, logos, numerals, buttons, borders or watermarks.
```

| ไฟล์ | ต่อท้ายพรอมป์ |
| --- | --- |
| `easy` | A bright first morning at a modest Bangkok walk-up. The worker takes a cheerful step into the soi past two potted plants. Warm cream and peach sunlight, open air, one small sparkle. |
| `normal` | On a usual Bangkok commute, the worker holds a transit card while a blue elevated train approaches. Calm expression, a few simplified concrete buildings and muted teal shadows. |
| `hard` | In a small rented room, the worker holds two blank utility envelopes beside a stack on the table. A little fan and a cup of tea. Coral and peach accents with a determined expression. |
| `expert` | Under a neighborhood market awning at dusk, the worker balances grocery bags and checks an unbranded phone. Cool pastel blues, warm stall lights and a steady, focused expression. |

## โทรศัพท์ตอนเงินเดือนเข้า

ใช้ภาพห้องเช่าเต็มจอพร้อมชั้นสีกรมท่าโปร่งด้านหลังโทรศัพท์ตรงกลาง ตัวเครื่องแนวตั้งสัดส่วน 9:19.5 (450 × 975 ที่ขนาดเกม 1920 × 1080) ขอบจอสีถ่านมุมมน พื้นจอมืด เงินเข้าใช้มิ้นต์ เงินออกใช้คอรัล แสดงยอดและบิลบนจอด้วยข้อความจริงจาก Ren’Py บิลเลื่อนลงมาทีละใบแล้วค้างที่ยอดสุดท้ายจนกดออกไปเริ่มวัน ฉากนี้ใช้กรอบ UI และแอนิเมชันในเกม

## เลือกเหตุการณ์และ Actions

หน้าเลือกใช้ฉากกรุงเทพฯ สำหรับเหตุการณ์และออฟฟิศยามเย็นสำหรับวิกฤต การ์ดแนวตั้งเด้งเข้ากลางจอสลับจังหวะเล็กน้อย แต่ละใบมีกรอบรายละเอียดของตัวเองใต้การ์ด กดบนการ์ดหรือกรอบรายละเอียดเพื่อเลือกเหตุการณ์ของใบนั้น เมื่อโฟกัส การ์ดและกรอบรายละเอียดเด้งขึ้นพร้อมกันและกลับตำแหน่งเดิมเมื่อออกจากโฟกัส

หน้า Actions วางเหตุการณ์ด้านซ้าย สถานะด้านบน และปุ่มเล่นเหนือแถบมือฝั่งขวา ใช้กรอบมุมมนโปร่งเข้มกับฉากเหตุการณ์เต็มจอ ปุ่มประวัติอยู่เหนือมือฝั่งซ้ายและเปิดรายละเอียดเมื่อกด

ใช้ Itim สำหรับข้อความที่เรนเดอร์ในเกม รวมถึงปุ่มและข้อความบนการ์ด หน้าจอเล่นจัดแถบสถานะ กล่องเหตุการณ์ และแถบการ์ดในมือให้เริ่มที่แนวขอบเดียวกัน ปุ่มประวัติและกล่องคำสั่งอยู่ระดับเดียวกันเหนือมือ

แถบคำสั่งแสดงจั่วฟรีก่อนและแสดงจั่วเพิ่มเมื่อจั่วฟรีไม่ได้และจ่ายไหว ปุ่มสรุปผลเปลี่ยนตามพลัง เงินคงเหลือ และกติกาที่ต้องเลือกการ์ด วิกฤตที่พลังไม่ถึงเป้าบอกให้เห็นก่อนกดว่าเกมจะจบ

การ์ดเข้ามือทันทีเมื่อจั่ว แล้วเด้งเปิดเป็นป๊อปอัปพร้อมภาพ พลัง และความสามารถ แตะการ์ดหรือพื้นที่ว่างเพื่อปิด หรือกดใช้ความสามารถถ้าพร้อมใช้ เปิดการ์ดอีกครั้งจากแถบมือเพื่อใช้ภายหลังในเหตุการณ์เดียวกัน ไอคอนประกอบคำสั้น ๆ บนการ์ดทักษะในมือบอกผลของแต่ละใบ

แถบมือลากหรือเลื่อนแนวนอนได้ กดใบที่ต้องการโดยตรงเมื่อเลือกเป้าหมายหรือเลือกลบการ์ด การ์ดที่ลบได้แสดงป้ายถังขยะและแต้มที่ใช้ ปุ่มสีคอรัลยืนยันจำนวนใบที่จะลบ แสดงยอดจ่ายเพิ่มก่อนยืนยันเมื่อใช้แต้มเกินโควตา

ภาพการ์ดใช้สัดส่วน 4:3 ส่วน [ฉากเหตุการณ์](../backgrounds/event-scenes.md) ใช้ 16:9 เต็มจอ ดู [พรอมป์ภาพการ์ด](../cards/encounters-and-crises.md) สำหรับเส้นทางไฟล์และขนาด

ดู [คอมโพเนนต์การ์ดและตัวอย่างอ้างอิง](card-components.md) สำหรับกรอบ แถบประเภท ตัวเลข และเลย์เอาต์ที่ใช้ร่วมกัน

## ไอคอนและ Tooltip

[คอมโพเนนต์ไอคอน](../../../game/screens/salary_icons.rpy) ใช้ PNG จาก `game/gui/icons/` สำหรับเงิน สัปดาห์ กองจั่ว/กองทิ้ง ความเครียด บันทึก ตั้งค่า และประวัติ ค่าสถานะแสดงตัวเลขคู่กับไอคอน คำกำกับภาษาไทยแสดงใกล้ไอคอนเมื่อชี้เมาส์หรือเลื่อนโฟกัสด้วยปุ่มลูกศร ปุ่มจั่ว ปุ่มสรุปผลเหตุการณ์ และใช้ความสามารถ รวมถึงประเภทการ์ดและเงื่อนไข แสดงเป็นข้อความบนจอ

Toast อยู่มุมขวาบนใต้แถบสถานะ ใช้ข้อความสีอ่อนบนกรอบเข้ม แจ้งยอดเงินเข้าและออก การสับกอง และผลจากความสามารถที่เกิดทันที หากคำสั่งเดียวเกิดหลายผลให้รวมไว้ในกรอบเดียว
