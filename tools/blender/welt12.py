# E12+: cały świat z Blendera, część 1: ulica → public/stadt/w12/<nazwa>.glb
# "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P tools/blender/welt12.py -- haus_spaeti turm …
# Dom: front w z = 0 patrzy na +z, środek x = 0, stoi na y = 0, głębokość w −z. Napisy szyldów dokłada film (Schild), tu jest deska pod nie.
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import modelle12 as M
from modelle12 import box, dreh, zyl, ball, torus, rohr, loft, blatt, neu, mit, buch, buecher, topfpflanze, vase, karton, BUNT, PI
M.OUT = os.path.join(os.path.dirname(M.OUT), "w12")
WEISS, HOLZ, HOLZD, STEIN, STEIND = "#fff6e6", "#b9783f", "#6b3f22", "#cdbfae", "#9b8d80"

# ───────── ściany, okna, dachy ─────────
def linien(a, b, extra, schritt=.34):
    k = sorted({round(x, 4) for x in [a, b, *[e for e in extra if a < e < b]]}); o = []
    for p, q in zip(k, k[1:]): n = max(1, math.ceil((q - p) / schritt)); o += [p + (q - p) * i / n for i in range(n)]
    return o + [b]
def wand(w, h, loch, f, y0=0, z=0, m="putz", oben=None, r=(0, 0, 0), p=(0, 0, 0)):  # siatka z otworami (x0, y0, x1, y1); oben(x) = wysokość szczytu
    X = linien(-w / 2, w / 2, [v for l in loch for v in (l[0], l[2])]); Y = linien(y0, h, [v for l in loch for v in (l[1], l[3])]); bm = bmesh.new(); V = {}
    def v(x, y): k = (round(x, 4), round(y, 4)); V[k] = V.get(k) or bm.verts.new((x, y, z)); return V[k]
    top = oben or (lambda x: h)
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]):
            if any(l[0] - 1e-3 <= a and b <= l[2] + 1e-3 and l[1] - 1e-3 <= c and d <= l[3] + 1e-3 for l in loch): continue
            q = []
            for x, y in ((a, c), (b, c), (b, d), (a, d)):
                e = v(x, min(y, top(x)))
                if e not in q: q.append(e)
            if len(q) > 2 and (min(d, top(a)) > c + 1e-3 or min(d, top(b)) > c + 1e-3): bm.faces.new(q)
    ob = neu(bm, m, f, p, r, glatt=False)
    return ob
def laibung(x0, y0, x1, y1, t, f, m="putz"):  # ościeże: cztery ścianki w głąb muru
    bm = bmesh.new(); P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; A = [bm.verts.new((x, y, 0)) for x, y in P]; B = [bm.verts.new((x, y, -t)) for x, y in P]
    for i in range(4): bm.faces.new([A[i], B[i], B[(i + 1) % 4], A[(i + 1) % 4]])
    ob = neu(bm, m, f, glatt=False); ob.data.flip_normals()
def vorhang(x0, x1, y0, y1, z, f):  # pofałdowana zasłona
    bm = bmesh.new(); n = 14; R = []
    for y in (y0, (y0 + y1) / 2, y1): R.append([bm.verts.new((x0 + (x1 - x0) * i / n, y, z + math.sin(i * 1.9) * .022)) for i in range(n + 1)])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new([a[i], a[i + 1], b[i + 1], b[i]])
    neu(bm, "stoff", f, winkel=80)
def blumen(w, seed, p, topf="#8a5230"):  # skrzynka z kwiatami pod oknem
    R = random.Random(seed)
    with mit(p):
        box(w, .13, .17, topf, (0, .065, 0), m="holz", rad=.015, seg=1); box(w + .03, .025, .2, topf, (0, .13, 0), m="holz", rad=.008, seg=1)
        for i in range(int(w / .055)): blatt(.13 + R.random() * .07, .022, R.choice(["#3f9b3a", "#57b545", "#2f8236"]), (-w / 2 + .04 + i * .055, .13, R.uniform(-.04, .05)), (-1.1 + R.random() * .6, R.random() * 6.28, 0))
        c = R.choice(BUNT); c2 = R.choice(BUNT)
        for i in range(int(w / .075)):
            x, y, z = -w / 2 + .05 + i * .075, .2 + R.random() * .1, R.uniform(-.02, .1); fb = c if i % 3 else c2
            for k in range(5): ball(.02, fb, (x + math.cos(k * 1.257) * .024, y + math.sin(k * 1.257) * .024, z), m="blatt", s=(1, 1, .5), sub=1)
            ball(.014, "#ffd23f", (x, y, z + .008), m="blatt", sub=1)
def fenster(x, y, w, h, seed, rahmen=WEISS, laden=None, kasten=True, bogen=False, warm=None, einfass=STEIN):
    R = random.Random(seed); t = .16
    with mit((x, y, 0)):
        laibung(-w / 2, 0, w / 2, h, t, einfass)
        for q in (-1, 1): box(.09, h + .06, .05, einfass, (q * (w / 2 + .045), h / 2, .015), m="stein", rad=.01, seg=1); box(.05, h, .05, rahmen, (q * (w / 2 - .025), h / 2, -t + .04), m="lackholz", rad=.008, seg=1)
        for yy in (.025, h - .025): box(w, .05, .05, rahmen, (0, yy, -t + .04), m="lackholz", rad=.008, seg=1)
        box(.035, h, .04, rahmen, (0, h / 2, -t + .045), m="lackholz", rad=.006, seg=1); box(w, .03, .035, rahmen, (0, h * .66, -t + .045), m="lackholz", rad=.006, seg=1)
        box(w + .3, .06, .16, einfass, (0, -.03, .06), m="stein", rad=.014, seg=1)  # parapet
        if bogen:
            for i in range(9): a = PI * (i + .5) / 9; box(.11, .13, .07, einfass if i != 4 else STEIND, (math.cos(a) * (w / 2 + .05), h + math.sin(a) * .16 + .02, .025), (0, 0, a - PI / 2), m="stein", rad=.012, seg=1)
        else: box(w + .24, .1, .09, einfass, (0, h + .05, .03), m="stein", rad=.014, seg=1); box(w + .32, .03, .13, einfass, (0, h + .115, .045), m="stein", rad=.008, seg=1)
        bm = bmesh.new(); q = [bm.verts.new(v) for v in ((-w / 2, 0, -t + .02), (w / 2, 0, -t + .02), (w / 2, h, -t + .02), (-w / 2, h, -t + .02))]; bm.faces.new(q); neu(bm, "scheibe", "#a8d8f4", glatt=False)
        bm = bmesh.new(); q = [bm.verts.new(v) for v in ((-w / 2, 0, -.42), (w / 2, 0, -.42), (w / 2, h, -.42), (-w / 2, h, -.42))]; bm.faces.new(q); neu(bm, "leucht" if warm else "putz", warm or "#5a4038", glatt=False)
        c = R.choice(["#ff8f7a", "#ffe6a8", "#a9dcf0", "#ffffff", "#f7b4d0", "#bfe39a"]); vorhang(-w / 2, -w * .17, 0, h, -.22, c); vorhang(w * .17, w / 2, 0, h, -.22, c)
        if R.random() < .5: vase(R.choice([-.08, .08]), R.choice(BUNT), seed) if False else ball(.07, R.choice(BUNT), (R.choice([-.1, .1]), .08, -.2), m="keramik", sub=2, s=(1, 1.2, 1))
        if laden:
            for q in (-1, 1):
                with mit((q * (w / 2 + .1 + w * .24), h / 2, .05), (0, -q * .12, 0)):
                    b = w * .46
                    for s in (-1, 1): box(.05, h, .035, laden, (s * (b / 2 - .025), 0, 0), m="lackholz", rad=.006, seg=1); box(b, .06, .035, laden, (0, s * (h / 2 - .03), 0), m="lackholz", rad=.006, seg=1)
                    for i in range(int(h / .075) - 1): box(b - .08, .055, .012, laden, (0, -h / 2 + .09 + i * .075, 0), (.6, 0, 0), m="lackholz", rad=0)
        if kasten: blumen(w + .06, seed + 5, (0, .0, .15))
def ziegeldach(w, tief, y, hoehe, f, seed, quer=False, ueber=.22):
    # dachówki: karpiówka w rzędach na zakład. quer = szczyt do ulicy (kalenica wzdłuż z), inaczej kalenica wzdłuż x
    R = random.Random(seed); L, B = (tief + ueber * 2, w / 2 + ueber) if quer else (w + .06, tief / 2 + ueber); schr = math.hypot(B, hoehe * B / (B - ueber)); al = math.atan2(hoehe, B - ueber); nl = max(3, round(L / .24)); nb = max(3, round(schr / .27)); tl, tb = L / nl, schr / nb
    def ton(k): c = [int(f[i:i + 2], 16) for i in (1, 3, 5)]; return "#" + "".join(f"{max(0, min(255, round(v * k))):02x}" for v in c)
    toene = [ton(k) for k in (.84, .93, 1, 1.07, 1.14)]
    with mit((0, y + hoehe, -tief / 2), (0, PI / 2 if quer else 0, 0)):
        for s in (0, 1):
            with mit((0, 0, 0), (0, PI * s, 0)):
                gr = {c: bmesh.new() for c in toene}
                for i in range(nb + 1):
                    for j in range(nl + (i % 2)):
                        x = -L / 2 + (j + (.5 if i % 2 == 0 else 0)) * tl; u = i * tb + .1; dz, dy = math.cos(al), -math.sin(al)
                        if u > schr + .05 or abs(x) > L / 2: continue
                        bm = gr[R.choice(toene)]; P = []
                        for a, lo in ((-.5, .05), (-.32, 0), (0, -.03), (.32, 0), (.5, .05)):  # zaokrąglony dół
                            for k, hoch in ((0, .012), (1, .045)): uu = u - tb * .75 + k * (tb * 1.02 - lo * 1.2); hh = hoch + (.02 if abs(a) < .4 else .0); P.append(bm.verts.new((x + a * tl * .97, dy * uu + hh * dz, dz * uu - hh * dy)))
                        for k in range(4): bm.faces.new([P[k * 2], P[k * 2 + 1], P[k * 2 + 3], P[k * 2 + 2]])
                        U = [bm.verts.new((v.co.x, v.co.y - .03 * dz, v.co.z + .03 * dy)) for v in P[1::2]]
                        for k in range(4): bm.faces.new([P[k * 2 + 1], U[k], U[k + 1], P[k * 2 + 3]])
                for c, bm in gr.items(): neu(bm, "ziegel", c, winkel=50) if bm.verts else bm.free()
                box(L, .03, schr, HOLZD, (0, -math.sin(al) * schr / 2 - .02, math.cos(al) * schr / 2), (al, 0, 0), m="holz", rad=0)
                rohr([(-L / 2, -math.sin(al) * schr - .03, math.cos(al) * schr + .05), (L / 2, -math.sin(al) * schr - .03, math.cos(al) * schr + .05)], .05, "#8a97a3", m="metall", k=8)  # rynna
        n = round(L / .26)
        for i in range(n): zyl(.085, L / n * 1.08, toene[i % 3 + 1], (-L / 2 + (i + .5) * L / n, .02, 0), (0, 0, PI / 2), m="ziegel", n=10, fase=.01, q2=.075)
def schornstein(x, y, z, seed):
    with mit((x, y, z)):
        for i in range(7):
            for j in range(4): a = j * PI / 2; box(.2, .085, .1, ["#b8553a", "#c96a48", "#a64a33"][(i * 3 + j + seed) % 3], (math.cos(a) * .13 + (.05 if i % 2 else -.05) * math.sin(a), i * .098, math.sin(a) * .13 + (.05 if i % 2 else -.05) * math.cos(a)), (0, a + PI / 2, 0), m="stein", rad=.01, seg=1)
        box(.46, .06, .46, STEIN, (0, .7, 0), m="stein", rad=.015); zyl(.085, .2, "#c96a48", (0, .82, 0), m="ton", n=16)
def gaube(x, y, z, f, dach, seed):  # lukarna z okienkiem
    with mit((x, y, z)):
        wand(.8, .95, [(-.24, .12, .24, .62)], f, oben=lambda q: .72 + (.4 - abs(q)) * .55)
        for q in (-1, 1): box(.03, .7, .9, f, (q * .4, .35, -.45), m="putz", rad=0); box(.56, .04, 1.05, dach, (q * .24, .86, -.42), (0, 0, -q * .5), m="ziegel", rad=.012, seg=1)
        with mit((0, 0, 0)): fenster(0, .12, .48, .5, seed, kasten=False)
def balken(w, h, y0, f=HOLZD, seed=0, oben=None):  # szachulec
    z = .025; n = max(3, round(w / .85)); top = oben or (lambda x: h); d = dict(m="holz", rad=.01, seg=1)
    for i in range(n + 1): x = -w / 2 + .06 + (w - .12) * i / n; H = min(h, top(x)) - y0; H > .15 and box(.11, H, .06, f, (x, y0 + H / 2, z), **d)
    if not oben:
        for y in (y0 + .06, h - .06): box(w, .12, .07, f, (0, y, z), **d)
        for i in (0, n - 1): a = -w / 2 + .06 + (w - .12) * (i + .5) / n; L = math.hypot((w - .12) / n, h - y0) * .92; box(.09, L, .05, f, (a, (y0 + h) / 2, z - .008), (0, 0, (1 if i else -1) * math.atan2((w - .12) / n, h - y0)), **d)

# ───────── sklepy: wnętrza (podłoga y = .16, z od −1.45 do −.2) ─────────
def brett(w, x, y, z, f="#e6b980", t=.26): box(w, .035, t, f, (x, y, z), m="holz", rad=.006, seg=1)
def flasche(x, y, z, f, s=1.0): dreh([(0, 0), (.032, 0), (.034, .1), (.03, .13), (.012, .17), (.012, .21), (0, .21)], f, (x, y, z), m="plastik", n=8)
def in_spaeti(R):
    for q in (-1, 1):  # lodówki z napojami
        with mit((q * .72, .16, -1.2)):
            box(.8, 1.62, .4, "#e8edf5", (0, .81, -.12), rad=.03); box(.68, 1.3, .02, "#dff4ff", (0, .84, .09), m="leucht", rad=0)
            for i in range(4):
                brett(.68, 0, .24 + i * .31, .14, "#b8c4d4", .16)
                for j in range(7): flasche(-.29 + j * .097, .26 + i * .31, .15, R.choice(BUNT))
    with mit((0, .16, -.62)):
        box(1.5, .62, .4, "#8b3ff0", (0, .31, 0), rad=.03); box(1.6, .05, .5, "#ffe03a", (0, .645, 0), rad=.015)
        for j in range(12): box(.09, .13, .05, R.choice(BUNT), (-.66 + j * .12, .735, R.uniform(-.1, .12)), (0, R.uniform(-.4, .4), 0), m="karton", rad=.01, seg=1)
def in_handy(R):
    for i in range(3):
        brett(2.3, 0, .62 + i * .42, -1.3)
        for j in range(9):
            with mit((-1.02 + j * .255, .64 + i * .42, -1.27), (-.18, 0, 0)): box(.12, .24, .018, "#23252f", (0, .12, 0), rad=.02, seg=2); box(.1, .2, .004, R.choice(BUNT), (0, .12, .011), m="leucht", rad=.008, seg=1)
    box(1.7, .6, .42, "#1f7bff", (0, .46, -.6), rad=.03); box(1.78, .04, .5, "#ffffff", (0, .78, -.6), rad=.012)
    for j in range(5): box(.11, .015, .2, "#23252f", (-.6 + j * .3, .81, -.55), (0, R.uniform(-.6, .6), 0), rad=.006, seg=1); rohr([(-.6 + j * .3, .815, -.5), (-.56 + j * .3, .82, -.42), (-.5 + j * .3, .815, -.46)], .006, "#ff4d3d", k=5)
def in_baecker(R):
    for i in range(3):
        brett(2.3, 0, .72 + i * .4, -1.3, HOLZ, .32)
        for j in range(7 + i): ball(.1, R.choice(["#d9964a", "#c27a34", "#e8b066"]), (-1.0 + j * 2.0 / (6 + i), .8 + i * .4, -1.26 + R.uniform(-.03, .03)), (0, R.random() * 3, 0), m="ton", s=(1.35, .72, .85), sub=2, rau=.06, seed=j)
    box(2.2, .55, .4, "#e07a1f", (0, .44, -.6), rad=.03); brett(2.2, 0, .74, -.6, "#fff3dc", .46)
    for j in range(6):
        x = -.9 + j * .36
        if j % 2: torus(.075, .026, "#b56a2a", (x, .79, -.58), (PI / 2, 0, 0), m="ton", n=18, k=8); torus(.05, .024, "#b56a2a", (x + .05, .79, -.6), (PI / 2, 0, 0), m="ton", n=14, k=8)
        else: zyl(.11, .11, ["#ff9ec2", "#fff3dc", "#7a4526"][j // 2], (x, .82, -.6), m="keramik", n=20, fase=.02); [ball(.018, "#e8202a", (x + math.cos(k) * .075, .89, -.6 + math.sin(k) * .075), m="keramik", sub=1) for k in (0, 1.26, 2.5, 3.77, 5)]
def in_barber(R):
    for q in (-1, 1):
        with mit((q * .62, .16, -.75)):
            zyl(.2, .04, "#c8ccd8", (0, .02, 0), m="chrom", n=22); zyl(.05, .3, "#c8ccd8", (0, .18, 0), m="chrom", n=12); box(.46, .12, .44, "#c4242c", (0, .4, 0), m="lack", rad=.05); box(.44, .55, .11, "#c4242c", (0, .7, -.2), (-.15, 0, 0), m="lack", rad=.05); box(.24, .16, .09, "#c4242c", (0, 1.05, -.27), m="lack", rad=.04)
            for s in (-1, 1): box(.07, .06, .36, "#23252f", (s * .26, .58, .0), rad=.025); rohr([(s * .26, .42, .1), (s * .26, .56, .1)], .015, "#c8ccd8", m="chrom", k=8)
        box(.72, .85, .03, "#d8a24a", (q * .62, 1.42, -1.43), m="holz", rad=.02); box(.62, .75, .02, "#cfe8f4", (q * .62, 1.42, -1.41), m="chrom", rad=.01, seg=1); brett(.8, q * .62, .92, -1.36)
        for j in range(5): flasche(q * .62 - .28 + j * .14, .94, -1.34, R.choice(BUNT))
def in_nagel(R):
    for i in range(4):
        brett(2.2, 0, .85 + i * .27, -1.34, "#ffffff", .14)
        for j in range(16): x = -1.02 + j * .136; c = R.choice(BUNT); zyl(.032, .07, c, (x, .9 + i * .27, -1.33), m="lack", n=10); zyl(.014, .07, "#23252f", (x, .97 + i * .27, -1.33), n=8)
    for q in (-1, 1):
        box(.85, .05, .42, "#ffffff", (q * .58, .72, -.62), m="lack", rad=.02); zyl(.04, .55, "#ff9ec2", (q * .58, .43, -.62), m="metall", n=12); zyl(.18, .03, "#ff9ec2", (q * .58, .17, -.62), m="metall", n=20); rohr([(q * .85, .74, -.7), (q * .85, 1.02, -.7), (q * .7, 1.1, -.62)], .014, "#c8ccd8", m="chrom", k=8); ball(.07, "#fff2c0", (q * .68, 1.08, -.6), m="leucht", sub=2, s=(1, .6, 1)); ball(.12, "#ff4f9a", (q * .45, .77, -.58), m="stoff", s=(1.4, .4, .9), sub=2)
def in_gym(R):
    for i in range(3):
        rohr([(-1.05, .4 + i * .36, -1.2), (1.05, .4 + i * .36, -1.2)], .03, "#4a5060", m="metall", k=8)
        for j in range(5):
            x = -.86 + j * .43; q = .11 - i * .02; zyl(.02, .3, "#c8ccd8", (x, .5 + i * .36, -1.12), (0, 0, PI / 2), m="chrom", n=10)
            for s in (-1, 1): zyl(q, .09, BUNT[(i + j) % 8], (x + s * .12, .5 + i * .36, -1.12), (0, 0, PI / 2), m="gummi", n=6, fase=.015)
    box(.95, .1, .32, "#ff4d3d", (0, .55, -.62), m="lack", rad=.04)
    for q in (-1, 1): box(.06, .36, .3, "#4a5060", (q * .36, .33, -.62), m="metall", rad=.012); rohr([(q * .52, .17, -.8), (q * .52, 1.2, -.8)], .028, "#4a5060", m="metall", k=8)
    rohr([(-.95, 1.14, -.76), (.95, 1.14, -.76)], .02, "#c8ccd8", m="chrom", k=8)
    for q in (-1, 1):
        for k, c in ((.72, "#ff4d3d"), (.79, "#2f8bff"), (.85, "#ffc021")): zyl(.24 - (k - .72) * .5, .055, c, (q * k, 1.14, -.76), (0, 0, PI / 2), m="gummi", n=26)
def in_blumen(R):
    for i in range(3):
        brett(2.3, 0, .36 + i * .34, -1.28 + i * -.03 + (2 - i) * .22, HOLZ, .3)
        for j in range(6):
            x, y, z = -.98 + j * .39, .38 + i * .34, -1.28 + (2 - i) * .22; dreh([(0, 0), (.07, 0), (.095, .17), (.085, .17), (.07, .14), (0, .14)], ["#c8d4dc", "#e2643a", "#2f8bff"][(i + j) % 3], (x, y, z), m="metall", n=14); c = R.choice(BUNT)
            for k in range(7): a = k * 2.4; q = .025 * math.sqrt(k) * 1.5; h = .3 + R.random() * .08; rohr([(x, y + .12, z), (x + math.cos(a) * q, y + h, z + math.sin(a) * q)], .005, "#3f9b3a", m="blatt", k=4); ball(.038, c, (x + math.cos(a) * q, y + h, z + math.sin(a) * q), m="blatt", sub=1, s=(1, .7, 1)); ball(.016, "#ffd23f", (x + math.cos(a) * q, y + h + .024, z + math.sin(a) * q), m="blatt", sub=1)
            blatt(.2, .04, "#57b545", (x, y + .14, z), (-.7, j, 0))
def in_fahrschule(R):
    for j, (c, n) in enumerate((("#e8202a", 3), ("#1d4fd8", 24), ("#ffc021", 4), ("#e8202a", 8), ("#e8202a", 24))):
        with mit((-.95 + j * .475, 1.35, -1.38)): zyl(.19, .02, c, (0, 0, 0), (PI / 2, PI / n if n in (4, 8) else 0, 0), m="lack", n=n, fase=.004); zyl(.13, .024, "#ffffff", (0, 0, .002), (PI / 2, PI / n if n in (4, 8) else 0, 0), m="lack", n=n, fase=.004); rohr([(0, -.18, 0), (0, -1.15, 0)], .016, "#aab4c0", m="metall", k=8)
    box(1.4, .06, .5, "#ffffff", (0, .74, -.62), m="lack", rad=.02)
    for q in (-1, 1): box(.05, .56, .42, "#17a05a", (q * .62, .44, -.62), rad=.012)
    with mit((-.2, .78, -.6), (0, .4, 0), .19): M.auto()
    dreh([(0, 0), (.09, 0), (.09, .015), (.06, .02), (.012, .24), (0, .24)], "#ff7a2d", (.45, .77, -.6), n=16)
INNEN = {"spaeti": in_spaeti, "handy": in_handy, "baecker": in_baecker, "barber": in_barber, "nagel": in_nagel, "gym": in_gym, "blumen": in_blumen, "fahrschule": in_fahrschule}
FARBE = {"spaeti": ("#8b3ff0", "#ffe03a"), "handy": ("#1f7bff", "#ffffff"), "baecker": ("#e07a1f", "#fff3dc"), "barber": ("#c4242c", "#ffffff"), "nagel": ("#ff4f9a", "#ffd0e4"), "gym": ("#26283a", "#7dff6a"), "blumen": ("#ffb81f", "#ffffff"), "fahrschule": ("#17a05a", "#ffe03a")}
def markise(w, y, a, b, t=.62):  # materiał w pasy, zwis i falbana
    n = round(w / .24); s = w / n
    for i in range(n):
        x = -w / 2 + (i + .5) * s; f = a if i % 2 else b; bm = bmesh.new(); R = []
        for k in range(6): u = k / 5; R.append([bm.verts.new((x + q * s / 2, y - u * .3 - math.sin(u * PI) * .03, .04 + u * t)) for q in (-1, 1)])
        for k in range(7): p = PI * k / 6; R.append([bm.verts.new((x - math.cos(p) * s / 2 * 1, y - .3 - .09 - math.sin(p) * .06, .04 + t + .004))]) if False else None
        for p, q in zip(R, R[1:]): bm.faces.new([p[0], p[1], q[1], q[0]])
        F = [bm.verts.new((x - math.cos(PI * k / 6) * s / 2, y - .37 - math.sin(PI * k / 6) * .06, .045 + t)) for k in range(7)]; bm.faces.new([R[-1][0], R[-1][1], *F[::-1]]); neu(bm, "markise", f, winkel=30)
    rohr([(-w / 2, y - .3, .04 + t), (w / 2, y - .3, .04 + t)], .018, "#c8ccd8", m="metall", k=8)
    for q in (-1, 1): rohr([(q * w / 2, y - .02, .03), (q * w / 2, y - .3, .04 + t)], .014, "#c8ccd8", m="metall", k=6)
def laden(art, w, R):  # parter: witryna, drzwi, wnętrze, markiza, deska szyldu; zwraca otwór w ścianie
    a, b = FARBE[art]; bw = min(3.0, w - .7); x0, x1 = -bw / 2, bw / 2
    box(w, .16, .3, STEIND, (0, .08, -.1), m="stein", rad=.02); box(1.0, .1, .4, STEIN, (x1 - .45, .05, .16), m="stein", rad=.02)
    box(bw, .02, 1.4, "#c98f55", (0, .16, -.75), m="holz", rad=0); wand(bw, 2.02, [], "#ffe9c4", y0=.16, z=-1.47); box(bw, .02, 1.4, WEISS, (0, 2.0, -.75), m="putz", rad=0)
    for q in (-1, 1): box(.03, 1.86, 1.4, "#ffdfae", (q * bw / 2, 1.08, -.75), m="putz", rad=0)
    for q in (-.7, .7): zyl(.13, .06, "#fff2c0", (q, 1.93, -.7), m="leucht", n=20, q2=.09)
    INNEN[art](R); tx = x1 - .86
    for x in (x0 + .04, tx, x1 - .04): box(.08, 1.84, .1, a, (x, 1.08, -.06), m="lackholz", rad=.012, seg=1)
    for y, h in ((.24, .16), (1.68, .05), (1.97, .08)): box(bw, h, .1, a, (0, y, -.06), m="lackholz", rad=.012, seg=1)
    for u, v in ((x0 + .08, tx - .04), (tx + .04, x1 - .08)):
        bm = bmesh.new(); bm.faces.new([bm.verts.new(q) for q in ((u, .32, -.07), (v, .32, -.07), (v, 1.93, -.07), (u, 1.93, -.07))]); neu(bm, "scheibe2", "#cfeaf8", glatt=False)
    box(.78, .34, .05, a, (tx + .41, .36, -.05), m="lackholz", rad=.02); rohr([(tx + .13, .85, .0), (tx + .13, .85, .06), (tx + .13, 1.25, .06), (tx + .13, 1.25, .0)], .018, "#ffc021", m="chrom", k=8)
    box(min(w - .3, 2.75), .46, .1, b if art != "nagel" else a, (0, 2.22, .1), m="lackholz", rad=.02); box(min(w - .2, 2.85), .05, .16, a, (0, 2.475, .11), m="lackholz", rad=.012)
    markise(bw + .2, 2.0, a, b); return (x0, .16, x1, 2.0)

# ───────── domy ─────────
def haus(w, stock, f, dachf, dach, seed, art=None, fach=False, laden_=None, quer=True, tief=3.4, einf=STEIN, back=False):
    R = random.Random(seed); EG, OG = 2.6, 1.72; H = EG + OG * stock; hoehe = w * .52 if quer else tief * .42; mw = "backstein" if back else "putz"
    if art: L = laden(art, w, R)
    else:
        L = None; loch0 = [(-w * .32 - .3, .95, -w * .32 + .3, 1.9), (w * .32 - .3, .95, w * .32 + .3, 1.9), (-.42, .1, .42, 2.05)]
        fenster(-w * .32, .95, .6, .95, seed + 40, laden=laden_, einfass=einf); fenster(w * .32, .95, .6, .95, seed + 41, laden=laden_, einfass=einf); laibung(-.42, .1, .42, 2.05, .2, einf)
        tf = R.choice(["#1f6a8a", "#a8322a", "#2f7a4a", "#8a4f2a"]); box(.84, 1.95, .07, tf, (0, 1.07, -.17), m="lackholz", rad=.02)
        for i in range(3): [box(.3, .42, .03, tf, (q * .19, .42 + i * .58, -.125), m="lackholz", rad=.025) for q in (-1, 1)]
        ball(.035, "#ffc021", (.32, 1.02, -.09), m="chrom", sub=2); box(1.3, .1, .45, STEIN, (0, .05, .2), m="stein", rad=.02); box(1.25, .12, .4, einf, (0, 2.15, .14), m="stein", rad=.03)
        for q in (-1, 1): box(.12, .28, .26, einf, (q * .52, 1.98, .08), m="stein", rad=.03); topf_(q * .72, .32, seed + q)
    wand(w, EG, [L] if L else loch0, f if not back else "#d98a6a", m=mw); box(w + .06, .14, .14, einf, (0, EG, .04), m="stein", rad=.03); box(w + .12, .05, .2, einf, (0, EG + .08, .06), m="stein", rad=.012)
    n = 3 if w > 3.4 else 2; fw, fh = .56, .98
    for s in range(stock):
        y0 = EG + OG * s; xs = [(-w / 2 + w * (i + .5) / n) for i in range(n)]
        wand(w, y0 + OG, [(x - fw / 2, y0 + .42, x + fw / 2, y0 + .42 + fh) for x in xs], f if not back else "#d98a6a", y0=y0, m=mw)
        for i, x in enumerate(xs): fenster(x, y0 + .42, fw, fh, seed * 10 + s * 4 + i, laden=laden_ if not fach else None, kasten=(i + s + seed) % 3 != 0, bogen=back, einfass=einf, warm="#ffd98a" if (i * 2 + s + seed) % 4 == 0 else None)
        if fach: balken(w, y0 + OG, y0, seed=seed)
    for q in (-1, 1): wand(tief, H, [], f if not back else "#d98a6a", z=0, m=mw, r=(0, q * PI / 2, 0), p=(q * w / 2, 0, -tief / 2))
    if not back:  # boniowane narożniki
        for i in range(int((H - .2) / .3)): [box(.3 if i % 2 else .2, .27, .09, einf, (q * (w / 2 - (.13 if i % 2 else .08)), .3 + i * .3, .01), m="stein", rad=.02, seg=1) for q in (-1, 1)]
    if quer:
        gieb = lambda x: H + hoehe * (1 - abs(x) / (w / 2)); lx = [(-.26, H + .3, .26, H + 1.0)]
        wand(w, H + hoehe, lx, f if not back else "#d98a6a", y0=H, m=mw, oben=gieb); fenster(0, H + .3, .52, .7, seed + 77, kasten=False, bogen=back, einfass=einf, warm="#ffd98a")
        if fach: balken(w, H + hoehe, H, oben=gieb)
        if dach == "stufen":
            for i in range(6): x = w / 2 * (1 - i / 6) - w / 24; y = H + hoehe * (i + 1) / 6; [box(w / 12 + .04, hoehe / 6 + .26, .3, f if not back else "#d98a6a", (q * x, y - .02, -.1), m=mw, rad=.012, seg=1) for q in (-1, 1)]; [box(w / 12 + .1, .07, .38, einf, (q * x, y + hoehe / 12 + .13, -.1), m="stein", rad=.015, seg=1) for q in (-1, 1)]
        if dach == "stufen":
            with mit((0, 0, -.32)): ziegeldach(w - .5, tief - .34, H, hoehe * .84, dachf, seed, quer=True, ueber=.02)
        else: ziegeldach(w, tief, H, hoehe, dachf, seed, quer=True, ueber=.2)
        if dach != "stufen":
            for q in (-1, 1): L_ = math.hypot(w / 2 + .2, hoehe * (w / 2 + .2) / (w / 2)); a = math.atan2(hoehe, w / 2); box(L_, .16, .06, HOLZD, (q * (w / 2 + .2) / 2, H + hoehe - math.sin(a) * L_ / 2 - .02, .19), (0, 0, -q * a), m="holz", rad=.012, seg=1)
    else:
        ziegeldach(w, tief, H, hoehe, dachf, seed, quer=False); box(w + .1, .16, .22, einf, (0, H - .04, .08), m="stein", rad=.03)
        for i in range(round(w / .3)): box(.09, .11, .16, einf, (-w / 2 + .15 + i * .3, H - .17, .07), m="stein", rad=.015, seg=1)
        for x in ((-w / 4, w / 4) if w > 3.5 else (0,)): gaube(x, H + .16, -.42, f if not back else "#d98a6a", dachf, seed + 90 + int(x))
    schornstein(w * .28, H + hoehe * (.35 if quer else .75), -tief * .55, seed); x = w / 2 - .09
    rohr([(x, H - .1, .12), (x, .5, .12), (x, .34, .2)], .045, "#8a97a3", m="metall", k=8)
    for i in range(3 + stock): torus(.05, .012, "#6a7682", (x, .8 + i * 1.3, .12), (PI / 2, 0, 0), m="metall", n=12, k=6)
def topf_(x, z, seed):
    with mit((x, 0, z), (0, seed, 0), .8): M.topfpflanze(0, 1.0, abs(seed) + 1, BUNT[seed % 8])
HAEUSER = {
    "spaeti": dict(w=3.8, stock=2, f="#ffd27a", dachf="#d0713c", dach="spitz", seed=1, art="spaeti", laden_="#2f8a6a"),
    "baecker": dict(w=3.8, stock=2, f="#fff1d6", dachf="#c05a35", dach="spitz", seed=2, art="baecker", fach=True),
    "nagel": dict(w=4.0, stock=2, f="#ff9ab8", dachf="#7a8f8c", dach="flach", seed=3, art="nagel", quer=False, laden_="#ffffff"),
    "blumen": dict(w=3.8, stock=3, f="#8fd46a", dachf="#d0713c", dach="stufen", seed=4, art="blumen", einf="#fff1d6"),
    "handy": dict(w=3.7, stock=3, f="#58b8ee", dachf="#bd6236", dach="stufen", seed=5, art="handy", einf="#fff6e6", laden_=None),
    "barber": dict(w=3.7, stock=2, f="#d98a6a", dachf="#5f7f8c", dach="stufen", seed=6, art="barber", back=True, einf="#fff1d6"),
    "gym": dict(w=4.1, stock=2, f="#b99af0", dachf="#a85a3a", dach="flach", seed=7, art="gym", quer=False, laden_="#6a3fc0"),
    "fahrschule": dict(w=3.7, stock=2, f="#ffe39a", dachf="#c05a35", dach="spitz", seed=8, art="fahrschule", fach=True),
    "wohn1": dict(w=3.8, stock=2, f="#ff8f6c", dachf="#7a8f8c", dach="spitz", seed=9, laden_="#fff1d6"),
    "wohn2": dict(w=3.6, stock=3, f="#7fcbe8", dachf="#d0713c", dach="flach", seed=10, quer=False, laden_="#2f6f9a"),
    "wohn3": dict(w=3.7, stock=2, f="#fff1d6", dachf="#c05a35", dach="spitz", seed=11, fach=True),
    "wohn4": dict(w=3.6, stock=3, f="#d98a6a", dachf="#5f7f8c", dach="stufen", seed=12, back=True, einf="#fff1d6"),
}
def pyramide(b, y, h, f, seed):  # hełm wieży: cztery połacie z dachówek
    R = random.Random(seed); al = math.atan2(h, b); schr = math.hypot(b, h); nb = round(schr / .3); T = ["#" + "".join(f"{max(0, min(255, round(int(f[i:i + 2], 16) * k))):02x}" for i in (1, 3, 5)) for k in (.84, .94, 1, 1.08, 1.15)]
    for s in range(4):
        with mit((0, y + h, 0), (0, s * PI / 2, 0)):
            gr = {c: bmesh.new() for c in T}
            for i in range(nb):
                u0, u1 = i * schr / nb, (i + 1) * schr / nb + .06; br = b * 2 * (i + 1) / nb; n = max(1, round(br / .3)); dz, dy = math.cos(al), -math.sin(al)
                for j in range(n):
                    bm = gr[R.choice(T)]; x = -br / 2 + (j + .5) * br / n; w = br / n * .48; q = i / (i + 1); P = [bm.verts.new((xx, dy * u + hh * dz, dz * u - hh * dy)) for xx, u, hh in ((x * q - w * q, u0, .01), (x * q + w * q + .001, u0, .01), (x + w, u1 - .05, .05), (x + w * .5, u1, .055), (x - w * .5, u1, .055), (x - w, u1 - .05, .05))]; bm.faces.new(P)
                    U = [bm.verts.new((v.co.x, v.co.y - .035 * dz, v.co.z + .035 * dy)) for v in P[2:]]
                    for k in range(3): bm.faces.new([P[2 + k], U[k], U[k + 1], P[3 + k]])
            for c, bm in gr.items(): neu(bm, "ziegel", c, winkel=40) if bm.verts else bm.free()
        a = s * PI / 2 + PI / 4; rohr([(0, y + h, 0), (math.sin(a) * b * 1.414, y, math.cos(a) * b * 1.414)], .075, T[0], m="ziegel", k=8)
def turm():  # wieża zegarowa: front w z = +2,4, środek w 0
    B, f, g = 2.4, "#ffcf5a", "#fff1d6"
    box(5.3, .9, 5.3, STEIND, (0, .45, 0), m="stein", rad=.06)
    for s in range(4):
        with mit((0, 0, 0), (0, s * PI / 2, 0)), mit((0, 0, B)):
            L = [(-.95, 0, .95, 3.0)] if s == 0 else []; wand(4.8, 5.6, L, f); wand(4.8, 9.2, [(-.42, 6.5, .42, 8.0)], f, y0=5.6); wand(4.8, 13.2, [], f, y0=9.2)
            fenster(0, 6.5, .84, 1.5, 70 + s, bogen=True, einfass=g, warm="#ffd98a")
            for y, h in ((5.6, .22), (9.2, .22), (13.2, .3)): box(5.0, h, .24, g, (0, y, .06), m="stein", rad=.03); box(5.1, .07, .34, STEIN, (0, y + h / 2 + .03, .08), m="stein", rad=.015)
            for i in range(43): [box(.62 if i % 2 else .42, .27, .1, g if i % 3 else STEIN, (q * (2.4 - (.28 if i % 2 else .18)), 1.05 + i * .3 - .1, .02), m="stein", rad=.02, seg=1) for q in (-1, 1) if 1.05 + i * .3 < 13.1]
            R = random.Random(s + 60)
            for i in range(26):  # odsłonięte cegły w grupach
                x, y = R.uniform(-1.75, 1.75), R.uniform(3.9, 12.8)
                if abs(x) < .8 and (y < 3.9 or 6 < y < 8.6) or math.hypot(x, y - 11.2) < 1.75: continue
                for a, b in ((0, 0), (.27, 0), (.13, .11), (-.14, .11), (.0, .22)): R.random() < .8 and box(.24, .09, .035, R.choice(["#e0a040", "#d98f3a", "#f0b552", "#c97f35"]), (x + a, y + b, .006), m="stein", rad=.012, seg=1)
            for i in range(17): box(.13, .17, .22, g, (-2.24 + i * .28, 12.98, .1), m="stein", rad=.02, seg=1)
            with mit((0, 11.2, .06)):  # zegar
                zyl(1.5, .12, "#c98a1f", (0, 0, 0), (PI / 2, 0, 0), m="chrom", n=56, fase=.03); zyl(1.32, .06, "#fffaf0", (0, 0, .06), (PI / 2, 0, 0), m="keramik", n=56); torus(1.4, .07, "#ffc021", (0, 0, .08), m="chrom", n=56)
                for i in range(60): a = i * PI / 30; d = i % 5 == 0; box(.09 if d else .025, .26 if d else .09, .03, "#23252f", (math.sin(a) * (1.12 if d else 1.2), math.cos(a) * (1.12 if d else 1.2), .1), (0, 0, -a), m="lack", rad=.006, seg=1)
                for a, l, w in ((.9, .72, .11), (4.35, 1.02, .075)): box(w, l, .03, "#23252f", (math.sin(a) * l * .42, math.cos(a) * l * .42, .125), (0, 0, -a), m="lack", rad=.012)
                zyl(.11, .06, "#ffc021", (0, 0, .15), (PI / 2, 0, 0), m="chrom", n=20)
            if s == 0:  # brama
                laibung(-.95, 0, .95, 3.0, .5, g, m="stein")
                for q in (-1, 1):
                    box(.94, 2.95, .1, "#8a4f2a", (q * .475, 1.5, -.42), m="lackholz", rad=.02); [box(.68, .74, .05, "#a5633a", (q * .475, .5 + i * .95, -.36), m="lackholz", rad=.03) for i in range(3)]; torus(.09, .02, "#ffc021", (q * .14, 1.4, -.3), m="chrom", n=20); [box(.5, .07, .03, "#3a3f4a", (q * .66, .3 + i * 1.2, -.33), m="metall", rad=.01, seg=1) for i in range(3)]
                    box(.3, 3.2, .3, g, (q * 1.2, 1.6, .12), m="stein", rad=.04); box(.42, .16, .42, STEIN, (q * 1.2, 3.26, .14), m="stein", rad=.03); rohr([(q * 1.75, 2.5, .05), (q * 1.75, 2.7, .34), (q * 1.75, 2.55, .42)], .025, "#3a3f4a", m="metall", k=8); ball(.14, "#ffe6a0", (q * 1.75, 2.38, .42), m="leucht", sub=2); zyl(.17, .08, "#3a3f4a", (q * 1.75, 2.54, .42), m="metall", n=16, q2=.05)
                box(3.1, .3, .5, g, (0, 3.45, .16), m="stein", rad=.04); [box(2.6 - i * .3, .14, .5, STEIN, (0, .07 + i * .0, .75 - i * .22), m="stein", rad=.02) for i in range(1)]
                blumen(1.3, 91, (0, 6.42, .22))
    pyramide(2.75, 13.4, 5.2, "#e07a35", 5); zyl(.05, 1.6, "#ffc021", (0, 19.2, 0), m="chrom", n=12); ball(.2, "#ffc021", (0, 18.7, 0), m="chrom")
    box(.9, .05, .04, "#ffc021", (0, 19.6, 0), m="chrom", rad=.01); ball(.16, "#ffc021", (.38, 19.82, 0), m="chrom", s=(1.4, .9, .5), sub=2); loft([[(.6, 19.8, -.02), (.62, 19.8, .02), (.62, 19.9, 0)], [(.86, 19.98, -.02), (.88, 19.98, .02), (.88, 20.2, 0)]], "#ffc021", m="chrom")
    for q in (-1, 1):
        for z in (-1, 1): zyl(.34, 1.1, f, (q * 2.35, 13.75, z * 2.35), m="putz", n=20); dreh([(.46, 0), (.03, 1.1), (0, 1.12)], "#c05a35", (q * 2.35, 14.3, z * 2.35), m="ziegel", n=20); ball(.07, "#ffc021", (q * 2.35, 15.45, z * 2.35), m="chrom", sub=2)
# ───────── ulica: bruk i mała architektura ─────────
def strasse(seed=0):  # odcinek 4,41 m (z = 0 … −4,41), kamienie sztuka po sztuce, rynsztok, krawężnik; wierzch na y = 0
    R = random.Random(seed); F = ["#e2cfb8", "#d2bfa8", "#eddcc6", "#c4b2a0", "#d9c4ac", "#f2dfc2"]
    box(7.6, .04, 4.41, "#b39c84", (0, -.1, -2.205), m="stein", rad=0)
    for j in range(14):
        for i in range(-7, 8):
            x = i * .42 + (.21 if j % 2 else 0)
            if abs(x) < 2.98: box(.4 + R.uniform(-.012, .008), .1, .296 + R.uniform(-.01, .006), R.choice(F), (x, -.052 + R.uniform(-.007, .002), -.157 - j * .315), (R.uniform(-.012, .012), R.uniform(-.02, .02), R.uniform(-.01, .01)), m="stein", rad=.028, seg=2)
    for q in (-1, 1):
        for j in range(7): box(.26, .08, .61, "#7f8894", (q * 3.17, -.062, -.315 - j * .63), m="stein", rad=.02, seg=1); box(.4, .1, .615, F[j % 3 * 2] if j % 3 else "#d2c4b2", (q * 3.52, -.045, -.315 - j * .63), m="stein", rad=.022, seg=1)
    with mit((3.17, -.02, -2.2)): [box(.2, .012, .02, "#3a3f4a", (0, 0, -.12 + i * .04), m="metall", rad=0) for i in range(7)]
def stand(k):  # stragan: 0 owoce, 1 warzywa, 2 sery i miód; przód +z
    R = random.Random(k + 3); D = (("#17a0a0", "#ffffff"), ("#e8402f", "#fff3dc"), ("#ffb81f", "#ffffff"))[k]
    for q in (-1, 1):
        for z, h in ((-.5, 2.25), (.5, 2.0)): box(.07, h, .07, HOLZ, (q * .98, h / 2, z), m="holz", rad=.012, seg=1)
    box(2.0, .06, .9, HOLZ, (0, .72, 0), m="holz", rad=.015)
    for i in range(9): box(.2, .62, .03, ["#c98a4c", "#b9783f", "#d49a5c"][i % 3], (-.88 + i * .22, .38, .46), m="holz", rad=.01, seg=1)
    n = 10
    for i in range(n):  # daszek w pasy z falbaną
        bm = bmesh.new(); x0, x1 = -1.1 + i * .22, -1.1 + (i + 1) * .22; P = [[bm.verts.new((x, 2.36 - u * .32 - math.sin(u * PI) * .05, -.68 + u * 1.5)) for x in (x0, x1)] for u in (0, .25, .5, .75, 1)]
        for a, b in zip(P, P[1:]): bm.faces.new([a[0], a[1], b[1], b[0]])
        F_ = [bm.verts.new(((x0 + x1) / 2 - math.cos(PI * t / 6) * .11, 1.93 - math.sin(PI * t / 6) * .07, .825)) for t in range(7)]; bm.faces.new([P[-1][0], P[-1][1], *F_[::-1]]); neu(bm, "markise", D[i % 2], winkel=30)
    for r in range(2):
        for c in range(4):
            with mit((-.72 + c * .48, .78 + (1 - r) * .16, -.18 + r * .4), (.28, 0, 0)):
                for q in (-1, 1): box(.44, .11, .02, "#d9a566", (0, .055, q * .17), m="holz", rad=.005, seg=1); box(.02, .11, .34, "#d9a566", (q * .21, .055, 0), m="holz", rad=.005, seg=1)
                box(.42, .02, .34, "#b9783f", (0, .01, 0), m="holz", rad=0); art = (r * 4 + c + k * 3) % 8; f = ["#e8202a", "#ff8a1f", "#8bc53f", "#ffd21f", "#7a3fb0", "#3f9b3a", "#ff5f5f", "#f0b83a"][art]
                if k == 2 and r == 0: [(zyl(.075, .13, "#ffb81f", (-.13 + i * .13, .12, 0), m="keramik", n=16), zyl(.078, .03, "#ffffff", (-.13 + i * .13, .2, 0), m="papier", n=16)) for i in range(3)]
                elif k == 2: [zyl(.13, .09, ["#ffd75a", "#ffe9a0", "#f0a030"][(c + i) % 3], (-.1 + i * .19, .1 + i * .02, 0), (.2 * i, 0, 0), m="keramik", n=20, fase=.02) for i in range(2)]
                else:
                    for i in range(15): ball(.052, f, (-.16 + (i % 5) * .08, .1 + (i // 10) * .04 + R.uniform(-.01, .015), -.11 + (i // 5 % 3) * .1), m="keramik", s=(1, .95 if art % 3 else 1.3, 1), sub=2)
                    if art in (0, 1, 6): [blatt(.07, .02, "#57b545", (-.12 + i * .12, .17, .02), (-.6, i * 2, 0)) for i in range(3)]
    with mit((.72, 1.02, -.32)): zyl(.02, .3, "#c8ccd8", (0, .1, 0), m="chrom", n=10); zyl(.13, .02, "#c8ccd8", (0, .26, 0), m="chrom", n=24); box(.2, .1, .14, "#e8402f", (0, 0, 0), m="lack", rad=.02)
def cafe():  # stolik, dwa krzesła, parasol, kawa i ciasto
    zyl(.42, .035, "#ffffff", (0, .74, 0), m="lack", n=36, fase=.012); torus(.42, .014, "#c98a1f", (0, .74, 0), (PI / 2, 0, 0), m="chrom", n=40, k=8); zyl(.035, .72, "#2f4a5a", (0, .37, 0), m="metall", n=14); dreh([(0, 0), (.27, 0), (.25, .03), (.06, .07), (0, .08)], "#2f4a5a", m="metall", n=28)
    zyl(.026, 2.2, HOLZ, (0, 1.4, 0), m="holz", n=12)
    for i in range(12):  # czasza
        bm = bmesh.new(); a0, a1 = i * PI / 6, (i + 1) * PI / 6; P = [[bm.verts.new((math.sin(a) * q, y, math.cos(a) * q)) for a in (a0, a1)] for q, y in ((.02, 2.52), (.45, 2.42), (.85, 2.25), (1.12, 2.04), (1.12, 1.93))]
        for a, b in zip(P, P[1:]): bm.faces.new([a[0], a[1], b[1], b[0]])
        neu(bm, "markise", "#17a0a0" if i % 2 else "#ffffff", winkel=30); a = a0; rohr([(0, 2.48, 0), (math.sin(a) * 1.1, 2.03, math.cos(a) * 1.1)], .009, HOLZ, m="holz", k=5)
    ball(.045, "#ffc021", (0, 2.56, 0), m="chrom", sub=2)
    for a in (.7, 3.6):
        with mit((math.sin(a) * .74, 0, math.cos(a) * .74), (0, a + PI, 0)):
            zyl(.2, .035, "#ff7a2d", (0, .46, 0), m="lack", n=28, fase=.012)
            for q in (-1, 1): rohr([(q * .17, 0, .17), (q * .14, .45, .12)], .013, "#2f4a5a", m="metall", k=8); rohr([(q * .19, 0, -.2), (q * .15, .46, -.15), (q * .16, .8, -.2), (q * .1, .98, -.22), (0, 1.02, -.22)], .013, "#2f4a5a", m="metall", k=8)
            rohr([(-.1, .5, -.16), (-.05, .7, -.19), (0, .99, -.22)], .009, "#2f4a5a", m="metall", k=6); rohr([(.1, .5, -.16), (.05, .7, -.19), (0, .99, -.22)], .009, "#2f4a5a", m="metall", k=6)
    for x, z in ((-.18, .1), (.16, -.14)):
        zyl(.09, .012, "#ffffff", (x, .765, z), m="keramik", n=24); dreh([(0, 0), (.035, 0), (.055, .07), (.048, .07), (.032, .012), (0, .012)], "#ffffff", (x, .77, z), m="keramik", n=20); zyl(.046, .004, "#6b4226", (x, .83, z), m="keramik", n=18); torus(.022, .007, "#ffffff", (x + .065, .805, z), m="keramik", n=14, k=6)
    zyl(.1, .012, "#ffd0e4", (.17, .765, .16), m="keramik", n=24)
    with mit((.17, .77, .16)): loft([[(-.05, 0, .06), (.05, 0, .06), (0, 0, -.07)], [(-.05, .06, .06), (.05, .06, .06), (0, .06, -.07)]], "#ff9ec2", m="keramik"); ball(.018, "#e8202a", (0, .075, .03), m="keramik", sub=2)
def fahrrad(f="#17a0a0"):  # przód +x
    for x in (-.52, .52):
        torus(.33, .024, "#23252f", (x, .35, 0), m="gummi", n=44, k=8); torus(.305, .01, "#c8ccd8", (x, .35, 0), m="chrom", n=44, k=6); zyl(.03, .08, "#c8ccd8", (x, .35, 0), (PI / 2, 0, 0), m="chrom", n=12)
        for i in range(14): a = i * PI / 7; rohr([(x, .35, 0), (x + math.cos(a) * .305, .35 + math.sin(a) * .305, 0)], .0028, "#dfe5ee", m="chrom", k=4)
        rohr([(x + math.cos(a) * .38, .35 + math.sin(a) * .38, 0) for a in [PI * (.05 + .8 * i / 10) + (.25 if x < 0 else 0) for i in range(11)]], .02, f, m="lack", k=6)
    for a, b, q in (((-.12, .3, 0), (-.24, .82, 0), .022), ((-.12, .3, 0), (.36, .74, 0), .026), ((-.22, .72, 0), (.34, .82, 0), .022), ((-.52, .35, 0), (-.12, .3, 0), .015), ((-.52, .35, 0), (-.22, .72, 0), .014), ((.52, .35, 0), (.33, .9, 0), .02), ((-.24, .8, 0), (-.27, .93, 0), .015)): rohr([a, b], q, f if q > .0151 else "#c8ccd8", m="lack" if q > .0151 else "chrom", k=10)
    rohr([(.14, 1.02, .27), (.3, 1.05, .2), (.35, .98, 0), (.3, 1.05, -.2), (.14, 1.02, -.27)], .014, "#c8ccd8", m="chrom", k=8)
    for q in (-1, 1): zyl(.022, .12, "#8a4f2a", (.12, 1.02, q * .29), (PI / 2, .5 * q, 0), m="gummi", n=12); rohr([(-.12, .3, q * .06), (-.12 + q * .13, .3 - q * .1, q * .08)], .011, "#c8ccd8", m="chrom", k=6); box(.1, .02, .07, "#23252f", (-.12 + q * .13, .3 - q * .1, q * .13), rad=.006, seg=1)
    ball(.12, "#8a4f2a", (-.29, .95, 0), m="stoff", s=(1.2, .35, .8), sub=2); torus(.085, .008, "#c8ccd8", (-.12, .3, .05), m="chrom", n=24, k=6); ball(.05, "#fff2c0", (.44, .88, 0), m="leucht", sub=2)
    with mit((.58, .86, 0)):  # koszyk z kwiatami
        for i in range(4): y = i * .055; rohr([(math.cos(a) * (.13 + y * .25), y, math.sin(a) * (.16 + y * .25)) for a in [k * PI / 8 for k in range(16)]], .011, "#d9a566", m="holz", k=5, zu=True)
        for k in range(14): a = k * PI / 7; rohr([(math.cos(a) * .13, 0, math.sin(a) * .16), (math.cos(a) * .172, .17, math.sin(a) * .202)], .007, "#b9783f", m="holz", k=4)
        for k in range(9): a = k * 2.4; q = .035 * math.sqrt(k); ball(.045, BUNT[k % 8], (math.cos(a) * q, .2 + (k % 3) * .03, math.sin(a) * q), m="blatt", sub=1); blatt(.14, .03, "#57b545", (math.cos(a) * q, .14, math.sin(a) * q), (-.7, k, 0))
def briefkasten():
    zyl(.045, .8, "#4a5060", (0, .4, 0), m="metall", n=14); zyl(.16, .04, "#4a5060", (0, .02, 0), m="metall", n=20); box(.5, .62, .36, "#ffc800", (0, 1.05, 0), m="lack", rad=.05, seg=4); box(.54, .06, .4, "#e8ac00", (0, 1.37, 0), m="lack", rad=.025); box(.36, .035, .03, "#23252f", (0, 1.24, .18), rad=.008); box(.4, .025, .05, "#e8ac00", (0, 1.275, .2), (.4, 0, 0), m="lack", rad=.008); box(.2, .13, .012, "#ffffff", (0, 1.0, .185), m="papier", rad=.006); [box(.14, .01, .004, "#5a6478", (0, 1.035 - i * .025, .193), rad=0) for i in range(3)]; torus(.045, .009, "#23252f", (0, .85, .186), m="lack", n=20, bogen=PI * 1.3); box(.15, .1, .008, "#ffffff", (.08, 1.27, .21), (.3, .2, .35), m="papier", rad=.002, seg=1)
def saeule():  # słup ogłoszeniowy; plakaty z tekstem dokłada film
    dreh([(0, 0), (.62, 0), (.62, .16), (.55, .22), (.52, .3), (.52, 2.3), (.56, 2.34), (.62, 2.4), (.62, 2.48), (.56, 2.52)], "#efe6d6", m="stein", n=48); dreh([(.66, 2.5), (.6, 2.6), (.42, 2.8), (.2, 2.96), (.07, 3.04), (0, 3.05)], "#2f8a78", m="metall", n=48); ball(.08, "#ffc021", (0, 3.1, 0), m="chrom", sub=2); torus(.6, .03, "#ffc021", (0, 2.44, 0), (PI / 2, 0, 0), m="chrom", n=48, k=8)
    for i in range(16): a = i * PI / 8; box(.06, .1, .05, "#2f8a78", (math.sin(a) * .6, 2.5, math.cos(a) * .6), (0, a, 0), m="metall", rad=.012, seg=1)
def kegel():
    box(.34, .03, .34, "#e8541f", (0, .015, 0), m="gummi", rad=.012); P = [(.13, .03), (.108, .13), (.085, .23), (.062, .33), (.04, .43), (.026, .5)]
    for i, (a, b) in enumerate(zip(P, P[1:])): dreh([a, b] + ([(0, b[1])] if i == 4 else []), "#ffffff" if i % 2 else "#ff6a1f", m="gummi", n=28)
def balkon(k):  # płyta, konsole, kuta balustrada, kwiaty; ściana w z = 0
    f = ("#26283a", "#ffffff", "#1f6a5a", "#8a322a")[k]; box(1.7, .1, .72, STEIN, (0, -.05, .33), m="stein", rad=.025); box(1.76, .035, .78, "#fff1d6", (0, .01, .34), m="stein", rad=.012)
    for q in (-1, 1): rohr([(q * .62, -.55, .02), (q * .62, -.45, .2), (q * .62, -.2, .46), (q * .62, -.1, .56)], .035, STEIN, m="stein", k=8); ball(.06, STEIN, (q * .62, -.55, .04), m="stein", sub=2)
    pts = [(-.82, .02), (-.82, .66), (.82, .66), (.82, .02)]
    for y in (.1, .82): rohr([(x, y, z) for x, z in pts], .02, f, m="metall", k=8)
    for a, b in zip(pts, pts[1:]):
        n = max(3, round(math.hypot(b[0] - a[0], b[1] - a[1]) / .13))
        for i in range(n + 1): x, z = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n; rohr([(x, .1, z), (x, .82, z)], .009, f, m="metall", k=5); (i % 2 == 0) and torus(.036, .007, f, (x, .46, z), (0, 0 if a[1] == b[1] else PI / 2, 0), m="metall", n=14, k=5)
    for x in (-.55, .55): blumen(.52, 20 + k * 3 + int(x * 2), (x, .74, .74))
# ───────── niebo, autobus, panorama ─────────
def wolke(k):  # kłęby zlane w jedną miękką bryłę
    R = random.Random(k + 11); n = len(M.TEILE); N = 9 + k * 2
    for i in range(N): t = (i + .5) / N; ball(.75 + 1.05 * math.sin(t * PI) * R.uniform(.75, 1.1), "#ffffff", ((t - .5) * (6.2 + k), .75 + math.sin(t * PI) * R.uniform(.2, 1.1), R.uniform(-.55, .55)), sub=3)
    T = M.TEILE[n:]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in T]; bpy.context.view_layer.objects.active = T[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; del M.TEILE[n:]
    q = ob.modifiers.new("r", "REMESH"); q.mode = "VOXEL"; q.voxel_size = .17; w = ob.modifiers.new("s", "SMOOTH"); w.factor = .6; w.iterations = 5; bpy.ops.object.modifier_apply(modifier="r"); bpy.ops.object.modifier_apply(modifier="s"); me = ob.data
    for v in me.vertices:
        if v.co.z < .12: v.co.z = .12 - (.12 - v.co.z) * .25
    if "Col" in me.color_attributes: me.color_attributes.remove(me.color_attributes["Col"])
    c = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", [1.0] * (4 * len(me.vertices))); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob["mat"] = "wolke"; M.TEILE.append(ob)
def zeppelin():  # przód +x, śmigło osobno
    P = [(2.95 * math.cos(PI * i / 28), .98 * math.sin(PI * i / 28) ** .8) for i in range(29)]; F = ("#ff4d6a", "#ffffff")
    for i in range(16):
        bm = bmesh.new(); L = []
        for x, q in P: L.append([bm.verts.new((x, math.cos(2 * PI * (i + j / 3) / 16) * q * (1 + .018 * math.sin(PI * j / 3)), math.sin(2 * PI * (i + j / 3) / 16) * q * (1 + .018 * math.sin(PI * j / 3)))) for j in range(4)])
        for a, b in zip(L, L[1:]): [bm.faces.new([a[j], a[j + 1], b[j + 1], b[j]]) for j in range(3)]
        neu(bm, "lack", F[i % 4 == 0], winkel=20)
    for x in (-1.9, -.95, 0, .95, 1.9): torus(.98 * math.sin(math.acos(x / 2.95)) ** .8 + .012, .022, "#ffffff", (x, 0, 0), (0, PI / 2, 0), m="lack", n=56, k=8)
    ball(.13, "#ffc021", (2.95, 0, 0), m="chrom", sub=2)
    for i in range(4):
        with mit((-2.35, 0, 0), (i * PI / 2, 0, 0)): loft([[(.55, .4, -.03), (-.35, .3, -.03), (-.35, .3, .03), (.55, .4, .03)], [(.1, 1.0, -.03), (-.5, 1.1, -.03), (-.5, 1.1, .03), (.1, 1.0, .03)], [(-.12, 1.28, -.02), (-.5, 1.28, -.02), (-.5, 1.28, .02), (-.12, 1.28, .02)]], "#ffc021", m="lack"); box(.16, .8, .035, "#ff7a2d", (-.52, .78, 0), m="lack", rad=.01)
    with mit((.1, -1.12, 0)):
        box(1.3, .38, .5, "#ffffff", rad=.12, seg=5, m="lack"); box(1.32, .06, .52, "#ff4d6a", (0, -.11, 0), m="lack", rad=.03)
        for q in (-1, 1): [box(.2, .15, .012, "#8fd3ff", (-.42 + i * .27, .05, q * .25), m="scheibe", rad=.02) for i in range(4)]; [rohr([(x, .15, q * .16), (x * 1.1, .42, q * .3)], .014, "#4a5060", m="metall", k=6) for x in (-.45, .45)]
        for i in range(3): box(.14, .2, .1, "#d9a566", (-.4 + i * .4, -.27, .1), m="stoff", rad=.03)
def schraube():  # śmigło wokół x
    ball(.07, "#ffc021", m="chrom", sub=2, s=(1.6, 1, 1)); [box(.03, .36, .09, "#3a3f4a", (0, q * .2, 0), (0, .5 * q, 0), m="lack", rad=.012) for q in (-1, 1)]
def ballon(k):  # środek czaszy w 0, r 1,5
    P = [(0, 1.5), (.45, 1.44), (.9, 1.2), (1.3, .75), (1.5, .12), (1.44, -.42), (1.18, -.98), (.8, -1.48), (.5, -1.82), (.4, -1.92)]; f = (BUNT[0], BUNT[2], BUNT[4])[k]; g = ("#ffffff", "#2f8bff", "#ffe03a")[k]
    for i in range(16):
        bm = bmesh.new(); L = [[bm.verts.new((math.sin(2 * PI * (i + j / 4) / 16) * q * (1 + .035 * math.sin(PI * j / 4)), y, math.cos(2 * PI * (i + j / 4) / 16) * q * (1 + .035 * math.sin(PI * j / 4)))) for j in range(5)] for q, y in P]
        for a, b in zip(L, L[1:]): [bm.faces.new([a[j], a[j + 1], b[j + 1], b[j]]) for j in range(4)]
        neu(bm, "stoff", f if i % 2 else g, winkel=25)
    torus(1.47, .05, "#ffc021", (0, .3, 0), (PI / 2, 0, 0), m="lack", n=56, k=8); torus(.4, .025, "#3a3f4a", (0, -1.92, 0), (PI / 2, 0, 0), m="metall", n=28, k=6)
    for i in range(8): a = i * PI / 4; rohr([(math.sin(a) * .4, -1.92, math.cos(a) * .4), (math.sin(a) * .27, -2.55, math.cos(a) * .27)], .009, "#8a5230", m="holz", k=5)
    for j in range(6): y = -2.95 + j * .075; rohr([(math.copysign(min(.29, abs(math.cos(a) * .4)), math.cos(a)), y, math.copysign(min(.29, abs(math.sin(a) * .4)), math.sin(a))) for a in [i * PI / 12 for i in range(24)]], .04, ["#c98a4c", "#b9783f"][j % 2], m="holz", k=6, zu=True)
    box(.56, .03, .56, "#8a5230", (0, -2.97, 0), m="holz", rad=.02); torus(.33, .035, "#8a3a22", (0, -2.5, 0), (PI / 2, PI / 4, 0), m="stoff", n=28, k=8); dreh([(0, 0), (.05, 0), (.07, .16), (0, .16)], "#c8ccd8", (0, -2.2, 0), m="chrom", n=14); ball(.07, "#ffb020", (0, -1.98, 0), m="leucht", s=(1, 2, 1), sub=2)
    for q in (-1, 1): ball(.11, ("#f0c39c", "#8a5a3a")[q > 0], (q * .13, -2.35, .02), m="plastik", sub=3); ball(.118, ("#5a3420", "#23252f")[q > 0], (q * .13, -2.32, -.01), m="stoff", s=(1, .9, 1), sub=2); [ball(.016, "#17131a", (q * .13 + e * .04, -2.34, .125), m="lack", sub=1) for e in (-1, 1)]; box(.18, .2, .16, BUNT[(k * 2 + (q > 0)) % 8], (q * .13, -2.52, 0), m="stoff", rad=.05)
def bus():  # 5,6 × 2,3, przód +x, drzwi pośrodku na +z
    G, D = "#ffc61a", "#26344e"; box(5.6, .62, 1.5, G, (0, .68, 0), m="lack", rad=.09, seg=4); box(5.5, .2, 1.44, "#2b3346", (0, .4, 0), rad=.04); box(5.6, .4, 1.5, G, (0, 2.0, 0), m="lack", rad=.12, seg=4); box(5.0, .07, 1.2, "#fff3dc", (0, 2.21, 0), m="lack", rad=.03); box(5.62, .07, 1.53, "#e8202a", (0, .95, 0), m="lack", rad=.012); box(5.3, .04, 1.3, "#6a7682", (0, .92, 0), rad=0)
    for i in range(7): [box(.09, .94, .06, G, (-2.73 + i * .91, 1.4, q * .72), m="lack", rad=.015) for q in (-1, 1)]
    for i in range(6):
        for q in (-1, 1): box(.8, .8, .015, "#a8d8f4", (-2.275 + i * .91, 1.4, q * .725), m="scheibe2", rad=.03); box(.78, .025, .02, "#26283a", (-2.275 + i * .91, 1.62, q * .735), rad=0)
        for z in (-.42, .42):
            if i != 2: box(.36, .1, .42, "#e8402f" if i % 2 else "#2f8bff", (-2.3 + i * .91, 1.02, z), m="stoff", rad=.04); box(.09, .5, .42, "#e8402f" if i % 2 else "#2f8bff", (-2.46 + i * .91, 1.28, z), m="stoff", rad=.04)
    for q, z in ((-1, -.62), (1, .62)): rohr([(-2.5, 1.74, z * .5), (2.5, 1.74, z * .5)], .015, "#ffe03a", m="lack", k=6)
    box(.03, .95, 1.3, "#a8d8f4", (2.78, 1.42, 0), m="scheibe2", rad=.03); box(.03, .7, 1.2, "#a8d8f4", (-2.78, 1.42, 0), m="scheibe2", rad=.03); [box(.05, 1.0, .08, G, (2.77, 1.42, q * .7), m="lack", rad=.015) for q in (-1, 1)]
    for q in (-1, 1): rohr([(2.82, 1.0, q * .3), (2.83, 1.45, q * .12)], .012, "#17181c", k=6); ball(.1, "#fff6cc", (2.79, .66, q * .52), m="leucht", s=(.35, 1, 1), sub=3); torus(.11, .02, "#c8ccd8", (2.8, .66, q * .52), (0, PI / 2, 0), m="chrom", n=24, k=8); box(.03, .1, .16, "#ff7a1f", (2.8, .48, q * .56), m="leucht", rad=.01); box(.03, .22, .12, "#e8202a", (-2.8, .72, q * .6), m="leucht", rad=.02); rohr([(2.72, 1.85, q * .74), (2.95, 1.86, q * .92), (2.95, 1.6, q * .95)], .018, "#17181c", k=6); box(.06, .3, .16, "#17181c", (2.95, 1.46, q * .95), rad=.03)
    box(.08, .16, 1.46, "#2b3346", (2.82, .4, 0), rad=.03); box(.02, .1, .5, "#ffffff", (2.87, .42, 0), rad=.01)
    with mit((-.46, 0, .755)):
        box(.94, 1.72, .03, "#17202e", (0, 1.1, 0), rad=.01)
        for q in (-1, 1): box(.44, 1.62, .04, D, (q * .225, 1.1, .02), m="lack", rad=.03); box(.34, 1.0, .012, "#a8d8f4", (q * .225, 1.33, .044), m="scheibe", rad=.03); box(.34, .34, .012, "#a8d8f4", (q * .225, .56, .044), m="scheibe", rad=.03); rohr([(q * .05, .85, .045), (q * .05, .85, .085), (q * .05, 1.3, .085), (q * .05, 1.3, .045)], .013, "#ffd23f", m="chrom", k=6)
    for x in (-1.85, 1.75):
        for q in (-1, 1): torus(.42, .04, "#17181c", (x, .36, q * .755), n=36, k=8, bogen=PI)
    for x in (-1.85, 1.75):
        for z in (-.66, .66): M.rad(x, z, .35, .24)
    box(1.4, .2, .8, "#e6dcc4", (-1.5, 2.32, 0), m="lack", rad=.06); [box(.03, .02, .62, "#a89c84", (-2.0 + i * .2, 2.43, 0), rad=0) for i in range(6)]
    for i, x in enumerate((-2.3, -1.4, .92, 1.5, 2.28)): c = ("#f0c39c", "#8a5a3a", "#ffd9b0")[i % 3]; ball(.17, c, (x, 1.42, .4), m="plastik", s=(1, 1.08, .95)); ball(.18, ("#5a3420", "#ffc021", "#23252f")[(i + 1) % 3], (x, 1.49, .36), m="stoff", s=(1, .85, 1)); box(.34, .34, .24, BUNT[i], (x, 1.12, .38), m="stoff", rad=.09); [ball(.024, "#17131a", (x + e * .06, 1.43, .56), m="lack", sub=2) for e in (-1, 1)]; torus(.045, .01, "#7a2a20", (x, 1.36, .56), (0, 0, PI), m="lack", n=12, k=5, bogen=PI)
def riesenrad():  # koło w 0, kręci film
    for z in (-.4, .4):
        torus(5, .1, "#ffffff", (0, 0, z), m="lack", n=72, k=10); torus(4.3, .06, "#ff5f9a", (0, 0, z), m="lack", n=64, k=8); [rohr([(math.cos(i * PI / 6) * .4, math.sin(i * PI / 6) * .4, z), (math.cos(i * PI / 6) * 5, math.sin(i * PI / 6) * 5, z)], .045, "#fff3dc", m="lack", k=6) for i in range(12)]
        for i in range(24): a = i * PI / 12; ball(.1, ("#fff0b0", "#ff9ec2", "#8fe8ff")[i % 3], (math.cos(a) * 4.65, math.sin(a) * 4.65, z * 1.2), m="leucht", sub=1)
        for i in range(24): a, b = i * PI / 12, (i + 1) * PI / 12; q = 5 if i % 2 else 4.3; w = 4.3 if i % 2 else 5; rohr([(math.cos(a) * q, math.sin(a) * q, z), (math.cos(b) * w, math.sin(b) * w, z)], .03, "#ffd0e4", m="lack", k=5)
    for i in range(12): a = i * PI / 6; zyl(.05, .9, "#c8ccd8", (math.cos(a) * 5, math.sin(a) * 5, 0), (PI / 2, 0, 0), m="chrom", n=10)
    zyl(.55, 1.4, "#ffc021", (0, 0, 0), (PI / 2, 0, 0), m="lack", n=32, fase=.05); [ball(.3, "#ff4d3d", (0, 0, q * .7), m="lack", s=(1, 1, .4)) for q in (-1, 1)]
def gondel():  # wisi w 0
    rohr([(-.5, -.75, 0), (-.45, -.2, 0), (0, 0, 0), (.45, -.2, 0), (.5, -.75, 0)], .035, "#c8ccd8", m="chrom", k=8); dreh([(0, -1.35), (.4, -1.33), (.58, -1.1), (.62, -.8), (.56, -.78), (.5, -1.02), (0, -1.1)], "#ffffff", m="lack", n=28); torus(.62, .04, "#ffc021", (0, -.8, 0), (PI / 2, 0, 0), m="lack", n=32, k=8); dreh([(.72, -.22), (.5, -.08), (0, .08)], "#ffffff", m="lack", n=28); dreh([(.72, -.22), (.7, -.26), (0, -.2)], "#fff3dc", m="lack", n=28)
    for i in range(4): a = i * PI / 2 + .78; rohr([(math.cos(a) * .58, -.8, math.sin(a) * .58), (math.cos(a) * .6, -.24, math.sin(a) * .6)], .02, "#c8ccd8", m="chrom", k=6)
def panorama():  # wzgórza z drzewami, wieżowce, wieża telewizyjna, kościół, dźwig, podpory młyna
    R = random.Random(4)
    for i in range(9): x, z, h = -44 + i * 11, -14 - (i % 3) * 5, 8 + (i % 4) * 1.6; ball(1, ["#6fc04a", "#58ad42", "#86cc58"][i % 3], (x, -3, z), m="blatt", s=(11, h, 6), sub=4, rau=.02, seed=i); [(lambda a, b: (ball(R.uniform(.5, .95), R.choice(["#3f9b3a", "#57b545", "#2f8236", "#8bc53f"]), (x + a * 11, -3 + h * math.sqrt(max(.05, 1 - a * a - b * b)) + .5, z + b * 6), m="blatt", s=(1, 1.25, 1), sub=2, rau=.12, seed=i)))(R.uniform(-.8, .8), R.uniform(0, .55)) for _ in range(16)]
    dreh([(0, 0), (.95, 0), (.6, 6), (.42, 14), (.36, 20), (0, 20)], "#eeeaf2", (-8.5, 0, -4), m="stein", n=28); dreh([(.4, 15.2), (1.5, 16), (2.05, 16.7), (2.05, 17.5), (1.5, 18.2), (.4, 18.7)], "#ff4d6a", (-8.5, 0, -4), m="lack", n=40); torus(2.06, .09, "#ffffff", (-8.5, 17.1, -4), (PI / 2, 0, 0), m="lack", n=44, k=8); [box(.24, .3, .08, "#ffe08a", (-8.5 + math.sin(i * PI / 12) * 1.98, 17.4, -4 + math.cos(i * PI / 12) * 1.98), (0, i * PI / 12, 0), m="leucht", rad=.02, seg=1) for i in range(24)]; [zyl(.16 - i * .03, 1.3, "#e8202a" if i % 2 == 0 else "#ffffff", (-8.5, 20.6 + i * 1.3, -4), m="lack", n=12) for i in range(4)]
    for k, (x, h, c, w) in enumerate(((-15, 9, "#ffb35c", 4), (-20, 12, "#7fc4f0", 4.4), (14, 10, "#f08fb0", 4), (20, 13, "#ffd45c", 4.6), (26, 8, "#8fd0a8", 4), (-26, 8, "#c9a2ff", 4))):
        box(w, h, 3, c, (x, h / 2, -3), m="putz", rad=.05); box(w + .3, .35, 3.3, "#ffffff", (x, h, -3), m="stein", rad=.05); box(.9, 1.0, .9, "#d2c4b2", (x + .8, h + .6, -3), m="stein", rad=.05); rohr([(x - .9, h, -3), (x - .9, h + 1.7, -3)], .03, "#4a5060", m="metall", k=6); [rohr([(x - 1.25 + j * .1, h + 1.2 + j * .2, -3), (x - .55 - j * .1, h + 1.2 + j * .2, -3)], .02, "#4a5060", m="metall", k=5) for j in range(3)]
        for i in range(int(h / 1.4)):
            for j in range(4):
                X, Y = x - w / 2 + .6 + j * (w - 1.2) / 3, 1.1 + i * 1.4; box(.66, .84, .06, "#ffffff", (X, Y, -1.49), m="lackholz", rad=.015, seg=1); an = (i * 3 + j + k) % 5 == 0; box(.54, .72, .05, "#ffd98a" if an else "#8fc8ea", (X, Y, -1.46), m="leucht" if an else "lack", rad=.01, seg=1); box(.03, .72, .06, "#ffffff", (X, Y, -1.45), rad=0)
                if (i + j + k) % 3 == 0: box(.84, .07, .42, "#ffffff", (X, Y - .5, -1.3), m="stein", rad=.015, seg=1); box(.84, .34, .04, BUNT[(i + j + k) % 8], (X, Y - .3, -1.1), m="stoff", rad=.01, seg=1); ball(.12, "#3f9b3a", (X + .2, Y - .06, -1.12), m="blatt", s=(1.6, .8, .8), sub=2, rau=.1)
    box(3, 7, 3, "#fff3dc", (5.6, 3.5, -6), m="putz", rad=.05); [box(3.2, .2, 3.2, "#e6d6bc", (5.6, y, -6), m="stein", rad=.04) for y in (4.2, 7)]; pyr = [(1.75, 7.1), (1.5, 7.8), (.9, 9.6), (.3, 12), (.04, 13.2), (0, 13.2)]; dreh(pyr, "#2f9a8a", (5.6, 0, -6), m="metall", n=8, winkel=20); ball(.24, "#ffc021", (5.6, 13.3, -6), m="chrom"); zyl(.8, .12, "#ffffff", (5.6, 5.6, -4.46), (PI / 2, 0, 0), m="keramik", n=36); torus(.8, .07, "#ffc021", (5.6, 5.6, -4.4), m="chrom", n=36); box(.07, .55, .04, "#23252f", (5.6, 5.8, -4.37), rad=0); box(.4, .07, .04, "#23252f", (5.75, 5.6, -4.37), rad=0)
    G = "#ffc021"
    for qx in (-.45, .45): [box(.1, 17, .1, G, (10 + qx, 8.5, 1 + qz), m="lack", rad=.015, seg=1) for qz in (-.45, .45)]
    for i in range(16): [rohr([(10 - .45, .4 + i * 1.05, 1 + z), (10 + .45, 1.45 + i * 1.05, 1 + z)][::1 if i % 2 else -1], .035, G, m="lack", k=5) for z in (-.45, .45)]
    for y, z in ((17.0, .75), (17.0, 1.25), (17.55, 1.0)): rohr([(13.4, y, z), (.6, y if y < 17.2 else 17.2, z)], .06, G, m="lack", k=6)
    for i in range(22): x = 13 - i * .56; rohr([(x, 17, .75), (x - .28, 17.45 - i * .012, 1), (x - .56, 17, 1.25)], .03, G, m="lack", k=4)
    box(1.8, 1.1, 1.1, "#8d96a6", (12.8, 16.5, 1), m="stein", rad=.05); box(1.1, 1.1, 1.1, "#ffffff", (10, 16.3, 1.9), m="lack", rad=.08); box(.9, .6, .03, "#8fd3ff", (10, 16.4, 2.46), m="scheibe", rad=.03)
    for q in (-1, 1): [rohr([(-15.5 + q * 3.2, 0, 3 + z), (-15.5, 6.4, 3 + z * .85)], .16, "#e8edf5", m="lack", k=10) for z in (-.8, .8)]
def lampion(): ball(.1, "#ffffff", m="leucht", sub=2, s=(1, 1.15, 1)); zyl(.035, .05, "#23252f", (0, .13, 0), n=10)
def gully():
    zyl(.4, .03, "#5a6270", (0, .0, 0), m="metall", n=44); torus(.36, .018, "#7a8494", (0, .015, 0), (PI / 2, 0, 0), m="metall", n=44, k=8)
    for i in range(-3, 4): L = math.sqrt(max(.01, .3 ** 2 - (i * .08) ** 2)) * 2; box(L, .014, .035, "#7a8494", (0, .02, i * .08), m="metall", rad=.005, seg=1)
# ───────── wnętrza: x ±3, z −2 … 4, wys. 3,24; przód otwarty ─────────
def huelle(wandf, unten, dielen, punkt, seed, fenster_=False):
    R = random.Random(seed)
    for i in range(20):  # deski podłogi w przesuniętych odcinkach
        z = -2.0; n = 0
        while z < 4.0: L = min(4.0 - z, R.uniform(1.1, 2.0) if n or i % 2 else .8); box(.292, .06, L - .008, R.choice(dielen), ((i - 9.5) * .3, -.03, z + L / 2), m="holz", rad=.008, seg=1); [zyl(.007, .004, "#6b4a2a", ((i - 9.5) * .3 + q * .09, .001, z + .05), m="metall", n=6, fase=0) for q in (-1, 1)]; z += L; n += 1
    lo = [(-.0, 0, .0, 0)]
    for r_, p_, W, L in ((0, (0, 0, -2), 6, []), (PI / 2, (-3, 0, 1), 6, [(-1.95 - .0, 1.2, -.75, 2.5), (-.35 - .0, 1.2, .85, 2.5)] if fenster_ else []), (-PI / 2, (3, 0, 1), 6, [])):
        wand(W, 3.24, [], wandf, y0=1.0, r=(0, r_, 0), p=p_) if not L else wand(W, 3.24, [(-l[2], l[1], -l[0], l[3]) for l in L], wandf, y0=1.0, r=(0, r_, 0), p=p_)
        with mit(p_, (0, r_, 0)):
            for i in range(20): box(.29, .94, .03, unten, (-2.85 + i * .3, .53, .012), m="lackholz", rad=.012, seg=1)  # boazeria
            box(6, .07, .08, WEISS, (0, 1.02, .03), m="lackholz", rad=.02, seg=1); box(6, .16, .06, WEISS, (0, .08, .03), m="lackholz", rad=.02, seg=1); box(6, .12, .1, WEISS, (0, 3.17, .04), m="stein", rad=.035, seg=2)
            for i in range(24):  # wypukły wzór na ścianie
                for j in range(8):
                    x, y = -2.88 + i * .25 + (j % 2) * .125, 1.2 + j * .25
                    if x < 2.95 and not any(-l[2] - .12 < x < -l[0] + .12 and l[1] - .12 < y < l[3] + .12 for l in L): zyl(.034, .012, punkt, (x, y, .004), (PI / 2, 0, 0), m="putz", n=10, fase=.004)
    wand(6, 6, [], "#fff6ea", r=(PI / 2, 0, 0), p=(0, 3.24, -2)); [box(6, .14, .18, "#ffe9c8", (0, 3.17, z), m="holz", rad=.02) for z in (-.6, 1.2, 3.0)]
def schulbank(x, z, ry, k):
    R = random.Random(k)
    with mit((x, 0, z), (0, ry, 0)): M.tisch()
    with mit((x, 0, z - .52), (0, ry, 0)):  # krzesło
        box(.38, .035, .36, BUNT[k % 8], (0, .3, 0), m="lack", rad=.016); box(.38, .22, .03, BUNT[k % 8], (0, .58, -.18), (-.12, 0, 0), m="lack", rad=.014)
        for q in (-1, 1): rohr([(q * .16, 0, .16), (q * .16, .29, .14)], .014, "#c8ccd8", m="chrom", k=6); rohr([(q * .16, 0, -.18), (q * .16, .3, -.15), (q * .15, .62, -.2)], .014, "#c8ccd8", m="chrom", k=6)
def klasse():
    huelle("#42b4f2", "#fff1d6", ["#d99a52", "#c9863e", "#e2a860"], "#2596dc", 1, True); R = random.Random(9)
    with mit((0, 0, -2)):  # tablica; napis dokłada film
        box(3.36, 1.36, .08, HOLZ, (0, 1.97, .04), m="holz", rad=.03); box(3.14, 1.14, .02, "#1f6a48", (0, 1.97, .085), m="ton", rad=.006, seg=1); box(3.36, .05, .2, "#d9a566", (0, 1.29, .13), m="holz", rad=.016); [zyl(.018, .11, ("#ffffff", "#ffd23f", "#ff9ec2")[i % 3], (-1.0 + i * .16, 1.335, .16), (0, .3 * i, PI / 2), m="ton", n=10) for i in range(6)]; box(.26, .09, .1, "#ffc021", (.9, 1.36, .14), m="stoff", rad=.02); box(.26, .03, .1, "#8a5230", (.9, 1.42, .14), m="holz", rad=.01)
        for q in (-1, 1): [ball(.05, BUNT[(i + (q > 0) * 3) % 8], (q * 1.62, 1.45 + i * .26, .1), m="lack", sub=2, s=(1, 1, .4)) for i in range(5)]
    for i in range(26):  # girlanda z chorągiewek
        x = -2.9 + i * .232; y = 3.0 - math.sin((i % 8) / 7 * PI) * .2; bm = bmesh.new(); v = [bm.verts.new(q) for q in ((x - .09, y, -1.86), (x + .09, y, -1.86), (x + .07, y - .12, -1.845), (x, y - .22, -1.85), (x - .07, y - .12, -1.845))]; bm.faces.new(v); neu(bm, "blatt", BUNT[i % 8], glatt=False)
    for x, z, k in ((-1.55, -.95, 1), (1.55, -.95, 4), (-.1, -1.15, 6)): schulbank(x, z, R.uniform(-.08, .08), k)
    for z in (-.35, 1.25):  # okna w lewej ścianie; z świata = środek otworu
        with mit((-3, 1.2, z), (0, PI / 2, 0)):
            box(1.2, 1.3, .02, "#8fdcff", (0, .65, -.2), m="leucht", rad=0); [ball(.16, "#ffffff", (-.35 + i * .2, .85 + (i % 2) * .08, -.17), m="leucht", s=(1.2, .7, .15), sub=2) for i in range(4)]; ball(.4, "#58ad42", (.1, .02, -.17), m="blatt", s=(1.5, .6, .1), sub=3); laibung(-.6, 0, .6, 1.3, .2, WEISS)
            for a, b, c, d in ((1.3, .08, 0, 0), (1.3, .08, 0, 1.3), (.08, 1.3, -.6, .65), (.08, 1.3, .6, .65), (.05, 1.3, 0, .65), (1.2, .045, 0, .85)): box(a, b, .08, WEISS, (c, d, .02), m="lackholz", rad=.014, seg=1)
            box(1.46, .05, .28, WEISS, (0, -.03, .1), m="lackholz", rad=.016); vorhang(-.82, -.5, -.1, 1.45, .12, "#ffc021"); vorhang(.5, .82, -.1, 1.45, .12, "#ffc021"); rohr([(-.9, 1.47, .12), (.9, 1.47, .12)], .018, HOLZD, m="holz", k=8)
            for i in range(2):
                with mit((-.25 + i * .5, 0, .12), (0, i, 0), .42): topfpflanze(0, 1.0, i + 3, BUNT[i * 3])
    with mit((3, 0, 1), (0, -PI / 2, 0)):  # prawa ściana: obrazki dzieci, półka, plecaki na wieszakach
        for i in range(7):
            x, y = -1.0 + i * .5 - 1.2, 2.15 + (i % 2) * .42; box(.4, .5, .02, HOLZ, (x, y, .03), (0, 0, R.uniform(-.06, .06)), m="holz", rad=.01, seg=1); box(.34, .44, .02, "#ffffff", (x, y, .036), m="papier", rad=.004, seg=1); c = BUNT[i]; ball(.07, "#ffc021", (x + .08, y + .12, .05), m="ton", s=(1, 1, .1), sub=2); box(.16, .12, .008, c, (x - .04, y - .1, .05), m="ton", rad=0); bm = bmesh.new(); bm.faces.new([bm.verts.new(q) for q in ((x - .14, y - .04, .054), (x + .06, y - .04, .054), (x - .04, y + .06, .054))]); neu(bm, "blatt", BUNT[(i + 3) % 8], glatt=False)
        box(3.2, .05, .12, HOLZ, (-.8, 1.62, .06), m="holz", rad=.012)
        for i in range(6):
            x = -2.2 + i * .56; rohr([(x, 1.62, .1), (x, 1.58, .16), (x, 1.63, .19)], .012, "#c8ccd8", m="chrom", k=6)
            with mit((x, 1.24, .17)): box(.32, .4, .18, BUNT[(i * 3) % 8], m="stoff", rad=.08, seg=4); box(.24, .18, .06, BUNT[(i * 3 + 2) % 8], (0, -.07, .1), m="stoff", rad=.03); torus(.05, .012, "#23252f", (0, .23, 0), m="stoff", n=14, k=6); ball(.03, "#ffd23f", (.07, .1, .1), m="leucht", s=(1, 1, .3), sub=1)
        with mit((2.0, 0, .22)): box(1.3, .9, .36, HOLZ, (0, .45, 0), m="holz", rad=.02); box(1.36, .04, .42, "#e6b980", (0, .92, 0), m="holz", rad=.012); [box(.56, .36, .02, "#e6b980", (-.3 + (i % 2) * .6, .25 + (i // 2) * .42, .185), m="holz", rad=.014) for i in range(4)]; [ball(.022, "#ffc021", (-.3 + (i % 2) * .6, .25 + (i // 2) * .42, .205), m="chrom", sub=1) for i in range(4)]
        with mit((1.7, .94, .22), (0, 0, 0), .8): M.globus()
        with mit((2.3, .94, .18)): [box(.04 + (i % 3) * .012, .22 + (i % 4) * .03, .17, BUNT[i % 8], (-.2 + i * .062, .12 + (i % 4) * .015, 0), m="papier", rad=.005, seg=1) for i in range(8)]
    with mit((2.5, 0, .9)):  # kosz z kulkami papieru
        for j in range(5): torus(.14 + j * .012, .007, "#3f76c8", (0, .03 + j * .09, 0), (PI / 2, 0, 0), m="metall", n=24, k=5)
        for i in range(18): a = i * PI / 9; rohr([(math.cos(a) * .14, .02, math.sin(a) * .14), (math.cos(a) * .19, .4, math.sin(a) * .19)], .006, "#3f76c8", m="metall", k=4)
        for i in range(12): q = (.09 if i < 6 else .4); a = i * 2.4; ball(.055, "#ffffff", (math.cos(a) * q, (.3 + (i % 3) * .06) if i < 6 else .05, math.sin(a) * q * .8), m="papier", sub=2, rau=.35, seed=i)
def werkstatt():
    huelle("#ff9a3c", "#8a5230", ["#b87a42", "#a86c36", "#c48a4e"], "#f0822a", 2); R = random.Random(12)
    with mit((.95, 0, -2)):  # ściana narzędzi
        box(2.3, 1.3, .06, "#2f7f7a", (0, 2.1, .04), m="holz", rad=.02); [zyl(.011, .01, "#174f4b", (-1.02 + i * .17, 1.6 + j * .17, .074), (PI / 2, 0, 0), n=6, fase=0) for i in range(13) for j in range(7)]
        with mit((-.85, 2.1, .11)): rohr([(0, -.3, 0), (0, .2, 0)], .026, "#e8402f", m="lackholz", k=10); box(.24, .1, .1, "#8d96a6", (.02, .24, 0), m="metall", rad=.02); loft([[(-.1, .2, -.03), (-.1, .28, -.03), (-.1, .28, .03), (-.1, .2, .03)], [(-.2, .15, -.02), (-.2, .17, -.02), (-.2, .17, .02), (-.2, .15, .02)]], "#8d96a6", m="metall")
        with mit((-.45, 2.1, .11)): box(.16, .2, .035, "#ffc021", (0, -.25, 0), m="lackholz", rad=.03); bm = bmesh.new(); V = [bm.verts.new(q) for q in ((-.07, -.16, 0), (.07, -.16, 0), (.03, .42, 0), (-.03, .42, 0))]; bm.faces.new(V); neu(bm, "metall", "#dfe5ee", glatt=False); [box(.018, .012, .008, "#aab4c0", (.066 - i * .0023, -.14 + i * .031, 0), (0, 0, .7), m="metall", rad=0) for i in range(17)]
        for i, L in enumerate((.5, .42, .34)):
            with mit((-.12 + i * .16, 2.12, .1)): rohr([(0, -L / 2, 0), (0, L / 2, 0)], .018, "#c8ccd8", m="chrom", k=8); torus(.042, .016, "#c8ccd8", (0, L / 2 + .04, 0), m="chrom", n=18, k=8, bogen=PI * 1.5); torus(.04, .016, "#c8ccd8", (0, -L / 2 - .04, 0), m="chrom", n=18, k=8)
        for i in range(4):
            with mit((.42 + i * .13, 2.3, .11)): rohr([(0, 0, 0), (0, -.25, 0)], .009, "#c8ccd8", m="chrom", k=6); dreh([(0, 0), (.026, .01), (.03, .06), (.022, .1), (.028, .15), (0, .17)], BUNT[i * 2 % 8], m="lack", n=12)
        with mit((.62, 1.78, .11)): [rohr([(q * .02, .02, 0), (q * .07, -.08, 0), (q * .05, -.24, 0)], .017, "#ff4d3d", m="gummi", k=8) for q in (-1, 1)]; [rohr([(-q * .01, .02, 0), (-q * .03, .1, 0), (0, .17, 0)], .018, "#8d96a6", m="metall", k=8) for q in (-1, 1)]; ball(.025, "#8d96a6", (0, .02, .01), m="metall", sub=2)
        torus(.12, .03, "#c8ccd8", (-.1, 1.68, .1), m="chrom", n=30); torus(.1, .035, "#ff7a2d", (.98, 1.7, .11), m="gummi", n=26); torus(.07, .035, "#ff8f4a", (.98, 1.7, .14), m="gummi", n=22)
        brett(2.3, 0, 1.3, .18, t=.3)
        for i in range(8): c = BUNT[i]; x = -1.0 + i * .28; zyl(.08, .15, "#dfe5ee", (x, 1.4, .18), m="metall", n=20); zyl(.082, .08, c, (x, 1.4, .18), m="papier", n=20); torus(.078, .008, "#8d96a6", (x, 1.475, .18), (PI / 2, 0, 0), m="chrom", n=20, k=6); (i % 2) and rohr([(x + .078, 1.44, .18), (x + .072, 1.36, .245)], .008, c, m="lack", k=5)
    # wieże regałów stawia film z gotowych modeli (Regal12 w Werkstatt12)
    for i in range(8): box(.15, 2.5 - (i * 5 % 7) * .13, .045, ["#e3b577", "#d9a566", "#f2d3a0"][i % 3], (2.78 - (i % 3) * .05, 1.2, -1.75 + i * .17), (.02 * (i % 3), 0, .12), m="holz", rad=.008, seg=1)
    with mit((-2.55, 0, .6), (0, .5, 0)):  # stos paczek z płaskimi regałami
        for i in range(5): box(.85, .13, .5, ["#c98f55", "#d9a566"][i % 2], (R.uniform(-.04, .04), .07 + i * .135, 0), (0, R.uniform(-.1, .1), 0), m="karton", rad=.01, seg=1); box(.16, .134, .505, "#1d4fd8", (.2, .07 + i * .135, 0), m="papier", rad=0)
    for i in range(110): a = R.random() * 6.28; torus(.028, .006, R.choice(["#f2d3a0", "#e3b577", "#ffe4b4"]), (R.uniform(-2.6, 2.6), .014, R.uniform(-1.4, 3.2)), (PI / 2 + .3, 0, a), m="holz", n=8, k=3, bogen=4)
def werkbank():  # blat y = 0,505 (jak w ujęciach), front z szufladami, imadło, plan montażu
    R = random.Random(12)
    with mit((0, 0, 1.62)):
        [box(2.5, .085, .155, ["#d9a05f", "#c98f55", "#e0a868"][i % 3], (0, .4625, -.32 + i * .16), m="holz", rad=.01, seg=1) for i in range(5)]; box(2.36, .4, .6, HOLZ, (0, .22, -.02), m="holz", rad=.015)
        for i in range(3): box(.72, .32, .04, "#e0a868", (-.76 + i * .76, .225, .295), m="holz", rad=.018); rohr([(-.86 + i * .76, .28, .31), (-.86 + i * .76, .28, .35), (-.66 + i * .76, .28, .35), (-.66 + i * .76, .28, .31)], .012, "#c8ccd8", m="chrom", k=6)
        box(.62, .006, .42, "#2f7be0", (-.05, .509, .16), (0, .12, 0), m="papier", rad=0); [box(.5 - i * .05, .004, .008, "#ffffff", (-.05, .514, .03 + i * .06), (0, .12, 0), m="papier", rad=0) for i in range(5)]
        with mit((-1.05, .505, .2)): box(.2, .06, .2, "#2f6fe0", (0, .03, 0), m="lack", rad=.015); box(.16, .14, .06, "#2f6fe0", (0, .12, -.06), m="lack", rad=.015); box(.16, .14, .05, "#2f6fe0", (0, .12, .07), m="lack", rad=.015); rohr([(0, .1, .07), (0, .1, .2)], .014, "#c8ccd8", m="chrom", k=8); rohr([(-.08, .1, .2), (.08, .1, .2)], .008, "#c8ccd8", m="chrom", k=6)
        for i in range(16):
            x, z = .5 + R.random() * .55, -.2 + R.random() * .5
            if i % 2: zyl(.012, .09, "#c8ccd8", (x, .52, z), (PI / 2, 0, i), m="metall", n=8, q2=.004); zyl(.022, .012, "#c8ccd8", (x, .52, z + .045), (PI / 2, 0, i), m="metall", n=8)
            else: dreh([(.012, 0), (.026, 0), (.026, .014), (.012, .014), (.012, 0)], "#dfe5ee", (x, .507, z), m="chrom", n=6, winkel=20)
        box(.6, .012, .05, "#ffe03a", (.6, .512, .32), (0, -.15, 0), m="lackholz", rad=.004, seg=1); [box(.002, .003, .02 if i % 5 else .035, "#17131a", (.33 + i * .028, .52, .33 + (i - 10) * .0042), (0, -.15, 0), rad=0) for i in range(20)]
def lampe(f="#ffc021"):  # wisi w 0
    rohr([(0, .3, 0), (0, -.02, 0)], .01, "#23252f", k=6); dreh([(.03, 0), (.06, -.03), (.13, -.1), (.27, -.24), (.262, -.246), (.12, -.115), (.05, -.05), (0, -.045)], f, m="lack", n=36); torus(.268, .012, "#ffffff", (0, -.242, 0), (PI / 2, 0, 0), m="lack", n=36, k=6); ball(.075, "#fff6c8", (0, -.2, 0), m="leucht", sub=3)
def uhr():
    zyl(.24, .05, "#e8402f", (0, 0, 0), (PI / 2, 0, 0), m="lack", n=40, fase=.015); zyl(.205, .02, "#ffffff", (0, 0, .025), (PI / 2, 0, 0), m="keramik", n=40)
    for i in range(12): a = i * PI / 6; box(.014, .045 if i % 3 == 0 else .025, .006, "#23252f", (math.sin(a) * .17, math.cos(a) * .17, .037), (0, 0, -a), rad=0)
    box(.022, .11, .006, "#23252f", (.035, .035, .04), (0, 0, -.8), rad=.003, seg=1); box(.016, .15, .006, "#23252f", (-.03, .06, .043), (0, 0, .5), rad=.003, seg=1); zyl(.016, .02, "#ffc021", (0, 0, .045), (PI / 2, 0, 0), m="chrom", n=12)
DINGE = {"klasse": klasse, "werkstatt": werkstatt, "werkbank": werkbank, "lampe": lampe, "uhr": uhr, **{f"wolke{k}": (lambda k=k: wolke(k)) for k in range(3)}, "zeppelin": zeppelin, "schraube": schraube, **{f"ballon{k}": (lambda k=k: ballon(k)) for k in range(3)}, "bus": bus, "riesenrad": riesenrad, "gondel": gondel, "panorama": panorama, "lampion": lampion, "gully": gully, "strasse0": lambda: strasse(0), "strasse1": lambda: strasse(1), **{f"stand{k}": (lambda k=k: stand(k)) for k in range(3)}, "cafe": cafe, "fahrrad": fahrrad, "briefkasten": briefkasten, "saeule": saeule, "kegel": kegel, **{f"balkon{k}": (lambda k=k: balkon(k)) for k in range(4)}}
MOD = {"turm": turm, **DINGE, **{"haus_" + n: (lambda q=q: haus(**q)) for n, q in HAEUSER.items()}}
M.MOD.clear(); M.MOD.update(MOD)
if __name__ == "__main__": M.alle()
