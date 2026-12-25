#!/bin/bash
# Build audio + timeline odcinka w chmurze: tools/builder/stadt_<ep>_build.py
python -m pip -q install numpy scipy soundfile librosa; sudo apt-get install -y -qq ffmpeg >/dev/null
python "tools/builder/stadt_$1_build.py" && mkdir -p "wynik/$1" && cp -r "public/stadt/$1/." "wynik/$1/"
