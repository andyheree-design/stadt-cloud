"""Muzyka z E08 (Busfahrer) 1:1: ten sam kod generatora, 119 BPM, a-Moll. full(d) = d sekund, uderzenie 1 w t = 0."""
import numpy as np
from scipy.signal import butter, sosfilt
SR, BPM = 48000, 119; BEAT = 60 / BPM
filt = lambda y, kind, f, o=2: sosfilt(butter(o, f, kind, fs=SR, output="sos"), y).astype(np.float32)
def fades(a, i=0.004, o=0.012):
    a = a.copy(); n, m = int(i * SR), int(o * SR); a[:n] *= np.linspace(0, 1, n); a[-m:] *= np.linspace(1, 0, m); return a
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [(45, (57, 60, 64, 69)), (41, (57, 60, 65, 69)), (48, (55, 60, 64, 67)), (43, (55, 59, 62, 67))]
MEL = [76, None, 76, 79, 81, None, 79, 76, 77, None, 77, 81, 84, 81, 79, None, 79, None, 79, 76, 72, None, 74, 76, 74, None, 74, 71, 74, 76, 79, None]
def full(d):
    n = int((d + .3) * SR); y = np.zeros(n, np.float32); rng = np.random.default_rng(8)
    def nt(at, w):
        i = int(at * SR); w = w[: max(0, n - i)]; y[i:i + len(w)] += w
    def saw(f, L, det=(.994, 1, 1.006)):
        u = np.arange(int(L * SR)) / SR; return sum(((u * f * q + .3 * k) % 1) * 2 - 1 for k, q in enumerate(det)) / len(det), u
    for b in range(int(d / BEAT) + 1):
        at = b * BEAT; bass, c = CH[(b // 4) % 4]; u = np.arange(int(.34 * SR)) / SR
        nt(at, (np.sin(2 * np.pi * (47 * u + 6.5 * (1 - np.exp(-u * 32)))) * np.exp(-u * 9) * .95).astype(np.float32))
        if b % 2: nt(at, filt(rng.standard_normal(len(u)), "band", (900, 6500)) * np.exp(-u * 20) * .5)
        nt(at + BEAT / 2, filt(rng.standard_normal(4800), "high", 7000) * np.exp(-np.arange(4800) / SR * 45) * .22)
        for h in (.5, .75): w, q = saw(hz(bass), BEAT * .24); nt(at + h * BEAT, fades(filt(w, "low", 700), .004, .02) * .5)
        for h in (0, .75) if b % 2 == 0 else (.5,):
            q = np.arange(int(.26 * SR)) / SR; w = sum(saw(hz(m + 12), .26)[0] for m in c); nt(at + h * BEAT, filt(w, "band", (300, 4200)) * np.exp(-q * 9) * .13)
        for h in range(2):
            m = MEL[(b * 2 + h) % len(MEL)]
            if m: q = np.arange(int(.3 * SR)) / SR; nt(at + h * BEAT / 2, ((np.sin(2 * np.pi * hz(m) * q) + .35 * np.sin(4 * np.pi * hz(m) * q) + .3 * np.sign(np.sin(2 * np.pi * hz(m) * q)) * .5) * np.exp(-q * 6) * np.clip(q / .004, 0, 1) * .3).astype(np.float32))
    y = np.tanh(y * 1.2); y = y[: int((d + .15) * SR)]; return fades(y, .003, .15)
