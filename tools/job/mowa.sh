#!/usr/bin/env bash
# Kto i co mówi w wycinkach z TikToka. Arg: "konto id od do nazwa;…" (wzorzec głosu: nazwa zaczyna się od ref). Oddaje sam tekst i liczby, bez nagrań (repo jest publiczne).
set -euo pipefail
sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1 || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; }
pip -q install torch --index-url https://download.pytorch.org/whl/cpu; pip -q install yt-dlp curl_cffi faster-whisper resemblyzer demucs "setuptools<81"
TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 python -X utf8 tools/analiza/mowa_chmura.py "$1"
