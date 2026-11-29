#!/bin/bash
# czeka na run "stills", pobiera sheet do out/sheet_${EP:-e06}/
EP=${1:-e06}; R=andyheree-design/stadt-cloud; cd ~/stadt-cloud
T=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2); H="Authorization: Bearer $T"
sleep 30
ID=$(curl -s -H "$H" "https://api.github.com/repos/$R/actions/workflows/stills.yml/runs?per_page=1" | python -c "import json,sys;print(json.load(sys.stdin)['workflow_runs'][0]['id'])")
echo "run $ID"
while :; do C=$(curl -s -H "$H" "https://api.github.com/repos/$R/actions/runs/$ID" | python -c "import json,sys;d=json.load(sys.stdin);print(d['status'],d['conclusion'])"); [[ $C == completed* ]] && break; sleep 60; done
echo "$C"
A=$(curl -s -H "$H" "https://api.github.com/repos/$R/actions/runs/$ID/artifacts" | python -c "import json,sys;print([a['archive_download_url'] for a in json.load(sys.stdin)['artifacts'] if a['name']=='sheet'][0])")
mkdir -p out/sheet_${EP:-e06} && curl -sL -H "$H" "$A" -o out/sheet_${EP:-e06}/s.zip && cd out/sheet_${EP:-e06} && unzip -oq s.zip && ls
curl -s -H "$H" "https://api.github.com/repos/$R/actions/runs/$ID/jobs" | python -X utf8 -c "
import json,sys
from datetime import datetime
P=lambda s: datetime.fromisoformat(s.replace('Z','+00:00'))
for x in json.load(sys.stdin)['jobs']: print(x['name'],x['conclusion'],(P(x['completed_at'])-P(x['started_at'])).seconds//60,'min')"
