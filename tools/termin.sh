#!/bin/bash
# B-01: JEDYNE źródło godziny dla użytkownika. Twardy termin z API GHA:
# każdy niedokończony kawałek = start + (najdłuższy dotąd ×1,15, min 90 min) ; + 20 min oddanie/bramka/YT. Czas lokalny.
# Użycie: bash tools/termin.sh <RUNID>
RUNID=$1; R=andyheree-design/stadt-cloud; cd ~/stadt-cloud || exit 9
T=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2)
curl -s -H "Authorization: Bearer $T" "https://api.github.com/repos/$R/actions/runs/$RUNID/jobs?per_page=50" | python -X utf8 -c "
import json,sys
from datetime import datetime,timedelta,timezone
P=lambda s: datetime.fromisoformat(s.replace('Z','+00:00'))
now=datetime.now(timezone.utc); j=[x for x in json.load(sys.stdin)['jobs'] if x['name'].startswith('render')]
done=[P(x['completed_at'])-P(x['started_at']) for x in j if x['status']=='completed' and x['started_at']]
D=max(max(done or [timedelta(0)])*1.15, timedelta(minutes=90))  # floor: E05 najdłuższy 77,6 min ×1,15
ends=[(P(x['started_at']) if x['started_at'] else now)+D for x in j if x['status']!='completed']
eta=max(ends+[now])+timedelta(minutes=20)
print(f'kawałki {len(done)}/{len(j)}, najdłuższy {max(done or [timedelta(0)])}, TERMIN (z zapasem): {eta.astimezone().strftime(\"%H:%M\")}')"
