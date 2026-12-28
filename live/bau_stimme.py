"""Bank głosu LIVE: lektor Adam jak E01–E07 (eleven_v3, stability 0.5, ×1,3 razem z tonem). Nagrywa tylko brakujące partie.
python bau_stimme.py → seite/stimme/<hash>.ogg + index.json {"z": {tekst: [plik, ms]}, "n": {IMIE: [plik, ms]}}"""
import base64, concurrent.futures as cf, hashlib, json, pathlib, subprocess, sys, unicodedata, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).parent; ROH = pathlib.Path.home() / "JARVIS-STUDIO/output/stadt/live/roh"; ROH.mkdir(parents=True, exist_ok=True)
AUS = H / "seite/stimme"; AUS.mkdir(exist_ok=True); SR = 44100
d = json.loads(subprocess.run(["node", "--input-type=module", "-e", f"import * as m from {json.dumps((H / 'gesetze.mjs').as_uri())}; console.log(JSON.stringify([m.alleZeilen(), m.NAMEN]))"], capture_output=True, encoding="utf-8", check=True).stdout)
def pakete(l, m):
    p, n = [[]], 0
    for x in l:
        if n + len(x) > m: p.append([]); n = 0
        p[-1].append(x); n += len(x) + 2
    return p
P = [("z", p) for p in pakete(d[0], 1500)] + [("n", p) for p in pakete([n + "!" for n in d[1]], 800)]
def hole(a):
    typ, l = a; txt = "\n\n".join(l); k = hashlib.sha1(txt.encode()).hexdigest()[:12]; f = ROH / f"{typ}_{k}.json"
    if not f.exists():
        from elevenlabs.client import ElevenLabs
        cl = ElevenLabs(api_key=pathlib.Path.home().joinpath("JARVIS-STUDIO/.secrets/Elevenlabs.key.txt").read_text().strip(), timeout=180)
        r = cl.text_to_speech.convert_with_timestamps(voice_id="pNInz6obpgDQGcFmaJgB", text=txt, model_id="eleven_v3", output_format="mp3_44100_128", voice_settings={"stability": 0.5, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True})
        f.write_text(json.dumps(dict(a=r.audio_base_64, c=r.alignment.characters, s=r.alignment.character_start_times_seconds, e=r.alignment.character_end_times_seconds)), encoding="utf-8")
    return typ, l, txt, json.loads(f.read_text(encoding="utf-8"))
def ff(x, *a): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", *a, "-ac", "1", "-ar", str(SR), "-f", "f32le", "pipe:1"], input=x, capture_output=True, check=True).stdout, np.float32)
WM = None
def grenzen(y, l):
    """granica między kwestiami = między ostatnim słowem jednej a pierwszym następnej wg Whispera (z pamięcią na dysku)"""
    global WM; import difflib, re
    f = ROH / ("w_" + hashlib.sha1("\n".join(l).encode()).hexdigest()[:12] + ".json")
    if not f.exists():
        from faster_whisper import WhisperModel
        WM = WM or WhisperModel("base", compute_type="int8", cpu_threads=4); x = np.interp(np.arange(0, len(y), SR / 16000), np.arange(len(y)), y).astype(np.float32)
        f.write_text(json.dumps([[w.word, w.start, w.end] for q in WM.transcribe(x, language="de", beam_size=1, word_timestamps=True, condition_on_previous_text=False)[0] for w in q.words]), encoding="utf-8")
    nur = lambda t: re.sub(r"[^a-zäöüß0-9]", "", t.lower()); ist, zi = "", []
    for w, a, b in json.loads(f.read_text(encoding="utf-8")): n = nur(w); ist += n; zi += [(a, b)] * len(n)
    soll, wo = "", []
    for k, x in enumerate(l): n = nur(x); soll += n; wo += [k] * len(n)
    erst, letzt = {}, {}
    for m in difflib.SequenceMatcher(None, soll, ist, autojunk=False).get_matching_blocks():
        if m.size < 3: continue
        for q in range(m.size): k = wo[m.a + q]; letzt[k] = zi[m.b + q][1]; erst.setdefault(k, zi[m.b + q][0])
    fehlt = [l[k] for k in range(len(l)) if k not in erst]; assert not fehlt, f"Whisper nie znalazł: {fehlt}"
    return [(letzt[k] + erst[k + 1]) / 2 for k in range(len(l) - 1)]
IDX = {"z": {}, "n": {}}; jobs = []
with cf.ThreadPoolExecutor(3) as ex: R = list(ex.map(hole, P))
for typ, l, txt, r in R:
    assert "".join(r["c"]) == txt, "alignment ≠ tekst"
    y = ff(base64.b64decode(r["a"])); pos = 0; gr = []
    for x in l: i = txt.index(x, pos); pos = i + len(x); gr.append((r["s"][i], r["e"][pos - 1]))
    # znaczniki v3 płyną (28.12: „67” z końcówką poprzedniej kwestii), więc granice = prawdziwe cisze, dopasowane po kolei (DP: długa cisza blisko znacznika)
    F = SR // 100; h = np.sqrt(np.convolve(y ** 2, np.ones(F) / F, "same"))[::F]; still = h < .02 * np.percentile(h, 98); c = []; j = 0
    while j < len(still):
        if still[j]:
            q = j
            while q < len(still) and still[q]: q += 1
            if q - j >= 8 and j > 5 and q < len(still) - 3: c.append((j / 100, q / 100))
            j = q
        else: j += 1
    if typ == "n": c = [q for q in c if q[1] - q[0] >= .22]; print("imiona", len(l), "cisz", len(c) + 1, "OK" if len(c) + 1 == len(l) else "UWAGA: nierówno, sprawdź Whisperem")  # w środku imienia ≤0,15 s, między imionami ≥0,4 s
    B = grenzen(y, l) if typ == "z" else [(gr[k][1] + gr[k + 1][0]) / 2 for k in range(len(l) - 1)]; K, M = len(B), len(c); assert M >= K, f"{typ}: {M} cisz na {K} granic"
    D = np.full((K + 1, M + 1), -1e9); D[0] = 0; W = np.zeros((K + 1, M + 1), int)
    for k in range(1, K + 1):
        for m in range(k, M + 1):
            u, v = c[m - 1]; g = D[k - 1, m - 1] + 3 * min(v - u, 1.0) - abs((u + v) / 2 - B[k - 1])
            D[k, m], W[k, m] = (g, 1) if g >= D[k, m - 1] else (D[k, m - 1], 0)
    m, G = M, []
    for k in range(K, 0, -1):
        while not W[k, m]: m -= 1
        G.insert(0, c[m - 1]); m -= 1
    for k, x in enumerate(l):
        s0 = G[k - 1][1] - .05 if k else 0; e0 = G[k][0] + .09 if k < K else len(y) / SR; q = y[max(0, int(s0 * SR)):int(e0 * SR)].copy()
        z = np.sqrt(np.convolve(q ** 2, np.ones(441) / 441, "same")); ok = np.flatnonzero(z > .02 * z.max()); q = q[max(0, ok[0] - 1200):ok[-1] + 3500]; n = min(300, len(q) // 4); q[:n] *= np.linspace(0, 1, n); q[-n:] *= np.linspace(1, 0, n); jobs.append((typ, x, q))
def schreib(j):
    typ, x, q = j; n = hashlib.sha1((typ + x).encode()).hexdigest()[:12] + ".ogg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0", "-af", f"asetrate={int(SR * 1.3)},aresample={SR},highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3.5:attack=6:release=90:makeup=2,alimiter=limit=0.9", "-c:a", "libvorbis", "-q:a", "5", str(AUS / n)], input=q.astype(np.float32).tobytes(), check=True)
    return typ, x, n, int(len(q) / SR / 1.3 * 1000)
with cf.ThreadPoolExecutor(4) as ex:
    for typ, x, n, ms in ex.map(schreib, jobs): IDX[typ][x if typ == "z" else unicodedata.normalize("NFKD", x[:-1]).encode("ascii", "ignore").decode().upper()] = [n, ms]
(AUS / "index.json").write_text(json.dumps(IDX, ensure_ascii=False), encoding="utf-8")
for t in "zn": v = [m for _, m in IDX[t].values()]; print(t, len(v), "ms min/med/max", min(v), int(np.median(v)), max(v))
