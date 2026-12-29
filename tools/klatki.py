#!/usr/bin/env python3
"""Klatki próbne dowolnej kompozycji w chmurze (6 maszyn): python -X utf8 tools/klatki.py <Kompozycja> <0-22|1,5,9> plik … → out/klatki/<Kompozycja>/{sheet,gross_*}.jpg, b49.txt. Commituje tylko podane pliki + stills.json."""
import sys, json, time, io, zipfile, shutil, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from folge import api as api_, ROOT
def api(*a, **k):
    for i in range(12):
        try: return api_(*a, **k)
        except OSError as e:
            if i == 11 or getattr(e, "code", 500) in (401, 403, 404, 422): raise
            time.sleep(10)
C, B = sys.argv[1:3]; FR = [f for t in B.split(",") for f in (range(int(t.split("-")[0]), int(t.split("-")[-1]) + 1))]; assert 0 < len(FR) <= 90, "1–90 klatek"
(ROOT / "stills.json").write_text(json.dumps({"comps": [f"{C}@{f}" for f in FR], "weiter": True, "try": int(time.time())}), encoding="utf-8")
r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/schloss.py"), f"klatki: {C}", "stills.json", *sys.argv[3:]], cwd=ROOT, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; sha = r.stdout.strip().splitlines()[-1]; t0 = time.time(); run = None
while time.time() - t0 < 2400:
    time.sleep(12); q = api(f"actions/workflows/stills.yml/runs?head_sha={sha}&per_page=1")["workflow_runs"]; run = q[0] if q else None
    if run and run["status"] == "completed": break
assert run, "brak przebiegu"; O = ROOT / "out/klatki" / C; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True)
for a in api(f"actions/runs/{run['id']}/artifacts")["artifacts"]: zipfile.ZipFile(io.BytesIO(api(a["archive_download_url"], True))).extractall(O)
F = sorted(O.glob("*.txt")); print(f"{C}: {run['conclusion']}, {(time.time() - t0) / 60:.1f} min, {len(list(O.glob(C + '_*.png')))}/{len(FR)} klatek → {O}"); [print(f"{p.name}: {p.read_text(encoding='utf-8', errors='replace')[:300]}") for p in F if p.name != "yavg.txt" and p.stat().st_size]; sys.exit(run["conclusion"] != "success")
