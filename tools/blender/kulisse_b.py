# E14: scenografie Montego jak w filmie-wzorze → public/stadt/w14/<nazwa>.glb (metry, y w górę, kamera od +z, Monte w 0,0,0). Tylko w chmurze: tools/job/kulisse_b.sh
# blender -b -P tools/blender/kulisse_b.py -- "buehne14 laden14 [bild]"   (bild = po eksporcie klatki próbne z samego GLB)
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils.bvhtree import BVHTree
from kulisse_b_teile import *

# ───────── 1. scena z kręgiem żarówek ─────────
# ───────── Klocki z prawdziwego otoczenia Montego (B-104): akwarium, plastry LED, ściana czapek, koszulki, komputer ─────────
def misch(a, b, k): return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))
def hexe(x, y, z, r, f="#eaf3ff", st=3.2, q=.013, dreh_=(0, 0, 0)):
    with mit((x, y, z), dreh_): rohr([(cos(PI * i / 3) * r, sin(PI * i / 3) * r, 0) for i in range(6)], q, f, m=f"leucht:{st}", k=6, zu=True)
def wabe(x0, y0, z, r, nx, ny, an, f="#2c303a", dreh_=(0, 0, 0), f2="#343945"):  # panele akustyczne w plastry, an = które świecą obrysem
    with mit((x0, y0, z), dreh_):
        for i in range(nx):
            for j in range(ny):
                x, y = i * 1.5 * r, (j + (i % 2) * .5) * 1.7320508 * r; zyl(r * .955, .035, (f, f2)[(i + j * 2) % 3 == 0], (x, y, 0), (PI / 2, 0, 0), m="stoff", n=6, fase=.006)
                if (i, j) in an: hexe(x, y, .024, r * .90)
def aquarium(p, w, h, d, sd=4):  # niebieskie światło, koralowce, rybki (węzeł „fische”)
    R = random.Random(sd); N = 10; K_ = ["#b46cff", "#ff7fc0", "#7de0ff", "#f4f0ff", "#8dff9a", "#ffb35c", "#6f7cff"]
    with mit(p):
        [box(w - .05, h / N + .003, .010, misch("#a9dcff", "#1a34c4", (i / (N - 1)) ** .8), (0, h - (i + .5) * h / N, -d / 2 + .03), m="leucht:1.15", rad=0) for i in range(N)]; box(w - .05, .05, d - .06, "#cfd6ff", (0, .03, 0), m="sand", rad=.01)
        for i in range(int(w * 9)):
            x = -w / 2 + .10 + (w - .2) * (i + .5) / int(w * 9); hh = .10 + .26 * abs(sin(i * 1.9 + sd)) * h; ball(.075 + R.random() * .06, ("#5b4d92", "#4a58a8", "#7a5aa8")[i % 3], (x, .06 + hh * .35, -.06 + R.random() * .08), m="stein", s=(1.1, hh * 5.0, .9), sub=2, rau=.18, seed=i); c = K_[i % 7]; y = .10 + hh * .85
            if i % 3 == 0: [rohr([(x, y - .04, .02), (x + .04 * cos(a), y + .05, .02 + .03 * sin(a)), (x + .085 * cos(a), y + .11 + .03 * (j % 2), .02 + .05 * sin(a))], .010, c, m="glut:.55", k=6) for j, a in enumerate([k * 1.05 for k in range(6)])]
            elif i % 3 == 1: [ball(.028, c, (x + .045 * cos(k * 1.26), y + .02 * (k % 2), .05 + .03 * sin(k * 1.26)), m="glut:.5", s=(1, .8, 1), sub=2) for k in range(6)]
            else: dreh([(0, 0), (.018, .0), (.020, .05), (.075, .085), (.082, .095), (0, .088)], c, (x, y - .02, .05), m="glut:.5", n=18)
        with knoten("fische", (0, h / 2, 0)):
            for i in range(9):
                x, y, c, e = -w * .40 + w * .80 * R.random(), h * (.42 + .46 * R.random()), ("#ff8a1f", "#ffe03a", "#2f8bff", "#ffffff")[i % 4], (1, -1)[i % 2]; ball(.040, c, (x, y, .10), m="glut:.45", s=(1.35, .72, .35), sub=2); flaeche(lambda u, v: (x - e * (.045 + .040 * v), y + (u - .5) * (.02 + .07 * v), .10), 2, 1, c, "glut:.45"); ball(.007, "#0a0c14", (x + e * .034, y + .006, .112), m="lack", sub=1); e == 1 and ball(.013, "#ffffff", (x + .01, y, .113), m="glut:.4", s=(.5, 1.9, .2), sub=1)
        [ball(.006 + .005 * R.random(), "#e8f6ff", (-w * .30 + .02 * sin(i * 2) + (i % 2) * w * .55, .15 + i * h / 26, .08), m="leucht:1.6", sub=1) for i in range(22)]
        flaeche(lambda u, v: ((u - .5) * w, h * v, d / 2), 1, 1, "#dff2ff", "glas"); box(w + .05, .10, d + .04, "#111319", (0, h + .04, 0), m="lack", rad=.012); box(w, .05, d + .02, "#111319", (0, -.02, 0), m="lack", rad=.01); [box(.028, h, d, "#15171d", (e * w / 2, h / 2, 0), m="lack", rad=.006) for e in (-1, 1)]; box(w - .08, .018, .03, "#eaf6ff", (0, h - .018, d / 2 - .04), m="leucht:4.5", rad=.004)
def trikot(p, f, f2, nr, s=1.0):  # koszulka koszykarska na wieszaku, bez logo klubu
    P = [(-.055, .24), (-.115, .30), (-.165, .30), (-.150, .16), (-.185, .08), (-.180, -.33), (.180, -.33), (.185, .08), (.150, .16), (.165, .30), (.115, .30), (.055, .24), (0, .215)]
    with mit(p, (0, 0, 0), s): loft([[(x * k, y * k, z) for x, y in P] for z, k in ((-.022, .97), (-.010, 1), (.012, 1), (.022, .97))], f, m="stoff", winkel=30); [rohr([(e * x, y, .020) for x, y in Q], .009, f2, m="stoff", k=6) for e in (-1, 1) for Q in ([(.165, .30), (.150, .16), (.185, .08)], [(0, .215), (.055, .24), (.115, .30)])]; [box(.36, .016, .046, f2, (0, y, 0), m="stoff", rad=.004) for y in (-.27, -.30)]; tafel(nr, .20, .20, (0, .0, .0245), bg=f, fg="#ffffff", font=GY.FETT); rohr([(-.14, .30, 0), (0, .355, 0), (.14, .30, 0)], .007, "#20242e", m="lack", k=6); rohr([(0, .355, 0), (0, .40, 0), (.02, .42, 0)], .004, "#c9ced8", m="chrom", k=6)
def kappenregal(x0, x1, Y, z, t=.26, s=1.10, sd=1):  # czarne czapki na białych półkach, światło od spodu
    R = random.Random(sd); n = max(1, round((x1 - x0) / .30))
    box(x1 - x0 + .06, Y[-1] - Y[0] + .52, .03, "#dfe8ff", ((x0 + x1) / 2, (Y[0] + Y[-1]) / 2 + .20, z + .015), m="glut:.42", rad=.004)
    for y in Y:
        box(x1 - x0 + .06, .030, t, "#f3f5fa", ((x0 + x1) / 2, y - .015, z + t / 2), m="lack", rad=.006); box(x1 - x0, .012, .020, "#f4faff", ((x0 + x1) / 2, y - .036, z + t - .03), m="leucht:4", rad=.002, seg=1)
        for i in range(n): kappe((x0 + (x1 - x0) * (i + .5) / n, y + .003, z + t / 2 + .01), s, (R.random() - .5) * .45, mk=("weiss", "weiss", "weiss", "gold", "rot")[(i * 2 + int(y * 7)) % 5])
def rechner(p, dy=0):  # komputer z szybą i kolorowymi wiatrakami
    with mit(p, (0, dy, 0)):
        box(.26, .52, .48, "#14161c", (0, .26, 0), m="lack", rad=.015); box(.20, .46, .012, "#0c0f18", (0, .26, .240), m="lack", rad=.004)
        for i, f in enumerate(("#ff3fa8", "#8a5cff", "#38c8ff")): torus(.062, .008, f, (0, .10 + i * .155, .250), m="leucht:3.5", n=30, k=6); [box(.010, .050, .006, "#c9d2ff", (.028 * cos(a), .10 + i * .155 + .028 * sin(a), .248), (0, 0, a + .9), m="glut:.5", rad=0) for a in [k * PI / 3 for k in range(6)]]
        flaeche(lambda u, v: ((u - .5) * .22, .02 + .48 * v, .262), 1, 1, "#dfe9ff", "glas")
def zockerstuhl(p, dy=0, f2="#38a8ff"):
    with mit(p, (0, dy, 0)): box(.60, .14, .56, "#16181e", (0, .50, .05), m="leder", rad=.05, seg=4); box(.56, .98, .15, "#1a1c23", (0, 1.08, -.22), (-.10, 0, 0), m="leder", rad=.06, seg=4); [box(.10, .86, .19, "#101217", (e * .27, 1.06, -.19), (-.10, 0, 0), m="leder", rad=.045, seg=4) for e in (-1, 1)]; [rohr([(e * .215, .66, -.10), (e * .225, 1.10, -.135), (e * .205, 1.50, -.18)], .009, f2, m="glut:.6", k=6) for e in (-1, 1)]; box(.34, .19, .10, "#111319", (0, 1.44, -.13), (-.10, 0, 0), m="leder", rad=.045, seg=4); [box(.09, .05, .34, "#14161c", (e * .36, .76, .04), m="gummi", rad=.02) for e in (-1, 1)]; [zyl(.02, .24, "#2a2f3a", (e * .36, .62, .02), m="metall", n=14) for e in (-1, 1)]; zyl(.035, .36, "#3a404d", (0, .28, .02), m="metall", n=18); [rohr([(0, .10, .02), (cos(a) * .30, .06, .02 + sin(a) * .30)], .022, "#1d2027", m="lack", k=8) for a in [k * 2 * PI / 5 for k in range(5)]]

# ───────── hook: pokój, z którego Monte nadaje ─────────
def buehne14():
    Z = -2.45; boden(12, 11, "#a9785a", "holz", (0, -.004, 2)); [box(.012, .004, 11, "#3a261a", (-5 + i * .25, 0, 2), m="holz", rad=0) for i in range(41)]; zyl(1.62, .016, "#6a5fd0", (0, .006, -.1), m="stoff", n=80); torus(1.60, .013, "#4a7dff", (0, .016, -.1), (PI / 2, 0, 0), m="leucht:2.6", n=90, k=6); torus(1.2, .008, "#8a5cff", (0, .016, -.1), (PI / 2, 0, 0), m="leucht:1.6", n=80, k=5)
    wand(12, 4.6, "#4c5fb4", (0, 2.3, Z), m="putz"); [wand(11, 4.6, "#4c5fb4", (e * 3.4, 2.3, 2), (0, -e * PI / 2, 0), m="putz") for e in (-1, 1)]; wand(12, 11, "#39447e", (0, 4.4, 2), (PI / 2, 0, 0), m="putz"); box(12, .10, .05, "#15171d", (0, .05, Z + .03), m="lack"); box(12, .022, .022, "#5a7dff", (0, 4.30, Z + .05), m="leucht:3", rad=.003)
    wabe(-2.6, 2.72, Z + .03, .235, 15, 4, {(3, 0), (4, 1), (5, 0), (9, 0), (10, 1), (11, 0), (4, 2), (10, 2)}, "#5468c8", f2="#6a7de0")
    box(2.16, .84, .56, "#dfe5f2", (-1.10, .42, Z + .31), m="lack", rad=.015); [box(.68, .70, .015, "#f4f6fb", (-1.80 + i * .70, .42, Z + .595), m="lack", rad=.01) for i in range(3)]; box(2.16, .016, .02, "#3fa0ff", (-1.10, .855, Z + .595), m="leucht:4", rad=.003); aquarium((-1.10, .90, Z + .31), 2.10, 1.12, .50)
    kappenregal(.16, 2.26, (1.42, 1.80, 2.18), Z); [trikot((x, .97, Z + .10), f, g_, n, .95) for x, f, g_, n in ((.42, "#5b2ea6", "#ffc62e", "23"), (.86, "#c4202c", "#ffffff", "8"), (1.30, "#1f4fb8", "#ffffff", "30"), (1.74, "#17181d", "#ff3b3b", "1"))]; box(2.2, .02, .03, "#9aa3b4", (1.20, 1.375, Z + .11), m="chrom", rad=.006)
    with mit((0, 2.86, Z + .10)): box(1.02, .50, .05, "#101218", m="lack", rad=.02); marke_("weiss", .56, (0, 0, .032), st=2.2); rahmen(0, 0, 1.02, .50, .03, .016, "#5a9dff", "leucht:3.5")
    box(.62, .50, .52, "#e6eaf4", (-.93, .25, -1.15), m="lack", rad=.02); box(.62, .016, .02, "#ff3fa8", (-.93, .47, -.885), m="leucht:3", rad=.002); rechner((-.93, .50, -1.15), .25); kopfhoerer((-.70, .51, -.98), .9, (0, .4, 0))
    box(.62, .50, .52, "#e6eaf4", (.93, .25, -1.15), m="lack", rad=.02); box(.62, .016, .02, "#38c8ff", (.93, .47, -.885), m="leucht:3", rad=.002); [dose(q, (.74 + (i % 3) * .19, .50, -1.22 + (i // 3) * .20), .30, .2 * sin(i * 3), 30) for i, q in enumerate(("raspberry", "tropical", "acai", "cherry", "blaubeere", "raspberry"))]; controller((.80, .53, -.93), 1.0, (.2, .4, 0)); zockerstuhl((.52, 0, -1.72), -.35); topf(-2.15, -1.6, 1.3)
    with knoten("licht_a"): [torus(.09, .010, "#ffffff", (e * 1.02, 2.05, -.2), m="leucht:4", n=30, k=6) for e in ()] or ball(.002, "#ffffff", (0, 4.2, -2), m="leucht:1", sub=1)

# ───────── 6–8. sklep z czapkami ─────────
def laden14():
    Z = -2.45; boden(9, 8.4, "#c3cad8", "platten", (0, 0, 1.6)); wand(9, 4.8, "#50609a", (0, 2.4, Z), m="putz"); wabe(-3.0, 2.98, Z + .05, .23, 18, 3, {(6, 0), (7, 0), (8, 1), (9, 0), (10, 1), (11, 0), (12, 0), (5, 1), (13, 1)}, "#5b6dbe", f2="#6d80d4"); box(9, .018, .03, "#4a8dff", (0, .10, Z + .08), m="leucht:3.5", rad=.003); box(9, .10, .10, "#15171d", (0, .05, Z + .04), m="lackholz")
    for e in (-1, 1): wand(8, 4.8, "#5b6ba6", (e * 3.9, 2.4, 1.4), (0, -e * PI / 2, 0), m="putz"); box(.05, .14, 8, "#15171d", (e * 3.86, 3.05, 1.4), m="lackholz")
    wand(9, 8.4, "#465488", (0, 4.7, 1.6), (PI / 2, 0, 0), m="putz"); box(9, .07, .22, "#15171d", (0, 2.80, Z + .10), m="lack", rad=.01); box(9, .016, .02, "#f2f8ff", (0, 2.758, Z + .19), m="leucht:4", rad=.002)
    box(9, .055, .42, "#15171d", (0, .99, Z + .20), m="lackholz", rad=.02); box(9, .016, .02, "#4a8dff", (0, .955, Z + .40), m="leucht:3.5", rad=.002)
    N = [(-1.02, 1.44), (1.02, 1.44), (-2.72, 1.44), (2.72, 1.44)]; FY = (1.05, 1.47, 1.88, 2.26); halb = lambda w, y: w / 2 - .04
    for x, w in N:  # łukowe nisze w złotej ramie (we wzorze lustra)
        P = [(-w / 2, 1.03), (-w / 2, 2.66), (w / 2, 2.66), (w / 2, 1.03)]; n = len(P)
        with mit((x, 0, Z + .012)):
            for i in range(n): a, b = P[i], P[(i + 1) % n]; flaeche(lambda u, v: ((a, b)[u > .5][0] * v, 1.6 + ((a, b)[u > .5][1] - 1.6) * v, 0), 1, 3, "#dbe6ff", "glut:.42")
            rohr([(p, q, .03) for p, q in P], .028, "#15171d", m="lack", k=10); rohr([(p * .93, 1.03 + (q - 1.03) * .97, .018) for p, q in P], .010, "#f2f8ff", m="leucht:4", k=6)
            for y in FY: hw = halb(w, y); box(hw * 2, .028, .27, "#f3f5fa", (0, y - .014, .15), m="lackholz", rad=.008); box(hw * 2, .010, .02, "#f4faff", (0, y - .034, .27), m="leucht:2.5", rad=.002, seg=1)
    box(1.04, .84, .06, "#12141b", (0, 3.34, Z + .10), m="lack", rad=.03); rahmen(0, 3.34, 1.04, .84, Z + .13, .016, "#5a9dff", "leucht:3.5"); marke_("weiss", .54, (0, 3.34, Z + .136), st=2)
    for i in range(27):  # puszki GÖNRGY na półce (we wzorze kolorowe butelki)
        x = -3.05 + i * .235
        if abs(x) > .05: dose(i * 5 + i // 6, (x, 1.018, Z + .335), .20 + .012 * (i % 2), .25 * sin(i * 2.2), 20)
    for e in (-1, 1): [(box(.60, .70, .05, "#dde3f0", (e * (1.05 + i * .66), .50, Z + .06), m="lack", rad=.02), box(.46, .56, .02, "#f3f6fc", (e * (1.05 + i * .66), .50, Z + .088), m="lack", rad=.015), ball(.022, GOLD, (e * (.80 + i * .66), .55, Z + .11), m="gold", sub=2)) for i in range(4)]
    tafel("Digga!", .44, .20, (0, 2.60, Z + .02), bg="#1b0d12", fg="#ff5a6a", font=GY.RUND, st=2.0, dick=.02); rahmen(0, 2.60, .44, .20, Z + .03, .012, "#ff5a6a", "leucht:3"); tafel("Onkel Monte", .36, .15, (0, 2.32, Z + .02), bg="#101218", fg="#ffffff", font=GY.RUND, dick=.02, rahmen="#15171d")
    [trikot((e * 1.98, 1.66, Z + .46), f, "#ffffff", n, 1.25) for e, f, n in ((-1, "#5b2ea6", "23"), (1, "#c4202c", "8"))]; [rohr([(e * 1.70, 2.09, Z + .46), (e * 2.26, 2.09, Z + .46)], .012, GOLD, m="gold", k=8) for e in (-1, 1)]; [rohr([(e * q, 2.09, Z + .46), (e * q, 2.09, Z)], .010, GOLD, m="gold", k=6) for e in (-1, 1) for q in (1.74, 2.22)]
    R = random.Random(2); FM = ["weiss", "weiss", "weiss", "gold", "rot"]; PL = []
    for x, w in N:
        for y in FY: hw = halb(w, y); n = max(1, int(hw * 2 / .285)); PL += [(x + (i - (n - 1) / 2) * (hw * 2 / n), y, abs(x) > 2) for i in range(n)]
    S0 = [i for i, q in enumerate(PL) if not q[2] and abs(q[1] - 1.88) < .01][1::2]; rest = [i for i in range(len(PL)) if i not in S0]; S1 = [i for i in rest if not PL[i][2] and i % 2 == 0]; S2 = [i for i in rest if i not in S1]
    kk = lambda i: kappe((PL[i][0], PL[i][1] + .003, Z + .135), 1.10, (R.random() - .5) * .5 - PL[i][0] * .10, mk=FM[i % 5])
    with knoten("stufe0"): [kk(i) for i in S0]
    with knoten("stufe1"): [kk(i) for i in S1]
    with knoten("stufe2"): [kk(i) for i in S2]
    with knoten("stufe3"):  # stosy na podłodze, rząd na gzymsie
        for x, z, n in ((-.98, -1.05, 17), (.98, -1.05, 15), (-1.32, -1.3, 23), (1.32, -1.3, 21), (-.72, -1.55, 11), (.72, -1.55, 12), (-1.75, -1.0, 13), (1.75, -1.0, 16)): [kappe((x + sin(i * 1.7 + x) * .012, i * .052, z), 1.35, sin(i * 2.3 + x) * .16, mk=FM[(i + n) % 5]) for i in range(n)]
        [kappe((-2.6 + i * .30, 3.215, Z + .13), 1.12, sin(i) * .25, mk=FM[i % 5]) for i in range(18) if abs(-2.6 + i * .30) > .56]

# ───────── 10. biuro z makietą miasta ─────────
def goldkappe(p, s, dy=0):
    with mit(p, (0, dy, 0), s): dreh([(0, 0), (.15, 0), (.15, .03), (.11, .05), (.11, .12), (.13, .14), (0, .14)], "#2a1a12", m="lack", n=30); kappe((0, .145, -.02), 1.1, 0, GOLD, None, 0, "gold", "#b97a1c")
def haeuschen(x, z, w, d, h, wf, df, sch=None, fl=False):  # dom na makiecie; sch = (napis, tło, litery)
    with mit((x, 0, z)):
        box(w, h, d, wf, (0, h / 2, 0), m="papier", rad=.004, seg=1); box(w + .02, .016, d + .02, "#f4ead2", (0, h, 0), m="papier", rad=.003, seg=1); box(w - .02, .02, d - .02, df, (0, h + .012, 0), m="lack", rad=.003, seg=1); [box(.05, .03, .04, ("#8d93a3", "#e8e2d2")[i], (-w * .22 + i * w * .4, h + .035, -d * .15), m="plastik", rad=.004, seg=1) for i in range(2)]
        n = max(2, int(w / .055)); et = max(1, int((h - .05) / .06)); m_ = max(2, int(d / .06))
        for j in range(et):
            [box(.030, .036, .008, "#27466e" if (i + j) % 3 else "#ffe08a", (-w / 2 + w * (i + .5) / n, .10 + j * .06, d / 2), m="lack", rad=0) for i in range(n)]; [box(.008, .036, .030, "#27466e", (e * w / 2, .10 + j * .06, -d / 2 + d * (i + .5) / m_), m="lack", rad=0) for e in (-1, 1) for i in range(m_)]
        box(w - .02, .034, .008, "#2b3346", (0, .028, d / 2), m="lack", rad=0)
        if sch: tafel(sch[0], w * .98, .062, (0, .072, d / 2 + .022), bg=sch[1], fg=sch[2], font=GY.RUND, dick=.012); [box(w / 5 * .98, .006, .05, ("#d9232f", "#ffffff")[i % 2], (-w * .4 + i * w / 5, .034, d / 2 + .028), (.5, 0, 0), m="stoff", rad=0) for i in range(5)]
        if fl: rohr([(0, h, 0), (0, h + .24, 0)], .005, GOLD, m="gold", k=6); flaeche(lambda u, v: (.15 * u, h + .13 + .10 * v + .01 * sin(u * 5), .014 * sin(u * 6)), 8, 1, "#cf2430", "stoff"); marke_("creme", .07, (.075, h + .183, .018))
def buero14():
    Z = -2.7; boden(9, 8.4, "#8a5a34", "holz", (0, -.003, 1.4)); [box(.012, .004, 8.4, "#5a3820", (-4.4 + i * .22, .0, 1.4), m="holz", rad=0) for i in range(40)]; box(3.6, .016, 3.0, "#2a2350", (0, .006, -.6), m="stoff", rad=.006)
    wand(9, 4.6, "#4a5ca6", (0, 2.3, Z), m="putz"); [box(.012, 3.2, .006, "#3f4f92", (-4 + i * .5, 2.5, Z + .004), m="putz", rad=0) for i in range(17)]; wand(9, .95, "#15171d", (0, .475, Z + .02), m="lackholz"); [box(.50, .62, .025, "#1f222b", (-3.9 + i * .60, .46, Z + .035), m="lackholz", rad=.02) for i in range(14)]; box(9, .06, .09, "#8a5530", (0, .97, Z + .05), m="lackholz", rad=.02); box(9, .14, .06, "#4a2a18", (0, .07, Z + .05), m="lackholz", rad=.015)
    box(9, .22, .24, "#15171d", (0, 3.30, Z + .12), m="lackholz", rad=.03); wand(9, 8.4, "#465488", (0, 4.4, 1.4), (PI / 2, 0, 0), m="putz"); [wand(8.4, 4.4, "#4a5ca6", (e * 3.9, 2.2, 1.4), (0, -e * PI / 2, 0), m="putz") for e in (-1, 1)]
    with knoten("girlande", (0, 3.16, Z + .30)): kette((-2.6, 3.16, Z + .30), (0, 3.16, Z + .30), 9, .20, .034); kette((0, 3.16, Z + .30), (2.6, 3.16, Z + .30), 9, .20, .034)
    with mit((-.98, 1.98, Z + .02)):  # okno z widokiem
        aufkleber("berg", 1.02, 1.16, (0, 0, .0), st=.9); [box(1.18, .09, .10, "#f7f2e6", (0, e * .61, .04), m="lack", rad=.015) for e in (-1, 1)]; [box(.09, 1.3, .10, "#f7f2e6", (e * .55, 0, .04), m="lack", rad=.015) for e in (-1, 1)]; box(.04, 1.16, .06, "#f7f2e6", (0, 0, .03), m="lack", rad=.01); box(1.02, .035, .06, "#f7f2e6", (0, .12, .03), m="lack", rad=.01); box(1.3, .05, .20, "#fffaf0", (0, -.67, .09), m="lack", rad=.015); goldkappe((.36, -.645, .10), .85, -.3); [dose(s, (x, -.645, .11), .20, .2, 20) for s, x in (("raspberry", -.02), ("tropical", .10))]; topf(-.36, .10, .45, -.645, "#d9673c")
    with mit((.96, 2.02, Z + .03)): box(1.10, 1.22, .05, "#e08a2a", m="lackholz", rad=.02); aufkleber("plan", .98, .98 * 1024 / 900, (0, 0, .027)); [ball(.020, "#ffe14d", (x, y, .035), m="lack", sub=2) for x, y in ((-.36, -.36), (-.1, -.12), (.32, .28))]; box(.7, .025, .08, "#c9772a", (0, -.63, .05), m="lackholz", rad=.008); [box(.07, .02, .02, f, (-.2 + i * .12, -.608, .06), m="papier", rad=.006) for i, f in enumerate(("#ffffff", "#ffd23c", "#ff7a7a"))]
    marke_("gold", .40, (0, 2.72, Z + .03), st=1.0); tafel("1,49 € Freunde", .42, .13, (0, 2.36, Z + .02), bg="#c01f2a", fg="#fff6e2", font=GY.RUND, dick=.02)
    with mit((1.18, 0, Z + .32)):  # komoda: złota czapka, mikrofon, słuchawki, pad, zwinięte plany
        box(1.5, .92, .50, "#7a4526", (0, .52, 0), m="lackholz", rad=.02); box(1.56, .05, .55, "#93572f", (0, 1.0, 0), m="lackholz", rad=.015); [(box(.44, .74, .02, "#8d5230", (-.48 + i * .48, .52, .255), m="lackholz", rad=.02), box(.34, .62, .012, "#6e3d20", (-.48 + i * .48, .52, .268), m="lackholz", rad=.02), ball(.018, GOLD, (-.32 + i * .48, .55, .285), m="gold", sub=2)) for i in range(3)]; goldkappe((-.62, 1.025, .02), .95, .2); mikro((-.40, 1.025, .10), 1.05, 2.6, True); kopfhoerer((-.14, 1.045, .08), 1.25, (-.15, -.35, 0)); controller((.10, 1.045, .14), 1.25, (.25, .3, 0)); [zyl(.032, .42, "#f7f2e4", (.30 + i * .05, 1.055 + (i % 2) * .05, -.05), (0, .4 + i * .12, PI / 2), m="papier", n=16) for i in range(4)]
    with mit((-1.28, 0, Z + .55)): box(1.5, .24, .78, "#15171d", (0, .30, 0), m="leder", rad=.07, seg=4); box(1.5, .62, .22, "#1c1f27", (0, .68, -.30), (-.08, 0, 0), m="leder", rad=.09, seg=4); [box(.66, .15, .62, "#23262f", (e * .34, .47, .06), m="leder", rad=.06, seg=4) for e in (-1, 1)]; [box(.18, .46, .80, "#15171d", (e * .76, .44, 0), m="leder", rad=.08, seg=4) for e in (-1, 1)]; kissen(.34, .72, -.06, .40, "#17181d", .3, .2, "weiss")
    kamera((-.86, 0, -.95), 1.02, .55)
    TY = .60
    with knoten("modell", (0, TY, 1.12)), mit((0, 0, 1.12)):  # makieta miasta na stole
        box(2.9, .07, 1.62, "#7a4526", (0, TY - .035, 0), m="lackholz", rad=.02); [box(.10, TY - .07, .10, "#6b3a1e", (e * 1.32, (TY - .07) / 2, g * .70), m="lackholz", rad=.015) for e in (-1, 1) for g in (-1, 1)]; box(2.9, .16, .04, "#6b3a1e", (0, TY - .14, .76), m="lackholz", rad=.01)
        with mit((0, TY, 0)):
            box(2.76, .018, 1.50, "#57b34a", (0, .009, 0), m="gras", rad=.004, seg=1); XS = [-1.16, -.72, -.28, .16, .60]; ZS = [-.56, -.18, .20, .58]
            [box(.075, .006, 1.50, "#4a5266", (x + .22, .021, 0), m="asphalt", rad=0) for x in XS]; [box(2.10, .006, .075, "#4a5266", (-.28, .0225, z + .19), m="asphalt", rad=0) for z in ZS[:3]]; [box(.05, .002, .008, "#f4ecd2", (-1.3 + i * .1, .0265, z + .19), m="papier", rad=0) for z in ZS[:3] for i in range(21)]
            rep(flaeche(lambda u, v: (1.05 + .07 * sin(v * 6) + (u - .5) * .24, .0235, .75 - 1.5 * v), 3, 24, "#ffffff", "bild:pool"), .5, 3); [rohr([(1.05 + .07 * sin(v * 6) + e * .125, .022, .75 - 1.5 * v) for v in [i / 24 for i in range(25)]], .010, "#efe2c0", m="stein", k=6) for e in (-1, 1)]; box(.36, .02, .10, "#c98f56", (1.05, .045, .39), m="holz", rad=.004); [box(.36, .03, .01, "#8a5530", (1.05, .06, .39 + e * .045), m="holz", rad=.002, seg=1) for e in (-1, 1)]
            R = random.Random(5); SCH = [("KAPPEN", "#141821", "#ffffff"), ("GÖNRGY", "#c01f2a", "#fff6e2"), ("Diggi's Kiosk", "#1b8fd6", "#ffffff"), ("GARAGE", "#1b2338", "#ffd27a"), ("Zocker", "#6b2fd0", "#ffffff"), ("Buxtehude Hbf", "#ffcc1a", "#15171c"), ("Feuerfrei!", "#e9762a", "#fff6e2"), ("CAMPER", "#f4ecd8", "#1b2338"), ("Yallah", "#12936a", "#ffffff")]; W = ["#fff1d6", "#f7dcae", "#ffe9c8", "#f1cfa0", "#fdf6e6"]; D = ["#c9222e", "#b8922e", "#c9222e", "#1f7a58", "#d9a53a"]; k = 0; TU = {(1, 0): ("tropical", .36), (4, 1): ("blaubeere", .33), (0, 2): ("raspberry", .30), (3, 0): ("pflaume", .34)}
            for j, z in enumerate(ZS):
                for i, x in enumerate(XS):
                    if (i, j) == (2, 1): goldkappe((x, .02, z), 1.35, 0); zyl(.17, .02, "#efe2c0", (x, .02, z), m="stein", n=36); continue
                    if (i, j) in TU: zyl(.12, .03, "#efe2c0", (x, .03, z), m="stein", n=30); dose(TU[i, j][0], (x, .045, z), TU[i, j][1], 0, 30); continue  # wieżowce-puszki
                    haeuschen(x, z, .30, .25, .115 + .035 * ((i * 3 + j * 2) % 4) * (1.2 if j < 2 else .7), W[(i + j * 2) % 5], D[(i * 2 + j) % 5], SCH[k % 9], (i + j * 2) % 5 == 1); k += 1
            for i in range(64):
                x, z = (-1.38 + R.random() * 2.2, ZS[R.randrange(4)] + R.choice((-.145, .145))) if i < 42 else (R.choice((.90, 1.24 + R.random() * .1)), -.72 + R.random() * 1.44)
                if min(abs(x - q - .22) for q in XS) < .05: continue
                zyl(.006, .03, "#7a4526", (x, .035, z), m="holz", n=6, fase=0); ball(.026 + R.random() * .014, R.choice(["#2f9a45", "#48b455", "#1f7a3a"]), (x, .068, z), m="blatt", s=(1, 1.25, 1), sub=2)
            for i in range(16): x, z = XS[i % 5] + .22 + (.015 if i % 2 else -.015), -.68 + i * .088; box(.026, .016, .05, ("#ffcf3a", "#e4202e", "#ffffff", "#2f6fd0", "#8a3fe0")[i % 5], (x, .034, z), m="lack", rad=.005, seg=2); box(.022, .012, .026, "#1b2338", (x, .046, z), m="lack", rad=.004, seg=1)
            ortstafel((-1.20, .018, .70), .1, .24, .12)

# ───────── 19–24. garaż ─────────
def boole(ob, W, op, wi=28):
    for w in W: md = ob.modifiers.new("b", "BOOLEAN"); md.object = w; md.operation = op; md.solver = "EXACT"; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier="b")
    ob.data.set_sharp_from_angle(angle=math.radians(wi))
def weg(W): [(M.TEILE.remove(w) if w in M.TEILE else None, bpy.data.objects.remove(w)) for w in W]
def kopie(ob): c = ob.copy(); c.data = ob.data.copy(); bpy.context.collection.objects.link(c); c["kn"] = KN[-1]; M.TEILE.append(c); return c
AUTOS = [  # garage14: stacje (z, szer., spód, załamanie, bark, szer. barku, środek), kabina (z, y góry, szer. dołu, szer. góry); 0 Huracán, 1 GT3 RS, 2 C8 cabrio, 3 GLS
    dict(f="#a6e80c", felge="#1b1d23", sattel="#e4202e", s=1.10, R=.37, ZR=1.32, gurt=.80,
         S=[(2.24, .66, .14, .22, .28, .52, .29), (1.96, .92, .11, .30, .42, .76, .40), (1.52, 1.01, .11, .40, .62, .82, .52), (1.02, .97, .11, .44, .70, .76, .64), (.50, .94, .11, .46, .72, .76, .74), (-.30, .96, .11, .52, .80, .78, .80), (-1.02, 1.05, .11, .58, .92, .86, .86), (-1.62, 1.06, .13, .60, .92, .86, .90), (-2.10, .96, .26, .60, .88, .80, .88)],
         K=[(1.10, .62, .66, .54), (.30, 1.05, .70, .52), (-.30, 1.13, .71, .48), (-.90, 1.06, .68, .44), (-1.85, .90, .48, .34)]),
    dict(f="#eef0f2", felge="#1558e0", sattel="#ffd21a", s=1.10, R=.37, ZR=1.30, gurt=.82,
         S=[(2.16, .72, .18, .30, .44, .58, .42), (1.96, .91, .12, .40, .64, .72, .50), (1.52, .99, .11, .48, .83, .74, .61), (1.00, .96, .11, .50, .83, .73, .69), (.42, .93, .11, .50, .78, .76, .77), (-.40, .96, .11, .54, .82, .78, .82), (-1.12, 1.07, .12, .60, .93, .86, .88), (-1.62, 1.06, .16, .60, .89, .84, .86), (-2.12, .88, .30, .54, .72, .70, .72)],
         K=[(.92, .74, .66, .57), (.38, 1.22, .70, .54), (-.12, 1.32, .71, .52), (-.70, 1.25, .69, .48), (-1.35, 1.02, .62, .42), (-1.90, .80, .50, .36)]),
    dict(f="#101116", felge="#262a33", sattel="#1e7bff", s=1.16, R=.37, ZR=1.32, gurt=.80,
         S=[(2.24, .66, .15, .24, .34, .52, .34), (2.00, .93, .11, .32, .50, .76, .45), (1.52, 1.04, .11, .44, .74, .82, .56), (1.00, 1.00, .11, .46, .74, .80, .62), (.62, .96, .11, .46, .72, .80, .66), (-.55, .96, .11, .50, .76, .82, .66), (-.90, 1.05, .11, .58, .92, .86, .84), (-1.52, 1.08, .13, .62, .95, .86, .90), (-2.12, .98, .28, .60, .93, .80, .93)], K=None),
    dict(f="#15161c", felge="#c9ced8", sattel="#20242e", s=1.02, R=.43, ZR=1.34, gurt=1.13,
         S=[(2.16, .88, .32, .56, .88, .76, .90), (1.96, 1.01, .28, .64, 1.00, .86, 1.01), (1.00, 1.05, .28, .68, 1.07, .90, 1.11), (.55, 1.03, .28, .68, 1.09, .92, 1.12), (-.60, 1.03, .28, .68, 1.10, .92, 1.12), (-1.45, 1.06, .28, .68, 1.12, .94, 1.12), (-2.10, 1.00, .36, .68, 1.10, .90, 1.08)],
         K=[(.98, 1.14, .90, .76), (.52, 1.73, .92, .78), (-.50, 1.80, .92, .78), (-1.70, 1.76, .91, .77), (-2.07, 1.20, .89, .76)])]
def spur(P, n):  # Catmull-Rom po stacjach
    P = np.array(P, float); o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n): t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [P[-1]])
def rund(Q, n):  # ścinanie naroży zamkniętego obrysu
    for _ in range(n): Q = [p for a, b in zip(Q, Q[1:] + Q[:1]) for p in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return Q
def g14_rad(x, y, z, R, felge, sattel, lenk=0):  # koło: opona z rowkami, felga z 10 ramionami, tarcza hamulcowa, zacisk, nakrętka
    e = 1 if x > 0 else -1; k = R / .36
    with mit((x, y, z), (0, e * PI / 2 + lenk, 0), k):
        dreh([(.25, -.12), (.33, -.13), (.355, -.11), (.365, -.07), (.365, .07), (.355, .11), (.33, .13), (.25, .12)], "#101115", r=(PI / 2, 0, 0), m="gummi", n=56); [torus(.364, .006, "#050507", (0, 0, q), m="gummi", n=56, k=5) for q in (-.045, 0, .045)]; torus(.305, .004, "#3a3d46", (0, 0, .128), m="gummi", n=56, k=5)
        dreh([(.255, -.11), (.262, .112), (.238, .115), (.225, .06), (.215, -.06), (0, -.06)], felge, r=(PI / 2, 0, 0), m="metall", n=56); torus(.250, .012, felge, (0, 0, .118), m="chrom", n=56, k=8); zyl(.195, .016, "#8b929f", (0, 0, -.02), (PI / 2, 0, 0), m="metall", n=48); [zyl(.011, .018, "#2a2d35", (sin(a) * .155, cos(a) * .155, -.018), (PI / 2, 0, 0), m="metall", n=10, fase=0) for a in [2 * PI * i / 18 for i in range(18)]]; box(.085, .19, .055, sattel, (.145, .055, .015), (0, 0, .35), m="lack", rad=.02, seg=4)
        [box(.024, .215, .030, felge, (sin(a + d) * .135, cos(a + d) * .135, .09 - .012), (.10 * cos(a), -.10 * sin(a), -a - d * 1.7), m="metall", rad=.009, seg=3) for a in [2 * PI * i / 5 for i in range(5)] for d in (-.16, .16)]; zyl(.062, .05, felge, (0, 0, .085), (PI / 2, 0, 0), m="metall", n=32); ball(.036, "#e4202e", (0, 0, .112), m="lack", s=(1, 1, .5), sub=3); [ball(.009, "#d5d9e0", (sin(a) * .047, cos(a) * .047, .112), m="chrom", sub=1) for a in [2 * PI * i / 5 for i in range(5)]]
def sportwagen(nr, name):  # przód +z; cztery różne sylwetki, bez znaków firmowych
    A = AUTOS[nr]; f = A["f"]; st_ = np.array(A["S"], float); st_[:2, 2] += (.07, .06); ST = spur(st_, 9); R, ZR, gurt = A["R"], A["ZR"], A["gurt"]; SW, SCH = "#0b0c10", "#e8f4ff"
    zs = ST[::-1, 0]; wert = lambda z, k: float(np.interp(z, zs, ST[::-1, k]))
    def oben(x, z, dy=.012):  # wysokość karoserii w punkcie (x, z), do nakładek
        w, ym, ys, wt, yc = (wert(z, k) for k in (1, 3, 4, 5, 6)); a = abs(x); return float(np.interp(a, [0, wt * .42, wt * .80, wt, w * .985], [yc, yc, ys + (yc - ys) * .3 - .01, ys, ym + (ys - ym) * .45])) + dy
    def nak(e, P, f_, m="lack", dy=.012, n=8):  # czworokąt przyklejony do karoserii: 4 rogi (x, z), e = strona
        a, b, c, d = [np.array(p, float) for p in P]
        def pt(u, v): q = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v; return (e * q[0], oben(q[0], q[1], dy), q[1])
        flaeche((lambda u, v: pt(u, v)) if (e * ((b - a)[0] * (d - a)[1] - (b - a)[1] * (d - a)[0])) < 0 else (lambda u, v: pt(1 - u, v)), n, n, f_, m)
    led = lambda e, P, q=.014, st=5: rohr([(e * x, oben(x, z, .022), z) for x, z in P], q, SCH, m=f"leucht:{st}", k=6)
    def quer(q): z, w, yb, ym, ys, wt, yc = q; H = [(w * .80, yb), (w * .95, yb + .05), (w, ym), (w * .985, ym + (ys - ym) * .45), (wt, ys), (wt * .80, ys + (yc - ys) * .3 - .01), (wt * .42, yc)]; return [(x, y, z) for x, y in rund(H + [(-x, y) for x, y in H[::-1]], 2 if nr in (0, 2, 3) else 3)]
    B = loft([quer(q) for q in ST], f, m="lack", winkel=34)
    W = [zyl(R + .06, .66, SW, (e * .93, R - .01, z), (0, 0, PI / 2), m="lack", n=6 if nr == 0 else 64, fase=0) for e in (-1, 1) for z in (ZR, -ZR)]; boole(B, W, "DIFFERENCE", 30); weg(W)
    if nr == 2:  # cabrio: wycięty kokpit, niebieskie wnętrze, sama rama szyby
        BL = "#1668e8"; c = box(1.36, .9, 1.30, BL, (0, .42 + .45, -.10), m="leder", rad=.0); boole(B, [c], "DIFFERENCE", 30); weg([c])
        for e in (-1, 1):
            box(.50, .16, .52, BL, (e * .34, .48, -.20), m="leder", rad=.06, seg=3); box(.50, .60, .16, BL, (e * .34, .78, -.55), (-.18, 0, 0), m="leder", rad=.07, seg=3); box(.28, .22, .13, BL, (e * .34, 1.14, -.62), (-.1, 0, 0), m="leder", rad=.05, seg=3); box(.07, .50, .03, SW, (e * .34, .80, -.455), (-.18, 0, 0), m="leder", rad=.01)
            box(.44, .17, .80, f, (e * .40, .92, -1.12), (-.10, 0, 0), m="lack", rad=.085, seg=5); rohr([(e * .80, .68, .70), (e * .66, 1.17, .14)], .035, f, m="lack", k=8)
        box(1.32, .15, .26, BL, (0, .70, .42), m="leder", rad=.05, seg=3); box(.60, .09, .03, "#9fd8ff", (.34, .76, .28), m="leucht:1.6", rad=.01); box(.16, .24, .80, BL, (0, .52, -.05), m="leder", rad=.04); torus(.155, .028, SW, (.36, .84, .24), (-.25, 0, 0), m="leder", n=28, k=8)
        rohr([(-.66, 1.17, .14), (-.3, 1.20, .12), (.3, 1.20, .12), (.66, 1.17, .14)], .035, f, m="lack", k=8); rohr([(-.66, 1.195, .15), (0, 1.228, .135), (.66, 1.195, .15)], .008, "#9aa2b0", m="chrom", k=6); flaeche(lambda u, v: ((u - .5) * 2 * (.79 - .14 * v), .68 + .50 * v, .70 - .55 * v), 4, 4, "#cfeaff", "glas")
    else:
        def kab(q): z, yt, wb, wo = q; y0 = .55; H = [(wb, y0), (wb, max(y0 + .02, min(yt - .10, gurt))), (wo, yt - .05), (wo * .80, yt), (wo * .3, yt + .012)]; return [(x, y, z) for x, y in rund(H + [(-x, y) for x, y in H[::-1]], 1)]
        KS = spur(A["K"], 4); loft([kab(q) for q in KS], "#1a2230", m="lack", winkel=30)
        zt, zh = A["K"][1 if nr == 3 else 2][0], A["K"][3][0]; ip = lambda z, k: float(np.interp(-z, -KS[:, 0], KS[:, k])); za, zb = zt + (.02 if nr == 3 else .20), zh + (-.02 if nr == 3 else .10)
        flaeche(lambda u, v: (lambda z: ((u - .5) * 2 * ip(z, 3) * .99, ip(z, 1) + .022 - .030 * abs(2 * u - 1) ** 3, z))(za + (zb - za) * v), 10, 8, SW if nr == 0 else f, "lack")  # dach
        P = [q for q in KS if za - .06 <= q[0] <= A["K"][0][0]]
        for e in (-1, 1): rohr([(e * (q[3] + (.045 if k == 0 else .022)), q[1] - .025, q[0]) for k, q in enumerate(P)], .030, f, m="lack", k=8)
    for e in (-1, 1):  # lusterka, listwa na barku (czytelna linia na czarnym tle), progi
        zm = .80 if nr != 3 else .85; ym = .88 if nr != 3 else 1.24; box(.24, .11, .13, SW if nr != 3 else f, (e * 1.07, ym, zm), (0, e * .15, 0), m="lack", rad=.045, seg=4); rohr([(e * .78, ym - .10, zm), (e * 1.0, ym - .03, zm)], .018, SW, m="lack", k=6)
        rohr([(e * (wert(z, 5) + .004), wert(z, 4) + .004, z) for z in np.linspace(ST[0, 0] - .05, ST[-1, 0] + .05, 30)], .008 if nr in (2, 3) else .005, "#aab2c0" if nr in (2, 3) else SW, m="chrom" if nr in (2, 3) else "lack", k=5)
        box(.08, .10, 2 * ZR - 2 * R - .16, SW, (e * .97, .15 if nr != 3 else .30, 0), m="plastik", rad=.025)
    def seite(z, y, e, dx=.007): w, yb, ym, ys, wt = (wert(z, k) for k in (1, 2, 3, 4, 5)); return (e * (float(np.interp(y, [yb, yb + .05, ym, ym + (ys - ym) * .45, ys], [w * .80, w * .95, w, w * .985, wt])) + dx), y, z)
    fuge = "#050608" if nr in (1, 0) else "#6d7482"; yo = lambda z: wert(z, 4) - .02
    for e in (-1, 1):  # drzwi: szczelina po obrysie, klamka; linie maski
        zv, zh_ = .58, -.52; P = [(zv + .06, yo(zv))] + [(zv - .02 * k, yo(zv) - (yo(zv) - .27) * k / 6) for k in range(1, 7)] + [(zv - .12 - (zv - zh_ - .12) * k / 8, .24) for k in range(9)] + [(zh_ - .02 - .03 * k, .27 + (yo(zh_) - .27) * k / 6) for k in range(1, 7)]
        rohr([seite(z, y, e) for z, y in P], .006, fuge, m="lack", k=5); box(.022, .026, .15, "#c9ced8", seite(-.30, yo(-.3) - .07, e, .012), m="chrom", rad=.009)
        rohr([(e * x, oben(x, z, .006), z) for x, z in [(.50 - .06 * k / 11, 1.0 + (ST[0, 0] - 1.28) * k / 11) for k in range(12)]], .005, fuge, m="lack", k=5)
    def linse(e, x, z, q=.026): y = oben(x, z, .022); ball(q * 1.5, "#cfd6e2", (e * x, y - q * .4, z), m="chrom", s=(1, .55, 1), sub=3); ball(q * .7, SCH, (e * x, y + q * .35, z), m="leucht:5", sub=2)
    z0, w0 = ST[0, 0], ST[0, 1]; zl = ST[-1, 0]
    for e in (-1, 1): box(.34, .06, .02, "#ff2a2a", (e * .55, ST[-1, 4] - .12, zl - .012), m="leucht:3", rad=.008)
    if nr == 0:  # Huracán Performante: klin, sześciokąty, Y w reflektorach, czarne skrzydło
        for e in (-1, 1):
            H = [(-.27, .0), (-.17, .12), (.19, .12), (.28, .0), (.18, -.10), (-.17, -.10)]; loft([[(e * (.45 + q * k), .265 + h * k, z) for q, h in H] for z, k in ((z0 - .14, 1), (z0 + .012, .96))], "#0a0b0e", m="plastik", winkel=25); rohr([(e * (.45 + q * .97), .265 + h * .97, z0 + .016) for q, h in H], .012, "#5a6170", m="chrom", k=6, zu=True)
            [box(.36, .010, .012, "#2c313c", (e * .45, .20 + k * .045, z0 + .016), m="chrom", rad=.003) for k in range(4)]; linse(e, .66, 1.80); linse(e, .72, 1.66, .022)
            nak(e, [(.36, 1.98), (.70, 1.93), (.84, 1.45), (.60, 1.55)], SW, dy=.014); led(e, [(.46, 1.94), (.66, 1.76), (.78, 1.52)], .016); led(e, [(.66, 1.76), (.46, 1.70)], .016)
            nak(e, [(.10, 1.75), (.20, 1.75), (.42, 1.10), (.26, 1.10)], SW)  # przetłoczenia maski
            zyl(.24, .05, SW, (e * 1.01, .55, -.62), (0, 0, PI / 2), m="plastik", n=6, fase=.006)
            box(.07, .55, .20, SW, (e * .50, 1.10, -1.86), (-.15, 0, 0), m="lack", rad=.015); box(.04, .24, .42, SW, (e * 1.02, 1.40, -1.92), m="lack", rad=.012); box(.05, .06, .30, f, (e * 1.02, 1.52, -1.92), m="lack", rad=.012)
            box(.20, .03, .45, SW, (e * .90, .10, z0 - .22), (0, e * -.35, 0), m="plastik", rad=.008)
        box(2.04, .055, .40, "#181a20", (0, 1.39, -1.92), (-.10, 0, 0), m="lack", rad=.02); box(1.36, .032, .38, SW, (0, .14, z0 - .12), m="plastik", rad=.008); zyl(.12, .09, SW, (0, .205, z0 - .03), (PI / 2, 0, 0), m="plastik", n=6, fase=.006)
    elif nr == 1:  # 911 GT3 RS: okrągłe reflektory w błotnikach, czarna maska z wlotami, skrzydło na łabędzich szyjach
        nak(1, [(-.34, 2.08), (.34, 2.08), (.48, 1.0), (-.48, 1.0)], "#111318", dy=.014, n=14)
        for e in (-1, 1):
            y = oben(.68, 1.76, .0); ball(.150, "#eaf2fa", (e * .68, y - .068, 1.76), (-.75, e * .25, 0), m="chrom", s=(.95, 1.2, .62), sub=3)
            with mit((e * .68, y + .000, 1.835), (-.75, e * .25, 0)): torus(.135, .016, "#15171c", (0, 0, 0), m="lack", n=36, k=8); torus(.092, .008, SCH, (0, 0, .012), m="leucht:4", n=30, k=6); [ball(.018, SCH, (a * .038, b * .045, .018), m="leucht:5", sub=1) for a in (-1, 1) for b in (-1, 1)]
            nak(e, [(.09, 1.72), (.30, 1.66), (.34, 1.30), (.12, 1.34)], "#3b414d", "plastik", .024); led(e, [(.09, 1.72), (.30, 1.66)], .006, 1)  # wloty w masce
            for k in range(4): nak(e, [(.56, 1.46 - k * .11), (.80, 1.44 - k * .11), (.80, 1.39 - k * .11), (.56, 1.41 - k * .11)], SW, "plastik", .016, 3)
            box(.36, .17, .10, SW, (e * .60, .27, z0 - .045), (0, e * .28, 0), m="plastik", rad=.03); box(.22, .022, .03, SCH, (e * .62, .39, z0 - .02), (0, e * .28, 0), m="leucht:3", rad=.006)
            rohr([(e * .42, .80, -1.55), (e * .44, 1.45, -1.62), (e * .44, 1.68, -1.78), (e * .44, 1.66, -1.93), (e * .44, 1.56, -2.0)], .030, SW, m="metall", k=8); box(.05, .36, .48, SW, (e * 1.03, 1.47, -2.02), m="lack", rad=.015); box(.052, .07, .40, f, (e * 1.03, 1.58, -2.02), m="lack", rad=.012)
            box(.11, .06, .75, SW, (e * 1.0, .14, .0), m="plastik", rad=.02)
        box(2.06, .06, .42, "#181a20", (0, 1.53, -2.02), (-.12, 0, 0), m="lack", rad=.022); box(.86, .22, .10, SW, (0, .28, z0 - .03), m="plastik", rad=.05); [box(.80, .012, .02, "#454b58", (0, .22 + k * .055, z0 + .024), m="chrom", rad=.004) for k in range(3)]; box(1.30, .03, .32, SW, (0, .15, z0 - .12), m="plastik", rad=.008)
    elif nr == 2:  # Corvette C8 Z06: bumerangi, trójkątne wloty za drzwiami, szeroki dolny grill
        for e in (-1, 1):
            nak(e, [(.34, 2.04), (.82, 1.82), (.90, 1.52), (.70, 1.66)], "#2a303c", dy=.016); led(e, [(.40, 2.00), (.74, 1.82), (.86, 1.56)], .017); led(e, [(.52, 1.90), (.70, 1.70)], .008); linse(e, .66, 1.80, .024); linse(e, .78, 1.68, .022)
            box(.44, .20, .12, SW, (e * .62, .24, z0 - .08), (0, e * .42, 0), m="plastik", rad=.04); box(.40, .012, .02, "#8a93a4", (e * .62, .24, z0 - .012), (0, e * .42, 0), m="chrom", rad=.004)
            flaeche(lambda u, v: (e * (wert(-.45 - .50 * u, 1) + .012), .36 + .44 * u * v + .10 * (1 - u), -.45 - .50 * u) if e > 0 else (e * (wert(-.95 + .50 * u, 1) + .012), .36 + .44 * (1 - u) * v + .10 * u, -.95 + .50 * u), 6, 4, SW, "plastik")
            box(.05, .05, 1.7, "#1668e8", (e * 1.02, .20, 0), m="lack", rad=.015); nak(e, [(.28, 1.55), (.50, 1.50), (.55, 1.15), (.34, 1.18)], SW, "plastik")
        box(.62, .14, .08, SW, (0, .24, z0 - .025), m="plastik", rad=.03); box(1.36, .032, .36, SW, (0, .14, z0 - .12), m="plastik", rad=.008); rohr([(0, oben(0, z, .016), z) for z in np.linspace(.8, z0 - .03, 12)], .008, "#8a93a4", m="chrom", k=5)
    else:  # GLS: wysoki, pionowa atrapa, relingi, stopnie
        box(1.02, .54, .06, "#c9ced8", (0, .66, z0 + .005), m="chrom", rad=.14, seg=4); box(.92, .46, .07, SW, (0, .66, z0 + .012), m="plastik", rad=.12, seg=4); [box(.028, .43, .025, "#dfe4ec", (-.38 + k * .095, .66, z0 + .05), m="chrom", rad=.008) for k in range(9)]
        for e in (-1, 1):
            [(torus(.040, .009, "#c9ced8", (e * (.63 + k * .13), .795, z0 + .042 - k * .036), m="chrom", n=24, k=6), ball(.027, "#eef8ff", (e * (.63 + k * .13), .795, z0 + .036 - k * .036), m="leucht:5", sub=2)) for k in range(2)]; box(.34, .15, .09, "#2a3140", (e * .70, .80, z0 - .02), (0, e * .28, 0), m="lack", rad=.05, seg=4); box(.36, .045, .03, SCH, (e * .70, .855, z0 + .035), (0, e * .28, 0), m="leucht:6", rad=.008); box(.12, .06, .02, SCH, (e * .74, .775, z0 + .025), (0, e * .28, 0), m="leucht:4", rad=.02)
            box(.34, .18, .10, SW, (e * .66, .40, z0 - .03), (0, e * .26, 0), m="plastik", rad=.04)
            rohr([(e * .66, 1.80, .50), (e * .70, 1.88, .30), (e * .70, 1.88, -1.50), (e * .66, 1.80, -1.72)], .022, "#c9ced8", m="chrom", k=8); box(.22, .05, 1.85, "#8a93a4", (e * 1.06, .27, 0), m="chrom", rad=.02)
            for z in (.02, -.78, -1.55): rohr([(e * .935, 1.12, z), (e * .80, 1.76, z)], .03, f, m="lack", k=6)
            rohr([(e * .935, 1.13, .9), (e * .935, 1.135, -1.9)], .012, "#c9ced8", m="chrom", k=5)
        box(.70, .09, .08, "#c9ced8", (0, .32, z0 - .01), m="chrom", rad=.03); box(1.7, .08, .14, SW, (0, .34, z0 - .09), m="plastik", rad=.03)
    tafel(("HB LVL 1", "HB LVL 2", "HB LVL 3", "HB LVL 99")[nr], .40, .09, (0, (.215, .18, .17, .40)[nr], z0 + (.07, .06, .06, .075)[nr]), bg="#f6f6f2", fg="#15171c", rand="#15171c", dick=.012)
    for e in (-1, 1):
        for z in (ZR, -ZR): g14_rad(e * .95, R, z, R, A["felge"], A["sattel"], (.46, -.46)[nr % 2] if z > 0 else 0)
G14_LED = ("#eaf3ff", "#ff2436", "#ff8a1e", "#39ff7a")
def g14_linie(a, b, k, q=.013, st=3.0): rohr([a, b], q, G14_LED[k], m=f"leucht:{st}", k=5)
def g14_regal(p):  # regał z narzędziami: czerwony wózek z szufladami, tablica z kluczami
    with mit(p):
        box(.72, .86, .46, "#c4121f", (0, .47, 0), m="lack", rad=.02); [(box(.64, .13, .02, "#e01a28", (0, .15 + i * .165, .235), m="lack", rad=.01), box(.50, .022, .025, "#dfe4ec", (0, .19 + i * .165, .252), m="chrom", rad=.006)) for i in range(5)]; box(.76, .05, .50, "#15171c", (0, .925, 0), m="lack", rad=.012); [zyl(.05, .05, "#101115", (e * .30, .03, .16), (0, 0, PI / 2), m="gummi", n=14) for e in (-1, 1)]
        box(.72, 1.30, .04, "#2a2e38", (0, 1.66, -.18), m="metall", rad=.01)
        for i in range(6): x = -.27 + i * .108; h = .42 - i * .035; box(.03, h, .02, "#dfe4ec", (x, 2.22 - h / 2, -.145), m="chrom", rad=.008); torus(.032, .012, "#dfe4ec", (x, 2.22 - h - .02, -.145), m="chrom", n=18, k=6)
        for i in range(4): x = -.24 + i * .16; box(.045, .15, .04, ("#e01a28", "#ffb414")[i % 2], (x, 1.62, -.13), m="plastik", rad=.012); box(.016, .16, .016, "#dfe4ec", (x, 1.46, -.13), m="chrom", rad=.004)
        for j, y in enumerate((1.16, 1.99)):
            if j == 0: box(.72, .03, .30, "#15171c", (0, y, -.04), m="lack", rad=.008); [dose(i, (-.25 + i * .165, y + .016, .0), .24, .2 * i, 14) for i in range(4)]
        g14_linie((-.40, 2.36, -.14), (.40, 2.36, -.14), 0)
def g14_trikot(x, y, z, f, f2):  # oprawiona koszulka
    box(1.14, 1.36, .04, "#e9edf2", (x, y, z), m="papier", rad=.008); rahmen(x, y, 1.18, 1.40, z + .03, .07, "#101115", "lack"); trikot((x, y - .06, z + .07), f, f2, "23", 1.62); f.startswith("#f") and tafel("23", .34, .34, (x, y - .06, z + .125), bg=f, fg=f2, font=GY.FETT); g14_linie((x - .5, y + .76, z + .06), (x + .5, y + .76, z + .06), 0, .012, 3.5)
def garage14():
    ZF = -1.55; H1, H2 = 2.05, 4.45; SW, SW2 = "#0c0d11", "#15171d"; R = random.Random(3)
    boden(18, 15, "#8d919c", "schach", (0, 0, 3.4), .6)
    for x in (-3.45, 3.45): box(.05, .006, 7.0, "#eaf3ff", (x, .004, 2.0), m="leucht:2.4", rad=0)
    for z, w in ((-1.30, 6.9), (5.5, 6.9)): box(w, .006, .05, "#eaf3ff", (0, .004, z), m="leucht:2.4", rad=0)
    for e in (-1, 1): box(.035, .006, 6.6, "#ff2436", (e * 3.28, .004, 2.0), m="leucht:2", rad=0)
    hexe(0, .012, .25, 1.15, st=3.0, q=.016, dreh_=(PI / 2, 0, 0)); hexe(0, .012, .25, 1.32, f="#ff2436", st=2.2, q=.011, dreh_=(PI / 2, 0, 0))
    box(2.0, .008, 2.0 * MKV * 1.15, "#0a0b0f", (0, .004, 3.1), m="lack", rad=.002); marke_("weiss", 1.75, (0, .012, 3.1), (-PI / 2, 0, 0), st=.9); [box(2.05, .008, .035, "#ff2436", (0, .006, 3.1 + e * MKV * 1.15), m="leucht:2.4", rad=0) for e in (-1, 1)]
    for x, w in ((0, .52), (-3.72, .50), (3.72, .50)):  # filary z LED
        box(w, H2 + .5, .5, SW2, (x, (H2 + .5) / 2, ZF - .25), m="lack", rad=.02); [box(.026, H2 + .3, .02, "#eaf3ff", (x + e * (w / 2 - .04), (H2 + .3) / 2 + .1, ZF + .012), m="leucht:3", rad=.006) for e in (-1, 1)]
    for k, y in enumerate((.55, .82, 2.75, 3.02)): g14_linie((-.19, y, ZF + .016), (.19, y + .20, ZF + .016), (1, 2, 3, 1)[k], .012)
    marke_("weiss", .30, (0, 3.75, ZF + .018), st=1.3); gon_("rot", .40, (0, 1.62, ZF + .018), st=1.4)
    for y, h in ((H1 + .19, .38), (H2 + .26, .52)): box(8.0, h, .58, SW2, (0, y, ZF - .24), m="lack", rad=.02); [box(8.02, .022, .60, "#eaf3ff", (0, y + e * (h / 2 - .02), ZF - .24), m="leucht:2.4", rad=.006) for e in (-1, 1)]
    for e in (-1, 1): gon_("creme", .80, (e * 1.86, H1 + .19, ZF + .056), st=1.1); g14_linie((e * .35, H1 + .10, ZF + .056), (e * 1.32, H1 + .10, ZF + .056), 1, .010); g14_linie((e * 2.40, H1 + .28, ZF + .056), (e * 3.45, H1 + .28, ZF + .056), 3, .010)
    for e in (-1, 1):  # czarne ściany boczne z długimi liniami LED
        wand(5, 9, SW, (e * 6.45, 4.5, ZF - .30), m="lack")
        for k in range(8): y = .35 + k * .72; g14_linie((e * 3.99, y, ZF - .27), (e * 8.5, y + (1.4 if k % 2 else 0), ZF - .27), k % 4, .018)
    wand(16, 4.6, SW, (0, H2 + .5 + 2.3, ZF + .0), m="lack")  # góra: zasłania podniesione górne bramy
    for k, (a, b) in enumerate((((-4.6, 5.15), (-2.3, 7.75)), ((-4.6, 6.15), (-2.3, 6.15)), ((-4.6, 7.2), (-2.3, 5.6)), ((4.6, 5.15), (2.3, 7.75)), ((4.6, 6.15), (2.3, 6.15)), ((4.6, 7.2), (2.3, 5.6)), ((-4.6, 5.45), (-2.3, 5.45)), ((4.6, 5.45), (2.3, 5.45)))): g14_linie((*a, ZF + .02), (*b, ZF + .02), (1, 0, 2, 3, 0, 1, 2, 3)[k], .020, 3.2)
    for e in (-1, 1): wabe(e * 3.0 - .50, 6.35, ZF + .035, .24, 3, 3, {(0, 1), (2, 0), (1, 2)}, "#31353f", f2="#22252d")
    with knoten("schild", (0, 5.55, ZF + .02)): box(4.3, .84, .08, "#07080b", (0, 5.55, ZF + .05), m="lack", rad=.02); tafel("GET ON MY LVL", 4.15, .70, (0, 5.55, ZF + .095), bg="#07080b", fg="#ffffff", st=2.2); rahmen(0, 5.55, 4.3, .84, ZF + .10, .035, "#ff2436", "leucht:3")
    for x, f, f2 in ((-1.45, "#f2f2ee", "#c8102e"), (0, "#c8102e", "#111216"), (1.45, "#0f4d2a", "#c8102e")): g14_trikot(x, 6.85, ZF + .05, f, f2)
    wand(16, 4.6, SW, (0, 7.75, .7), (PI / 2, 0, 0), m="lack")  # sufit z sześciokątami LED
    for i in range(13):
        for j in range(3): hexe((i - 6) * .66, 7.72, -1.05 + j * .76 + (i % 2) * .38, .42, st=3.2, q=.018, dreh_=(PI / 2, 0, 0))
    for x, y, z, s in ((-2.45, 6.55, .2, "raspberry"), (-2.95, 5.85, -.3, "tropical"), (2.45, 6.55, .2, "blaubeere"), (2.95, 5.85, -.3, "raspberry")):  # lampy-puszki
        rohr([(x, 7.75, z), (x, y + .72, z)], .008, "#c9ced8", m="chrom", k=5); dose(s, (x, y, z), .72, .3 * x, 24); torus(.12, .016, "#fff0c8", (x, y - .012, z), (PI / 2, 0, 0), m="leucht:4", n=30, k=6)
    g14_regal((-3.55, 0, ZF + .30)); kuehlschrank((3.60, 0, ZF + .24), .70, 2.0, .44, 4, 5, -.10)
    P = [(-1.86, 0), (1.86, 0), (-1.86, H1 + .38), (1.86, H1 + .38)]; W, TI = 3.2, 5.2
    for i, (x, y) in enumerate(P):  # czarne boksy z liniami LED
        h = H1 if i < 2 else H2 - H1 - .38; zb = ZF - TI; zm = ZF - TI / 2; wand(W + .2, h, SW, (x, y + h / 2, zb), m="lack"); [wand(TI, h, SW, (x + e * (W / 2 + .02), y + h / 2, zm), (0, -e * PI / 2, 0), m="lack") for e in (-1, 1)]; boden(W + .1, TI, "#8d919c", "schach", (x, y + .006, zm)); wand(W + .1, TI, SW, (x, y + h - .004, zm), (PI / 2, 0, 0), m="lack")
        for e in (-1, 1): [g14_linie((x + e * (W / 2 - .01), y + h * q, ZF - .1), (x + e * (W / 2 - .01), y + h * q2, zb + .05), k) for q, q2, k in ((.18, .18, 1), (.45, .62, 2), (.74, .74, 0), (.90, .60, 3))]
        [box(.028, .006, TI - 1.4, "#eaf3ff", (x + e * 1.35, y + .012, ZF - TI / 2 - .6), m="leucht:2.4", rad=0) for e in (-1, 1)]; box(2.72, .006, .03, "#eaf3ff", (x, y + .012, zb + .12), m="leucht:2.4", rad=0)
        zw = zb + .05
        if i >= 2:  # górne (czarne auta): równy świecący panel jako kontra, ciemne żebra
            box(W - .24, h - .24, .02, "#9db4d8", (x, y + h / 2, zw), m="leucht:0.9", rad=.0); [box(.035, h - .24, .03, SW2, (x - 1.2 + k * .48, y + h / 2, zw + .02), m="lack", rad=.008) for k in range(6)]; g14_linie((x - 1.45, y + h - .14, zw + .05), (x + 1.45, y + h - .14, zw + .05), 0, .022, 3.5)
        else:
            wabe(x - 1.45, y + .22, zw, .205, 10, int((h - .3) / .355), {(a, b) for a in range(10) for b in range(6) if (a * 3 + b * 5) % 7 == 0}, "#2b2f39", f2="#1d2028")
            for k, (a, b) in enumerate((((-1.5, .25), (-.2, 1.9)), ((-1.0, .25), (.3, 1.9)), ((1.5, .4), (.4, 1.9)), ((-1.55, 1.35), (1.55, 1.35)))): g14_linie((x + a[0], y + a[1], zw + .035), (x + b[0], y + b[1], zw + .035), (1, 0, 2, 3)[k], .016)
        [hexe(x + (k - 2) * .56, y + h - .035, ZF - .75 - (k % 2) * .5, .30, st=3.4, dreh_=(PI / 2, 0, 0)) for k in range(5)]; [hexe(x + (k - 2) * .56, y + h - .035, ZF - 2.0 - (k % 2) * .5, .30, st=3.0, dreh_=(PI / 2, 0, 0)) for k in range(5)]
        with knoten(f"tor{i}", (x, y + h, ZF - .06)):
            if i < 2:  # dolne: szklana brama segmentowa (po podniesieniu nie zasłania górnych aut)
                flaeche(lambda u, v: (x + (u - .5) * W, y + h * v, ZF - .06), 1, 1, "#bfe2ff", "glas"); [box(W + .02, .022, .03, "#565c6a", (x, y + .02 + (h - .04) * k / 4, ZF - .06), m="metall", rad=.006) for k in range(5)]; [box(.03, h, .03, "#565c6a", (x + e * (W / 2 - .02), y + h / 2, ZF - .06), m="metall", rad=.006) for e in (-1, 1)]; box(.5, .035, .05, "#dfe6f0", (x, y + .16, ZF - .02), m="chrom", rad=.01)
            else:
                [box(W + .02, h / 6 - .012, .05, (SW2, "#1d2028")[k % 2], (x, y + h * (k + .5) / 6, ZF - .06), m="lack", rad=.012) for k in range(6)]; [g14_linie((x - 1.45, y + h * q, ZF - .028), (x + 1.45, y + h * q, ZF - .028), k, .009) for q, k in ((.17, 1), (.83, 0))]; marke_("weiss", .60, (x, y + h * .52, ZF - .022), st=.9)
        with knoten(f"auto{i}", (x, y, ZF - 1.45)):
            hub = (0, 0, .11, .06)[i]
            if hub: box(2.5, hub - .02, 4.7, "#3b404c", (x, y + hub / 2, ZF - 1.45), m="metall", rad=.02); box(2.5, .022, .03, "#eaf3ff", (x, y + hub / 2, ZF + .91), m="leucht:3", rad=.004)
            with mit((x, y + .008 + hub, ZF - 1.45), (0, 0, 0), AUTOS[i]["s"]): sportwagen(i, f"auto{i}")
    for x, z in ((-3.15, -.75), (3.12, -.8)):  # stosy opon przy filarach
        for j in range(3): torus(.20, .095, "#111216", (x, .10 + j * .185, z), (PI / 2, 0, 0), m="gummi", n=30, k=10)

# ───────── 25–28. plaża i basen na daszku czapki ─────────
def daszek14():
    himmelwand("tag", 62, 1.6, 46, .70, 3)
    with knoten("meer", (0, -1.25, 0)): rep(flaeche(lambda u, v: ((u - .5) * 150, -1.25, 32 - 94 * v), 20, 14, "#ffffff", "bild:meer"), 40, 25)
    C = Vector((-5.4, 0, -8.2)); d = -C.normalized(); n = Vector((d.z, 0, -d.x)); E = C + d * 6.1; AU, AV, AB = 6.2, 6.2, 5.2; RK, HK = 4.6, 4.9
    def rand(a, k=1.0, y=0): c = cos(a); p = E + d * c * (AU if c > 0 else AB) * k + n * sin(a) * AV * k; return (p.x, y, p.z)
    rohr([rand(2 * PI * i / 120, 1.0, -.16) for i in range(120)], .17, "#1a1b21", m="kappe", k=14, zu=True); flaeche(lambda u, v: rand(2 * PI * (1 - u), v, -.02), 120, 12, "#1c1d24", "kappe", (30, 5)); flaeche(lambda u, v: rand(2 * PI * u, v, -.33), 60, 3, "#24252c", "kappe", (30, 5))
    for k in (.975, .935, .895):  # szwy daszka
        for i in range(150): a = 2 * PI * i / 150; p, q = Vector(rand(a, k, -.012)), Vector(rand(a + .024, k, -.012)); box((q - p).length, .010, .014, "#50525f", tuple((p + q) / 2), (0, -math.atan2(q.z - p.z, q.x - p.x), 0), m="stoff", rad=0)
    wel = lambda a: .855 + .022 * sin(a * 5 + 1) + .012 * sin(a * 11); flaeche(lambda u, v: rand(2 * PI * (1 - u), v * wel(2 * PI * (1 - u)), .0 if v < .97 else -.02), 120, 26, lambda u, v: "#f7dca0" if v < .93 else "#e9c885", "sand", (24, 5))
    def kr(a, h, k=1.0): r = RK * k * math.sqrt(max(0, 1 - h ** 2.7)); q = C + (d * cos(a) * 1.04 + n * sin(a) * .97) * r; return (q.x, HK * h * k, q.z)  # główka czapki stoi tam, gdzie we wzorze willa
    flaeche(lambda u, v: kr(-PI + 2 * PI * u, v), 72, 20, "#1b1c23", "kappe", (28, 7)); NA = [PI / 6 + .5 + i * PI / 3 for i in range(6)]; [rohr([kr(a, h / 14, 1.004) for h in range(15)], .026, "#33353f", m="kappe", k=6) for a in NA]; [rohr([kr(a + e * .032, h / 14, 1.006) for h in range(14)], .008, "#8d8f9c", m="stoff", k=4) for a in NA for e in (-1, 1)]; ball(.30, "#26272f", (C.x, HK, C.z), m="kappe", s=(1, .5, 1), sub=3); rohr([kr(2 * PI * i / 70, .02, 1.01) for i in range(70)], .07, "#26272f", m="kappe", k=8, zu=True)
    flaeche(lambda u, v: kr(.62 + (u - .5) * .62, .14 + .56 * v, 1.012), 16, 14, "#ffffff", "bild:marke_weiss:.6")
    X0, X1, Z0, Z1 = -1.45, 2.15, -4.7, -.95; cx, cz = (X0 + X1) / 2, (Z0 + Z1) / 2  # basen
    for w, dd, x, z in ((X1 - X0 + .84, .42, cx, Z0 - .21), (X1 - X0 + .84, .46, cx, Z1 + .23), (.42, Z1 - Z0, X0 - .21, cz), (.42, Z1 - Z0, X1 + .21, cz)): box(w, .15, dd, "#fbf8ef", (x, .055, z), m="stein", rad=.035)
    for i in range(26): box(.135, .07, .012, ("#1fa6c9", "#48c8e0", "#167fa8")[i % 3], (X0 + .07 + i * .139, .085, Z0 + .008), m="keramik", rad=0)
    with knoten("wasser", (cx, .055, cz)): rep(flaeche(lambda u, v: (X0 + (X1 - X0) * u, .055 + .008 * sin(u * 19) * cos(v * 17), Z1 + (Z0 - Z1) * v), 36, 36, "#ffffff", "bild:pool"), 1.5, 1.6)
    [rohr([(1.45 + e * .17, .02, Z1 - .12), (1.45 + e * .17, .62, Z1 - .10), (1.45 + e * .17, .70, Z1 + .08), (1.45 + e * .17, .58, Z1 + .24), (1.45 + e * .17, .12, Z1 + .26)], .020, "#dfe5ee", m="chrom", k=10) for e in (-1, 1)]
    with knoten("ring", (1.25, .10, -1.95)): [flaeche(lambda u, v: (lambda a, b: (1.25 + cos(a) * (.30 + .105 * cos(b)), .13 + .105 * sin(b), -1.95 + sin(a) * (.30 + .105 * cos(b))))((i + u) * PI / 4, 2 * PI * v), 7, 14, ("#df2230", "#ffffff")[i % 2], "lack") for i in range(8)]
    for i, (s, x, z, dy) in enumerate((("raspberry", -.72, -2.35, .35), ("tropical", .95, -3.35, -.45), ("blaubeere", -.45, -3.95, .1))):  # pontony-puszki
        with knoten(f"ponton{i}", (x, .06, z)), mit((x, .17, z), (0, dy, 0)): dose(s, (-.62, 0, 0), 1.24, 0, 34, (0, 0, -PI / 2)); ball(.10, "#ffffff", (-.30, .235, 0), m="stoff", s=(1.4, .5, 1.6), sub=3)
    for i, (x, z, h, r) in enumerate(((-1.95, -2.7, 2.15, 1.0), (2.75, -3.6, 2.3, 1.05), (.75, -5.75, 2.1, .95))):
        with knoten(f"schirm{i}", (x, 0, z)): schirm(x, z, h, R=r)
    liege(-1.98, -1.75, .22, "#df2230"); liege(2.72, -2.35, -.35, "#df2230"); liege(2.95, -4.6, -.45, "#ffffff"); liege(1.55, -5.55, .3, "#df2230"); liege(-.25, -5.6, -.2, "#ffffff")
    palme(2.55, -5.7, 3.9, -.55); palme(-1.35, -5.7, 3.1, .35); palme(3.2, -2.9, 3.6, .5); palme(-2.7, -.9, 3.4, -.5)
    with mit((-.98, 0, -.02), (0, .3, 0)): box(.62, .012, 1.0, "#c01f2a", (0, .008, 0), m="stoff", rad=.004); gon_("creme", .88, (0, .016, 0), (-PI / 2, 0, PI / 2)); [box(.62, .014, .05, "#fff6e2", (0, .009, e * .44), m="stoff", rad=.004) for e in (-1, 1)]
    for i in range(6): a0 = i * PI / 3; flaeche(lambda u, v: (lambda a, b: (-1.42 + .17 * cos(b) * sin(a), .17 + .17 * sin(b), -.42 + .17 * cos(b) * cos(a)))(a0 + u * PI / 3, -PI / 2 + v * PI), 5, 10, ("#ffffff", "#e4202e", "#ffffff", "#ffc93c", "#ffffff", "#2f8fe0")[i], "lack")
    eiskiste((1.02, 0, -.32), -.25)
    with mit((1.62, 0, -.15), (0, -.2, 0)): rohr([(0, 0, 0), (0, 1.12, 0)], .030, "#a9703c", m="holz", k=8); tafel("Meerblick:|Jo. Geht.", .56, .30, (0, .98, .035), (0, 0, .04), bg="#fff3d8", fg="#1b5f9e", font=GY.RUND, dick=.03, rahmen="#c98f56"); tafel("GÖNRGY-Bar", .50, .13, (.03, .70, .035), (0, 0, -.05), bg="#c01f2a", fg="#fff6e2", font=GY.RUND, dick=.025)
    R = random.Random(5); [ball(.022 + R.random() * .025, R.choice(["#ffffff", "#ffc7b5", "#fff0d2"]), (-2.4 + R.random() * 5, .004, .1 + R.random() * 1.8), m="keramik", s=(1, .4, .8), sub=1) for _ in range(34)]
    for i in range(30):
        x, _, z = rand(R.random() * 6.28, .80 + .05 * R.random())
        if z < -1: [M.blatt(.32 + .1 * (j % 3), .02, ("#4cae4c", "#6cc45a")[j % 2], (x, 0, z), (-1.2 + .12 * (j % 4), j * 1.1 + i, 0), .3) for j in range(7)]
    for i in range(3): flaeche(lambda u, v: (lambda a: rand(a, 1.05 + i * .10 + v * (.055 - i * .012) + .012 * sin(a * 9 + i * 2), -1.235 + i * .004))(2 * PI * (1 - u)), 160, 1, "#ffffff", "papier")
    for x, z, s, h, sd in ((9, -46, 9, 11, 1), (19, -48, 11, 15, 2), (-1, -52, 8, 8, 3), (30, -44, 10, 11, 4), (-17, -50, 11, 13, 5), (-29, -44, 10, 10, 6)): berg(x, z, s, h, sd)  # zielone góry jak we wzorze
    with knoten("boot", (4.6, -1.15, -17)), mit((4.6, -1.15, -17), (0, .5, 0)): loft([[(a, b, z) for a, b in ((-w, .62), (-w * .7, .05), (w * .7, .05), (w, .62))] for z, w in ((-1.7, .5), (-1, .72), (.4, .68), (1.9, .06))], "#ffffff", m="lack"); box(.8, .38, 1.1, "#fbf8ef", (0, .78, -.5), m="lack", rad=.06); rohr([(0, .6, .2), (0, 4.0, .2)], .035, "#a9703c", m="holz", k=8); flaeche(lambda u, v: (.05 + .12 * sin(PI * v), .95 + 2.9 * v, .1 - 1.5 * u * (1 - v)), 6, 8, "#df2230", "stoff"); flaeche(lambda u, v: (-.05 - .1 * sin(PI * v), .95 + 2.6 * v, .3 + 1.3 * u * (1 - v)), 6, 8, "#ffffff", "stoff")
def berg(x, z, s, h, sd):
    N1 = rausch(128, 1.5, seed=100 + sd); R = random.Random(sd); hoehe = lambda r, a: max(0, 1 - r) ** 1.25 * (.80 + 1.1 * abs(N1[int(a / 2 / PI * 90) % 128, int(r * 60)] - .35)) * h
    flaeche(lambda u, v: (x + cos(2 * PI * u) * s * v, -1.4 + hoehe(v, 2 * PI * (u % 1)), z + sin(2 * PI * u) * s * v * .6), 56, 16, lambda u, v: "#eef1f4" if v < .22 else "#b4bcc4" if v < .46 else ("#4fae4c", "#5fbf55", "#419a45")[int(u * 56 + v * 30) % 3], "stein", (s, s), 30)
    for i in range(75): a, r = R.random() * PI, .48 + .50 * R.random(); ball(.34 + R.random() * .3, R.choice(["#2f8f3a", "#3fa844", "#57bd4e"]), (x + cos(a) * s * r, -1.25 + hoehe(r, a), z + sin(a) * s * r * .6), m="blatt", s=(1, 1.2, 1), sub=1)

# ───────── 37–46. kuchnia i bar ─────────
def kueche14():
    Z = -2.05; boden(8, 7, "#5a5f6b", "platten", (0, 0, 1.2)); FS = ["#55628c", "#5f6d9a", "#55628c", "#6674a4"]
    [box(.36, 3.9, .04, FS[(0, 1)[i % 2] if i < 11 else 2 + i % 2], (-3.8 + i * .36, 1.95, Z), m="lack", rad=.006, seg=1) for i in range(22)]; wand(8, .55, "#c9d2e4", (0, 1.22, Z + .025), m="fliesen"); box(8, .03, .05, "#8a5a34", (0, 1.50, Z + .03), m="lack", rad=.008); box(8, .016, .055, "#f7f3ea", (0, 1.525, Z + .03), m="chrom", rad=.004)
    [wand(7, 4, ("#5b6893", "#5b6893")[e > 0], (e * 3.6, 2, 1.2), (0, -e * PI / 2, 0), m="lack") for e in (-1, 1)]; wand(8, 7, "#e6e3dc", (0, 3.9, 1.2), (PI / 2, 0, 0), m="putz"); box(8, .10, .16, "#f7f3ea", (0, 3.32, Z + .08), m="lack", rad=.02); box(8, .025, .05, "#8a5a34", (0, 3.24, Z + .10), m="leucht:1.6", rad=.006)
    for x0, x1 in ((-4, -1.02), (-.24, 4)):  # zabudowa po obu stronach lodówki
        w, m = x1 - x0, (x0 + x1) / 2; box(w, .84, .58, "#1d2028", (m, .42, Z + .30), m="lack", rad=.02); box(w, .055, .66, "#3a3f4b", (m, .895, Z + .32), m="keramik", rad=.02); [box(w, .012, .015, "#e8edf2", (m, .885 + i * .018, Z + .652), m="chrom", rad=.004, seg=1) for i in range(2)]; box(w, .10, .52, "#2a2f3e", (m, .05, Z + .33), m="lack", rad=.01); k = int(w / .60); [(box(w / k - .07, .60, .02, "#e6eaf2", (x0 + w * (i + .5) / k, .47, Z + .595), m="lack", rad=.025), box(.22, .02, .03, "#e8edf2", (x0 + w * (i + .5) / k, .69, Z + .612), m="chrom", rad=.008)) for i in range(k)]
    kuehlschrank((-.63, 0, Z + .34), .74, 2.16, .62, 5, 5, 0, "#d3202c", "kuehltuer", .22)  # podświetlona lodówka z rzędami puszek
    for y in (1.66, 2.10, 2.54):  # półki z butelkami i puszkami
        box(2.5, .035, .24, "#7a4d2c", (1.36, y, Z + .14), m="lack", rad=.012); box(2.5, .012, .02, "#ffffff", (1.36, y - .02, Z + .262), m="leucht:1.4", rad=.003, seg=1); [box(.03, .10, .18, "#5d3a20", (x, y - .06, Z + .11), m="lack", rad=.01) for x in (.2, 1.3, 2.4)]
        for i in range(15): (dose(i, (.20 + i * .165, y + .018, Z + .16), .25, .2 * sin(i * 3), 18) if y < 1.7 else flasche((.20 + i * .165, y + .018, Z + .14 + .02 * (i % 2)), 1.12))
    box(.84, .84 * MKV * .80, .03, "#7c1420", (-.63, 2.64, Z + .05), m="lack", rad=.015); rahmen(-.63, 2.64, .84, .84 * MKV * .80, Z + .065, .016, "#ff5a6a", "leucht:2.5"); marke_("rot", .54, (-.63, 2.64, Z + .08), st=2.6)
    tafel("Eiskalt genießen", .62, .15, (.36, 2.94, Z + .04), bg="#c01f2a", fg="#fff6e2", font=GY.RUND, dick=.02)
    for x, s, f in ((-.12, 1.0, "#ffe9b0"), (.86, 1.0, "#ffe08a"), (1.14, .92, "#ffe9b0"), (-1.32, 1, "#ffe9b0")):  # shake'i
        with mit((x, .925, Z + .44), (0, 0, 0), s * 1.12): dreh([(0, 0), (.055, 0), (.055, .012), (.022, .03), (.030, .05), (.062, .24), (.066, .245), (0, .245)], f, m="keramik", n=26); [ball(.045 - .010 * k, "#fffaf0", (0, .262 + k * .035, 0), m="keramik", s=(1.2, .8, 1.2), sub=2) for k in range(3)]; ball(.018, "#d8202c", (0, .36, 0), m="lack", sub=2); rohr([(.02, .22, 0), (.055, .42, .01)], .007, "#e4202e", m="plastik", k=6)
    with mit((.52, .925, Z + .36)): dreh([(0, 0), (.13, 0), (.14, .02), (.14, .15), (.15, .155), (.13, .155), (.13, .03), (0, .03)], "#e4202e", m="lack", n=32); rohr([(.14, .12, 0), (.34, .15, .06)], .014, "#20242e", m="gummi", k=8); dreh([(.14, .16), (.08, .19), (.02, .20), (.02, .22), (0, .225)], "#ff5a4a", m="lack", n=30)
    for i, x in enumerate((-.85, .30, 1.45)):
        with knoten(f"lampe{i}", (x, 3.9, -.95)): rohr([(x, 3.9, -.95), (x, 3.02, -.95)], .008, "#20242e", m="gummi", k=6); dreh([(.03, .22), (.05, .16), (.20, .02), (.21, 0), (.195, .005), (.045, .14), (0, .15)], ("#ffc93c", "#f4f6fb", "#ffc93c")[i], (x, 2.82, -.95), m="lack", n=36); ball(.065, "#fff0c8", (x, 2.86, -.95), m="leucht:5", sub=2)
    # blat z przodu: toster, tost, talerz, butelka, Magerquark, krem orzechowy, puszki
    TY, TZ = .70, .82; [box(3.4, .065, .155, ("#7d4a2a", "#87522f", "#74431f")[i % 3], (0, TY - .033, TZ - .31 + i * .157), m="lackholz", rad=.008, seg=2) for i in range(5)]; box(3.42, .05, .03, "#a9703c", (0, TY - .03, TZ + .405), m="lackholz", rad=.012); box(3.2, TY - .07, .62, "#8a5a34", (0, (TY - .07) / 2, TZ), m="lack", rad=.02); [box(.03, TY - .16, .02, "#6b4226", (-1.5 + i * .2, (TY - .07) / 2, TZ + .315), m="lack", rad=.006, seg=1) for i in range(16)]
    toaster((.31, TY, .78))
    with knoten("teller", (-.05, TY, .98)), mit((-.05, TY, .98)): dreh([(0, .006), (.09, .006), (.10, 0), (.115, 0), (.175, .024), (.178, .030), (.115, .012), (0, .012)], "#fdfbf5", m="keramik", n=48); torus(.160, .003, "#e4202e", (0, .0245, 0), (PI / 2, 0, 0), m="lack", n=48, k=5)
    with knoten("flasche", (-.34, TY, .66)), mit((-.34, TY, .66), (0, 0, 0), 1.45): dreh([(0, 0), (.040, 0), (.045, .006), (.045, .16), (.041, .185), (.019, .235), (.015, .30), (.018, .305), (.018, .318), (.012, .32), (0, .318)], "#fffaf0", m="keramik", n=44); dreh([(.0458, .030), (.0458, .148)], "#14161c", m="papier", n=44); flaeche(lambda u, v: (sin((u - .5) * 1.5) * .0464, .040 + .098 * v, cos((u - .5) * 1.5) * .0464), 14, 1, "#ffffff", "bild:marke_weiss"); [torus(.0461, .0012, GOLD, (0, y, 0), (PI / 2, 0, 0), m="gold", n=44, k=4) for y in (.030, .148)]
    with knoten("quark", (-.27, TY, 1.03)): quark((-.27, TY, 1.03), 1.25, .15)
    with knoten("nusscreme", (.17, TY, 1.05)): nusscreme((.17, TY, 1.05), 1.2, -.1)
    with knoten("dose", (-.41, TY, .98)): dose("raspberry", (-.41, TY, .98), .24, .1, 32)
    dose("tropical", (.60, TY, .80), .24, -.15, 32); box(.34, .018, .24, "#c98f56", (-.86, TY + .009, .86), (0, .2, 0), m="holz", rad=.008); brotlaib((-.86, TY + .018, .86))
def brotform(b, h, k=1.0): Q = [(-.40, 0), (.40, 0), (.42, .55), (.50, .68), (.47, .90), (.30, 1.0), (0, .97), (-.30, 1.0), (-.47, .90), (-.50, .68), (-.42, .55)]; return [(x * b * k, (y - .5) * h * k + .5 * h) for x, y in rund(Q, 2)]
def scheibe(f0="#b8702c", d=.024, F=("#eec07a", "#e8b060", "#d8953f", "#c47d30", "#a9621f")):
    loft([[(x, y, z) for x, y in brotform(.150, .155)] for z in (-d / 2, d / 2)], f0, m="stoff", winkel=50); P = brotform(.150, .155, .90); n = len(P)
    for e in (-1, 1): flaeche(lambda u, v: (P[(int(round(u * n)) * e) % n][0] * v, .0775 + (P[(int(round(u * n)) * e) % n][1] - .0775) * v, e * (d / 2 + .0015)), n, 4, lambda u, v: F[min(4, int(v * 4.9))], "stoff", (.15, .15))
def brotlaib(p):
    HF = ("#fbe9c4", "#fbe9c4", "#f7deb0", "#f3d49c", "#e2b06a")
    with mit(p, (0, 1.2, 0)):
        loft([[(a * k, b * k, c) for a, b in brotform(.15, .155)] for c, k in ((-.16, .86), (-.15, .97), (-.10, 1), (.06, 1), (.07, .99))], "#b8702c", m="stoff", winkel=50)
        for i in range(3):
            with mit((0, 0, .09 + i * .035), (.10 + i * .12, 0, 0)): scheibe("#c98a45", .018, HF)
def toaster(p):  # węzły: toaster, w nim hebel (dźwignia, jedzie w y od 0 do −0,06), toast, toast2; kawałki kr00–kr20 czekają schowane w środku
    x, y, z = p; S = M.se(.185, .115, 5, 44); L = lambda H, f, m: loft([[(a * k, h, b * k) for a, b in S] for h, k in H], f, m=m, winkel=40)
    with knoten("toaster", p), mit(p):
        L(((.018, .95), (.03, 1.0), (.17, 1.0), (.200, .975), (.215, .92)), "#e4202e", "lack"); L(((0, .97), (.018, .99), (.030, 1.015), (.044, 1.012)), "#e8edf2", "chrom"); L(((.2145, .925), (.2185, .90), (.2195, .86)), "#e8edf2", "chrom")
        [box(.255, .012, .036, "#0b0c10", (0, .2155, q), m="plastik", rad=.004) for q in (-.040, .040)]; [box(.262, .006, .003, "#ffffff", (0, .2215, q + e * .021), m="chrom", rad=.001, seg=1) for q in (-.040, .040) for e in (-1, 1)]; [box(.24, .004, .003, "#ff7a2a", (0, .219, q + e * .012), m="leucht:4", rad=0) for q in (-.040, .040) for e in (-1, 1)]
        box(.012, .10, .014, "#0b0c10", (.184, .125, .02), m="plastik", rad=.003); zyl(.020, .016, "#e8edf2", (.192, .060, .055), (0, 0, PI / 2), m="chrom", n=20); tafel("Feuerfrei!", .23, .075, (0, .118, .1168), bg="#e4202e", fg="#fff6e2", font=GY.RUND); [zyl(.014, .02, "#15171c", (e * .13, -.002, g * .07), m="gummi", n=12) for e in (-1, 1) for g in (-1, 1)]
    with knoten("hebel", (x + .190, y + .160, z + .02), "toaster"): box(.034, .020, .060, "#20242e", (x + .202, y + .160, z + .02), m="plastik", rad=.008); box(.006, .008, .050, "#e8edf2", (x + .220, y + .160, z + .02), m="chrom", rad=.002)
    with knoten("toast", (x, y + .13, z + .040), "toaster"), mit((x, y + .13, z + .040)): scheibe()
    with knoten("toast2", (x, y + .11, z - .040), "toaster"), mit((x, y + .11, z - .040)): scheibe()
    R = random.Random(12)
    for i in range(21):  # rozprysk tostu
        q = (x - .11 + (i % 7) * .036, y + .065 + (i // 7) * .036, z + R.uniform(-.05, .05)); g = .010 + .012 * R.random()
        with knoten(f"kr{i:02d}", q): ball(g, ("#e8b060", "#c47d30", "#a9621f", "#f3d08a")[i % 4], q, (i, i * 2, i * 3), m="stoff", s=(1.3, .55, .95), sub=2, rau=.35, seed=i)

# ───────── 48. kamper ─────────
def camper14():
    Z = -1.35; BX = 1.62; hz = "#d79a58"
    P = [(-BX, 0), (-BX, 1.55)] + [(-BX + .55 - .55 * cos(a), 1.55 + .78 * sin(a)) for a in [PI / 2 * i / 8 for i in range(1, 9)]]; P = P + [(-x, y) for x, y in P[::-1]]; LL = [0]; [LL.append(LL[-1] + math.dist(a, b)) for a, b in zip(P, P[1:])]
    profil = lambda t: (float(np.interp(t * LL[-1], LL, [p[0] for p in P])), float(np.interp(t * LL[-1], LL, [p[1] for p in P])))  # ściany i zaokrąglony sufit
    flaeche(lambda u, v: (*profil(1 - u), 2.6 - (2.6 - Z) * v), 60, 14, "#fff3d8", "putz", (7, 4)); [rohr([(*profil(i / 40), z) for i in range(41)], .035, hz, m="lackholz", k=8) for z in (Z + .04, -.25, .85, 1.95)]
    boden(3.3, 4.2, "#a9703c", "holz", (0, .0, .6)); flaeche(lambda u, v: (lambda p: (p[0], p[1] * v, Z))(profil(u)), 50, 8, "#ffe9bf", "holz", (4, 2.5)); [box(.012, 2.3, .012, "#c98a45", (-1.5 + i * .15, 1.15, Z + .004), m="lackholz", rad=.003, seg=1) for i in range(21)]
    def fenster(p, r, w, h):
        with mit(p, r): aufkleber("wald", w, h, (0, 0, .012), st=1.15); S = [(x, y, .02) for x, y in M.se(w / 2 + .02, h / 2 + .02, 7, 40)]; rohr(S, .042, "#fffaf0", m="lack", k=10, zu=True); rohr([(x * .955, y * .94, .025) for x, y, _ in S], .012, "#d9b06a", m="gold", k=6, zu=True); box(.022, h, .02, "#fffaf0", (0, 0, .022), m="lack", rad=.006); box(w * 1.2, .018, .018, GOLD, (0, h / 2 + .10, .07), m="gold", rad=.006); [ball(.022, GOLD, (e * w * .61, h / 2 + .10, .07), m="gold", sub=2) for e in (-1, 1)]; [flaeche(lambda u, v: (e * (w * .60 - (.05 + .20 * w * (.55 + .7 * abs(v - .38) ** .7)) * u), -h / 2 - .10 + (h + .19) * v, .070 + .018 * sin(u * 22)), 24, 10, lambda u, v: ("#e4574a", "#fff0d2")[int(u * 6) % 2], "stoff", (.4, h)) for e in (-1, 1)]
    fenster((0, 1.66, Z), (0, 0, 0), .84, .56); fenster((-BX + .01, 1.20, .35), (0, PI / 2, 0), .95, .55); fenster((BX - .01, 1.20, .35), (0, -PI / 2, 0), .95, .55)
    tafel("Miese Zeiten", .52, .13, (0, 2.165, Z + .05), bg="#6b3a1e", fg="#ffe2a8", font=GY.RUND, dick=.03)
    for e in (-1, 1):  # turkusowe szafki pod sufitem, po bokach lodówka z puszkami i komoda
        with mit((e * .84, 0, Z + .24)):
            box(.62, .40, .42, "#19a99f", (0, 2.03, 0), m="lack", rad=.05, seg=4); [box(.27, .32, .02, "#2cc0b4", (g * .148, 2.03, .212), m="lack", rad=.03) for g in (-1, 1)]; [ball(.017, GOLD, (g * .04, 1.95, .232), m="gold", sub=2) for g in (-1, 1)]; gon_("creme", .23, (-.148, 2.06, .224)); marke_("creme", .15, (.148, 2.05, .224))
            box(.60, .03, .34, hz, (0, 1.60, -.03), m="lackholz", rad=.01); box(.60, .05, .015, hz, (0, 1.63, .13), m="lackholz", rad=.006); box(.66, .04, .52, "#f7e6c4", (0, 1.13 if e < 0 else .92, .01), m="lackholz", rad=.015)
            if e < 0: kuehlschrank((0, 0, .02), .62, 1.11, .44, 5, 4, 0, "#c01f2a", "kuehltuer", .14); [dose(i + 1, (-.21 + i * .105, 1.615, .02), .19, .3 * i, 18) for i in range(5)]; quark((-.18, 1.15, .08), 1.15, .2); nusscreme((.0, 1.15, .06), 1.1, 0); controller((.19, 1.17, .10), 1.05, (.3, -.3, 0))
            else:
                box(.62, .90, .46, "#19a99f", (0, .45, 0), m="lack", rad=.02); [box(.27, .36, .02, "#2cc0b4", (g * .148, .60, .235), m="lack", rad=.02) for g in (-1, 1)]; kappe((-.14, 1.618, -.02), 1.35, -.25); kopfhoerer((.15, 1.63, .0), 1.1, (0, -.4, 0)); box(.13, .035, .19, "#fbfbfd", (.17, .957, .06), (0, .2, 0), m="papier", rad=.006); dreh([(0, 0), (.032, 0), (.040, .13), (.036, .13), (.030, .012), (0, .012)], "#ffe27a", (.17, .976, .06), m="keramik", n=24); ball(.036, "#fff6d2", (.17, 1.10, .06), m="keramik", s=(1, .4, 1), sub=2); rohr([(.17, 1.09, .06), (.20, 1.20, .06)], .005, "#e4202e", m="plastik", k=6)  # bananowy szejk na kartonie telefonu
                with mit((-.13, .94, .02)): rohr([(0, .0, 0), (0, .20, 0)], .012, GOLD, m="gold", k=8); zyl(.07, .025, GOLD, (0, .01, 0), m="gold"); dreh([(.13, 0), (.085, .17), (.08, .17), (.122, 0)], "#ffdf9a", (0, .19, 0), m="leucht:2.4", n=30)
        ball(.10, "#fff0c4", (e * .55, 2.02, Z + .75), m="leucht:3.5", sub=3); torus(.103, .012, GOLD, (e * .55, 2.02, Z + .75), (PI / 2, 0, 0), m="gold", n=30, k=8); rohr([(e * .55, 2.12, Z + .75), (e * .55, 2.33, Z + .75)], .008, GOLD, m="gold", k=6)
    with knoten("girlande", (0, 2.31, Z + .20)): kette((-1.45, 2.26, Z + .20), (0, 2.31, Z + .20), 9, .10, .024, st=6); kette((0, 2.31, Z + .20), (1.45, 2.26, Z + .20), 9, .10, .024, st=6)
    # łóżko: materac pod Montem, poduszki za plecami
    box(2.0, .30, 2.40, "#b87a40", (0, .15, .30), m="lackholz", rad=.03); box(1.94, .24, 2.36, "#fbf4e4", (0, .42, .30), m="stoff", rad=.09, seg=5); box(1.40, .56, .07, "#d89a52", (0, .66, Z + .50), m="lackholz", rad=.03); [box(.05, .40, .02, "#a86c34", (-.6 + i * .17, .68, Z + .545), m="lackholz", rad=.01) for i in range(8)]
    for x, z, w, f, k, r, mk in ((-.46, -.66, .62, "#fffaf0", .30, .10, None), (.46, -.66, .62, "#fffaf0", .30, -.10, None), (-.58, -.46, .44, "#17181d", .42, .25, "weiss"), (.58, -.46, .44, "#ffc93c", .42, -.25, "rot")): kissen(x, .78 if w > .5 else .72, z, w, f, k, r, mk)
    fl = lambda x, z: math.exp(-((x / .50) ** 4)) * math.exp(-(max(0, z - .1) / 1.35) ** 4)
    def hd(u, v):  # koc: wybrzuszenie nad ciałem, fałdy, zwisa po bokach
        x = (u - .5) * 2.5; z = .30 + 1.24 * v - .52 * (1 - v) ** 2 * min(1, max(0, (abs(x) - .36) / .5)); r = max(0, abs(x) - .98); y = .60 + .18 * fl(x, z) * (1 - .35 * v) + .018 * sin(x * 9 + z * 5) + .014 * sin(z * 13 - x * 4) - .05 * v; xs = math.copysign(min(abs(x), .98 + r * .15), x); e = max(0, v - .90) * 10; return (xs, y - r * 1.9 - .45 * e * e, z - e * .06)
    with knoten("decke", (0, .62, 1.0)):
        rep(flaeche(lambda u, v: hd(1 - u, v), 64, 44, "#ffffff", "bild:plaid", None, 80), 3.4, 1.9); flaeche(lambda u, v: (lambda p: (p[0], p[1] - .02 + .050 * cos(v * PI * 1.2 - .5), p[2] + .10 - .13 * sin(v * PI * .9 + .1)))(hd(u, 0)), 64, 7, "#fff3dc", "stoff", (2.5, .3), 80); rohr([(lambda p: (p[0], p[1] + .014, p[2] + .012))(hd(i / 64, .0)) for i in range(65)], .030, "#fff3dc", m="stoff", k=10)

# ───────── 49–51, 58. taras o zachodzie ─────────
def terrasse14():
    boden(9, 7.4, "#efe0c4", "platten", (0, 0, 1.0)); himmelwand("abend", 58, 4.2, 46, .70, 3)
    with knoten("meer", (0, -1.6, 0)): rep(flaeche(lambda u, v: ((u - .5) * 130, -1.6, -2.6 - 56 * v), 10, 10, "#ffffff", "bild:abendmeer"), 30, 9)
    ZG = -2.35; box(8.6, .11, .30, "#fffaf0", (0, 1.02, ZG), m="stein", rad=.03); box(8.6, .14, .32, "#fbf4e4", (0, .07, ZG), m="stein", rad=.03)
    for i in range(31): dreh([(0, 0), (.062, 0), (.062, .06), (.038, .09), (.066, .24), (.075, .34), (.058, .46), (.030, .62), (.032, .70), (.055, .74), (.055, .83), (0, .83)], "#fffaf0", (-3.9 + i * .26, .14, ZG), m="stein", n=16)
    for e in (-1, 1): box(.24, 1.16, .34, "#fffaf0", (e * 1.86, .58, ZG), m="stein", rad=.03); box(.30, .07, .40, "#fbf4e4", (e * 1.86, 1.18, ZG), m="stein", rad=.02)
    hz = "#7a4424"  # pergola
    for e in (-1, 1): [box(.17, 3.2, .17, hz, (e * 1.92, 1.6, z), m="holz", rad=.02) for z in (-2.0, 1.6)]; box(.15, .20, 4.6, "#84492a", (e * 1.92, 3.28, -.2), m="holz", rad=.02)
    box(4.6, .20, .15, "#84492a", (0, 3.20, -2.05), m="holz", rad=.02); [box(.10, .15, 4.8, ("#8d5130", "#7a4424")[i % 2], (-2.0 + i * .40, 3.44, -.2), m="holz", rad=.015) for i in range(11)]; [box(4.7, .05, .06, "#6b3a1e", (0, 3.54, -2.3 + i * .5), m="holz", rad=.01) for i in range(10)]
    with knoten("girlande", (0, 3.12, -1.92)): kette((-1.85, 3.12, -1.92), (0, 3.10, -1.92), 8, .20, .042, st=5); kette((0, 3.10, -1.92), (1.85, 3.12, -1.92), 8, .20, .042, st=5)
    with knoten("girlande2", (0, 3.14, -.9)): kette((-1.85, 3.14, -.9), (1.85, 3.14, -.9), 13, .26, .038, st=5)
    for e in (-1, 1):  # białe zasłony, związane
        def x_(u, v, e=e): y = 3.12 * v; k = min(1, abs(y - 1.25) / (1.25 if y < 1.25 else 1.87)); k = k * k * (3 - 2 * k); inn = 1.62 - (.20 if y < 1.25 else .56) * k; aus = 1.86 + .12 * k; return e * (inn + (aus - inn) * u - .46)
        with knoten(("vorhang_l", "vorhang_r")[e > 0], (e * 1.40, 3.13, -1.70)): vorhang(x_ if e > 0 else (lambda u, v: x_(1 - u, v)), .03, 3.14, -1.70, 9, .055, "#fff6e6", "stoff", 36); torus(.125, .022, GOLD, (e * 1.28, 1.25, -1.70), (PI / 2, 0, 0), m="gold", n=26, k=8); ball(.035, GOLD, (e * 1.16, 1.22, -1.60), m="gold", sub=2)
    rohr([(-1.9, 3.13, -1.70), (1.9, 3.13, -1.70)], .016, GOLD, m="gold", k=8)
    with knoten("sofa", (0, 0, -.80)), mit((0, 0, -.80)):  # czerwona kanapa: siedzisko na 0,45; przód na z = −0,38
        L, D, Hh = "#d8141f", "#b80f1a", "#e81f2b"; box(2.5, .24, .84, D, (0, .20, 0), m="leder", rad=.05, seg=4); box(2.5, .74, .24, L, (0, .60, -.36), (-.07, 0, 0), m="leder", rad=.10, seg=6); [box(.70, .16, .66, Hh, (-.72 + i * .72, .37, .08), m="leder", rad=.065, seg=5) for i in range(3)]; [box(.70, .46, .17, Hh, (-.72 + i * .72, .67, -.235), (-.16, 0, 0), m="leder", rad=.075, seg=5) for i in range(3)]; [box(.22, .52, .88, L, (e * 1.20, .36, .0), m="leder", rad=.095, seg=6) for e in (-1, 1)]; [zyl(.03, .09, GOLD, (e * 1.1, .045, g * .34), m="gold", n=16) for e in (-1, 1) for g in (-1, 1)]
        kissen(-.72, .68, -.02, .46, "#17181d", .35, .25, "weiss"); kissen(.74, .68, -.02, .46, "#ffc26a", .35, -.25, "rot")
    with knoten("tisch", (.84, 0, .10)), mit((.84, 0, .10)): zyl(.34, .045, "#8a5530", (0, .515, 0), m="lackholz", n=56, fase=.015); torus(.338, .012, GOLD, (0, .505, 0), (PI / 2, 0, 0), m="gold", n=56, k=8); dreh([(0, 0), (.20, 0), (.205, .02), (.09, .30), (.055, .48), (.10, .495), (0, .495)], GOLD, m="gold", n=44)
    with knoten("dose", (.72, .5375, .18)): dose("raspberry", (.72, .5375, .18), .27, .15, 36)  # puszka na stoliku
    dose("tropical", (.87, .5375, .02), .27, -.2, 30); kappe((1.00, .5375, .16), 1.05, -.45); eiskiste((-.92, 0, .06), .25, .85)
    tafel("Meerblick:|Jo. Geht.", .56, .30, (-.72, 1.26, ZG + .16), (-.08, .12, 0), bg="#fff3d8", fg="#1b5f9e", font=GY.RUND, dick=.03, rahmen="#c98f56")
    with knoten("fahne", (.62, 1.08, ZG)): rohr([(.62, 1.08, ZG), (.62, 2.45, ZG)], .014, GOLD, m="gold", k=8); ball(.03, GOLD, (.62, 2.47, ZG), m="gold", sub=2); fw = lambda u, v, z=0: (.64 + .56 * u, 1.92 + .48 * v - .03 * u, ZG + .035 * sin(u * 7) + z); flaeche(fw, 16, 4, "#17181d", "stoff", (.6, .5)); flaeche(lambda u, v: fw(.20 + .60 * u, .08 + .84 * v, .006), 14, 4, "#ffffff", "bild:marke_weiss")
    topf(-1.45, -.55, 1.25, 0, "#d9673c", 1); topf(1.62, -1.35, 1.05, 0, "#1f8f86"); topf(-1.62, -1.75, 1.0, 0, "#e9ab32", 1)
    for x, z, s, h, f in ((-30, -48, 14, 5.5, "#4a5f8a"), (28, -48, 17, 7, "#54678f"), (12, -53, 8, 3, "#6a7296")): flaeche(lambda u, v: (x + (u - .5) * 2 * s, -1.6 + h * v * sin(PI * u) ** 1.4 * (.75 + .25 * abs(sin(u * 17 + x))), z), 40, 2, f, "stein", (s, h))
SZENEN = {n: globals()[n] for n in "buehne14 laden14 buero14 garage14 daszek14 kueche14 camper14 terrasse14".split()}

# ───────── składanie, cień kontaktowy, eksport ─────────
def leeren():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    M.TEILE.clear(); WZ.clear(); WZ["raum"] = (Vector((0, 0, 0)), None)
LICHT = ("leucht", "glas", "strahl", "bild"); WEIT = 14; DOCH = ("bild:plaid", "bild:pool", "bild:dose_")  # LICHT bez cienia, DOCH mimo to z cieniem
def klein(p):  # normalne jako int8 (KHR_mesh_quantization, three czyta sam): 8 bajtów mniej na wierzchołek
    import json, struct
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); D = b[28 + n:]; BV = j["bufferViews"]; T = [D[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in BV]
    for i in {q["attributes"]["NORMAL"] for m in j["meshes"] for q in m["primitives"]}:
        a = j["accessors"][i]; k = a["bufferView"]; v = np.frombuffer(T[k], "<f4", a["count"] * 3, a.get("byteOffset", 0)).reshape(-1, 3); o = np.zeros((len(v), 4), np.int8); o[:, :3] = np.round(np.clip(v, -1, 1) * 127); T[k] = o.tobytes(); a.update(componentType=5120, normalized=True, byteOffset=0); a.pop("min", 0); a.pop("max", 0); BV[k]["byteStride"] = 4
    o = b""
    for v, t in zip(BV, T): v["byteOffset"] = len(o); v["byteLength"] = len(t); o += t + b"\0" * (-len(t) % 4)
    j["buffers"] = [{"byteLength": len(o)}]
    for k in ("extensionsUsed", "extensionsRequired"): j[k] = sorted(set(j.get(k, [])) | {"KHR_mesh_quantization"})
    h = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode(); h += b" " * (-len(h) % 4); open(p, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(h) + len(o)) + struct.pack("<I4s", len(h), b"JSON") + h + struct.pack("<I4s", len(o), b"BIN\0") + o)
def baue(name):
    leeren(); t0 = time.time(); SZENEN[name](); G = {}
    for o in M.TEILE: o.data.materials.clear(); o.data.materials.append(material(o["mat"])); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons)); G.setdefault(o["kn"], []).append(o)
    obs = {}
    for k, T in G.items():
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in T]; bpy.context.view_layer.objects.active = T[0]; bpy.ops.object.join() if len(T) > 1 else None; o = bpy.context.view_layer.objects.active; o.name = o.data.name = k; obs[k] = o
    print("WEZLY", name, {k: len(o.data.vertices) for k, o in obs.items() if not k.startswith("kr")}, f"{time.time() - t0:.0f} s", flush=True); V, F = [], []
    for k, o in obs.items():
        if name == "garage14" and k.startswith("tor") or k.startswith("kr") and k[2:].isdigit(): continue
        hell = [m.name.split(":")[0] in LICHT and not m.name.startswith("bild:dose_") for m in o.data.materials]; b = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons if not hell[p.material_index]]
    B = BVHTree.FromPolygons(V, F); N, D = 22, .85; RI = []
    for i in range(N): z = 1 - (i + .5) / N; q = math.sqrt(1 - z * z); a = i * 2.39996; RI.append(Vector((q * cos(a), q * sin(a), z)))
    for k, o in obs.items():
        me = o.data; me.color_attributes.active_color = me.color_attributes["Col"]; me.color_attributes.render_color_index = 0
        if k.startswith("kr") and k[2:].isdigit(): continue  # kawałki tostu: schowane, a mają być jasne w locie
        hell = [m.name.split(":")[0] in LICHT and not m.name.startswith(DOCH) for m in me.materials]; aus = np.zeros(len(me.vertices), bool)
        for p in me.polygons:
            if hell[p.material_index]: aus[list(p.vertices)] = True
        at = me.color_attributes["Col"].data
        for v in me.vertices:
            if aus[v.index] or v.co.length > WEIT: continue
            n = v.normal
            if n.length < .5: continue
            w = n.to_track_quat("Z", "Y"); p = v.co + n * .006; s = 0
            for r in RI:
                h = B.ray_cast(p, w @ r, D)
                if h[0] is not None: s += 1 - h[3] / D
            a = max(.34, 1 - 1.0 * s / N) ** 1.05; c = at[v.index].color; at[v.index].color = (c[0] * a, c[1] * a * (.985 + .015 * a), c[2] * a, 1)
    for k, o in obs.items():  # punkt obrotu i rodzic
        p, el = WZ[k]; q = C3.to_3x3() @ p; e = (C3.to_3x3() @ WZ[el][0]) if el else Vector((0, 0, 0)); o.data.transform(Matrix.Translation(-q)); o.location = q - e
        if el: o.parent = obs[el]; o.matrix_parent_inverse = Matrix.Identity(4)
    p = os.path.join(OUT, name + ".glb"); bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", export_yup=True, export_materials="EXPORT", export_vertex_color="ACTIVE", export_animations=False, export_apply=False, export_cameras=False, export_lights=False)
    klein(p); kb = os.path.getsize(p) // 1024; print(f"MODELL {name}: {sum(len(o.data.polygons) for o in obs.values())} ścian, {kb} kB, węzły {sorted(obs)}, {time.time() - t0:.0f} s", flush=True)
    if kb > 40960: print(f"ZADUZO {name}: {kb} kB > 40 MB", flush=True)

# ───────── klatki próbne z gotowego GLB (Cycles) ─────────
ZU = {"weg": ("tor0", "tor1", "tor2", "tor3"), "tuer": .95}
G14_ENDE = {"bew": {**{f"tor{i}": (0, 2.25, 0) for i in range(4)}, **{f"auto{i}": (0, 0, .16 if i < 2 else -.45) for i in range(4)}}}
KAM = {  # k = [(kamera, cel, kąt pionowy, co jest inaczej)], key = położenie, moc, barwa
    "buehne14": dict(k=[((0, 1.30, 5.0), (0, 1.32, 0), 27, {}), ((0, 1.5, 7.0), (0, 1.80, 0), 34, {})], key=(-2.6, 3.8, 4.2, 190, "#ffedd2"), fill=70, rim=170, welt=("#c9d6ff", .75)),
    "laden14": dict(k=[((0, 1.35, 5.0), (0, 1.42, 0), 30, {}), ((0, 1.5, 6.6), (0, 1.75, 0), 32, {"weg": ("stufe1", "stufe2", "stufe3")})], key=(-2.4, 3.9, 3.8, 200, "#fff3e2"), fill=110, rim=90, welt=("#d8e2ff", .95)),
    "buero14": dict(k=[((0, 2.15, 4.9), (0, 1.25, 0), 32, {})], key=(-2.6, 3.9, 3.4, 200, "#ffeed6"), fill=95, rim=90, welt=("#eef4ff", .85)),
    "garage14": dict(k=[((0, 1.7, 14.0), (0, 2.6, 0), 41, G14_ENDE), ((-2.7, .67, 5.3), (-1.86, .8, -1), 42, G14_ENDE), ((2.41, .63, 5.0), (1.86, .7, -1), 42, G14_ENDE), ((-.17, 2.41, 7.1), (-1.86, 3.2, -1), 40, G14_ENDE), ((0, 1.45, 7.3), (0, 1.85, 0), 40, G14_ENDE), ((0, 1.7, 14.0), (0, 2.6, 0), 41, {"bew": {f"auto{i}": (0, 0, -2.2) for i in range(4)}})], key=(-4, 6, 6, 520, "#fff1dc"), fill=240, rim=0, welt=("#bcd6ff", .75)),
    "daszek14": dict(k=[((.2, 1.45, 5.4), (.15, 1.32, 0), 32, {}), ((6.5, 7.5, 9.5), (-1.6, .2, -3.6), 44, {})], sonne=(-.5, .85, .62, 3.6, "#fff2da"), fill=0, rim=0, welt=("#a9d2ff", .85)),
    "kueche14": dict(k=[((0, 1.42, 3.9), (0, 1.22, 0), 32, {}), ((.1, 1.25, 2.6), (.05, .86, .7), 32, {})], key=(-2.2, 3.1, 3.0, 170, "#fff0de"), fill=120, rim=90, welt=("#fbeef4", 1.0)),
    "camper14": dict(k=[((0, 1.45, 3.7), (0, 1.22, 0), 32, {})], key=(-1.0, 2.0, 2.5, 95, "#ffeccc"), fill=110, rim=50, welt=("#fff0dc", 1.1)),
    "terrasse14": dict(k=[((0, 1.45, 5.0), (0, 1.40, 0), 34, {})], key=(-2.4, 3.6, 4.2, 210, "#ffe9d0"), fill=100, rim=160, welt=("#ffd9b8", .65))}
def puppe():
    n0 = len(M.TEILE); g = "#8f939c"
    [rohr([(e * .15, .06, .02), (e * .14, .30, 0), (e * .12, .55, 0)], [.10, .105, .12], g, k=16) for e in (-1, 1)]; [ball(.11, g, (e * .16, .07, .06), s=(.95, .65, 1.5)) for e in (-1, 1)]; ball(.30, g, (0, .78, 0), s=(1.0, 1.05, .78), sub=4); [rohr([(e * .24, .98, 0), (e * .44, .80, .04), (e * .52, .62, .14)], [.10, .085, .07], g, k=16) for e in (-1, 1)]; [ball(.085, g, (e * .54, .57, .17)) for e in (-1, 1)]; ball(.33, g, (0, 1.44, .02), s=(.88, 1.08, .95), sub=4); return M.TEILE[n0:]
def probe(name):
    leeren(); S = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb")); K = KAM[name]
    for m in bpy.data.materials:  # kolor wierzchołków × tekstura, jak w three
        if not m.use_nodes: continue
        N, L = m.node_tree.nodes, m.node_tree.links; b = next((q for q in N if q.type == "BSDF_PRINCIPLED"), None)
        if not b or any(q.type in ("VERTEX_COLOR", "ATTRIBUTE") for q in N) or m.name.startswith("leucht"): continue
        a = N.new("ShaderNodeVertexColor"); s = b.inputs["Base Color"]; x = N.new("ShaderNodeVectorMath"); x.operation = "MULTIPLY"; L.new(a.outputs[0], x.inputs[0])
        if s.is_linked: L.new(s.links[0].from_socket, x.inputs[1])
        else: x.inputs[1].default_value = s.default_value[:3]
        L.new(x.outputs[0], s)
    P = puppe(); mt = bpy.data.materials.new("puppe"); mt.use_nodes = True; b = next(q for q in mt.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = lin("#8f939c"); b.inputs["Roughness"].default_value = .55; [o.data.materials.append(mt) for o in P]
    w = bpy.data.worlds.new("w"); w.use_nodes = True; q = w.node_tree.nodes["Background"]; q.inputs[0].default_value = lin(K["welt"][0]); q.inputs[1].default_value = K["welt"][1]; S.world = w; v3 = lambda p: C3.to_3x3() @ Vector(p)
    def licht(p, ziel, gr, watt, f): l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.size = gr; l.data.energy = watt; l.data.color = lin(f)[:3]; l.location = v3(p); l.rotation_euler = (v3(ziel) - v3(p)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(l); l.visible_camera = False
    if "key" in K: x, y, z, e, f = K["key"]; licht((x, y, z), (0, 1.1, -.4), 1.6, e, f)
    if "sonne" in K: x, y, z, e, f = K["sonne"]; l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = e; l.data.angle = .05; l.data.color = lin(f)[:3]; l.rotation_euler = (-v3((x, y, z))).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(l)
    if K["fill"]: licht((2.6, 1.8, 4.6), (0, 1.0, -1), 3.4, K["fill"], "#eaf0ff")
    if K["rim"]: [licht((e * 1.5, 2.9, -1.0), (0, 1.1, 0), .9, K["rim"] / 2, "#ffd6a0") for e in (-1, 1)]
    S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.engine = "CYCLES"; S.cycles.samples = 40; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 16; S.render.resolution_x, S.render.resolution_y = 540, 960; S.render.image_settings.file_format = "PNG"
    for i, (p, z, win, an) in enumerate(K["k"]):
        for o in S.objects: o.hide_render = o.name in an.get("weg", ())
        for o in S.objects:
            o["l0"] = list(o.get("l0", o.location)); o.location = Vector(o["l0"]) + v3(an.get("bew", {}).get(o.name, (0, 0, 0)))
        for o in S.objects:
            if "_tuer" in o.name: o.rotation_mode = "XYZ"; o.rotation_euler = (an.get("tuer", 0), 0, 0)
        c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); c.data.sensor_fit = "VERTICAL"; c.data.angle_y = math.radians(win); S.collection.objects.link(c); c.location = v3(p); c.rotation_euler = (v3(z) - v3(p)).to_track_quat("-Z", "Y").to_euler(); S.camera = c; S.render.filepath = os.path.join(TD, f"{name}_{i}.png"); t = time.time(); bpy.ops.render.render(write_still=True); print("BILD", name, i, f"{time.time() - t:.0f} s", flush=True)
if __name__ == "__main__":
    ARG = " ".join(sys.argv[sys.argv.index("--") + 1:]).split() if "--" in sys.argv else []
    for n in [q for q in SZENEN if q in ARG] or SZENEN:
        try:
            baue(n)
            if "bild" in ARG: probe(n)
        except Exception as e: import traceback; print("Error", n, repr(e)); traceback.print_exc(file=sys.stdout); sys.stdout.flush()
