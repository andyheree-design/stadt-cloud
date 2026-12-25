#!/bin/bash
# czeka na najnowszy run stills (grafiki kanału) i pobiera pełne PNG do out/kanal/
R=andyheree-design/stadt-cloud; cd ~/stadt-cloud || exit 9; mkdir -p out/kanal; sleep 12
T=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2); H="Authorization: Bearer $T"; SHA=$(git rev-parse HEAD)
ID=$(curl -s -H "$H" "https://api.github.com/repos/$R/actions/workflows/stills.yml/runs?head_sha=$SHA&per_page=1" | python -c "import json,sys;print(json.load(sys.stdin)['workflow_runs'][0]['id'])") || { echo "brak runu dla $SHA"; exit 3; }
while :; do C=$(curl -s -H "$H" "https://api.github.com/repos/$R/actions/runs/$ID" | python -c "import json,sys;d=json.load(sys.stdin);print(d['status'],d['conclusion'])"); [[ $C == completed* ]] && break; sleep 10; done; echo "run $ID $C"
curl -s -H "$H" "https://api.github.com/repos/$R/actions/runs/$ID/artifacts" | python -c "import json,sys;[print(a['archive_download_url']) for a in json.load(sys.stdin)['artifacts'] if a['name'].startswith('stills_')]" | tr -d '\r' | while read -r u; do curl -sL -H "$H" "$u" -o out/kanal/s.zip && python -I -m zipfile -e out/kanal/s.zip out/kanal; done; rm -f out/kanal/s.zip; ls -la out/kanal
