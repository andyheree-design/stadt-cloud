"""Ruch ust z nagrania: python -X utf8 tools/lippen.py <plik.wav …> [--ziel public/stadt/w14/lippen] → <nazwa>.json {fps, n, auf[], breit[], akzent[]} (same liczby, nagranie zostaje lokalnie).
auf 0..1 = otwarcie (głośność × pierwszy formant F1), breit −1..1 = kształt (drugi formant F2: „o/u” w dziubek, „e/i” szeroko), akzent 0..1 = mocne sylaby (dla głowy i rąk). Klatka i = czas i/60 s nagrania.
Strażnik: opóźnienie ≤ 2 klatki, korelacja otwarcia z głośnością ≥ 0,75, drgania ≤ 11 zmian kierunku na sekundę."""
import argparse, json, pathlib, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt
FPS, SR = 60, 10000
def tief(x, hz): return x if len(x) < 16 else sosfiltfilt(butter(2, hz / (FPS / 2), output="sos"), x, padlen=min(15, len(x) - 1))
def formanten(q):  # LPC (autokorelacja, rząd 11) → F1, F2 albo nan
    q = np.append(q[0], q[1:] - .94 * q[:-1]) * np.hamming(len(q)); r = np.correlate(q, q, "full")[len(q) - 1:len(q) + 11]
    if r[0] < 1e-9: return np.nan, np.nan
    R = np.array([[r[abs(i - j)] for j in range(11)] for i in range(11)]) + np.eye(11) * r[0] * 1e-4; w = np.roots(np.append(1, -np.linalg.solve(R, r[1:12]))); w = w[w.imag > .01]; f = np.angle(w) * SR / 2 / np.pi; b = -np.log(np.abs(w)) * SR / np.pi; f = np.sort(f[(b < 500) & (f > 200) & (f < 3400)])
    f1 = f[(f < 1000)]; f1 = f1[0] if len(f1) else np.nan; f2 = f[f > max(750, 0 if np.isnan(f1) else f1 + 200)]; return f1, (f2[0] if len(f2) else np.nan)
def fuellen(v, w):  # braki i niepewne miejsca = średnia ważona z sąsiedztwa
    k = np.exp(-(np.arange(-12, 13) / 3.2) ** 2); ok = ~np.isnan(v); g = np.where(ok, w, 0) + 1e-9; m = np.average(np.where(ok, v, 0), weights=g) if ok.any() else 0
    return (np.convolve(np.where(ok, v, 0) * g, k, "same") + m * 1e-3) / (np.convolve(g, k, "same") + 1e-3)
def lippen(pfad):
    x, sr = sf.read(pfad, always_2d=True); x = x.mean(1); g = np.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g); n = int(np.ceil(len(x) / SR * FPS)); W = int(.032 * SR); X = np.pad(x, W); st = [X[int(i / FPS * SR) + W - W // 2:][:W] for i in range(n)]
    sos = butter(3, [180 / (SR / 2), 3600 / (SR / 2)], "band", output="sos"); xb = np.pad(sosfiltfilt(sos, x), W); rms = np.array([np.sqrt(np.mean(xb[int(i / FPS * SR) + W - W // 2:][:W] ** 2)) for i in range(n)]); db = 20 * np.log10(rms + 1e-6)
    hoch, boden = np.percentile(db, 95), max(np.percentile(db, 4), np.percentile(db, 95) - 34); laut = np.clip((db - boden - 5) / max(8, hoch - boden - 5), 0, 1.1)  # 0 = tło, 1 = głośna sylaba
    F = np.array([formanten(q) if laut[i] > .12 else (np.nan, np.nan) for i, q in enumerate(st)]); f1, f2 = fuellen(F[:, 0], laut ** 2), fuellen(F[:, 1], laut ** 2); m1 = np.average(f1, weights=laut + 1e-6); m2 = np.average(f2, weights=laut + 1e-6)
    auf = laut ** 1.25 * np.clip(.80 + .95 * (f1 / m1 - 1), .45, 1.25); auf = tief(auf, 9.5); auf = np.where(auf < .05, 0, auf); auf = np.clip(tief(auf, 8.5) / max(.5, np.percentile(auf, 98)), 0, 1)
    breit = np.clip(np.log2(f2 / m2) / .55, -1, 1) * np.clip(laut * 1.6, 0, 1); breit = np.clip(tief(breit, 6), -1, 1)
    lang = tief(laut, 2.2); ak = np.clip(tief(np.clip(laut, 0, 1) ** 2, 4.5) - .55 * lang, 0, None); ak = np.clip(ak / (np.percentile(ak, 98) + 1e-6), 0, 1)
    wechsel = lambda v: float(np.sum(np.diff(np.sign(np.diff(v)[np.abs(np.diff(v)) > .004])) != 0) / (n / FPS)); lag = max(range(-6, 7), key=lambda d: np.corrcoef(np.roll(auf, d)[8:-8], laut[8:-8])[0, 1]) if n > 40 else 0
    M = {"korrelation": round(float(np.corrcoef(auf, laut)[0, 1]), 3), "versatz_klatek": lag, "zmian_na_s": round(wechsel(auf), 1), "max_skok": round(float(np.abs(np.diff(auf)).max()), 3), "otwarte_w_ciszy": round(float(auf[laut < .02].mean()) if (laut < .02).any() else 0, 3)}
    return {"fps": FPS, "n": n, "auf": np.round(auf, 3).tolist(), "breit": np.round(breit, 3).tolist(), "akzent": np.round(ak, 3).tolist()}, M, laut
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("wav", nargs="+"); a.add_argument("--ziel", default=str(pathlib.Path(__file__).parent.parent / "public/stadt/w14/lippen")); q = a.parse_args(); Z = pathlib.Path(q.ziel); Z.mkdir(parents=True, exist_ok=True); schlecht = 0
    for w in q.wav:
        d, m, _ = lippen(w); ok = m["korrelation"] >= .75 and abs(m["versatz_klatek"]) <= 2 and m["zmian_na_s"] <= 11; schlecht += not ok; (Z / (pathlib.Path(w).stem + ".json")).write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8"); print("OK " if ok else "ŹLE", pathlib.Path(w).stem, d["n"], m)
    sys.exit(schlecht > 0)
