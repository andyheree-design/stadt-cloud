#!/bin/bash
# Porównanie wariantów renderu bez karty graficznej: fps i ms etapów [postacie, gl, tło, kopia gl, napisy]
cd "$(dirname "$0")"; SW="--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist"
t() { N=$1; shift; env "$@" SIM=1 DAUER=${D:-22} ZIEL=/tmp/live/$N.mp4 LOG=/tmp/live LIVE_DATEN=/tmp/daten bash start_linux.sh >/tmp/live/$N.txt 2>&1; echo "$N $(grep -E '^[0-9:]{8}' /tmp/live/$N.txt | tail -1)"; sleep 2; }
mkdir -p /tmp/live; nproc; grep -m1 'model name' /proc/cpuinfo
# NUR="neu" = jedna długa próba do oceny (D=150) z lżejszą kopią do wysłania
for n in ${NUR:-neu ohneaa}; do if [ $n = neu ]; then t neu A=1; else t $n SEITE=$n; fi; done
python3 -c "import numpy" && for n in ${NUR:-neu ohneaa}; do echo "$n $(python3 bildrate.py /tmp/live/$n.mp4 2 $((${D:-22} - 4)))"; ffmpeg -hide_banner -i /tmp/live/$n.mp4 -af ebur128=framelog=quiet:peak=true,silencedetect=n=-45dB:d=1.2 -vn -f null - 2>&1 | grep -E "I:|LRA:|Peak:|silence_duration" | awk '{print} /Peak:/ && $2 > -0.5 {print "BRAMKA: ZA GŁOŚNE SZCZYTY (cel <= -0.5 dBFS)"}'; done
[ -z "${NUR:-}" ] || ffmpeg -v error -y -i /tmp/live/neu.mp4 -c:v libx264 -preset medium -crf 25 -maxrate 1400k -bufsize 2800k -c:a copy -movflags +faststart /tmp/live/neu_lekki.mp4
