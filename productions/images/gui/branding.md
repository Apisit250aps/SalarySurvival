# ไอคอนและชื่อเกม Salary Survivor

ใช้ Wayu Arts `basic-style` ให้เข้ากับภาพการ์ดและเมนูเดิม ใช้รูปการ์ดกับกระเป๋าเงินเป็นภาพจำของเกม และใช้ชื่อภาษาอังกฤษสองบรรทัดเป็นตัวอักษรหลักในเมนูและฉากเปิด

| ชิ้นงาน | ต้นฉบับ ImageGen | ไฟล์ใช้งาน |
| --- | --- | --- |
| ไอคอนแอป | [PNG 1254 × 1254 มีอัลฟา](../../../assets/images/gui/salary-app-icon.png) | [PNG 512 × 512](../../../game/images/gui/salary-app-icon.png) สำหรับหน้าต่างและ Splash |
| ไอคอน Android | การ์ดและกระเป๋าเงินจากต้นฉบับไอคอนเดียวกัน | [Foreground PNG โปร่งใส](../../../android-icon_foreground.png) และ [Background PNG ทึบ](../../../android-icon_background.png) ขนาด 432 × 432 สำหรับ Adaptive Icon |
| ไอคอน macOS | ต้นฉบับไอคอนเดียวกัน | [ICNS](../../../icon.icns) ขนาดสูงสุด 1024 × 1024 |
| ไอคอน Windows | ต้นฉบับไอคอนเดียวกัน | [ICO](../../../icon.ico) ขนาด 16, 24, 32, 48, 64, 128 และ 256 |
| ไอคอน iOS | ต้นฉบับไอคอนเดียวกัน | [PNG 1024 × 1024 แบบ RGB](../../../ios-icon.png) ที่รากโปรเจกต์สำหรับสร้าง AppIcon ใน Xcode |
| ไอคอน Web | ไอคอนหน้าต่างและ Splash | [PNG 512 × 512](../../../web-icon.png) สำหรับไอคอนหน้าเว็บและ PWA |
| ภาพชื่อเกม | [PNG 1536 × 1024 มีอัลฟา](../../../assets/images/gui/salary-wordmark.png) | [WebP 1152 × 499 มีอัลฟา](../../../game/images/gui/salary-wordmark.webp) ตัดขอบว่างและย่อสำหรับใช้ในเกม |

[ฉากเปิด](../../../game/stories/salary_splash.rpy) ใช้ไอคอนและภาพชื่อเกมบนพื้นกรมท่า เล่นก่อนเข้าเมนูตอนเปิดแอปประมาณ 2.1 วินาที กดคลิกหรือปุ่มยืนยันเพื่อข้ามได้ [เมนูหลัก](../../../game/screens/salary_menu.rpy) ใช้ภาพชื่อเกมที่ลอยขึ้นลงเบา ๆ เหนือปุ่มทั้งสี่

## บิลด์ Android, Web และ Windows

Ren’Py อ่านไฟล์ไอคอนจากรากโปรเจกต์ เลเยอร์ Android ใช้พื้นกรมท่าเต็มภาพและจัดสัญลักษณ์ไว้กลางภาพเพื่อให้เห็นทั้งการ์ดเมื่อ Launcher ครอบเป็นวงกลม เมื่อบิลด์ Web ตัว Launcher ใช้ `web-icon.png` สร้างไอคอนตามขนาดของ PWA และฝัง `icon.ico` ในไฟล์ `.exe` เมื่อบิลด์ Windows

### ภาพกำลังโหลดของ Android, Windows และ macOS

ตอนบิลด์ Android ตัวบิลด์ของ Ren’Py ใช้ [android-presplash.png](../../../android-presplash.png) ที่รากโปรเจกต์ ถ้าไม่มีไฟล์นี้ จะใช้ภาพมาตรฐานของ Ren’Py แทน [ต้นฉบับ](../../../assets/images/gui/android-presplash.png) เป็น PNG ขนาด 1920 × 1080 ที่เรนเดอร์จาก Ren’Py โดยไม่ได้ใช้ ImageGen องค์ประกอบมีดังนี้

- พื้นกรมท่า `#122938`
- ไอคอน 206 × 206 และภาพชื่อเกม 520 × 225 ที่ตำแหน่งเดียวกับ[ฉากเปิด](../../../game/stories/salary_splash.rpy) จึงต่อจากภาพโหลดเข้าแอนิเมชันได้โดยภาพไม่กระโดด
- ข้อความ "กำลังโหลดเกม..." ฟอนต์ Itim ขนาด 36 สี `#f4ead6`

Android วางภาพไว้กลางจอโดยไม่บิดสัดส่วน แล้วระบายพื้นที่ที่เหลือด้วยสีของพิกเซลมุมซ้ายบน ภาพนี้จึงเต็มจอทุกสัดส่วน ถ้าแก้ภาพ ให้มุมซ้ายบนยังเป็นสีพื้นเรียบ

บน Windows และ macOS Ren’Py แสดง [game/presplash.png](../../../game/presplash.png) เป็นหน้าต่างเล็กกลางจอระหว่างโหลด ไฟล์นี้ย่อจากต้นฉบับเดียวกันเหลือ 960 × 540 ถ้าแก้ต้นฉบับ ให้ส่งออกทั้งสองไฟล์ใหม่ เช่น `sips -z 540 960 assets/images/gui/android-presplash.png --out game/presplash.png` Web ใช้ [web-presplash.webp](../../../web-presplash.webp) และ iOS ใช้ Launch Image ในหัวข้อบิลด์ iOS

แพ็กเกจ Android 0.3.2 รอบงานภาพก่อนแก้การวาดฉากเต็มจอใช้ `versionCode 1796479796` ตรวจลายเซ็นว่าตรงกับ APK เดิม และตรวจ `assets/android-presplash.png` ใน APK ว่าตรงกับไฟล์ภาพในโปรเจกต์ ส่วนชุดเดสก์ท็อป `market.zip` มี `game/presplash.png` ตรงกับไฟล์ส่งออก การตรวจรอบนี้ครอบคลุมไฟล์ในแพ็กเกจ การเปิดแอปบนเครื่องจริงยังรอตรวจ

### ขนาดจอทุกแพลตฟอร์ม

ตอนเปิดเกม เกมอ่านสัดส่วนจอแล้วตั้งพื้นที่วาดให้ตรงกับจอ UI จัดวางในกรอบ 1920 × 1080 ตรงกลาง ส่วนฉากหลังแบบภาพขยายให้เต็มพื้นที่วาด ดูโค้ดได้ที่ `salary_canvas_size`, `salary_bleed` และ `salary_backdrop` ใน [gui.rpy](../../../game/gui.rpy)

| แพลตฟอร์ม | อ่านขนาดจาก | ตัวอย่างพื้นที่วาด |
| --- | --- | --- |
| Android, iPhone | ขนาดจอ บังคับเป็นแนวนอน | 19.5:9 ได้ 2340 × 1080 ด้านข้างที่ขยายออกไปรองรับรอยบากกล้องด้วย |
| iPad | ขนาดจอ บังคับเป็นแนวนอน | 4:3 ได้ 1920 × 1440 และ 10:7 ได้ 1920 × 1344 |
| Windows, macOS | ขนาดจอหลัก | 16:9 ได้ 1920 × 1080, Mac 16:10 ได้ 1920 × 1200 และจอ ultrawide ได้สูงสุด 2560 × 1080 |
| Web | ขนาดหน้าต่างเบราว์เซอร์ | ตามหน้าต่างตอนเปิดเกม |

- ความกว้างสูงสุด 2560 (21:9) และความสูงสูงสุด 1440 (4:3) ถ้าจอเกินจากนี้จะมีขอบสีกรมท่า `#0a1422`
- ถ้าย่อหรือขยายหน้าต่างหลังเปิดเกม ขนาดพื้นที่วาดไม่เปลี่ยน ส่วนที่เหลือจะเป็นขอบสีกรมท่าเดียวกัน
- ฉากหลังใช้ภาพคมผืนเดียวแบบ cover โดยรักษาสัดส่วน iPad 4:3 ครอปด้านซ้ายและขวา ส่วน iPhone 19.5:9 ครอปด้านบนและล่าง
- สีพื้น ฉากมืดตอนเปิดหน้าต่าง และเงาของฉากเหตุการณ์ใช้ `salary_bleed` ขยายเต็มจอ
- ภาพย่อในเซฟเก็บตามสัดส่วนพื้นที่วาด สูง 216 ช่องเซฟครอปตรงกลางให้เป็น 16:9 เซฟที่ซิงก์ข้ามอุปกรณ์จึงไม่ถูกบีบ

ใช้ภาพฉาก 1920 × 1080 และจัดวัตถุสำคัญไว้ภายในพื้นที่กลางประมาณ 1440 × 880 พิกเซลสำหรับจอทั้งสองสัดส่วน ตรวจจอจำลองด้วย `SALARY_CANVAS_SIZE=1920x1440` หรือ `SALARY_CANVAS_SIZE=2340x1080`

## บิลด์ iOS

กด **Update Xcode Project** จากเมนู iOS ของ Ren’Py เพื่อให้ Launcher สร้างภาพใน `Media.xcassets/AppIcon.appiconset` จาก `ios-icon.png` จากนั้นบิลด์โปรเจกต์ใน Xcode

เมื่อสร้างโปรเจกต์ Xcode ใหม่ ให้คัดลอก [พื้นหลัง](../../../assets/images/gui/ios-launch-background.png) เป็น `LaunchImage-background.png` และคัดลอก [ภาพไอคอนกับชื่อเกม](../../../assets/images/gui/ios-launch-foreground.png) เป็น `LaunchImage-foreground.png` ที่รากโปรเจกต์ Xcode ทั้งสองภาพใช้ใน Launch Storyboard ของ iOS ก่อนเข้า Splash แบบเคลื่อนไหวใน Ren’Py

## พรอมป์ที่ใช้จริงใน ImageGen

### ไอคอน

```text
Create a single square launcher icon asset for the original Thai slice-of-life solo deck-building game Salary Survivor. Wayu Arts basic-style: bold smooth dark-charcoal outlines, softly rounded shapes, playful handcrafted flat fills, minimal shading. The entire icon is one large deep slate-teal rounded square tile, centered, with a very slightly warm accent edge, occupying 90 percent of the 1:1 canvas. Inside the tile, draw one oversized tilted cream playing card with a mint-green wallet and a small warm golden coin emerging from the wallet, with at most one coral accent. The silhouette is very simple and readable at 16 × 16 and 32 × 32. Make the symbol fill around 68 percent of the tile. Use flat colors with high contrast: near-black ink #26313A, dark teal #18394C, cream #FFF4DD, mint #7FCDBB, gold #F7C978, coral #F4978E. The entire surrounding area outside the rounded square is true transparent alpha, with no white canvas or drop shadow outside the tile. Production icon, square composition. Absolutely no lettering, no numerals, no currency symbol, no captions, no logos, no watermark. One finished icon, not a collection, mockup or sheet.
```

ต้นฉบับจาก `exec-cf59dd6e-ba17-4731-8550-a7aef2dc48ea.png`

### ภาพชื่อเกม

```text
Create a transparent game title wordmark image for the original card game Salary Survivor. Exact only text: SALARY SURVIVOR. Put SALARY on the first row, SURVIVOR on the second, optically left-aligned, with the second line about 1.10 times the height and visibly wider. Large plump uppercase hand-lettered cream letters for SALARY and pale mint letters for SURVIVOR, a coherent retro illustrated board-game title. Wayu Arts basic-style: rounded corners, clean bold dark-charcoal keylines, restrained flat dark teal offset shadow contained to the letters, warm cream #FFF2DB and mint #84D2BD. Strong readable letters with fully open counters. Strong compact silhouette, slightly upbeat but composed, no excessive bend or slant. Only the two lines of English title itself, no objects, icons, ornaments, background tiles, outlines around the combined wordmark, decorations, taglines, Thai, extra copy, or watermark. True transparent alpha around and between the letters. The artwork should fill most of a wide 3:2 canvas with clear modest margins; one front-facing isolated wordmark to place above a main menu on a dark background. Spell exactly S A L A R Y then S U R V I V O R.
```

ต้นฉบับจาก `exec-ab0d7c73-a532-46c8-b7ec-0fcb49bbc5d0.png`
