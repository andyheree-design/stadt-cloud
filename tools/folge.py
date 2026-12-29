#!/usr/bin/env python3
"""Wspólny silnik odcinków od E14. Odcinek = folgen/<ep>.json: opis historii + lista ujęć; tekst ujęć JEST scenariuszem (jedno zdanie = jedno ujęcie).
  python -X utf8 tools/folge.py plan <ep>   sprawdza historię, ujęcia i kadry, pisze timeline.json (czas szacowany) i spis brakujących modeli; ~1 s, za darmo
  python -X utf8 tools/folge.py roh <ep>    plan + arkusz klatek z chmury (2 klatki na ujęcie, zdanie pod obrazem) → out/roh_<ep>.jpg; ok. 5 min
Po nagraniu głosu czasy liczy tools/folge_ton.py. Zasady: docs/NOWY-FORMAT/SILNIK-FOLGE.md"""
import functools, io, json, math, pathlib, struct, re, subprocess, sys, time, urllib.request, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent; SRC = ROOT / "src/videos/stadt"; FPS = 60
ZN_S, PAUZA = 22.5, .10            # tempo lektora zmierzone w E12/E13: 22,9 i 23,1 znaku/s
ORTE = "strasse arena klasse strand kirmes schulhof dach garten luft wiese zimmer laden kappe".split()
FACES = "smile grin sad evil shock angry smug wink happy cry".split()
AKT = "rufen wegfliegen ziehen schleichen rutschen lachen umdrehen hand fangen putzen giessen erschrecken jubeln festhalten".split()
KADR = {"nah": (1.95, 1.65, 1.0, 1.02, 43), "halb": (2.9, 2.6, 1.0, .92, 46), "ganz": (3.9, 3.6, 1.15, .85, 48), "total": (5.4, 5.0, 1.6, 1.05, 54), "detail": (1.35, 1.1, 0, 0, 42)}  # odległość od → do, wys. kamery, wys. celu, fov
KOPF, WYS = .924, 1.16             # środek głowy i czubek (kadrAuto.ts)
modele = lambda: {p.stem for d in ("m12", "w12") for p in (ROOT / "public/stadt" / d).glob("*.glb")}
@functools.lru_cache(None)
def masse(n):
    """wymiary modelu z GLB: (min, max)"""
    p = next(p for d in ("m12", "w12") for p in (ROOT / "public/stadt" / d).glob(n + ".glb")); b = p.read_bytes(); j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]]); A = [j["accessors"][q["attributes"]["POSITION"]] for m in j["meshes"] for q in m["primitives"]]
    return [min(a["min"][i] for a in A) for i in range(3)], [max(a["max"][i] for a in A) for i in range(3)]
def rechteck(d, K, bild, mod):
    """prostokąt rekwizytu na ekranie (x0, x1, y0, y1 w −1..1) na początku („a”) albo końcu („b”) ujęcia"""
    p = d["zu"] if bild == "b" and d.get("zu") else d["p"]; s = d.get("s", 1)
    if d["n"] == "schild": w, h = d.get("w", 1.2) / 2 + .03, d.get("h", .5) / 2 + .03; lo, hi = [-w, -h, 0], [w, h, 0]
    elif d["n"] in mod: lo, hi = masse(d["n"])
    elif d["n"].startswith("?"): w, h = d.get("w", .6), d.get("h", .5); lo, hi = [-w / 2, 0, 0], [w / 2, h, min(w, .6) / 2]
    else: return None
    R = [rzut(K[bild], K["l0"], K["fov"], [p[0] + x * s, p[1] + y * s, p[2] + hi[2] * s]) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]
    return None if min(r[2] for r in R) < .15 else (min(r[0] for r in R), max(r[0] for r in R), min(r[1] for r in R), max(r[1] for r in R))
def obsada():
    # tylko pliki, które silnik NAPRAWDĘ wczytuje (29.12: postać z innego pliku wywróciła arkusz w chmurze)
    offen, da = [SRC / "Folge.tsx"], {}
    while offen:
        p = offen.pop()
        if p in da: continue
        da[p] = p.read_text(encoding="utf-8")
        for q in re.findall(r"""(?:from|import)\s+["']\./([\w./]+)["']""", da[p]): offen += [x for x in (SRC / f"{q}.tsx", SRC / f"{q}.ts") if x.exists()]
    a = set(re.findall(r"(?<!\w)CAST\.(\w+)\s*=", "".join(da.values())))
    m = re.search(r"export const CAST[^{]*\{(.*?)\n\};", (SRC / "R6.tsx").read_text(encoding="utf-8"), re.S); return a | set(re.findall(r"^\s*(\w+):\s*\{", m.group(1), re.M))
def rzut(p, l, fov, q):
    """punkt q → (x, y) w −1..1 i głębokość; kamera w p patrzy na l"""
    v = [l[i] - p[i] for i in range(3)]; n = math.dist(p, l); f = [x / n for x in v]; r = [-f[2], 0, f[0]]; m = math.hypot(r[0], r[2]); r = [x / m for x in r]
    o = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]; d = [q[i] - p[i] for i in range(3)]; z = sum(a * b for a, b in zip(d, f)); h = math.tan(math.radians(fov) / 2)
    return sum(a * b for a, b in zip(d, r)) / (z * h * 9 / 16), sum(a * b for a, b in zip(d, o)) / (z * h), z
def szene(u, prev):
    figs = []
    for a in u.get("figuren", []):
        a = dict(a); x, *r = a.pop("wo"); a["p"] = [x, r[1] if len(r) > 1 else 0, r[0] if r else 2.0]; a.setdefault("r", 0); a.setdefault("c", "ben")
        if "face" in a: a["look"] = {**a.get("look", {}), "face": a.pop("face")}
        if isinstance(a.get("dann"), list) and isinstance(a["dann"][1], str): a["dann"] = [a["dann"][0], {"face": a["dann"][1]}]
        figs.append(a)
    k = u["kadr"]; d0, d1, ch, lh, fov = KADR[k]; dg = u.get("dinge", []); art = u.get("ruch", "push")
    if k == "detail": c = dg[0].get("zu") or dg[0]["p"]; c = [c[0], c[1] + u.get("hoch", 0), c[2]]; ch = c[1] + .06; lh = c[1]
    if k == "detail" and dg[0]["n"] == "schild": d1 = max(d1, (dg[0].get("w", 1.2) / 2 * dg[0].get("s", 1) + .04) / (.84 * math.tan(math.radians(fov) / 2) * 9 / 16)); d0 = d1 + .22  # cała tabliczka w kadrze
    if k != "detail":
        V = [a for a in figs if a["p"][2] >= max(b["p"][2] for b in figs) - .9] if figs else []; c = [sum(a["p"][0] for a in V) / len(V), 0, max(a["p"][2] for a in V)] if V else [0, 0, 1.6]
        s = max([a.get("s", 1) for a in V] or [1]) if k in ("nah", "halb") else 1; by = max([a["p"][1] for a in V] or [0]) if k in ("nah", "halb") else 0; ch, lh = ch * s + by, lh * s + by
    if "blick" in u: c = u["blick"]; ch, lh = c[1] + .1, c[1]
    if art == "zurueck": d0, d1 = d1, d0
    if art == "steht": d1 = d0
    sx = {"push": .12, "seitlich": .32}.get(art, .05); A = [c[0] + sx, ch, c[2] + d0]; B = [c[0] - (sx if art == "seitlich" else 0), ch, c[2] + (d0 if art == "seitlich" else d1)]; l = [c[0], lh, c[2]]
    return dict(ort=u["ort"], abend=u.get("abend", False), tafel=u.get("tafel") or ("" if u["ort"] == "klasse" else None), figuren=figs, dinge=[{**x, "p": list(x["p"])} for x in dg], menge=u.get("menge", []), kamera=dict(a=A, b=B, l0=l, l1=l, fov=u.get("fov", fov), art=art), capY=u.get("napis", .77 if k != "detail" else .74), plan=k == "total", kadr=k)
def napis_y(S, mod):
    """wysokość napisu, która nie zasłania tabliczki ani twarzy; brak wolnego miejsca → błąd planu"""
    K = S["kamera"]; R = [r for d in S["dinge"] if d["n"] == "schild" or d["n"].startswith("?") for b in "ab" if (r := rechteck(d, K, b, mod)) and r[0] < .9 and r[1] > -.9]
    if S["ort"] == "klasse" and S["tafel"]: R += [r for b in "ab" if (r := rechteck(dict(n="schild", p=[0, 1.99, -1.89], w=1.9, h=.7), K, b, mod))]  # napis na tablicy
    for a in S["figuren"]:
        for b in "ab":
            s = a.get("s", 1); g = a["p"]; x, y, t = rzut(K[b], K["l0"], K["fov"], [g[0], g[1] + KOPF * s, g[2]])
            if g[2] > .8 and t > .3: q = .22 * s / (t * math.tan(math.radians(K["fov"]) / 2)); R.append((x - q, x + q, y - q, y + q))
    for y in (S["capY"], .77, .72, .82, .67, .62, .24, .19):
        n = 1 - 2 * y
        if all(r[3] < n - .055 or r[2] > n + .055 for r in R): return y
    return None
def pruefe(D, L, mod, cast):
    """tani strażnik ujęć: łapie w sekundę to, co wcześniej wychodziło dopiero po renderze"""
    e, brak = [], {}
    for u, s in zip(D["ujecia"], L):
        i, S, K = u["id"], s["szene"], s["szene"]["kamera"]; sek = (s["e"] - s["s"]) / FPS; z = lambda m: e.append(f"{i}: {m}")
        if u["ort"] not in ORTE: z(f"nieznane miejsce {u['ort']}")
        if not .7 <= sek <= 3.6: z(f"trwa {sek:.1f} s (0,7–3,6); podziel albo skróć zdanie")
        if not u.get("widac"): z("brak „widac”: co dokładnie widać z tego zdania")
        if len([a for a in S["figuren"] if a["p"][2] > .8]) > 3: z("więcej niż 3 postacie z przodu")
        if len(S["dinge"]) > 6: z("więcej niż 6 rekwizytów")
        if u.get("held"): S["held"] = u["held"]; continue  # ujęcie z olbrzymem: kadr liczy scena Held
        if not S["figuren"] and not S["dinge"]: z("puste ujęcie")
        for d in S["dinge"]:
            if d["n"] not in mod and d["n"] not in ("schild", "tafel", "regal") and not d["n"].startswith("extra:"): brak.setdefault(d["n"].lstrip("?"), []).append(i)
            if not d["n"].startswith("?") and d["n"] not in mod and d["n"] not in ("schild", "tafel", "regal") and not d["n"].startswith("extra:"): z(f"nie ma modelu {d['n']} (klocek zapisuje się jako ?{d['n']})")
        for d in S["dinge"]:
            for b in "ab":
                r = rechteck(d, K, b, mod)
                if not r or r[1] < -1 or r[0] > 1: continue
                if d["n"] == "schild" and (r[0] < -1 or r[1] > 1 or r[3] > .97): z(f"tabliczka „{d.get('text')}” ucięta ({'początek' if b == 'a' else 'koniec'} ujęcia)"); break
                if S["kadr"] != "detail" and d["n"] != "pult" and d["p"][2] > .8 and (r[3] - r[2] > 1.1 or r[1] - r[0] > 2.4): z(f"rekwizyt {d['n']} zasłania kadr ({50 * (r[3] - r[2]):.0f} % wysokości)"); break
        y = napis_y(S, mod)
        if y is None: z("napis zasłania tabliczkę albo twarz, nie ma wolnego pasa")
        else: S["capY"] = y
        kpf = []
        for a in S["figuren"]:
            if "ew" not in a and a["c"] not in cast: z(f"nie ma postaci {a['c']}")
            f = a.get("look", {}).get("face"); ak = a.get("aktion"); ak = ak["name"] if isinstance(ak, dict) else ak
            if f and f not in FACES: z(f"nieznana mina {f}")
            if ak and ak not in AKT: z(f"nieznana akcja {ak}")
            sk = a.get("s", 1); g = a["p"]; x, y, t = rzut(K["b"], K["l1"], K["fov"], [g[0], g[1] + KOPF * sk, g[2]]); yo = rzut(K["b"], K["l1"], K["fov"], [g[0], g[1] + WYS * sk, g[2]])[1]; yu = rzut(K["b"], K["l1"], K["fov"], [g[0], g[1], g[2]])[1]
            geh = a.get("geh") or a.get("aktion") in ("wegfliegen", "rutschen")
            if g[2] > .8 and not geh and (abs(x) > .8 or yo > .9 or t < .3): z(f"głowa {a['c']} poza kadrem (x {x:.2f}, czubek {yo:.2f})")
            if t > .3: kpf.append((a["c"], x, y, .2 * sk / (t * math.tan(math.radians(K["fov"]) / 2)), t, (yo - yu) / 2, g[2]))
        vor = [q for q in kpf if q[6] > .8]
        if vor and S["kadr"] in ("halb", "ganz") and max(q[5] for q in vor) < (.40 if S["kadr"] == "halb" else .30): z(f"postać za mała ({100 * max(q[5] for q in vor):.0f} % wysokości kadru)")
        for n, a in enumerate(kpf):
            for b in kpf[n + 1:]:
                if abs(a[1] - b[1]) < (a[3] + b[3]) * .8 and abs(a[2] - b[2]) < (a[3] + b[3]) * .5: z(f"głowy {a[0]} i {b[0]} zachodzą na siebie")
        if S["kadr"] != "detail" and not any(a.get(q) for a in S["figuren"] for q in ("aktion", "geh", "sprung", "dann", "pose", "mv")) and not any(d.get("zu") or d.get("dreh") for d in S["dinge"]): z("nic się nie dzieje: brak akcji, miny ani ruchu rekwizytu")
    n = len(L); tot = [q["szene"]["kadr"] for q in L]
    if tot.count("total") > .3 * n: e.append(f"za dużo planów ogólnych ({tot.count('total')}/{n})")
    if len({q["szene"]["ort"] for q in L}) < 3: e.append("mniej niż 3 miejsca")
    rt = max(({"k": k, "n": len(list(g))} for k, g in __import__("itertools").groupby(L, key=lambda q: (q["szene"]["ort"], q["szene"]["kadr"]))), key=lambda q: q["n"])
    if rt["n"] > 2: e.append(f"{rt['n']} ujęcia z rzędu z tym samym miejscem i kadrem {rt['k']}")
    if D.get("person"):   # odcinek „auf dem Kopf von X”: liczby z hitów wzoru (docs/NOWY-FORMAT/WZOR-KOPF.md)
        pf = ROOT / f"folgen/personen/{D['person']['figur']}.json"; ps = json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {}
        if len(ps.get("merkmale", [])) < 6 or not ps.get("quelle"): e.append(f"B-96: brak karty postaci folgen/personen/{D['person']['figur']}.json (min. 6 cech z prawdziwego kadru)")
        if len((D.get("ziel_vergleich") or {}).get("ujecia", [])) < 3: e.append("B-98: brak porównania z filmem-wzorem (tools/ziel.py <ep> obraz=nr_ujęcia, min. 3 pary)")
        ohne = [u["id"] for u in D["ujecia"] if not u.get("wzor")]
        if ohne: e.append(f"B-100: ujęcia bez odpowiednika we wzorze (pole „wzor”: nr ujęć filmu-celu): {ohne[:8]}")
        if not ps.get("freigabe"): e.append("B-96: użytkownik nie zatwierdził jeszcze wyglądu postaci (pole „freigabe”: data)")
        O = [u for u in D["ujecia"] if u.get("orig") and "_" not in u["id"]]; txt = " ".join(u["text"] for u in D["ujecia"]).lower(); dl = L[-1]["e"] / FPS
        if len(O) < 7: e.append(f"B-94: tylko {len(O)} oryginalnych wypowiedzi (min. 7)")
        if len({u["orig"] for u in O[:-1]}) < len(O) - 1: e.append("B-94: ta sama wypowiedź dwa razy (wolno tylko powtórzyć pierwszą na końcu)")
        t1 = next((q["s"] / FPS for q in L if O and q["id"] == O[0]["id"]), 99)
        if t1 > 4: e.append(f"B-94: pierwszy klip dopiero w {t1:.1f} s (max 4)")
        if "folgt" not in txt and "abonniert" not in txt: e.append("B-94: brak zdania „jeder, der mir folgt, wird Einwohner”")
        if not D["ujecia"][-1].get("orig"): e.append("B-94: ostatnie zdanie musi należeć do osoby (oryginalny klip)")
        if (h := sum(bool(q["szene"].get("held")) or any(a["c"] == D["person"]["figur"] for a in q["szene"]["figuren"]) for q in L)) < .4 * n: e.append(f"B-94: osoba widoczna w {h}/{n} ujęć (min. 40 %)")
    if tot[0] == "detail" and not D["ujecia"][0].get("figuren"): e.append("pierwsze ujęcie bez człowieka")
    return e, brak
ZITATE = pathlib.Path.home() / "tiktok-ref/zitate"
def klip(name):
    """oryginalna wypowiedź „konto/nazwa” z tools/zitate.py → długość w sekundach; samo nagranie zostaje na dysku, do repo trafia tylko gotowy miks"""
    import wave
    f = ZITATE / f"{name}.wav"
    if not f.exists(): sys.exit(f"brak klipu {name} — najpierw tools/zitate.py schnitt")
    with wave.open(str(f)) as w: return w.getnframes() / w.getframerate()
def skrypt(D):
    h = D["historia"]; o = [f"POMYSL: {h['pomysl']}/10", f"CEL: {h['cel']}", f"STAWKA: {h['stawka']}", *[f"PROBA: {p}" for p in h["proby"]], f"ZWROT: {h['zwrot']}", *[f"KROK: {k}" for k in h["kroki"]], *([f"MEM: {h['mem']}"] if h.get("mem") else [])]
    return "\n".join([u["text"] for u in D["ujecia"]] + o) + "\n"
def plan(ep):
    D = json.loads((ROOT / f"folgen/{ep}.json").read_text(encoding="utf-8")); P = ROOT / "public/stadt" / ep; P.mkdir(parents=True, exist_ok=True); vo = P / "vo.json"; V = {x["key"]: x for x in json.loads(vo.read_text(encoding="utf-8"))} if vo.exists() else {}
    ids = [u["id"] for u in D["ujecia"]]; assert len(set(ids)) == len(ids), "powtórzone id ujęcia"
    t, L, lines, UJ = 0.0, [], [], []; echt = all(u.get("orig") or i in V and V[i]["text"] == u["text"] for i, u in zip(ids, D["ujecia"]))
    for u in D["ujecia"]:
        W = u["text"].split(); s0 = t
        og = u.get("orig")   # oryginalny klip: „woerter” = [[od, do], …] w sekundach od początku klipu, po jednym na słowo napisu
        if og:
            dur = klip(og); ws = [(a + t, b + t) for a, b in u.get("woerter", [])]; assert not ws or len(ws) == len(W), f"{u['id']}: {len(ws)} czasów na {len(W)} słów"
            if not ws: ges = sum(len(w) + 1 for w in W); c = [sum(len(w) + 1 for w in W[:n]) / ges * dur for n in range(len(W) + 1)]; ws = [(a + t, b + t) for a, b in zip(c, c[1:])]
        elif echt: v = V[u["id"]]; ws = [(w["s"] + t, w["e"] + t) for w in v["words"]]; dur = v["dur"]
        else:
            dur = len(u["text"]) / ZN_S; ges = sum(len(w) + 1 for w in W); q = t; ws = []
            for w in W: d = dur * (len(w) + 1) / ges; ws.append((q, q + d * .95)); q += d
        lines.append(dict(line=len(lines) + 1, art="orig" if og else "lektor", key=u["id"], file=f"orig:{og}" if og else V[u["id"]]["file"] if echt else None, s=round(t * FPS), e=round((t + dur) * FPS), words=[dict(t=w, s=round(a * FPS), e=round(b * FPS)) for w, (a, b) in zip(W, ws)]))
        t += dur + u.get("pauza", PAUZA)
        # "schnitt": [{"ab": numer słowa od 0, "widac": …, zmienione pola}] = następne ujęcie w tym samym zdaniu; reszta pól zostaje z ujęcia przed cięciem
        teile = [(s0, u)]
        for c in u.get("schnitt", []): teile.append((ws[c["ab"]][0] - .03, {**{k: v for k, v in teile[-1][1].items() if k not in ("schnitt", "widac", "ruch", "blick", "hoch", "fov")}, **c, "id": f"{u['id']}_{len(teile) + 1}"}))
        for k, (a, q) in enumerate(teile): UJ.append(q); L.append(dict(id=q["id"], line=len(lines), s=round(a * FPS), e=round((teile[k + 1][0] if k + 1 < len(teile) else t) * FPS), szene=szene(q, None)))
    e, brak = pruefe({**D, "ujecia": UJ}, L, modele(), obsada()); sr = L[-1]["e"] / FPS / len(L)
    if sr > 1.4: lg = sorted(L, key=lambda q: q["s"] - q["e"])[:6]; e.append(f"B-12: średnie ujęcie {sr:.2f} s (max 1,40); dodaj „schnitt” w: " + ", ".join(f"{q['id']} {(q['e'] - q['s']) / FPS:.1f} s" for q in lg))
    alt = json.loads((P / "timeline.json").read_text(encoding="utf-8")) if (P / "timeline.json").exists() else {}
    T = dict(fps=FPS, frames=L[-1]["e"], roh=not echt, ohne_ruf=not D["historia"].get("mem"), audio=alt.get("audio") if echt else None, lines=lines, shots=L, sfx=alt.get("sfx", []) if echt else [], brak=brak)
    (P / "timeline.json").write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf-8"); (P / "script.txt").write_text(skrypt(D), encoding="utf-8")
    alle = sorted(p.parent.name for p in (ROOT / "public/stadt").glob("*/timeline.json") if '"szene"' in p.read_text(encoding="utf-8"))
    (SRC / "folgen.ts").write_text("// pisze tools/folge.py — nie edytować\n" + "".join(f'import {x} from "../../../public/stadt/{x}/timeline.json";\n' for x in alle) + "export const FOLGEN: Record<string, any> = { " + ", ".join(alle) + " };\n", encoding="utf-8")
    h = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/hit_check.py"), str(P / "script.txt")], capture_output=True, text=True, encoding="utf-8"); sek = L[-1]["e"] / FPS
    print(f"{ep}: {len(L)} ujęć, {sek:.1f} s ({'prawdziwy głos' if echt else 'czas szacowany'}), miejsca: {', '.join(sorted({q['szene']['ort'] for q in L}))}")
    for l in h.stdout.splitlines():
        if l.startswith("FAIL"): e.append("historia: " + l[5:])
    if h.returncode and not any(x.startswith("historia") for x in e): e.append("hit_check: " + (h.stdout + h.stderr)[-200:])
    if not 62 <= sek <= 95: e.append(f"B-92: długość {sek:.0f} s; TikTok płaci tylko za filmy dłuższe niż 60 s (cel 62–95)")
    print("Modele do zrobienia: " + (", ".join(f"{k} ({', '.join(v)})" for k, v in brak.items()) or "żadne")); [print("BŁĄD " + x) for x in e]; print("PLAN OK" if not e else f"PLAN: {len(e)} błędów"); return {**D, "ujecia": [{**q, "text": q["text"] if "_" not in q["id"] else "↳ " + q["widac"]} for q in UJ]}, T, e
def api(p, roh=False):
    T = re.search(r"password=(.+)", subprocess.run(["git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n", capture_output=True, text=True, cwd=ROOT).stdout).group(1).strip()
    r = urllib.request.Request(p if p.startswith("http") else "https://api.github.com/repos/andyheree-design/stadt-cloud/" + p, headers={"Authorization": f"Bearer {T}"}); r.add_unredirected_header("Authorization", f"Bearer {T}"); r.headers.pop("Authorization", None)
    d = urllib.request.urlopen(r, timeout=60).read(); return d if roh else json.loads(d)
def roh(ep):
    from PIL import Image, ImageDraw, ImageFont
    D, T, e = plan(ep)
    if e and "--trotzdem" not in sys.argv: sys.exit("Najpierw popraw plan (albo --trotzdem).")
    kl = {q["id"]: (round(q["s"] + .22 * (q["e"] - q["s"])), round(q["s"] + .9 * (q["e"] - q["s"]))) for q in T["shots"]}; comp = "Stadt" + ep[0].upper() + ep[1:]
    if "--bild" not in sys.argv:
        (ROOT / "stills.json").write_text(json.dumps({"comps": [f"{comp}@{f}" for ab in kl.values() for f in ab], "weiter": True, "try": int(time.time())}), encoding="utf-8")
        g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip(); assert g("branch", "--show-current") == "main", "arkusz rusza tylko z gałęzi main"
        g("add", "folgen", f"public/stadt/{ep}", "src/videos/stadt", "cloud/Root.tsx", "src/Root.tsx", "stills.json", "tools"); g("commit", "-qm", f"{ep}: szkic (arkusz klatek)"); g("push", "-q"); sha = g("rev-parse", "HEAD"); t0 = time.time(); r = None
        while time.time() - t0 < 1500:
            time.sleep(12); q = api(f"actions/workflows/stills.yml/runs?head_sha={sha}&per_page=1")["workflow_runs"]; r = q[0] if q else None
            if r and r["status"] == "completed": break
        assert r and r["status"] == "completed", "arkusz nie skończył się w 25 min"; Z = ROOT / f"out/roh/{ep}"; Z.mkdir(parents=True, exist_ok=True); [p.unlink() for p in Z.glob("*.*")]
        for a in api(f"actions/runs/{r['id']}/artifacts")["artifacts"]:
            if a["name"].startswith("stills_"): zipfile.ZipFile(io.BytesIO(api(a["archive_download_url"], True))).extractall(Z)
        print(f"chmura: {r['conclusion']}, {(time.time() - t0) / 60:.1f} min")
        if r["conclusion"] != "success":
            for j in api(f"actions/runs/{r['id']}/jobs")["jobs"]:
                if j["conclusion"] == "failure": print(j["name"], "|", " | ".join(x[29:240] for x in api(f"actions/jobs/{j['id']}/logs", True).decode("utf-8", "replace").splitlines() if "Error" in x or "##[error]" in x)[:700]); break
            sys.exit("Szkic nie powstał — przyczyna wyżej.")
    Z = ROOT / f"out/roh/{ep}"; w, h, th, sp = 150, 267, 62, 5; F = ImageFont.truetype("arial.ttf", 13); n = len(kl); B = Image.new("RGB", (sp * (2 * w + 10), -(-n // sp) * (h + th)), "white"); d = ImageDraw.Draw(B); fehlt, starr = [], []
    for i, (q, u) in enumerate(zip(T["shots"], D["ujecia"])):
        x, y = i % sp * (2 * w + 10), i // sp * (h + th); im = []
        for k, f in enumerate(kl[q["id"]]):
            p = Z / f"{comp}_{f}.png"
            if not p.exists(): fehlt.append(f"{q['id']}@{f}"); continue
            m = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS); im.append(m); B.paste(m, (x + k * w, y))
        if len(im) == 2:
            a, b = (list(m.resize((27, 36)).convert("L").getdata()) for m in im); 
            if sum(abs(p - r) for p, r in zip(a, b)) / len(a) < 2: starr.append(q["id"])
        z, zeile = [], ""
        for wd in f"{i + 1}. {q['id']}: {u['text']}".split():
            if d.textlength(zeile + " " + wd, F) > 2 * w - 6: z.append(zeile); zeile = wd
            else: zeile = (zeile + " " + wd).strip()
        d.text((x + 4, y + h + 3), "\n".join(z + [zeile]), fill="black", font=F)
    out = ROOT / f"out/roh_{ep}.jpg"; B.save(out, quality=85); print(out); [print("BŁĄD klatki", p.stem, "|", p.read_text(encoding="utf-8")) for p in Z.glob("*.txt")]; print("brak klatek:", fehlt or "0", "| ujęcia prawie nieruchome:", starr or "0"); sys.exit(bool(fehlt))
if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("plan", "roh"): sys.exit(__doc__)
    if sys.argv[1] == "plan": sys.exit(bool(plan(sys.argv[2])[2]))
    roh(sys.argv[2])
