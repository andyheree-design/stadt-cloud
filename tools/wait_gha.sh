#!/bin/bash
# Czeka na Release render-<RUNID>; pobiera GOTOWE oddanie (z dzwiekiem, <=30 MB) jesli jest, inaczej nieme full.mp4.
# Uzycie: bash tools/wait_gha.sh <RUNID> <out_oddanie.mp4> [out_full_niemy.mp4]
RUNID=$1; OUT=$2; FULL=${3:-}; R=andyheree-design/stadt-cloud; B="https://github.com/$R/releases/download/render-$RUNID"
for i in $(seq 1 180); do
  st=$(curl -s https://api.github.com/repos/$R/actions/runs/$RUNID | grep -m1 '"conclusion"' | sed 's/.*: //;s/[",]//g')
  if [ "$st" != "null" ] && [ -n "$st" ] && [ "$st" != "success" ]; then echo "RUN $st"; exit 1; fi
  if curl -sfI "$B/full.mp4" >/dev/null; then
    if curl -sfL --retry 5 -o "$OUT" "$B/oddanie.mp4"; then echo "ODDANIE: $(ls -la "$OUT")"; fi
    curl -sfL --retry 5 -o "$OUT.gate.json" "$B/oddanie.gate.json" && echo "BRAMKA (chmura): $(curl -sfL "$B/oddanie.gate.txt" | head -5)"
    [ -n "$FULL" ] && curl -sfL --retry 5 -o "$FULL" "$B/full.mp4" && echo "FULL: $(ls -la "$FULL")"
    [ -s "$OUT" ] || { curl -sfL --retry 5 -o "$OUT.niemy.mp4" "$B/full.mp4"; echo "BRAK oddania - nieme w $OUT.niemy.mp4 (uzyj tools/deliver.py)"; }
    exit 0
  fi
  sleep 30
done; echo TIMEOUT; exit 2
