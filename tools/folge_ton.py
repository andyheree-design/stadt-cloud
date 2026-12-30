#!/usr/bin/env python3
"""Głos i miks dla silnika Folge (jeden skrypt zamiast gen/prep/plan/build na odcinek).
  python -X utf8 tools/folge_ton.py stimme <ep>   jedno nagranie całego tekstu (ElevenLabs, PŁATNE znaki; istniejącego nie nagrywa drugi raz) → vo/*.wav + vo.json
  python -X utf8 tools/folge_ton.py mix <ep>      lektor + własna muzyka + efekty → mix.wav; sprawdza głośność, szczyt, ciszę
Efekty: w ujęciu "ton": ["plopp", "ding@0.5"] (@ = część ujęcia). Potem zawsze tools/folge.py plan <ep> (prawdziwe czasy)."""
import base64, json, os, pathlib, re, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent; SR = 48000; FPS = 60; TEMPO = 1.37; TON = 1.3; LUECKE = .13; ZIEL = -13.5
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/builder")]
db = lambda g: 10 ** (g / 20); nm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())
ROH = lambda ep: pathlib.Path.home() / f"JARVIS-STUDIO/output/stadt/{ep}/roh"
def ff(a, af): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], input=a.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).copy()
def lade(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rand(y, i=.004, o=.02): y = y.copy(); n, m = int(i * SR), int(o * SR); y[:n] *= np.linspace(0, 1, n); y[-m:] *= np.linspace(1, 0, m); return y
def quelle(f): return pathlib.Path.home() / "tiktok-ref/zitate" / (f[5:] + ".wav") if f.startswith("orig:") else ROOT / "public" / f
GLEICH = {("bart", "bad")}   # brzmią tak samo, automat myli zapis (E14)
def zahl(w):
    """Scribe pisze „23:50” albo „14”; porównujemy tylko słowa, które da się porównać"""
    return bool(re.search(r"\d", w))
def nagraj(ep, T):
    R = ROH(ep); R.mkdir(parents=True, exist_ok=True); p, g = R / "solon_1.mp3", R / "solon_1.mp3.scribe.json"
    q = R / "solon_1.txt"; txt = "\n".join(T)   # B-122: nagranie należy do jednego tekstu
    assert not (p.exists() and q.exists()) or q.read_text(encoding="utf-8") == txt, f"B-122: {p} to nagranie INNEGO tekstu, odłóż folder {R} i nagraj od nowa"
    if not p.exists(): q.write_text(txt, encoding="utf-8")
    if not (p.exists() and g.exists()):
        from elevenlabs.client import ElevenLabs
        cl = ElevenLabs(api_key=(pathlib.Path.home() / "JARVIS-STUDIO/.secrets" / os.environ.get("ELEVEN_KLUCZ", "Elevenlabs.key.txt")).read_text().strip(), timeout=180)
        if not p.exists(): p.write_bytes(base64.b64decode(cl.text_to_speech.convert_with_timestamps(voice_id="pNInz6obpgDQGcFmaJgB", text="\n".join(T), model_id="eleven_v3", output_format="mp3_44100_128", voice_settings={"stability": .5, "similarity_boost": .8, "style": .5, "use_speaker_boost": True}).audio_base_64))
        r = cl.speech_to_text.convert(file=open(p, "rb"), model_id="scribe_v2", language_code="deu", timestamps_granularity="word"); g.write_text(json.dumps([dict(w=w.text, s=w.start, e=w.end) for w in r.words if w.type == "word"]), encoding="utf-8")
    return lade(p), json.loads(g.read_text(encoding="utf-8"))
def stimme(ep):
    import soundfile as sf
    D = json.loads((ROOT / f"folgen/{ep}.json").read_text(encoding="utf-8"))["ujecia"]; D = [u for u in D if not u.get("orig")]; y, W = nagraj(ep, [u.get("mowa", u["text"]) for u in D]); V = ROOT / f"public/stadt/{ep}/vo"; V.mkdir(parents=True, exist_ok=True); [f.unlink() for f in V.glob("*.wav")]; j, out = 0, []
    for u in D:
        # „mowa” = zapis dla lektora (np. „dreiundzwanzig Uhr fünfzig”), „text” = napis; słowa napisu rozkładają się wtedy proporcjonalnie
        T = u["text"].split(); S = u.get("mowa", u["text"]).split(); ws = W[j:j + len(S)]; j += len(S)
        assert len(ws) == len(S) and all(nm(a) == nm(b["w"]) or (nm(a), nm(b["w"])) in GLEICH or zahl(a) or zahl(b["w"]) for a, b in zip(S, ws)), (u["id"], S, [w["w"] for w in ws])
        g = LUECKE * TEMPO; grp = [[ws[0]]]
        for w in ws[1:]: (grp.append([w]) if w["s"] - grp[-1][-1]["e"] > g + .08 else grp[-1].append(w))
        teile, Z, t = [], [], 0
        for n, G in enumerate(grp):
            a = max(0, G[0]["s"] - .05); b = min(len(y) / SR, G[-1]["e"] + (.1 if n == len(grp) - 1 else max(.05, g - .05))); q = rand(y[int(a * SR):int(b * SR)], .008, .025); teile.append(q); Z += [(w["s"] - a + t, w["e"] - a + t) for w in G]; t += len(q) / SR
        z = np.concatenate(teile); z = np.interp(np.arange(0, len(z), TON), np.arange(len(z)), z).astype(np.float32); z = ff(z, f"atempo={TEMPO / TON}"); Z = [(a / TEMPO, b / TEMPO) for a, b in Z]
        k = 240; e = np.array([np.sqrt(np.mean(z[i:i + k] ** 2)) for i in range(0, len(z) - k + 1, k)]); on = np.where(e > e.max() * .02)[0]; a, b = max(0, on[0] - 3) * k, min(len(z), (on[-1] + 9) * k); z = rand(z[a:b]); Z = [(max(0, p - a / SR), min(len(z) / SR, q - a / SR)) for p, q in Z]
        if len(T) != len(S): L = [len(w) + 1 for w in T]; c = np.cumsum([0] + L) / sum(L) * (Z[-1][1] - Z[0][0]) + Z[0][0]; Z = list(zip(c[:-1], c[1:]))
        sf.write(V / f"{u['id']}.wav", z, SR); out.append(dict(key=u["id"], who="A", text=u["text"], file=f"stadt/{ep}/vo/{u['id']}.wav", dur=round(len(z) / SR, 3), words=[dict(w=nm(w), s=round(float(p), 3), e=round(float(q), 3)) for w, (p, q) in zip(T, Z)]))
    assert j == len(W), f"w nagraniu {len(W)} słów, w tekście {j}"; (V.parent / "vo.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"); print(f"głos: {len(out)} zdań, {sum(x['dur'] for x in out):.1f} s")
def synth(n):
    import musik08; filt = musik08.filt; r = np.random.default_rng(4); u = np.arange(int(SR * .7)) / SR; z = r.standard_normal(len(u)).astype(np.float32); s = np.sin; w = 2 * np.pi
    y = {"krach": lambda: s(w * (45 * u + 6 * (1 - np.exp(-u * 18)))) * np.exp(-u * 7) + .8 * filt(z, "band", (250, 2600)) * np.exp(-u * 22), "wusch": lambda: filt(z, "band", (400, 3000)) * np.clip(u / .3, 0, 1) ** 2 * (u < .33), "plopp": lambda: s(w * (320 * u + 900 * u * u)) * np.exp(-u * 26),
         "ding": lambda: sum(a * s(w * f * u) * np.exp(-u * k) for f, a, k in ((2330, 1, 9), (3710, .6, 13), (5890, .35, 20))), "kasse": lambda: sum(s(w * f * np.maximum(u - a, 0)) * (u > a) * np.exp(-np.maximum(u - a, 0) * 12) for a, f in ((0, 1760), (.09, 2637))) + .5 * filt(z, "high", 4000) * np.exp(-u * 40),
         "bumm": lambda: s(w * (38 * u + 5 * (1 - np.exp(-u * 14)))) * np.exp(-u * 5), "tick": lambda: sum((u > a) * s(w * f * np.maximum(u - a, 0)) * np.exp(-np.maximum(u - a, 0) * 140) for a, f in ((0, 2100), (.33, 1700)))}
    if n not in y: raise SystemExit(f"nieznany efekt {n}; są: {', '.join(y)}")
    a = np.asarray(y[n](), np.float32); return rand(a / np.abs(a).max() * .9, .001, .05)
def mix(ep):
    import musik08, pyloudnorm as pyln, soundfile as sf; from scipy.signal import resample_poly
    P = ROOT / f"public/stadt/{ep}"; T = json.loads((P / "timeline.json").read_text(encoding="utf-8")); assert not T["roh"], "czasy szacowane: najpierw stimme, potem folge.py plan"; D = {u["id"]: u for u in json.loads((ROOT / f"folgen/{ep}.json").read_text(encoding="utf-8"))["ujecia"]}
    sek = T["frames"] / FPS; N = int(SR * sek); M = pyln.Meter(SR); lufs = lambda a: M.integrated_loudness(np.tile(a, int(np.ceil(SR * 1.2 / len(a)))) if len(a) < SR * 1.2 else a); vo, fx, still = (np.zeros(N, np.float32) for _ in range(3)); VL = -14.6
    def put(bus, a, at, g=0.): i = max(0, int(at * SR)); a = a[:max(0, N - i)]; bus[i:i + len(a)] += a * db(g)
    K = "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3.5:attack=6:release=90:makeup=2"
    for l in T["lines"]: a = ff(lade(quelle(l["file"])), K); put(vo, rand(a * db(VL - lufs(a))), l["s"] / FPS); still[int(l["s"] / FPS * SR):int(l["e"] / FPS * SR)] = 1
    sfx = []
    for s in T["shots"]:
        i, _, k = s["id"].partition("_"); u = D[i]; u = u["schnitt"][int(k) - 2] if k else u
        for q in u.get("ton", []): n, _, a = q.partition("@"); at = s["s"] + float(a or 0) * (s["e"] - s["s"]); put(fx, synth(n), at / FPS, -10); sfx.append(dict(name=n, f=round(at), g=-10))
    h = int(.05 * SR); sp = np.convolve(np.pad(still, h, "edge"), np.ones(2 * h + 1) / (2 * h + 1), "valid")[:N]; mu = musik08.full(sek + 1.1)[:N]; mu = np.pad(mu, (0, max(0, N - len(mu)))); mu = mu * db(VL - 3 - lufs(mu)); mu = (mu - .55 * musik08.filt(mu, "band", (900, 4200)) * sp) * 10 ** (-8 * sp / 20)
    x = (vo + (mu + fx * 10 ** (-3 * sp / 20))).astype(np.float32); x[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR)); I = lambda a: M.integrated_loudness(np.stack([a, a], 1)); g = ZIEL - I(x)
    for _ in range(6):
        o = ff(x * db(g), f"aresample=192000,alimiter=limit={db(-2.5):.4f}:attack=3:release=50:level=false,aresample={SR}")[:N]; d = ZIEL - I(o); g += d
        if abs(d) < .1: break
    o = np.pad(o, (0, N - len(o))); sf.write(P / "mix.wav", np.stack([o, o], 1), SR, subtype="PCM_16"); tp = 20 * np.log10(np.abs(resample_poly(o, 4, 1)).max()); r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(P / "mix.wav"), "-af", "silencedetect=n=-45dB:d=0.4", "-f", "null", "-"], capture_output=True, text=True).stderr; ci = re.findall(r"silence_start: ([\d.]+)", r)
    ab = float(lufs(vo[still > 0]) - lufs((mu + fx)[still > 0])); T["audio"] = f"stadt/{ep}/mix.wav"; T["sfx"] = sfx; (P / "timeline.json").write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf-8"); e = [m for c, m in ((abs(I(o) - ZIEL) > .4, "głośność"), (tp > -2, "szczyt"), (ci, f"cisza {ci[:3]}"), (ab < 9, "muzyka za blisko głosu")) if c]
    print(f"{sek:.1f} s, {I(o):.1f} LUFS, szczyt {tp:.1f} dB, głos {ab:.0f} dB nad muzyką" + (" | BŁĄD: " + ", ".join(e) if e else " | OK")); return bool(e)
if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("stimme", "mix"): sys.exit(__doc__)
    sys.exit({"stimme": stimme, "mix": mix}[sys.argv[1]](sys.argv[2]))
