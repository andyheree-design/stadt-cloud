#!/usr/bin/env bash
# E14: figurka Montego do filmu w chmurze: Blender → public/stadt/w14/monte_*.glb + monte.json (spakowane do wynik/). Arg: „held” albo „export held”. Kończy się błędem, gdy brakuje części, klucza mimiki albo plik ma > 25 MB. Pobranie do repo: python -X utf8 tools/held.py
set -euo pipefail
# oficjalny serwer, w razie odmowy (403 z chmury) oficjalny mirror
lade(){ curl -sSfL --retry 1 -o "$2" "https://download.blender.org/$1" || curl -sSfL --retry 4 --retry-all-errors -o "$2" "https://mirrors.dotsrc.org/blender/$1"; }
sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libgl1-mesa-dri libxrender1 libxfixes3 unzip >/dev/null
T=$(mktemp -d); mkdir "$T/b"; for i in 1 2 3 4; do lade release/Blender5.3/blender-5.3.1-linux-x64.tar.xz "$T/b.tar.xz" && echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $T/b.tar.xz" | sha256sum -c --quiet && tar xJf "$T/b.tar.xz" -C "$T/b" --strip-components=1 && break; sleep 8; done; rm -f "$T/b.tar.xz"
lade demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip "$T/h.zip"; unzip -q "$T/h.zip" -d "$T/h"; PY=$(ls "$T"/b/5.3/python/bin/python3* | head -1); "$PY" -m pip -q install pillow 2>/dev/null || { "$PY" -m ensurepip -q; "$PY" -m pip -q install pillow; }; H=$(find "$T/h" -name human_base_meshes_bundle.blend | head -1)
mkdir -p out wynik; F=https://raw.githubusercontent.com/google/fonts/main/ofl; curl -sSfL -o "$T/UnifrakturCook-Bold.ttf" $F/unifrakturcook/UnifrakturCook-Bold.ttf; curl -sSfL -o "$T/Anton-Regular.ttf" $F/anton/Anton-Regular.ttf; export SCHRIFT="$T"
rm -f public/stadt/w14/monte*; "$T/b/blender" -b "$H" --python-exit-code 1 -P tools/blender/monte14.py -- $1 > wynik/blender.txt 2>&1 || KOD=$?
grep -E "^(MIARY|BRAUEN|NOWA|LID|KAPPE|MIMIKA|MODELL|TEILE|WARGA|KLUCZE|SKORA|HELD|BILD)|Error|assert|line [0-9]+, in|Traceback" wynik/blender.txt | grep -v "gql\|login_man" | cut -c1-600 | tail -30
[ -z "${KOD:-}" ] || { tail -5 wynik/blender.txt; echo "Blender: błąd eksportu"; exit 1; }; test -s public/stadt/w14/monte.json
mkdir "$T/p"; cp tools/blender/held_pack.mjs "$T/p/"; (cd "$T/p"; npm init -y >/dev/null; npm i --no-audit --no-fund --silent @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer@0.22 sharp)
for n in monte_kopf monte_haar monte_koerper monte_glieder; do node "$T/p/held_pack.mjs" "public/stadt/w14/$n.glb" "wynik/$n.glb"; done
cp public/stadt/w14/monte.json wynik/; cp out/monte/monte?.png wynik/ 2>/dev/null || true; ls -la wynik
