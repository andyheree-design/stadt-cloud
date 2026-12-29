#!/usr/bin/env python3
"""E14: prawdziwe czasy + miks → public/stadt/e14film/{timeline.json,mix.wav (lokalnie, nie do repo)}. python -X utf8 tools/e14_ton.py
Podkład ok. 13 dB pod głosem (pomiar wzoru), efekty na cięciach. Klipy Montego zostają lokalnie."""
import json, sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import folge_ton as F, musik08, pyloudnorm as pyln, soundfile as sf
from scipy.signal import resample_poly
ROOT, SR, FPS, db = F.ROOT, F.SR, 60, F.db; VO = {x["key"]: x for x in json.loads((ROOT / "public/stadt/e14/vo.json").read_text(encoding="utf-8"))}; Z = pathlib.Path.home() / "tiktok-ref/zitate/montanablack"; fr = lambda s: round(s * FPS)
GELB = {"regel": ("Kappe",), "bart": ("Bart.",), "warum": ("Kappe?",)}
WORTE = {"wer_redet": [("Wer", .28, .55), ("redet", .55, .76), ("denn", .76, .88), ("da?", .88, 1.15)], "frueher": [("Früher,", .12, .6), ("Jungs,", .64, 1.0), ("früher", 1.4, 1.75), ("war", 1.75, 2.1), ("alles", 2.45, 2.72), ("besser.", 2.72, 3.15)], "braucht_man": [("Braucht", .22, .6), ("man", .6, .74), ("das", .74, .95), ("alles?", .95, 1.5), ("Nee,", 1.65, 1.86), ("Diggi.", 1.86, 2.36)]}
def timed(words, times, end):
    assert len(words.split()) == len(times)
    return list(zip(words.split(), times, times[1:]+[end]))
WORTE["braucht_man"][-1] = ("Diggi.", 1.86, 2.32)
WORTE["braucht_man"] += timed("Hab ich's trotzdem gekauft? Ja. Bereu ich das? Nö.", [2.36,2.62,2.74,3.04,3.9,4.42,4.76,4.84,5.32],5.7)
WORTE.update(
    sorten=timed("Tropical Exotic, ein klassischer Geschmack. Raspberry Cheesecake. Blaubeere, Kokosnuss, auch extrem geil.", [0,.86,1.48,1.52,1.94,2.38,3,3.66,4.56,5.2,5.3,5.88],6.18),
    auto=timed("Unfassbar geil, Digga. So ein schönes Auto. Wow, wow, wow.", [1.12,1.66,2.24,2.56,3.04,3.14,3.46,3.96,4.46,5.5],5.8),
    meerblick=timed("Ob wir auch Meerblick haben? Jo. Geht.", [0,.16,.3,.46,.94,1.56,2.46],2.8),
    toaster=timed("Toastbrot in den Toaster und feuerfrei.", [0,.8,1.1,1.28,1.82,2.26],3.06),
    brennt_nase=timed("Boah, der brennt in der Nase.", [0,.96,1.04,1.36,1.48,1.56],1.86),
    camper=timed("Ich schlaf jetzt im Camper, hab nur noch 'ne Decke.", [.4,.72,.92,1.08,1.2,1.9,2.34,2.46,2.6,2.7],3.08),
    oh_nein=timed("Oh nee. Oh nein!", [.64,1.52,2.08,2.94],3.14))
GELB.update(ausbau=("Imperium",),folgt=("Einwohner.",),kochen=("nicht.",),ab=("Kappe","Bart"))
L = []
def lek(k, at): v = VO[k]; L.append(dict(art="lektor", key=k, at=at, dauer=v["dur"], pfad=ROOT / "public" / v["file"], words=[dict(t=t, s=fr(at + w["s"]), e=fr(at + w["e"]), **({"g": True} if t in GELB.get(k, ()) else {})) for t, w in zip(v["text"].split(), v["words"])])); return at + v["dur"]
def orig(k, n, at, bis=None): d = bis or len(F.lade(Z / f"{n}.wav")) / SR; L.append(dict(art="orig", key=k, at=at, dauer=d, pfad=Z / f"{n}.wav", words=[dict(t=t, s=fr(at + a), e=fr(at + b)) for t, a, b in WORTE[n]])); return at + d
W = lambda k, t: next(w["s"] for l in L if l["key"] == k for w in l["words"] if w["t"].strip(".,?") == t)
e = lek("regel", .03); wer = e - .10; orig("wer", "wer_redet", wer); b = wer + 1.24; e = lek("bart", b); fu = e + .02; e = orig("frueher", "frueher", fu); wa = e - .02; e = lek("warum", wa); br = e - .08; e = orig("braucht", "braucht_man", br)
S = [("wiese", 0), ("kappe", W("regel", "Kappe") - 2), ("brief", fr(b) - 3), ("schaum", W("bart", "seinem")), ("live", fr(fu) - 2), ("live_nah", W("frueher", "früher") - 4), ("warum", fr(wa) - 2), ("laden", fr(br) + 8)]
S.extend([("mehr", fr(br+2.35)), ("noe", fr(br+5.13))])
def block(key, pause, cuts, clip=None):
    global e
    start = e + pause
    e = orig(key,clip,start) if clip else lek(key,start)
    S.extend((name,fr(start+at)) for name,at in cuts)
block("ausbau",.18,[("plan",-.06),("modell",1.01)])
block("sorten",.16,[("tropical",-.06),("raspberry",2.36),("blau",3.64),("geil",5.17)],"sorten")
block("auto",.04,[("tore",0),("garage",1.1),("lack",2.55),("wow1",3.93),("wow2",4.45),("wow3",5.41)],"auto")
block("meer",.18,[("meer",-.08),("pool",1.45),("geht",2.42)],"meerblick")
block("personal",.75,[("leer",-.22)])
block("folgt",.25,[("ben",-.1),("du",.83),("drei",2.76)])
block("kochen",1.85,[("alles",-.1),("kochen",.73)])
block("toast",.12,[("toast",0),("hebel",1.24),("flug",2.29)],"toaster")
block("nase",.16,[("qualm",-.1),("nase",1.0)],"brennt_nase")
block("frage",.23,[("frage",-.08)])
block("camper",.05,[("camper",0),("decke",1.86)],"camper")
block("pause",.32,[("pause",-.15)])
block("ab",.85,[("griff",-.12),("hoch",.67),("kippt",1.24),("fall",1.87),("sturz",2.67)])
# Oddech po „ab”: cięcie w najcichszym miejscu między zdaniami.
crash=1.84
last=L[-1]
for w in last['words'][5:]:
    w['s']+=fr(crash)
    w['e']+=fr(crash)
last["dauer"]+=crash
e+=crash
block("ende",.07,[("oh",.05),("nein",1.95)],"oh_nein")
N=fr(e+.19)
assert N > 62*FPS
shots = [dict(id=a, s=s, e=(S[i + 1][1] if i + 1 < len(S) else N)) for i, (a, s) in enumerate(S)]; assert all(q["e"] - q["s"] >= 20 for q in shots), shots; st = {q["id"]: q["s"] / FPS for q in shots}
rng = np.random.default_rng(5); u = np.arange(int(.9 * SR)) / SR; zisch = musik08.filt(rng.standard_normal(len(u)).astype(np.float32), "band", (1800, 9000)) * np.clip(u / .12, 0, 1) * np.exp(-np.maximum(u - .25, 0) * 4.5); zisch *= .9 / np.abs(zisch).max()
FX = [("wusch", st["kappe"] - .12, -9), ("ding", st["kappe"] + .04, -17), ("wusch", st["kappe"] + .42, -8), ("bumm", st["kappe"] + .93, -9), ("plopp", st["brief"] + .12, -13), ("zisch", st["schaum"], -10), ("wusch", st["live"] - .12, -16), ("tick", st["live_nah"], -18), ("plopp", st["laden"] + .02, -14), ("ding", br + 1.66, -14)]
for name, sound, delta, gain in [
    ("mehr","kasse",1.54,-16),("noe","plopp",.13,-14),("modell","ding",0,-18),
    ("tropical","wusch",-.25,-15),("raspberry","plopp",0,-13),("blau","plopp",0,-13),
    ("tore","bumm",.16,-12),("garage","wusch",-.22,-13),("wow1","tick",0,-18),
    ("wow2","wusch",-.27,-17),("wow3","ding",0,-16),("pool","wusch",-.26,-15),
    ("du","plopp",.03,-16),("drei","plopp",.08,-14),("drei","plopp",.4,-14),
    ("drei","plopp",.72,-14),("drei","ding",1,-15),("alles","wusch",-.28,-15),
    ("hebel","tick",.32,-14),("flug","plopp",.04,-9),("flug","zisch",.2,-11),
    ("qualm","zisch",.13,-15),("decke","wusch",-.22,-18),("hoch","wusch",-.21,-12),
    ("kippt","krach",.1,-9),("fall","krach",.06,-6),("fall","bumm",.38,-9),
    ("sturz","wusch",-.25,-12),("oh","krach",.1,-12),("nein","bumm",.13,-14)]:
    FX.append((sound,st[name]+delta,gain))
n = int(SR * N / FPS); M = pyln.Meter(SR); lufs = lambda a: M.integrated_loudness(np.tile(a, int(np.ceil(SR * 1.2 / len(a)))) if len(a) < SR * 1.2 else a); vo, fx, still = (np.zeros(n, np.float32) for _ in range(3)); VL = -14.6
def put(bus, a, at, g=0.): i = max(0, int(at * SR)); a = a[:max(0, n - i)]; bus[i:i + len(a)] += a * db(g)
K = "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3.5:attack=6:release=90:makeup=2"
for l in L:
    a = F.ff(F.lade(l["pfad"]), K)
    a = F.rand(a * db(VL - lufs(a)))
    if l["key"]=="ab":
        lo,hi=int(.90*SR),int(.975*SR)
        h=int(.008*SR)
        cut=lo+h//2+np.argmin(np.convolve(a[lo:hi]**2,np.ones(h),"valid"))
        a=np.concatenate((F.rand(a[:cut],.001,.005),np.zeros(round(crash*SR)),F.rand(a[cut:],.005,.001)))
    put(vo,a,l["at"])
    still[int(l["at"] * SR):int((l["at"] + l["dauer"]) * SR)] = 1
for q, at, g in FX: put(fx, (zisch if q == "zisch" else F.synth(q)).astype(np.float32), at, g)
# Ten sam lokalny master co stadt_e02_build i stadt_e03_build.
mu=F.lade(pathlib.Path.home() / "remotion-shorts/public/stadt/e01v3/music_orig.wav")[:n]
assert len(mu)==n
sec=np.arange(n)/SR
duck=np.interp(sec,[0,st["drei"]+.87,st["drei"]+1.12,st["alles"]-.12,st["alles"],st["hoch"],st["kippt"],st["oh"],st["nein"],N/FPS],[0,0,3,3,0,0,-8,-8,0,0])
mu=F.rand(mu * db(VL-13-lufs(mu)) * 10**(duck/20),.015,.15)
x = (vo + mu + fx).astype(np.float32); x[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR)); I = lambda a: M.integrated_loudness(np.stack([a, a], 1)); g = F.ZIEL - I(x)
for _ in range(6):
    o = F.ff(x * db(g), f"aresample=192000,alimiter=limit={db(-2.5):.4f}:attack=3:release=50:level=false,aresample={SR}")[:n]; d = F.ZIEL - I(o); g += d
    if abs(d) < .1: break
o = np.pad(o, (0, n - len(o))); P = ROOT / "public/stadt/e14film"; P.mkdir(exist_ok=True); sf.write(P / "mix.wav", np.stack([o, o], 1), SR, subtype="PCM_16"); tp = 20 * np.log10(np.abs(resample_poly(o, 4, 1)).max())
k = int(.05 * SR); env = np.array([np.sqrt(np.mean(o[i:i + k] ** 2)) for i in range(0, n - k, k)]); leise = max((len(s) for s in "".join("." if v < db(-45) else "#" for v in env).split("#")), default=0) * .05
(P / "timeline.json").write_text(json.dumps(dict(fps=FPS, frames=N, audio=None, ohne_ruf=True, blitz=[shots[1]["s"]], lines=[dict(art=l["art"], key=l["key"], s=fr(l["at"]), e=fr(l["at"] + l["dauer"]), words=l["words"]) for l in L], shots=shots), ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{N / FPS:.2f} s, {I(o):.1f} LUFS, szczyt {tp:.1f} dB, głos {lufs(vo[still > 0]) - lufs((mu + fx)[still > 0]):.0f} dB nad resztą, najdłuższa cisza {leise:.2f} s"); print([(q["id"], round((q["e"] - q["s"]) / 60, 2)) for q in shots]); assert abs(I(o) - F.ZIEL) < .4 and tp < -1.9 and leise < .4
