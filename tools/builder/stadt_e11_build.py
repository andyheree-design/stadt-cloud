# E11 „ICH STECH DICH AB”: pszczoła mówi ORYGINALNYM głosem z mema (e11_*.wav; decyzja użytkownika 26.12), lektor Ben, kierowca z E08 przekręca „abstechen” → „abstempeln”. Bez Hussa.
# W chmurze: bash tools/chmura.sh build e11.  Lokalnie: --plan (sam plan) albo --test (wczytanie plików, bez miksu)
import json, os, re, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
PLAN_ONLY, TEST = "--plan" in sys.argv, "--test" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
PUB = os.path.join(ROOT, "public"); E = os.path.join(PUB, "stadt", "e11"); SFXD = os.path.join(HERE, "sfx")
SR, FPS, BPM = 48000, 60, 128; BEAT = 60 / BPM
fr = lambda t: int(round(t * FPS)); db = lambda g: 10 ** (g / 20)
norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())
vo = {x["key"]: x for x in json.load(open(os.path.join(E, "vo.json"), encoding="utf-8"))}

# ───────── plan: scenariusz w kolejności czasu ─────────
lines, shots, shouts, clips, mus, sfx, pts, stille, marken, t = [], [], [], [], [], [], [], [], {}, 0.0
def shot(sid):
    assert all(q["id"] != sid for q in shots), sid
    shots.append({"id": sid, "line": len(lines) + 1, "s": fr(t), "e": 0})
def pause(d): global t; t += d
def mark(n, d=0.0): marken[n] = fr(t + d)  # chwila skutku: obraz bierze ją z timeline.json (zgranie co do klatki)
def say(key, a=0, b=None, cut={}, art="lektor", g=0.0):
    global t
    x = vo[key]; T, W = x["text"].split(), x["words"]; assert len(T) == len(W) and all(norm(p) == norm(q["w"]) for p, q in zip(T, W)), key
    b = len(T) if b is None else b; s0 = max(0, W[a]["s"] - .03); s1 = min(x["dur"], W[b - 1]["e"] + (.10 if b == len(T) else .05)); t0 = t
    ws = [{"t": T[i], "s": fr(t0 + W[i]["s"] - s0), "e": fr(t0 + W[i]["e"] - s0)} for i in range(a, b)]
    for i, sid in sorted(cut.items()): t = t0 + W[i]["s"] - s0 - .05; shot(sid)
    clips.append({"key": key, "s0": s0, "s1": s1, "at": t0, "art": art, "g": g})
    lines.append({"line": len(lines) + 1, "art": art, "file": x["file"], "s": fr(t0), "e": ws[-1]["e"], "words": ws}); t = t0 + W[b - 1]["e"] - s0
ORIG = {  # oryginalne próbki z mema (wybór użytkownika): długość, słowa z początkiem w pliku; „amina koyim” → napis „amk”
 "hook": (2.07, [("So", 0), ("werde", .18), ("ich", .36), ("dich", .49), ("abstechen,", .70), ("amk!", 1.29)]), "hook0": (1.12, [("So", 0), ("werde", .18), ("ich", .36), ("dich", .49), ("abstechen!", .70)]),
 "weiss": (1.76, [("Ich", 0), ("weiß", .17), ("nicht,", .37), ("wer", .55), ("ihr", .69), ("seid,", .88), ("amk!", 1.15)]), "shampoo": (1.44, [("Ich", 0), ("rasiere", .13), ("euch", .40), ("alle", .60), ("mit", .84), ("Shampoo!", 1.0)]),
 "machen": (1.40, [("Was", 0), ("wollt", .23), ("ihr", .46), ("machen,", .57), ("amk?", .86)]), "schmerz": (1.39, [("Dafür", 0), ("will", .36), ("ich", .47), ("mein", .58), ("Schmerzensgeld!", .72)]),
 "vergiss": (1.58, [("Bruder,", 0), ("vergiss", .77), ("mich", 1.13), ("nicht!", 1.33)]), "body": (1.15, [("Hier", 0), ("sind", .18), ("meine", .32), ("Bodyguards!", .58)]), "mama": (1.17, [("Sonst", 0), ("steche", .33), ("ich", .63), ("euch", .78), ("ab!", 1.0)]),
 # 27.12: mem dużo częściej (życzenie użytkownika), dalsze oryginalne kwestie z tego samego nagrania (gen4.py)
 "messer": (1.14, [("Hier", 0), ("ist", .15), ("mein", .29), ("Messer,", .46), ("Bruder!", .77)]), "okay": (.87, [("Okay,", .06), ("Bruder?", .38)]), "markt": (1.50, [("Und", .04), ("dann", .28), ("rasiere", .52), ("ich", .84), ("den", .98), ("Markt!", 1.16)]),
 "tamam": (.70, [("Tamam,", .03), ("lan?", .45)]), "ciao": (.50, [("Ciao!", .06)]), "peace": (.79, [("Ciao!", .06), ("Peace!", .46)])}
def ruf(q, cut={}, nach=0.0, g=0.0):  # okrzyk pszczoły; cut = {numer słowa: ujęcie}
    global t
    D, W = ORIG[q]; t0 = t; st = q in ("hook", "mama"); f = "hook" if q == "hook0" else q; mark(q)
    for i, sid in sorted(cut.items()): t = t0 + W[i][1] - .03; shot(sid)
    t = t0; shouts.append({"typ": "halt" if st else "orig", "s": fr(t), "e": fr(t + D), "who": q, "g": g, "files": [f"e11_{f}.wav"], "dur": D}); en = [b for _, b in W[1:]] + [D]
    lines.append({"line": len(lines) + 1, "art": "okrzyk" if st else "original", "file": q, "s": fr(t), "e": fr(t + D) - 1, "words": [{"t": w, "s": fr(t + a), "e": fr(t + e) - 1} for (w, a), e in zip(W, en)]}); t += D + nach
def pt(name, d=0.0): pts.append((t + d, name))
def fx(name, g, d=0.0, foley=False): sfx.append({"name": name, "f": fr(max(0, t + d)), "g": g, "foley": foley})
BAR = lambda n: 1.816 + 1.875 * (n - 1)  # muzyka 128 BPM (pomiar takt.py)
def on(src, lv=0.0, at=None, st="musik"): off(at); mus.append({"s": t if at is None else at, "e": None, "src": src, "lv": lv, "st": st})
def off(at=None):
    if mus and mus[-1]["e"] is None: mus[-1]["e"] = t if at is None else at
def ruhe(d, tief=-19): off(); stille.append((t + .03, t + d - .02, tief)); pause(d)

shot("gasse"); on(BAR(8), -1.5); fx("klinge", -9, .35); say("stadt", b=8, cut={6: "polizei"}); pt("Schatten mit Klinge", -1.4); pt("Polizei versteckt sich", -.4)
off(); ruf("hook", {4: "klinge"}); pt("Augen über der Polizei", -1.9); pt("abstechen", -.9)
shot("biene"); mark("licht"); fx("KLICK", -9, -.05); pause(.12); on(BAR(9)); say("biene"); pt("es ist eine Biene", -.3); pause(.05)
shot("messer"); ruf("messer"); pt("Messer größer als sie", -.5); pause(.03)
shot("weiss"); ruf("weiss"); pt("Stadt weicht zurück", -.6); pause(.02)
shot("doener"); say("doener"); fx("geld", -9, -.75); pt("alles umsonst", -.4)
shot("okay"); ruf("okay"); pt("gibt sogar die Kasse her", -.4); pause(.05)
shot("lehrer"); say("lehrer"); pt("Lehrer macht Hausaufgaben", -.4)
shot("mayor"); say("mayor"); pause(.12)
shot("shampoo"); fx("rasur", -8, .25); ruf("shampoo"); pt("Bürgermeister wird rasiert", -.6)
shot("glatze"); mark("glatze"); fx("blubb", -8, .04); ruf("markt"); pt("Hund, Baum, Denkmal kahl", -1.0); pt("ganzer Markt hat Glatze", -.2); pause(.03)
shot("honig"); say("honig"); pt("Omas Honig", -.3); pause(.02)
shot("kamen"); mark("kamen"); fx("polizei", -8, -.55); say("kamen"); pt("50 Polizisten + Heli", -.7)
shot("machen"); off(); ruf("machen"); pt("Biene vor der Armee", -.6); pause(.03)
shot("gingen"); mark("gingen"); on(BAR(13)); fx("flucht", -9, .0); say("gingen"); pt("alle rennen weg", -.8); ruf("ciao"); pt("Ciao", -.3)
shot("nur"); say("nur"); pt("Busfahrer", -.6); pause(.02)
shot("droht"); ruf("hook0"); pt("droht dem Fahrer", -.5)
shot("ab"); say("f_ab", art="figur", g=1.0); pt("Abstempeln? Gerne!", -.5); pause(.02)
shot("stempel"); off(); mark("stempel", .10); fx("stempel", -4, .06); pt("BAMM", .15); pause(.90)
shot("schmerz"); on(BAR(17)); ruf("schmerz"); pt("Schmerzensgeld", -.5); pause(.03)
shot("oma"); say("sagte"); pause(.03); say("oma", art="figur", g=1.0); pt("Dann stich doch", -.3)
shot("stille"); ruf("tamam"); pt("Tamam, lan", -.3); fx("schreck", -9, -.45); mark("stille"); ruhe(.62, -34)
shot("klar"); on(BAR(3), -1.0); say("klar", cut={4: "tafel"}); pt("Sticht eine Biene", -.9); pt("stirbt sie", -.1); pause(.02); off()
shot("vergiss"); ruf("vergiss"); pt("im Sarg", -1.2); pt("vergiss mich nicht", -.2); pause(.02)
shot("sarg"); on(.424 + 1.853, 2.0, st="sarg"); mark("sarg"); pt("Sargträger tanzen", .3); pt("tanzen weiter", .9); pause(1.10)
shot("lachte"); off(); on(BAR(9)); fx("lachen", -10, .02, True); say("lachte"); pt("Stadt lacht", -.3); pause(.05)
shot("body"); off(); ruf("body"); pt("Bodyguards", -.4); pause(.06)
shot("hornisse"); mark("mama0"); fx("mama", -5, -.30); say("mama"); pt("Hornisse", -.2); pause(.06)
shot("mamaNah"); ruf("mama", g=.4); pt("Mama droht", -.3); pause(.04)
shot("jetzt"); on(BAR(19)); say("jetzt"); pt("Oma füttert sie", -.4); ruf("peace"); pt("Ciao, Peace", -.3)
shot("ende"); say("ende"); pt("sogar Oma hat Angst", -.3)
shot("zwei"); off(); say("f_zwei", art="figur", g=1.0); mark("aus", -.02); fx("KLICK", -9, -.08); pt("Zweimal abstempeln?", -.4); pause(.10)
TOTAL = fr(t); sec = TOTAL / FPS
for a, b in zip(shots, shots[1:]): a["e"] = b["s"]
shots[-1]["e"] = TOTAL

# ───────── strażnicy planu ─────────  (jedyna dłuższa przerwa w mowie: taniec z trumną po „vergiss mich nicht”, 1,75 s samej muzyki, zaakceptowana w ścieżce głosu)
lens = np.array([(s["e"] - s["s"]) / FPS for s in shots]); nw = sum(len(l["words"]) for l in lines)
print(f"czas {sec:.2f} s, ujęć {len(shots)}, mediana {np.median(lens):.2f}, śr {lens.mean():.2f}, min {lens.min():.2f} max {lens.max():.2f}; słów/min {nw / sec * 60:.0f}")
print(" ".join(f"{s['id']}:{l:.2f}" for s, l in zip(shots, lens)))
pats = [s for s in shouts if s["typ"] == "halt"]
for s in pats: print(f"  okrzyk {s['s'] / FPS:5.2f} s  {s['who']}")
err = []
if not (40 <= sec <= 46 and lens.max() <= 3.1): err.append(f"tempo/długość {sec:.1f} s (40–46)")
if lens.min() < .9: err.append(f"B-54: ujęcie krótsze niż 0,9 s ({shots[int(lens.argmin())]['id']} {lens.min():.2f})")
if lens.mean() > 1.40: err.append(f"B-12: śr. ujęcie {lens.mean():.2f} > 1,40")
if lines[0]["s"] > 3 or shouts[0]["s"] - lines[0]["e"] > 6: err.append("hook: zdanie od 0, okrzyk najpóźniej 0,1 s po zdaniu")
if len(pats) != 2 or len(shouts) != 15: err.append(f"mają być 2 okrzyki i 13 dalszych kwestii pszczoły, jest {len(shouts)}")
# B-61: mem ma nieść odcinek: pierwszy raz ≤ 1,9 s, potem przerwa bez mema ≤ 4,0 s
mg = [(y["s"] - x["e"]) / FPS for x, y in zip(shouts, shouts[1:])]; print(f"mem {len(shouts)}×, pierwszy {shouts[0]['s'] / FPS:.2f} s, najdłużej bez mema {max(mg):.2f} s (po {shouts[int(np.argmax(mg))]['who']})")
if shouts[0]["s"] / FPS > 1.9 or max(mg) > 4.0: err.append(f"B-61: mem za rzadko (pierwszy {shouts[0]['s'] / FPS:.2f} s, przerwa {max(mg):.2f} s)")
P_ = sorted(p for p, _ in pts); holes = [b - a for a, b in zip([0] + P_, P_ + [sec])]; print(f"puent {len(P_)}, najdłuższa dziura {max(holes):.1f} s (przed {P_[min(int(np.argmax(holes)), len(P_) - 1)]:.1f} s)")
if max(holes) > 3.0: err.append(f"{max(holes):.1f} s bez puenty (max 3,0)")
rate = len(sfx) / sec * 10; print(f"SFX {len(sfx)} = {rate:.1f}/10 s")
if rate > 3.7: err.append(f"B-41: SFX {rate:.1f}/10 s")
wo = lambda f: next(s["id"] for s in shots if s["s"] <= f < s["e"])
for a, b in zip(lines, lines[1:]):
    gap = (b["s"] - a["e"]) / FPS
    if gap > (1.85 if a["file"] == "vergiss" else 1.05): err.append(f"dziura {gap:.2f} s po linii {a['line']} ({wo(a['e'])})")
if err: print("BŁĘDY PLANU: " + "; ".join(err)); sys.exit(1)
beats = [{"k": "musik", "s": fr(m["s"]), "e": fr(m["e"]), "f": [round((m["s"] + i * BEAT) * FPS, 2) for i in range(int((m["e"] - m["s"]) / BEAT + .01) + 1)]} for m in mus]
TL = {"fps": FPS, "frames": TOTAL, "bpm": BPM, "audio": "stadt/e11/mix.wav", "chant": {"start": "so werde ich dich abstechen amk", "final": "sonst steche ich euch ab"}, "lines": lines, "shots": shots, "shouts": shouts, "sfx": sfx, "marken": marken, "counter": [], "beats": beats}
if not TEST: json.dump(TL, open(os.path.join(E, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if PLAN_ONLY: print("PLAN OK"); sys.exit()

# ───────── audio ─────────
from scipy.signal import butter, sosfilt, resample_poly
def ff(a, af, sr_out=SR):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af, "-ac", "1", "-ar", str(sr_out), "-f", "f32le", "-"], input=a.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def load(p):
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
    assert len(y) and np.abs(y).max() > 0.05, f"CISZA w {p}"; return y
filt = lambda y, kind, f, o=2: sosfilt(butter(o, f, kind, fs=SR, output="sos"), y).astype(np.float32)
def fades(a, i=0.004, o=0.012):
    a = a.copy(); n, m = int(i * SR), int(o * SR); a[:n] *= np.linspace(0, 1, n); a[-m:] *= np.linspace(1, 0, m); return a
def synth(name):  # efekty liczone tutaj
    rng = np.random.default_rng(1); n = int(SR * .5); u = np.arange(n) / SR; z = rng.standard_normal(n).astype(np.float32)
    if name == "KLICK": y = filt(z, "band", (1500, 7000)) * (np.exp(-u * 160) + (u > .07) * .8 * np.exp(-np.maximum(u - .07, 0) * 200)) + .4 * np.sin(2 * np.pi * 900 * u) * np.exp(-u * 90)
    else: raise ValueError(name)
    y = np.asarray(y, np.float32); return fades(y / np.abs(y).max() * .9, .002, .05)
FX = {}
for s in sfx:
    n = s["name"]
    if n not in FX: q = synth(n) if n.isupper() else load(os.path.join(SFXD, f"e11_{n}.mp3")); FX[n] = q / np.abs(q).max() * .9
RUF = {f: load(os.path.join(SFXD, f)) for s in shouts for f in s["files"]}; MUSD = {k: load(os.path.join(SFXD, f"e11_{k}.mp3")) for k in ("musik", "sarg")}; MUS = MUSD["musik"]; VOX = {c["key"]: load(os.path.join(PUB, vo[c["key"]]["file"])) for c in clips}
if TEST: print(f"TEST OK: efekty {sorted(FX)}, okrzyki {len(RUF)}, głosy {len(VOX)}, muzyka {len(MUS) / SR:.1f} s"); sys.exit()

import pyloudnorm as pyln, soundfile as sf
METER = pyln.Meter(SR, block_size=0.4)
def lufs(a):  # krótkie kawałki: dopełnij powtórzeniem
    k = int(np.ceil(SR * 1.2 / len(a))); return METER.integrated_loudness(np.tile(a, k) if k > 1 else a)
N = int(SR * sec); vbus, fxb = np.zeros(N, np.float32), np.zeros(N, np.float32)
def put(bus, a, at, g=0.0):
    i = max(0, int(at * SR)); s = a[: max(0, N - i)]; bus[i:i + len(s)] += s * db(g)
def dense(a): a = ff(a / np.abs(a).max() * .5, "acompressor=threshold=0.09:ratio=4:attack=2:release=60:makeup=2"); a = a / np.abs(a).max(); return np.tanh(a * 1.9) / np.tanh(1.9)
VOICE = "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3.5:attack=6:release=90:makeup=2"
VL = -14.6  # lektor
for c in clips:
    a = VOX[c["key"]]; a = ff(a[int(c["s0"] * SR):int(c["s1"] * SR)], VOICE); a *= db(VL + c["g"] - lufs(a)); put(vbus, fades(a), c["at"])
def shift(a, r): b = ff(a, f"asetrate={int(SR * r)},aresample={SR},atempo={1 / r:.5f}"); return np.pad(b, (0, max(0, len(a) - len(b))))[: len(a)]
SH = []
for s in shouts:
    L = int(3.2 * SR); y = np.zeros(L, np.float32); n = int(s["dur"] * SR)
    if s["typ"] != "chor":  # oryginał z mema: jeden czysty głos, lekka kompresja, zero kopii
        q = RUF[s["files"][0]]; q = fades(q / np.abs(q).max(), .002, .03); y[:len(q)] = q; y = ff(y * .7, "acompressor=threshold=0.2:ratio=2.5:attack=3:release=70:makeup=1.6")[:L]; y = np.pad(y, (0, L - len(y)))
    else:
        for i, f in enumerate(s["files"]):
            q = RUF[f] / np.abs(RUF[f]).max(); d = int((i * 7 % 5) * .004 * SR)
            if len(q) > n * 1.12: q = ff(q, f"atempo={min(1.6, len(q) / n / 1.05):.3f}")  # wspólna długość słowa
            q = fades(q[:L - d], .002, .03); y[d:d + len(q)] += q * (1 if i in (0, 2) else .6)
            if i < 4: q2 = shift(q, (.92, 1.07, .88, 1.12)[i]); e = d + int((.012 + .006 * i) * SR); y[e:e + len(q2)] += q2 * .35
        y = dense(y); dry = y.copy(); k = int(.12 * SR); y[k:] += filt(dry, "low", 3200)[: L - k] * .16
    lv = {"halt": 3.9, "orig": 2.6, "chor": 1.6}[s["typ"]] + s["g"]; SH.append(fades(y * db(VL + lv - lufs(y[:n])), .003, .2))
for s in sfx: put(fxb, FX[s["name"]], s["f"] / FPS, s["g"])
smooth = lambda m, d: np.convolve(m, np.ones(int(d * SR)) / int(d * SR), "same").astype(np.float32)
def env(iv, g, pre=.05, post=.08, sm=.07):  # 1 → g w podanych przedziałach (klatki)
    m = np.ones(N, np.float32)
    for a, b in iv: m[max(0, int((a / FPS - pre) * SR)):int((b / FPS + post) * SR)] = db(g)
    return smooth(m, sm)
SP = [(l["s"], l["e"]) for l in lines if l["art"] in ("lektor", "figur")]; RF = [(l["s"], l["e"]) for l in lines if l["art"] in ("okrzyk", "chor", "original")]
mb = np.zeros(N, np.float32); refs = {k: lufs(v[int(a * SR):int(b * SR)]) for k, v, a, b in (("musik", MUS, 14, 34), ("sarg", MUSD["sarg"], 1, 8))}
for m in mus: i = int(m["src"] * SR) - int(.004 * SR); a = MUSD[m["st"]][i:i + int((m["e"] - m["s"]) * SR)]; put(mb, fades(a, .003, .025), m["s"], VL - 3.5 + m["lv"] - refs[m["st"]])
sp = (1 - env(SP, -200)); sp = np.clip(sp, 0, 1); mid = filt(mb, "band", (900, 4200)); mb = (mb - .55 * mid * sp) * env(SP, -8.5) * env(RF, -5)  # pod lektorem: ciszej i z miejscem na 1–4 kHz
rng = np.random.default_rng(3); wind = filt(rng.standard_normal(N), "band", (150, 900)); wind *= db(-31) / np.sqrt(np.mean(wind ** 2)); w = np.ones(N, np.float32)
for a, b, g in stille: w[int(a * SR):int(b * SR)] = db(g)  # celowe pauzy
rest = mb + fxb * env(SP, -2) * env(RF, -4) + wind * smooth(w, .04)
fin = np.ones(N, np.float32); k = int(.03 * SR); fin[-k:] = np.linspace(1, 0, k)

def tp(a): return 20 * np.log10(np.abs(resample_poly(a, 4, 1)).max())
def lim(a, ceil=-2.5): return ff(a, f"aresample=192000,alimiter=limit={db(ceil):.4f}:attack=3:release=50:level=false,aresample={SR}")[:N]  # limiter z 4× nadpróbkowaniem
INT = lambda a: METER.integrated_loudness(np.stack([a, a], 1))  # B-46: plik jest stereo, więc +3 dB względem mono
seg = lambda a, s, e: a[int(s / FPS * SR):int(e / FPS * SR)]
extra = np.zeros(len(shouts))
for rund in range(5):  # limiter zjada okrzyki: podnieś dokładnie te, którym brakuje, i zmierz jeszcze raz
    sbus = np.zeros(N, np.float32)
    for s, y, x in zip(shouts, SH, extra): put(sbus, y, s["s"] / FPS, x)
    mix = (vbus + sbus + rest) * fin; g = -13.5 - INT(mix)
    for _ in range(5):
        out = lim(mix * db(g)); d = -13.5 - INT(out); g += d
        if abs(d) < .1: break
    vo_l = float(np.median([lufs(seg(out, l["s"], l["e"])) for l in lines if l["art"] == "lektor"])); sh_l = np.array([lufs(seg(out, s["s"], s["e"])) for s in shouts])
    need = np.array([vo_l + {"halt": 3.7, "orig": 1.5, "chor": .5}[s["typ"]] for s in shouts]); miss = np.maximum(0, need - sh_l)
    if miss.max() < .05: break
    extra += miss * 1.3
out = np.pad(out, (0, max(0, N - len(out)))); I, T = INT(out), tp(out); MP = os.path.join(E, "mix.wav")
sf.write(MP, np.stack([out, out], 1), SR, subtype="PCM_16")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", MP, "-af", "ebur128,silencedetect=n=-45dB:d=0.8", "-f", "null", "-"], capture_output=True, text=True).stderr
ff_i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); lra = float(re.findall(r"LRA:\s+([\d.]+) LU", r)[-1]); sil = re.findall(r"silence_start: ([\d.]+)", r)
rms = lambda a: 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9); still2 = stille[-1]; q2 = rms(out[int((still2[0] + .08) * SR):int(still2[1] * SR)])
hop_ = int(.05 * SR); leise = [rms(out[i:i + hop_]) < -38 for i in range(0, N - hop_, hop_)]; gaps, i = [], 0  # przerwy >0,3 s (wzór: 0), dozwolone tylko celowe (ruhe)
while i < len(leise):
    j = i
    while j < len(leise) and leise[j]: j += 1
    if (j - i) * .05 > .3 and not any(a - .15 <= i * .05 and j * .05 <= b + .15 for a, b, _ in stille): gaps.append((round(i * .05, 2), round(j * .05, 2)))
    i = max(j, i + 1)
print(f"I {I:.1f} LUFS (ffmpeg {ff_i}), TP {T:.1f} dBTP, LRA {lra}; lektor {vo_l:.1f}, okrzyki {[round(float(q), 1) for q in sh_l]}; cisza po Omie {q2:.0f} dB; muzyka/lektor {lufs(mb) - VL:.0f} dB")
if abs(I + 13.5) > .4 or abs(ff_i + 13.5) > .4: err.append(f"głośność {I:.1f} / ffmpeg {ff_i} (B-46)")
if T > -2: err.append(f"TP {T:.1f} > -2 (B-41)")
hl = min(q for q, s in zip(sh_l, shouts) if s["typ"] == "halt") - vo_l
if hl < 3.5: err.append(f"okrzyk tylko {hl:.1f} dB nad lektorem")
if lra > 5: err.append(f"LRA {lra}")
elif lra > 3.5: print(f"uwaga: LRA {lra}, wzór ma 2,8")
if gaps: err.append(f"przerwy w dźwięku {gaps[:5]}")
if sil: err.append(f"cisza >0,8 s od {sil[:4]}")
if q2 > -36: err.append(f"cisza po Omie za głośna: {q2:.0f} dB")
print("BŁĘDY: " + "; ".join(err) if err else f"OK {TOTAL} klatek"); sys.exit(bool(err))
