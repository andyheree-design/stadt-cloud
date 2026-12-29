#!/usr/bin/env python3
"""Render kompozycji w chmurze i sklejenie bez dźwięku: python -X utf8 tools/render_warte.py <Kompozycja> <kawałki> <wyjście.mp4> [limit]. Push render.json, czeka, pobiera part_*.mp4, skleja."""
import sys, json, time, io, zipfile, shutil, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from folge import api as api_, ROOT
def api(*a, **k):
    for i in range(12):
        try: return api_(*a, **k)
        except OSError as e:
            if i == 11 or getattr(e, "code", 500) in (401, 403, 404, 422): raise
            time.sleep(10)
C, N, Z = sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[3]).resolve(); lim = int(sys.argv[4]) if len(sys.argv) > 4 else 0
(ROOT / "render.json").write_text(json.dumps({"composition": C, "chunks": N, "limit": lim, "start": 0, "try": int(time.time())}), encoding="utf-8")
r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/schloss.py"), f"render: {C}", "render.json"], cwd=ROOT, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; sha = r.stdout.strip().splitlines()[-1]; t0 = time.time(); run = None
while time.time() - t0 < 5400:
    time.sleep(20); q = api(f"actions/workflows/render.yml/runs?head_sha={sha}&per_page=1")["workflow_runs"]; run = q[0] if q else None
    if run and run["status"] == "completed": break
assert run, "brak przebiegu"; O = ROOT / "out/render" / C; shutil.rmtree(O, ignore_errors=True); O.mkdir(parents=True); A = [a for a in api(f"actions/runs/{run['id']}/artifacts?per_page=100")["artifacts"] if a["name"].startswith("part_")]
for a in A: zipfile.ZipFile(io.BytesIO(api(a["archive_download_url"], True))).extractall(O)
P = sorted(O.rglob("part_*.mp4"), key=lambda p: int(p.stem.split("_")[1])); print(f"{C}: run {run['id']} {run['conclusion']}, {(time.time() - t0) / 60:.1f} min, kawałki {len(P)}")
J = [f"{j['name']}: {j['conclusion']}" for j in api(f"actions/runs/{run['id']}/jobs?per_page=100")["jobs"] if j["conclusion"] not in ("success", "skipped")]; print("\n".join(J[:8])); assert P, "brak kawałków"
(O / "l.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in P)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(O / "l.txt"), "-c", "copy", str(Z)], check=True)
print(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,nb_frames,r_frame_rate", "-of", "csv=p=0", str(Z)], capture_output=True, text=True).stdout.strip())
