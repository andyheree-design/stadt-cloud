#!/bin/bash
# Robota w chmurze zamiast na laptopie. Uzycie: bash tools/chmura.sh <pomiar|sprawdz|build> <arg1> [arg2..4]   -> out/job/
cd ~/stadt-cloud || exit 9; R=andyheree-design/stadt-cloud; T=$1; shift
[ -f "tools/job/$T.sh" ] && [ -n "$1" ] || { echo "zadania: $(ls tools/job/*.sh | xargs -n1 basename | sed 's/.sh//' | xargs) + argument"; exit 2; }
python - "$T" "$@" <<'P' > job.json
import json,sys,time; print(json.dumps({"zadanie":sys.argv[1],"args":sys.argv[2:6],"nr":int(time.time())}))
P
git add job.json && git commit -qm "job $T" -- job.json && git push -q || exit 8
SHA=$(git rev-parse HEAD); K=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2); H="Authorization: Bearer $K"
J(){ curl -s -m 30 -H "$H" "https://api.github.com/repos/$R/$1"; }
for i in $(seq 200); do sleep 6; S=$(J "actions/workflows/job.yml/runs?head_sha=$SHA" | python -c "import json,sys;r=json.load(sys.stdin).get('workflow_runs',[]);print(r[0]['id'],r[0]['status'],r[0]['conclusion']) if r else print('- - -')"); [[ $S == *completed* ]] && break; done
S=${S%$'\r'}; echo "run $S"; ID=${S%% *}; rm -rf out/job; mkdir -p out/job
J "actions/runs/$ID/artifacts" | python -c "import json,sys;[print(a['name'],a['archive_download_url']) for a in json.load(sys.stdin)['artifacts']]" | tr -d '\r' | while read n u; do curl -sL -m 120 -H "$H" "$u" -o out/job/$n.zip; unzip -oq out/job/$n.zip -d out/job && rm out/job/$n.zip; done
ls out/job; [[ $S == *success ]]
