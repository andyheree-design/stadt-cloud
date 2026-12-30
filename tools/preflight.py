#!/usr/bin/env python
"""PREFLIGHT — automatyczni strażnicy ZNANYCH błędów (rejestr: JARVIS-STUDIO/docs/NOWY-FORMAT/BLEDY.md).
Odpalany przed każdym pushem render.json (tools/kolejka.sh). Exit 1 = nie renderować.
Każdy nowy błąd z BLEDY.md => nowy check tutaj (id B-xx w komunikacie), żeby nie wrócił.
Użycie: python tools/preflight.py StadtE06 [--szybko]   (--szybko pomija tsc)
"""
import pathlib
import json, os, re, subprocess, sys, wave
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # B-09: cp1252 na Windows
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = Path.home() / "JARVIS-STUDIO/docs/NOWY-FORMAT/odcinki"
REPO = "andyheree-design/stadt-cloud"
comp = sys.argv[1] if len(sys.argv) > 1 else ""
szybko = "--szybko" in sys.argv
# --bis N: podgląd pierwszych N klatek; tylko ujęcia zaczynające się później mogą być nienapisane (pełny render: bez tej opcji)
BIS = int(sys.argv[sys.argv.index("--bis") + 1]) if "--bis" in sys.argv else 0
import os; os.environ["STADT_BIS"] = str(BIS or "")
m = re.fullmatch(r"StadtE(\d\d)", comp)
bledy, uwagi = [], []
def zle(bid, msg): bledy.append(f"[{bid}] {msg}")

if not m:
    print(f"PREFLIGHT: nieznana kompozycja '{comp}'"); sys.exit(1)
ep = f"e{m.group(1)}"; E = f"E{m.group(1)}"; EPN = int(m.group(1))  # B-35: numer odcinka raz — `m` bywa nadpisane niżej

FOLGE = (ROOT / f"folgen/{ep}.json").exists()  # B-90: odcinek na wspólnym silniku (tools/folge.py); kadry, postacie, modele i historię sprawdza jego własny plan
if FOLGE:
    rf = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/folge.py"), "plan", ep], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if rf.returncode: zle("B-90", "folge.py plan: " + " | ".join(l for l in (rf.stdout + rf.stderr).splitlines() if l.startswith("BŁĄD") or "Error" in l)[:900])
    qf = json.loads((ROOT / f"public/stadt/{ep}/timeline.json").read_text(encoding="utf-8"))
    if qf["roh"]: zle("B-90", "czasy szacowane, nie z nagrania: folge_ton.py stimme → folge.py plan → folge_ton.py mix")
    if qf["brak"]: zle("B-90", f"klocki zamiast modeli: {', '.join(qf['brak'])}")
elif EPN >= 14: zle("B-90", f"brak folgen/{ep}.json: od E14 odcinki powstają na wspólnym silniku")
if EPN >= 14:   # B-104: każde miejsce ma źródło w życiu osoby, nie w filmie-wzorze
    import re as re104; r104 = pathlib.Path(__file__).resolve().parent.parent; f104, t104 = r104 / f"folgen/{ep}.json", r104 / f"src/videos/stadt/Stadt{E}.tsx"
    w104 = json.loads(f104.read_text(encoding="utf-8")).get("welt", {}) if f104.exists() else {}; o104 = set(re104.findall(r'ort: "(\w+)"', t104.read_text(encoding="utf-8"))) if t104.exists() else set()
    if o104 - set(w104): zle("B-104", f"miejsca bez źródła w życiu osoby (pole welt w folgen/{ep}.json): {sorted(o104 - set(w104))}")
if EPN >= 14:   # B-117: ujęcie dłuższe niż 3,6 s w jednej kamerze stoi w miejscu (upadek ma własną choreografię)
    for t117 in (ROOT / "public/stadt").glob(f"{ep}*/timeline.json"):
        for q in json.loads(t117.read_text(encoding="utf-8")).get("shots", []):
            if isinstance(q, dict) and q.get("id") != "fall" and "s" in q and "e" in q and q["e"] - q["s"] > 216: zle("B-117", f"{t117.parent.name}: ujęcie {q.get('id')} trwa {(q['e'] - q['s']) / 60:.1f} s, podziel je")
if EPN >= 14:   # B-102: główna postać to Ben, nie chłopak przepisany z filmu-wzoru
    q102 = pathlib.Path(__file__).resolve().parent.parent / f"src/videos/stadt/Stadt{E}.tsx"
    if q102.exists() and "CAST.ben" not in q102.read_text(encoding="utf-8"): zle("B-102", f"{q102.name}: główną postacią musi być Ben (CAST.ben)")

# B-07: kompozycja musi być w Root.tsx
for rt in ("src/Root.tsx", "cloud/Root.tsx"):  # B-37: chmura (render/stills) bundluje cloud/index.ts → cloud/Root.tsx
    rt_ = (ROOT / rt).read_text(encoding="utf-8")
    if f'id="{comp}"' not in rt_ and not (FOLGE and "Object.entries(FOLGEN)" in rt_ and re.search(rf"\b{ep}\b", (ROOT / "src/videos/stadt/folgen.ts").read_text(encoding="utf-8"))):
        zle("B-07", f"{comp} nie jest zarejestrowany w {rt}")

# B-03/B-04: timeline — Huss na starcie (≤8 s) i w puencie (ostatnie 25%), pokrycie ujęciami bez dziur
tl_p = ROOT / f"public/stadt/{ep}/timeline.json"
if not tl_p.exists():
    zle("B-04", f"brak {tl_p.relative_to(ROOT)} (najpierw stadt-build)")
    tl = None
else:
    tl = json.loads(tl_p.read_text(encoding="utf-8"))
    fps, N = tl.get("fps"), tl.get("frames", 0)
    if fps != 60: zle("B-05", f"fps={fps}, wymagane 60")
    lo, hi = (34, 95) if EPN >= 14 else (34, 46) if EPN >= 8 else (60, 95) if EPN == 7 else (30, 75)  # od E08: użytkownik chce krótko i gęsto (B-48, 25.12); wcześniej PLAN-100: hity 68–204 s
    if not (lo * 60 <= N <= hi * 60): zle("B-04", f"długość {N/60:.1f} s poza {lo}–{hi} s")
    # B-26 (E07+): hook = zdanie-zasada „In dieser Stadt …” od pierwszej chwili (≤0,5 s)
    if EPN >= 7:
        l0 = sorted(tl["lines"], key=lambda l: l["s"])[0]
        t0 = " ".join(w["t"] for w in l0.get("words", [])).lower()
        if l0["s"] > 30 or not t0.startswith("in dieser stadt"): zle("B-26", f"hook: pierwsza kwestia ma zaczynać się „In dieser Stadt” ≤0,5 s (jest {l0['s']/60:.2f} s: {t0[:40]!r})")
    chant = tl.get("chant")  # E09+: własny okrzyk zamiast Huss, te same progi; liczą się tylko linie okrzyku, nie imię w ustach lektora
    if chant:
        from stadt_gate import chant_linie
        cs, cf = chant_linie(tl, chant["start"]), chant_linie(tl, chant["final"]); huss, HN = cs + cf, f"okrzyk „{chant['start']}/{chant['final']}”"
    else:
        huss = [l for l in tl["lines"] if any(w["t"].lower().startswith("huss") for w in l.get("words", []))]; cs = cf = huss; HN = "Huss"
    if EPN < 14 and not any(l["s"] <= 8 * 60 for l in cs): zle("B-03", f"brak {HN} w pierwszych 8 s (hook)")
    if EPN < 14 and not any(l["e"] >= 0.75 * N for l in cf): zle("B-03", f"brak {HN} w puencie (ostatnie 25%)")
    sh = sorted(tl["shots"], key=lambda s: s["s"])
    if sh[0]["s"] != 0 or sh[-1]["e"] < N: zle("B-04", f"ujęcia nie pokrywają 0..{N}")
    # B-12: tempo — średnie ujęcie ≤1,40 s (E05 1,33 / E06 1,39); E07+ cel ≤1,30
    sr = N / 60 / len(sh)
    if sr > 1.40: zle("B-12", f"za wolne tempo: śr. ujęcie {sr:.2f} s (max 1,40)")
    elif sr > 1.30: uwagi.append(f"[B-12] śr. ujęcie {sr:.2f} s — cel ≤1,30")
    for a, b in zip(sh, sh[1:]):
        if b["s"] > a["e"]: zle("B-04", f"dziura w ujęciach {a['e']}→{b['s']}"); break
    # B-08: każde ujęcie z timeline musi istnieć w pliku ujęć
    shots_src = ROOT / f"src/videos/stadt/{ep}Shots.tsx"
    if shots_src.exists():
        src = shots_src.read_text(encoding="utf-8")
        brak = sorted({s["id"] for s in sh if not re.search(rf"\b{re.escape(s['id'])}\b", src)})
        if brak: uwagi.append(f"[B-08] ujęcia z timeline nie wprost w {shots_src.name}: {brak} (OK jeśli dziedziczone)")

# B-03: mix.wav — istnieje, długość = timeline, nie cisza, nie przester; Huss głośniejszy niż narracja
mix = ROOT / f"public/stadt/{ep}/mix.wav"
if not mix.exists():
    zle("B-03", "brak mix.wav")
elif tl:
    try:
        import numpy as np
        with wave.open(str(mix)) as w:
            sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
            a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        a = a.reshape(-1, ch).mean(1)
        dur = n / sr
        if abs(dur - tl["frames"] / 60) > 0.6: zle("B-04", f"mix.wav {dur:.1f} s ≠ timeline {tl['frames']/60:.1f} s")
        db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
        if db(a) < -35: zle("B-03", f"mix.wav prawie cisza ({db(a):.1f} dB)")
        if np.max(np.abs(a)) > 0.999: uwagi.append("[B-03] mix.wav dotyka 0 dBFS (deliver i tak normalizuje)")
        seg = lambda l: a[int(l["s"] / 60 * sr):int(l["e"] / 60 * sr)]
        hu = [db(seg(l)) for l in huss]; vo = [db(seg(l)) for l in tl["lines"] if l not in huss]
        if hu and vo and min(hu) < np.median(vo) + 1.0:
            zle("B-03", f"{HN} za cichy: min {min(hu):.1f} dB vs narracja {np.median(vo):.1f} dB (ma być głośniejszy)")
    except ImportError:
        uwagi.append("numpy niedostępny — pomijam pomiar mix.wav (NIE używać python -I, B-09)")

# B-10: chmura renderuje to, co wypchnięte — żadnych niezacommitowanych zmian w src/ public/
st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no", "--", "src", "public"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
if st: zle("B-10", "niezacommitowane zmiany w src/public (chmura wyrenderuje starą wersję):\n   " + st.replace("\n", "\n   "))

# B-02: nigdy dwa rendery tej samej kompozycji naraz w GHA
try:
    T = subprocess.run("printf 'protocol=https\\nhost=github.com\\n\\n' | git credential fill", shell=True,
                       capture_output=True, text=True, cwd=ROOT).stdout
    tok = re.search(r"^password=(.+)$", T, re.M)
    import urllib.request
    rq = urllib.request.Request(f"https://api.github.com/repos/{REPO}/actions/runs?per_page=15",
                                headers={"Authorization": f"Bearer {tok.group(1)}"} if tok else {})
    runs = json.load(urllib.request.urlopen(rq, timeout=20))["workflow_runs"]
    dup = [r["id"] for r in runs if r["status"] in ("queued", "in_progress") and comp in (r.get("display_title") or "")]
    if dup: zle("B-02", f"{comp} już się renderuje w GHA: run {dup}")
except Exception as e:
    uwagi.append(f"[B-02] nie sprawdziłem GHA ({e.__class__.__name__})")

# B-11: każdy odcinek ma 3+ mierzalne ulepszenia vs poprzedni (kazdy-film-lepszy) zapisane w docu odcinka
docs = list(DOCS.glob(f"{E}-*.md"))
if not docs:
    zle("B-11", f"brak docu odcinka {E}-*.md w {DOCS}")
else:
    t = docs[0].read_text(encoding="utf-8")
    sek = re.search(r"^##[^\n]*ulepsze[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S | re.I)
    pkt = len(re.findall(r"^\s*(?:[-*]|\d+\.)\s+\S", sek.group(1), re.M)) if sek else 0
    if pkt < 3: zle("B-11", f"{docs[0].name}: sekcja „Ulepszenia vs poprzedni” ma {pkt} punktów (min. 3)")
    # B-76 (E12+): użytkownik zaakceptował pomysł w jednym zdaniu, zanim powstał głos i sceny
    zg = re.search(r"^## Zgoda na pomysł[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if EPN >= 12 and not (zg and re.search(r"\d{1,2}\.\d{1,2}", zg.group(1)) and "„" in zg.group(1)): zle("B-76", f"{docs[0].name}: brak sekcji „## Zgoda na pomysł” (data + cytat użytkownika)")
    # B-77 (E12+): stawka i rola mema w jednym zdaniu, nie luźne gagi
    for w in ("Stawka:",) if EPN >= 14 else ("Stawka:", "Mem działa:"):
        if EPN >= 12 and not re.search("^" + w + r" *\S.{15,}", t, re.M): zle("B-77", f"{docs[0].name}: brak linii „{w}”")
    # B-27 (E07+): szablon historii z PLAN-100 (analiza hitów 29.11) — bez tego nie renderujemy
    if EPN >= 7:
        brak = [k for k in ("Zasada:", "Licznik:", "Bohater:", "Eskalacje:", "Kryzys:", "Twist:") if k not in t]
        if brak and EPN < 14: zle("B-27", f"{docs[0].name}: brak pól szablonu historii {brak} (PLAN-100 SZABLON E07+)")
        # B-28: przesłanka udowodniona (≥3 outliery z liczbami w sekcji „## Dowody”) + scenariusz przechodzi story_check.py
        dw = re.search(r"^##[^\n]*Dowody[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
        nd = len(re.findall(r"^\s*[-*]\s+.*\d", dw.group(1), re.M)) if dw else 0
        if nd < 3: zle("B-28", f"{docs[0].name}: sekcja „## Dowody” ma {nd} referencji z liczbami (min. 3)")
        scr = ROOT / f"public/stadt/{ep}/script.txt" if FOLGE else Path.home() / f"JARVIS-STUDIO/output/stadt/{ep}/script.txt"; scc = scr.with_name("script_check.txt")
        if scr.exists() and scc.exists():  # wersja z PLANT/TWIST/LOVED: ocena na niej, ale tylko gdy słowa są te same co w nagraniu (mem może przecinać zdanie)
            wl = lambda q: sorted(re.findall(r"\w+", " ".join(l for l in q.read_text(encoding="utf-8").splitlines() if not re.match(r"[A-Z_]+:", l)).lower()))
            if wl(scr) != wl(scc): zle("B-28", "script_check.txt ma inne słowa niż script.txt")
            else: scr = scc
        if not scr.exists(): zle("B-28", f"brak {scr} (scenariusz dla story_check.py)")
        else:
            r28 = subprocess.run([sys.executable, str(ROOT / ("tools/hit_check.py" if EPN >= 14 else "tools/story_check.py")), str(scr)], capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r28.returncode: zle("B-89" if EPN >= 14 else "B-28", "historia: " + " | ".join(l for l in r28.stdout.splitlines() if l.startswith("FAIL"))[:600])

# B-51/B-52 (E09+): rdzeń = aktualny mem z pomiarem; różnorodność miejsc i ruchu kamery wg WZOR-GOOPIE-2026-12-25.md
if EPN >= 9:
    t9 = docs[0].read_text(encoding="utf-8") if docs else ""
    mm = re.search(r"^## Mem[^\n]*\n(.*?)(?=^## |\Z)", t9, re.M | re.S)
    if EPN >= 14: pass  # B-89: mem nieobowiązkowy, liczy go hit_check (najwyżej 2×)
    elif not mm or not re.search(r"\d{1,2}\.\d{1,2}", mm.group(1)) or not re.search(r"\d+\s*(%|M|K|tys|mln)", mm.group(1)): zle("B-51", "doc odcinka bez „## Mem” z datą i liczbą z pomiaru")
    else:
        nazwa = re.search(r"^\s*[-*]\s+([\wÄÖÜäöüß]+)", mm.group(1), re.M); sc9 = Path.home() / f"JARVIS-STUDIO/output/stadt/{ep}/script.txt"
        if nazwa and sc9.exists() and nazwa.group(1).lower() not in sc9.read_text(encoding="utf-8").lower(): zle("B-51", f"mem „{nazwa.group(1)}” nie pada w scenariuszu")
    if tl_p.exists() and shots_src.exists():
        src9 = shots_src.read_text(encoding="utf-8"); sh9 = json.loads(tl_p.read_text(encoding="utf-8"))["shots"]; ort, art, tot = {}, {}, sum(x["e"] - x["s"] for x in sh9)
        for x in sh9:
            q = re.search(rf"^\s*{re.escape(x['id'])}:\s*\{{\s*ort:\s*\"([^\"]+)\",\s*art:\s*\"([^\"]+)\"", src9, re.M)
            if not q and BIS and x["s"] >= BIS: continue
            if not q: zle("B-52", f"ujęcie {x['id']} bez ort/art na początku definicji"); continue
            ort[q.group(1)] = ort.get(q.group(1), 0) + x["e"] - x["s"]; art[q.group(2)] = art.get(q.group(2), 0) + 1
        if EPN < 14 and len(ort) < 10 and not BIS: zle("B-52", f"tylko {len(ort)} miejsc (min. 10)")
        for k, v in ort.items():
            if EPN < 14 and v > 0.2 * tot: zle("B-52", f"miejsce „{k}” zajmuje {100 * v / tot:.0f} % czasu (max 20)")
        if len(art) < 4 or max(art.values(), default=0) > 0.5 * len(sh9): zle("B-52", f"monotonna kamera: {art}")

# B-30: napisy i overlaye poza dolnym pasem UI TikToka (y > 0,656 H = 1260 px) i górnym (< 0,125 H)
for f in [ROOT / "src/videos/stadt/Caption.tsx", ROOT / "src/videos/stadt/kadrAuto.ts"]:
    s = f.read_text(encoding="utf-8")
    ys = [float(v) for v in re.findall(r"<Caption[^>]*y=\{(0?\.\d+)\}", s)]
    m = re.search(r"CAP_YS\s*=\s*\[([^\]]+)\]", s)
    if m: ys += [float(v) for v in m.group(1).split(",")]
    bad = [y for y in ys if y > 0.656 or y < 0.125]
    if bad: zle("B-30", f"{f.name}: napis w strefie UI TikToka y={bad} (dozwolone 0,125–0,656)")
# B-34: od E07 tylko własna muzyka — zakaz music_orig / muzyki wyciętej z cudzych TikToków (prawa autorskie)
if EPN >= 7:
    b = Path(__file__).resolve().parent / ("folge_ton.py" if FOLGE else f"builder/stadt_{ep}_build.py")  # ten sam plik, ktory liczy miks w chmurze
    if not b.exists(): b = Path.home() / f"remotion-shorts/tools/stadt_{ep}_build.py"
    if not b.exists(): zle("B-34", f"brak {b.name} (builder odcinka)")
    elif re.search(r"music_orig|demucs|tiktok_music", b.read_text(encoding="utf-8"), re.I):
        zle("B-34", f"{b.name}: cudza muzyka (music_orig/demucs) — tylko własna")
# B-18/B-19/B-21: kadr — głowy z zapasem, postać w kadrze, napisy poza twarzami (tools/kadr.sh)
# B-53/B-54 (od E09): stopy na ziemi i akcja w każdym ujęciu (tools/stopy.sh), równolegle z kadrem
stopy = subprocess.Popen(f"bash tools/stopy.sh {ep} --test", shell=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") if EPN >= 9 and not FOLGE else None
r = subprocess.run("exit 0" if FOLGE else f"bash tools/kadr.sh {ep}", shell=True, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
if stopy:
    so = stopy.communicate(timeout=180)[0].strip()
    if stopy.returncode or f"STOPY {ep}: OK" not in so: zle("B-53/54", "stopy: " + " | ".join(so.splitlines()[-6:])[:600])
if r.returncode:
    zle("B-18/19/21", "kadr: " + " | ".join((r.stdout + r.stderr).strip().splitlines()[-6:])[:600])

# B-20: dosłowne szczegóły — ujęcia bez props/ui (heurystyka po źródle)
shots_src = ROOT / f"src/videos/stadt/{ep}Shots.tsx"
if shots_src.exists() and EPN >= 6:
    src = shots_src.read_text(encoding="utf-8")
    puste = [k for k, body in re.findall(r"^\s{2}(\w+):\s*\{(.*?)\},?\s*$", src, re.M) if "acts" in body and "props" not in body and "ui" not in body]
    if puste: uwagi.append(f"[B-20] ujęcia bez props/ui (dodać dosłowny szczegół): {puste[:12]}")

# B-44: Town w <group> gubi tło i mgłę (attach idzie do grupy) → czarne niebo
kp = ROOT / f"src/videos/stadt/Stadt{E}.tsx"
if kp.exists() and re.search(r"<group[^>]*>\s*<Town", kp.read_text(encoding="utf-8")): zle("B-44", f"{kp.name}: <Town> w <group> = czarne niebo; użyj prop dz")

# B-47: Huss sprawdzony Whisperem w chmurze dla DOKLADNIE tego miksu (od E08)
import hashlib
if int(re.sub(r"\D", "", E) or 0) >= 8 and (EPN < 14 or (tl or {}).get("chant")):
    dm = ROOT / "public/stadt" / E.lower(); ok_ = dm / "huss_ok.txt"; mx = dm / "mix.wav"
    if not (ok_.exists() and mx.exists() and ok_.read_text().strip() == hashlib.sha256(mx.read_bytes()).hexdigest()): zle("B-47", "Huss/okrzyk niesprawdzony dla tego mix.wav — bash tools/chmura.sh build " + E.lower())

# B-65: arkusz modeli z 4 stron obejrzany dla bieżących plików modeli
if int(re.sub(r"\D", "", E) or 0) >= 12:
    mod = [ROOT / "src/videos/stadt" / f"{n}.tsx" for n in ("R6", "R7", "Haar12", "Biene11", "Mama11", "Modelle")] + [ROOT / "tools/blender/figur12.py"]; okm = ROOT / "tools/modelle_ok.txt"
    skrot = hashlib.sha256(b"".join(f.read_bytes() for f in mod).replace(b"\r", b"")).hexdigest()
    if not (okm.exists() and okm.read_text().strip() == skrot): zle("B-65", "modele zmienione od ostatniego obejrzenia arkusza z 4 stron — tools/modelle.sh, obejrzeć każdą komórkę, potem --ok")

# B-67: od E12 w każdym odcinku mieszkają osoby z komentarzy, spis najwyżej 48 h stary
if int(re.sub(r"\D", "", E) or 0) >= 12:
    import time
    ew = ROOT / "public/stadt/einwohner.json"; code_ = "".join(f.read_text(encoding="utf-8") for f in (ROOT / "src/videos/stadt").glob(f"*{E.upper()[-2:]}.tsx")) + (shots_src.read_text(encoding="utf-8") if shots_src.exists() else "")
    if not ew.exists() or time.time() - ew.stat().st_mtime > 48 * 3600: zle("B-67", "spis mieszkańców starszy niż 48 h — python tools/einwohner.py")
    if '"ew"' not in (ROOT / f"folgen/{ep}.json").read_text(encoding="utf-8") if FOLGE else "Einwohner" not in code_: zle("B-67", "w ujęciach nie ma mieszkańców z komentarzy (komponent Einwohner)")

# B-24: emoji w komentarzach (CommentJail) renderuje się jako krzaczek
if shots_src.exists():
    em = re.findall(r'text="([^"]*[🀀-🿿][^"]*)"', shots_src.read_text(encoding="utf-8"))
    if em: zle("B-24", f"emoji w text= (krzaczek w CommentJail): {em[:4]}")

# B-25: arkusz klatek ujęć z chmury musi przejść dla bieżącego commita src/ (zasłonięcia)
try:
    head = subprocess.run(["git", "log", "-1", "--format=%H", "--", "src", "public"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    rq = urllib.request.Request(f"https://api.github.com/repos/{REPO}/actions/workflows/stills.yml/runs?per_page=10",
                                headers={"Authorization": f"Bearer {tok.group(1)}"} if tok else {})
    sr_ = json.load(urllib.request.urlopen(rq, timeout=20))["workflow_runs"]
    ok = [r for r in sr_ if r["conclusion"] == "success" and subprocess.run(["git", "merge-base", "--is-ancestor", head, r["head_sha"]], cwd=ROOT).returncode == 0]
    if not ok: zle("B-25", "brak udanego arkusza klatek (stills.json) dla bieżącego src — najpierw arkusz, obejrzeć, potem render")
except Exception as e:
    uwagi.append(f"[B-25] nie sprawdziłem arkusza ({e.__class__.__name__})")

# B-82: biblioteki, których używa bramka, muszą być instalowane w kroku oddania w chmurze
wf_ = (ROOT / ".github/workflows/render.yml").read_text(encoding="utf-8"); pip_ = " ".join(re.findall(r"pip install (.*)", wf_)).replace("-", "_").split()
for d_ in ("stadt_gate.py", "deliver.py"):
    mod_ = {m.strip().split(".")[0].split(" ")[0] for l in re.findall(r"^\s*(?:from|import) +(.+)$", (ROOT / "tools" / d_).read_text(encoding="utf-8"), re.M) for m in l.split(";")[0].split(" import ")[0].split(",")}
    brak_ = sorted(m for m in mod_ if m and m not in sys.stdlib_module_names and m not in pip_ and not (ROOT / "tools" / f"{m}.py").exists())
    if brak_: zle("B-82", f"{d_}: w chmurze brak bibliotek {brak_} (dopisz do pip install w render.yml)")

# B-06: TypeScript czysty
if not szybko:
    r = subprocess.run("npx tsc --noEmit -p .", shell=True, cwd=ROOT, capture_output=True, text=True)
    if r.returncode: zle("B-06", "tsc: " + (r.stdout + r.stderr).strip().splitlines()[0][:200])

for u in uwagi: print("uwaga:", u)
if bledy:
    print(f"PREFLIGHT {comp}: BLOKADA ({len(bledy)})"); [print(" ", b) for b in bledy]; sys.exit(1)
print(f"PREFLIGHT {comp}: OK")
