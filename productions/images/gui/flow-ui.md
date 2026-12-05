# UI และภาพประกอบตามภาพร่าง

ใช้ Wayu Arts `basic-style` จากสกิล artist เป็นแนวทาง ภาพคนเป็นชิบิหัวโต แก้มชมพู ตาจุดหรือขีดโค้ง เส้นเข้มปลายมน ใช้พื้นที่สีเรียบและเงาน้อย ภาพสิ่งของคงน้ำหนักเส้นเดียวกัน พาเลตใช้ครีม `#FFF6E9`, มิ้นต์ `#7FCDBB`, ฟ้า `#A7D8F0`, คอรัล `#F4978E`, พีช `#FFC98B` และเส้นสีถ่าน `#2B2118`

ปุ่มใช้ขอบมนเส้นเข้มและสีชุดเดียวกัน โดย Ren’Py วาดข้อความ สีเมื่อโฟกัสหรือเลือก และสถานะกดไม่ได้ ใช้กับเมนูหลัก หน้าเล่น แถบเลือกเหตุการณ์ ป๊อปอัปการ์ด โทรศัพท์ บันทึก โหลด ตั้งค่า และกล่องยืนยัน

## เลือกความยาก

ปุ่มสี่ระดับอยู่ทางซ้าย แผ่นภาพสีครีมอยู่ทางขวา เปลี่ยนภาพและรายละเอียดเมื่อกดระดับ กดยืนยันที่ใต้ภาพและรายละเอียดฝั่งขวาเพื่อเริ่มรอบเล่นและไปยังโทรศัพท์ ภาพพรีวิวทั้งสี่ระดับใช้หน้ากากมุมมนรัศมี 18 พิกเซลที่กรอบแสดงผล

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

### ฉากหลังโต๊ะวางแผนเงินเดือน

ฉากร่วมของทั้งสี่ระดับเป็นโต๊ะริมหน้าต่าง มีสมุด กระเป๋าเงิน เหรียญ และซองค่าใช้จ่าย ใช้พื้นเขียวเข้มเรียบใต้หัวข้อกับปุ่มฝั่งซ้าย สร้างภาพจากหน้าเมนูหลักเป็นอ้างอิงลายเส้นและสี แล้วแก้รอบสองให้พื้นโต๊ะต่อเนื่องหลังตำแหน่งแผ่นตัวอย่างฝั่งขวา [ภาพอ้างอิง](../../../assets/images/gui/main-menu.png) · [ต้นฉบับ PNG](../../../assets/images/gui/difficulty-background.png) · [ไฟล์ในเกม](../../../game/images/gui/difficulty-background.webp)

เก็บต้นฉบับ ImageGen ขนาด 1672 × 941 พิกเซล ส่งออก WebP ขนาด 1920 × 1080 เกมใช้ `salary_backdrop` วาดเต็มจอโดยรักษาสัดส่วนและครอปจากกึ่งกลาง ชั้นสีกรมท่าโปร่งช่วยให้ข้อความอ่านง่ายเมื่ออยู่เหนือฉาก [หน้าจอ Ren’Py](../../../game/screens/salary_menu.rpy) · [เกณฑ์ขนาดจอ](branding.md#ขนาดจอทุกแพลตฟอร์ม)

ภาพจาก Ren’Py หลังลงฉากจริง ตรวจการเปลี่ยนภาพครบสี่ระดับ กลับเมนูหลัก และยืนยันเพื่อเข้าหน้าบัญชีเงินเดือน [จอมือถือจำลอง 19.5:9](../../briefs/previews/difficulty-phone.webp) · [จอแท็บเล็ตจำลอง 4:3](../../briefs/previews/difficulty-tablet.webp)

<details>
<summary>พรอมป์ที่ส่งให้ ImageGen</summary>

รอบสร้างภาพ ใช้ภาพฉากเมนูหลักเป็นอ้างอิง

```text
Make a new original full-bleed background illustration for the difficulty selection screen in the existing Thai slice-of-life deck-building game Salary Survivor. Use the attached main menu background as a style reference for the thick softly rounded charcoal outlines, large clean shapes, warm cream and peach against dark teal, and gentle soft shading. Create a new viewpoint and layout: an overhead or shallow three-quarter view looking down at a modest Bangkok office worker's tabletop as they plan how to get to the next payday. A wide 16:9 composition, sharp illustrated art from edge to edge. One large continuous deep desaturated teal desk mat on a subdued warm wooden desk, a blank cream folded budgeting notebook with a narrow pencil, two unmarked envelopes, a small closed muted green wallet with a single coin, and a little plant. Use simple shapes and avoid overcrowding. The background is darker and quieter than a typical hero image, with the wood and peach accents muted enough to sit underneath vivid interface components. The game overlays a large white heading and a stack of buttons in the middle left, and a large cream portrait card in the middle right: reserve the entire left-center region from x=10% to 45% and y=17% to 76% as low-detail deep teal, and carry some illustrated details down the narrow center gap and along the upper and lower areas. Concentrate a few appealing, clearly readable budget props in the near foreground below the left-center controls (x around 34%–54%, y around 78%–91%), so at least the wallet and a visible corner of the notebook remain in the center-safe area when the game crops either vertically or horizontally. Use edge props as secondary visual texture. This is a game scene plate only. No person or hands, no text or numbers even on papers, no flags, no logos, no buttons, no graphical labels, no separate picture frames, no UI, no blur bands, no watermark.
```

รอบแก้ภาพ ใช้ฉากโต๊ะจากรอบแรกเป็นต้นฉบับ

```text
Make one precise correction to the attached already-approved widescreen budget desk illustration for Salary Survivor. Remove the entire large empty cream rounded rectangle in the right middle (including its dark outline and its shadow), extending the existing deep teal desk mat through that area in a natural continuous surface. Do not add any paper or object in its place. The surrounding top two envelopes, window and Bangkok skyline, curtains, wooden desk, plant, foreground wallet and coin, and the open notebook with the pencil in the bottom right must remain visually the same in position, shape, palette and texture. Preserve the original wide 16:9 framing. The game draws its own card and controls later. Output only the corrected full-bleed artwork, crisp at all four edges, without any frames, rectangles posed as UI, typography, watermarks, people, or extra props.
```

</details>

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
