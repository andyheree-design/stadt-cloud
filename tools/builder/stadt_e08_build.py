# E08 „ICH MUSS RAUS!”: lektor + 4× oryginalny okrzyk (4. = struś) + Huss jako klakson + WŁASNA muzyka 119 BPM, wg WZOR-2026-12-25.md.
# W chmurze: bash tools/chmura.sh build e08.  Lokalnie tylko sam plan (sekunda, bez audio): python tools/builder/stadt_e08_build.py --plan
import difflib, json, os, re, subprocess, sys, tempfile
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
PLAN_ONLY = "--plan" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__)); CLOUD = os.path.expanduser("~/stadt-cloud")
ROOT = os.path.dirname(os.path.dirname(HERE)) if os.path.basename(HERE) == "builder" else CLOUD
PUB = os.path.join(ROOT, "public"); E = os.path.join(PUB, "stadt", "e08"); SFXD = os.path.join(ROOT, "tools", "builder", "sfx")
SR, FPS, BPM = 48000, 60, 119; BEAT = 60 / BPM
fr = lambda t: int(round(t * FPS)); db = lambda g: 10 ** (g / 20)
norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())

def tokens(x):
    sc, al = x["text"].split(), x["words"]; A, B = [norm(s) for s in sc], [norm(w["w"]) for w in al]; T = [None] * len(sc)
    for a, b, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for k in range(n): T[a + k] = (al[b + k]["s"], al[b + k]["e"])
    assert None not in T, f"wiersz {x['line']}: brak czasu słowa {[s for s, t in zip(sc, T) if t is None]}"
    return [{"t": s, "s": a, "e": b} for s, (a, b) in zip(sc, T)]

vo = {x["line"]: x for x in json.load(open(os.path.join(E, "vo2.json"), encoding="utf-8"))}
for x in json.load(open(os.path.join(E, "vo.json"), encoding="utf-8")):
    if x["line"] in (1, 3, 5, 8): vo[x["line"]] = x        # te cztery linie zostają z v1 (ten sam głos i tempo)
HUSS_W = [(0.0, .11), (.22, .30), (.41, .49), (.97, 1.14), (1.19, 1.27), (1.38, 1.692)]; HUSS_D = 1.754
for L in (2, 30): vo[L] = {"line": L, "file": "stadt/e08/huss.wav", "dur": HUSS_D, "text": " ".join(["Huss!"] * 6), "words": [{"w": "Huss!", "s": a, "e": b} for a, b in HUSS_W]}
SHOUT_D, RAUS = 1.55, 0.56      # okrzyk: „(Ja) ich” 0,1–0,4 · „muss” 0,4 · „raus” 0,6–1,44
SPLIT = 0.545                   # „In dieser Stadt” | okrzyk | „hält der Bus nur…”
ORDER = [1, 2, 3, 5, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 30]
PLAN = {
    1: [("In", "hookBus"), ("hält", "hookStop"), ("wenn", "hookRule")],
    3: [("Der", "bbSit")], 5: [("Sogar", "babySit")], 8: [("Ich", "benIntro"), ("ich", "benKnopf")],
    10: [("Ich", "benFl")], 11: [("Maus", "drvMaus")], 12: [("Nein", "benNein")], 13: [("Haus", "drvHaus")], 14: [("Raus", "benRaus2")], 15: [("Strauß", "drvStrauss")],
    16: [("Raus", "benRaus3")], 17: [("Applaus", "drvApplaus")], 18: [("Das", "montag")], 19: [("Heute", "freitag")],
    20: [("Ich", "luft1"), ("tief", "luft2")], 21: [("Es", "pieps1"), ("Pieps", "pieps2")], 22: [("Da", "wut1"), ("dem", "wut2")],
    24: [("Ach", "drvAch"), ("Sag", "drvSag")], 25: [("Endlich", "frei1"), ("ich", "frei2")], 26: [("Aber", "oh"), ("noch", "ruck")], 27: [("Ich", "benRein")], 28: [("Schwein", "drvSchwein")],
}
REFRAIN = {2: ("hussBus", "hussCrowd"), 30: ("hussTiere", "hussBus2")}
SHOUT = {1: ("hookYell", "hookYell2"), 3: ("bbYell", "bbRaus"), 5: ("babyYell", "babyRaus"), 22: ("strYell", "strRaus")}
# puenta obrazkowa zaraz po słowie kierowcy (bez lektora): ujęcia i czas w s
GAG = {11: [("revMaus", 1.0)], 13: [("revHaus", 1.15)], 15: [("revStrauss", 1.15)], 17: [("applaus1", 1.05), ("applaus2", 1.0)], 19: [("freitag2", 0.55)], 22: [("bremse", 0.75)], 28: [("revSchwein", 1.35)]}
GAP = {2: .14, 5: .14, 8: .2, 10: .22, 11: .1, 13: .1, 15: .1, 17: .1, 18: .12, 19: .12, 20: .14, 21: .5, 22: .04, 24: .14, 25: .12, 26: .16, 27: .22, 28: .06, 30: .1}

lines, shots, shouts, clips, segs, t = [], [], [], [], [], 0.0
def shot(sid, L, s):
    assert not any(q["id"] == sid for q in shots), f"powtórzone ujęcie {sid}"
    shots.append({"id": sid, "line": L, "s": max(0, s), "e": 0})
def shout(L, t):
    shouts.append({"s": fr(t), "raus": fr(t + RAUS), "e": fr(t + SHOUT_D), "who": SHOUT[L][0][:-4]})
    [shot(q, L, fr(t + k * RAUS) - 2) for k, q in enumerate(SHOUT[L])]; return t + SHOUT_D
for L in ORDER:
    x = vo[L]; ws = tokens(x); fahrer = L in (11, 13, 15, 17, 28)
    if fahrer: t += .2; ws[-1]["e"] = max(ws[-1]["e"], min(x["dur"] - .04, ws[0]["s"] + .5))  # kierowca: chwila namysłu, potem słowo
    off = t - ws[0]["s"] + (0.0 if L > 1 else ws[0]["s"])
    if L == 1:  # „In dieser Stadt” → okrzyk → zasada
        jump = SHOUT_D + 0.03
        words = [{"t": w["t"], "s": fr(w["s"] + (jump if w["s"] >= SPLIT else 0)), "e": fr(min(w["e"], SPLIT) if w["s"] < SPLIT else w["e"] + jump)} for w in ws]
        end = ws[-1]["e"] + jump; clips += [(L, 0.0, SPLIT, 0.0), (L, SPLIT, x["dur"], SPLIT + jump)]
        shot("hookBus", 1, 0); shout(1, SPLIT + 0.02)
        for pre, sid in PLAN[1][1:]: shot(sid, 1, next(w["s"] for w in words if norm(w["t"]).startswith(pre)) - 2)
    else:
        words = [{"t": w["t"], "s": fr(w["s"] + off), "e": fr(w["e"] + off)} for w in ws]; end = ws[-1]["e"] + off
        clips.append((L, max(0, ws[0]["s"] - 0.02), min(x["dur"], ws[-1]["e"] + 0.12), t - min(0.02, ws[0]["s"])))
        if L in REFRAIN:
            for i, sid in enumerate(REFRAIN[L]): shot(sid, L, words[i * 3]["s"] - 3)
        else:
            j = 0
            for pre, sid in PLAN[L]:
                while j < len(words) and not norm(words[j]["t"]).startswith(norm(pre)): j += 1
                assert j < len(words), f"brak kotwicy {pre!r} w wierszu {L}"
                shot(sid, L, words[j]["s"] - (15 if fahrer else 4)); j += 1
    lines.append({"line": L, "file": x["file"], "s": fr(t), "e": fr(end), "words": words})
    t = end
    if L in SHOUT and L != 1: t = shout(L, t + (0.05 if L != 22 else 0.16)) - 0.04
    if L == 2: segs.append({"k": "hook", "s": 0.0, "e": t + 0.1})
    if L in GAG:
        if L == 17: segs.append({"k": "party", "s": t - 0.02, "e": t + sum(d for _, d in GAG[L])})
        for sid, d in GAG[L]: shot(sid, L, fr(t + 0.04)); t += d
    t += GAP.get(L, 0.10)
segs.append({"k": "final", "s": lines[-1]["s"] / FPS, "e": t + 0.25})
TOTAL = fr(t + 0.25)
for a, b in zip(shots, shots[1:]): a["e"] = b["s"]
shots[-1]["e"] = TOTAL
lens = np.array([(s["e"] - s["s"]) / FPS for s in shots]); sec = TOTAL / FPS
nw = sum(len(l["words"]) for l in lines)
print(f"czas {sec:.2f} s, ujęć {len(shots)}, mediana {np.median(lens):.2f}, min {lens.min():.2f} max {lens.max():.2f}; słów/min {nw / sec * 60:.0f}; party {segs[1]['s'] / sec:.0%}–{segs[1]['e'] / sec:.0%}; okrzyk 1 w {shouts[0]['s'] / FPS:.2f} s; zasada do {lines[0]['e'] / FPS:.2f} s")
for s, l in zip(shots, lens):
    if l > 2.0 or l < 0.5: print(f"  uwaga {s['id']} (w. {s['line']}) {l:.2f} s")
assert 34 <= sec <= 46 and 0.7 <= np.median(lens) <= 1.35 and lens.max() <= 2.6 and lens.min() >= 0.35, "tempo poza planem v2"
assert shouts[0]["s"] <= 1.3 * FPS and lines[0]["e"] <= 4.1 * FPS, "hook za wolny"
# B-48: puenta (okrzyk, przesłyszenie, spadający rekwizyt) najrzadziej co 5 s; v1 miało dziurę 43 s
pt = sorted([q["raus"] / FPS for q in shouts] + [q["s"] / FPS for q in shots if q["id"] in ("hussCrowd", "revMaus", "revHaus", "revStrauss", "applaus1", "freitag", "pieps2", "drvAch", "ruck", "revSchwein", "hussTiere")] + [sec]); hole = max(b - a for a, b in zip([0] + pt, pt))
print(f"puent {len(pt) - 1}, najdłuższa dziura {hole:.1f} s"); assert hole <= 5, f"B-48: {hole:.1f} s bez puenty"

def word(L, pre): return next(w for l in lines if l["line"] == L for w in l["words"] if norm(w["t"]).startswith(norm(pre)))["s"]
ls = lambda L: next(l["s"] for l in lines if l["line"] == L); le = lambda L: next(l["e"] for l in lines if l["line"] == L)
at = lambda sid: next(q["s"] for q in shots if q["id"] == sid)
counter = []

# SFX: każdy należy do puenty (B-41: bez whooshy)
sfx = [{"name": n, "f": int(f), "g": g} for n, f, g in [
    ("BRAKE", word(1, "hält"), -13), ("SQUEAK", at("revMaus") + 5, -9), ("THUD", at("revHaus") + 13, -3), ("HOOT", at("revStrauss") + 10, -7), ("CLAP", at("applaus1"), -7),
    ("vine-boom", word(19, "Freitag"), -8), ("PIEPS", le(21) - 2, -9), ("BRAKE", at("bremse"), -8), ("PLOPP", at("drvAch") - 3, -8), ("SPARKLE", at("frei1") + 4, -12), ("record-scratch", at("oh") - 4, -11), ("WHISTLE", at("revSchwein"), -12), ("OINK", at("revSchwein") + 26, -4)]]
rate = len(sfx) / sec * 10; assert rate <= 3.7, f"B-41: SFX {rate:.1f}/10 s"
print(f"SFX {len(sfx)} = {rate:.1f}/10 s")
beats = [{"k": s["k"], "s": fr(s["s"]), "e": fr(s["e"]), "f": [round((s["s"] + i * BEAT) * FPS, 2) for i in range(int((s["e"] - s["s"]) / BEAT) + 1)]} for s in segs]
TL = {"fps": FPS, "frames": TOTAL, "bpm": BPM, "audio": "stadt/e08/mix.wav", "lines": lines, "shots": shots, "shouts": shouts, "sfx": sfx, "counter": counter, "beats": beats}
json.dump(TL, open(os.path.join(E, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if PLAN_ONLY: print("ids:", " ".join(s["id"] for s in shots)); sys.exit()

# ───────── audio ─────────
import pyloudnorm as pyln, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
TMP = tempfile.mkdtemp(prefix="e08b_")
def ff(a, af, sr_out=SR):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af, "-ac", "1", "-ar", str(sr_out), "-f", "f32le", "-"], input=a.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def load(p):
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
    assert len(y) and np.abs(y).max() > 0.05, f"CISZA w {p}"; return y
filt = lambda y, kind, f, o=2: sosfilt(butter(o, f, kind, fs=SR, output="sos"), y).astype(np.float32)
METER = pyln.Meter(SR, block_size=0.4)
def lufs(a):  # krótkie kawałki: dopełnij powtórzeniem
    k = int(np.ceil(SR * 1.2 / len(a))); return METER.integrated_loudness(np.tile(a, k) if k > 1 else a)
def fades(a, i=0.004, o=0.012):
    a = a.copy(); n, m = int(i * SR), int(o * SR); a[:n] *= np.linspace(0, 1, n); a[-m:] *= np.linspace(1, 0, m); return a

N = int(SR * sec); vbus, hbus, sbus, fxb = (np.zeros(N, np.float32) for _ in range(4))
def put(bus, a, at, g=0.0):
    i = max(0, int(at * SR)); s = a[: max(0, N - i)]; bus[i:i + len(s)] += s * db(g)
VOICE = "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3.5:attack=6:release=90:makeup=2"
VL = -14.6  # lektor
for L in vo:
    if L in REFRAIN: continue
    a = ff(load(os.path.join(PUB, vo[L]["file"])), VOICE); q = np.pad(a, (0, max(0, int(.45 * SR) - len(a)))); a *= db(VL - lufs(q) - (3 if L in (10, 27) else 0))  # szept 3 dB ciszej
    for l, s0, s1, at in clips:
        if l == L: put(vbus, fades(a[int(s0 * SR):int(s1 * SR)]), at)
# okrzyk: 4× ten sam oryginalny głos, najgłośniejszy element; w kulminacji pogłos wagonu
yell = load(os.path.join(SFXD, "okrzyk.wav"))
def dense(a, ceil=0.0):  # gęstszy = głośniejszy przy tym samym szczycie (limit TP -2,5)
    a = ff(a / np.abs(a).max() * .5, "acompressor=threshold=0.09:ratio=4:attack=2:release=60:makeup=2"); a = a / np.abs(a).max(); a = np.tanh(a * 1.9) / np.tanh(1.9); return a
yell = dense(yell); yell *= db(VL + 5.0 - lufs(yell))
for k, s in enumerate(shouts):
    y = yell
    if k == 3:
        y = np.concatenate([yell, np.zeros(int(0.5 * SR), np.float32)])
        for d, g in ((0.11, .28), (0.19, .2), (0.31, .13), (0.43, .08)): n = int(d * SR); y[n:n + len(yell)] += (filt(yell, "low", 3500) * g)[: len(y) - n]
    put(sbus, y, s["s"] / FPS)

# Huss = klakson autobusu: własny chór + dwutonowy klakson w tym samym rytmie
def horn(d):
    u = np.arange(int(d * SR)) / SR; w = sum(np.sign(np.sin(2 * np.pi * f * u)) * .35 + np.sin(2 * np.pi * f * u) for f in (311.1, 392.0, 466.2))
    return fades(filt(w.astype(np.float32), "low", 2600) * 0.3, 0.008, 0.03)
# B-47: klakson 0.5 zagłuszał „Huss” (Whisper nie słyszał); źródło i poziom klaksonu wybrane pomiarem, wariant przez HUSS_V="x2c|chor:poziom"
HSRC, HORN = os.environ.get("HUSS_V", "x2c:0").split(":"); HORN = float(HORN)
hs = load(os.path.join(PUB, "stadt", "e07", "huss_x2c.wav") if HSRC == "x2c" else os.path.join(SFXD, "huss.wav")); hs = fades(hs[: int(HUSS_D * SR)].copy(), .002, .02)
def shift(a, semi):
    r = 2 ** (semi / 12); b = ff(a, f"asetrate={int(SR * r)},aresample={SR},atempo={1 / r:.5f}"); return np.pad(b, (0, max(0, len(a) - len(b))))[: len(a)]
ch = hs.copy()
for semi, d, g in () if HSRC == "x2c" else ((3, .018, .5), (-3, .031, .5), (-5, .012, .35)): n = int(d * SR); ch[n:] += shift(hs, semi)[: len(hs) - n] * g
hn = np.zeros_like(ch)
for a, b in HUSS_W: q = horn(b - a + 0.03); i = int(a * SR); q = q[: len(hn) - i]; hn[i:i + len(q)] += q
ch = ch / np.abs(ch).max() + hn / np.abs(hn).max() * HORN
ch = dense(ch); ch *= db(VL + 2.3 - lufs(ch))
sf.write(os.path.join(E, "huss.wav"), ch / max(1, np.abs(ch).max() * 1.05), SR, subtype="PCM_16")
for L in REFRAIN: put(hbus, ch, ls(L) / FPS)

h01 = lambda x: np.modf(np.abs(np.sin(np.floor(x) * 127.1) * 43758.5453))[0]
def synth(name):
    rng = np.random.default_rng(1); n = int(SR * 1.6); u = np.arange(n) / SR; z = rng.standard_normal(n).astype(np.float32); s = lambda f: np.sin(2 * np.pi * f * u)
    if name == "BRAKE": ph = 2 * np.pi * np.cumsum(2300 - 500 * u + 40 * s(31)) / SR; y = (np.sin(ph) + .5 * np.sin(1.51 * ph) + filt(z, "band", (1500, 5000)) * .8) * np.clip(u / .03, 0, 1) * np.exp(-u * 4.2)
    elif name == "DOOR": y = filt(z, "high", 2500) * np.clip(u / .02, 0, 1) * np.exp(-u * 6) + (u > .38) * np.exp(-np.maximum(u - .38, 0) * 28) * s(95) * 1.2
    elif name == "CRICKET": y = s(4300) * (np.sin(2 * np.pi * 28 * u) > 0) * (((u % .5) < .22)) * (u < 1.25)
    elif name == "CLUNK": y = (s(70) + .6 * s(143)) * np.exp(-u * 16) + filt(z, "band", (700, 3500)) * np.exp(-u * 40) * 1.5 + (.4 * s(1210) + .3 * s(1873)) * np.exp(-u * 11) * .5
    elif name == "BELL": y = (s(1890) + .7 * s(2540) + .4 * s(3710)) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 17 * u))) * np.exp(-u * 2.5) * (u < .9)
    elif name == "SPLASH": y = filt(z, "low", 5000) * np.exp(-u * 5) * np.clip(u / .012, 0, 1) + sum(np.sin(2 * np.pi * f * u * (1 + 4 * u)) * np.exp(-u * 16) * .4 for f in (420, 690))
    elif name == "REV": ph = 2 * np.pi * np.cumsum(55 + 95 * np.clip(u / .8, 0, 1) ** 1.5) / SR; y = filt((((ph / np.pi) % 2 - 1) + .5 * ((1.5 * ph / np.pi) % 2 - 1)).astype(np.float32), "low", 1600) * np.clip(u / .08, 0, 1) * np.clip((1.4 - u) / .5, 0, 1)
    elif name == "PIEPS": ph = 2 * np.pi * np.cumsum(1900 + 900 * np.clip(u / .16, 0, 1) ** .6) / SR; y = np.sin(ph) * np.clip(u / .012, 0, 1) * np.clip((.24 - u) / .05, 0, 1)
    elif name == "SQUEAK": y = sum((u > d) * np.sin(2 * np.pi * np.cumsum(2300 + 900 * np.sin(np.clip((u - d) / .13, 0, 1) * np.pi)) / SR) * np.clip((u - d) / .008, 0, 1) * np.clip((d + .13 - u) / .03, 0, 1) for d in (0, .19))
    elif name == "THUD": y = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-u * 9) + 42) / SR) * np.exp(-u * 7) * 1.3 + filt(z, "low", 1400) * np.exp(-u * 16) * 1.4 + filt(z, "band", (900, 4200)) * np.exp(-np.maximum(u - .12, 0) * 11) * (u > .12) * .45 * (h01(u * 38) > .5)
    elif name == "HOOT": f = 190 + 70 * np.sin(np.clip(u / .5, 0, 1) * np.pi) + 6 * s(24); ph = 2 * np.pi * np.cumsum(f) / SR; y = filt((np.sin(ph) + .6 * np.sin(2 * ph) + .5 * np.sin(3 * ph) + .3 * np.sin(5 * ph)).astype(np.float32), "low", 2200) * np.clip(u / .03, 0, 1) * np.clip((.55 - u) / .12, 0, 1)
    elif name == "CLAP":
        n2 = int(SR * 2.1); y = np.zeros(n2, np.float32); c0 = filt(rng.standard_normal(2400), "band", (900, 3800)) * np.exp(-np.arange(2400) / SR * 130)
        for q in np.sort(rng.uniform(0, 1.95, 620)): i = int(q * SR); m = c0 * rng.uniform(.25, 1); y[i:i + len(m)] += m[: n2 - i]
        uu = np.arange(n2) / SR; y = y * np.clip(uu / .12, 0, 1) * np.clip((2.08 - uu) / .3, 0, 1)
    elif name == "PLOPP": y = np.sin(2 * np.pi * np.cumsum(420 + 900 * np.clip(u / .05, 0, 1) ** 2) / SR) * np.exp(-u * 38) + (u > .16) * np.sin(2 * np.pi * np.cumsum(470 + 1000 * np.clip((u - .16) / .05, 0, 1) ** 2) / SR) * np.exp(-np.maximum(u - .16, 0) * 38)
    elif name == "WHISTLE": y = np.sin(2 * np.pi * np.cumsum(2500 - 3300 * u) / SR) * np.clip(u / .02, 0, 1) * np.clip((.42 - u) / .03, 0, 1)
    elif name == "OINK": y = sum((u > d) * np.clip((u - d) / .015, 0, 1) * np.clip((d + .17 - u) / .05, 0, 1) * filt((((u * f0 * (1 + .25 * np.sin((u - d) * 18))) % 1) * 2 - 1 + .5 * z * (h01(u * 74) > .4)).astype(np.float32), "band", (260, 2100)) for d, f0 in ((0, 150), (.24, 175)))
    elif name == "SPARKLE": y = sum((u > d) * np.sin(2 * np.pi * f * (u - d)) * np.exp(-np.maximum(u - d, 0) * 7) for d, f in ((0, 1568), (.08, 1976), (.16, 2349), (.24, 3136)))
    else: raise ValueError(name)
    y = np.asarray(y, np.float32); return y / np.abs(y).max() * .9
cache = {}
for s in sfx:
    n = s["name"]; cache.setdefault(n, None)
    if cache[n] is None: cache[n] = synth(n) if n.isupper() else load(os.path.join(SFXD, n + ".wav")); cache[n] = cache[n] / np.abs(cache[n]).max() * .9
    put(fxb, cache[n], s["f"] / FPS, s["g"])

# muzyka: 119 BPM, a-Moll (Am F C G), stopa 4/4, klaskanie, bas na „i”, akordy, własna melodia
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
def pad(n):
    y = np.zeros(n + SR * 3, np.float32); step = BEAT * 4; k = 0
    while k * step < n / SR:
        L = int((step + .5) * SR); u = np.arange(L) / SR; c = CH[k % 4][1]
        w = sum(np.sin(2 * np.pi * hz(m) * u * q) for m in c for q in (.998, 1.002)) + .25 * sum(np.sin(4 * np.pi * hz(m) * u) for m in c)
        i = int(k * step * SR); y[i:i + L] += (w * np.clip(u / .4, 0, 1) * np.clip((step + .5 - u) / .5, 0, 1)).astype(np.float32); k += 1
    return filt(y[:n], "high", 230)
mus = np.zeros(N, np.float32); LV = {"hook": -9, "party": -4, "final": -8}; on = np.zeros(N, np.float32)
for s in segs:
    y = full(s["e"] - s["s"]); y *= db(VL + LV[s["k"]] - lufs(y)); put(mus, y, s["s"]); on[int(s["s"] * SR):int(s["e"] * SR)] = 1
smooth = lambda m, d: np.convolve(m, np.ones(int(d * SR)) / int(d * SR), "same").astype(np.float32)
pd = pad(N); pd *= db(VL - 18 - lufs(pd)); pg = 1 - on
q0, q1 = ls(20) / FPS, ls(24) / FPS; pg[int(q0 * SR):int(q1 * SR)] = 0  # wdech, pieps, krzyk, stop: cisza pod spodem
mus += pd * smooth(pg, .15)
cut = np.ones(N, np.float32)
for s in shouts: cut[max(0, int((s["s"] / FPS - .03) * SR)):int(s["e"] / FPS * SR)] = db(-20)
rest = (mus + fxb) * smooth(cut, .03)
for L in REFRAIN: a, b = int(ls(L) / FPS * SR), int(le(L) / FPS * SR); rest[a:b] *= db(-9)
mix = vbus + hbus + sbus + rest; mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))

def tp(a): return 20 * np.log10(np.abs(resample_poly(a, 4, 1)).max())
def lim(a, ceil=-2.5):  # limiter z 4× nadpróbkowaniem
    return ff(a, f"aresample=192000,alimiter=limit={db(ceil):.4f}:attack=3:release=50:level=false,aresample={SR}")[:N]
INT = lambda a: METER.integrated_loudness(np.stack([a, a], 1))  # B-46: plik jest stereo, więc +3 dB względem mono
g = -13.5 - INT(mix)
for _ in range(5):
    out = lim(mix * db(g)); d = -13.5 - INT(out); g += d
    if abs(d) < .1: break
I, T = INT(out), tp(out)
sf.write(os.path.join(E, "mix.wav"), np.stack([out, out], 1), SR, subtype="PCM_16")
# kontrola: okrzyk vs lektor, pad vs lektor, LRA
seg = lambda a, s, e: a[int(s / FPS * SR):int(e / FPS * SR)]
vo_l = np.median([lufs(seg(out, l["s"], l["e"])) for l in lines if l["line"] not in (1, 2, 30, 10, 27)])
sh_l = [lufs(seg(out, s["s"], s["e"])) for s in shouts]; hu_l = [lufs(seg(out, ls(L), le(L))) for L in REFRAIN]
lra = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(E, "mix.wav"), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
ff_i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", lra)[-1]); lra = float(re.findall(r"LRA:\s+([\d.]+) LU", lra)[-1])
print(f"I {I:.1f} LUFS (ffmpeg {ff_i}), TP {T:.1f} dBTP, LRA {lra}; lektor {vo_l:.1f}, okrzyki {[round(float(q), 1) for q in sh_l]}, Huss {[round(float(q), 1) for q in hu_l]}; pad {lufs(pd) - VL:.0f} dB")
err = []
if abs(I + 13.5) > .4 or abs(ff_i + 13.5) > .4: err.append(f"głośność {I:.1f} / ffmpeg {ff_i} (B-46)")
if T > -2: err.append(f"TP {T:.1f} > -2 (B-41)")
if min(sh_l) - vo_l < 3.5: err.append(f"okrzyk tylko {min(sh_l) - vo_l:.1f} dB nad lektorem")
if min(hu_l) - vo_l < 1: err.append("Huss za cicho (B-03)")
if lra > 5: err.append(f"LRA {lra}")
print("BŁĘDY: " + "; ".join(err) if err else f"OK {TOTAL} klatek"); sys.exit(bool(err))
