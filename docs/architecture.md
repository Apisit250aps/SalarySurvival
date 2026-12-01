# Architecture

| ส่วน | หน้าที่ |
| --- | --- |
| [salary/model.py](../game/python-packages/salary/model.py) | นิยามการ์ดแบบอ่านอย่างเดียว instance ที่ย้ายโซนได้ และ state ของ run |
| [salary/content.py](../game/python-packages/salary/content.py) | โหลดและตรวจ catalog จาก JSON ด้วย filesystem หรือ `renpy.file` |
| [salary/engine.py](../game/python-packages/salary/engine.py) | แหล่งคำสั่ง สุ่มกอง เงิน คำนวณพลัง ผลเหตุการณ์ สัปดาห์ และคะแนน |
| [salary/effects.py](../game/python-packages/salary/effects.py) | Registry ของ active effects และ state สำหรับเลือกเป้าหมาย จั่ว และเรียง |
| [script.rpy](../game/script.rpy) และ [screens](../game/screens) | เปลี่ยนจากฉากไป gameplay แปลงปุ่มเป็นคำสั่ง และแสดงสถานะ |
| [stories](../game/stories) | บทพูด ฉาก คิวเสียง และพาธ asset ที่เลือกใช้เมื่อมีไฟล์ |
| [simulate.py](../tools/simulate.py) | เรียก command boundary เดียวกับในเกมด้วยกลยุทธ์ที่เลือก |

## ความคงตัวของ run

- จั่วจากหัว list ดัชนี 0 ใบหนึ่งมี `instance_id` เดียวและอยู่ได้หนึ่ง zone ตัวตรวจ `validate()` ใช้ตรวจโซน เงิน การนับเหตุการณ์ และสถานะกำจัด
- การสุ่มใช้ `random.Random` และเก็บ state เฉพาะ run การเปิดหน้าจออ่าน state อย่างเดียว
- Ren’Py บันทึกเอนจินจากตัวแปร `default salary_game` พร้อม state ของเอฟเฟกต์และลำดับกอง หลังโหลดตรวจ invariant และคืนเพลงตามช่วงที่เล่น ปิด rollback ใน Prototype
- คำสั่งคืน success, error code, ข้อความ, การเปลี่ยน phase/เงิน และ events ที่เพิ่ม เหตุการณ์มีเลขลำดับ แหล่ง เป้าหมาย และข้อมูลประกอบ
- JSON เป็นแหล่งค่าตั้งเกมและเนื้อหา ค่าที่ใช้อยู่ถูกเก็บเป็นส่วนหนึ่งของ run ที่บันทึกไว้ การเปลี่ยน catalog มีผลกับ run ใหม่
