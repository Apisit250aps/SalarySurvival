# SS-SFX · เงินและการ์ด

สถานะบรีฟฉบับร่าง มีเสียง synth ชั่วคราวให้ทดสอบจังหวะแล้ว จุดเรียกอยู่ที่ [คิวเสียง](../../../game/stories/salary_assets.rpy) และ [ฉาก](../../../game/stories/salary_cinematics.rpy)

| ชื่อ | จุดเล่น | Prompt เฉพาะคิว |
| --- | --- | --- |
| credit | เงินเดือนเข้า หรือได้เงินจากความสามารถ | Three notes rising quickly with a short rounded digital chime, gentle and bright. |
| debit | บิลในฉากเปิด หรือจ่ายเงินจริงในเกม | Two short descending soft digital notes, last note dry, distinguishable from credit at low volume. |
| select | เลือกเหตุการณ์หรือวิกฤตสำเร็จ | A single short, soft mechanical click with a clean onset. |
| draw | เพิ่มการ์ดบนสนาม | One quick paper slide ending in a light corner tap, dry close foley. |
| shuffle | เอนจินสับกอง | A compact flutter of stiff playing cards settling, slightly longer than a draw. |
| effect | เริ่มใช้ความสามารถ | A small two-note mallet lift, clear onset with no tail longer than a card turn. |
| destroy | การ์ดถูกกำจัด | One short softened paper tear with a low thump, no crackling tail. |
| pass | ผ่านเหตุการณ์หรือวิกฤต | Three short warm plucked notes rising and landing gently. |
| fail | แพ้เหตุการณ์หรือเริ่มฉาก Game Over | A small falling two- or three-note motif, subdued and wry. |
| week | ผ่านสัปดาห์ | A paper calendar flip with one warm resolving note. |

สร้างเป็นไฟล์แยก one-shot ไม่มีเสียงพูด เพลง แบรนด์ หรือ ambience แยก WAV 48 kHz 24-bit mono ใน `assets/audio/_masters/sfx/<cue>.wav` และส่งออก Ogg Vorbis ที่ `game/audio/sfx/<cue>.ogg` ความยาวประมาณ 0.08–0.6 วินาทีตามประเภท ตรวจ Opening ให้แยกเงินเข้าและออกได้ตั้งแต่เสียงแรกและตรวจการกดจั่วติดกันว่าเสียงไม่บวม ระดับเสียงอยู่ในตัวเลื่อน Sound Volume ของเกม
