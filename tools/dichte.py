# STRAŻNIK GĘSTOŚCI (B-70): ile kadru to puste pole. Każda klatka arkusza → siatka 6 × 10; pole puste = prawie bez krawędzi i bez zmian koloru.
# Użycie: python tools/dichte.py out/sheet_e12 [kolumny=7]   Próg: ≤ 30 % pustych pól na klatkę (E11 służy za porównanie, próg nie do luzowania).
import sys, glob, os, numpy as np
from PIL import Image
D = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 7; W, H = 270, 480; nr = 0; zle = []; alle = []
for p in sorted(glob.glob(os.path.join(D, "gross_*.jpg"))):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    for y in range(0, a.shape[0] - H + 1, H):
        for x in range(0, K * W, W):
            f = a[y:y + H, x:x + W]
            if f.shape[1] < W or f.mean() < 4: continue
            f = f[24:]; g = f.mean(2); k = np.hypot(np.diff(g, axis=0)[:, :-1], np.diff(g, axis=1)[:-1]); h, w = k.shape; leer = 0
            for i in range(10):
                for j in range(6):
                    s = (slice(i * h // 10, (i + 1) * h // 10), slice(j * w // 6, (j + 1) * w // 6)); leer += (k[s] > 14).mean() < 0.02 and f[s].reshape(-1, 3).std(0).max() < 14
            q = leer / 60; alle.append(q)
            if q > 0.30: zle.append((nr, q))
            nr += 1
for n, q in zle: print(f"   B-70 klatka {n}: {q:.0%} kadru puste (ma być ≤ 30 %)")
print(f"GĘSTOŚĆ: {'BLOKADA' if zle else 'OK'} — {nr} klatek, średnio {np.mean(alle):.0%} pustego, najwięcej {max(alle):.0%}"); sys.exit(1 if zle else 0)
