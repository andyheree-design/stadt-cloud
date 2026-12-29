# Ben z Blendera (E14+): części → wynik/ben_*.glb. Arg = nazwy części (spacja) albo puste = wszystkie.
set -uo pipefail
sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libgl1-mesa-dri libxrender1 libxfixes3 >/dev/null
T=$(mktemp -d); mkdir "$T/b"; for i in 1 2 3 4; do curl -sSfL --retry 5 --retry-all-errors -o "$T/b.tar.xz" https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz && tar xJf "$T/b.tar.xz" -C "$T/b" --strip-components=1 && break; sleep 8; done; rm -f "$T/b.tar.xz"
curl -sSfL --retry 5 --retry-all-errors -o "$T/Anton-Regular.ttf" https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf; export SCHRIFT="$T"
mkdir -p wynik public/stadt/f12; rm -f public/stadt/f12/ben_*.glb; "$T/b/blender" -b --factory-startup --python-exit-code 1 -P tools/blender/ben14.py -- $1 > wynik/blender.txt 2>&1; K=$?
grep -E "Error|assert|Traceback|ben14.py\", line|BRAK|kB|ścian" wynik/blender.txt | cut -c1-400 | tail -30; cp public/stadt/f12/ben_*.glb wynik/; ls -la wynik; N=$(ls wynik/ben_*.glb | wc -l); [ $K = 0 ] && [ "$N" = "$(echo $1 | wc -w)" ]
