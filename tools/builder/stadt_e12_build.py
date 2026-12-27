# E12 „IS MIR EGAL”: czyta gotowy układ public/stadt/e12/plan.json (lektor + mem, 119 BPM), dokłada ujęcia, napisy, efekty i miks.
# Mówi TYLKO lektor i mem, nigdy naraz (B-69). Muzyka: własna z E08 (musik08.py). W chmurze: bash tools/chmura.sh build e12. Lokalnie: --plan
import json, os, re, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); E = os.path.join(ROOT, "public", "stadt", "e12"); SFXD = os.path.join(HERE, "sfx")
SR, FPS, BPM = 48000, 60, 119; BEAT = 60 / BPM
fr = lambda t: int(round(t * FPS)); db = lambda g: 10 ** (g / 20); norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())
D = json.load(open(os.path.join(E, "plan.json"), encoding="utf-8")); vo = {x["key"]: x for x in json.load(open(os.path.join(E, "vo.json"), encoding="utf-8"))}
P = D["plan"]; sec = D["dauer"]; TOTAL = fr(sec); assert D["bpm"] == BPM; PH = D["phase"]  # początek siatki uderzeń
# słowa mema: (początek w próbce s, słowo); „egal” zawsze z plan.json (na uderzeniu)
KURZ = [(.04, "Is"), (.34, "mir"), (None, "egal!")]
MEMW = {"trink": [(.06, "Keine"), (.68, "Trinkgeld,"), (1.42, "is"), (1.68, "mir"), (None, "egal!")], "geld": [(.08, "Keine"), (.72, "Geld,"), (1.40, "is"), (1.66, "mir"), (None, "egal!")]}

lines, shouts, bumm = [], [], []
for p in P:
    if p["art"] == "bumm": bumm.append(p["s"]); continue
    if p["art"] == "lektor":
        x = vo[p["key"]]; T, W = x["text"].split(), x["words"]; assert len(T) == len(W) and all(norm(a) == norm(b["w"]) for a, b in zip(T, W)), p["key"]
        ws = [{"t": a, "s": fr(p["s"] + w["s"] / p["tempo"]), "e": fr(p["s"] + w["e"] / p["tempo"])} for a, w in zip(T, W)]; lines.append({"line": len(lines) + 1, "art": "lektor", "file": x["file"], "key": p["key"], "s": fr(p["s"]), "e": ws[-1]["e"], "words": ws})
    else:
        q = [(p["egal"] - p["s"] if a is None else a, w) for a, w in MEMW.get(p["key"], KURZ)]; assert all(a[0] < b[0] for a, b in zip(q, q[1:])), p; en = [a for a, _ in q[1:]] + [p["e"] - p["s"]]
        lines.append({"line": len(lines) + 1, "art": "okrzyk", "file": f"mem_{p['key']}", "key": p["key"], "s": fr(p["s"]), "e": fr(p["e"]) - 1, "words": [{"t": w, "s": fr(p["s"] + a), "e": fr(p["s"] + e) - 1} for (a, w), e in zip(q, en)]})
        shouts.append({"typ": "halt", "s": fr(p["s"]), "e": fr(p["e"]), "egal": fr(p["egal"]), "who": p["key"], "files": [f"e12_{p['key']}.wav"], "dur": p["e"] - p["s"]})
L = {l["key"]: l for l in lines}
wort = lambda key, i: L[key]["words"][i]["s"] / FPS - .05  # cięcie tuż przed słowem
an = lambda key: L[key]["s"] / FPS
RAUS = {"kanone": wort("kanone", 2) + .02, "nachbar": wort("nachbar", 4) + .03, "mann": wort("mann", 4) + .03, "lehrer": wort("lehrer", 6) + .03, "ben": wort("raus", 1) + .05}  # wystrzały dokładnie na słowo
WUMMS = next(p["s"] for p in P if p["art"] == "bumm")  # stadion startuje na uderzenie zamiast „egal”
S = [("berg", 0), ("egal", an("hook") - .02), ("wenn", an("wenn") - .02), ("kanone", an("kanone") - .03), ("akku", an("akku") - .03), ("handy", an("e2") - .02), ("nachbar", an("nachbar") - .02), ("raus1", RAUS["nachbar"] - .12),
     ("doener", an("doener") - .03), ("doener2", an("e3") - .02), ("mann", an("mann") - .02), ("raus2", RAUS["mann"] - .12), ("chats", an("chats") - .03), ("stadion", wort("chats", 7) - .24), ("alle", an("e6") - .02), ("lehrer", an("lehrer") - .02),
     ("duell", an("nur") - .02), ("pokale", wort("nur", 5)), ("hai", an("hai") - .1), ("hai2", an("e8") - .02), ("haus", an("haus") - .06), ("klar", an("klar") - .02), ("kuchen", wort("klar", 4) + .14), ("pappe", an("pappe") - .03), ("zuck", an("ismir") - .2),
     ("start", WUMMS), ("ufo", wort("flog", 4)), ("gewonnen", an("gewonnen") - .03), ("freut", an("freut") - .03), ("raus3", an("raus") - .03), ("flug", an("dop1") - .02), ("flug2", an("dop2") - .02), ("da", an("da") - .02), ("du", TOTAL / FPS - .9)]
shots = [{"id": i, "line": 1 + max([k for k, l in enumerate(lines) if l["s"] <= fr(t) + 2] or [0]), "s": fr(t), "e": 0} for i, t in S]
for a, b in zip(shots, shots[1:]): a["e"] = b["s"]
shots[-1]["e"] = TOTAL
marken = {**{"raus_" + k: fr(v) for k, v in RAUS.items()}, "erst": 9, "prozent": fr(wort("akku", 3)), "weint": fr(wort("nachbar", 3)), "faellt": fr(wort("doener", 4)), "schrei": fr(wort("mann", 3)), "vorlas": fr(wort("chats", 6)), "haus": fr(wort("haus", 1)), "pappe": fr(wort("pappe", 4)), "wumms": fr(WUMMS), "million": fr(wort("gewonnen", 3)), "aus": TOTAL - 1}
# efekty nazwane; mowa zawsze ma pierwszeństwo (ściszane w miksie)
sfx = [("krach", 9 / FPS, -7), ("wusch", 12 / FPS, -12), ("plopp", an("wenn") + .2, -13), ("plopp", an("wenn") + .62, -14), ("alarm", an("kanone") + .02, -17), ("ding", wort("akku", 3), -11), ("alarm", wort("nachbar", 3) + .1, -16), ("plopp", wort("doener", 4) + .2, -8), ("alarm", wort("mann", 3) + .1, -16), ("ding", wort("chats", 5), -13), ("krach", an("hai") + .04, -5), ("krach", wort("haus", 1), -4), ("wusch", wort("haus", 1) + .05, -8), ("ding", wort("klar", 3), -10), ("plopp", wort("pappe", 4), -10), ("alarm", an("ismir") + .1, -13), ("krach", WUMMS, -1), ("wusch", WUMMS + .1, -6), ("wusch", wort("flog", 4) + .1, -9), ("kasse", wort("gewonnen", 3), -9), ("alarm", an("freut") + .45, -14), ("wusch", an("dop1") + .1, -11), ("plopp", an("du") - .02, -9)]
sfx += [q for k, v in RAUS.items() for q in (("krach", v, -3), ("wusch", v + .05, -9))]
sfx = [{"name": n, "f": fr(max(0, t)), "g": g, "foley": n == "wusch"} for n, t, g in sfx]

err = []; lens = np.array([(s["e"] - s["s"]) / FPS for s in shots])
print(f"czas {sec:.2f} s, ujęć {len(shots)}, śr {lens.mean():.2f}, min {lens.min():.2f} ({shots[int(lens.argmin())]['id']}) max {lens.max():.2f} ({shots[int(lens.argmax())]['id']})"); print(" ".join(f"{s['id']}:{s['s']}-{s['e']}" for s in shots))
if len({s["id"] for s in shots}) != len(shots): err.append("powtórzone id ujęcia")
if not 40 <= sec <= 46: err.append(f"długość {sec:.1f}")
if lens.min() < .88: err.append(f"B-54: ujęcie krótsze niż 0,88 s ({shots[int(lens.argmin())]['id']} {lens.min():.2f})")
if lens.mean() > 1.40: err.append(f"B-12: śr. ujęcie {lens.mean():.2f}")
spr = sorted(lines, key=lambda l: l["s"])
for a, b in zip(spr, spr[1:]):
    if b["s"] < a["e"] - 1: err.append(f"B-69: lektor i mem naraz ({a['key']}/{b['key']})")
for s in shouts:
    if abs((s["egal"] / FPS - PH) / BEAT - round((s["egal"] / FPS - PH) / BEAT)) > .05: err.append(f"„egal” poza taktem: {s['who']}")
mg = [(y["s"] - x["e"]) / FPS for x, y in zip(shouts, shouts[1:])]
if shouts[0]["s"] / FPS > 1.9 or max(mg) > 6.0: err.append(f"B-61: mem za rzadko ({max(mg):.1f} s)")
if err: print("BŁĘDY PLANU: " + "; ".join(err)); sys.exit(1)
TL = {"fps": FPS, "frames": TOTAL, "bpm": BPM, "phase": PH, "audio": "stadt/e12/mix.wav", "chant": {"start": "is mir egal", "final": "is mir egal"}, "lines": lines, "shots": shots, "shouts": shouts, "sfx": sfx, "marken": marken, "counter": [], "beats": [{"k": "musik", "s": 0, "e": TOTAL, "f": [round((i * BEAT + PH) * FPS, 2) for i in range(int((sec - PH) / BEAT) + 1)]}]}
json.dump(TL, open(os.path.join(E, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if "--plan" in sys.argv: print("PLAN OK"); sys.exit()

# ───────── audio ─────────
from scipy.signal import resample_poly
import pyloudnorm as pyln, soundfile as sf, musik08
def ff(a, af):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=a.astype(np.float32).tobytes(), capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).copy()
def load(p):
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy(); assert len(y) and np.abs(y).max() > .05, f"CISZA w {p}"; return y
fades, filt = musik08.fades, musik08.filt
def synth(n):
    rng = np.random.default_rng(4); u = np.arange(int(SR * .7)) / SR; z = rng.standard_normal(len(u)).astype(np.float32); s = np.sin; w = 2 * np.pi
    if n == "krach":  # bas + trzask desek + trzy klekoty śrubek
        y = s(w * (45 * u + 6 * (1 - np.exp(-u * 18)))) * np.exp(-u * 7) + .8 * filt(z, "band", (250, 2600)) * np.exp(-u * 22)
        for k, (a, f) in enumerate(((.10, 620), (.17, 510), (.27, 730), (.36, 580))): v = np.maximum(u - a, 0); y = y + (u > a) * (.35 / (1 + .5 * k)) * (s(w * f * v) + .6 * s(w * f * 2.71 * v)) * np.exp(-v * 55)
    elif n == "wusch": y = filt(z, "band", (400, 3000)) * np.clip(u / .3, 0, 1) ** 2 * (u < .33)
    elif n == "plopp": y = s(w * (320 * u + 900 * u * u)) * np.exp(-u * 26)
    elif n == "bohrer": y = (((u * (105 + 60 * np.minimum(u, .3))) % 1) * 2 - 1) * np.clip(u / .06, 0, 1) * (u < .62); y = filt(y, "band", (180, 3200)) + .15 * filt(z, "high", 3000) * (u < .62)
    elif n == "ding": y = sum(a * s(w * f * u) * np.exp(-u * k) for f, a, k in ((2330, 1, 9), (3710, .6, 13), (5890, .35, 20))) * (1 + .5 * s(w * 21 * u) * np.exp(-u * 3))
    elif n == "kasse": y = sum(s(w * f * np.maximum(u - a, 0)) * (u > a) * np.exp(-np.maximum(u - a, 0) * 12) for a, f in ((0, 1760), (.09, 2637))) + .5 * filt(z, "high", 4000) * np.exp(-u * 40)
    elif n == "alarm": y = np.sign(s(w * np.where((u * 5) % 1 < .5, 740, 988) * u)) * np.clip(u / .01, 0, 1) * (u < .6); y = filt(y.astype(np.float32), "band", (500, 2600))
    elif n == "klatsch": y = filt(z, "band", (900, 5000)) * np.exp(-u * 45)
    else: raise ValueError(n)
    y = np.asarray(y, np.float32); return fades(y / np.abs(y).max() * .9, .001, .05)
METER = pyln.Meter(SR); N = int(SR * sec)
def lufs(a): return METER.integrated_loudness(np.tile(a, int(np.ceil(SR * 1.2 / len(a)))) if len(a) < SR * 1.2 else a)
def put(bus, a, at, g=0.0): i = max(0, int(at * SR)); s = a[:max(0, N - i)]; bus[i:i + len(s)] += s * db(g)
VOICE = "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3.5:attack=6:release=90:makeup=2"; VL = -14.6
vbus, fxb = np.zeros(N, np.float32), np.zeros(N, np.float32)
for p in P:
    if p["art"] == "lektor": a = load(os.path.join(ROOT, "public", vo[p["key"]]["file"])); a = ff(a, (f"atempo={p['tempo']}," if p["tempo"] != 1 else "") + VOICE); put(vbus, fades(a * db(VL - lufs(a))), p["s"])
SH = []
for s in shouts: q = load(os.path.join(SFXD, s["files"][0])); q = ff(q / np.abs(q).max() * .7, "acompressor=threshold=0.2:ratio=2.5:attack=3:release=70:makeup=1.6"); SH.append(fades(q * db(VL + 3.9 - lufs(q)), .003, .04))
FX = {n: synth(n) for n in {s["name"] for s in sfx} | {"klatsch"}}
for s in sfx: put(fxb, FX[s["name"]], s["f"] / FPS, s["g"])
for s in shouts:  # klaskanie na każde uderzenie w oknie mema
    for i in range(int(np.ceil((s["s"] / FPS - PH) / BEAT - .01)), int((s["e"] / FPS - PH) / BEAT) + 1): put(fxb, FX["klatsch"], i * BEAT + PH, -13)
smooth = lambda m, d: np.convolve(np.pad(m, int(d * SR), "edge"), np.ones(int(d * SR)) / int(d * SR), "same")[int(d * SR):-int(d * SR)].astype(np.float32)
def env(iv, g):
    m = np.ones(N, np.float32)
    for a, b in iv: m[max(0, int((a / FPS - .04) * SR)):int((b / FPS + .03) * SR)] = db(g)
    return smooth(m, .05)
SP = [(l["s"], l["e"]) for l in lines if l["art"] == "lektor"]; RF = [(l["s"], l["e"]) for l in lines if l["art"] == "okrzyk"]
mu = musik08.full(sec + 1.1)[int((BEAT - PH) * SR):][:N]; mu = mu * db(VL - 3.0 - lufs(mu)); sp = np.clip(1 - env(SP, -200), 0, 1); mu = (mu - .55 * filt(mu, "band", (900, 4200)) * sp) * env(SP, -8.0) * env(RF, -1.0)
rest = mu + fxb * env(SP, -3); fin = np.ones(N, np.float32); k = int(.02 * SR); fin[-k:] = np.linspace(1, 0, k)
tp = lambda a: 20 * np.log10(np.abs(resample_poly(a, 4, 1)).max()); INT = lambda a: METER.integrated_loudness(np.stack([a, a], 1)); seg = lambda a, s, e: a[int(s / FPS * SR):int(e / FPS * SR)]
def lim(a, ceil=-2.5): return ff(a, f"aresample=192000,alimiter=limit={db(ceil):.4f}:attack=3:release=50:level=false,aresample={SR}")[:N]
extra = np.zeros(len(shouts))
for _ in range(5):
    sbus = np.zeros(N, np.float32)
    for s, y, x in zip(shouts, SH, extra): put(sbus, y, s["s"] / FPS, x)
    mix = (vbus + sbus + rest) * fin; g = -13.5 - INT(mix)
    for _ in range(5):
        out = lim(mix * db(g)); d = -13.5 - INT(out); g += d
        if abs(d) < .1: break
    vo_l = float(np.median([lufs(seg(out, a, b)) for a, b in SP])); sh_l = np.array([lufs(seg(out, a, b)) for a, b in RF]); miss = np.maximum(0, vo_l + 3.7 - sh_l)
    if miss.max() < .05: break
    extra += miss * 1.3
out = np.pad(out, (0, max(0, N - len(out)))); I, T = INT(out), tp(out); MP = os.path.join(E, "mix.wav"); sf.write(MP, np.stack([out, out], 1), SR, subtype="PCM_16")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", MP, "-af", "ebur128,silencedetect=n=-45dB:d=0.4", "-f", "null", "-"], capture_output=True, text=True).stderr; lra = float(re.findall(r"LRA:\s+([\d.]+) LU", r)[-1]); sil = re.findall(r"silence_start: ([\d.]+)", r)
print(f"I {I:.1f} LUFS, TP {T:.1f} dBTP, LRA {lra}; lektor {vo_l:.1f}, mem {[round(float(q), 1) for q in sh_l]}; muzyka pod lektorem {lufs(np.concatenate([seg(mu, a, b) for a, b in SP])) - VL:.0f} dB")
if abs(I + 13.5) > .4: err.append(f"głośność {I:.1f}")
if T > -2: err.append(f"TP {T:.1f}")
if min(sh_l) - vo_l < 3: err.append(f"mem tylko {min(sh_l) - vo_l:.1f} dB nad lektorem")
if lra > 5: err.append(f"LRA {lra}")
if sil: err.append(f"cisza od {sil[:4]}")
print("BŁĘDY: " + "; ".join(err) if err else f"OK {TOTAL} klatek"); sys.exit(bool(err))
