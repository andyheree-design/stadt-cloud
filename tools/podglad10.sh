#!/bin/bash
# Jednym poleceniem: (miks w chmurze) → arkusz → preflight → render pierwszych 10 s → plik z dźwiękiem <30 MB
# Użycie: bash tools/podglad10.sh e09 [build]
EP=${1:-e09}; C="Stadt${EP^^}"; P=public/stadt/$EP; cd ~/stadt-cloud || exit 9
export PYTHONIOENCODING=utf-8; T0=$(date +%s); czas(){ echo "[$(( ($(date +%s)-T0)/60 )) min] $*"; }
TR=$'\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_017JsoGxTBBUCdrFR3tzYXjq'
zapisz(){ git add "$@" 2>/dev/null; git diff --cached --quiet || git commit -qm "$EP $M$TR"; git push -q 2>/dev/null; [ "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)" ] || { echo "STOP: push nie przeszedl"; exit 1; }; }
if [ "$2" = build ]; then
  M="miks"; zapisz .gitignore tools/huss_check.py src/videos/stadt tools/builder "tools/podglad10.sh" $P/timeline.json
  bash tools/chmura.sh build "$EP" > out/build_$EP.log 2>&1 || { tail -5 out/build_$EP.log; find out/job -name "log_0*" -exec tail -18 {} \; | cut -c1-400; echo "STOP: miks"; exit 4; }
  J=out/job/$EP; python -c "import json,sys;a,b=[json.load(open(p,encoding='utf-8')) for p in sys.argv[1:]];sys.exit(a['shots']!=b['shots'] or a['frames']!=b['frames'])" $J/timeline.json $P/timeline.json || { echo "STOP: os czasu miksu inna niz lokalna"; exit 5; }
  cp $J/mix.wav $J/timeline.json $P/; [ -f $J/huss_ok.txt ] && cp $J/huss_ok.txt $P/
  czas "miks: $(find out/job -name 'log_0*' -exec grep -aE '^I -' {} \; | cut -c1-260)"
fi
python -c "import json,time; json.dump({'composition':'$C','ep':'$EP','only':[s['id'] for s in json.load(open('$P/timeline.json',encoding='utf-8'))['shots'] if s['s']<600],'try':int(time.time())},open('stills.json','w'))"
M="arkusz przed podgladem 10 s"; zapisz stills.json src/videos/stadt public/stadt/w12 public/stadt/f12 tools $P/mix.wav $P/timeline.json $P/huss_ok.txt
bash tools/czekaj_stills.sh "$EP" 2>&1 | tail -1; czas arkusz
python tools/preflight.py "$C" --bis 600 2>&1 | grep -v "^uwaga" | tail -5 | cut -c1-220 | tee out/pre.txt
grep -q "PREFLIGHT $C: OK" out/pre.txt || { echo "STOP: preflight, render nie wyslany"; exit 2; }
python -c "import json,time; json.dump({'composition':'$C','chunks':20,'limit':600,'start':0,'try':int(time.time())},open('render.json','w'))"
M="podglad pierwszych 10 s"; zapisz render.json; SHA=$(git rev-parse HEAD); czas "render wyslany"
K=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2)
for i in $(seq 20); do sleep 6; ID=$(curl -s -m 20 -H "Authorization: Bearer $K" "https://api.github.com/repos/andyheree-design/stadt-cloud/actions/workflows/render.yml/runs?head_sha=$SHA" | python -c "import json,sys;r=json.load(sys.stdin).get('workflow_runs',[]);print(r[0]['id'] if r else '')" | tr -d '\r'); [ -n "$ID" ] && break; done
[ -n "$ID" ] || { echo "STOP: brak przebiegu renderu"; exit 6; }
mkdir -p out/oddanie; O=out/oddanie/${EP^^}-podglad-10s; bash tools/podglad.sh "$ID" 0 19 $P/mix.wav "$O.mp4" || exit 7
ffmpeg -v error -y -i "$O.mp4" -c:v libx264 -preset veryfast -crf 20 -maxrate 18M -bufsize 36M -pix_fmt yuv420p -c:a copy -movflags +faststart "$O-lekki.mp4"
czas "GOTOWE $O-lekki.mp4 $(stat -c %s "$O-lekki.mp4") B, przebieg $ID"
