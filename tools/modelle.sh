#!/bin/bash
# B-65: czeka na arkusz modeli i pobiera pełną rozdzielczość do out/modelle/. Użycie: bash tools/modelle.sh
cd ~/stadt-cloud || exit 9
# --ok: potwierdzenie, że KAŻDA komórka arkusza została obejrzana (skrót plików modeli sprawdza preflight)
MODELE="src/videos/stadt/R6.tsx src/videos/stadt/R7.tsx src/videos/stadt/Haar12.tsx src/videos/stadt/Biene11.tsx src/videos/stadt/Mama11.tsx src/videos/stadt/Modelle.tsx tools/blender/figur12.py"
if [ "$1" = --ok ]; then cat $MODELE | tr -d '\r' | sha256sum | cut -d' ' -f1 > tools/modelle_ok.txt; echo "modele zatwierdzone"; exit 0; fi
bash tools/czekaj_stills.sh modelle > out/s_modelle.txt 2>&1; grep -E "^run|failure|success" out/s_modelle.txt | head -8
ID=$(grep -o "^run [0-9]*" out/s_modelle.txt | cut -d' ' -f2); T=$(printf 'protocol=https\nhost=github.com\n\n' | git credential fill 2>/dev/null | grep ^password= | cut -d= -f2); H="Authorization: Bearer $T"; mkdir -p out/modelle; rm -f out/modelle/*.png
grep -q failure out/s_modelle.txt && { echo "NIEUDANE: przebieg $ID"; exit 1; }
curl -s -H "$H" "https://api.github.com/repos/andyheree-design/stadt-cloud/actions/runs/$ID/artifacts" | python -c "import json,sys;[print(a['id'],a['archive_download_url']) for a in json.load(sys.stdin)['artifacts'] if a['name'].startswith('stills_')]" | tr -d '\r' | while read i u; do curl -sL -H "$H" "$u" -o out/modelle/$i.zip && unzip -oq out/modelle/$i.zip -d out/modelle; done
rm -f out/modelle/*.zip; ls -la out/modelle | cut -c30-90
