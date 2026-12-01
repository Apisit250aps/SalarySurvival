# SS-SFX · เงินและการ์ด

เสียงเงินและการ์ดบางคิวยังใช้ synth ต้นแบบ ส่วนเสียงปุ่มและ Splash มีไฟล์ใช้งานแล้ว จุดเรียกอยู่ที่ [คิวเสียง](../../../game/stories/salary_assets.rpy) และ [ฉาก](../../../game/stories/salary_cinematics.rpy)

| ชื่อ | จุดเล่น | Prompt เฉพาะคิว |
| --- | --- | --- |
| credit | เงินเดือนเข้า หรือได้เงินจากความสามารถ | Three notes rising quickly with a short rounded digital chime, gentle and bright. |
| debit | บิลในฉากเปิด หรือจ่ายเงินจริงในเกม | Two short descending soft digital notes, last note dry, distinguishable from credit at low volume. |
| select | คิวเลือกเหตุการณ์และวิกฤตของต้นแบบ | A single short, soft mechanical click with a clean onset. |
| draw | เพิ่มการ์ดบนสนาม | One quick paper slide ending in a light corner tap, dry close foley. |
| shuffle | เอนจินสับกอง | A compact flutter of stiff playing cards settling, slightly longer than a draw. |
| effect | เริ่มใช้ความสามารถ | A small two-note mallet lift, clear onset with no tail longer than a card turn. |
| destroy | การ์ดถูกกำจัด | One short softened paper tear with a low thump, no crackling tail. |
| pass | ผ่านเหตุการณ์หรือวิกฤต | Three short warm plucked notes rising and landing gently. |
| fail | แพ้เหตุการณ์หรือเริ่มฉาก Game Over | A small falling two- or three-note motif, subdued and wry. |
| week | ผ่านสัปดาห์ | A paper calendar flip with one warm resolving note. |

สร้างเป็นไฟล์แยก one-shot ไม่มีเสียงพูด เพลง แบรนด์ หรือ ambience แยก WAV 48 kHz 24-bit mono ใน `assets/audio/_masters/sfx/<cue>.wav` และส่งออก Ogg Vorbis ที่ `game/audio/sfx/<cue>.ogg` ความยาวประมาณ 0.08–0.6 วินาทีตามประเภท ตรวจ Opening ให้แยกเงินเข้าและออกได้ตั้งแต่เสียงแรกและตรวจการกดจั่วติดกันว่าเสียงไม่บวม ระดับเสียงอยู่ในตัวเลื่อน Sound Volume ของเกม

## เสียงปุ่มและเสียงเปิดเกม

ใช้เสียงสังเคราะห์ต้นฉบับแบบ one-shot ที่ระดับต่ำ เก็บ [WAV 48 kHz mono](../../../assets/audio/_masters/sfx/) และใช้ [Ogg Vorbis](../../../game/audio/sfx/) ในเกม

| คิว | จุดเล่น | ความยาว | ระดับ peak หลังถอดรหัส |
| --- | --- | ---: | ---: |
| `ui-click` | ปุ่มเมนูและคำสั่งทั่วไป | 0.07 วิ | −29.0 dBFS |
| `difficulty-easy` | พรีวิวเด็กจบใหม่ เสียง E4 | 0.18 วิ | −28.0 dBFS |
| `difficulty-normal` | พรีวิวมนุษย์เงินเดือน เสียง G4 | 0.18 วิ | −27.9 dBFS |
| `difficulty-hard` | พรีวิวระดับยาก เสียง B4 | 0.18 วิ | −28.0 dBFS |
| `difficulty-expert` | พรีวิวเสาหลักของบ้าน เสียง E5 | 0.18 วิ | −28.0 dBFS |
| `splash` | Splash ตอนเปิดแอป เสียง F4–A4–G4 | 1.06 วิ | −25.0 dBFS |

เล่นคลิกเฉพาะตอนกด คำสั่งที่มีคิวอยู่แล้ว เช่น จั่วการ์ดหรือจ่ายเงิน ใช้คิวของเหตุการณ์นั้นโดยตรง คุมระดับด้วย Sound Volume
