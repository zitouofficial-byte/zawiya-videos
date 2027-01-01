#!/bin/bash
# Render on your own computer, no Claude needed.
# usage: ./mac.sh SCRIPT FRAMES FPS WIDTH HEIGHT [voice file]
# e.g.   ./mac.sh motion_test 96 24 1280 720
set -euo pipefail
cd "$(dirname "$0")"
NAME=${1:-motion_test}; N=${2:-96}; FPS=${3:-24}; W=${4:-1280}; H=${5:-720}; VOICE=${6:-}
command -v uv >/dev/null || { echo "uv is missing. Install it first: brew install uv"; exit 1; }
[ -d .venv ] || uv venv -q --python 3.13 .venv
uv pip install -q --python .venv/bin/python bpy==5.3.1 imageio-ffmpeg
FF=$(.venv/bin/python -c "import imageio_ffmpeg as i; print(i.get_ffmpeg_exe())")
OUT="render/$NAME-${HERO:-me}-${W}x$H"; mkdir -p "$OUT"
echo "Rendering $N frames. Stop with Ctrl+C; run it again to continue."
.venv/bin/python scripts/render_all.py "scripts/$NAME.py" "$OUT" "$N" "$W" "$H" 8
if [ -n "$VOICE" ]; then
  "$FF" -v error -y -framerate "$FPS" -i "$OUT/%04d.png" -i "$VOICE" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -movflags +faststart "$OUT.mp4"
else
  "$FF" -v error -y -framerate "$FPS" -i "$OUT/%04d.png" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT.mp4"
fi
echo "Done: $PWD/$OUT.mp4"
