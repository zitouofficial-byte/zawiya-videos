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
# one Blender at a time on computers with 8 GB of memory
if [ -z "${JOBS:-}" ] && [ "$(uname)" = Darwin ] && [ "$(sysctl -n hw.memsize)" -le 8589934592 ]; then export JOBS=1; fi
if [ -n "$VOICE" ] && [ ! -f "$VOICE" ]; then echo "Voice file not found: $VOICE"; exit 1; fi
OUT="render/$NAME-${HERO:-me}-${W}x$H"; mkdir -p "$OUT"
SECONDS=0; echo "Rendering $N frames. Stop with Ctrl+C; run it again to continue."
.venv/bin/python scripts/render_all.py "scripts/$NAME.py" "$OUT" "$N" "$W" "$H" 8
if [ -n "$VOICE" ]; then
  if [ -f "scripts/${NAME}_sound.py" ]; then .venv/bin/python "scripts/${NAME}_sound.py" "$VOICE" "$OUT.wav"; VOICE="$OUT.wav"; fi
  "$FF" -v error -y -framerate "$FPS" -i "$OUT/%04d.png" -i "$VOICE" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -movflags +faststart "$OUT.mp4"
else
  "$FF" -v error -y -framerate "$FPS" -i "$OUT/%04d.png" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "$OUT.mp4"
fi
echo "Done in $SECONDS seconds: $PWD/$OUT.mp4"
