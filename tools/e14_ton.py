#!/usr/bin/env python3
"""E14: prawdziwe czasy + miks → public/stadt/e14film/{timeline.json,mix.wav (lokalnie, nie do repo)}. python -X utf8 tools/e14_ton.py
Podkład ok. 13 dB pod głosem (pomiar wzoru), efekty na cięciach. Klipy Montego zostają lokalnie."""
import json, sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import folge_ton as F, musik08, pyloudnorm as pyln, soundfile as sf
from scipy.signal import resample_poly
ROOT, SR, FPS, db = F.ROOT, F.SR, 60, F.db; VO = {x["key"]: x for x in json.loads((ROOT / "public/stadt/e14/vo.json").read_text(encoding="utf-8"))}; Z = pathlib.Path.home() / "tiktok-ref/zitate/montanablack"; fr = lambda s: round(s * FPS)
GELB = {"regel": ("Kappe",), "bart": ("Bart.",), "warum": ("Kappe?",)}
WORTE = {"wer_redet": [("Wer", .28, .55), ("redet", .55, .76), ("denn", .76, .88), ("da?", .88, 1.15)], "frueher": [("Früher,", .12, .6), ("Jungs,", .64, 1.0), ("früher", 1.4, 1.75), ("war", 1.75, 2.1), ("alles", 2.45, 2.72), ("besser.", 2.72, 3.15)], "braucht_man": [("Braucht", .22, .6), ("man", .6, .74), ("das", .74, .95), ("alles?", .95, 1.5), ("Nee,", 1.65, 1.86), ("Diggi.", 1.86, 2.36)]}
def timed(words, times, end):
    assert len(words.split()) == len(times)
    return list(zip(words.split(), times, times[1:]+[end]))
WORTE["braucht_man"][-1] = ("Diggi.", 1.86, 2.32)
WORTE["braucht_man"] += timed("Hab ich's trotzdem gekauft? Ja. Bereu ich das? Nö.", [2.36,2.62,2.74,3.04,3.9,4.42,4.76,4.84,5.32],5.7)
WORTE.update(
    sorten=timed("Tropical Exotic, ein klassischer Geschmack. Raspberry Cheesecake. Blaubeere, Kokosnuss, auch extrem geil.", [0,.86,1.48,1.52,1.94,2.38,3,3.66,4.56,5.2,5.3,5.88],6.18),
    auto=timed("So ein schönes Auto. Unfassbar geil, Digga. Wow, wow, wow.", [.14,.43,.53,.91,1.63,2.88,3.32,3.96,4.76,5.44],5.86),
    meerblick=timed("Ob wir auch Meerblick haben? Jo. Geht.", [0,.16,.3,.46,.94,1.56,2.46],2.8),
    toaster=timed("Toastbrot in den Toaster und feuerfrei.", [0,.8,1.1,1.28,1.82,2.26],3.06),
    brennt_nase=timed("Boah, der brennt in der Nase.", [0,.96,1.04,1.36,1.48,1.56],1.86),
    camper=timed("Ich schlaf jetzt im Camper, hab nur noch 'ne Decke.", [.4,.72,.92,1.08,1.2,1.9,2.34,2.46,2.6,2.7],3.08),
    oh_nein=timed("Oh nee. Oh nein!", [.41,1.29,1.68,2.54],3.26))
GELB.update(ausbau=("Imperium",),folgt=("Einwohner.",),kochen=("nicht.",),ab=("Kappe","Bart"))
# Wstawki Buxtehude są oddzielnym nagraniem tego samego lektora.
# Stare solon_1 i oryginalne kwestie zostają nietknięte.
def stadt2():
    folder=F.ROH("e14stadt2")
    rec=F.lade(folder/"solon_1.mp3")
    words=json.loads((folder/"solon_1.mp3.scribe.json").read_text("utf8"))
    script=[("ausbau","Monte hat ganz Buxtehude auf seine Kappe gebaut!"),
            ("rennen","Hier in Buxtehude laufen Hase und Igel um die Wette."),
            ("dritter","Ich wurde Dritter. Von dreien."),
            ("personal","Uns fehlen echt noch Einwohner.")]
    pos=0
    for key,text in script:
        part=words[pos:pos+len(text.split())]
        pos+=len(part)
        assert [F.nm(w["w"]) for w in part]==[F.nm(w) for w in text.split()]
        offset=part[0]["s"]-.055
        raw=rec[round(offset*SR):round((part[-1]["e"]+.12)*SR)]
        y=np.interp(np.arange(0,len(raw),F.TON),np.arange(len(raw)),raw)
        y=F.ff(y,f"atempo={F.TEMPO/F.TON}")
        path=folder/(key+".wav")
        sf.write(path,F.rand(y,.006,.02),SR)
        VO[key]=dict(text=text,file=str(path),dur=len(y)/SR,words=[dict(s=(w["s"]-offset)/F.TEMPO,e=min(len(y)/SR,(w["e"]-offset)/F.TEMPO)) for w in part])
    assert pos==len(words)
stadt2()
GELB.update(ausbau=("Buxtehude","Kappe"),rennen=("Buxtehude","Hase","Igel"),dritter=("Dritter.","dreien."),personal=("Einwohner.",))
L = []
def lek(k, at): v = VO[k]; L.append(dict(art="lektor", key=k, at=at, dauer=v["dur"], pfad=ROOT / "public" / v["file"], words=[dict(t=t, s=fr(at + w["s"]), e=fr(at + w["e"]), **({"g": True} if t in GELB.get(k, ()) else {})) for t, w in zip(v["text"].split(), v["words"])])); return at + v["dur"]
def orig(k, n, at, bis=None): d = bis or len(F.lade(Z / f"{n}.wav")) / SR; L.append(dict(art="orig", key=k, at=at, dauer=d, pfad=Z / f"{n}.wav", words=[dict(t=t, s=fr(at + a), e=fr(at + b)) for t, a, b in WORTE[n]])); return at + d
W = lambda k, t: next(w["s"] for l in L if l["key"] == k for w in l["words"] if w["t"].strip(".,?") == t)
e = lek("regel", .03); wer = e - .10; orig("wer", "wer_redet", wer); b = wer + 1.24; e = lek("bart", b); fu = e + .02; e = orig("frueher", "frueher", fu); wa = e - .02; e = lek("warum", wa); br = e - .08; e = orig("braucht", "braucht_man", br)
S = [("wiese", 0), ("kappe", W("regel", "Kappe") - 2), ("brief", fr(b) - 3), ("schaum", W("bart", "seinem")), ("live", fr(fu) - 2), ("live_nah", W("frueher", "früher") - 4), ("warum", fr(wa) - 2), ("laden", fr(br) + 8)]
S.extend([("mehr", fr(br+2.35)), ("noe", fr(br+5.13))])
def block(key, pause, cuts, clip=None):
    global e
    start = e + pause
    e = orig(key,clip,start) if clip else lek(key,start)
    S.extend((name,fr(start+at)) for name,at in cuts)
block("ausbau",.18,[("plan",-.06),("modell",1.01)])
block("sorten",.16,[("tropical",-.06),("raspberry",2.36),("blau",3.64),("geil",5.17)],"sorten")
block("auto",.04,[("tore",0),("garage",1.1),("lack",2.55),("wow1",3.93),("wow2",4.45),("wow3",5.41)],"auto")
block("meer",.18,[("meer",-.08),("pool",1.45),("geht",2.42)],"meerblick")
block("rennen",.35,[("altstadt",-.20),("rennen",.85)])
block("dritter",.35,[("ziel",-.08),("dritter",.71)])
block("personal",.22,[("leer",-.07)])
block("folgt",.25,[("ben",-.1),("du",.83),("drei",2.76)])
block("kochen",1.28,[("alles",-.1),("kochen",.73)])
block("toast",.12,[("toast",0),("hebel",1.24),("flug",2.29)],"toaster")
block("nase",.16,[("qualm",-.1),("nase",1.0)],"brennt_nase")
block("frage",.23,[("frage",-.08)])
block("camper",.05,[("camper",0),("decke",1.86)],"camper")
block("pause",.32,[("pause",-.15)])
block("ab",.85,[("griff",-.12),("hoch",.67),("kippt",1.24),("fall",1.87),("sturz",2.67)])
# Oddech po „ab”: cięcie w najcichszym miejscu między zdaniami.
crash=1.84
last=L[-1]
for w in last['words'][5:]:
    w['s']+=fr(crash)
    w['e']+=fr(crash)
last["dauer"]+=crash
e+=crash
block("ende",.07,[("oh",.05),("nein",1.7)],"oh_nein")
N=fr(e+.19)
assert N > 62*FPS
shots = [dict(id=a, s=s, e=(S[i + 1][1] if i + 1 < len(S) else N)) for i, (a, s) in enumerate(S)]; assert all(q["e"] - q["s"] >= 20 for q in shots), shots; st = {q["id"]: q["s"] / FPS for q in shots}
rng = np.random.default_rng(5); u = np.arange(int(.9 * SR)) / SR; zisch = musik08.filt(rng.standard_normal(len(u)).astype(np.float32), "band", (1800, 9000)) * np.clip(u / .12, 0, 1) * np.exp(-np.maximum(u - .25, 0) * 4.5); zisch *= .9 / np.abs(zisch).max()
FX = [("wusch", st["kappe"] - .12, -9), ("ding", st["kappe"] + .04, -17), ("wusch", st["kappe"] + .42, -8), ("bumm", st["kappe"] + .93, -9), ("plopp", st["brief"] + .12, -13), ("zisch", st["schaum"], -10), ("wusch", st["live"] - .12, -16), ("tick", st["live_nah"], -18), ("plopp", st["laden"] + .02, -14), ("ding", br + 1.66, -14)]
for name, sound, delta, gain in [
    ("wiese","tick",.23,-21),("warum","plopp",.13,-17),
    ("altstadt","wusch",-.28,-15),("rennen","plopp",.06,-14),("rennen","tick",.32,-18),
    ("rennen","wusch",.8,-16),("ziel","ding",.03,-15),("dritter","bumm",.05,-14),
    ("leer","wusch",-.24,-17),("frage","plopp",.15,-15),("fall","zisch",.3,-17),
    ("mehr","kasse",1.54,-16),("noe","plopp",.13,-14),("modell","ding",0,-18),
    ("tropical","wusch",-.25,-15),("raspberry","plopp",0,-13),("blau","plopp",0,-13),
    ("tore","bumm",.16,-12),("garage","wusch",-.22,-13),("wow1","tick",0,-18),
    ("wow2","wusch",-.27,-17),("wow3","ding",0,-16),("pool","wusch",-.26,-15),
    ("du","plopp",.03,-16),("drei","plopp",.08,-14),("drei","plopp",.4,-14),
    ("drei","plopp",.72,-14),("drei","ding",1,-15),("alles","wusch",-.28,-15),
    ("hebel","tick",.32,-14),("flug","plopp",.04,-9),("flug","zisch",.2,-11),
    ("qualm","zisch",.13,-15),("decke","wusch",-.22,-18),("hoch","wusch",-.21,-12),
    ("kippt","krach",.1,-9),("fall","krach",.06,-6),("fall","bumm",.38,-9),
    ("sturz","wusch",-.25,-12),("oh","krach",.1,-12),("nein","bumm",.13,-14)]:
    FX.append((sound,st[name]+delta,gain))
n = int(SR * N / FPS); M = pyln.Meter(SR); lufs = lambda a: M.integrated_loudness(np.tile(a, int(np.ceil(SR * 1.2 / len(a)))) if len(a) < SR * 1.2 else a); vo, fx, still = (np.zeros(n, np.float32) for _ in range(3)); VL = -14.6
def put(bus, a, at, g=0.): i = max(0, int(at * SR)); a = a[:max(0, n - i)]; bus[i:i + len(a)] += a * db(g)
K = "highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=0.1:ratio=3.5:attack=6:release=90:makeup=2"
# Dopasowanie głosu z różnych mikrofonów. Korekcja wysokości jest
# stała w obrębie wypowiedzi i zachowuje formanty, czas oraz akcenty.
from scipy.signal import butter,sosfilt,welch
pitch={"wer":1.1,"frueher":1.5,"braucht":-1.0,"sorten":.35,"auto":-1.8,"meer":0,
       "toast":1.85,"nase":-1.05,"camper":2.35,"ende":-2.4}
centres=[150,330,750,1600,3200,6400]
def color(x):
    hz,power=welch(x,SR,nperseg=2048)
    dbs=np.array([10*np.log10(1e-12+power[(hz>f*.7)&(hz<=1.41*f)].sum()) for f in centres])
    return dbs-np.mean(dbs[1:5])
def level(x):
    k=int(.03*SR)
    rms=np.sqrt(1e-12+np.mean(x[:len(x)//k*k].reshape(-1,k)**2,axis=1))
    v=20*np.log10(rms)
    return np.percentile(v[v>np.percentile(v,93)-18],63)
def prepare(l):
    x=F.lade(l["pfad"])
    if l["key"]=="ende":
        # Dłuższy wybrzmiewający koniec zamiast uciętego „nein”.
        src=F.lade(Z / "7129099091690130693.mp4")
        x=np.concatenate([F.rand(src[round(a*SR):round(b*SR)],.007,.027)
                          for a,b in [(8.28,9.75),(11.02,12.9)]])
        assert len(x)==round(l["dauer"]*SR)
    if l["key"]=="auto":
        # Domknij trzecie „wow” wybrzmieniem z pliku źródłowego.
        tail=F.lade(Z / "7478652858661948694.mp4")[round(21.20*SR):round(21.92*SR)]
        tail=F.ff(tail,"highpass=f=155:p=2,highpass=f=130:p=2")
        tail=F.rand(tail*db(-16-level(tail)),.09,.21)
        x=np.concatenate((F.rand(x[:-len(tail)],.003,.06),tail))
    if l["key"] in ("ende","auto","sorten"):
        folder=F.ROH("e14stadt2")
        sf.write(folder/l["pfad"].name,x,SR,subtype="FLOAT")
    h=pitch[l["key"]]
    af="highpass=f=82,lowpass=f=13200"
    if h:af+=f",rubberband=pitch={2**(h/12):.6f}:formant=preserved:pitchq=quality"
    y=F.ff(np.pad(x,(0,SR//6)),af)[:len(x)]
    y*=db(-16-level(y))
    # Ogranicz szum pomiędzy słowami w klipach plenerowych.
    if l["key"] in {"auto","meer","camper","nase","toast","frueher"}:
        y=F.ff(np.pad(y,(0,SR//40)),"afftdn=nr=7:nf=-36:gs=5:tn=0,agate=threshold=0.024:ratio=2.3:range=0.15:attack=4:release=125")[SR//40:]
    # Szum ulicy i garażu jest słyszalny nawet po separacji wokalu.
    # Wygaszaj tylko pomiędzy słowami, na miękkich zboczach.
    for a,b in {"auto":[(1.23,1.55),(3.75,3.98),(4.36,4.76),(5.09,5.36),(5.82,5.99)],
                "meer":[(1.31,1.53),(1.83,2.52),(2.97,3.15)],"nase":[(2.07,2.5)],
                "camper":[(.01,.36),(1.64,1.89)],"toast":[(3.21,3.59)]}.get(l["key"],[]):
        y*=np.interp(np.arange(len(y))/SR,[a-.055,a+.05,b-.06,b+.025],[1,.21,.21,1])
    return y
raw={l["key"]:prepare(l) for l in L if l["art"]=="orig"}
target=np.median([color(v) for v in raw.values()],axis=0)+[0,-1,0,.4,1.8,.7]
def monte(key):
    x=raw[key]
    diff=np.clip((target-color(x))*.8,-4.5,4.5)
    eq=",".join(f"equalizer=f={f}:t=q:w=1.38:g={g:.2f}" for f,g in zip(centres,diff))
    x=F.ff(x,eq+",acompressor=threshold=0.105:ratio=3.0:attack=4:release=90:makeup=2")
    # Łagodne wyrównanie krótkich fraz bez podciągania szumów w ciszy.
    from scipy.ndimage import gaussian_filter1d
    k=480
    power=np.mean(np.pad(x,(0,(-len(x))%k)).reshape(-1,k)**2,1)
    env=10*np.log10(1e-10+gaussian_filter1d(power,7))
    center=np.percentile(env,75)
    d=np.clip((center-env)*.53,-3.5,4.5)*np.clip((env-center+24)/9,0,1)
    z=x*db(np.interp(np.arange(len(x)),np.arange(len(env))*k+k/2,gaussian_filter1d(d,4)))
    # Wspólny cel dla słyszalnych sylab i LUFS całej wypowiedzi.
    # Wyrównaj różnice redukcji szczytów, mierząc każdy klip po limiterze.
    z*=db(-11.45-lufs(z))
    z=F.ff(z,"alimiter=limit=0.548:attack=4:release=68:level=false:latency=true")
    z*=db(-11.5-lufs(z)+{"wer":1.55,"braucht":.42,"camper":.51}.get(key,0))
    print("Monte",key,"LUFS",round(lufs(z),2),"pitch st",pitch[key],"EQ",diff.round(1))
    return F.rand(z)
for l in L:
    if l["art"]=="orig":a=monte(l["key"])
    else:
        a = F.ff(F.lade(l["pfad"]), K)
        a = F.rand(a * db(VL-2.85-lufs(a)))
    if l["key"]=="ab":
        lo,hi=int(.90*SR),int(.975*SR)
        h=int(.008*SR)
        cut=lo+h//2+np.argmin(np.convolve(a[lo:hi]**2,np.ones(h),"valid"))
        a=np.concatenate((F.rand(a[:cut],.001,.005),np.zeros(round(crash*SR)),F.rand(a[cut:],.005,.001)))
    put(vo,a,l["at"])
    still[int(l["at"] * SR):int((l["at"] + l["dauer"]) * SR)] = 1
for q, at, g in FX: put(fx, (zisch if q == "zisch" else F.synth(q)).astype(np.float32), at, g)
# Ten sam lokalny master co stadt_e02_build i stadt_e03_build.
mu=F.lade(pathlib.Path.home() / "remotion-shorts/public/stadt/e01v3/music_orig.wav")[:n]
assert len(mu)==n
sec=np.arange(n)/SR
duck=np.interp(sec,[0,st["drei"]+.87,st["drei"]+1.12,st["alles"]-.12,st["alles"],st["hoch"],st["kippt"],st["oh"],st["nein"],N/FPS],[0,0,3,3,0,0,-8,-8,0,0])
for l in L:
    if l["art"]=="orig":
        t=l["at"];end=t+l["dauer"]
        duck-=2.2*np.interp(sec,[t-.13,t+.04,end-.05,end+.19],[0,1,1,0])
mu=F.rand(mu * db(VL-14-lufs(mu)) * 10**(duck/20),.015,.15)
goal=-11.32
x = (vo + mu + fx).astype(np.float32); x[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR)); I = lambda a: M.integrated_loudness(np.stack([a, a], 1)); g = goal - I(x)
for _ in range(6):
    o = F.ff(x * db(g), f"aresample=192000,alimiter=limit={db(-2.25):.4f}:attack=3:release=50:level=false:latency=true,aresample={SR}")[:n]; d = goal - I(o); g += d
    if abs(d) < .1: break
o = np.pad(o, (0, n - len(o))); P = ROOT / "public/stadt/e14film"; P.mkdir(exist_ok=True); sf.write(P / "mix.wav", np.stack([o, o], 1), SR, subtype="PCM_16"); tp = 20 * np.log10(np.abs(resample_poly(o, 4, 1)).max())
k = int(.05 * SR); env = np.array([np.sqrt(np.mean(o[i:i + k] ** 2)) for i in range(0, n - k, k)]); leise = max((len(s) for s in "".join("." if v < db(-45) else "#" for v in env).split("#")), default=0) * .05
old=sf.read(ROOT/"out/e14_v1_backup/mix.wav")[0][:,0] if (ROOT/"out/e14_v1_backup/mix.wav").exists() else None
if old is not None:
    base=json.loads((ROOT/"out/e14_v1_backup/timeline.json").read_text("utf8"))
    for l in L:
        if l["art"]!="orig": continue
        v=next(x for x in base["lines"] if x["key"]==l["key"])
        a=o[round(l["at"]*SR):round((l["at"]+l["dauer"])*SR)]
        b=old[v["s"]*800:v["e"]*800]
        print("DELTA",l["key"],round(I(a),1),round(I(a)-I(b),1))
(P / "timeline.json").write_text(json.dumps(dict(fps=FPS, frames=N, audio=None, ohne_ruf=True, blitz=[shots[1]["s"]], lines=[dict(art=l["art"], key=l["key"], s=fr(l["at"]), e=fr(l["at"] + l["dauer"]), words=l["words"]) for l in L], shots=shots), ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{N / FPS:.2f} s, {I(o):.1f} LUFS, szczyt {tp:.1f} dB, głos {lufs(vo[still > 0]) - lufs((mu + fx)[still > 0]):.0f} dB nad resztą, najdłuższa cisza {leise:.2f} s"); print([(q["id"], round((q["e"] - q["s"]) / 60, 2)) for q in shots]); assert abs(I(o) - goal) < .4 and tp < -1.9 and leise < .4
