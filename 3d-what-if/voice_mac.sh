#!/bin/bash
# Read a story in your own voice on your own Mac. The recording stays on the computer.
# usage: ./voice_mac.sh RECORDING [STORY FOLDER] [CHAPTERS]      e.g. ./voice_mac.sh ~/Downloads/voice.m4a 02-ghedda 1
# RECORDING is the voice of video 1 (28 s); stop with Ctrl+C, run again to continue.
set -euo pipefail
REC=${1:?"give the path of your recording"}; [ -f "$REC" ] || { echo "Recording not found: $REC"; exit 1; }; REC=$(cd "$(dirname "$REC")" && pwd)/$(basename "$REC")
cd "$(dirname "$0")"; S=${2:-02-ghedda}; CH=${3:-all}; D=render/voice; mkdir -p "$D/m" "$D/voc"
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || { echo "Installing uv (the Python installer)"; curl -LsSf https://astral.sh/uv/install.sh | sh; }
[ -d .venv-voice ] || uv venv -q --python 3.11 .venv-voice
uv pip install -q --python .venv-voice/bin/python torch==2.8.0 torchaudio==2.8.0 habibi-tts imageio-ffmpeg
PY=.venv-voice/bin/python; FF=$($PY -c "import imageio_ffmpeg as i; print(i.get_ffmpeg_exe())"); H=https://huggingface.co
get(){ [ -s "$1" ] || { echo "Downloading $1"; curl -fL --retry 3 -o "$1.part" "$2"; mv "$1.part" "$1"; }; }
get "$D/m/model.safetensors" $H/Jip7e/habibi-tts-doda-darija/resolve/main/model_ema.safetensors
get "$D/m/vocab.txt" $H/Jip7e/habibi-tts-doda-darija/resolve/main/vocab.txt
get "$D/voc/config.yaml" $H/charactr/vocos-mel-24khz/resolve/main/config.yaml
get "$D/voc/pytorch_model.bin" $H/charactr/vocos-mel-24khz/resolve/main/pytorch_model.bin
# three clean sentences of the recording are enough to copy the voice
c(){ echo "[0]atrim=$1,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,apad=pad_dur=0.18[$2];"; }
"$FF" -v error -y -i "$REC" -filter_complex "$(c 12.0:13.33 a)$(c 14.37:15.45 b)$(c 16.26:17.0 c)[a][b][c]concat=n=3:v=0:a=1,loudnorm=I=-20:TP=-3,aresample=24000" -ac 1 "$D/ref.wav"
SECONDS=0
PYTORCH_ENABLE_MPS_FALLBACK=1 $PY scripts/voice.py "$S/story.txt" "$D/$S" "$D" "$D/ref.wav" "دابا الناموسية قد الجبل. شكون هرس البراد؟ ماشي أنا! " "$CH"
$PY scripts/voice.py join "$S/story.txt" "$D/$S" "$CH" "render/$S-voice-$CH.wav"
echo "Done in $SECONDS seconds: $PWD/render/$S-voice-$CH.wav"
