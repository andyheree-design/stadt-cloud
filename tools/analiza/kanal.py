#!/usr/bin/env python3
"""PRZEPIS KANAŁU: co odróżnia hity od wpadek tego samego twórcy. Najpierw to, dopiero potem wygląd (29.12: Ronaldo skopiował wygląd wzoru, a nie to, dlaczego ludzie go wysyłają).
python -X utf8 tools/analiza/kanal.py https://www.tiktok.com/@kanal [ile=8]   → ~/tiktok-ref/<kanał>/przepis.md: tabela + pełne teksty hitów i wpadek
Napisy bierze gotowe z TikToka (sekundy zamiast minut); brak napisów → tools/analiza/mowa.py."""
import sys, json, subprocess, pathlib, re, glob, statistics as st, datetime as dt
U = sys.argv[1].rstrip("/"); N = int(sys.argv[2]) if len(sys.argv) > 2 else 8; K = U.split("@")[-1].split("/")[0]; Z = pathlib.Path.home() / "tiktok-ref" / K; Z.mkdir(parents=True, exist_ok=True)
Y = [sys.executable, "-m", "yt_dlp", "-q", "--no-warnings"]
r = subprocess.run(Y + [U, "--flat-playlist", "--playlist-end", "200", "-J"], capture_output=True); E = json.loads(r.stdout)["entries"]
F = [dict(id=e["id"], v=e.get("view_count") or 0, l=e.get("like_count") or 0, s=e.get("repost_count") or 0, c=e.get("comment_count") or 0, d=e.get("duration") or 0, t=e.get("title") or "", u=dt.datetime.fromtimestamp(e["timestamp"]).strftime("%d.%m") if e.get("timestamp") else "?", alt=(dt.datetime.now().timestamp() - e["timestamp"]) / 3600 if e.get("timestamp") else 999) for e in E]
R = sorted([f for f in F if f["alt"] > 48], key=lambda f: -f["v"])  # młodszych niż 48 h nie porównujemy
if len(R) < 2 * N: N = len(R) // 2
H, W = R[:N], R[-N:]
def text(f):
    p = Z / f["id"]
    if not glob.glob(str(p) + "*.vtt"): subprocess.run(Y + ["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "de.*,deu.*,ger.*", "-o", str(p) + ".%(ext)s", f"{U}/video/{f['id']}"], capture_output=True)
    q = glob.glob(str(p) + "*.vtt")
    return " ".join(l.strip() for l in open(q[0], encoding="utf-8") if l.strip() and not re.match(r"^(WEBVTT|\d+$|[\d:.,]+ -->)", l.strip())) if q else "(brak napisów: mowa.py)"
m = lambda g, k: st.median(x[k] for x in g); q = lambda g, k: 100 * st.median(x[k] / max(1, x["v"]) for x in g)
O = [f"# Przepis kanału @{K}", f"{len(F)} filmów, porównane {N} najlepszych i {N} najsłabszych (starsze niż 48 h).", "", "| | hity | wpadki |", "|---|---|---|", f"| wyświetlenia (mediana) | {m(H, 'v'):.0f} | {m(W, 'v'):.0f} |", f"| udostępnienia / wyśw. | {q(H, 's'):.1f} % | {q(W, 's'):.1f} % |", f"| polubienia / wyśw. | {q(H, 'l'):.1f} % | {q(W, 'l'):.1f} % |", f"| długość | {m(H, 'd'):.0f} s | {m(W, 'd'):.0f} s |", "", "Pytania do tekstów: kto mówi (lektor czy oryginalne wypowiedzi)? kogo widz już zna? co jest w KAŻDYM hicie i w ŻADNEJ wpadce? kiedy pada prośba o obserwację? co jest ostatnim zdaniem?", ""]
for n, g in (("HITY", H), ("WPADKI", W)):
    O.append(f"## {n}"); O += [f"**{f['v']} wyśw. · {f['s']} udost. · {f['d']} s · {f['u']} · {f['t'][:90]}** ({f['id']})\n\n{text(f)}\n" for f in g]
(Z / "przepis.md").write_text("\n".join(O), encoding="utf-8"); print("\n".join(O[:9])); print(Z / "przepis.md")
