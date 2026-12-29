#!/usr/bin/env python3
"""BANK CYTATÓW: prawdziwe wypowiedzi znanej osoby z jej własnego profilu, z czasem i linkiem. Scenariusz „auf dem Kopf von X” pisze się OD cytatów.
python -X utf8 tools/zitate.py bank <konto TikTok> [ile=60]    → ~/tiktok-ref/zitate/<konto>/bank.md (tekst z czasami) — same napisy, bez pobierania filmów
python -X utf8 tools/zitate.py schnitt <konto> <id> <od-do[,od-do…]> <nazwa>   wycina jedną wypowiedź (kilka odcinków = wycięte pauzy) do wav (48 kHz mono, −16 LUFS) + wpis w quellen.json"""
import sys, json, subprocess, pathlib, re, glob, time
from concurrent.futures import ThreadPoolExecutor
A, K = sys.argv[1], sys.argv[2]; Z = pathlib.Path.home() / "tiktok-ref/zitate" / K; Z.mkdir(parents=True, exist_ok=True); U = f"https://www.tiktok.com/@{K}"; Y = [sys.executable, "-m", "yt_dlp", "-q", "--no-warnings"]
sek = lambda t: sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))
if A == "bank":
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 60; E = json.loads(subprocess.run(Y + [U, "--flat-playlist", "--playlist-end", "400", "-J"], capture_output=True).stdout)["entries"]
    neu = sorted(E, key=lambda e: -(e.get("timestamp") or 0))[:N // 2]; top = sorted([e for e in E if e not in neu], key=lambda e: -(e.get("view_count") or 0))[:N - len(neu)]
    def hol(e):
        p = Z / e["id"]
        if not glob.glob(f"{p}*.vtt"): subprocess.run(Y + ["--skip-download", "--write-subs", "--sub-langs", "deu.*,de.*", "-o", f"{p}.%(ext)s", f"{U}/video/{e['id']}"], capture_output=True)
        q = glob.glob(f"{p}*.vtt"); T = open(q[0], encoding="utf-8").read() if q else ""
        return e, [(sek(a), sek(b), " ".join(t.split())) for a, b, t in re.findall(r"([\d:.]+) --> ([\d:.]+)[^\n]*\n(.*?)(?=\n\n|\Z)", T, re.S)]
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(hol, neu + top))
    O = [f"# Bank wypowiedzi @{K} ({time.strftime('%d.%m.%Y')})"]; n = 0
    for e, L in R:
        if L: n += 1; O.append(f"\n## {e['id']} | {e.get('view_count')} wyśw. | {time.strftime('%d.%m.%Y', time.localtime(e.get('timestamp') or 0))} | {(e.get('title') or '')[:70]}\n" + " / ".join(f"[{a:.1f}] {t}" for a, b, t in L))
    (Z / "bank.md").write_text("\n".join(O), encoding="utf-8"); print(f"{n}/{len(R)} filmów z napisami → {Z / 'bank.md'}")
else:
    i, zeit, name = sys.argv[3:6]; S = [tuple(map(float, z.split("-"))) for z in zeit.split(",")]; v = Z / f"{i}.mp4"
    if not v.exists(): subprocess.run(Y + ["-f", "b", "-o", str(v), f"{U}/video/{i}"], check=True)
    f = ";".join(f"[0:a]atrim={a}:{b},asetpts=N/SR/TB,afade=t=in:d=0.015,afade=t=out:st={b - a - .03:.3f}:d=0.03[x{n}]" for n, (a, b) in enumerate(S)) + ";" + "".join(f"[x{n}]" for n in range(len(S))) + f"concat=n={len(S)}:v=0:a=1,highpass=f=80,loudnorm=I=-16:TP=-1.5[o]"
    w = Z / f"{name}.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-filter_complex", f, "-map", "[o]", "-ac", "1", "-ar", "48000", str(w)], check=True)
    q = Z / "quellen.json"; D = json.loads(q.read_text(encoding="utf-8")) if q.exists() else {}; D[name] = dict(url=f"{U}/video/{i}", schnitte=S); q.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8"); print(w.name, round(sum(b - a for a, b in S), 2), "s")
