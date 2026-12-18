#!/bin/sh
# Voice setup for tools/reel.py (cloud workspace). Safe to re-run; takes ~3-5 min the first time.
# 1) AI4Bharat Indic-TTS Hindi (FastPitch + HiFi-GAN, male voice chosen by Aman on 18 Dec 2026) via Coqui TTS
# 2) Kokoro (fallback voice)
set -e
cd "$(dirname "$0")"
mkdir -p models
pip install --break-system-packages -q kokoro-onnx soundfile "coqui-tts[codec]" torch torchaudio 2>&1 | grep -v -i warning || true
[ -s models/kokoro-v1.0.onnx ] || curl -sL -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s models/voices-v1.0.bin ] || curl -sL -o models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
if [ ! -s models/ai4b/hi/fastpitch/best_model.pth ]; then
  curl -sL -o models/ai4b-hi.zip https://github.com/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/hi.zip
  mkdir -p models/ai4b && unzip -q -o models/ai4b-hi.zip -d models/ai4b && rm -f models/ai4b-hi.zip
fi
# the shipped config points at a relative speakers path; point it at our copy
python3 - <<'PY'
import json, os
p = os.path.abspath("models/ai4b/hi/fastpitch/config.json"); c = json.load(open(p))
c["speakers_file"] = os.path.join(os.path.dirname(p), "speakers.pth")
if isinstance(c.get("model_args"), dict) and "speakers_file" in c["model_args"]: c["model_args"]["speakers_file"] = c["speakers_file"]
json.dump(c, open(p, "w"), indent=1)
PY
python3 -c "import TTS, kokoro_onnx; print('voice setup ok')"
