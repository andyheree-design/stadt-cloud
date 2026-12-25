#!/bin/bash
# Pelny pomiar referencji: ciecia, kolor, glos kontra muzyka (demucs), slowa z czasami (whisper), beat.
set -e
python -m pip -q install yt-dlp librosa opencv-python-headless soundfile faster-whisper demucs torchcodec --extra-index-url https://download.pytorch.org/whl/cpu
sudo apt-get install -y -qq ffmpeg >/dev/null
W=$(mktemp -d); python -m yt_dlp -q -f "b[ext=mp4]/b" -o "$W/video.mp4" "$1"
ffmpeg -y -v error -i "$W/video.mp4" -ar 44100 -ac 2 "$W/a.wav"
python -m demucs --two-stems vocals -n htdemucs -o "$W" "$W/a.wav" >/dev/null 2>&1
python tools/job/pomiar.py "$W" "$1" wynik
