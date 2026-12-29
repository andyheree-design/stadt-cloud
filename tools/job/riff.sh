#!/usr/bin/env bash
# riffsheet (MIT, github.com/riffkit/riffsheet, przypięta wersja) na filmie z TikToka. Arg: adres filmu. Oddaje pomiary i tekst, bez filmu i klatek.
set -euo pipefail
sudo apt-get install -y -qq ffmpeg >/dev/null 2>&1 || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; }
pip -q install yt-dlp curl_cffi faster-whisper; T=$(mktemp -d); ID=${1##*/}
git clone -q https://github.com/riffkit/riffsheet "$T/r"; git -C "$T/r" checkout -q 4d5632475b45bdeed306989f8005f3c5388d4865
yt-dlp -q --no-warnings -f b -o "$T/v.mp4" "$1"; RS="$T/r/skills/riffsheet/scripts/riffsheet.py"
python -I -X utf8 "$RS" scan "$T/v.mp4" --out "$T/scan"; ls -R "$T/scan" | head -60
mkdir -p "wynik/$ID"; (cd "$T/scan" && find . -type f \( -name '*.json' -o -name '*.md' -o -name '*.txt' \) -exec cp --parents {} "$OLDPWD/wynik/$ID/" \;)
