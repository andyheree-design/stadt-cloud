#!/bin/bash
# Porównanie wariantów renderu bez karty graficznej: fps i ms etapów [postacie, gl, tło, kopia gl, napisy]
cd "$(dirname "$0")"; SW="--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist"
t() { N=$1; shift; env "$@" SIM=1 DAUER=${D:-22} ZIEL=/tmp/live/$N.mp4 LOG=/tmp/live LIVE_DATEN=/tmp/daten bash start_linux.sh >/tmp/live/$N.txt 2>&1; echo "$N $(grep -E '^[0-9:]{8}' /tmp/live/$N.txt | tail -1)"; sleep 2; }
mkdir -p /tmp/live; nproc; grep -m1 'model name' /proc/cpuinfo
t neu A=1
t altlicht SEITE=altlicht
python3 -c "import numpy" && for n in neu altlicht; do echo "$n $(python3 bildrate.py /tmp/live/$n.mp4 2 36)"; done
