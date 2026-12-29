#!/usr/bin/env python3
"""Cały stan pracy w jednym poleceniu: python -X utf8 tools/stand.py [godziny=2] → chmura, nowe pliki, commity, blokada, RAM, bramki odcinka."""
import ctypes, os, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from folge import api, ROOT
h = float(sys.argv[1]) if len(sys.argv) > 1 else 2; t0 = time.time() - h * 3600; u = lambda t: time.strftime("%H:%M", time.localtime(t)); print("Teraz", u(time.time()))
if os.name == "nt":
    class M(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("p", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in "abcdefg"]
    m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); print(f"RAM wolne {m.b / 2 ** 30:.1f} GB")
import calendar
try:
    for r in api("actions/runs?per_page=14")["workflow_runs"]:
        s = calendar.timegm(time.strptime(r["run_started_at"], "%Y-%m-%dT%H:%M:%SZ")); e = calendar.timegm(time.strptime(r["updated_at"], "%Y-%m-%dT%H:%M:%SZ"))
        if s > t0: print(f"  {u(s)} {r['display_title'][:38]:38s} {r['conclusion'] or r['status']:12s} {((e if r['status'] == 'completed' else time.time()) - s) / 60:.0f} min")
except Exception as x: print("  chmura: brak odpowiedzi", str(x)[:80])
N = [(p.stat().st_mtime, p) for d in ("public/stadt/w14", "folgen", "tools", "src/videos/stadt", "out/job") for p in (ROOT / d).rglob("*") if p.is_file() and "__pycache__" not in str(p)]; N = [x for x in N if x[0] > t0]; G = {}
for t, p in N: k = str(p.relative_to(ROOT).parent if "out" in p.relative_to(ROOT).parts[:1] else p.relative_to(ROOT)); a = G.setdefault(k, [0, 0]); a[0] = max(a[0], t); a[1] += 1
print(f"Nowe pliki ({len(N)}):"); [print("  ", u(t), k, f"({n})" if n > 1 else "") for k, (t, n) in sorted(G.items(), key=lambda x: -x[1][0])[:16]]
print("Blokada git:", "zajęta" if (ROOT / ".git/stadt.lock").exists() else "wolna")
