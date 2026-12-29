#!/usr/bin/env python3
"""Podobieństwo figurki do osoby w procentach na cechę (mediana jej prawdziwych klatek kontra render z przodu).
python -X utf8 tools/analiza/aehnlich.py <konto> <render_przód.png> [--grenze 12] → tabela; kod 1, gdy cecha poza granicą i poza naturalnym rozrzutem osoby.
Klatki: ~/tiktok-ref/zitate/<konto>/gesicht_kadry.json = [[plik, klatka, lustro 0/1], …] (min. 8, neutralne, przód). Wynik osoby jest w pamięci podręcznej obok listy."""
import sys, json, pathlib, cv2, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import gesicht as G, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
Q = {"twarz (kości)": (234, 454), "żuchwa": (172, 397), "broda": (149, 378), "nos szerokość": (129, 358), "nos długość": (168, 2), "usta szerokość": (61, 291), "warga górna": (0, 13), "warga dolna": (14, 17), "nos–usta": (2, 0), "usta–broda": (17, 152), "oko szerokość": (33, 133), "oko wysokość": (159, 145), "brew–oko": (105, 159), "oczy–broda": (168, 152), "rozstaw oczu": (133, 362), "czoło": (10, 168)}
if __name__ == "__main__":
    konto, ren = sys.argv[1:3]; grenze = float(sys.argv[sys.argv.index("--grenze") + 1]) if "--grenze" in sys.argv else 12; Z = pathlib.Path.home() / "tiktok-ref/zitate" / konto; lst, cache = Z / "gesicht_kadry.json", Z / "gesicht_masse.json"
    det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(G.P))))
    def masse(im):
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
        if not r.face_landmarks: return None
        h, w = im.shape[:2]; p = np.array([[q.x * w, q.y * h] for q in r.face_landmarks[0]]); s = np.linalg.norm((p[33] + p[133] - p[362] - p[263]) / 2); return [float(np.linalg.norm(p[a] - p[b]) / s) for a, b in Q.values()]
    if cache.exists() and cache.stat().st_mtime > lst.stat().st_mtime: R = json.loads(cache.read_text())
    else:
        R = []
        for v, k, m in json.loads(lst.read_text()):
            c = cv2.VideoCapture(str(Z / f"{v}.mp4")); c.set(cv2.CAP_PROP_POS_FRAMES, k); ok, im = c.read()
            if ok and (x := masse(im[:, ::-1].copy() if m else im)): R.append(x)
        cache.write_text(json.dumps(R))
    assert len(R) >= 8, f"za mało klatek z twarzą: {len(R)}"; t = masse(cv2.imread(ren)); assert t, "na renderze nie widać twarzy (potrzebny widok z przodu)"
    schlecht = 0; print(f"{len(R)} klatek @{konto} | {'cecha':16s} osoba   figurka  różnica")
    for i, n in enumerate(Q): v = np.array(R)[:, i]; x = np.median(v); d = 100 * (t[i] / x - 1); ok = abs(d) <= grenze or abs(t[i] - x) <= v.std(); schlecht += not ok; print(f"{'  ' if ok else '✗ '}{n:16s} {x:.3f}   {t[i]:.3f}   {d:+.0f} %")
    print("cechy do poprawy:", schlecht); sys.exit(schlecht > 0)
