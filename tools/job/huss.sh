#!/bin/bash
# Nowy miks do gotowego filmu BEZ renderu obrazu + pelna bramka. arg: ep,RUNID,wariant  np. e08,51798720206,x2c:0.15
IFS=, read -r EP RUN V <<< "$1"
python -m pip -q install numpy scipy soundfile pyloudnorm faster-whisper & command -v ffmpeg >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq --no-install-recommends ffmpeg >/dev/null; }; wait
D="wynik/${V/:/_}"; mkdir -p "$D"
curl -sfL -m 300 "https://github.com/$GITHUB_REPOSITORY/releases/download/render-$RUN/oddanie.mp4" -o in.mp4 || { echo "brak filmu w wydaniu"; exit 3; }
HUSS_V="$V" python "tools/builder/stadt_${EP}_build.py" || exit 4
ffmpeg -v error -y -i in.mp4 -i "public/stadt/$EP/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$D/oddanie.mp4" || exit 5
cp "public/stadt/$EP/"{mix.wav,huss.wav,timeline.json} "$D/"
STADT_WHISPER=medium python tools/stadt_gate.py --sidecar "$D/oddanie.mp4" | tee "$D/bramka.txt"
! grep -q "✗" "$D/bramka.txt"
