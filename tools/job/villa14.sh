#!/usr/bin/env bash
# willa + camper (tools/blender/villa14.py) w chmurze. Arg: „villa14 bild”
set -euo pipefail; export NEEDRESTART_SUSPEND=1
sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libgl1-mesa-dri libxrender1 libxfixes3 >/dev/null
T=$(mktemp -d); mkdir "$T/b"; for i in 1 2 3 4; do curl -sSfL --retry 5 --retry-all-errors -o "$T/b.tar.xz" https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz && tar xJf "$T/b.tar.xz" -C "$T/b" --strip-components=1 && break; sleep 8; done; rm -f "$T/b.tar.xz"
PY=$(ls "$T"/b/5.3/python/bin/python3* | head -1); "$PY" -m pip -q install pillow 2>/dev/null || { "$PY" -m ensurepip -q; "$PY" -m pip -q install pillow; }
U=https://raw.githubusercontent.com/google/fonts/main/ofl; for f in anton/Anton-Regular.ttf lilitaone/LilitaOne-Regular.ttf vt323/VT323-Regular.ttf; do curl -sSfL -o "$T/$(basename $f)" "$U/$f"; done; export SCHRIFT="$T"
mkdir -p out/kulisse_b wynik; "$T/b/blender" -b --factory-startup -P tools/blender/villa14.py -- $1 > wynik/blender.txt 2>&1 || true
grep -E "^(MODELL|BILD|WEZLY|ZADUZO)|Error|assert|\.py\", line" wynik/blender.txt | cut -c1-600 | tail -30
cp public/stadt/w14/villa14.glb wynik/ 2>/dev/null || true; cp out/kulisse_b/villa14_*.png wynik/ 2>/dev/null || true
ls wynik/villa14.glb >/dev/null; ! grep -q "^Error" wynik/blender.txt
# arkusz: ujęcie główne duże + 4 małe
"$PY" - <<'PY'
from PIL import Image
a = Image.new("RGB", (1000, 889)); P = lambda i: Image.open(f"wynik/villa14_{i}.png").convert("RGB")
a.paste(P(0).resize((500, 889), Image.LANCZOS), (0, 0))
for i in range(4): a.paste(P(i + 1).resize((250, 444), Image.LANCZOS), (500 + 250 * (i % 2), 445 * (i // 2)))
a.save("wynik/arkusz_villa14.jpg", quality=90)
PY
