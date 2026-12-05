# ฉากเหตุการณ์เต็มจอ

กระดานใช้ภาพแนวนอน 1920 × 1080 (16:9) ตามสถานที่ของเหตุการณ์ที่กำลังเล่น การจั่ววางไพ่ลงช่องเพิ่มพลัง คงเดิม หรือลดพลัง ผู้เล่นแตะไพ่เพื่อดูรายละเอียดและเปิดประวัติจากปุ่มทางซ้ายของกระดาน

ต้นฉบับสำหรับเกมมีขนาด 1920 × 1080 เกมขยายภาพคมให้เต็มจอโดยรักษาสัดส่วนและครอปจากกึ่งกลาง ให้จัดองค์ประกอบสำคัญอยู่ในพื้นที่กลางประมาณ 1440 × 880 พิกเซลสำหรับ iPad 4:3 และ iPhone 19.5:9 ดู[ขนาดจอทุกแพลตฟอร์ม](../gui/branding.md#ขนาดจอทุกแพลตฟอร์ม)

เหตุการณ์และวิกฤต 40 แบบใช้ฉากร่วม 6 สถานที่ รวมฉากห้องเช่ากับถนนกรุงเทพฯ และมีฉากคาเฟ่เฉพาะการ์ด «กาแฟแก้วละร้อย» เกมเลือกภาพเฉพาะใบก่อนเมื่อมีไฟล์ชื่อ `game/images/backgrounds/events/<definition_id>.webp` แล้วจึงใช้ภาพของสถานที่ตาม [ตารางในโค้ด](../../../game/stories/salary_assets.rpy)

| ชื่อไฟล์ | ฉาก | ภาพจาก ImageGen | ไฟล์ที่ใช้ |
| --- | --- | --- | --- |
| `office` | สำนักงานช่วงทำโอที | `exec-fb42d7bf-2138-445e-8a3e-b45f7a8daa2f.png` | [PNG](../../../assets/images/backgrounds/events/office.png) · [WebP](../../../game/images/backgrounds/events/office.webp) |
| `eatery` | ร้านอาหารย่านกรุงเทพฯ | `exec-42420be9-7e2c-4c5c-9266-77b121050f9d.png` | [PNG](../../../assets/images/backgrounds/events/eatery.png) · [WebP](../../../game/images/backgrounds/events/eatery.webp) |
| `shop` | ร้านค้าในย่าน | `exec-77b6b39c-1b1f-4874-ac56-06d4b9c4a039.png` | [PNG](../../../assets/images/backgrounds/events/shop.png) · [WebP](../../../game/images/backgrounds/events/shop.webp) |
| `clinic` | คลินิกในย่าน | `exec-6f86fa53-db8a-43be-8f4b-3eef8c219bf6.png` | [PNG](../../../assets/images/backgrounds/events/clinic.png) · [WebP](../../../game/images/backgrounds/events/clinic.webp) |
| `latte` | คาเฟ่ริมแม่น้ำสำหรับการ์ด «กาแฟแก้วละร้อย» | `exec-3a163414-59f6-4723-a077-d40da0b1d6ed.png` | [PNG](../../../assets/images/backgrounds/events/latte.png) · [WebP](../../../game/images/backgrounds/events/latte.webp) |

## พรอมป์ที่ใช้

ใช้ ImageGen ใน Codex สร้างภาพแยกหนึ่งภาพต่อสถานที่ จากนั้นปรับขนาดโดยคงสัดส่วนให้เต็มกรอบ 1920 × 1080 และส่งออก WebP

```text
Original 16:9 wide Bangkok scene plate for a Thai slice-of-life deck-building game's fullscreen event backdrop. Wayu Arts basic-style environment: clean thick rounded dark-charcoal outlines, softly rounded shapes, flat softly desaturated cream, peach, pale mint, pastel blue, muted teal, and restrained soft shadows. Background illustration only, no gameplay UI, text, numbers, logos, or watermark. Use general eye-level perspective, a clear readable environmental focal point inside the central 48% of the width and in the middle of the height. Simpler darker surfaces at the extreme edges for overlaid UI. The setting fills the entire frame edge to edge. Leave all foreground characters out.
```

- `office` An ordinary Bangkok office where the boss asked everyone to work overtime. Early evening, the central computer and little desk lamp are still on, a smaller desk beside it with a stack of paperwork. A half-empty coffee mug and quietly deserted workstations. Dark blue evening beyond windows, vague residential blocks and elevated rails, one pool of warm amber light on the desk. Show long workday mood through the location. Clear central silhouette of the screen, no figures or readable marks on it.
- `eatery` A modest, ordinary Bangkok neighborhood eatery in the early evening. Through the middle opening see the biggest visual cue, a round table with a simple Thai sharing meal, little plates and a gently steaming tabletop pan, a stack of bowls nearby. Warm paper lanterns, pastel simple tile and warm apricot light, teal framing and a darker foreground. Recognizable as a welcoming place coworkers or friends can gather, simple shapes, no menus, no people.
- `shop` The inside of a small modern neighborhood shop in Bangkok, drawn from a low eye-level vantage near the shop entrance. Central display of generic boxed daily essentials, one peach hanging price-tag shape with no lettering, a softly lit counter and a reusable bag. Neat rounded shelving left and right recedes into the middle, keep both edges quiet, a muted teal and warm cream storefront. No retail brand, packaging graphics or icons.
- `clinic` A small Bangkok neighborhood clinic reception with a simple mint bench and a plain coral first-aid case near the center, a soft blue examination curtain partly open behind, unobtrusive cream walls and warm quiet indoor light. A clean ordinary outpatient room, comforting and everyday. Middle focal area around simple medical supplies and window, calm muted charcoal blue near edges. No people, medical advice, letters, signs or logos.

## คาเฟ่สำหรับ «กาแฟแก้วละร้อย»

ฉากเดิมใช้ร้านหมูกระทะร่วมกัน ภาพฉากใหม่ยึดหน้าต่างโค้ง เก้าอี้พีช และวิวสะพานจากภาพการ์ด วางเครื่องชงกาแฟและเคาน์เตอร์ไว้กลางภาพให้มองเห็นระหว่างเล่น ใช้ภาพร้านค้าเป็นตัวอย่างน้ำหนักเส้นและสีของฉากในเกม เก็บต้นฉบับ ImageGen 1672 × 941 แล้วปรับแบบ cover ตรงกลางเพื่อส่ง WebP 1920 × 1080 [ภาพอ้างอิงสถานที่](../../../assets/images/cards/encounters/latte.png) · [ภาพอ้างอิงลายเส้น](../../../assets/images/backgrounds/events/shop.png)

พรอมป์ที่ส่งให้ ImageGen พร้อมภาพอ้างอิงสองภาพ

```text
Create one original game-environment background for Salary Survivor, a Thai slice-of-life deck-building game. This is the fullscreen backdrop for the card “กาแฟแก้วละร้อย” (a surprisingly expensive iced latte at a small Bangkok riverside cafe). Use the first attached image as a location and palette reference only: its cream plaster, apricot chairs, wood counter, amber globe lights, potted plants, arched windows, and faint Bangkok bridge across blue water establish the same place; the character, reaction marks, foreground glass, and coin from that card should not recur. Use the second attached image as a reference for the paint and line treatment of existing in-game environment backgrounds, not for the setting or composition.

Original wide 16:9 environment plate, edge to edge, eye-level view from the entrance, much wider than the card. Place a modest espresso counter near center with unmistakable espresso machine, coffee grinder and a small glass of layered iced coffee beside a simple pastry dome. Beyond and right of center, show an arched window with a subdued suggestion of the riverside and a bridge in daylight. Warm cream and light apricot interior, muted teal on the counter, charcoal rounded outlines, friendly Wayu Arts basic-style shapes, mostly flat color and very restrained soft shadows, close to the existing background reference. Use the middle 48% of the width and middle of the image height for the recognizably cafe-specific objects. Lower frame and extreme side edges have simple matte tone-on-tone shapes and subdued contrast so an overlaid game HUD remains easy to read. Let the interior fill the frame naturally, no borders, no dead empty area. Image only, no people or characters, no letters, no signage with text, no branding, no numbers, no icons, no HUD, no menus, no watermark, no tabletop grill.
```

ตรวจจากกระดานที่ Ren’Py เรนเดอร์ทั้งสองสัดส่วน «กาแฟแก้วละร้อย» โหลดฉากคาเฟ่ ส่วนเหตุการณ์หมูกระทะโหลดฉากร้านอาหารเดิม เคาน์เตอร์และเครื่องชงยังเห็นได้ระหว่างแสดงแถบสถานะและช่องการ์ด [จอมือถือจำลอง 19.5:9](../../briefs/previews/artwork-0.3.2-phone.webp) · [จอแท็บเล็ตจำลอง 4:3](../../briefs/previews/artwork-0.3.2-tablet.webp)
