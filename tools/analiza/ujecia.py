"""Rozbiór filmu ujęcie po ujęciu: arkusz (środek każdego ujęcia, numer, czas, co słychać) + liczby do porównania z wzorem.
python -X utf8 tools/analiza/ujecia.py film.mp4 text.json arkusz.jpg [kolumn]   (text.json: [{s,e,t,w:[[s,e,słowo]]}] z tools/analiza/mowa.py)"""
import sys, json, subprocess, statistics as st
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scenedetect import detect, ContentDetector
f, tx, out = sys.argv[1:4]; kol = int(sys.argv[4]) if len(sys.argv) > 4 else 12
L = [(a.get_seconds(), b.get_seconds()) for a, b in detect(f, ContentDetector(threshold=22, min_scene_len=12))]
W = [w for z in json.load(open(tx, encoding="utf-8")) for w in z["w"]]; B, H = 150, 267; F = ImageFont.truetype("arial.ttf", 13)
def bild(t, w=B, h=H): return Image.frombytes("RGB", (w, h), subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout)
Z = -(-len(L) // kol); A = Image.new("RGB", (kol * (B + 4), Z * (H + 50)), "white"); d = ImageDraw.Draw(A)
for i, (a, b) in enumerate(L):
    x, y = i % kol * (B + 4), i // kol * (H + 50); A.paste(bild((a + b) / 2), (x, y)); s = " ".join(w[2] for w in W if a - .1 <= w[0] < b - .1); d.text((x + 2, y + H + 1), f"{i + 1}. {a:.1f} ({b - a:.1f})", fill="red", font=F); z = ""; n = 0
    for w in s.split():
        if len(z) + len(w) > 22: d.text((x + 2, y + H + 15 + n * 12), z, fill="black", font=ImageFont.truetype("arial.ttf", 11)); z = ""; n += 1
        if n > 2: break
        z += w + " "
    else: d.text((x + 2, y + H + 15 + n * 12), z, fill="black", font=ImageFont.truetype("arial.ttf", 11))
A.save(out, quality=82); D = [b - a for a, b in L]; print(f"{len(L)} ujęć | mediana {st.median(D):.2f} s | najdłuższe {max(D):.1f} | {len(W)} słów, {len(W) / L[-1][1]:.2f} słowa/s | {A.size}")
