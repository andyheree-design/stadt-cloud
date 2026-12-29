#!/usr/bin/env bash
# głowa Montego w chmurze: Blender 5.3 + Human Base Meshes (CC0, blender.org) → GLB + klatki próbne. Arg: „export bild” itp.
set -euo pipefail
sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libgl1-mesa-dri libxrender1 libxfixes3 unzip >/dev/null
T=$(mktemp -d); mkdir "$T/b"; curl -sSL https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz | tar xJ -C "$T/b" --strip-components=1
curl -sSL -o "$T/h.zip" https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip; unzip -q "$T/h.zip" -d "$T/h"; H=$(find "$T/h" -name human_base_meshes_bundle.blend | head -1)
mkdir -p out wynik; pip -q install pillow; python tools/blender/monte_tattoo.py "$T"; export TATTOO="$T"; "$T/b/blender" -b "$H" -P tools/blender/monte14.py -- $1 > wynik/blender.txt 2>&1 || true
grep -E "^(KAPPE|DOMY|MIMIKA|BILD|MODELL|TEILE|WARGA|AUGE)|Error|assert|line [0-9]+, in" wynik/blender.txt | grep -v "gql\|login_man" | cut -c1-260 | tail -30
cp out/monte/*.png wynik/ 2>/dev/null || true; cp public/stadt/w12/monte*.glb wynik/ 2>/dev/null || true; ls -la wynik; [ -f wynik/monte.glb ]
