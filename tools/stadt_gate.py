# Bramka jakości „In dieser Stadt” — blokuje wysłanie filmu użytkownikowi, jeśli dźwięk/obraz ma twarde wady.
# Użycie: python stadt_gate.py plik.mp4   (albo jako hook PreToolUse na SendUserFile — JSON na stdin)
# Sprawdza: ścieżka audio, LUFS, brak ciszy >0,8 s, brak czarnych klatek, „Huss” słyszalny na początku
# (i na końcu, gdy film >30 s) — Whisper w oknach 2,5 s bez VAD. Kod wyjścia 2 = blokada.
import json, os, re, subprocess, sys

HUSS = re.compile(r"\bh[aouü]+[sß]+h?\b", re.I)
# Odcinek bez Hussa: timeline.json ma "chant": {"start": "patrick", "final": "horst"} i te słowa sprawdzamy zamiast Huss (E09, decyzja użytkownika 26.12)
SLOWA = {"huss": HUSS, "patrick": re.compile(r"\bpatri(?:ck|c|k)s?\b", re.I), "halt stopp": re.compile(r"\bhalt\b|\bstop+\b", re.I)}  # E10: okrzyk dwuwyrazowy, trafienie = Halt albo Stopp, wymagane 2
def wzorzec(slowo):
    # okrzyk = całe zdanie (E11): liczy się słowo-klucz, czyli najdłuższe słowo z dowolną końcówką; pojedyncze słowa jak dotąd
    if " " in slowo: k = max(slowo.split(), key=len); return re.compile(rf"\b{re.escape(k[:-1])}\w*", re.I)
    return SLOWA.get(slowo.lower()) or re.compile(rf"\b{re.escape(slowo)}\b", re.I)

def chant_linie(T, slowo):
    # tylko prawdziwe okrzyki (art "okrzyk", same te słowa): imię wypowiedziane przez lektora się nie liczy
    n = lambda s: re.sub(r"[^\wäöüß]", "", s.lower())
    return [l for l in sorted(T["lines"], key=lambda l: l["s"]) if l.get("art") == "okrzyk" and l.get("words") and ([n(w["t"]) for w in l["words"]] == slowo.lower().split() if " " in slowo else all(n(w["t"]) == slowo.lower() for w in l["words"]))]

KLANG_MIN = 0.6
def klang(p, T, l):
    # dopasowanie fali: (zgodność okna okrzyku z oryginałem, najwyższa zgodność w kwestiach lektora); 1 = sama próbka, 0,6 = co najmniej 36 % energii okna
    import numpy as np
    from scipy.signal import fftconvolve
    F, w = T["fps"], pcm(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", T["klang"][l["key"]]), 0, 60); w = w - w.mean()
    def ncc(s, e, w):
        x = pcm(p, max(0, s - .3), e - s + .6); w = w[:max(1600, len(x) - 10)]
        return float((np.abs(fftconvolve(x, w[::-1], "valid")) / (np.sqrt(np.maximum(fftconvolve(x * x, np.ones(len(w)), "valid"), 1e-9)) * np.linalg.norm(w) + 1e-9)).max()) if len(x) > len(w) else 0.0
    return ncc(l["s"] / F, l["e"] / F, w), max(ncc(k["s"] / F, k["e"] / F, w) for k in T["lines"] if k["art"] == "lektor")
def klang_ok(r): return r[0] >= KLANG_MIN and r[1] < KLANG_MIN / 2

def slychac(p, s, e, rx, ile, modele):
    # okno = tylko sam okrzyk; ile = minimalna liczba trafień
    for mid in modele:
        for o in (0.4, 0.15, 0.0):
            segs, _ = _model(mid).transcribe(pcm(p, max(0, s - o), e - s + o + 0.2), language="de", beam_size=1, vad_filter=False, condition_on_previous_text=False)
            t = " ".join(x.text for x in segs).strip()
            if len(rx.findall(t)) >= ile: return t
    return None

def geplanter_stoss(p, i, dur):
    """E15: duża zmiana na 1 klatce to nie awaria tylko, gdy WSZYSTKO naraz: wstrząs zapisany w timeline.json ("stoss") do 12 klatek wcześniej, klatka zgadza się z sąsiednią po przesunięciu (wstrząs 0,39–0,43, prawdziwe awarie ≥ 0,66) i obraz nie jest powielony"""
    import glob, numpy as np
    T = [t for t in (json.load(open(q, encoding="utf-8")) for q in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "stadt", "*", "timeline.json"))) if t.get("stoss") and abs(t["frames"] / t["fps"] - dur) < 0.05]
    if not T or not any(0 <= i - k <= 12 for k in T[0]["stoss"]): return False
    W, H, m = 108, 192, 14
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(i - 1) / 60 - .004:.4f}", "-i", p, "-frames:v", "3", "-vf", f"scale={W}:{H}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    F = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3).astype(np.int16)
    if len(F) < 3: return False
    x = F[1]; q = x[m:-m, m:-m]
    if min(np.abs(x[k:] - x[:-k]).mean() / (x.std() + 1e-3) for k in (38, 48, 64, 96)) < 0.3: return False
    return min(float((np.abs(q - y[m + a:H - m + a, m + b:W - m + b]).max(2) > 45).mean()) for y in (F[0], F[2]) for a in range(-m, m + 1) for b in range(-m, m + 1)) < 0.5

def odcinek_chant(p, dur):
    # Film z chmury nazywa się zawsze oddanie.mp4, więc odcinek rozpoznajemy po DŹWIĘKU: ta sama długość i ta sama obwiednia co mix.wav.
    # Brak pewnego dopasowania = zwykła bramka Huss (nigdy łagodniej).
    import glob, numpy as np
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "stadt")
    if not os.path.isdir(root): root = os.path.join(os.path.expanduser("~"), "stadt-cloud", "public", "stadt")  # kopia w ~/.claude/hooks
    def ob(f):
        a = pcm(f, 0, dur + 1); n = len(a) // 800; return np.sqrt(np.mean(a[:n * 800].reshape(n, 800) ** 2, 1))
    for f in sorted(glob.glob(os.path.join(root, "e*", "timeline.json"))):
        try: T = json.load(open(f, encoding="utf-8"))
        except Exception: continue
        m = os.path.join(os.path.dirname(f), "mix.wav")
        if not (T.get("chant") or T.get("ohne_ruf")) or not os.path.exists(m) or abs(T["frames"] / T["fps"] - dur) > 0.3: continue
        a, b = ob(p), ob(m); n = min(len(a), len(b)) - 4
        if n > 100 and max(np.corrcoef(a[i:i + n], b[:n])[0, 1] for i in range(4)) > 0.9: return T
    return None

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

def probe(p):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p])
    return json.loads(r.stdout or "{}")

def pcm(p, ss, t):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, ss)), "-t", str(t), "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

_models = {}
def _best_model_id():
    # Najlepszy LOKALNIE dostepny model (nigdy nie pobiera po cichu — ochrona pakietu na hotspocie).
    env = os.environ.get("STADT_WHISPER")
    if env:
        return env
    hub = os.path.expanduser("~/.cache/huggingface/hub")
    have = set(os.listdir(hub)) if os.path.isdir(hub) else set()
    order = [
        ("cstr/whisper-large-v3-turbo-german-int8_float32", "cstr/whisper-large-v3-turbo-german-int8_float32"),
        ("Systran/faster-whisper-large-v3", "large-v3"),
        ("Systran/faster-whisper-medium", "medium"),
        ("Systran/faster-whisper-small", "small"),
    ]
    for repo, mid in order:
        if ("models--" + repo.replace("/", "--")) in have:
            return mid
    return "small"

def _model(mid):
    if mid not in _models:
        from faster_whisper import WhisperModel
        print(f"[bramka] model Whisper: {mid}", file=sys.stderr)
        _models[mid] = WhisperModel(mid, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    return _models[mid]

def _scan(m, audio, a, b, step):
    # okna 2,5 s z krokiem `step`; audio = PCM 16 kHz calego zakresu [a, b+2.5]
    t = a
    while t < b:
        i = int((t - a) * 16000); seg = audio[i:i + 40000]
        if len(seg) < 8000: break
        segs, _ = m.transcribe(seg, language="de", vad_filter=False, beam_size=1, without_timestamps=True,
                               condition_on_previous_text=False)
        txt = " ".join(s.text for s in segs)
        if HUSS.search(txt): return round(t, 2), txt.strip()
        t += step
    return None

def huss_in(p, a, b):
    # Szybko i bez luzowania: kaskada small -> najlepszy model; dekodowanie audio RAZ na zakres.
    audio = pcm(p, a, (b - a) + 2.5)
    best = _best_model_id()
    plan = [("small", 1.25), ("small", 0.75)] + ([(best, 1.25), (best, 0.75)] if best != "small" else [])
    for mid, step in plan:
        h = _scan(_model(mid), audio, a, b, step)
        if h: return h
    return None

def check(p):
    errs, info = [], []
    d = probe(p); st = d.get("streams", []); dur = float(d.get("format", {}).get("duration", 0))
    v = next((s for s in st if s["codec_type"] == "video"), None); a = next((s for s in st if s["codec_type"] == "audio"), None)
    if not a: return ["BRAK ścieżki audio"], info
    if v:
        n, m = map(int, v.get("avg_frame_rate", "0/1").split("/")); fps = n / m if m else 0
        info.append(f"{v['width']}x{v['height']} {fps:.0f} fps {dur:.1f} s")
        if fps < 59: errs.append(f"fps {fps:.1f} < 60")
        if v["height"] < 1280: errs.append(f"rozdzielczość {v['width']}x{v['height']} za niska")
    from concurrent.futures import ThreadPoolExecutor
    ex = ThreadPoolExecutor(2)
    fa = ex.submit(run, ["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128,silencedetect=n=-45dB:d=0.8", "-vn", "-f", "null", "-"])
    fv = ex.submit(run, ["ffmpeg", "-hide_banner", "-nostats", "-threads", "0", "-i", p, "-vf",
                         "scale=270:-2,split[a][b];[a]blackdetect=d=0.3:pix_th=0.08,nullsink;[b]signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                         "-an", "-f", "null", "-"]) if v else None
    r = fa.result().stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); lufs = float(lufs[-1]) if lufs else -99
    info.append(f"{lufs} LUFS")
    if not -17 <= lufs <= -11: errs.append(f"głośność {lufs} LUFS poza -17…-11")
    sil = re.findall(r"silence_start: ([\d.]+)", r)
    if sil: errs.append(f"cisza >0,8 s od {', '.join(sil[:5])} s")
    if v:
        b = sg = fv.result().stderr
        bl = re.findall(r"black_start:([\d.]+)", b)
        if bl: errs.append(f"czarne klatki od {', '.join(bl[:5])} s")
        ys = [float(x) for x in re.findall(r"YAVG=([\d.]+)", sg)]
        if ys:
            info.append(f"YAVG min/śr/max {min(ys):.0f}/{sum(ys)/len(ys):.0f}/{max(ys):.0f}")
            white = sum(1 for y in ys if y > 245)
            if white >= max(2, len(ys) // 10):
                errs.append(f"biała/wyprana scena: {white}/{len(ys)} klatek YAVG>245 (możliwy render bez tekstur)")
            # B-49: pojedyncze białe/czarne mignięcie — klatka odstaje o >55 od obu sąsiedztw (0,1 s przed i po)
            med = lambda q: sorted(q)[len(q) // 2]
            bad = [i for i, y in enumerate(ys) if y > 215 or any(abs(y - med(ys[a:b])) <= 55 for a, b in ((max(0, i - 7), i), (i + 1, i + 8)) if ys[a:b]) is False]
            if bad: errs.append(f"B-49 mignięcie: {len(bad)} klatek, np. {', '.join(f'{i / fps:.2f} s ({ys[i]:.0f})' for i in bad[:6])}")
            # B-109: klatki bez treści (pas albo jednolity kolor na cały kadr)
            lr = subprocess.run([sys.executable, "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "leer.py"), f], capture_output=True, text=True, encoding="utf-8")
            if lr.returncode: errs.append("B-109 puste klatki: " + (lr.stdout.strip() or lr.stderr.strip()[-200:]))
            # B-116: jedna rozsypana klatka z karty (E14: 7,05 s, garaż w pasach); próg 1000 = cały kadr, zwykłe cięcia i mrugnięcia dają < 100
            ar = subprocess.run([sys.executable, "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ausreisser.py"), p], capture_output=True, text=True, encoding="utf-8")
            if "klatek" not in ar.stdout: errs.append("B-116: ausreisser.py nie zadziałał: " + ar.stderr.strip()[-200:])
            kap = [int(i) for i, w in re.findall(r"\((\d+), (\d+)\)", ar.stdout) if int(w) > 1000 and int(i) > 0]
            ruck = [i for i in kap if geplanter_stoss(p, i, dur)]; kap = [i for i in kap if i not in ruck]
            if ruck: info.append(f"zaplanowany wstrząs kamery: {ruck}")
            if kap: errs.append(f"B-116 zepsute klatki: {kap}")
            if sum(ys) / len(ys) < 40:
                errs.append(f"obraz za ciemny: średni YAVG {sum(ys)/len(ys):.0f} < 40")
    T = odcinek_chant(p, dur)
    if T and T.get("ohne_ruf"):  # B-89: od E14 okrzyk nieobowiązkowy; zamiast niego zasada „In dieser Stadt/Welt” ma być słyszalna w pierwszych 3 s
        l = slychac(p, 0, 3.0, re.compile(r"\b(stadt|welt)\b", re.I), 1, ["small", _best_model_id()])
        if l: info.append(f"zasada słyszalna na starcie: {str(l)[:40]}")
        else: errs.append("zasada „In dieser Stadt” NIESŁYSZALNA w pierwszych 3 s (Whisper)")
        return errs, info
    if T:
        # te same dwa miejsca co Huss: pierwsze 8 s i ostatnie 10 s
        F = T["fps"]; best = _best_model_id(); mod = ["small"] + ([best] if best != "small" else [])
        for gdzie, slowo, wybor in (("start", T["chant"]["start"], lambda L: next((l for l in L if l["s"] / F <= 8), None)), ("puenta", T["chant"]["final"], lambda L: next((l for l in L[::-1] if l["s"] / F >= dur - 10), None))):
            l = wybor(chant_linie(T, slowo)); q = l and slowo in T.get("klang", {}) and klang(p, T, l); t = (f"zgodność z oryginałem {q[0]:.2f}" if klang_ok(q) else None) if q else l and slychac(p, l["s"] / F, l["e"] / F, wzorzec(slowo), 1, mod)
            if t: info.append(f"„{slowo}” {gdzie} @{l['s'] / F:.2f} s: {t[:40]}")
            else: errs.append(f"okrzyk „{slowo}” NIESŁYSZALNY ({gdzie}: {'pierwsze 8 s' if gdzie == 'start' else 'ostatnie 10 s'}, Whisper)")
        return errs, info
    h = huss_in(p, 0.5, min(8.0, dur - 1))
    if not h: errs.append("„Huss” NIESŁYSZALNY w pierwszych 8 s (Whisper)")
    else: info.append(f"Huss start @{h[0]} s: {h[1][:40]}")
    if dur > 30:
        h2 = huss_in(p, dur - 10, dur - 1)
        if not h2: errs.append("„Huss” niesłyszalny w ostatnich 10 s (puenta)")
        else: info.append(f"Huss puenta @{h2[0]} s")
    return errs, info

CACHE = os.path.expanduser("~/.cache/stadt_gate_cache.json")
def fp(f):
    # odcisk pliku: rozmiar + sha256 z pierwszego i ostatniego MB (wiaze wynik bramki z chmury z TYM plikiem)
    import hashlib
    h = hashlib.sha256(); n = os.path.getsize(f)
    with open(f, "rb") as fh:
        h.update(fh.read(1 << 20)); fh.seek(max(0, n - (1 << 20))); h.update(fh.read(1 << 20))
    return f"{n}:{h.hexdigest()}"

def cached_check(f):
    # Wynik bramki policzony w GHA (plik obok: <film>.gate.json z tym samym odciskiem) — laptop nic nie liczy.
    side = f + ".gate.json"
    if os.path.exists(side):
        try:
            d = json.load(open(side, encoding="utf-8"))
            if d.get("fp") == fp(f): return d["errs"], d["info"] + ["(bramka policzona w chmurze GHA)"]
        except Exception: pass
    # Ten sam plik (sciezka+rozmiar+mtime) nie jest mierzony drugi raz (deliver -> hook SendUserFile).
    st = os.stat(f); key = f"{os.path.abspath(f)}|{st.st_size}|{int(st.st_mtime)}"
    try: c = json.load(open(CACHE, encoding="utf-8"))
    except Exception: c = {}
    if key in c: return c[key]["errs"], c[key]["info"] + ["(z pamięci podręcznej)"]
    errs, info = check(f)
    c[key] = {"errs": errs, "info": info}
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True); json.dump(c, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception: pass
    return errs, info

def media(files):
    return [f for f in files if f.lower().endswith((".mp4", ".mov", ".m4v")) and "stadt" in f.lower().replace("\\", "/")]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    hook = len(sys.argv) < 2
    if hook:
        try: files = json.load(sys.stdin).get("tool_input", {}).get("files", [])
        except Exception: sys.exit(0)
    else: files = sys.argv[1:]
    sidecar = "--sidecar" in files; files = [f for f in files if f != "--sidecar"]
    bad = False
    for f in media(files) if hook else files:
        if not os.path.exists(f): continue
        errs, info = check(f) if sidecar else cached_check(f)
        if sidecar: json.dump({"fp": fp(f), "errs": errs, "info": info}, open(f + ".gate.json", "w", encoding="utf-8"), ensure_ascii=False)
        print(f"[bramka] {os.path.basename(f)}: {'; '.join(info)}", file=sys.stderr if hook else sys.stdout)
        for e in errs: print(f"  ✗ {e}", file=sys.stderr if hook else sys.stdout)
        bad |= bool(errs)
    if bad and hook: print("ZABLOKOWANO wysyłkę — napraw wady i zmierz ponownie (memory: audio-przed-oddaniem).", file=sys.stderr)
    sys.exit(2 if bad else 0)
