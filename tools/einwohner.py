"""Mieszkańcy = osoby, które skomentowały film na @larpstadt. python tools/einwohner.py [--offline] [--sperren NR]
Pełne nicki i treść zostają TYLKO lokalnie (JARVIS-STUDIO/output/stadt/einwohner/db.json). Do repo trafia numer, imię i zawód.
TikTok: dopisz ręcznie linie „nick<TAB>komentarz” do einwohner/tiktok.txt. Numer mieszkańca nigdy się nie zmienia."""
import concurrent.futures as cf, json, pathlib, re, subprocess, sys, tempfile
sys.stdout.reconfigure(encoding="utf-8")
D = pathlib.Path.home() / "JARVIS-STUDIO/output/stadt/einwohner"; D.mkdir(parents=True, exist_ok=True); DB = D / "db.json"
OUT = pathlib.Path(__file__).resolve().parents[1] / "public/stadt/einwohner.json"
db = json.loads(DB.read_text(encoding="utf-8")) if DB.exists() else {}
BOESE = re.compile(r"hurens|nutte|fick|fotze|nazi|hitler|schwuchtel|nigg|kanak|missgeb|porn|sex(?!y?seven)|http|www\.|\.com|telegram", re.I)
NAMEN = """alexander alex alina aljona alois amir amy angelika anelm anna ali baris belinda ben boss chayenne christiane christopher daliver david deniz denis diana didi domi donis elaheh eman emely emine emir enver fatima fofo franzi franzis gabi gabriel goeksa halime hasret hatice hazar henry hirao ines jan jannis jeannette jenny jennifer jens jinie jonas juliane julian jumana kayra khaled lena lennart leon lucas luca lukas madina maiki maisaa manuel maria matteo matthias max melanie mehmet mia michelle mikail mohamed mohammed mouataz mujtaba nabil nadine natalie natascha nathalie naya nazarali nicole nihat noel nour olga palina patricia patrick paul peer rahmane rene robert rosa samuel sarah sascha selo sibel simon slavica steffen steffi stephanie svenja synthia tamara tanja teya thalia thamer tim tom vera viktor vivien yesim yilmaz yusef jörg arijeta kakra""".split()
def kurz(h):
    """pokazujemy tylko pierwszy człon: imię albo wymyślony nick bez cyfr"""
    s = re.sub(r"-[a-z0-9]{3,6}$", "", h.lstrip("@")); s = re.sub(r"\d{3,}$", "", s); low = s.lower()
    for n in sorted(NAMEN, key=len, reverse=True):
        if low.startswith(n) or (re.search(r"[a-z][A-Z]", s) and low.endswith(n) and len(n) > 3): return n.upper()
    p = [q for q in re.split(r"[_.\-\d]+|(?<=[a-zäöüß])(?=[A-ZÄÖÜ])", s) if len(q) > 2]
    if len(p) > 1 or (p and any(c.isupper() for c in h[1:])): return p[0].upper()[:10]
    return "NACHBAR"  # jeden ciąg bez granicy: może być nazwiskiem, więc nie pokazujemy
def beruf(t):
    t = t.lower()
    for b, r in (("bus", r"muss rau"), ("beschwerde", r"nervt|dumm|aufhören|oh nein"), ("chor", r"hu+s+|huzz|hust"), ("mathe", r"6\D{0,3}7|66|60\+|six|seven"), ("polizei", r"stern|⭐|^\d+$"), ("reporter", r"\?|warum|was ist")):
        if re.search(r, t): return b
    return "nachbar"
def lade():
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--print", "id", "https://www.youtube.com/@larpstadt/shorts"], capture_output=True, text=True, timeout=60); ids = r.stdout.split(); assert ids, r.stderr[-300:]
    T = tempfile.mkdtemp()
    def eins(i):
        subprocess.run(["yt-dlp", "-q", "--no-warnings", "--skip-download", "--write-comments", "--extractor-args", "youtube:max_comments=2000,2000,0,0", "--write-info-json", "-o", f"{T}/%(id)s", f"https://www.youtube.com/watch?v={i}"], timeout=110, capture_output=True)
        p = pathlib.Path(T) / f"{i}.info.json"
        if not p.exists(): return i, None
        return i, [c for c in json.loads(p.read_text(encoding="utf-8")).get("comments") or [] if not c.get("author_is_uploader")]
    with cf.ThreadPoolExecutor(4) as ex: R = list(ex.map(eins, ids))
    bad = [i for i, c in R if c is None]
    if bad: print("BRAK komentarzy z:", bad)
    return [dict(id=c["id"], wer="yt:" + c["author"], text=c["text"], t=c.get("timestamp") or 0) for _, L in R if L for c in L]
K = [] if "--offline" in sys.argv else lade()
tt = D / "tiktok.txt"
if tt.exists(): K += [dict(id=f"tt:{l}", wer="tt:" + l.split("\t")[0], text=l.split("\t")[-1], t=9e9) for l in tt.read_text(encoding="utf-8").splitlines() if "\t" in l]
neu = 0
for c in sorted(K, key=lambda c: c["t"]):
    if c["wer"] not in db: db[c["wer"]] = dict(nr=len(db) + 1, k={}, sperre=bool(BOESE.search(c["wer"]))); neu += 1
    db[c["wer"]]["k"][c["id"]] = c["text"][:300]
if "--sperren" in sys.argv:
    n = int(sys.argv[sys.argv.index("--sperren") + 1])
    for v in db.values(): v["sperre"] |= v["nr"] == n
DB.write_text(json.dumps(db, ensure_ascii=False, indent=1), encoding="utf-8")
L = [dict(nr=v["nr"], name=kurz(w.split(":", 1)[1]), beruf=beruf(" ".join(v["k"].values())), stufe=min(3, len(v["k"]))) for w, v in sorted(db.items(), key=lambda q: q[1]["nr"]) if not v["sperre"] and not any(BOESE.search(t) for t in v["k"].values())]
OUT.write_text(json.dumps(L, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
from collections import Counter
print("mieszkańców:", len(L), "nowych:", neu, "ukrytych:", len(db) - len(L), dict(Counter(x["beruf"] for x in L)), "stopnie", dict(Counter(x["stufe"] for x in L)))
print(" ".join(f"{x['nr']}{x['name']}" for x in L))
