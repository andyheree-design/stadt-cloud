# Pomiar B-47 bez Whispera (kilka sekund): stosunek próbki mema do reszty miksu w paśmie głosu 300–3400 Hz, osobno przed „egal” i na „egal”.
# Użycie: python tools/builder/mem_snr.py <katalog z mix.wav i timeline.json>
import json, sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, correlate
E = sys.argv[1]; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx"); T = json.load(open(os.path.join(E, "timeline.json"), encoding="utf-8")); SR = 48000
def load(p): a, sr = sf.read(p, always_2d=True); a = a.mean(1); return a if sr == SR else resample_poly(a, SR, sr)
B = butter(4, [300, 3400], "band", fs=SR, output="sos"); m = sosfilt(B, load(os.path.join(E, "mix.wav")))
def snr(x, y):
    S = R = 0; L = 1920  # ramki 40 ms: kompresor zmienia głośność w czasie
    for i in range(0, len(x) - L, L): a, b = x[i:i + L], y[i:i + L]; k = max(0, (a @ b) / (a @ a + 1e-9)); S += ((k * a) ** 2).sum(); R += ((b - k * a) ** 2).sum()
    return 10 * np.log10((S + 1e-12) / (R + 1e-12))
for q in T["shouts"]:
    x = sosfilt(B, load(os.path.join(D, q["files"][0]))); s = int(q["s"] / 60 * SR); seg = m[max(0, s - 2400):s + len(x) + 2400]
    o = int(np.argmax(np.abs(correlate(seg, x, "valid")))); y = seg[o:o + len(x)]; e = int((q["egal"] - q["s"]) / 60 * SR)
    print(f"{q['who']:6s} {q['s'] / 60:5.2f} s   przed egal {snr(x[:e], y[:e]):5.1f} dB   egal {snr(x[e:], y[e:]):5.1f} dB   całość {snr(x, y):5.1f} dB")
