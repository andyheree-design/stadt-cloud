#!/usr/bin/env python3
"""Redaktor scenariusza: porównuje tekst z 149 filmami konkurencji (hity i wpadki) i wskazuje słabe miejsca. DORADZA, nie blokuje (wyjątek: skopiowane zdania).
python -X utf8 tools/autor.py <script.txt>      Kalibracja 29.12.2026: tools/analiza/zdania.py"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from hit_check import tekst, slowa
K = pathlib.Path(__file__).resolve().parent.parent / "out/korpus"; A = pathlib.Path.home() / "JARVIS-STUDIO/docs/NOWY-FORMAT/ref-pomiar/hity-2026-12-29"
STOP = set("dieser stadt nicht haben meine meinen einen einer einem wieder immer jeder jeden jetzt dann aber auch noch nach über unter wenn keiner alles alle sich wird werden wurde waren hatte habe sind eine mein kann mehr ganz ganze einfach plötzlich sagt gesagt".split())
ZAHL = re.compile(r"\b(\d[\d.:]*|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|\w*zehn|\w*zig|hundert|tausend|million\w*|milliarde\w*)\b", re.I)
inh = lambda w: {x[:6] for x in w if len(x) > 4 and x not in STOP}
def miary(t):
    w = slowa(t); d = len(w) // 3; r = inh(slowa(re.split(r"[.!?]", t.strip())[0])); b = inh(w[-d:]) - r  # słowa zasady odpadają: powtórzony refren to nie powrót szczegółu
    return 100 * len((inh(w[:d]) - r) & b) / max(1, len(b)), 100 * len(ZAHL.findall(t)) / len(w)
def korpus():
    H = K if (K / "alle.json").exists() else A; return [dict(k=x["k"], v=int(x["v"]), t=x.get("txt") or x["x"]) for f in ("alle.json", "slepy.json") for x in json.loads((H / f).read_text(encoding="utf-8"))]
def main(p):
    t = tekst(pathlib.Path(p).read_text(encoding="utf-8")); C = korpus(); w = slowa(t); z = [l.strip() for l in t.splitlines() if l.strip()]; M = [miary(x["t"]) for x in C]; m = miary(t); G = {}
    for x, q in zip(C, M): G.setdefault(x["k"], []).append((x["v"], q))
    hit = [q for g in G.values() for _, q in sorted(g, key=lambda y: -y[0])[:max(3, len(g) // 3)]]; med = lambda i: sorted(q[i] for q in hit)[len(hit) // 2]
    print(f"{len(w)} słów, ok. {len(t) / 22.5:.0f} s")
    for i, n in enumerate(("powrót szczegółów z początku w finale", "liczby na 100 słów")):
        rg = 100 * sum(q[i] < m[i] for q in M) / len(M); print(f"{'OK   ' if m[i] >= med(i) else 'SŁABO'} {n}: {m[i]:.0f} (typowy hit {med(i):.0f}; więcej niż {rg:.0f} % ze 149 filmów)")
    d = len(w) // 3; r0 = inh(slowa(re.split(r"[.!?]", t.strip())[0])); a, b = inh(w[:d]) - r0, inh(w[-d:]); print("      wraca: " + (", ".join(sorted(a & b)) or "nic") + " | porzucone z początku: " + (", ".join(sorted(a - inh(w[d:]))) or "nic"))
    pust = [l for l in z if not ZAHL.search(l) and not re.search(r"\b[A-ZÄÖÜ][a-zäöüß]{2,}", " ".join(l.split()[1:]))]; print(f"{'OK   ' if len(pust) <= .3 * len(z) else 'SŁABO'} zdania bez rzeczy, osoby i liczby: {len(pust)}/{len(z)}" + ("".join("\n      · " + l for l in pust)))
    lang = [l for l in re.split(r"(?<=[.!?])\s+", " ".join(z)) if len(slowa(l)) > 14]; print("SŁABO za długie zdania: " + " | ".join(lang) if lang else "OK    długość zdań")
    g = lambda s, n: {tuple(s[i:i + n]) for i in range(len(s) - n + 1)}; fremd = [(" ".join(q), x["k"]) for x in C for q in g(w, 6) & g(slowa(x["t"]), 6) if q[:3] != ("in", "dieser", "stadt")]
    print("BŁĄD  zdanie z cudzego filmu: " + "; ".join(f"„{q}” ({k})" for q, k in fremd[:5]) if fremd else "OK    nic skopiowanego (6 słów z rzędu)"); return bool(fremd)
if __name__ == "__main__": sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
