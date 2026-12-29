"""Eksport figurki Montego do filmu jednym poleceniem: python -X utf8 tools/held.py → chmura.py held "held" + bramka + kopia do public/stadt/w14 (bez commita)."""
import pathlib, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; Q, Z = ROOT / "out/job/held/wynik_0", ROOT / "public/stadt/w14"; F = ["monte_kopf.glb", "monte_haar.glb", "monte_koerper.glb", "monte_glieder.glb", "monte.json"]
if subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/chmura.py"), "held", "held"]).returncode: sys.exit("eksport nieudany: pliki w public/stadt/w14 zostają stare")
fehlt = [f for f in F if not (Q / f).exists()]; assert not fehlt, f"brak {fehlt}"; Z.mkdir(parents=True, exist_ok=True); [shutil.copy2(Q / f, Z / f) for f in F]; print("skopiowane do", Z, f"{sum((Z / f).stat().st_size for f in F) / 1e6:.1f} MB")
