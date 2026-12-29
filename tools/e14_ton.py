#!/usr/bin/env python3
"""E14: prawdziwe czasy + miks → public/stadt/e14v/{timeline.json,mix.wav (lokalnie, nie do repo)}. python -X utf8 tools/e14_ton.py
Podkład ok. 17 dB pod głosem (pomiar wzoru), efekty na cięciach. Klipy Montego zostają lokalnie."""
import json, sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import folge_ton as F, musik08, pyloudnorm as pyln, soundfile as sf
from scipy.signal import resample_poly
ROOT, SR, FPS, db = F.ROOT, F.SR, 60, F.db; VO = {x["key"]: x for x in json.loads((ROOT / "public/stadt/e14/vo.json").read_text(encoding="utf-8"))}; Z = pathlib.Path.home() / "tiktok-ref/zitate/montanablack"; fr = lambda s: round(s * FPS)
GELB = {"regel": ("Kappe",), "bart": ("Bart.",), "warum": ("Kappe?",)}
WORTE = {"wer_redet": [("Wer", .28, .55), ("redet", .55, .76), ("denn", .76, .88), ("da?", .88, 1.15)], "frueher": [("Früher,", .12, .6), ("Jungs,", .64, 1.0), ("früher", 1.4, 1.75), ("war", 1.75, 2.1), ("alles", 2.45, 2.72), ("besser.", 2.72, 3.15)], "braucht_man": [("Braucht", .22, .6), ("man", .6, .74), ("das", .74, .95), ("alles?", .95, 1.5), ("Nee,", 1.65, 1.86), ("Diggi.", 1.86, 2.36)]}
L = []
def lek(k, at): v = VO[k]; L.append(dict(art="lektor", key=k, at=at, dauer=v["dur"], pfad=ROOT / "public" / v["file"], words=[dict(t=t, s=fr(at + w["s"]), e=fr(at + w["e"]), **({"g": True} if t in GELB.get(k, ()) else {})) for t, w in zip(v["text"].split(), v["words"])])); return at + v["dur"]
def orig(k, n, at, bis=None): d = bis or len(F.lade(Z / f"{n}.wav")) / SR; L.append(dict(art="orig", key=k, at=at, dauer=d, pfad=Z / f"{n}.wav", words=[dict(t=t, s=fr(at + a), e=fr(at + b)) for t, a, b in WORTE[n]])); return at + d
W = lambda k, t: next(w["s"] for l in L if l["key"] == k for w in l["words"] if w["t"].strip(".,?") == t)
e = lek("regel", .03); wer = e - .10; orig("wer", "wer_redet", wer); b = wer + 1.24; e = lek("bart", b); fu = e + .02; e = orig("frueher", "frueher", fu); wa = e - .02; e = lek("warum", wa); br = e - .08; e = orig("braucht", "braucht_man", br, 2.45); N = fr(e)
S = [("wiese", 0), ("kappe", W("regel", "Kappe") - 2), ("brief", fr(b) - 3), ("schaum", W("bart", "seinem")), ("live", fr(fu) - 2), ("live_nah", W("frueher", "früher") - 4), ("warum", fr(wa) - 2), ("laden", fr(br) + 8)]
shots = [dict(id=a, s=s, e=(S[i + 1][1] if i + 1 < len(S) else N)) for i, (a, s) in enumerate(S)]; assert all(q["e"] - q["s"] >= 20 for q in shots), shots; st = {q["id"]: q["s"] / FPS for q in shots}
rng = np.random.default_rng(5); u = np.arange(int(.9 * SR)) / SR; zisch = musik08.filt(rng.standard_normal(len(u)).astype(np.float32), "band", (1800, 9000)) * np.clip(u / .12, 0, 1) * np.exp(-np.maximum(u - .25, 0) * 4.5); zisch *= .9 / np.abs(zisch).max()
FX = [("wusch", st["kappe"] - .12, -9), ("ding", st["kappe"] + .04, -17), ("wusch", st["kappe"] + .42, -8), ("bumm", st["kappe"] + .93, -9), ("plopp", st["brief"] + .12, -13), ("zisch", st["schaum"], -10), ("wusch", st["live"] - .12, -16), ("tick", st["live_nah"], -18), ("plopp", st["laden"] + .02, -14), ("ding", br + 1.66, -14)]
n = int(SR * N / FPS); M = pyln.Meter(SR); lufs = lambda a: M.integrated_loudness(np.tile(a, int(np.ceil(SR * 1.2 / len(a)))) if len(a) < SR * 1.2 else a); vo, fx, still = (np.zeros(n, np.float32) for _ in range(3)); VL = -14.6
def put(bus, a, at, g=0.): i = max(0, int(at * SR)); a = a[:max(0, n - i)]; bus[i:i + len(a)] += a * db(g)
K = "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3.5:attack=6:release=90:makeup=2"
for l in L: a = F.lade(l["pfad"])[:int(l["dauer"] * SR)]; a = F.ff(a, K); put(vo, F.rand(a * db(VL - lufs(a))), l["at"]); still[int(l["at"] * SR):int((l["at"] + l["dauer"]) * SR)] = 1
for q, at, g in FX: put(fx, (zisch if q == "zisch" else F.synth(q)).astype(np.float32), at, g)
mu = musik08.full(n / SR + 1.1)[:n]; mu = np.pad(mu, (0, n - len(mu))); mu = musik08.filt(mu, "low", 3200); mu = mu * db(VL - 17 - lufs(mu)); x = (vo + mu + fx).astype(np.float32); x[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR)); I = lambda a: M.integrated_loudness(np.stack([a, a], 1)); g = F.ZIEL - I(x)
for _ in range(6):
    o = F.ff(x * db(g), f"aresample=192000,alimiter=limit={db(-2.5):.4f}:attack=3:release=50:level=false,aresample={SR}")[:n]; d = F.ZIEL - I(o); g += d
    if abs(d) < .1: break
o = np.pad(o, (0, n - len(o))); P = ROOT / "public/stadt/e14v"; P.mkdir(exist_ok=True); sf.write(P / "mix.wav", np.stack([o, o], 1), SR, subtype="PCM_16"); tp = 20 * np.log10(np.abs(resample_poly(o, 4, 1)).max())
k = int(.05 * SR); env = np.array([np.sqrt(np.mean(o[i:i + k] ** 2)) for i in range(0, n - k, k)]); leise = max((len(s) for s in "".join("." if v < db(-45) else "#" for v in env).split("#")), default=0) * .05
(P / "timeline.json").write_text(json.dumps(dict(fps=FPS, frames=N, audio=None, ohne_ruf=True, blitz=[shots[1]["s"]], lines=[dict(art=l["art"], key=l["key"], s=fr(l["at"]), e=fr(l["at"] + l["dauer"]), words=l["words"]) for l in L], shots=shots), ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{N / FPS:.2f} s, {I(o):.1f} LUFS, szczyt {tp:.1f} dB, głos {lufs(vo[still > 0]) - lufs((mu + fx)[still > 0]):.0f} dB nad resztą, najdłuższa cisza {leise:.2f} s"); print([(q["id"], round((q["e"] - q["s"]) / 60, 2)) for q in shots]); assert abs(I(o) - F.ZIEL) < .4 and tp < -1.9 and leise < .4
