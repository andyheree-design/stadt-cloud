#!/usr/bin/env python3
# B-47: "Huss" musi byc slyszalny JUZ W MIKSIE, przed renderem (ten sam test co bramka). Tylko w chmurze. Uzycie: huss_check.py e09
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stadt_gate as g
ep = sys.argv[1]; d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "stadt", ep); p = os.path.join(d, "mix.wav")
# okno = tylko sam refren z timeline, min. 2x "Huss" (samo "Haus" z lektora to falszywe trafienie, E08 x2c:0.3)
T = json.load(open(os.path.join(d, "timeline.json"), encoding="utf-8")); C = T.get("chant")
if C:  # odcinek z wlasnym okrzykiem zamiast Huss: tak samo min. 2 trafienia w oknie samego okrzyku, w pierwszych 8 s i w ostatnich 10 s
    F, wynik = T["fps"], []
    for nr, slowo, ok in ((0, C["start"], lambda l: l["s"] / F <= 8), (-1, C["final"], lambda l: l["s"] / F >= T["frames"] / F - 10)):
        L = [l for l in g.chant_linie(T, slowo) if ok(l)]; l = L[nr] if L else None
        if l and slowo in T.get("klang", {}):  # E13: „SIUUU” to okrzyk, nie słowo: zamiast Whispera zgodność fali z oryginalną próbką, kontrola na wszystkich kwestiach lektora
            r = g.klang(p, T, l); print(f"KLANG {slowo} @{l['s'] / F:.2f} s: zgodność {r[0]:.2f} (min. {g.KLANG_MIN}), lektor najwyżej {r[1]:.2f}"); wynik.append(g.klang_ok(r)); continue
        wynik.append(l and g.slychac(p, l["s"] / F, l["e"] / F, g.wzorzec(slowo), 1 if " " in slowo else 2, ("small", "medium"))); print(f"CHANT {slowo}: {wynik[-1]}")
        if " " in slowo:  # kontrola: w kwestii lektora słowo-klucz NIE może zostać wykryte, inaczej test nic nie znaczy
            k = next(x for x in T["lines"] if x["art"] == "lektor" and x["s"] / F > 3); falsz = g.slychac(p, k["s"] / F, k["e"] / F, g.wzorzec(slowo), 1, ("small",)); print(f"  kontrola @{k['s'] / F:.2f} s: {falsz}"); wynik.append(not falsz)
    for l in g.chant_linie(T, C["start"]) + g.chant_linie(T, C["final"]):  # diagnoza: co słyszy Whisper przy każdym okrzyku (nie wpływa na wynik)
        s, e = l["s"] / F, l["e"] / F; print(f"  słychać @{s:.2f} s:", [" ".join(x.text for x in g._model("small").transcribe(g.pcm(p, max(0, s - o), e - s + o + .2), language="de", beam_size=1, vad_filter=False, condition_on_previous_text=False)[0]).strip() for o in (.4, 0.0)], flush=True)
    if not all(wynik): print("BŁĄD B-47: okrzyk niesłyszalny w miksie"); sys.exit(1)
    open(os.path.join(d, "huss_ok.txt"), "w").write(hashlib.sha256(open(p, "rb").read()).hexdigest()); sys.exit(0)
H = [l for l in T["lines"] if "huss" in l["file"].rsplit("/", 1)[-1]]
assert len(H) >= 2, "brak dwoch refrenow Huss w timeline"
def hear(l):
    s, e = l["s"] / T["fps"], l["e"] / T["fps"]
    for mid in ("small", "medium"):
        for o in (0.4, 0.15, 0.0):
            segs, _ = g._model(mid).transcribe(g.pcm(p, max(0, s - o), e - s + o + 0.2), language="de", beam_size=1, vad_filter=False, condition_on_previous_text=False)
            t = " ".join(x.text for x in segs).strip()
            if len(g.HUSS.findall(t)) >= 2: return t
    return None
a, b = hear(H[0]), hear(H[-1])
print(f"HUSS start: {a}  puenta: {b}")
if not (a and b): print("BŁĄD B-47: Huss niesłyszalny w miksie"); sys.exit(1)
open(os.path.join(d, "huss_ok.txt"), "w").write(hashlib.sha256(open(p, "rb").read()).hexdigest())
