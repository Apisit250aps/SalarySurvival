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
