#!/bin/bash
# Arkusz → preflight → render pierwszych 10 s. Użycie: bash tools/podglad10.sh e09
EP=${1:-e09}; C="Stadt${EP^^}"; cd ~/stadt-cloud || exit 9
TR=$'\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_017JsoGxTBBUCdrFR3tzYXjq'
python -c "import json,time; json.dump({'composition':'$C','ep':'$EP','try':int(time.time())},open('stills.json','w'))"
git add stills.json tools/podglad10.sh "src/videos/stadt/${EP}Shots.tsx" && git commit -qm "$EP arkusz przed podgladem 10 s$TR" && git push -q || { echo "BLAD push arkusza"; exit 1; }
bash tools/czekaj_stills.sh "$EP" 2>&1 | tail -2
PYTHONIOENCODING=utf-8 python tools/preflight.py "$C" 2>&1 | grep -v "^uwaga" | tail -5 | cut -c1-220 | tee out/pre.txt
grep -q "PREFLIGHT $C: OK" out/pre.txt || { echo "STOP: preflight nie przeszedl, render nie wyslany"; exit 2; }
python -c "import json,time; json.dump({'composition':'$C','chunks':20,'limit':600,'start':0,'try':int(time.time())},open('render.json','w'))"
git add render.json && git commit -qm "$EP podglad pierwszych 10 s$TR" && git push -q || { echo "BLAD push renderu"; exit 3; }
echo "RENDER 10 s WYSLANY $(git log --oneline -1)"
