# E09 v3 „Der heißt doch Horst": okrzyk „Patrick!" = ORYGINALNY głos z mema (pat1..5.wav, decyzja użytkownika 25.12 i 26.12), naturalne tempo, żart co ≤3,2 s. Bez Hussa, bez klaksonu. v1: stadt_e09_build_v1.py
# W chmurze: bash tools/chmura.sh build e09.  Lokalnie: --plan (sam plan) albo --test (wczytanie plików i synteza efektów, bez miksu)
import json, os, re, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
PLAN_ONLY, TEST = "--plan" in sys.argv, "--test" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
PUB = os.path.join(ROOT, "public"); E = os.path.join(PUB, "stadt", "e09"); SFXD = os.path.join(HERE, "sfx")
SR, FPS, BPM = 48000, 60, 120; BEAT = 60 / BPM
fr = lambda t: int(round(t * FPS)); db = lambda g: 10 ** (g / 20)
norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())
vo = {x["key"]: x for x in json.load(open(os.path.join(E, "vo_v2.json"), encoding="utf-8"))}
TEMPO = 1.0  # v3: lektora nie przyspieszać

# ───────── plan: scenariusz w kolejności czasu ─────────
CHOR = ["Callum", "Harry", "Laura", "Matilda", "Charlie", "Lily"]
lines, shots, shouts, clips, mus, sfx, pts, stille, leise_ja, land, t = [], [], [], [], [], [], [], [], [], {}, 0.0
def shot(sid):
    assert all(q["id"] != sid for q in shots), sid
    shots.append({"id": sid, "line": len(lines) + 1, "s": fr(t), "e": 0})
def pause(d): global t; t += d
def say(key, a=0, b=None, cut={}, art="lektor", g=0.0):  # słowa a..b; cut = {nr słowa: ujęcie zaczynające się na tym słowie}
    global t
    x = vo[key]; k = TEMPO if art == "lektor" else 1.0; T, W = x["text"].split(), x["words"]; assert len(T) == len(W) and all(norm(p) == norm(q["w"]) for p, q in zip(T, W)), key
    b = len(T) if b is None else b; s0 = max(0, W[a]["s"] - .03); s1 = min(x["dur"], W[b - 1]["e"] + (.10 if b == len(T) else .05)); t0 = t
    ws = [{"t": T[i], "s": fr(t0 + (W[i]["s"] - s0) / k), "e": fr(t0 + (W[i]["e"] - s0) / k)} for i in range(a, b)]
    for i, sid in sorted(cut.items()): t = t0 + (W[i]["s"] - s0) / k - .05; shot(sid)
    clips.append({"key": key, "s0": s0, "s1": s1, "at": t0, "k": k, "art": art, "g": g})
    lines.append({"line": len(lines) + 1, "art": art, "file": x["file"], "s": fr(t0), "e": ws[-1]["e"], "words": ws}); t = t0 + (W[b - 1]["e"] - s0) / k
    return t0
PAT = {1: (.045, .64), 2: (.03, .69), 3: (.03, 1.24), 4: (.03, 1.0), 5: (.05, .66)}  # próbka: początek głosu, długość słowa (pomiar obwiedni)
def chant(who, wort, stimmen, g=0.0, echo=0, n=2, pat=(1, 2), schnitt=None):  # Patrick = oryginał z mema w naturalnym tempie; schnitt = słowo ucięte (kichnięcie)
    global t
    if wort == "Patrick!":
        q = pat[:n]; at = [sum(PAT[k][1] - .05 for k in q[:i]) for i in range(n)]; D = schnitt or at[-1] + PAT[q[-1]][1]; en = at[1:] + [D]
        shouts.append({"s": fr(t), "raus": fr(t), "e": fr(t + D), "slow": n, "who": who, "wort": wort, "n": len(stimmen), "g": g, "echo": echo, "files": [f"pat{k}.wav" for k in q], "pat": list(q), "at": at, "dur": D, "schnitt": bool(schnitt)})
        lines.append({"line": len(lines) + 1, "art": "okrzyk", "file": "okrzyk", "s": fr(t), "e": fr(t + D) - 1, "words": [{"t": wort, "s": fr(t + a), "e": fr(t + b) - 1} for a, b in zip(at, en)]})
        pts.append((t, wort + " " + who)); t += D; return
    pre = "ruf" if wort == "Patrick!" else "horst"
    shouts.append({"s": fr(t), "raus": fr(t), "e": fr(t + n * BEAT), "slow": n, "who": who, "wort": wort, "n": len(stimmen), "g": g, "echo": echo, "files": [f"e09_{pre}_{v}.wav" for v in stimmen]})
    lines.append({"line": len(lines) + 1, "art": "okrzyk", "file": "okrzyk", "s": fr(t), "e": fr(t + n * BEAT) - 1, "words": [{"t": wort, "s": fr(t + i * BEAT), "e": fr(t + (i + 1) * BEAT) - 1} for i in range(n)]})
    pts.append((t, wort + " " + who)); t += n * BEAT
def pt(name, d=0.0): pts.append((t + d, name))
def fx(name, g, d=0.0, foley=False): sfx.append({"name": name, "f": fr(max(0, t + d)), "g": g, "foley": foley})
# muzyka: własny utwór C (musik_c, 120 BPM). Pierwsza miara .067 s, takty co 2 s; mocne uderzenia po pauzie w pliku: 15,567 / 31,567 / 43,567
BAR = lambda n: .067 + 2 * n; HIT1, HIT2, SCHLUSS = 15.567, 31.567, 43.567
def on(src, lv=0.0, at=None): off(at); mus.append({"s": t if at is None else at, "e": None, "src": src, "lv": lv})
def off(at=None):
    if mus and mus[-1]["e"] is None: mus[-1]["e"] = t if at is None else at
def low():  # puenta: ten sam utwór gra dalej bardzo cicho (B-55: bez dziur w dźwięku)
    m = mus[-1]; on(m["src"] + t - m["s"], -12.0)
def landung(sid, g, d=0.0): fx("landung", g, d); land[sid] = fr(t + d)

def ruhe(d, tief=-19):  # celowa pauza: muzyka stoi, tło prawie milknie
    off(); stille.append((t + .03, t + d - .02, tief)); pause(d)
def ja_leise(d=.06):  # mały Patrick odpowiada po co drugim okrzyku, ledwo słyszalnie; NIE w napisach
    leise_ja.append({"s": fr(t + d), "e": fr(t + d + .3), "t": "Ja?"})

SUPPE = False  # False = 33 ujęcia i ok. 1,5 s krócej (mieści się w limicie 46 s z preflight B-04)
# B-26: „In dieser Stadt” od klatki 0 (łapa nad przepaścią już w kadrze); końcowe PATRICK! wpada w pętli tuż przed nim
shot("hookRuf"); fx("GROLLEN", -9); on(HIT1); say("l01"); pt("riesigen Hasen", -.3)
shot("hookHase"); chant("ganze Stadt", "Patrick!", CHOR, .4, 0, pat=(1, 2)); ruhe(.18); fx("SCHRITT", -3); pt("ciężki krok"); pause(.05); on(HIT1 + 4)
shot("gesicht"); say("name"); pt("Patrick hört nie", -.2)
shot("mayorRuft"); say("rief"); pause(.01); on(BAR(4)); chant("Bürgermeister 1", "Patrick!", ["mayor"], n=1, pat=(1,))
shot("niesen1"); ja_leise(.02); ruhe(.30); fx("niesen", -3); pause(.48); pt("Nieser 1"); pause(.16)
shot("mayorNeu"); on(BAR(6), -1.0); say("neuen"); pt("neuer Bürgermeister", -.1)
if SUPPE: shot("suppe"); say("l05"); pt("Suppe von der Decke", -.2)
shot("rufAmt"); say("rufamt"); pt("ein Amt", -.1)
shot("stempel"); on(BAR(8), 1.0); chant("Ruf-Amt, 200 Beamte", "Patrick!", ["amtDaniel", "amtEric", "amtAlice", "amtGeorge", "amtBrian"], 1.0, pat=(2, 1)); fx("STEMPEL", -4); pt("Stempel HAT NICHT GEHÖRT"); pause(.04)
shot("benOhr"); say("l06"); pt("wohnt im Ohr", -.2)
shot("warteschleife"); pause(.01); chant("Ben ins Ohr", "Patrick!", ["ben"], n=1, pat=(1,)); off(); ja_leise(.02); fx("WARTE", -8, .10); pt("Wartemusik", .12); pause(.18); say("warte"); pt("Warteschleife", -.1)
shot("omaNase"); on(BAR(9)); say("nase"); pt("Oma lacht nur", -.2)
shot("klippe"); landung("klippe", -9, .93); fx("schreck", -15, 1.2, True); say("l10", cut={6: "omaAngst"}); pt("Klippe", -.2)
shot("alleRufen"); say("l11")
shot("alleNah"); on(HIT2, 1.5); chant("Menschenpyramide + ganze Stadt", "Patrick!", CHOR + ["ben", "mayor"], 1.9, 3, pat=(1, 2)); pt("Pyramide kippt", -.2)
shot("ticket"); say("l12"); fx("STEMPEL", -8, -.12); pt("Strafzettel", -.2)
shot("ticketEssen"); pause(.02); say("ass"); fx("kauen", -8, -.10); pt("aß ihn", -.1); pause(.06)
shot("niesen2"); pause(.01); on(BAR(12)); chant("Bürgermeister 2", "Patrick!", ["Harry"], n=1, pat=(1,), schnitt=.52); ja_leise(.0); ruhe(.12); fx("niesen", -2, -.24); pause(.24); pt("Nieser 2"); pause(.07)
shot("mayorWeg"); on(BAR(14), -1.0); say("suchen"); pt("wieder kein Bürgermeister", -.1)
shot("zieht"); say("zog", cut={5: "plopp"}); fx("PLOPP", -4, .04); pt("Plopp", .05); pause(.33)
shot("benFluestert"); low(); pause(.06); say("fluester", art="figur", g=-3); pause(.12); say("l09"); pt("Nichts", -.1); pause(.10)
shot("omaLacht"); on(BAR(2), -2.0); say("klar"); lach = t; pt("Oma lacht immer"); pause(.02)
shot("omaSagt"); ruhe(.13); low(); say("oma", art="figur"); pt("Der heißt doch Horst", -.2)
shot("guenther"); ruhe(.44); fx("BOOM", -5); say("horst", art="figur", g=3.5); pt("Horst?", -.3)
shot("bremst"); on(BAR(5), 1.0); fx("BRAKE", -9); pt("Vollbremsung", .3); pause(.90)
shot("ja"); low(); say("ja", art="figur", g=2.5); pt("Ja?", -.6)
shot("seitWann"); low(); say("seitwann", art="figur")
shot("omaGefragt"); say("immer", art="figur"); pt("Schon immer", -1.25); pt("nie gefragt", -.2)
shot("aufsWort"); on(BAR(9)); say("horstwort"); pt("aufs Wort", -.1)
shot("werPatrick"); say("wer")
shot("ich"); ruhe(.18, -30); say("klein", cut={}, art="figur"); pt("Ich", -1.7); pt("seit dreißig Jahren Ja", -.2); pause(.06)
shot("hopEnde"); on(SCHLUSS - 2 * BEAT, 1.5); chant("alle, aus Gewohnheit", "Patrick!", CHOR + ["ben", "mayor"], 1.4, 0, pat=(2, 1)); fx("SCHRITT", -5); pt("PATRICK!"); pause(.05); off()
TOTAL = fr(t); sec = TOTAL / FPS
for a, b in zip(shots, shots[1:]): a["e"] = b["s"]
shots[-1]["e"] = TOTAL

# ───────── strażnicy planu ─────────
lens = np.array([(s["e"] - s["s"]) / FPS for s in shots]); nw = sum(len(l["words"]) for l in lines)
print(f"czas {sec:.2f} s, ujęć {len(shots)}, mediana {np.median(lens):.2f}, śr {lens.mean():.2f}, min {lens.min():.2f} max {lens.max():.2f}; słów/min {nw / sec * 60:.0f}")
print(" ".join(f"{s['id']}:{l:.2f}" for s, l in zip(shots, lens)))
IDS = "hookRuf hookHase gesicht mayorRuft niesen1 mayorNeu suppe rufAmt stempel benOhr warteschleife omaNase klippe omaAngst alleRufen alleNah ticket ticketEssen niesen2 mayorWeg zieht plopp benFluestert omaLacht omaSagt guenther bremst ja seitWann omaGefragt aufsWort werPatrick ich hopEnde".split()
assert [s["id"] for s in shots] == [q for q in IDS if SUPPE or q != "suppe"], "kolejność ujęć niezgodna z kontraktem"
pats = [s for s in shouts if s["wort"] == "Patrick!"]; top = next(s for s in pats if s["who"].startswith("Menschen"))  # kulminacja = piramida ludzi
for s in shouts: print(f"  okrzyk {s['s'] / FPS:5.2f} s  {s['slow']}× {s['wort']}  {s['who']} ({s['n']} gł., {s['g']:+.1f} dB)")
err = []
if not (42 <= sec <= 48 and 1.1 <= np.median(lens) <= 1.6 and lens.max() <= 3.1): err.append("tempo poza WZOR-GOOPIE")
if lens.min() < .9: err.append(f"B-54: ujęcie krótsze niż 0,9 s ({shots[int(lens.argmin())]['id']} {lens.min():.2f})")
if lens.mean() > 1.40: err.append(f"B-12: śr. ujęcie {lens.mean():.2f} > 1,40")
if lines[0]["s"] > 3 or shouts[0]["s"] - lines[0]["e"] > 6: err.append(f"hook: zdanie od {lines[0]['s'] / FPS:.2f} s (ma być 0), okrzyk {shouts[0]['s'] / FPS:.2f} s (najpóźniej 0,1 s po zdaniu)")
if sum(s["slow"] for s in pats) < 8: err.append("mniej niż 8 okrzyków Patrick")
if max(pats, key=lambda s: (s["n"], s["g"])) is not top: err.append("kulminacja nie jest największym okrzykiem")
P_ = sorted(p for p, _ in pts); holes = [b - a for a, b in zip([0] + P_, P_ + [sec])]; print(f"puent {len(P_)}, najdłuższa dziura {max(holes):.1f} s")
for q, n in sorted(pts): print(f"  puenta {q:5.2f}  {n}")
if max(holes) > 3.2: err.append(f"v3: {max(holes):.1f} s bez puenty (max 3,2)")
rate = len(sfx) / sec * 10; print(f"SFX {len(sfx)} = {rate:.1f}/10 s (w tym cichy foley {sum(s['foley'] for s in sfx)})")
if rate > 3.7: err.append(f"B-41: SFX {rate:.1f}/10 s")
WOLNO = {"hookRuf", "hookHase", "mayorRuft", "niesen1", "stempel", "warteschleife", "niesen2", "plopp", "benFluestert", "omaSagt", "guenther", "bremst", "ja", "ich"}  # puenty: obraz mówi sam
wo = lambda f: next(s["id"] for s in shots if s["s"] <= f < s["e"])
for a, b in zip(lines, lines[1:]):
    gap = (b["s"] - a["e"]) / FPS
    if gap > .2 and not {wo(a["e"]), wo(b["s"])} & WOLNO: err.append(f"dziura {gap:.2f} s po linii {a['line']} ({wo(a['e'])})")
for k, f in land.items():
    q = next(s for s in shots if s["id"] == k); u = (f - q["s"]) / (q["e"] - q["s"]); print(f"  lądowanie {k}: {f / FPS:.2f} s, u={u:.2f}")
    if abs(u - .70) > .03:  # haseSprung() w Leben9.tsx ląduje przy u = 0,70
         err.append(f"lądowanie {k} przy u={u:.2f}")
if err: print("BŁĘDY PLANU: " + "; ".join(err)); sys.exit(1)
beats = [{"k": "musik", "s": fr(m["s"]), "e": fr(m["e"]), "f": [round((m["s"] + i * BEAT) * FPS, 2) for i in range(int((m["e"] - m["s"]) / BEAT + .01) + 1)]} for m in mus]
TL = {"fps": FPS, "frames": TOTAL, "bpm": BPM, "audio": "stadt/e09/mix.wav", "chant": {"start": "patrick", "final": "patrick"}, "lines": lines, "shots": shots, "shouts": shouts, "sfx": sfx, "landungen": land, "leiseJa": leise_ja, "counter": [], "beats": beats}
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
def synth(name):  # wszystkie efekty liczone tutaj, zero cudzych próbek
    rng = np.random.default_rng(1); n = int(SR * 1.6); u = np.arange(n) / SR; z = rng.standard_normal(n).astype(np.float32); s = lambda f: np.sin(2 * np.pi * f * u)
    def stein(d, f): v = np.maximum(u - d, 0); return (u > d) * np.sin(2 * np.pi * f * v * (1 - .25 * v)) * np.exp(-v * 42)
    if name == "BRAKE": ph = 2 * np.pi * np.cumsum(520 - 260 * np.clip(u / .9, 0, 1) + 26 * s(23)) / SR; y = filt(z, "band", (180, 1700)) * 1.6 * (.7 + .3 * s(19)) * np.clip(u / .03, 0, 1) * np.clip((1.05 - u) / .35, 0, 1) + .25 * np.sin(ph) * np.exp(-u * 3)  # łapy orzą ziemię
    elif name == "GROLLEN":  # pomruk ziemi od klatki 0 + osuwające się kamienie
        y = (filt(z, "low", 90, 4) * 6 + .5 * s(43) * (.7 + .3 * s(7)) + filt(z, "band", (120, 420)) * .5) * np.clip(u / .01, 0, 1) * np.clip((1.3 - u) / .9, 0, 1)
        for d in np.sort(rng.uniform(.0, 1.1, 16)): y = y + stein(d, rng.uniform(380, 1700)) * rng.uniform(.25, .7)
    elif name == "SCHRITT": y = np.sin(2 * np.pi * np.cumsum(105 * np.exp(-u * 10) + 38) / SR) * np.exp(-u * 4.5) * 1.5 + filt(z, "low", 900) * np.exp(-u * 13) * 1.6 + filt(z, "band", (900, 3800)) * np.exp(-np.maximum(u - .1, 0) * 14) * (u > .1) * .3
    elif name == "BOOM": y = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(150 * np.exp(-u * 7) + 46) / SR) * np.exp(-u * 3.2)) + filt(z, "low", 2500) * np.exp(-u * 30) * .8
    elif name == "STEMPEL": y = np.sin(2 * np.pi * np.cumsum(190 * np.exp(-u * 30) + 90) / SR) * np.exp(-u * 24) + filt(z, "band", (700, 5000)) * np.exp(-u * 55) * 1.6
    elif name == "CLONK": y = sum((u > d) * g * sum(a * np.sin(2 * np.pi * f * np.maximum(u - d, 0)) for a, f in ((1, 640), (.7, 1130), (.5, 1890), (.3, 2750))) * np.exp(-np.maximum(u - d, 0) * 13) for d, g in ((0, 1), (.17, .55), (.28, .3)))
    elif name == "WARTE":  # własna banalna melodyjka oczekiwania, stłumiona jak w słuchawce telefonu
        n = int(SR * 1.75); u = np.arange(n) / SR; y = np.zeros(n)
        for i, m in enumerate((72, 76, 79, 77, 74, 77, 76, 72, 74, 71, 72, 72)): d = i * .14; v = np.maximum(u - d, 0); f0 = 440 * 2 ** ((m - 69) / 12); y += (u > d) * np.exp(-v * 9) * (np.sin(2 * np.pi * f0 * v) + .4 * np.sin(6 * np.pi * f0 * v)) + (.5 * (u > d) * np.exp(-v * 14) * np.sin(2 * np.pi * f0 / 4 * v) if i % 2 == 0 else 0)
        y = np.tanh(filt(y.astype(np.float32), "band", (450, 2600), 3) * 1.8)
    elif name == "PLOPP": y = np.sin(2 * np.pi * np.cumsum(260 + 900 * np.clip(u / .07, 0, 1) ** 2) / SR) * np.exp(-u * 26) + (u > .3) * (np.sin(2 * np.pi * np.cumsum(110 * np.exp(-np.maximum(u - .3, 0) * 12) + 45) / SR) + filt(z, "low", 1500) * .8) * np.exp(-np.maximum(u - .3, 0) * 13)  # dom wyskakuje i ląduje 0,3 s później
    else: raise ValueError(name)
    y = np.asarray(y, np.float32); return fades(y / np.abs(y).max() * .9, .002, .05)
FX = {}
for s in sfx:
    n = s["name"]
    if n not in FX: q = synth(n) if n.isupper() else load(os.path.join(SFXD, f"e09_{n}.mp3")); FX[n] = q / np.abs(q).max() * .9
FX["kauen"] = fades(FX["kauen"][int(.36 * SR):int(1.02 * SR)], .01, .05); LACH = load(os.path.join(SFXD, "e09_omalacht.mp3"))
RUF = {f: load(os.path.join(SFXD, f)) for s in shouts for f in s["files"]}; MUS = load(os.path.join(SFXD, "e09_musik.mp3")); LEISE = load(os.path.join(PUB, vo["jaleise"]["file"])); VOX = {c["key"]: load(os.path.join(PUB, vo[c["key"]]["file"])) for c in clips}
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
    a = VOX[c["key"]]; a = ff(a[int(c["s0"] * SR):int(c["s1"] * SR)], VOICE + (f",atempo={c['k']}" if c["k"] != 1 else "")); a *= db(VL + c["g"] - lufs(a)); put(vbus, fades(a), c["at"])
a = LACH[: int(1.75 * SR)]; put(vbus, fades(a * db(VL - 5 - lufs(a)), .01, .3), lach - .55)  # Oma chichocze pod końcem zdania, urywa się przed swoją kwestią
for q in leise_ja: put(vbus, fades(LEISE * db(VL - 13 - lufs(LEISE))), q["s"] / FPS - .04)  # ledwo słyszalne „Ja?”
# okrzyki: ten sam rytm, rosnąca liczba głosów; chór = głosy przesunięte o kilka ms + kopie ±, echo doliny tylko z własnych nagrań
def shift(a, r): b = ff(a, f"asetrate={int(SR * r)},aresample={SR},atempo={1 / r:.5f}"); return np.pad(b, (0, max(0, len(a) - len(b))))[: len(a)]
SH = []
for s in shouts:
    L = int(2.4 * SR); y = np.zeros(L, np.float32); orig = s["wort"] == "Patrick!"
    if orig:
        for k, a in zip(s["pat"], s["at"]):
            q = RUF[f"pat{k}.wav"][int(PAT[k][0] * SR):]; q = q[: int((s["dur"] if s["schnitt"] else PAT[k][1] + .08) * SR)]; q = fades(q / np.abs(q).max(), .002, .04); d = int(a * SR); y[d:d + len(q)] += q
            if s["echo"] >= 3:  # kopie tylko przy piramidzie; wszędzie indziej czysty oryginał (B-47: kopie rozmazywały słowo)
                for j, ra in enumerate((.94, 1.06)): q2 = shift(q, ra); e = d + int((.018 + .013 * j) * SR); y[e:e + len(q2)] += q2 * .16
        y = ff(y / np.abs(y).max() * .7, "acompressor=threshold=0.2:ratio=2.5:attack=3:release=70:makeup=1.6")[:L]; y = np.pad(y, (0, L - len(y))) / np.abs(y).max()
    for i, f in enumerate([] if orig else s["files"]):
        h = s["wort"] == "Horst!"; q = RUF[f] / np.abs(RUF[f]).max(); d = int((i * 7 % 5) * (.002 if h else .004) * SR)
        if s["slow"] == 1: q = fades(q[: int(BEAT * SR)], .001, .03)
        y[d:d + len(q)] += q * (.45 if h and i else 1)  # przy równych głosach „Horst” był niezrozumiały (pomiar 26.12)
        if s["n"] >= 5 and s["wort"] != "Horst!" and i < 4: q2 = shift(q, (.92, 1.07, .88, 1.12)[i]); d = int((.012 + .006 * i) * SR); y[d:d + len(q2)] += q2 * .45
    y = y if orig else dense(y); dry = y.copy()
    for d, g in ((.13, .22), (.27, .14), (.42, .09))[: s["echo"]]: n = int(d * SR); y[n:] += filt(dry, "low", 3200)[: L - n] * g
    SH.append(fades(y * db(VL + 3.9 + s["g"] - lufs(y[: int((s["dur"] if orig else s["slow"] * BEAT) * SR)])), .003, .2))
for s in sfx: put(fxb, FX[s["name"]], s["f"] / FPS, s["g"])
smooth = lambda m, d: np.convolve(m, np.ones(int(d * SR)) / int(d * SR), "same").astype(np.float32)
def env(iv, g, pre=.05, post=.08, sm=.07):  # 1 → g w podanych przedziałach (klatki)
    m = np.ones(N, np.float32)
    for a, b in iv: m[max(0, int((a / FPS - pre) * SR)):int((b / FPS + post) * SR)] = db(g)
    return smooth(m, sm)
SP = [(l["s"], l["e"]) for l in lines if l["art"] != "okrzyk"]; RF = [(l["s"], l["e"]) for l in lines if l["art"] == "okrzyk"]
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
    k = shouts.index(top); need = np.array([vo_l + 3.7] * len(shouts)); need[k] = max(need[k], sh_l[0] + 1.2); miss = np.maximum(0, need - sh_l)
    if miss.max() < .05: break
    extra += miss * 1.3
out = np.pad(out, (0, max(0, N - len(out)))); I, T = INT(out), tp(out); MP = os.path.join(E, "mix.wav")
sf.write(MP, np.stack([out, out], 1), SR, subtype="PCM_16")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", MP, "-af", "ebur128,silencedetect=n=-45dB:d=0.8", "-f", "null", "-"], capture_output=True, text=True).stderr
ff_i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); lra = float(re.findall(r"LRA:\s+([\d.]+) LU", r)[-1]); sil = re.findall(r"silence_start: ([\d.]+)", r)
rms = lambda a: 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9); still2 = stille[-2]; q2 = rms(out[int((still2[0] + .08) * SR):int(still2[1] * SR)])
hop_ = int(.05 * SR); leise = [rms(out[i:i + hop_]) < -38 for i in range(0, N - hop_, hop_)]; gaps, i = [], 0  # przerwy >0,3 s (wzór: 0), dozwolone tylko celowe (ruhe)
while i < len(leise):
    j = i
    while j < len(leise) and leise[j]: j += 1
    if (j - i) * .05 > .3 and not any(a - .15 <= i * .05 and j * .05 <= b + .15 for a, b, _ in stille): gaps.append((round(i * .05, 2), round(j * .05, 2)))
    i = max(j, i + 1)
print(f"I {I:.1f} LUFS (ffmpeg {ff_i}), TP {T:.1f} dBTP, LRA {lra}; lektor {vo_l:.1f}, okrzyki {[round(float(q), 1) for q in sh_l]}; cisza przed „Horst?” {q2:.0f} dB; muzyka/lektor {lufs(mb) - VL:.0f} dB")
if abs(I + 13.5) > .4 or abs(ff_i + 13.5) > .4: err.append(f"głośność {I:.1f} / ffmpeg {ff_i} (B-46)")
if T > -2: err.append(f"TP {T:.1f} > -2 (B-41)")
if sh_l.min() - vo_l < 3.5: err.append(f"okrzyk tylko {sh_l.min() - vo_l:.1f} dB nad lektorem")
if sh_l[k] < sh_l[0] + 1: err.append(f"kulminacja tylko {sh_l[k] - sh_l[0]:.1f} dB nad hookiem")
if lra > 5: err.append(f"LRA {lra}")
elif lra > 3.5: print(f"uwaga: LRA {lra}, wzór ma 2,8")
if gaps: err.append(f"przerwy w dźwięku {gaps[:5]}")
if sil: err.append(f"cisza >0,8 s od {sil[:4]}")
if q2 > -36: err.append(f"przed „Horst?” za głośno: {q2:.0f} dB")
print("BŁĘDY: " + "; ".join(err) if err else f"OK {TOTAL} klatek"); sys.exit(bool(err))
