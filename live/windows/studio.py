"""Sterowanie LIVE Studio przez helfer.ps1. python studio.py klick 640 300 | rechts X Y | rad X Y -3 | text "…" | taste alles|esc|tab | ping | ende | start (pyta Windows o zgode)
Kilka naraz: python studio.py klick 640 300 , text "Tytul" . „LIVE gehen” zablokowane; odblokowuje tylko dopisek live=RRRR-MM-DD po wyraznym „start” uzytkownika."""
import json, sys, time, subprocess, pathlib
def ruf(d, t=12):
    ende = time.time() + t
    while True:
        try:
            with open(r"\\.\pipe\stadt-live-studio", "r+b", buffering=0) as f: f.write((json.dumps(d) + "\n").encode()); return f.readline().decode().strip()
        except OSError as e:
            if time.time() > ende: return f"FEHLER: pomocnik nie dziala ({e.strerror})"
            time.sleep(0.2)
def los(a):
    d = {"was": a[0]}; r = [x for x in a[1:] if not x.startswith("live=")]
    for x in a[1:]:
        if x.startswith("live="): d["live"] = x[5:]
    if a[0] in ("klick", "rechts", "rad"): d["x"], d["y"] = int(r[0]), int(r[1]); d["n"] = int(r[2]) if len(r) > 2 else 0
    if a[0] in ("klick", "rechts") and 1070 <= d["x"] <= 1420 and d["y"] >= 925 and d.get("live") != time.strftime("%Y-%m-%d"): return "GESPERRT: przycisk LIVE gehen (pasek zwinięty x≈1159, rozwinięty x≈1307)"
    if a[0] == "text": d["text"] = r[0]
    if a[0] == "taste": d["taste"] = r[0]
    return ruf(d)
if __name__ == "__main__":
    A = sys.argv[1:]
    if A[:1] == ["start"]:
        p = pathlib.Path(__file__).with_name("helfer.ps1")
        subprocess.run(["powershell", "-NoProfile", "-Command", f"Start-Process powershell -Verb RunAs -WindowStyle Hidden -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File \"{p}\"'"]); print(ruf({"was": "ping"}, 60)); sys.exit()
    g = [[]]
    for x in A: g.append([]) if x == "," else g[-1].append(x)
    for a in g:
        r = los(a); print(a[0], "→", r)
        if not r.startswith(("ok", "ende")): sys.exit(1)
        time.sleep(0.5)
