# SS-MUS · เพลงตามช่วงเดือน

สร้างใน ElevenLabs Music v2.5 แบบ Instrumental เมื่อ 1 ธันวาคม 2026 ใช้ใน [คิวเสียง](../../../game/stories/salary_assets.rpy) ระบุ motif F4–A4–G4 ในพรอมป์ของทั้งชุดและเปลี่ยนจังหวะหรือเครื่องดนตรีตามแรงกดดัน ธีมเมนูเล่นจากหน้าแรกถึงหน้าพรีวิวความยาก และเฟดออกเมื่อเข้าสู่ฉากแจ้งเงินเดือน เพลงสัปดาห์แรกเริ่มในฉากเช้าวันแรก จากนั้นเปลี่ยนตามสัปดาห์ และเปลี่ยนเข้าเพลงวิกฤตเมื่อเปิดการเลือกวิกฤต เพลงชนะและเกมโอเวอร์เล่นครั้งเดียวในฉากจบ

| คิว | ชื่อใน ElevenLabs | ความยาวในเกม | LUFS-I | dBTP |
| --- | --- | ---: | ---: | ---: |
| `main-menu` | Sunrise Budgeting | 41.75 วิ | −27.99 | −14.43 |
| `week-01` | Kitchen Table Balance | 43.26 วิ | −24.01 | −11.07 |
| `week-02` | Week Two Budget Loop | 43.23 วิ | −24.01 | −11.26 |
| `week-03` | Tight Week Three | 43.80 วิ | −24.00 | −10.62 |
| `week-04` | Week Four Holdout | 44.76 วิ | −24.02 | −9.59 |
| `crisis` | Month-End Loop | 44.38 วิ | −23.68 | −6.15 |
| `victory` | Payday Relief | 12.00 วิ | −23.99 | −10.61 |
| `game-over` | Final Ledger | 12.00 วิ | −23.95 | −11.89 |

เก็บ [WAV ต้นฉบับ 48 kHz 16-bit stereo](../../../assets/audio/_masters/music/) ตามที่ ElevenLabs ส่งออก ต้นฉบับธีมเมนูยาว 43 วินาที เพลงวนตามช่วงเดือนยาว 45 วินาที และเพลงฉากจบยาว 12 วินาที ส่งออก [Ogg Vorbis 48 kHz stereo](../../../game/audio/music/) สำหรับเกม เพลงวนตัดช่วงท้ายที่เบาลงและซ้อนต้นกับท้ายประมาณ 0.24–0.32 วินาที ตั้งเป้าระดับธีมเมนูที่ −28 LUFS-I และเพลงตามช่วงเดือนที่ −24 LUFS-I เพื่อเหลือพื้นที่ให้เสียงแจ้งเตือนและเสียงการ์ด ตารางวัดจากไฟล์ Ogg ที่ถอดรหัสแล้วด้วย FFmpeg `loudnorm`

## พรอมป์ที่ใช้

### main-menu

> Instrumental main menu score for the original Thai slice-of-life deck-building game Salary Survivor. A warm quiet Bangkok apartment at sunrise, calm and faintly playful. A restrained rounded electric piano and soft muted nylon guitar play an original three-note F4–A4–G4 motif over very light brushes and soft bass, 90 BPM, 4/4. Low density, no vocals, speech, sharp bells, notification sounds, abrupt stingers or dramatic percussion. Begin with a clear soft downbeat and sustain a steady loop-ready groove with compatible beginning and ending harmony, avoiding any grand ending or fade. Leave room for tiny UI clicks.

### week-01

> Instrumental game score for Salary Survivor. Quiet Bangkok morning, budgeting at a kitchen table. Original three-note motif F4–A4–G4 in a warm muted electric piano, soft brushed drums and rounded bass, 88 BPM. Sparse, playful chamber lo-fi, no vocals, no notification-like chimes, leave space for card effects. Start on the groove immediately, stay steady, same harmony at beginning and end, no fade or final cadence, seamless repeat.

### week-02

> Instrumental Salary Survivor week two game underscore, quiet determination while planning the budget. Soft palm-muted nylon guitar plays a small original F4–A4–G4 motif with brushed drums and rounded bass at 88 BPM; occasional muted electric piano. Cozy, sparse, low-key melodic texture. Steady loop-ready opening and end on matching harmony and tempo; no final cadence, fade, vocals, speech, or notification chimes.

### week-03

> Instrumental Salary Survivor week three game underscore, the money is getting tight. Sparse warm electric piano with an original F4–A4–G4 motif, small soft dry woodblock rhythm well behind the keys and gentle restrained bass at 88 BPM. Unhurried and spacious, little points of worry, no tension hit, vocals, speech, or notification-like shimmers. Immediate groove, end on matching harmony and tempo for repeat, no ending chord or fade.

### week-04

> Instrumental Salary Survivor week four game underscore, a restrained last-days-before-payday tension. Muted electric piano repeats an original F4–A4–G4 figure with a subtle chromatic passing chord and a quiet rounded bass pulse and brush at 88 BPM. Sparse and dry, no large impacts, vocals, speech or bright chimes. Begin and end on the same groove and harmony for an unobtrusive loop, no intro, ending cadence or fade.

### crisis

> Instrumental Salary Survivor end-of-month crisis cue. Soft tightly muted bass ostinato, spare brush taps, very short low electric piano accents using an original F4–A4–G4 motif. Around 96 BPM, forward but contained, low density and room for game sound effects. No big hits, suspense risers, vocals or speech. Groove from the first beat, same harmony at the end, no fade, no final chord, repeatable.

### victory

> Short instrumental victory ending for Salary Survivor. Warm expressive electric piano and muted nylon guitar play a compact original F4–A4–G4 motif, answer it with a soft resolving chord and let its tail decay naturally. The relief of making it to payday, modest and human. A single self-contained ending, no loop, no speech, no vocals, no bright notification chimes.

### game-over

> Short instrumental game-over ending for Salary Survivor. A gentle worn electric piano alone plays a small original F4–A4–G4 motif with a soft unresolved variation and natural dry tail. Warm and a little rueful, leaving space for quiet dialogue. A single self-contained ending, no loop, no speech, no voices, no dramatic hit.
