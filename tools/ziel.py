"""Porównanie z filmem-wzorem obok siebie (B-98): ziel.py <ep> obraz=nr_ujęcia ... → out/<ep>_ziel.jpg i stempel w folgen/<ep>.json (pole „ziel_vergleich”)."""
import json, os, subprocess, sys, time
from PIL import Image, ImageOps
ZIEL = os.path.expanduser("~/tiktok-ref/ziel"); ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def kadr(nr, w=540, h=960):
    a, b = json.load(open(os.path.join(ZIEL, "cuts.json")))[nr]
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str((a + b) / 2), "-i", os.path.join(ZIEL, "video.mp4"), "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.frombytes("RGB", (w, h), r)
if __name__ == "__main__":
    ep, paare = sys.argv[1], [a.rsplit("=", 1) for a in sys.argv[2:]]; assert paare, "podaj pary obraz=nr_ujęcia"
    A = Image.new("RGB", (540 * len(paare), 1920))
    for i, (f, n) in enumerate(paare): A.paste(ImageOps.fit(Image.open(f).convert("RGB"), (540, 960)), (540 * i, 0)); A.paste(kadr(int(n)), (540 * i, 960))
    z = os.path.join(ROOT, "out", ep + "_ziel.jpg"); A.save(z, quality=88); p = os.path.join(ROOT, "folgen", ep + ".json"); D = json.load(open(p, encoding="utf-8")); D["ziel_vergleich"] = {"film": "7724700676978248999", "ujecia": [int(n) for _, n in paare], "data": time.strftime("%Y-%m-%d %H:%M")}
    json.dump(D, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(z)
