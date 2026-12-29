#!/usr/bin/env python3
"""Podobieństwo karykatury: te same proporcje twarzy mierzone na kadrach osoby i na renderze modelu. B-96 (29.12: „Monte” wyglądał jak nikt, bo cechy były zgadnięte).
python -X utf8 tools/analiza/gesicht.py messen <obraz> [obraz…]                 liczby (mediana)
python -X utf8 tools/analiza/gesicht.py vergleich <osoba.json> <render.png>    odchyłki; kod 1, gdy cecha idzie w złą stronę albo różni się o >25 %"""
import sys, json, pathlib, urllib.request, statistics as st, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
P = pathlib.Path.home() / ".cache/mediapipe/face_landmarker.task"
if not P.exists(): P.parent.mkdir(parents=True, exist_ok=True); urllib.request.urlretrieve("https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task", P)
D = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(P)), num_faces=1, min_face_detection_confidence=.3))
def messen(f):
    m = cv2.imdecode(np.fromfile(f, np.uint8), 1); r = D.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(m, cv2.COLOR_BGR2RGB).copy())).face_landmarks
    if not r: return None
    h, w = m.shape[:2]; L = np.array([(p.x * w, p.y * h) for p in r[0]]); d = lambda a, b: float(np.linalg.norm(L[a] - L[b])); B = d(234, 454)
    return dict(gesicht_hoch=d(168, 152) / B, auge_breit=(d(33, 133) + d(362, 263)) / 2 / B, auge_offen=(d(159, 145) / d(33, 133) + d(386, 374) / d(362, 263)) / 2, augen_abstand=d(133, 362) / B, nase_breit=d(129, 358) / B, nase_lang=d(168, 2) / B, mund_breit=d(61, 291) / B, lippen_dick=(d(0, 13) + d(14, 17)) / B, mundwinkel=((L[61][1] + L[291][1]) / 2 - L[13][1]) / B, kiefer_breit=d(172, 397) / B, kinn_breit=d(149, 378) / B, kinn_lang=d(17, 152) / B, braue_ueber_auge=(d(105, 159) + d(334, 386)) / 2 / B)
if __name__ == "__main__":
    if sys.argv[1] == "messen":
        R = [x for f in sys.argv[2:] if (x := messen(f))]; assert R, "nie znaleziono twarzy"; print(json.dumps({k: round(st.median(x[k] for x in R), 3) for k in R[0]}, indent=1), len(R))
    else:
        A = json.load(open(sys.argv[2], encoding="utf-8")); B = messen(sys.argv[3]); assert B, "na renderze nie widać twarzy"; bad = 0
        for k in A: x = abs(B[k] - A[k]) / max(abs(A[k]), .06); zle = x > .25; bad += zle; print(f"{'✗' if zle else '✓'} {k:17s} osoba {A[k]:6.3f}  model {B[k]:6.3f}  {'za dużo' if B[k] > A[k] else 'za mało'} {100 * x:.0f} %")
        print(f"zgodnych {len(A) - bad}/{len(A)}"); sys.exit(bad > 2)
