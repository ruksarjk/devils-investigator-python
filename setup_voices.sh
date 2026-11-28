#!/usr/bin/env bash
set -euo pipefail

# Installs sherpa-onnx and downloads the open-source Kokoro-82M (Apache 2.0) neural voice pack
cd "$(dirname "$0")"

python3 -m venv .venv
.venv/bin/pip install --upgrade pip sherpa-onnx

if [ ! -f "kokoro-en-v0_19/model.onnx" ]; then
  echo "Downloading open-source Kokoro-82M neural voice model..."
  curl -L -o /tmp/kokoro-en-v0_19.tar.bz2 \
    "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-en-v0_19.tar.bz2"
  tar -xjf /tmp/kokoro-en-v0_19.tar.bz2 -C .
  rm -f /tmp/kokoro-en-v0_19.tar.bz2
fi

if [ ! -f "kokoro-en-v0_19/lexicon-us-en.txt" ]; then
  echo "Downloading US English phoneme lexicon..."
  curl -L -o /tmp/kokoro-multi.tar.bz2 \
    "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2"
  tar -xjf /tmp/kokoro-multi.tar.bz2 -C /tmp kokoro-multi-lang-v1_0/lexicon-us-en.txt
  mv /tmp/kokoro-multi-lang-v1_0/lexicon-us-en.txt kokoro-en-v0_19/lexicon-us-en.txt
  rm -rf /tmp/kokoro-multi.tar.bz2 /tmp/kokoro-multi-lang-v1_0
fi

echo "Setup complete! Start the game with: .venv/bin/python3 app.py"
