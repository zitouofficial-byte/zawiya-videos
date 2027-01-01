# فيديوهات 3D ديال زاوية (زاوي)

كلشي مصاوب بالكود، بلا ما تحل Blender. التثبيت: `pip install bpy==5.3.1` (Python 3.13)، وعلى لينكس بلا شاشة: `apt-get install libegl1 libgl1-mesa-dri`.

- `scripts/zawi.py`: البطل، البيت، الألوان، الكاميرا
- `scripts/me.py`: الشخصية ديالك (راس أبيض، هودي كريمي)، هي اللي خدامة دابا. `HERO=zawi` كترجع زاوي
- `scripts/look_me.py OUT faces|turn|room`: الصور ديالها
- `scripts/look.py OUT faces` و `look.py OUT room`: صور الوجوه والبيت
- `scripts/motion_test.py`: تيست الحركة (ستة وتسعين صورة)
- `scripts/ball_test.py`: تيست الكورة
- `scripts/render_all.py SCRIPT OUT عدد_الصور`: الرندر الكامل، مقسوم باش ما يطيحش Blender
- `zawi_room.blend`: البطل والبيت واجدين
- `01-kedba/`: أول فيديو: الصوت، السكريبت، لائحة اللقطات
- `ideas.md`, `STYLE.md`

الخطوة الجاية: ملف الصوت، ومن بعد صورة لكل لقطة قبل الرندر الكامل.

## الرندر فالماك (بلا توكنز)

خاص ماك بـ Apple Silicon (M1 ولا جديد). `brew install uv`، ومن بعد `./mac.sh motion_test 96 24 1280 720`.
إلا تبدل السكريبت ديال المشهد، مسح الدوسي ديالو من `render/` قبل ما تعاود.

الفيديو الأول، الحجم الكامل: `./mac.sh kedba 900 30 1920 1080 ~/Downloads/voice.m4a`
