#!/bin/bash
# Porównanie wariantów renderu bez karty graficznej: fps i ms etapów [postacie, gl, tło, kopia gl, napisy]
cd "$(dirname "$0")"; SW="--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist"
t() { N=$1; shift; env "$@" SIM=1 DAUER=${D:-22} ZIEL=/tmp/live/$N.mp4 LOG=/tmp/live LIVE_DATEN=/tmp/daten bash start_linux.sh >/tmp/live/$N.txt 2>&1; echo "$N $(grep -E '^[0-9:]{8}' /tmp/live/$N.txt | tail -1)"; sleep 2; }
mkdir -p /tmp/live; nproc; grep -m1 'model name' /proc/cpuinfo
t baza A=1
t cpu2d GL_FLAGS="$SW --disable-accelerated-2d-canvas --disable-gpu-rasterization"
t cpu2d_ohneaa GL_FLAGS="$SW --disable-accelerated-2d-canvas --disable-gpu-rasterization" SEITE=ohneaa
t cpu2d_q06 GL_FLAGS="$SW --disable-accelerated-2d-canvas --disable-gpu-rasterization" SEITE="ohneaa&q=0.6"
t nur_soft GL_FLAGS="--disable-gpu --enable-unsafe-swiftshader" SEITE=ohneaa
