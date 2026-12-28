#!/bin/bash
# Po powtórzeniu nieudanego kawałka: czeka na film i puszcza te same bramki co pelny.sh. Użycie: bash tools/nachholen.sh e13 <RUNID>
EP=$1; O=out/oddanie/${EP^^}-v2.mp4; cd ~/stadt-cloud || exit 9; export PYTHONIOENCODING=utf-8; 
# najpierw powtórka musi naprawdę ruszyć (28.12: odczytany stary wynik „failure”)
for i in $(seq 20); do curl -s -m 20 https://api.github.com/repos/andyheree-design/stadt-cloud/actions/runs/$2 | grep -m1 '"conclusion"' | grep -q null && break; sleep 15; done
bash tools/wait_gha.sh "$2" "$O"; W=$?; [ $W = 0 ] || exit $W
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O" | tr -d '\r')
python tools/kolor.py "$O" > out/s_kolor.txt 2>&1 & A1=$!; python -I ~/JARVIS-STUDIO/docs/NOWY-FORMAT/ref-pomiar/mierz2.py "$EP" "$O" "$D" --bramka > out/s_wzor.txt 2>&1 & A2=$!
wait $A1 || W=7; wait $A2 || W=7; grep -v "po kolei" out/s_kolor.txt; cat out/s_wzor.txt; exit $W
