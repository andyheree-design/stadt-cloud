#!/usr/bin/env python3
"""B-89: strażnik historii od E14 (zastępuje story_check.py, którego nie przechodził ŻADEN z 32 hitów; pomiar 29.12.2026).
Pilnuje sensu, nie szablonu. Plik: jedno zdanie na linię + opis historii cytatami z tekstu:
  POMYSL: 9/10            ocena pomysłu (karta w skillu stadt-regie), min. 8
  CEL: cytat              czego „ich” chce; najpóźniej w 40 % tekstu
  STAWKA: cytat           co straci albo zyska
  PROBA: cytat            min. 2, po kolei, każda się nie udaje albo pogarsza sprawę
  ZWROT: cytat            60–97 % tekstu, wynika z zasady
  KROK: ALE … / DLATEGO … min. 4; sceny łączy skutek, nie „a potem”
  SKRESLONE: cytat        min. 3 najsłabsze zdania wyrzucone po redakcji (B-120 ×2); nie może ich być w tekście
  MEM: słowo              tylko jeśli jest; najwyżej 2 razy
Użycie: python -X utf8 tools/hit_check.py script.txt [katalog starych scenariuszy]"""
import re, sys, pathlib
META = re.compile(r"^(POMYSL|CEL|STAWKA|PROBA|ZWROT|KROK|MEM|SKRESLONE|#)\b", re.I); W = re.compile(r"[\wÄÖÜäöüß]+")
SZABLON = re.compile(r"da wurde mir klar|da verstand ich|da merkte ich", re.I)
slowa = lambda t: [x.lower() for x in W.findall(t)]
def tekst(t): return "\n".join(l for l in t.splitlines() if l.strip() and not META.match(l) and not re.match(r"^(PLANT|TWIST|LOVED|TWIST_AT)\b", l))
def gdzie(sl, cytat):
    c = slowa(cytat); n = len(c)
    return next((100 * i / len(sl) for i in range(len(sl) - n + 1) if n and sl[i:i + n] == c), None)
def z_tekstu(t):
    """Część bez opisu, skalibrowana na 96 filmach."""
    sl = slowa(t); r = []
    r.append(("zasada od pierwszych słów", bool(re.search(r"in (dieser|meiner) (stadt|welt)", " ".join(sl[:14]))), " ".join(sl[:14])))
    m = SZABLON.search(t); r.append(("bez szablonowych zdań", not m, m.group(0) if m else "ok"))
    ich = next((100 * i / len(sl) for i, x in enumerate(sl) if x in ("ich", "mein", "meine", "meinen", "mir", "mich")), 999)
    r.append(("„ich” w pierwszych 45 %", ich <= 45, f"{ich:.0f} %")); return r
def z_opisu(t):
    pole = lambda k: [l.split(":", 1)[1].strip() for l in t.splitlines() if re.match(rf"^{k}\s*:", l, re.I)]
    sl = slowa(tekst(t)); r = []; p = re.search(r"\d+", (pole("POMYSL") or [""])[0])
    r.append(("ocena pomysłu ≥8/10", bool(p) and 8 <= int(p.group()) <= 10, p.group() if p else "brak POMYSL:"))
    def poz(k, a, b, opis):
        c = pole(k); x = gdzie(sl, c[0]) if c else None
        r.append((opis, x is not None and a <= x <= b, f"brak {k}:" if not c else "cytatu nie ma w tekście" if x is None else f"{x:.0f} % (ma być {a}–{b})")); return x
    cel = poz("CEL", 0, 40, "cel bohatera"); poz("STAWKA", 0, 75, "stawka"); zw = poz("ZWROT", 60, 97, "zwrot")
    pr = [gdzie(sl, c) for c in pole("PROBA")]; ok = len(pr) >= 2 and None not in pr and pr == sorted(pr) and cel is not None and pr[0] >= cel and (zw is None or pr[-1] <= zw)
    r.append(("≥2 próby między celem a zwrotem", ok, f"pozycje {[None if x is None else round(x) for x in pr]}"))
    k = pole("KROK"); zle = [x for x in k if not re.match(r"(ALE|DLATEGO)\b", x)]
    r.append(("≥4 kroki ALE/DLATEGO", len(k) >= 4 and not zle, f"{len(k)} kroków" + (f", zły: {zle[0][:40]}" if zle else "")))
    sk = pole("SKRESLONE"); wr = [x for x in sk if gdzie(sl, x) is not None]; r.append(("≥3 słabe zdania wyrzucone (B-120)", len(set(sk)) >= 3 and not wr, f"{len(set(sk))} skreślonych" + (f", nadal w tekście: {wr[0]}" if wr else "")))
    for m in pole("MEM"):
        c = slowa(m); n = sum(sl[i:i + len(c)] == c for i in range(len(sl))) if c else 0
        r.append((f"mem „{m}” najwyżej 2×", 1 <= n <= 2, f"{n}×"))
    return r
def powtorki(t, stare):
    """Całe zwroty z naszych poprzednich odcinków (poza zasadą „In dieser Stadt”)."""
    g = lambda s: {tuple(s[i:i + 4]) for i in range(len(s) - 3)}; moje = g(slowa(tekst(t))); wsp = set()
    for q in stare: wsp |= moje & g(slowa(tekst(q)))
    wsp = {x for x in wsp if "stadt" not in x}; return [("bez zwrotów ze starych odcinków", len(wsp) <= 2, "; ".join(" ".join(x) for x in list(wsp)[:4]) or "ok")]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); f = pathlib.Path(sys.argv[1]).resolve(); t = f.read_text(encoding="utf-8")
    kat = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else f.parent.parent
    stare = [q.read_text(encoding="utf-8") for q in kat.glob("*/script.txt") if q.resolve().parent != f.parent and re.fullmatch(r"e\d\d", q.parent.name)]  # tylko opublikowane odcinki, nie szkice test1, test2
    res = z_tekstu(tekst(t)) + z_opisu(t) + powtorki(t, stare); n = sum(not ok for _, ok, _ in res)
    for a, ok, c in res: print("PASS" if ok else "FAIL", f"{a}: {c}")
    print(f"\n{n} FAIL"); sys.exit(bool(n))
