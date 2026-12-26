# E10 „HALT STOPP!”: okrzyk = ORYGINALNY głos z mema (e10_haltA/C, reicht, bleibt; decyzja użytkownika 26.12), liczby = chór miasta, kierowca z E08 wszystko przekręca. Bez Hussa.
# W chmurze: bash tools/chmura.sh build e10.  Lokalnie: --plan (sam plan) albo --test (wczytanie plików, bez miksu)
import json, os, re, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
PLAN_ONLY, TEST = "--plan" in sys.argv, "--test" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
PUB = os.path.join(ROOT, "public"); E = os.path.join(PUB, "stadt", "e10"); SFXD = os.path.join(HERE, "sfx")
SR, FPS, BPM = 48000, 60, 128; BEAT = 60 / BPM
fr = lambda t: int(round(t * FPS)); db = lambda g: 10 ** (g / 20)
norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())
vo = {x["key"]: x for x in json.load(open(os.path.join(E, "vo.json"), encoding="utf-8"))}

# ───────── plan: scenariusz w kolejności czasu ─────────
CHOR = ["Callum", "Harry", "Laura", "Matilda", "Charlie", "Lily"]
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
HALT = {"haltA": (1.11, .60), "haltC": (1.14, .56)}  # długość, początek „Stopp” (pomiar obwiedni)
def halt(q, who, g=0.0):
    global t
    D, st = HALT[q]; off(); mark(f"halt{sum(s['typ'] == 'halt' for s in shouts) + 1}")
    shouts.append({"typ": "halt", "s": fr(t), "e": fr(t + D), "who": who, "g": g, "files": [f"e10_{q}.wav"], "dur": D})
    lines.append({"line": len(lines) + 1, "art": "okrzyk", "file": "okrzyk", "s": fr(t), "e": fr(t + D) - 1, "words": [{"t": "HALT!", "s": fr(t), "e": fr(t + st) - 1}, {"t": "STOPP!", "s": fr(t + st), "e": fr(t + D) - 1}]})
    pts.append((t, "HALT! STOPP! " + who)); t += D
def orig(q, D, woerter):  # dalsze słowa z tego samego nagrania; woerter = [(tekst, początek)]
    global t
    shouts.append({"typ": "orig", "s": fr(t), "e": fr(t + D), "who": "Vogel", "g": 0, "files": [f"e10_{q}.wav"], "dur": D})
    en = [b for _, b in woerter[1:]] + [D]; lines.append({"line": len(lines) + 1, "art": "original", "file": "original", "s": fr(t), "e": fr(t + D) - 1, "words": [{"t": w, "s": fr(t + a), "e": fr(t + e) - 1} for (w, a), e in zip(woerter, en)]})
NEU = {"zehn": .56, "neun": .56, "acht": .36, "sieben": .60, "sechs": .36, "fuenf": .46, "vier": .46, "drei": .46, "zwei": .46, "eins": .52, "null": .50, "neu": 1.15}
def zahl(z, text, ab=0.0):  # całe miasto; ab = o ile wcześniej wolno zacząć następnej kwestii
    global t
    D = NEU[z]; W = text.split(); shouts.append({"typ": "chor", "s": fr(t), "e": fr(t + D), "who": text, "g": 0, "files": [f"e10_{z}_{v}.wav" for v in CHOR], "dur": D})
    lines.append({"line": len(lines) + 1, "art": "chor", "file": "chor", "s": fr(t), "e": fr(t + D) - 1, "words": [{"t": w, "s": fr(t + D * i / len(W)), "e": fr(t + D * (i + 1) / len(W)) - 1} for i, w in enumerate(W)]}); t += D - ab
def pt(name, d=0.0): pts.append((t + d, name))
def fx(name, g, d=0.0, foley=False): sfx.append({"name": name, "f": fr(max(0, t + d)), "g": g, "foley": foley})
BAR = lambda n: .03 + 1.875 * n  # muzyka 128 BPM, pierwsza miara .03 s
def on(src, lv=0.0, at=None): off(at); mus.append({"s": t if at is None else at, "e": None, "src": src, "lv": lv})
def off(at=None):
    if mus and mus[-1]["e"] is None: mus[-1]["e"] = t if at is None else at
def ruhe(d, tief=-19): off(); stille.append((t + .03, t + d - .02, tief)); pause(d)
def paar(z, text, key, fxn, g, hold, sid2=None, was=""):  # liczba → kierowca → skutek
    shot(z); zahl(z, text, .04); say("f_" + key, art="figur", g=1.0); pt(vo["f_" + key]["text"], -.35)
    if sid2: shot(sid2)
    mark(fxn); fx(fxn, g, -.02); pt(was or fxn, .12); pause(hold)

shot("hookPlatz"); on(BAR(0)); say("stadt", cut={6: "hookKal"}); pt("sechzehn Jahre 2010", -.6)
shot("halt1"); halt("haltC", "Hausmeister"); ruhe(.22)
shot("haus"); on(BAR(2)); say("haus"); pt("stoppt jeden Countdown", -.5)
shot("zwoelf"); say("zwoelf", cut={5: "oma99"}); pt("schon wieder zwölf", -1.5); pt("Oma 99", -.2)
shot("abends"); say("abends")
shot("bus"); say("oma", art="figur"); pt("der Busfahrer", -.3)
shot("nix"); on(BAR(6)); say("nix"); pt("hört nix", -.1); pause(.06)
on(BAR(7), 1.0)
paar("zehn", "Zehn!", "zaehne", "zaehne", -6, .92, "zaehneFall", "Zähne regnen")
paar("neun", "Neun!", "scheune", "scheune", -5, .92, "scheuneFall", "Scheune fällt")
shot("acht"); zahl("acht", "Acht!", .02); say("f_nacht", art="figur", g=1.0); pt("Nacht?", -.3); pause(.09); fx("nacht", -5, -.05); off(); mark("nacht", -.03)
shot("dunkel"); pt("nur noch Augen", .1); pause(.34); fx("KLICK", -8, -.06); halt("haltA", "Hausmeister im Dunkeln")
shot("danke"); pause(.02); say("f_danke", 0, 1, art="figur"); pause(.05); say("f_danke", 1, 2, art="figur"); pt("Danke, gleichfalls", -.3); pause(.05)
on(BAR(13), 1.0)
paar("sieben", "Sieben!", "schieben", "schieben", -7, .36, None, "Rathaus wird geschoben")
paar("sechs", "Sechs!", "keks", "keks", -7, .62, None, "Riesenkeks")
paar("fuenf", "Fünf!", "struempfe", "struempfe", -7, .52, None, "Sockenregen")
paar("vier", "Vier!", "stier", "stier", -6, .34, "stierSprung", "Stier")
halt("haltC", "Stier bleibt in der Luft"); ruhe(.10)
shot("klar"); on(BAR(18)); pt("Stier hängt noch in der Luft", .5); say("klar", cut={4: "uns"}); pt("uns hört er auch nicht", -.2); pause(.04)
on(BAR(19), 1.0)
paar("drei", "Drei!", "ei", "ei", -4, .58, None, "Ei auf dem Kopf")
paar("zwei", "Zwei!", "hai", "hai", -5, .58, None, "Hai im Brunnen")
paar("eins", "Eins!", "eis", "eis", -5, .50, None, "Hausmeister friert ein")
shot("neujahr"); on(BAR(20), 1.5); zahl("null", "Null!"); mark("null"); fx("feuer", -7, -.05); pause(.05); zahl("neu", "Frohes neues Jahr!"); pt("Frohes neues Jahr", -.6)
shot("hundert"); fx("jubel", -13, 0, True); say("hundert"); pt("Oma ist hundert", -.1); pause(.08)
shot("vogel"); say("vogel"); mark("vogel", -1.0); fx("vogel", -5, -1.25); pt("der Vogel", -.4)
shot("vogelNah"); ruhe(.46, -26); halt("haltA", "der Vogel selbst", .6)
shot("reicht"); orig("reicht", .99, [("Jetzt", .0), ("reicht", .30), ("es!", .62)]); pt("er auch noch", .1); pause(.99)
shot("bleibt"); mark("zurueck"); orig("bleibt", 2.77, [("Das", .0), ("bleibt", .36), ("alles", .85), ("so,", 1.19), ("wie", 1.50), ("es", 1.64), ("hier", 1.78), ("ist!", 2.10)]); pt("Kalender läuft zurück", .5); pause(1.42)
shot("wieEsIst"); pt("wieder alt", .4); pause(1.35)
shot("wieder"); on(BAR(21), -1.0); say("wieder"); pt("wieder 2010", -.3)
shot("loop"); pause(.02); off(); say("f_zaehne2", art="figur", g=1.0); pt("Zähne?", -.3); pause(.27)
TOTAL = fr(t); sec = TOTAL / FPS
for a, b in zip(shots, shots[1:]): a["e"] = b["s"]
shots[-1]["e"] = TOTAL

# ───────── strażnicy planu ─────────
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
if len(pats) != 4: err.append("mają być 4 okrzyki HALT STOPP")
P_ = sorted(p for p, _ in pts); holes = [b - a for a, b in zip([0] + P_, P_ + [sec])]; print(f"puent {len(P_)}, najdłuższa dziura {max(holes):.1f} s (przed {P_[min(int(np.argmax(holes)), len(P_) - 1)]:.1f} s)")
if max(holes) > 3.0: err.append(f"{max(holes):.1f} s bez puenty (max 3,0)")
rate = len(sfx) / sec * 10; print(f"SFX {len(sfx)} = {rate:.1f}/10 s")
if rate > 3.7: err.append(f"B-41: SFX {rate:.1f}/10 s")
wo = lambda f: next(s["id"] for s in shots if s["s"] <= f < s["e"])
for a, b in zip(lines, lines[1:]):
    gap = (b["s"] - a["e"]) / FPS
    if gap > 1.05: err.append(f"dziura {gap:.2f} s po linii {a['line']} ({wo(a['e'])})")
if err: print("BŁĘDY PLANU: " + "; ".join(err)); sys.exit(1)
beats = [{"k": "musik", "s": fr(m["s"]), "e": fr(m["e"]), "f": [round((m["s"] + i * BEAT) * FPS, 2) for i in range(int((m["e"] - m["s"]) / BEAT + .01) + 1)]} for m in mus]
TL = {"fps": FPS, "frames": TOTAL, "bpm": BPM, "audio": "stadt/e10/mix.wav", "chant": {"start": "halt stopp", "final": "halt stopp"}, "lines": lines, "shots": shots, "shouts": shouts, "sfx": sfx, "marken": marken, "counter": [], "beats": beats}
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
    if n not in FX: q = synth(n) if n.isupper() else load(os.path.join(SFXD, f"e10_{n}.mp3")); FX[n] = q / np.abs(q).max() * .9
RUF = {f: load(os.path.join(SFXD, f)) for s in shouts for f in s["files"]}; MUS = load(os.path.join(SFXD, "e10_musik.mp3")); VOX = {c["key"]: load(os.path.join(PUB, vo[c["key"]]["file"])) for c in clips}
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
mb = np.zeros(N, np.float32); ref = lufs(MUS[int(2 * SR):int(12 * SR)])
for m in mus: i = int(m["src"] * SR) - int(.004 * SR); a = MUS[i:i + int((m["e"] - m["s"]) * SR)]; put(mb, fades(a, .003, .025), m["s"], VL - 3.5 + m["lv"] - ref)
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
print(f"I {I:.1f} LUFS (ffmpeg {ff_i}), TP {T:.1f} dBTP, LRA {lra}; lektor {vo_l:.1f}, okrzyki {[round(float(q), 1) for q in sh_l]}; cisza przed Vogel {q2:.0f} dB; muzyka/lektor {lufs(mb) - VL:.0f} dB")
if abs(I + 13.5) > .4 or abs(ff_i + 13.5) > .4: err.append(f"głośność {I:.1f} / ffmpeg {ff_i} (B-46)")
if T > -2: err.append(f"TP {T:.1f} > -2 (B-41)")
hl = min(q for q, s in zip(sh_l, shouts) if s["typ"] == "halt") - vo_l
if hl < 3.5: err.append(f"okrzyk tylko {hl:.1f} dB nad lektorem")
if lra > 5: err.append(f"LRA {lra}")
elif lra > 3.5: print(f"uwaga: LRA {lra}, wzór ma 2,8")
if gaps: err.append(f"przerwy w dźwięku {gaps[:5]}")
if sil: err.append(f"cisza >0,8 s od {sil[:4]}")
if q2 > -36: err.append(f"przed Vogel za głośno: {q2:.0f} dB")
print("BŁĘDY: " + "; ".join(err) if err else f"OK {TOTAL} klatek"); sys.exit(bool(err))
