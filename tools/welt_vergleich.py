#!/usr/bin/env python3
"""B-104: arkusz trójkami wzór | prawdziwe otoczenie osoby | nasze miejsce + kontrast postaci do tła. python -X utf8 tools/welt_vergleich.py → out/welt_vergleich.jpg (tylko lokalnie)
Klatki nasze: out/klatki/Ort14Probe (tools/klatki.py). Kontrast = |jasność bluzy − jasność tła po bokach|, próg 35 z 255 (czarna bluza ginęła na czarnym tle, 29.12)."""
import cv2, json, pathlib, sys, numpy as np
H, R = pathlib.Path.home(), pathlib.Path(__file__).resolve().parent.parent; C = json.load(open(H / "tiktok-ref/ziel/cuts.json")); Z = H / "tiktok-ref/zitate/montanablack"
ORTE = {"buehne14": (1, "684632", .7, 12), "laden14": (6, "677692", .25, 14), "buero14": (10, "707463", .3, 15), "garage14": (22, "760971", .7, 17), "kueche14": (38, "760184", .7, 19)}
def film(p, t): v = cv2.VideoCapture(str(p)); v.set(cv2.CAP_PROP_POS_MSEC, t * 1000); return v.read()[1]
def pas(m, w=200, h=356):
    g = m.max(2); r = np.where(g.min(1) < 235)[0]; m = m[r[0]:r[-1] + 1]; a, b = m.shape[:2]; k = max(w / b, h / a) if a > b else w / b; q = cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); o = np.zeros((h, w, 3), np.uint8); q = q[max(0, (q.shape[0] - h) // 2):][:h, max(0, (q.shape[1] - w) // 2):][:, :w]; y = (h - q.shape[0]) // 2; o[y:y + q.shape[0], :q.shape[1]] = q; return o
T, schlecht = [], []
for n, (c, pre, u, f) in ORTE.items():
    p = R / f"out/klatki/Ort14Probe/Ort14Probe_{f}.png"
    if not p.exists(): print("brak klatki", p.name); continue
    q = next(Z.glob(pre + "*.mp4")); v = cv2.VideoCapture(str(q)); d = v.get(7) / v.get(5); m = cv2.imread(str(p)); L = cv2.cvtColor(m, cv2.COLOR_BGR2LAB)[..., 0].astype(float); a, b = L.shape; stoff = np.percentile(L[int(.60 * a):int(.86 * a), int(.42 * b):int(.58 * b)], 15); bg = np.median(np.r_[L[int(.42 * a):int(.72 * a), int(.02 * b):int(.13 * b)].ravel(), L[int(.42 * a):int(.72 * a), int(.87 * b):int(.98 * b)].ravel()]); k = abs(bg - stoff); print(f"{n:10s} bluza {stoff:.0f}, tło {bg:.0f}, kontrast {k:.0f} {'OK' if k >= 35 else 'ZA MAŁO'}"); k >= 35 or schlecht.append(n)
    T.append(np.vstack([pas(film(H / "tiktok-ref/ziel/video.mp4", sum(C[c]) / 2)), pas(film(q, d * u)), pas(m)]))
if T: cv2.imwrite(str(R / "out/welt_vergleich.jpg"), np.hstack(T), [1, 85])
sys.exit(bool(schlecht))
