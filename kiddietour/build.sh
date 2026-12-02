#!/usr/bin/env bash
# Build the full KiddieTour episode: voices -> timeline -> frames -> audio mix -> MP4.
set -euo pipefail
cd "$(dirname "$0")"
MODELS=${MODELS:-models}
mkdir -p "$MODELS"
if [ ! -f "$MODELS/kokoro.onnx" ]; then
  curl -L -o "$MODELS/kokoro.onnx" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
  curl -L -o "$MODELS/voices.bin" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
fi
python3 build_timeline.py --model "$MODELS/kokoro.onnx" --voices "$MODELS/voices.bin"
python3 render.py --fps 30
python3 mix.py
cp build/subtitles_en.srt output/KiddieTour_Rio_and_Mia_Learn_A_to_Z.en.srt
