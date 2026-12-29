"""Cechy ZDAŃ a wyświetlenia (rangi wewnątrz kanału, test permutacyjny). python -X utf8 zdania.py <katalog z alle.json i slepy.json>"""
import json, re, sys, random, statistics as st, pathlib
H = pathlib.Path(sys.argv[1]); D = [dict(k=x["k"], v=int(x["v"]), t=x["txt"]) for x in json.loads((H / "alle.json").read_text(encoding="utf-8"))] + [dict(k=x["k"], v=int(x["v"]), t=x["x"]) for x in json.loads((H / "slepy.json").read_text(encoding="utf-8"))]
ZAHL = r"\b(\d[\d.:]*|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|hundert|tausend|million\w*|milliarde\w*)\b"
STOP = set("dieser stadt nicht haben meine meinen einen einer einem wieder immer jeder jeden jetzt dann aber auch noch nach über unter wenn keiner alles alle sich wird werden wurde waren hatte habe sind eine mein kann mehr ganz ganze einfach plötzlich sagt gesagt".split())
W = lambda t: re.findall(r"[\wäöüß]+", t.lower()); S = lambda t: [x for x in re.split(r"(?<=[.!?])\s+", t) if W(x)]
def cechy(t):
    w = W(t); s = S(t); n = len(w); d = n // 3; inh = lambda q: {x[:6] for x in q if len(x) > 4 and x not in STOP}; a, b = inh(w[:d]), inh(w[-d:]); ich = next((i / n for i, x in enumerate(w) if x in ("ich", "mein", "meine", "mir", "mich")), 1)
    p = lambda r: 100 * len(re.findall(r, t.lower())) / n
    return {"liczby/100 słów": p(ZAHL), "powrót szczegółów bez słów zasady": (lambda r: len((a - r) & (b - r)) / max(1, len(b - r)))(inh(W(re.split(r"[.!?]", t.strip())[0]))), "zegar (godzina, sekundy)": p(r"\d+:\d\d|\d+ uhr|mitternacht|sekunden|minuten"), "powrót szczegółów z początku na końcu": len(a & b) / max(1, len(b)), "aber/doch/plötzlich": p(r"\b(aber|doch|plötzlich|trotzdem|auf einmal)\b"), "also/deshalb/darum": p(r"\b(also|deshalb|darum|deswegen|seitdem)\b"), "mediana słów w zdaniu": st.median(len(W(x)) for x in s), "zdania ≤3 słów (%)": 100 * sum(len(W(x)) <= 3 for x in s) / len(s), "pytania": 100 * t.count("?") / len(s), "„ich” wcześnie (−)": -ich, "różnorodność słów": len(set(w)) / n ** .5, "ich wollte/will/brauch": float(bool(re.search(r"\b(ich|wir) (wollte|will|brauch\w*|muss\w*)\b|\bwollte ich\b|\bbrauche ich\b", " ".join(w[:n // 2]))))}
def rangi(a): o = sorted(a); return [(o.index(x) + (o.count(x) - 1) / 2) / max(1, len(a) - 1) for x in a]
def r(a, b): ma, mb = st.mean(a), st.mean(b); x = sum((p - ma) * (q - mb) for p, q in zip(a, b)); y = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** .5; return x / y if y else 0
G = {}; [G.setdefault(x["k"], []).append(x) for x in D]; C = {k: [cechy(x["t"]) for x in g] for k, g in G.items()}; random.seed(3); print(len(D), "filmów,", len(G), "kanałów")
for c in next(iter(C.values()))[0]:
    A, B, per = [], [], []
    for k in G: a, b = rangi([q[c] for q in C[k]]), rangi([x["v"] for x in G[k]]); A.append(a); B.append(b); per.append(r(a, b))
    f = lambda A: r(sum(A, []), sum(B, [])); w = f(A); p = sum(abs(f([random.sample(a, len(a)) for a in A])) >= abs(w) for _ in range(1000)) / 1000
    print(f"{c:40s} r={w:+.2f} p={p:.3f} | zgodnych kanałów {sum((q > 0) == (w > 0) for q in per)}/{len(G)}")
