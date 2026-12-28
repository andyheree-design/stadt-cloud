#!/bin/bash
# Porównanie wariantów renderu bez karty graficznej: fps i ms etapów [postacie, gl, tło, kopia gl, napisy]
cd "$(dirname "$0")"; SW="--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist"
t() { N=$1; shift; env "$@" SIM=1 DAUER=${D:-22} ZIEL=/tmp/live/$N.mp4 LOG=/tmp/live LIVE_DATEN=/tmp/daten bash start_linux.sh >/tmp/live/$N.txt 2>&1; echo "$N $(grep -E '^[0-9:]{8}' /tmp/live/$N.txt | tail -1)"; sleep 2; }
mkdir -p /tmp/live; nproc; grep -m1 'model name' /proc/cpuinfo
t aa_q1 A=1
t aa_q075 SEITE="q=0.75"
t ohneaa SEITE=ohneaa
t aa_softkomp GL_FLAGS="$SW --disable-accelerated-2d-canvas --disable-gpu-rasterization --disable-gpu-compositing"
python3 -c "import numpy" && for n in aa_q1 aa_q075 ohneaa aa_softkomp; do echo "$n $(python3 bildrate.py /tmp/live/$n.mp4 2 12)"; done
