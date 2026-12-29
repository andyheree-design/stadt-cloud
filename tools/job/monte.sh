#!/usr/bin/env bash
# głowa Montego w chmurze: Blender 5.3 + Human Base Meshes (CC0, blender.org) → GLB + klatki próbne. Arg: „export bild” itp.
set -euo pipefail
sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libgl1-mesa-dri libxrender1 libxfixes3 unzip >/dev/null
T=$(mktemp -d); mkdir "$T/b"; for i in 1 2 3 4; do curl -sSfL --retry 5 --retry-all-errors -o "$T/b.tar.xz" https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz && tar xJf "$T/b.tar.xz" -C "$T/b" --strip-components=1 && break; sleep 8; done; rm -f "$T/b.tar.xz"
curl -sSfL --retry 6 --retry-all-errors --retry-delay 4 -o "$T/h.zip" https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip; unzip -q "$T/h.zip" -d "$T/h"; PY=$(ls "$T"/b/5.3/python/bin/python3* | head -1); "$PY" -m pip -q install pillow 2>/dev/null || { "$PY" -m ensurepip -q; "$PY" -m pip -q install pillow; }; H=$(find "$T/h" -name human_base_meshes_bundle.blend | head -1)
mkdir -p out wynik; curl -sSfL -o "$T/UnifrakturCook-Bold.ttf" https://raw.githubusercontent.com/google/fonts/main/ofl/unifrakturcook/UnifrakturCook-Bold.ttf; export SCHRIFT="$T"; curl -sSfL -o "$T/Anton-Regular.ttf" https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf; "$T/b/blender" -b "$H" -P tools/blender/monte14.py -- $1 > wynik/blender.txt 2>&1 || true
grep -E "^(KAPPE|PUNKTY|DOMY|MIMIKA|BILD|MODELL|TEILE|WARGA|AUGE)|Error|assert|line [0-9]+, in" wynik/blender.txt | grep -v "gql\|login_man" | cut -c1-260 | tail -30
cp out/monte/* wynik/ 2>/dev/null || true; cp public/stadt/w12/monte*.glb wynik/ 2>/dev/null || true; ls -la wynik; ls wynik/*.png
