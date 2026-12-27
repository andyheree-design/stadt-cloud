#!/bin/bash
# Po akceptacji podglądu: preflight → pełny render (40 kawałków) → pobranie gotowego filmu z bramką. Użycie: bash tools/pelny.sh e09
EP=${1:-e09}; C="Stadt${EP^^}"; cd ~/stadt-cloud || exit 9; export PYTHONIOENCODING=utf-8; T0=$(date +%s); czas(){ echo "[$(( ($(date +%s)-T0)/60 )) min] $*"; }
python tools/preflight.py "$C" 2>&1 | grep -v "^uwaga" | tail -5 | cut -c1-220 | tee out/pre.txt
grep -q "PREFLIGHT $C: OK" out/pre.txt || { echo "STOP: preflight, render nie wyslany"; exit 2; }
python -c "import json,time; json.dump({'composition':'$C','chunks':40,'limit':0,'start':0,'try':int(time.time())},open('render.json','w'))"
git add render.json tools/pelny.sh 2>/dev/null; git commit -qm "$EP pelny render"$'\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_017JsoGxTBBUCdrFR3tzYXjq'; git push -q 2>/dev/null
SHA=$(git rev-parse HEAD); [ "$SHA" = "$(git rev-parse origin/main)" ] || { echo "STOP: push nie przeszedl"; exit 1; }; czas "pelny render wyslany"
K=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2); A=https://api.github.com/repos/andyheree-design/stadt-cloud/actions
for i in $(seq 20); do sleep 6; ID=$(curl -s -m 20 -H "Authorization: Bearer $K" "$A/workflows/render.yml/runs?head_sha=$SHA" | python -c "import json,sys;r=json.load(sys.stdin).get('workflow_runs',[]);print(r[0]['id'] if r else '')" | tr -d '\r'); [ -n "$ID" ] && break; done
[ -n "$ID" ] || { echo "STOP: brak przebiegu"; exit 6; }; echo "przebieg $ID"; mkdir -p out/oddanie; O=out/oddanie/${EP^^}-v2.mp4; rm -f "$O" "$O.gate.json"
bash tools/wait_gha.sh "$ID" "$O"; W=$?; czas "koniec, kod $W"
curl -s -m 25 -H "Authorization: Bearer $K" "$A/runs/$ID/jobs?per_page=60" | python -c "
import json,sys; from datetime import datetime as D; t=lambda s:D.fromisoformat(s.replace('Z','+00:00')); J=[j for j in json.load(sys.stdin)['jobs'] if j['completed_at']]
r=sorted(round((t(j['completed_at'])-t(j['started_at'])).total_seconds()/60,1) for j in J if j['name'].startswith('render ('))
print('kawalki',len(r),'min',r[:1],'max',r[-1:],'suma',round(sum(r)),'min; zle:',[j['name'] for j in J if j['conclusion'] not in ('success','skipped')])"
# B-63 i B-55: gotowy film ma wyglądać jak wzór; blokada = nie wysyłać użytkownikowi bez powiedzenia o tym
if [ $W = 0 ]; then D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O" | tr -d '\r')
python tools/kolor.py "$O" > out/s_kolor.txt 2>&1 & A1=$!; python -I ~/JARVIS-STUDIO/docs/NOWY-FORMAT/ref-pomiar/mierz2.py "$EP" "$O" "$D" --bramka > out/s_wzor.txt 2>&1 & A2=$!
wait $A1 || W=7; wait $A2 || W=7; grep -v "po kolei" out/s_kolor.txt; cat out/s_wzor.txt; fi
exit $W
