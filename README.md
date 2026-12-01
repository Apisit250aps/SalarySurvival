# Salary Survivor · สิ้นเดือนสิ้นใจ

เกม solo deck-building สำหรับ Ren’Py 8.6.1 จัดงบมนุษย์เงินเดือน รับมือเหตุการณ์ในชีวิตประจำวัน แล้วผ่านวิกฤตสองใบก่อนวันเงินเดือนออก

## เล่นและ build

ใน Ren’Py Launcher เลือกโปรเจกต์ `SalarySurvival` แล้วกด **Launch Project** จากเมนูของเกม กด **เริ่มเกมใหม่** เลือกระดับความยาก และกดผ่านฉากเปิด เมื่อต้องการหยุด ให้กด **บันทึก** บนแถบด้านบน

จากรากโปรเจกต์ ถ้า SDK อยู่ที่โฟลเดอร์แม่ รันได้ดังนี้

```sh
../renpy.sh "$PWD"
../renpy.sh "$PWD" lint
../renpy.sh ../launcher distribute "$PWD" --package mac --dest ../SalarySurvival-0.1.0-dists
```

ถ้า SDK อยู่ที่อื่น ให้แทน `../renpy.sh` และ `../launcher` ด้วยพาธของ SDK นั้น ชื่อ executable และแพ็กเกจใช้ `SalarySurvival` ส่วนชื่อหน้าต่างใช้ `Salary Survivor`

## พัฒนา

```sh
python3 -m unittest discover -s tests
../renpy.sh "$PWD" test salary --report-detailed
python3 game/core/scripts/simulate.py --runs 1000 --seed 20261201
```

- [กติกา](docs/game-rules.md) และ [ทะเบียนการ์ด](docs/card-catalog.md)
- [เอนจินและข้อมูล](docs/architecture.md) และ [ผลทดสอบ](docs/implementation-progress.md)
- [คู่มือผลิตภาพและเสียง](productions/README.md) และ [ที่เก็บต้นฉบับ](assets/README.md)
