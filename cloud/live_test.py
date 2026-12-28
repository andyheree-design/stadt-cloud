"""Pomiar silnika LIVE na serwerze UpCloud: stawia 1 serwer, kilka krótkich wariantów renderu ze sztucznymi widzami, pobiera wynik i ZAWSZE kasuje serwer.
python cloud/live_test.py [plan=CLOUDNATIVE-8xCPU-16GB] [strefa=de-fra1]; python cloud/live_test.py lang = jedna próba 150 s do oceny"""
import sys, pathlib; A = sys.argv[1:]
src = pathlib.Path(__file__).with_name("upcloud.py").read_text(encoding="utf-8"); exec(compile(src[:src.index("def frames(comp)")], "upcloud", "exec"))
STATE = HOME / ".upcloud_live.json"; A = [x for x in A if x != "lang"] + (["CLOUDNATIVE-8xCPU-16GB", "de-fra1", "lang"] if "lang" in A else []); plan = A[0] if A else "CLOUDNATIVE-8xCPU-16GB"; zone = A[1] if len(A) > 1 else "de-fra1"; AUS = HOME / "JARVIS-STUDIO/output/stadt/live/server"; AUS.mkdir(parents=True, exist_ok=True)
UD = """#!/bin/bash
exec >/var/log/live.log 2>&1; mkdir -p /srv/w; chmod 777 /srv/w; cd /srv/w; (python3 -m http.server 8000 &) ; shutdown -P +25
export DEBIAN_FRONTEND=noninteractive; echo instalacja > status.txt
apt-get update -qq; curl -fsSL https://deb.nodesource.com/setup_22.x | bash -; curl -fsSLo /tmp/c.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
apt-get install -yqq nodejs git jq python3-numpy libgl1-mesa-dri libglx-mesa0 libegl1 xvfb pulseaudio pulseaudio-utils ffmpeg fonts-noto-color-emoji /tmp/c.deb
useradd -m live; runuser -l live -c 'git clone -q --depth 1 -b live --filter=blob:none --sparse https://github.com/andyheree-design/stadt-cloud.git r && cd r && git sparse-checkout set live public/stadt/w12 public/stadt/m12 public/stadt/f12 public/fonts && mkdir -p /tmp/t node_modules && cd /tmp/t && npm init -y >/dev/null && npm i --silent three@0.187.0 && cp -r node_modules/three ~/r/node_modules/'
[ -f /home/live/r/live/profil.sh ] && [ -d /home/live/r/node_modules/three ] || { cp /var/log/live.log ablauf.txt; echo FERTIG > status.txt; exit 1; }
echo proba > status.txt
runuser -l live -c 'LAUF bash r/live/profil.sh' > ablauf.txt 2>&1
cp /tmp/live/* /srv/w/; tail -n 4 /srv/w/neu.txt /srv/w/pulse.log >> ablauf.txt
echo FERTIG > status.txt
"""
UD = UD.replace("LAUF", "NUR=neu D=150" if "lang" in A else "D=40"); S = None; t0 = time.time()
try:
    s = api("POST", "/server", {"server": {"zone": zone, "title": "stadt-live-test", "hostname": "stadt-live", "plan": plan, "metadata": "yes", "storage_devices": {"storage_device": [{"action": "clone", "storage": template(False), "title": "stadt-live-test", "size": 30, "tier": "maxiops"}]}, "networking": {"interfaces": {"interface": [{"type": "public", "ip_addresses": {"ip_address": [{"family": "IPv4"}]}}]}}, "login_user": {"username": "root", "ssh_keys": {"ssh_key": [PUB]}}, "user_data": UD}})["server"]
    S = dict(id=s["uuid"], ip=None); STATE.write_text(json.dumps([S])); print("serwer", plan, flush=True); alt = ""
    while time.time() - t0 < 1200:
        time.sleep(10)
        if not S["ip"]:
            S["ip"] = next((x["address"] for x in api("GET", f"/server/{S['id']}")["server"]["ip_addresses"]["ip_address"] if x["access"] == "public" and x["family"] == "IPv4"), None); continue
        try: st = urllib.request.urlopen(url(S, "status.txt"), timeout=8).read().decode().strip()
        except Exception: continue
        if st != alt: print(int(time.time() - t0), "s:", st, flush=True); alt = st
        if st == "FERTIG": break
    for f in ("ablauf.txt", "server.log", "ffmpeg.log", "chrome.log", "neu.mp4", "ohneaa.mp4", "neu_lekki.mp4"):
        try: (AUS / f).write_bytes(urllib.request.urlopen(url(S, f), timeout=120).read())
        except Exception as e: print("brak", f, e)
finally:
    stop(); print("czas serwera", int(time.time() - t0), "s; zostało serwerów:", len(api("GET", "/server")["servers"]["server"]))
print((AUS / "ablauf.txt").read_text(encoding="utf-8")[-2500:])
