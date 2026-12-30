#!/bin/bash
# Modele na karcie: SCENES="garage14 kappe14" → /out/<nazwa>.glb (tools/blender/back_gpu.py). Bezpieczniki jak w pod_start.sh.
set -u; mkdir -p /out; log(){ echo "$(date +%T) $*" | tee -a /out/status.txt; }
kill_self(){ for i in 1 2 3; do curl -s -o /dev/null -X DELETE -H "Authorization: Bearer $RUNPOD_API_KEY" "https://api.runpod.io/v2/pods/$RUNPOD_POD_ID"; sleep 20; done; }
( sleep $(( ${MAXH:-1} * 3600 )); log "LIMIT CZASU"; kill_self ) &
( cd /out; nohup python3 -m http.server 8000 >/dev/null 2>&1 & )
fail(){ log "BLAD KONCOWY $*"; sleep 600; kill_self; sleep infinity; }
log "start modele: $SCENES"; nvidia-smi -L >> /out/status.txt 2>&1; export DEBIAN_FRONTEND=noninteractive
apt-get install -y -qq git xz-utils nodejs npm libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libxrender1 libxfixes3 >/dev/null 2>&1 || log "uwaga: apt niepełny"
git clone -q --depth 1 https://github.com/andyheree-design/stadt-cloud /app && cd /app || fail repo
mkdir -p /b; curl -sSfL --retry 5 --retry-all-errors https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz | tar xJ -C /b --strip-components=1 || fail blender
log "setup ok"; mkdir -p /pack && cp tools/blender/welt_pack.mjs /pack/
for n in $SCENES; do
  /b/blender -b --factory-startup --python-exit-code 1 -P tools/blender/back_gpu.py -- "public/stadt/w14/$n.glb" "/tmp/$n.glb" "${PX:-4096}" "${N:-512}" > /out/err.txt 2>&1 || fail "$n"
  grep -E "KARTA|SREDNIA|MODELL" /out/err.txt >> /out/gpu.txt; mv "/tmp/$n.glb" "/out/$n.glb"; log "OK $n-"
done
log KONIEC; sleep 600; kill_self; sleep infinity
