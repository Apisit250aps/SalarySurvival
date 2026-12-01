# SS-MUS · เพลงตามช่วงเดือน

สถานะบรีฟฉบับร่าง เล่นจาก [คิวเสียง](../../../game/stories/salary_assets.rpy) ใช้ motif เดียวจากคอร์ดสั้นสามโน้ตและเปลี่ยนจังหวะหรือเครื่องดนตรีตามแรงกดดัน ให้เสียงจั่วและเสียงมือถืออยู่ด้านหน้า

| ไฟล์ | การเล่น | Prompt เฉพาะช่วง |
| --- | --- | --- |
| week-01 | วน 40–55 วิ | Light muted electric piano with sparse brush rhythm, playful morning budgeting. |
| week-02 | วน 40–55 วิ | Same motif on soft guitar and brushed percussion, slightly more deliberate rhythm. |
| week-03 | วน 40–55 วิ | Sparse electric piano with a restrained ticking texture, more room between notes. |
| week-04 | วน 40–55 วิ | Same motif over a light bass pulse, chromatic chord near the end, quiet tension. |
| crisis | วน 35–55 วิ | Tight muted bass and short accents, leave room for card cues, no dramatic impacts. |
| victory | เล่นครั้งเดียว 8–15 วิ | Warm compact reprise and a clean final chord with space for a notification. |
| game-over | เล่นครั้งเดียว 8–15 วิ | Gentle unresolved electric-piano reprise, dry ending with room for spoken dialogue. |

เก็บ WAV 48 kHz 24-bit stereo ที่ `assets/audio/_masters/music/<ชื่อ>.wav` และส่งออก Ogg Vorbis ที่ `game/audio/music/<ชื่อ>.ogg` ตรวจรอยต่อเพลงวนและทดสอบข้ามสัปดาห์ โหลดเกมในวิกฤต และเข้าสู่ฉากจบ โดยใช้ตัวเลื่อน Music Volume คุมระดับ
