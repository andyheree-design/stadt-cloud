# Memy E15 → wynik/patrick15.glb, kartoffel15.glb, baum15.glb, memes.png
set -uo pipefail
sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxkbcommon0 libsm6 libgl1 libegl1 libgl1-mesa-dri libxrender1 libxfixes3 >/dev/null
T=$(mktemp -d); mkdir "$T/b"; for i in 1 2 3 4; do curl -sSfL --retry 5 --retry-all-errors -o "$T/b.tar.xz" https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz && tar xJf "$T/b.tar.xz" -C "$T/b" --strip-components=1 && break; sleep 8; done; rm -f "$T/b.tar.xz"
mkdir -p wynik; "$T/b/blender" -b --factory-startup --python-exit-code 1 -P tools/blender/memes15.py > wynik/blender.txt 2>&1; K=$?
python3 tools/blender/przytnij14.py wynik/patrick15.glb wynik/kartoffel15.glb wynik/baum15.glb || K=1
grep -E "Error|assert|Traceback|tiere14.py\", line|kB|kolce" wynik/blender.txt | cut -c1-400 | tail -30; ls -la wynik; [ $K = 0 ]
