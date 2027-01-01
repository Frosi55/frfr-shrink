const TEXT = {
  en: {
    nav: { shrink: 'Shrink' },
    safe: 'Your original video stays as it is. Everything runs on your PC and nothing is uploaded.',
    sub: 'Makes a video small enough to send.', drop: 'Drop your videos here', or: 'or pick them from your PC', choose: 'Choose videos', more: 'Add videos',
    target: 'Target size', custom: 'Other', discord: 'Discord 10 MB', whatsapp: 'WhatsApp 16 MB', clear: 'Clear finished', show: 'Show file', cancel: 'Cancel',
    status: { waiting: 'Waiting', cancelled: 'Cancelled', small: 'Already small enough', done: 'Done', failed: 'Failed' },
    working: (p, s) => `${p}%${s ? ` · ${s}p` : ''}`, result: (a, b, s) => `${a} → ${b} · ${s}p`, goal: n => `Target ${n} MB`,
    why: { kind: 'This file is not a video the program supports.', read: 'The video could not be read. The file may be damaged.', long: 'The video is too long for this size. Choose a bigger size or cut the video.', write: 'The folder of the video does not allow saving. Move the video to another folder.', encode: 'The video could not be shrunk.' },
    license: 'Uses FFmpeg (GPL v3) to process video. ffmpeg.org'
  },
  ar: {
    nav: { shrink: 'التصغير' },
    safe: 'المقطع الأصلي يبقى مثل ما هو. كل شي يصير في جهازك وما ينرفع شي للنت.',
    sub: 'يصغّر المقطع عشان تقدر ترسله.', drop: 'اسحب المقاطع هنا', or: 'أو اخترها من جهازك', choose: 'اختر مقاطع', more: 'أضف مقاطع',
    target: 'الحجم المطلوب', custom: 'غيره', discord: 'ديسكورد 10 ميقا', whatsapp: 'واتساب 16 ميقا', clear: 'امسح المنتهي', show: 'وين الملف', cancel: 'إلغاء',
    status: { waiting: 'ينتظر دوره', cancelled: 'ملغي', small: 'حجمه صغير أصلًا', done: 'جاهز', failed: 'ما ضبط' },
    working: (p, s) => `⁦${p}%${s ? ` · ${s}p` : ''}⁩`, result: (a, b, s) => `من ${a} إلى ${b} · ⁦${s}p⁩`, goal: n => `المطلوب ${n} ميقا`,
    why: { kind: 'الملف هذا مو مقطع يدعمه البرنامج.', read: 'ما قدرنا نقرأ المقطع، ممكن الملف خربان.', long: 'المقطع طويل على هذا الحجم. اختر حجم أكبر أو قص المقطع.', write: 'مجلد المقطع ما يسمح بالحفظ. انقل المقطع لمجلد ثاني.', encode: 'ما قدرنا نصغّر المقطع.' },
    license: 'يستخدم FFmpeg (رخصة GPL v3) لمعالجة المقاطع. ffmpeg.org'
  }
};
