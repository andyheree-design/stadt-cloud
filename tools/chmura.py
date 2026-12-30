#!/usr/bin/env python3
"""Zadanie w chmurze zamiast na laptopie: python -X utf8 tools/chmura.py <zadanie> "<arg>" ["<arg>" …do 4] → out/job/<zadanie>/ + koniec logu. Zadania = tools/job/*.sh"""
import sys, json, time, subprocess, io, zipfile, shutil, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from folge import api as api_, ROOT
def api(*a, **k):   # chwilowy brak sieci nie zabija czekania na chmurę (29.12: getaddrinfo failed)
    for i in range(12):
        try: return api_(*a, **k)
        except OSError as e:
            if i == 11 or getattr(e, "code", 500) in (401, 403, 404, 422): raise
            time.sleep(10)
BI = "--bilder" in sys.argv; sys.argv = [x for x in sys.argv if x != "--bilder"]   # --bilder: 4 kadry równolegle na 4 maszynach (render końcowy ok. 4× szybciej)
Z, A = sys.argv[1], sys.argv[2:]; A = [f"{A[0]} {i}" for i in range(4)] if BI else A; assert (ROOT / f"tools/job/{Z}.sh").exists() and 0 < len(A) <= 4, __doc__
assert Z in __import__("re").search(r'case "\$T" in ([^)]*)\)', (ROOT / ".github/workflows/job.yml").read_text(encoding="utf-8")).group(1).split("|"), f"dopisz {Z} do listy w .github/workflows/job.yml"
g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip(); assert g("branch", "--show-current") == "main"
from schloss import schloss
with schloss():
    (ROOT / "job.json").write_text(json.dumps({"zadanie": Z, "args": A, "nr": int(time.time())}, ensure_ascii=False), encoding="utf-8"); g("add", "job.json", "tools", ".github/workflows/job.yml")
    g("commit", "-qm", f"job: {Z}\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_017JsoGxTBBUCdrFR3tzYXjq"); g("push", "-q"); sha = g("rev-parse", "HEAD")
t0 = time.time(); r = None
while time.time() - t0 < 2500:
    time.sleep(12); q = api(f"actions/workflows/job.yml/runs?head_sha={sha}&per_page=1")["workflow_runs"]; r = q[0] if q else None
    if r and r["status"] == "completed": break
O = ROOT / "out/job" / Z; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True)
for a in api(f"actions/runs/{r['id']}/artifacts")["artifacts"]: zipfile.ZipFile(io.BytesIO(api(a["archive_download_url"], True))).extractall(O / a["name"])
(O / "alle").mkdir(); [shutil.copy2(p, O / "alle" / p.name) for p in sorted(O.glob("wynik_*/*")) if p.is_file()]
print(f"{Z}: {r['conclusion']}, {(time.time() - t0) / 60:.1f} min → {O}"); [print(f"--- {p.name}\n" + "\n".join(p.read_text(encoding="utf-8", errors="replace").splitlines()[-25:])[:3500]) for p in sorted(O.rglob("log_*.txt"))]; sys.exit(r["conclusion"] != "success")
