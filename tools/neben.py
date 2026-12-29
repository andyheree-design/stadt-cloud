#!/usr/bin/env python3
"""Arkusz porównawczy z dowolnych źródeł: python -X utf8 tools/neben.py aus.jpg "Prawdziwy" film.mp4@3.2 foto.jpg -- "Nasz" render.png film2.mp4@1.0 …   (każdy „--” zaczyna nowy rząd; film@sekunda = klatka; film@sekunda~ = odbicie lustrzane; plik#x,y,w,h = wycinek w ułamkach 0–1)"""
import re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
W, H = 300, 420
def bild(s):
    s, _, k = s.partition("#"); m = re.match(r"(.+\.(?:mp4|mov|webm))@([\d.]+)(~?)$", s, re.I)
    if m: import io; b = Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", m[2], "-i", m[1], "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout)).convert("RGB"); b = ImageOps.mirror(b) if m[3] else b
    else: b = Image.open(s).convert("RGB")
    if k: x, y, w, h = map(float, k.split(",")); b = b.crop((int(x * b.width), int(y * b.height), int((x + w) * b.width), int((y + h) * b.height)))
    return ImageOps.pad(b, (W, H), color="#202020")
if __name__ == "__main__":
    aus, R = sys.argv[1], [[]]
    for a in sys.argv[2:]: R.append([]) if a == "--" else R[-1].append(a)
    A = Image.new("RGB", (max(len(r) - 1 for r in R) * W, len(R) * (H + 26)), "white"); d = ImageDraw.Draw(A)
    for j, (t, *b) in enumerate(R): d.text((6, j * (H + 26) + 5), t, fill="black", font=ImageFont.load_default(16)); [A.paste(bild(x), (i * W, j * (H + 26) + 26)) for i, x in enumerate(b)]
    A.save(aus, quality=86); print(aus, A.size)
