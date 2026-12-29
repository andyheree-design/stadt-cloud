#!/usr/bin/env python3
"""Kształt twarzy figurki z prawdziwych kadrów (B-96). Mierzy punkty twarzy na wielu kadrach osoby i na wzorcowym renderze modelu, zapisuje samo przesunięcie siatki (bez danych osoby).
python -X utf8 tools/analiza/gesicht_form.py <konto> <render_wzorcowy.png> <render.json> <wyjście.json> [przerysowanie=1.2]
kadry: ~/tiktok-ref/zitate/<konto>/gesicht_kadry.json = [[plik, klatka, lustro 0/1], …]"""
import sys, json, pathlib, cv2, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import gesicht as G, mediapipe as mp
konto, ren, rj, aus = sys.argv[1:5]; ueb = float(sys.argv[5]) if len(sys.argv) > 5 else 1.2; Z = pathlib.Path.home() / "tiktok-ref/zitate" / konto
SPIEGEL = {33: 263, 133: 362, 61: 291, 129: 358, 98: 327, 64: 294, 48: 278, 50: 280, 205: 425, 187: 411, 234: 454, 93: 323, 132: 361, 58: 288, 172: 397, 136: 365, 150: 379, 149: 378, 176: 400, 148: 377, 37: 267, 84: 314, 105: 334, 207: 427, 214: 434}
MITTE = [168, 6, 197, 195, 5, 4, 1, 2, 0, 17, 18, 200, 199, 175, 152]; ALLE = MITTE + list(SPIEGEL) + list(SPIEGEL.values())
def punkte(m):
    r = G.D.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(m, cv2.COLOR_BGR2RGB).copy())).face_landmarks
    if not r: return None
    h, w = m.shape[:2]; return np.array([(p.x * w, -p.y * h, p.z * w) for p in r[0]])
def norm(L):  # początek między oczami, oś x przez kąciki, obrót głowy cofnięty z głębi punktów; 1 = szerokość twarzy na wysokości uszu
    a, b = (L[33] + L[133]) / 2, (L[263] + L[362]) / 2; ex = b - a; ex /= np.linalg.norm(ex); up = L[168] - L[152]; up -= ex * (up @ ex); up /= np.linalg.norm(up); ez = np.cross(ex, up); M = np.stack([ex, up, ez]); Q = (L - (a + b) / 2) @ M.T; return Q / np.linalg.norm(Q[234, :2] - Q[454, :2])
def symm(Q):
    S = Q.copy()
    for a, b in SPIEGEL.items(): x = (Q[b, 0] - Q[a, 0]) / 2; y = (Q[a, 1] + Q[b, 1]) / 2; S[a, :2] = -x, y; S[b, :2] = x, y
    for i in MITTE: S[i, 0] = 0
    return S
P = []
for f, i, sp in json.loads((Z / "gesicht_kadry.json").read_text()):
    v = cv2.VideoCapture(str(Z / f"{f}.mp4")); v.set(1, i); ok, m = v.read(); L = punkte(cv2.flip(m, 1) if sp else m) if ok else None
    if L is not None: P.append(symm(norm(L)))
print("kadry osoby:", len(P)); A = np.median(P, 0); R = json.load(open(rj)); m = cv2.imdecode(np.fromfile(ren, np.uint8), 1); LB = punkte(m); assert LB is not None, "na renderze nie widać twarzy"; BN = symm(norm(LB))
h, w = m.shape[:2]; s = R["breite"] / w; W3 = lambda q: ((q[0] - w / 2) * s + R["x"], (q[1] + h / 2) * s + R["z"])  # piksel → układ rzeźby
br = abs(LB[454][0] - LB[234][0]) * s; out = []
for i in ALLE:
    x, z = W3(LB[i]); d = (A[i, :2] - BN[i, :2]) * br * ueb; x = abs(x) * np.sign(BN[i, 0]) if i not in MITTE else 0.; out.append([round(float(q), 5) for q in (x, z, d[0] if i not in MITTE else 0, d[1])])
json.dump(dict(szer=round(float(br), 5), p=out), open(aus, "w")); g = np.array(out); print("największe przesunięcia (mm rzeźby):"); [print(f"  punkt {ALLE[k]}: dx {1000 * g[k, 2]:+.1f} dz {1000 * g[k, 3]:+.1f}") for k in np.argsort(-np.hypot(g[:, 2], g[:, 3]))[:12]]
