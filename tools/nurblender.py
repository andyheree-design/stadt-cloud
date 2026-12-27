# B-74: świat E12+ ma pochodzić z Blendera. Skanuje pliki sceny: bryły liczone kodem (geometrie three, dawne pudełka/kule) tylko z listy wyjątków.
# python tools/nurblender.py          → 0 = OK, 1 = nowa bryła z kodu
import re, sys
D = "src/videos/stadt/"; FILES = ["Stadt12.tsx", "Regal12.tsx", "e12Shots.tsx", "Einwohner12.tsx", "e13Shots.tsx", "Riese13.tsx"]
MUSTER = re.compile(r"<(boxGeometry|sphereGeometry|cylinderGeometry|coneGeometry|torusGeometry|capsuleGeometry|octahedronGeometry|icosahedronGeometry|RoundedBox|RB|Ball|Box|Satz11|Schwarm|Katze9|Tauben11|Voegel9|Klasse11|Werkstatt11)\b")
# wyjątki: rzecz jest światłem, cząsteczką, napisem albo zmienia kształt w ruchu; uzasadnienie obowiązkowe
AUSN = {"Himmel13": "niebo (światło)", "Lichterkette12": "kabel wyginany w filmie, żarówki z Blendera", "Staub12": "cząstki kurzu", "Splitter12": "lecące odłamki", "Spaene12": "wióry spod wiertła", "Noten12": "nuty (napisy)", "Wort12": "napis", "Preis12": "napis", "Ortsschild12": "tablica z żywym tekstem", "Verbot12": "tablica z żywym tekstem", "Tag12": "imię", "Funken12": "iskry", "Haken12": "dawna bryła, nieużywana w E12", "Mutter12": "dawna bryła tylko do porównania", "RegalAlt12": "dawna bryła tylko do porównania", "Megafon12": "dawna bryła tylko do porównania", "Schrauber12": "dawna bryła tylko do porównania", "Tisch12": "dawna bryła tylko do porównania"}
bad = 0
for f in FILES:
    s = open(D + f, encoding="utf-8").read(); K = [(m.start(), m[1]) for m in re.finditer(r"^(?:export )?(?:const|let) (\w+)", s, re.M)]
    cnt = {}
    for m in MUSTER.finditer(s):
        if s.startswith("<Schwarm g={form12(", m.start()): continue  # chmara brył z Blendera
        if "meshBasicMaterial" in s[m.start():m.start() + 130] and "transparent" in s[m.start():m.start() + 260] or re.search(r"meshBasicMaterial color=.#ffe03a", s[m.start():m.start() + 130]): continue  # światło, fala dźwięku, błysk
        n = next((x for p, x in reversed(K) if p <= m.start()), "?")
        if n not in AUSN: cnt.setdefault(n, []).append(m[1])
    for n, l in cnt.items(): bad += len(l); print(f"B-74 {f} {n}: {len(l)}× {', '.join(sorted(set(l)))}")
# komplet plików: brak jednego GLB = scena się nie wczyta
import subprocess
R = subprocess.run(["node", "tools/glb_da.cjs"], capture_output=True, text=True, encoding="utf-8"); fehlt = R.stdout.splitlines() + (["lista modeli nieczytelna: " + R.stderr[-160:]] if R.returncode else [])
for x in fehlt: print("B-74 brak pliku", x)
bad += len(fehlt)
print("NURBLENDER", "OK" if not bad else f"FAIL: {bad} brył z kodu lub brakujących plików"); sys.exit(1 if bad else 0)
