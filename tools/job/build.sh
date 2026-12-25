#!/bin/bash
# Build audio + timeline odcinka w chmurze: tools/builder/stadt_<ep>_build.py
python -m pip -q install numpy scipy soundfile pyloudnorm faster-whisper & command -v ffmpeg >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq --no-install-recommends ffmpeg >/dev/null; }; wait
python "tools/builder/stadt_$1_build.py"; r=$?; [ $r = 0 ] && { STADT_WHISPER=medium python tools/huss_check.py "$1"; r=$?; }; mkdir -p "wynik/$1" && cp -r "public/stadt/$1/." "wynik/$1/"; exit $r
