# Salary Survivor · สิ้นเดือนสิ้นใจ

เกม solo deck-building สำหรับ Ren’Py 8.6.1 จัดงบมนุษย์เงินเดือน รับมือเหตุการณ์ในชีวิตประจำวัน แล้วผ่านวิกฤตสองใบก่อนวันเงินเดือนออก

## เล่นและ build

ใน Ren’Py Launcher เลือกโปรเจกต์ `SalarySurvival` แล้วกด **Launch Project** จากเมนูของเกม กด **เริ่มเกมใหม่** เลือกระดับความยาก และกดผ่านฉากเปิด เมื่อต้องการหยุด ให้กด **บันทึก** บนแถบด้านบน

จากรากโปรเจกต์ ถ้า SDK อยู่ที่โฟลเดอร์แม่ รันได้ดังนี้

```sh
../renpy.sh "$PWD"
../renpy.sh "$PWD" lint
../renpy.sh ../launcher distribute "$PWD" --package mac
```

ถ้า SDK อยู่ที่อื่น ให้แทน `../renpy.sh` และ `../launcher` ด้วยพาธของ SDK นั้น ชื่อ executable และแพ็กเกจใช้ `SalarySurvival` ส่วนชื่อหน้าต่างใช้ `Salary Survivor`

### บิลด์เว็บ

รันคำสั่งนี้จากรากโปรเจกต์เพื่อบิลด์ Web พร้อมแถบโหลดของ Salary Survivor ถ้า SDK อยู่ที่อื่นให้ระบุ `--sdk` ตามด้วยพาธไปยังโฟลเดอร์ SDK

```sh
python3 game/core/scripts/build_web.py --destination ../SalarySurvival-web
```

สคริปต์เรียก Web build ของ Ren’Py แล้วใส่ [ธีมแถบโหลดและหน้ากรอกข้อความ](game/core/scripts/web_theme.css) ลงใน HTML และแพ็กใหม่เป็น `../SalarySurvival-web.zip` แถบใช้ความคืบหน้าที่ Ren’Py รายงานและวางใต้ข้อความใน [ภาพกำลังโหลดของเกม](web-presplash.webp) เบราว์เซอร์ซ่อนชุดโหลดเมื่อ Ren’Py วาดเฟรมแรกเสร็จ การกด Build ใน Launcher โดยตรงจะใช้แถบโหลดและหน้ากรอกมาตรฐานของ SDK

เปิดบิลด์ในเบราว์เซอร์ด้วย `python3 -m http.server --bind 127.0.0.1 --directory ../SalarySurvival-web 8042` แล้วเข้า `http://127.0.0.1:8042/`

## เวอร์ชันและชื่อเกม

แก้ `version` ใน [game/app_config.json](game/app_config.json) แล้วปิดและเปิดโปรแกรมใหม่ หรือสั่งบิลด์ใหม่ Ren’Py ใช้เลขนี้ในหน้า About ชื่อไฟล์บิลด์เดสก์ท็อป และเลขเวอร์ชันของแอป Android กับโปรเจกต์ Xcode ที่สร้างใหม่ ไฟล์นี้ยังเก็บ `name` สำหรับชื่อเกมใน Ren’Py และ `build_name` สำหรับชื่อไฟล์บิลด์และ executable

สำหรับโปรเจกต์ Xcode ที่สร้างไว้แล้ว ให้กด **Update Xcode Project** ใน Ren’Py Launcher เพื่ออัปเดตไฟล์เกม จากนั้นใช้คำสั่งนี้เพื่อคัดลอกเลขเวอร์ชันไปที่ `Info.plist` ก่อนบิลด์ใน Xcode แก้พาธท้ายคำสั่งให้ตรงกับโปรเจกต์ของคุณ

```sh
python3 game/core/scripts/sync_ios_version.py ../IOS/SalarySurvival/Info.plist
```

## พัฒนา

```sh
python3 -m unittest discover -s tests
../renpy.sh "$PWD" test salary --report-detailed
python3 simulate.py
```

### ตัวจำลองที่เรียนจากการเล่น

ติดตั้ง dependencies จากรากโปรเจกต์บน macOS หรือ Linux [ไฟล์กำหนดเวอร์ชัน](game/core/scripts/requirements.txt)

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r game/core/scripts/requirements.txt
```

`python3 simulate.py` ใช้ Python ใน `.venv` อัตโนมัติและเปิดหน้าโปรแกรมสำหรับเลือกดูกราฟสรุปและกราฟรายระดับจากรอบก่อนหน้า กด **Simulate** เพื่อตั้งค่า แล้วกด **เริ่มจำลอง** เมื่อพร้อม ค่าเริ่มต้นคือจำลอง 100 เกมต่อระดับและ train จากประวัติ ถ้าเว้น Seed ว่าง ระบบจะสุ่ม seed ใหม่เมื่อกดเริ่ม

เมื่อรอบใหม่เสร็จ ผลจะเพิ่มในประวัติและเปิดแท็บ **ภาพรวม** แสดงอัตราชนะ เงิน และการไปถึงแต่ละช่วง แท็บ **คำสั่งและการ์ด** แสดงความถี่ โปรแกรมสร้างกราฟสรุปจาก log ของรอบเก่าเมื่อเปิดดู และอ่านกราฟรายระดับที่เก็บไว้เดิมได้

ตั้งค่าล่วงหน้าให้หน้าต่างได้ด้วยอาร์กิวเมนต์ หรือใช้ `--headless` เพื่อเริ่มรันทันทีในเทอร์มินัล

```sh
python3 simulate.py --difficulty normal --runs 100 --strategy learned --train --seed 20261202
python3 simulate.py --train-only
python3 simulate.py --evaluate --difficulty normal --runs 100 --baseline deck_thinning
python3 simulate.py --headless --difficulty normal --runs 1000 --seed 20261201
```

- `.simulation/decisions.csv` เก็บสถานะและตัวเลือกก่อนตัดสินใจ คำสั่งที่ใช้ ผลทันที และเลขแถวสถานะถัดไปในเกมเดียวกัน `.simulation/episodes.csv` เก็บผลจบเกมและที่มาของข้อมูล การจำลองเพิ่มข้อมูลท้ายไฟล์ทุกครั้ง รวมถึงการประเมิน
- `.simulation/episode_stats.csv` เก็บสถิติรายเกมแยกตามรอบทดสอบ เช่น เงินเข้า เงินที่ใช้ เงินเหลือ คำสั่งที่ใช้และที่มีให้เลือก การ์ดที่จั่วกับเหตุการณ์ที่เปิดเจอ และความสามารถที่เริ่มทำงาน รายงานสรุปความถี่แยกตามระดับและกลยุทธ์
- การ train ใช้ Fitted Q Iteration กับ Extra Trees เรียนจากเกมที่เล่นจบและใช้กติกาตรงกับโมเดล เก็บโมเดลล่าสุดที่ `.simulation/model.joblib` และเก็บ seed ไว้ในประวัติเพื่อรันซ้ำ
- การประเมินให้โมเดลและกลยุทธ์เดิมเล่น seed ชุดเดียวกันโดยปิดการสุ่มสำรวจ ประมาณ 20% ของ seed ถูกกันไว้สำหรับประเมินตั้งแต่ตอนเก็บข้อมูล เทอร์มินัลแสดงผลแบบข้อความและเก็บรายละเอียดใน `summary.log`
- ผลแต่ละรอบอยู่ใน `.simulation/runs/YYYY-MM-DD/HH-MM-SS-microseconds_โหมด/` ตามเวลาเริ่มรันของกรุงเทพฯ ไฟล์ `summary.png` เป็นภาพรวม และ `activity.png` เป็นกราฟคำสั่งและการ์ดเมื่อมีข้อมูล ส่วน `plots/` เก็บกราฟรายสัปดาห์แยกตามระดับ
- หน้าต่างต้องใช้ Python ที่มี Tkinter ใช้ `--headless` สำหรับรันผ่านเทอร์มินัล และเพิ่ม `--no-plots` เมื่อต้องการผลสรุปเป็นข้อความอย่างเดียว

- [กติกา](docs/game-rules.md) และ [ทะเบียนการ์ด](docs/card-catalog.md)
- [เอนจินและข้อมูล](docs/architecture.md) และ [ผลทดสอบ](docs/implementation-progress.md)
- [คู่มือผลิตภาพและเสียง](productions/README.md) และ [ที่เก็บต้นฉบับ](assets/README.md)
