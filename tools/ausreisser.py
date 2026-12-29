#!/usr/bin/env python3
"""B-107: klatka, której fragment różni się od OBU sąsiadów, choć sąsiedzi są do siebie podobni (np. czarna twarz na 1 klatce, bramka YAVG tego nie widzi).
python -X utf8 tools/ausreisser.py film.mp4 → kod 1 i numery klatek"""
import subprocess, sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); W, H = 54, 96
r = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
F = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3).astype(np.int16); aus = []
for d in (1, 2):   # 1 = jedna zła klatka, 2 = dwie z rzędu
    for i in range(len(F)):
        a, b = F[i - 1] if i else None, F[i + d] if i + d < len(F) else None
        if a is None: a = F[d + 1] if len(F) > d + 1 else b
        if b is None: b = F[i - 2]
        x, da, db, ab = F[i], np.abs(F[i] - a).max(2), np.abs(F[i] - b).max(2), np.abs(a - b).max(2)
        n = int(((da > 45) & (db > 45) & (ab < 14)).sum())
        if n >= 6: aus.append((i, n))
g = {i: max(n for j, n in aus if j == i) for i, _ in aus}   # szybki ruch daje długie serie, awaria 1–2 klatki i duży obszar
def serie(i):
    a = b = i
    while a - 1 in g: a -= 1
    while b + 1 in g: b += 1
    return b - a + 1
# B-107 na GPU: pas powielony pięciokrotnie, czasem identycznie przez kilka
# kolejnych klatek. Wtedy porównanie z sąsiadami nie znajduje środka serii.
# Przy wysokości 96 jeden pas odpowiada 19,2 wiersza. Pomiń jednolite tła.
step = round(H / 5)
half = step // 2
bands = set()
for start in range(0,len(F),64):
    x=F[start:start+64]
    same=np.abs(x[:,step:]-x[:,:-step]).mean((1,2,3))
    diff=np.abs(x[:,half:]-x[:,:-half]).mean((1,2,3))
    for j in np.flatnonzero((same < 6) & (diff > 16)):
        bands.add(start+int(j))
z = [i for i in sorted(g) if g[i] >= 20 and serie(i) <= 2 or g[i] > 1200]
for i in bands: g[i]=W*H
z=sorted(set(z) | bands)
print(f"klatek {len(F)}, zepsute: {[(i, g[i]) for i in z] or 'brak'}"); sys.exit(bool(z))
