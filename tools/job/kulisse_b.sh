#!/usr/bin/env bash
# scenografie Montego (tools/blender/kulisse_b.py) w chmurze: Blender 5.3 → GLB + klatki próbne. Arg: „buehne14 laden14 bild”
set -euo pipefail; export NEEDRESTART_SUSPEND=1
sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libgl1-mesa-dri libxrender1 libxfixes3 >/dev/null
T=$(mktemp -d); mkdir "$T/b"; for i in 1 2 3 4; do curl -sSfL --retry 5 --retry-all-errors -o "$T/b.tar.xz" https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz && tar xJf "$T/b.tar.xz" -C "$T/b" --strip-components=1 && break; sleep 8; done; rm -f "$T/b.tar.xz"
PY=$(ls "$T"/b/5.3/python/bin/python3* | head -1); "$PY" -m pip -q install pillow 2>/dev/null || { "$PY" -m ensurepip -q; "$PY" -m pip -q install pillow; }
U=https://raw.githubusercontent.com/google/fonts/main/ofl; for f in anton/Anton-Regular.ttf lilitaone/LilitaOne-Regular.ttf vt323/VT323-Regular.ttf; do curl -sSfL -o "$T/$(basename $f)" "$U/$f"; done; export SCHRIFT="$T"
mkdir -p out/kulisse_b wynik; "$T/b/blender" -b --factory-startup -P tools/blender/kulisse_b.py -- $1 > wynik/blender.txt 2>&1 || true
grep -E "^(MODELL|BILD|WEZLY|ZADUZO)|Error|assert|kulisse_b.*py\", line" wynik/blender.txt | cut -c1-600 | tail -40
for n in $1; do cp "public/stadt/w14/$n.glb" wynik/ 2>/dev/null || true; done; cp out/kulisse_b/*14_*.png wynik/ 2>/dev/null || true
ls -la wynik; ls wynik/*.glb >/dev/null; ! grep -q "^Error" wynik/blender.txt
# za ciężkie sceny: bezstratne meshopt (bramka: węzły i trójkąty bez zmian, ≤ 40 MB)
mkdir "$T/p"; cp tools/blender/welt_pack.mjs "$T/p/"
for f in wynik/*.glb; do [ "$(stat -c%s "$f")" -le 41943040 ] && continue
  [ -d "$T/p/node_modules" ] || (cd "$T/p"; npm init -y >/dev/null; npm i --no-audit --no-fund --silent @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer@0.22)
  node "$T/p/welt_pack.mjs" "$f" "$T/p/aus.glb" && mv "$T/p/aus.glb" "$f"; done
