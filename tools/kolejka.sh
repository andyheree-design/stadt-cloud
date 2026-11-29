#!/bin/bash
# JEDNO zadanie w tle: czeka aż kawałki renderu RUNID się skończą -> pushuje render.json dla NEXT (bez dublowania w GHA)
# -> czeka na Release RUNID i pobiera oddanie. Użycie: bash tools/kolejka.sh <RUNID> <out_oddanie.mp4> <NEXT_COMPOSITION|->
RUNID=$1; OUT=$2; NEXT=$3; R=andyheree-design/stadt-cloud; cd ~/stadt-cloud || exit 9
# B-02: lock — nigdy dwa obserwatory tego samego runu
L=out/.kolejka.$RUNID.lock; if [ -f "$L" ] && kill -0 "$(cat "$L")" 2>/dev/null; then echo "JUŻ DZIAŁA kolejka $RUNID (PID $(cat "$L"))"; exit 4; fi
echo $$ > "$L"; trap 'rm -f "$L"' EXIT
T=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2)
api() { curl -s -H "Authorization: Bearer $T" "https://api.github.com/repos/$R/$1"; }
# 1) kawałki
for i in $(seq 1 120); do
  s=$(api "actions/runs/$RUNID/jobs?per_page=50" | python -c "
import json,sys
try:
  d=json.load(sys.stdin)['jobs']; r=[x for x in d if x['name'].startswith('render')]
  bad=[x['name'] for x in d if x['conclusion'] in ('failure','cancelled','timed_out')]
  print('BLAD '+','.join(bad) if bad else ('OK' if r and all(x['status']=='completed' for x in r) else 'czekam'))
except Exception: print('czekam')")
  case "$s" in BLAD*) echo "RENDER $RUNID: $s"; exit 1;; OK) echo "kawałki $RUNID gotowe $(date +%H:%M)"; break;; esac
  sleep 60
done
# 2) następny render (dopiero teraz, żeby nie zabierał maszyn oddaniu/bramce)
if [ "$NEXT" != "-" ]; then
  git pull -q --rebase origin main 2>&1 | tail -2
  if ! python -X utf8 tools/preflight.py "$NEXT"; then echo "PREFLIGHT BLOKADA $NEXT — nie pushuję (BLEDY.md)"; NEXT=-; fi
fi
if [ "$NEXT" != "-" ]; then
  printf '{"composition":"%s","chunks":20,"limit":0,"start":0,"try":1}\n' "$NEXT" > render.json
  git add render.json && git commit -q -m "render $NEXT" && git push -q origin HEAD:main 2>&1 | tail -2
  echo "PUSH render $NEXT $(git rev-parse --short HEAD) $(date +%H:%M)"
fi
# 3) oddanie RUNID
B="https://github.com/$R/releases/download/render-$RUNID"
for i in $(seq 1 60); do
  if curl -sfI "$B/full.mp4" >/dev/null; then
    curl -sfL --retry 5 -o "$OUT" "$B/oddanie.mp4" && echo "ODDANIE: $(ls -la "$OUT" | awk '{print $5, $NF}')"
    curl -sfL --retry 5 -o "$OUT.gate.json" "$B/oddanie.gate.json"
    echo "BRAMKA: $(curl -sfL "$B/oddanie.gate.txt" | tail -6)"
    exit 0
  fi
  c=$(api "actions/runs/$RUNID" | python -c "import json,sys;print(json.load(sys.stdin).get('conclusion'))" 2>/dev/null)
  [ "$c" = "failure" ] || [ "$c" = "cancelled" ] && { echo "RUN $RUNID: $c"; exit 1; }
  sleep 30
done; echo TIMEOUT; exit 2
