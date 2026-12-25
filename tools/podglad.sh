#!/bin/bash
# Podgląd pierwszych kawałków z artefaktów GHA w trakcie runu (nie czeka na cały film). Lekki mux lokalnie (kilka s wideo -c copy).
# Użycie: bash tools/podglad.sh RUNID OD DO mix.wav out.mp4    np. 0 3 = kawałki 00–03 (~10 s)
RUNID=$1; A=$2; B=$3; MIX=$4; OUT=$5; R=andyheree-design/stadt-cloud; cd ~/stadt-cloud || exit 9
T=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2); H="Authorization: Bearer $T"
idx=$(python -X utf8 -c "print(' '.join(f'{i:02d}' for i in range($A,$B+1)))")
while :; do
  st=$(curl -s -H "$H" "https://api.github.com/repos/$R/actions/runs/$RUNID/jobs?per_page=50" | python -X utf8 -c "
import json,sys
w=set('$idx'.split()); j=[x for x in json.load(sys.stdin).get('jobs',[]) if x['name'].startswith('render (') and x['name'][8:10] in w]
bad=[x['name'] for x in j if x['status']=='completed' and x['conclusion']!='success']
print('FAIL '+','.join(bad) if bad else ('OK' if len(j)==len(w) and all(x['status']=='completed' for x in j) else 'WAIT'))" 2>/dev/null)
  case "$st" in OK) break;; FAIL*) echo "PODGLAD BLAD: $st"; exit 3;; esac
  sleep 20
done
D=out/podglad_$RUNID; rm -rf "$D"; mkdir -p "$D"; : > "$D/list.txt"
arts=$(curl -s -H "$H" "https://api.github.com/repos/$R/actions/runs/$RUNID/artifacts?per_page=100")
for i in $idx; do
  u=$(echo "$arts" | python -X utf8 -c "import json,sys; a=[x['archive_download_url'] for x in json.load(sys.stdin)['artifacts'] if x['name']=='part_$i']; print(a[0] if a else '')")
  [ -z "$u" ] && { echo "PODGLAD BLAD: brak artefaktu part_$i"; exit 4; }
  curl -sL -H "$H" -o "$D/p$i.zip" "$u" && python -I -m zipfile -e "$D/p$i.zip" "$D/z$i" || { echo "PODGLAD BLAD: pobranie part_$i"; exit 5; }
  echo "file 'z$i/part_$i.mp4'" >> "$D/list.txt"
done
ffmpeg -v error -y -f concat -safe 0 -i "$D/list.txt" -c copy "$D/v.mp4" || { echo "PODGLAD BLAD: concat"; exit 6; }
# B-45: miks już zmasterowany w builderze idzie bez zmian
I=$(ffmpeg -hide_banner -nostats -i "$MIX" -af ebur128 -f null - 2>&1 | grep -o "I: *-[0-9.]* LUFS" | tail -1 | grep -o "[-][0-9.]*")
AF=$(python -c "print('aresample=48000' if -14.5 <= float('$I') <= -12.5 else 'loudnorm=I=-12:TP=-1:LRA=11,aresample=48000')")
ffmpeg -v error -y -i "$D/v.mp4" -i "$MIX" -map 0:v -map 1:a -c:v copy -af "$AF" \
  -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT" || { echo "PODGLAD BLAD: mux"; exit 7; }
echo "PODGLAD GOTOWY $OUT $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT") s"
