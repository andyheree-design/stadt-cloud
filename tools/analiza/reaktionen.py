#!/usr/bin/env python3
"""Co wywołuje komentarze i polubienia: hity i wpadki z korpusu (te same teksty co autor.py). python -X utf8 tools/analiza/reaktionen.py → out/reakcje/filme.json. Ok. 1 min."""
import subprocess, sys, json, pathlib, concurrent.futures as c, statistics as st
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "tools")); import autor; sys.stdout.reconfigure(encoding="utf-8")
H = autor.K if (autor.K / "alle.json").exists() else autor.A; X = [x for x in json.loads((H / "alle.json").read_text(encoding="utf-8")) if x.get("i")]
def vid(x):
    try: r = subprocess.run([sys.executable, "-X", "utf8", "-m", "yt_dlp", "-q", "--no-warnings", "--skip-download", "--print", "%(view_count)s\t%(like_count)s\t%(comment_count)s\t%(description).200s", "https://www.youtube.com/watch?v=" + x["i"]], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=40).stdout.strip().split("\t")
    except Exception: return None
    n = lambda v: int(v) if v.isdigit() else 0
    return dict(k=x["k"], i=x["i"], t=x["t"], v=n(r[0]), l=n(r[1]), c=n(r[2]), d=" ".join(r[3].split()), ende=x["txt"][-170:]) if len(r) > 3 and n(r[0]) else None
G = {}; [G.setdefault(x["k"], []).append(x) for x in X]; W = [y for g in G.values() for y in sorted(g, key=lambda x: -int(x["v"]))[:8]]
with c.ThreadPoolExecutor(8) as e: F = [x for x in e.map(vid, W) if x]
O = R / "out/reakcje"; O.mkdir(exist_ok=True); (O / "filme.json").write_text(json.dumps(F, ensure_ascii=False), encoding="utf-8"); print(len(W), "wybranych", len(F), "zmierzonych")
q = lambda x: 1e4 * x["c"] / x["v"]
for k in G: L = [x for x in F if x["k"] == k]; L and print(f"{k}: mediana {st.median(map(q, L)):.1f} kom/10 tys., {100 * st.median(x['l'] / x['v'] for x in L):.1f} % lajków (n={len(L)})")
for x in sorted(F, key=q, reverse=True)[:14] + sorted(F, key=q)[:5]: print(f"{q(x):5.1f} | {100 * x['l'] / x['v']:.1f}% | {x['v']} | {x['k']} | {x['t'][:60]} | …{x['ende'][-120:]} | {x['d'][:90]}")
