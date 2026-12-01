# SS-CHAR-01 · มนุษย์เงินเดือน

สถานะบรีฟฉบับร่าง ใช้ expression เดียวกันระหว่างฉากเปิดและฉากจบใน [สคริปต์](../../../game/stories/salary_cinematics.rpy)

ตัวละครวัยทำงานช่วงปลายยี่สิบ ผมดำสั้นหยักเล็กน้อย หน้าตาเป็นมิตร ใส่เสื้อยืดเขียวหม่นกับเสื้อคลุมสีครีมที่แขนพับขึ้น หน้าหันสามส่วนไปทางโทรศัพท์ที่มือขวาของตัวละคร รายละเอียดนี้เป็นแบบตั้งต้นสำหรับ model sheet

| Expression | การแสดง | ต้นฉบับ PNG และส่งออก WebP |
| --- | --- | --- |
| `happy` | ยิ้มตาหยี ไหล่ยกนิดเดียว มือซ้ายกำหมัดเบา ๆ | `assets/images/characters/worker/happy.png` → `game/images/characters/worker/happy.webp` |
| `shocked` | ม่านตาเปิดกว้าง คางถอย มือซ้ายค้าง | `assets/images/characters/worker/shocked.png` → `game/images/characters/worker/shocked.webp` |
| `tired` | คิ้วตก ไหล่หย่อน ยกโทรศัพท์ใกล้หูขวา | `assets/images/characters/worker/tired.png` → `game/images/characters/worker/tired.webp` |

```text
Create an original half-body, three-quarter-facing character sprite for a Thai
anime slice-of-life comedy. Late-twenties Thai office worker at home, short
slightly wavy black hair, muted jade T-shirt and a cream overshirt with rolled
sleeves, holding a plain matte smartphone in their right hand. Warm window
key light from camera right, teal bounce, clean expressive facial shapes.
Render the requested expression as a single centered cutout on transparent
background. Keep hair silhouette, outfit seams, body scale and shoulder
position consistent with the reference sprite. No text, branding or props
outside the hands.
```

ผลิต `happy` ก่อนแล้วใช้เป็น reference edit ของอีกสองท่า ต้นฉบับ alpha RGBA ขนาด 1500 × 1920 ส่งออก 750 × 960 เว้นมือและขอบผมครบทั้งสามภาพ ตรวจสลับในเกมว่าศีรษะอยู่ตำแหน่งเดิม นิ้วเกาะโทรศัพท์ และสีหน้าอ่านออกโดยปิดเสียง
