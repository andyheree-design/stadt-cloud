#!/usr/bin/env python3
"""Render na JEDNEJ płatnej karcie RunPod (API v2). python -X utf8 tools/gpu.py <Kompozycja> <od> <do> <wyjście.mp4> <limit $> [P=3] [CONC=4] [CHUNK=55]
Płatne: tylko za zgodą użytkownika na kwotę. Trzy bezpieczniki: finally kasuje maszynę, limit czasu z limitu $, maszyna kasuje się sama po MAXH h.
python -X utf8 tools/gpu.py stop = skasuj wszystkie maszyny o nazwie stadt-*; python -X utf8 tools/gpu.py ile = co działa i ile wydano.
Klucz ~/.runpod_key (poza repo); działa TYLKO w /v2, GraphQL odpowiada 401."""
import os, json, pathlib, subprocess, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True); R = pathlib.Path(__file__).resolve().parent.parent; KEY = pathlib.Path.home().joinpath(".runpod_key").read_text().strip(); UA = {"User-Agent": "stadt-render/1.0"}
WAHL = [("NVIDIA GeForce RTX 5090", "SECURE"), ("NVIDIA GeForce RTX 5090", "COMMUNITY"), ("NVIDIA GeForce RTX 4090", "SECURE"), ("NVIDIA GeForce RTX 4090", "COMMUNITY"), ("NVIDIA L40S", "SECURE"), ("NVIDIA RTX 6000 Ada Generation", "SECURE"), ("NVIDIA GeForce RTX 3090", "SECURE"), ("NVIDIA RTX A5000", "SECURE"), ("NVIDIA GeForce RTX 5080", "SECURE"), ("NVIDIA GeForce RTX 4080 SUPER", "SECURE"), ("NVIDIA RTX A6000", "SECURE"), ("NVIDIA A40", "SECURE"), ("NVIDIA RTX 6000 Ada Generation", "COMMUNITY"), ("NVIDIA GeForce RTX 3090", "COMMUNITY"), ("NVIDIA RTX A5000", "COMMUNITY"), ("NVIDIA RTX A4500", "SECURE")]   # najmocniejsze najpierw, zapas gdy brak wolnych (30.12)
if os.environ.get("STADT_GPU")=="4090": WAHL = [("NVIDIA GeForce RTX 4090", "SECURE")]
def api(m, p, d=None):
    q = urllib.request.Request("https://api.runpod.io/v2/" + p, json.dumps(d).encode() if d else None, {**UA, "Content-Type": "application/json", "Authorization": "Bearer " + KEY}, method=m)
    try: t = urllib.request.urlopen(q, timeout=60).read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e: return {"FEHLER": e.code, "t": e.read()[:300].decode("utf-8", "replace")}
def pods(): r = api("GET", "pods"); assert "pods" in r, r; return r["pods"]
def weg(i):
    for _ in range(6):
        try:
            api("DELETE", "pods/" + i)
            if i not in [p["id"] for p in pods()]: print("maszyna skasowana, nic nie nalicza"); return
        except Exception as e: print("kontrola kasowania:", e)
        time.sleep(5)
    print(f"!!! MASZYNA {i} NADAL ISTNIEJE - skasować ręcznie w panelu RunPod")
def hol(i, f, t=60): return urllib.request.urlopen(urllib.request.Request(f"https://{i}-8000.proxy.runpod.net/{f}", headers=UA), timeout=t).read()
def main(comp, a, b, aus, limit, P=3, C=4, CH=55):
    a, b, CH, limit = int(a), int(b), int(CH), float(limit); assert not [p for p in pods() if str(p.get("name", "")).startswith("stadt-")], "inna maszyna stadt-* już działa"
    # STADT_PARTS = początki kawałków do poprawienia na tej samej siatce klatek.
    entries = os.environ.get("STADT_PARTS","")
    starts = sorted(set(map(int,entries.split(",")))) if entries else list(range(a,b+1,CH))
    assert starts and all(i in range(a,b+1,CH) for i in starts)
    ranges = [(i,min(i+CH-1,b)) for i in starts]
    expected = sum(end-i+1 for i,end in ranges)
    target=pathlib.Path(aus).with_suffix("")
    if pathlib.Path(aus).exists() or any(target.glob("part_*.mp4")):
        sys.exit("wybierz nowy plik wyjściowy, istniejące części pozostają bez zmian")
    sha = subprocess.run(["git", "rev-parse", "origin/main"], cwd=R, capture_output=True, text=True, check=True).stdout.strip()
    cmd = f"bash -c 'apt-get update -qq && apt-get install -y -qq curl python3 ca-certificates >/dev/null; curl -fsSL https://raw.githubusercontent.com/andyheree-design/stadt-cloud/{sha}/cloud/pod_start.sh | bash'"; pod = None
    for g, cl in WAHL:
        r = api("POST", "pods", dict(name=f"stadt-{comp.lower()}", image="nvidia/cuda:12.4.1-runtime-ubuntu22.04", cloud=cl, gpu=dict(id=g, count=1), disk=30, ports=["8000/http"], args=cmd, env={k: str(v) for k, v in dict(COMP=comp, FROM=a, TO=b, CHUNK=CH, LIST=" ".join(f"{i}:{end}" for i,end in ranges) if entries else "", P=P, CONC=C, MAXH=1, NVIDIA_DRIVER_CAPABILITIES="all").items()}))
        if "id" in r: pod = r; break
        print(g, cl, r)
    if not pod: sys.exit("brak wolnej karty - nic nie uruchomiono, nic nie kosztuje")
    i, t0 = pod["id"], time.time()
    try:
        x = api("GET", "pods/" + i); preis = next((float(x[k]) for k in ("costPerHr", "cost", "price") if isinstance(x.get(k), (int, float))), 1.6); mx = min(55 * 60, limit / max(preis, 1.6) * 3600 * .9); print(f"{g} {cl} {preis} $/h, najdłużej {mx / 60:.0f} min; pola: {sorted(x)}")
        T = pathlib.Path(aus).with_suffix(""); T.mkdir(parents=True, exist_ok=True); brak = {n: f"part_{n:06d}.mp4" for n in starts}; alt = ""; fertig = 0
        while brak:
            if time.time() - t0 > mx: sys.exit("limit czasu - przerywam")
            if time.time() - t0 > 330 and "setup ok" not in alt: sys.exit("maszyna zawisła na instalacji - kasuję")   # B-111
            time.sleep(12)
            try: s = hol(i, "status.txt", 20).decode("utf-8", "replace")
            except Exception: s = alt
            if s != alt: print(s[len(alt):].strip()); alt = s
            if "BLAD KONCOWY" in s:
                for f in ("err.txt", "gpu.txt"):
                    try: print(f, hol(i, f).decode("utf-8", "replace")[-900:])
                    except Exception: pass
                sys.exit("błąd na maszynie")
            for n, f in list(brak.items()):
                if f"OK {n}-" not in s: continue
                try: d = hol(i, f, 120); (T / f).write_bytes(d); del brak[n]
                except Exception as e: print("pobieranie", f, e)
        try: (T / "gpu.txt").write_bytes(hol(i, "gpu.txt"))
        except Exception: pass
        m = (time.time() - t0) / 60; print(f"FERTIG {m:.1f} min od zamówienia, ok. {m / 60 * preis:.2f} $")
    finally: weg(i)
    (T / "liste.txt").write_text("".join(f"file '{q.name}'\n" for q in sorted(T.glob("part_*.mp4")))); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(T / "liste.txt"), "-c", "copy", str(aus)], check=True)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(aus)], capture_output=True, text=True).stdout.strip().strip(",")); print("klatek", n); assert n == expected, f"brakuje klatek: {n} z {expected}"
    if subprocess.run([sys.executable, "-X", "utf8", str(R / "tools/kacheln.py"), str(aus)]).returncode: sys.exit("powielony obraz w klatkach: te kawałki renderować jeszcze raz (STADT_PARTS)")   # E15
    if entries: return  # analiza po złożeniu w oryginalnej kolejności
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", str(R / "tools/ausreisser.py"), str(aus)]).returncode)
def modele(limit, *namen):
    """Modele na karcie: python -X utf8 tools/gpu.py modele <limit $> garage14 kappe14 → out/modele_gpu/<nazwa>.glb (pliki w w14 bez zmian)"""
    limit = float(limit); assert namen and not [p for p in pods() if str(p.get("name", "")).startswith("stadt-")], "brak nazw albo inna maszyna stadt-* już działa"
    sha = subprocess.run(["git", "rev-parse", "origin/main"], cwd=R, capture_output=True, text=True, check=True).stdout.strip(); pod = None
    cmd = f"bash -c 'apt-get update -qq && apt-get install -y -qq curl python3 ca-certificates >/dev/null; curl -fsSL https://raw.githubusercontent.com/andyheree-design/stadt-cloud/{sha}/cloud/pod_blender.sh | bash'"
    for g, cl in WAHL:
        r = api("POST", "pods", dict(name="stadt-modele", image="nvidia/cuda:12.4.1-runtime-ubuntu22.04", cloud=cl, gpu=dict(id=g, count=1), disk=30, ports=["8000/http"], args=cmd, env=dict(SCENES=" ".join(namen), MAXH="1", NVIDIA_DRIVER_CAPABILITIES="all")))
        if "id" in r: pod = r; break
        print(g, cl, r)
    if not pod: sys.exit("brak wolnej karty - nic nie uruchomiono, nic nie kosztuje")
    i, t0 = pod["id"], time.time()
    try:
        x = api("GET", "pods/" + i); preis = next((float(x[k]) for k in ("costPerHr", "cost", "price") if isinstance(x.get(k), (int, float))), 1.6); mx = min(55 * 60, limit / max(preis, 1.6) * 3600 * .9); print(f"{g} {cl} {preis} $/h, najdłużej {mx / 60:.0f} min")
        T = R / "out/modele_gpu"; T.mkdir(parents=True, exist_ok=True); brak = set(namen); alt = ""
        while brak:
            if time.time() - t0 > mx: sys.exit("limit czasu - przerywam")
            if time.time() - t0 > 330 and "setup ok" not in alt: sys.exit("maszyna zawisła na instalacji - kasuję")   # B-111
            time.sleep(12)
            try: s = hol(i, "status.txt", 20).decode("utf-8", "replace")
            except Exception: s = alt
            if s != alt: print(s[len(alt):].strip()); alt = s
            if "BLAD KONCOWY" in s: print(hol(i, "err.txt").decode("utf-8", "replace")[-1500:]); sys.exit("błąd na maszynie")
            for n in list(brak):
                if f"OK {n}-" not in s: continue
                try: (T / f"{n}.glb").write_bytes(hol(i, f"{n}.glb", 180)); brak.discard(n)
                except Exception as e: print("pobieranie", n, e)
        print(hol(i, "gpu.txt").decode("utf-8", "replace")); m = (time.time() - t0) / 60; print(f"FERTIG {m:.1f} min, ok. {m / 60 * preis:.2f} $")
    finally: weg(i)
if sys.argv[1:2] == ["modele"]: modele(*sys.argv[2:])
elif sys.argv[1:2] == ["stop"]: [weg(p["id"]) for p in pods() if str(p.get("name", "")).startswith("stadt-")]
elif sys.argv[1:2] == ["ile"]: print([(p["id"], p.get("name"), p.get("status")) for p in pods()], api("GET", "billing/pods").get("metadata", {}).get("totals"))
else: main(*sys.argv[1:])
