# SS-CHAR-01 · มนุษย์เงินเดือน

ใช้บนกระดานและในฉากจบของ [สคริปต์](../../../game/stories/salary_cinematics.rpy) อ้างอิงทรงผม หน้าตา และเสื้อจาก [ภาพพรีวิวความยาก](../gui/flow-ui.md)

| ชื่อไฟล์ | การแสดง |
| --- | --- |
| `happy` | ยิ้มตาหยี ไหล่ยกนิดเดียว มือซ้ายกำหมัดเบา ๆ |
| `shocked` | ตาจุดเปิดกว้าง ปากกลม คางถอย มือซ้ายค้าง |
| `tired` | คิ้วตก ไหล่หย่อน ยกโทรศัพท์ใกล้หูขวา |
| `focused` | คิ้วผ่อน ตาจุดเปิดและมองโทรศัพท์ ปากปิด ใช้ตอนกำลังรับมือทั่วไป |

ต้นฉบับสามสีหน้าแรกเป็น RGBA 1500 × 1920 `assets/images/characters/worker/<expression>.png` ส่งออก 750 × 960 `game/images/characters/worker/<expression>.webp`

```text
Original half-body character sprite in Wayu Arts basic-style. Same young
adult Thai worker as the approved difficulty reference. Short gently wavy
near-black hair swept to one side, oversized round head, dot or arc eyes,
coral cheeks, simple mitten-like hands, pale teal collared shirt with
rolled sleeves. Three-quarter view with a generic dark phone in the right
hand, inside a rented room. Rounded bold dark charcoal strokes, clean
pastels and minimal shading. One centered transparent cutout. Keep the head
size, hair silhouette, shirt seams, shoulder height and pose scale
consistent across expressions. No background, labels, marks or props
outside the hands.
```

ผลิต `happy` ก่อนแล้วใช้อ้างอิงอีกสองท่า ตรวจว่าสลับสีหน้าแล้วตำแหน่งศีรษะคงที่และเห็นมือกับโทรศัพท์ครบ


## สีหน้าบนกระดาน

ตัวละครอยู่ฝั่งขวาเหนือกล่องคำสั่ง โดยคงพื้นที่ด้านซ้ายสำหรับการ์ดสถานการณ์ อ่านสถานะของเหตุการณ์ปัจจุบันจาก [salary_table.rpy](../../../game/screens/salary_table.rpy)

| สีหน้า | จังหวะ |
| --- | --- |
| ตั้งใจ `focused` | กำลังรับมือเหตุการณ์ทั่วไป |
| ดีใจ `happy` | พร้อมสรุปด้วยพลังและเงินที่พอ หรือสรุปแล้วผ่าน |
| กังวล `tired` | กำลังรับมือวิกฤต เจอค่าใช้จ่ายจากความเครียด พลังติดลบ หรือสรุปแล้วพลาด |
| ตกใจ `shocked` | ค่าใช้จ่ายตอนสรุปสูงกว่าเงินที่เหลือ หรือผลสรุปยังจ่ายไม่ครบ |

`focused` ใช้ ImageGen แก้เฉพาะสีหน้าจากท่าดีใจ ต้นฉบับ RGBA 1109 × 1419 และส่งออก WebP โปร่งใส 750 × 960 ให้เท่ากับชุดเดิม [รูปอ้างอิง](../../../assets/images/characters/worker/happy.png) · [ต้นฉบับ](../../../assets/images/characters/worker/focused.png) · [ไฟล์เกม](../../../game/images/characters/worker/focused.webp)

[ภาพจากเกม](../../briefs/previews/board-worker-reactions.webp) เรียงจากซ้ายไปขวา ตั้งใจ ดีใจ กังวล และตกใจ

<details>
<summary>พรอมป์สำหรับสีหน้าตั้งใจ</summary>

```text
Create a face-only expression edit of the attached original Salary Survivor character sprite in Wayu Arts basic-style. Preserve the exact same young Thai worker identity, scale, three-quarter direction, placement on the canvas, silhouette, oversized short wavy dark hair, mint rolled-sleeve collared shirt, belt, cheeks, right hand with a simple black phone, raised left hand, thick warm charcoal contours and pastel colors. Keep the existing full half-body framing and generous transparent padding around it. Change only the eyebrows, eyes, and mouth: replace the eyes-closed celebratory smile with black dot eyes looking slightly towards the phone, gently level neutral eyebrows, and a tiny relaxed closed-mouth line with at most a hint of a smile. The emotion is attentive and calmly focused on getting through an ordinary workday. Avoid worry, arc-smile eyes, exaggerated frown, blush changes, punctuation, motion marks, text, shadow outside the character or new props. Give the sprite the same lighting and line weight as the reference. Genuine transparent background across the entire canvas wherever there is no character, including the gap between the arms and the torso. One cutout only, portrait canvas matching the original aspect ratio.
```

</details>
