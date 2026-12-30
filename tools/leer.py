#!/usr/bin/env python3
"""B-109: klatki prawie bez treści (pełnoekranowy pas, jednolity kolor). python -X utf8 tools/leer.py film.mp4 → kod 1 i czasy"""
import subprocess, sys, numpy as np
W, H = 54, 96
r = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
F = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3).astype(np.float32); G = np.concatenate([F[:, :69], F[:, 80:]], 1)  # bez pasa napisów
s = G.std((1, 2)).mean(1); z = np.flatnonzero(s < 28); assert len(F), "brak klatek"
print(f"klatek {len(F)}, puste: {[f'{i / 60:.2f} s' for i in z] or 'brak'}"); sys.exit(bool(len(z)))
