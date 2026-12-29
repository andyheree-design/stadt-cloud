#!/usr/bin/env python3
"""Ruch, montaż i dźwięk filmu w jednym poleceniu (zastępuje ręczne pomiary z 29.12).
python -X utf8 tools/analiza/ruch.py <film.mp4> <folder_wyjścia> [nr_ujęć,po,przecinku]  → ruch.jpg (pas klatek na ujęcie), cuts.json, pomiar.md
Bez listy ujęć wybiera hook (0, 1), ujęcia z największym ruchem i dwa ostatnie. Porównanie dwóch filmów: uruchom dla obu i zestaw pomiar.md."""
import json, pathlib, subprocess, sys, numpy as np
from PIL import Image, ImageDraw
F, O = sys.argv[1], pathlib.Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True); FPS, W, H, N = 15, 120, 214, 12
K = O / "klein.mp4"   # jedno dekodowanie dużego pliku, reszta z małej kopii
if not K.exists(): subprocess.run(["ffmpeg", "-v", "error", "-y", "-skip_loop_filter", "all", "-i", F, "-vf", "scale=180:-2,fps=30", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-c:a", "aac", str(K)], check=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(K), "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; V = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
c = O / "cuts.json"
if c.exists(): L = json.loads(c.read_text())
else:
    from scenedetect import detect, ContentDetector
    L = [(a.seconds, b.seconds) for a, b in detect(str(K), ContentDetector(threshold=22, min_scene_len=8))] or [(0, len(V) / FPS)]; c.write_text(json.dumps(L))
g = V.mean(3, dtype=np.float32); D = np.abs(np.diff(g, axis=0)).mean((1, 2)); bew = [float(D[int(a * FPS) + 1:max(int(a * FPS) + 2, int(b * FPS) - 1)].mean()) if int(b * FPS) - int(a * FPS) > 3 else 0. for a, b in L]
wahl = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else sorted({0, min(1, len(L) - 1), max(0, len(L) - 2), len(L) - 1, *np.argsort(bew)[-6:].tolist()})
A = Image.new("RGB", (N * W, len(wahl) * H))
for j, k in enumerate(wahl):
    a, b = L[k]
    for i in range(N): t = a + (b - a) * (i + .3) / N; m = Image.fromarray(V[min(len(V) - 1, int(t * FPS))]); ImageDraw.Draw(m).text((3, 3), f"{k} +{t - a:.2f}", fill="yellow"); A.paste(m, (i * W, j * H))
A.save(O / "ruch.jpg", quality=80)
SR = 16000; y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(K), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); d = [b - a for a, b in L]
M = [f"# Pomiar {pathlib.Path(F).name}", f"- długość {len(V) / FPS:.1f} s, ujęć {len(L)}, mediana {np.median(d):.2f} s, najkrótsze {min(d):.2f}, najdłuższe {max(d):.2f}", f"- ruch w ujęciu (0–255 na klatkę): mediana {np.median(bew):.2f}, najspokojniejsze {np.argsort(bew)[:4].tolist()}, najżywsze {np.argsort(bew)[-4:].tolist()}"]
if len(y) > SR:
    w = int(.15 * SR); R = y[:len(y) // w * w].reshape(-1, w); db = 20 * np.log10(np.sqrt((R ** 2).mean(1)) + 1e-7); h = 160; e = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); ld = np.log(e + 1e-4); on = np.maximum(0, ld[3:] - ld[:-3]); T = (np.arange(len(on)) + 3) * h / SR; ak = [bool((on[np.abs(T - a) < .08] > 1.0).any()) for a, b in L[1:]]
    o = on - on.mean(); ac = np.fft.irfft(np.abs(np.fft.rfft(o, 2 * len(o))) ** 2)[:len(o)]; ac = ac / ac[0]; q = ac[30:120]
    M += [f"- głośność okien 150 ms (dB): p5 {np.percentile(db, 5):.0f}, mediana {np.median(db):.0f}, p95 {np.percentile(db, 95):.0f}; przerwy poniżej −40 dB: {(db < -40).mean() * 100:.0f} %", f"- bit (0 = brak, >0,3 = wyraźna muzyka): {q.max():.2f}; akcent dźwięku na cięciu: {sum(ak)} z {len(ak)}"]
(O / "pomiar.md").write_text("\n".join(M) + "\n", encoding="utf-8"); print("\n".join(M)); print(O / "ruch.jpg")
