#!/usr/bin/env bash
# scenografie zewnętrzne E14 w chmurze: arg = „strasse14 live14 …” → wynik/*.glb + klatki próbne *.png
set -euo pipefail
sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libgl1-mesa-dri libxrender1 libxfixes3 >/dev/null
T=$(mktemp -d); mkdir "$T/b" "$T/s"; for i in 1 2 3 4; do curl -sSfL --retry 5 --retry-all-errors -o "$T/b.tar.xz" https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz && tar xJf "$T/b.tar.xz" -C "$T/b" --strip-components=1 && break; sleep 8; done; rm -f "$T/b.tar.xz"
PY=$(ls "$T"/b/5.3/python/bin/python3* | head -1); "$PY" -m pip -q install pillow 2>/dev/null || { "$PY" -m ensurepip -q; "$PY" -m pip -q install pillow; }
export SCHRIFT="$T/s"; mkdir -p wynik out/kulisse_a public/stadt/w14; B=("$T/b/blender" -b --factory-startup --python-exit-code 3 -P tools/blender/kulisse_a.py --)
R=0; F="^(MODELL|KNOTEN|TEILE|GROSS|BILD)|Error|assert|line [0-9]+, in"
for n in ${1//bild/}; do  # „bild” to nie model (B-101)
  V=$n; if [ "$n" = absturz14 ]; then V="strasse14 absturz14"; fi
  "${B[@]}" bau $V > "wynik/bau_$n.txt" 2>&1 || R=3
  { grep -E "$F" "wynik/bau_$n.txt" || true; } | cut -c1-1000 | tail -20
  if [ -f "public/stadt/w14/$n.glb" ]; then cp "public/stadt/w14/$n.glb" wynik/; "${B[@]}" bild "$n" > "wynik/bild_$n.txt" 2>&1 || R=4; { grep -E "$F" "wynik/bild_$n.txt" || true; } | cut -c1-300 | tail; fi
done
cp out/kulisse_a/*_[0-9].png wynik/ 2>/dev/null || true
# za ciężkie sceny: bezstratne meshopt jak w kulisse_b.sh, potem twarda bramka 40 MB
mkdir "$T/p"; cp tools/blender/welt_pack.mjs "$T/p/"
for f in wynik/*.glb; do [ "$(stat -c%s "$f")" -le 41943040 ] && continue
  [ -d "$T/p/node_modules" ] || (cd "$T/p"; npm init -y >/dev/null; npm i --no-audit --no-fund --silent @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer@0.22)
  node "$T/p/welt_pack.mjs" "$f" "$T/p/aus.glb" && mv "$T/p/aus.glb" "$f" || R=5; [ "$(stat -c%s "$f")" -le 41943040 ] || { echo "Error: $f nadal > 40 MB"; R=5; }; done; exit $R
