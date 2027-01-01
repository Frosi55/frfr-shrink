# FrFr Shrink

Shrinks videos to the size you want so you can send them on Discord or WhatsApp.

English and Arabic interface, light and dark mode.

[العربية](#بالعربي)

## Download

Get `FrFrShrink.exe` from the [latest release](../../releases/latest) and run it. Nothing to install. The exe is not code-signed, so SmartScreen may warn you the first time: click **More info** then **Run anyway**.

## How it works

1. Pick the size: Discord 10 MB, WhatsApp 16 MB, or any number you type.
2. Drag videos into the app or choose them from your PC.
3. The smaller video is saved next to the original. The original stays as it is.

Everything happens on your PC. Nothing is uploaded.

## Limits

- The longer the video, the lower its quality at the same size. If it is far too long, the app tells you instead of making a ruined video.
- The first video takes a few extra seconds, because the app unpacks FFmpeg once into its data folder.
- HDR videos are converted to normal colors.

## FFmpeg

The app runs [FFmpeg](https://ffmpeg.org) as a separate program, licensed under GPL v3. The licence text is in `assets/FFmpeg-LICENSE.txt`. The version used is the full build from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/), which links to the source code.

## Build from source

FFmpeg is too large for the repository, so it is not included with the code. Put `ffmpeg.exe` in the `vendor` folder before building.

```powershell
.\build.ps1
```

The exe ends up in `dist\FrFrShrink.exe` with its SHA-256 next to it.

Tests:

```powershell
.\.venv\Scripts\python -m unittest discover -s tests
```

---

<div dir="rtl">

## بالعربي

برنامج ويندوز يصغّر المقاطع للحجم اللي تبيه عشان تقدر ترسلها في ديسكورد أو واتساب.

الواجهة عربي وإنجليزي، وفيها وضع فاتح وداكن.

### التحميل

نزّل `FrFrShrink.exe` من [آخر إصدار](../../releases/latest) وشغّله، ما يحتاج تثبيت. الملف مو موقّع، فممكن SmartScreen ينبهك أول مرة: اضغط **More info** وبعدها **Run anyway**.

### كيف يشتغل

1. اختر الحجم: ديسكورد 10 ميقا، أو واتساب 16 ميقا، أو أي رقم تكتبه.
2. اسحب المقاطع داخل البرنامج أو اخترها من جهازك.
3. المقطع المصغّر ينحفظ جنب الأصلي. الأصلي يبقى مثل ما هو.

كل شي يصير في جهازك وما ينرفع شي للإنترنت.

### حدوده

- كل ما طال المقطع نقصت جودته على نفس الحجم. وإذا كان طويل مرة يقول لك بدل ما يطلع مقطع خربان.
- أول مقطع تصغّره ياخذ ثواني زيادة، لأن البرنامج يفك FFmpeg مرة وحدة في مجلد بياناته.
- مقاطع HDR تتحول لألوان عادية.

### FFmpeg

البرنامج يشغّل [FFmpeg](https://ffmpeg.org) كبرنامج منفصل، وهو برخصة GPL v3. نص الرخصة في `assets/FFmpeg-LICENSE.txt`، والنسخة المستخدمة هي full build من [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) وفيها روابط الكود المصدري.

### البناء

ملف FFmpeg كبير على مستودع GitHub، فهو مو موجود مع الكود. حط `ffmpeg.exe` في مجلد `vendor` قبل البناء.

```powershell
.\build.ps1
```

والاختبارات:

```powershell
.\.venv\Scripts\python -m unittest discover -s tests
```

</div>
