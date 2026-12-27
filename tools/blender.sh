#!/bin/bash
# próba renderu w Blenderze: czeka na run workflow blender dla HEAD, pobiera obrazy do out/blender/ i wypisuje czasy (WYNIK…)
R=andyheree-design/stadt-cloud; cd ~/stadt-cloud || exit 9; rm -rf out/blender; mkdir -p out/blender; sleep 5
K=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2); H="Authorization: Bearer $K"; SHA=${1:-$(git rev-parse HEAD)}
J(){ curl -s -m 30 -H "$H" "https://api.github.com/repos/$R/$1"; }
for i in $(seq 200); do S=$(J "actions/workflows/blender.yml/runs?head_sha=$SHA" | python -c "import json,sys;r=json.load(sys.stdin).get('workflow_runs',[]);print(r[0]['id'],r[0]['status'],r[0]['conclusion']) if r else print('- - -')" | tr -d '\r'); [[ $S == *completed* ]] && break; sleep 12; done
ID=${S%% *}; echo "run $S"
J "actions/runs/$ID/jobs" | python -c "import json,sys;[print(j['id'],j['conclusion'],j['name'].replace(' ','_')) for j in json.load(sys.stdin)['jobs']]" | tr -d '\r' | while read -r j c n; do echo "== $n $c"; curl -sL -m 60 -H "$H" "https://api.github.com/repos/$R/actions/jobs/$j/logs" | grep -E "WYNIK|GLB|glb|heute|rror" | grep -v "echo\|grep" | cut -c30-330 | head -12; done
J "actions/runs/$ID/artifacts" | python -c "import json,sys;[print(a['name'],a['archive_download_url']) for a in json.load(sys.stdin)['artifacts']]" | tr -d '\r' | while read -r n u; do curl -sL -m 180 -H "$H" "$u" -o out/blender/$n.zip; python -I -m zipfile -e out/blender/$n.zip out/blender && rm out/blender/$n.zip; done; ls -la out/blender | cut -c25-
