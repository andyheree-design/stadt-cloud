"""Serwer LIVE w UpCloud: liczy miasto i podaje obraz+dźwięk przez WebRTC jako stronę do źródła „Link” w TikTok LIVE Studio.
python cloud/live_server.py [godziny=2] [test|echt]   test = sztuczni widzowie z podpisem TEST; echt = bez nich, z łącznikiem komentarzy i prezentów @larpstadt
Proces MUSI działać cały czas: po czasie, błędzie albo pliku ~/.live_stop kasuje serwer. Adres strony: ~/.live_link (losowa ścieżka)."""
import sys, pathlib, secrets, subprocess, tempfile, shutil; A = sys.argv[1:]
src = pathlib.Path(__file__).with_name("upcloud.py").read_text(encoding="utf-8"); exec(compile(src[:src.index("def frames(comp)")], "upcloud", "exec"))
STATE = HOME / ".upcloud_live.json"; STOPP = HOME / ".live_stop"; LINK = HOME / ".live_link"; STOPP.unlink(missing_ok=True)
STD = float(A[0]) if A else 2; SIM = "0" if "echt" in A else "1"; PFAD = "stadt-" + secrets.token_hex(6); KURZ = PFAD[-6:]; assert 0 < STD <= 5
MTX = "https://github.com/bluenviron/mediamtx/releases/download/v1.23.0/mediamtx_v1.23.0_linux_amd64.tar.gz"; SHA = "cd82c51ba450f2a495a54e3a2780c63cfe06fc2686ef453171b71759f1c30bbc"
UD = f"""#!/bin/bash
exec >/var/log/live.log 2>&1; shutdown -P +{int(STD * 60) + 20}
mkdir -p /srv/w; chmod 777 /srv/w; cd /srv/w; echo instalacja > status.txt; (python3 -m http.server 8000 &)
export DEBIAN_FRONTEND=noninteractive; IP=$(hostname -I | cut -d' ' -f1)
(curl -fsSLo /tmp/m.tgz {MTX} && echo "{SHA}  /tmp/m.tgz" | sha256sum -c && mkdir -p /opt/m && tar xzf /tmp/m.tgz -C /opt/m) &
curl -fsSLo /tmp/c.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb &
apt-get update -qq; curl -fsSL https://deb.nodesource.com/setup_22.x | bash -; wait
apt-get install -yqq nodejs git jq libgl1-mesa-dri libglx-mesa0 libegl1 xvfb pulseaudio pulseaudio-utils ffmpeg caddy fonts-noto-color-emoji /tmp/c.deb
H=${{IP//./-}}.de-fra1.upcloud.host; printf '%s {{\n redir /{KURZ} /{PFAD}/?controls=false&muted=false&autoplay=true 302\n reverse_proxy 127.0.0.1:8889\n}}\n' $H > /etc/caddy/Caddyfile; systemctl enable caddy; systemctl restart caddy
cat > /opt/m/s.yml <<E
rtspAddress: 127.0.0.1:8554
rtspTransports: [tcp]
rtmp: no
hls: no
srt: no
webrtcAddress: 127.0.0.1:8889
webrtcLocalUDPAddress: :8189
webrtcLocalTCPAddress: :8189
webrtcAdditionalHosts: [$IP]
authInternalUsers:
  - {{user: any, ips: ['127.0.0.1'], permissions: [{{action: publish}}]}}
  - {{user: any, permissions: [{{action: read, path: {PFAD}}}]}}
paths: {{ {PFAD}: {{}} }}
E
useradd -m live; (runuser -u live -- /opt/m/mediamtx /opt/m/s.yml > /var/log/mtx.log 2>&1 &)
runuser -l live -c 'git clone -q --depth 1 -b live --filter=blob:none --sparse https://github.com/andyheree-design/stadt-cloud.git r && cd r && git sparse-checkout set live public/stadt/w12 public/stadt/m12 public/stadt/f12 public/fonts && mkdir -p /tmp/t node_modules && cd /tmp/t && npm init -y >/dev/null && npm i --silent three@0.187.0 && cp -r node_modules/three ~/r/node_modules/; echo rtsp://127.0.0.1:8554/{PFAD} > ~/.live_vorschau'
echo start > status.txt; touch /var/log/tiktok.log
[ {SIM} = 1 ] || (runuser -l live -c 'cd r/live && npm i --silent --no-audit --no-fund; while true; do node tiktok.mjs larpstadt; sleep 20; done' > /var/log/tiktok.log 2>&1 &)
[ {SIM} = 1 ] || for i in $(seq 90); do [ -f /root/bereit ] && break; sleep 2; done
while true; do runuser -l live -c 'cd r/live && LIVE_DATEN=$HOME/daten LOG=/tmp/live SIM={SIM} FPS=30 DAUER=86400 ZIEL=vorschau bash start_linux.sh' > ablauf.txt 2>&1; cp ablauf.txt "fehler_$(date +%s).txt"; sleep 3; done &
while true; do F=$(curl -fs http://127.0.0.1:8790/status | jq -c '[.fps,.fehler,.kommentare,.muenzen]'); grep -q "is publishing" /var/log/mtx.log && echo "SENDET $F $(tail -1 /var/log/tiktok.log | cut -c1-90)" > status.txt; sleep 5; done
"""
# pamięć miasta (domy, gwiazdy, burmistrz) mieszka na laptopie, bo serwer po LIVE jest kasowany; tylko przez SSH, nigdy przez publiczny port
STADT = HOME / "JARVIS-STUDIO/output/stadt/live/stadt.json"; HOSTS = tempfile.mktemp(prefix="live_hosts_")
def ssh(cmd, eingabe=None, t=25): return subprocess.run(["ssh", "-i", str(HOME / ".ssh/upcloud_ed25519"), "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new", "-o", f"UserKnownHostsFile={HOSTS}", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=10", f"root@{S['ip']}", cmd], input=eingabe, stdin=None if eingabe is not None else subprocess.DEVNULL, capture_output=True, timeout=t)
def hinauf():
    if ssh("id live").returncode: return False
    if STADT.exists() and ssh("install -d -o live -g live /home/live/daten && cat > /home/live/daten/stadt.json && chown live:live /home/live/daten/stadt.json", STADT.read_bytes()).returncode: return False
    return ssh("touch /root/bereit").returncode == 0
def herunter():
    neu = ssh("cat /home/live/daten/stadt.json").stdout
    if not neu: return False
    d = json.loads(neu); a = json.loads(STADT.read_text(encoding="utf-8")) if STADT.exists() else {"nr": 0, "b": {}}
    if d["nr"] < a["nr"] or len(d["b"]) < len(a["b"]): print("UWAGA: pamięć z serwera mniejsza niż na laptopie, nie nadpisuję", flush=True); return False
    STADT.parent.mkdir(parents=True, exist_ok=True)
    if STADT.exists(): shutil.copy2(STADT, STADT.with_suffix(".alt.json"))
    t = STADT.with_suffix(".neu"); t.write_bytes(neu); t.replace(STADT); return True
S = None; t0 = time.time(); alt = ""; oben = SIM == "1"; naechst = 0
try:
    s = api("POST", "/server", {"server": {"zone": "de-fra1", "title": "stadt-live", "hostname": "stadt-live", "plan": "CLOUDNATIVE-8xCPU-16GB", "metadata": "yes", "storage_devices": {"storage_device": [{"action": "clone", "storage": template(False), "title": "stadt-live", "size": 30, "tier": "maxiops"}]}, "networking": {"interfaces": {"interface": [{"type": "public", "ip_addresses": {"ip_address": [{"family": "IPv4"}]}}]}}, "login_user": {"username": "root", "ssh_keys": {"ssh_key": [PUB]}}, "user_data": UD}})["server"]
    S = dict(id=s["uuid"], ip=None); STATE.write_text(json.dumps([S])); print("serwer stoi, limit", STD, "h", flush=True)
    while time.time() - t0 < STD * 3600 and not STOPP.exists():
        time.sleep(8)
        try:
            if not S["ip"]:
                S["ip"] = next((x["address"] for x in api("GET", f"/server/{S['id']}")["server"]["ip_addresses"]["ip_address"] if x["access"] == "public" and x["family"] == "IPv4"), None); continue
            if not oben: oben = hinauf(); print("pamięć miasta na serwerze:", oben, flush=True) if oben else None
            if SIM == "0" and alt == "SENDET" and time.time() > naechst: naechst = time.time() + 60; herunter()
            st = urllib.request.urlopen(url(S, "status.txt"), timeout=8).read().decode().strip()
        except Exception: continue
        if st.split(" ")[0] != alt:
            alt = st.split(" ")[0]; print(int(time.time() - t0), "s:", st, flush=True)
            if alt == "SENDET": LINK.write_text(f"https://{S['ip'].replace('.', '-')}.de-fra1.upcloud.host/{KURZ}")  # LIVE Studio odrzuca adres z samym IP (28.12); print("LINK gotowy w ~/.live_link", flush=True)
finally:
    if S and S["ip"] and SIM == "0" and oben:
        try: print("pamięć miasta zapisana na laptopie:", herunter(), flush=True)
        except Exception as e: print("pamięci miasta NIE zapisano:", e, flush=True)
    LINK.unlink(missing_ok=True); stop(); print("koniec po", int(time.time() - t0), "s; zostało serwerów:", len(api("GET", "/server")["servers"]["server"]))
