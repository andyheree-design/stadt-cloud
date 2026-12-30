# E14 finał: noc przed willą streamera, na pierwszym planie mały camper właściciela → public/stadt/w14/villa14.glb
# blender -b -P tools/blender/villa14.py -- "villa14 [bild]"   (tylko w chmurze: tools/job/villa14.sh)
# Kamera w silniku: (0, 1.5, 6) → cel (0, 2.1, 0), kąt pionowy 52. Podłogi willi y = 0,1 i 3,2; góra materaca y = 0,75.
import os, sys, math, random, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kulisse_b as B
from kulisse_b_teile import *

GLUT = lambda f, st=.5: f"glut:{st}:{f}"
MOND = (-4.3, 20.6, -31.0); SR = 46.0

def b_nacht():  # niebo: gradient, poświata księżyca, gwiazdy
    W, H = 2048, 1024
    a = verlauf(W, H, [(0, "#040718"), (.45, "#0a1236"), (.75, "#1a2a66"), (.93, "#3a3f86"), (1, "#57488a")])
    az = math.atan2(MOND[0], -MOND[2]); el = math.atan2(MOND[1] + 1, math.hypot(MOND[0], MOND[2]))
    mx, my = (az / (2 * PI) + .5) * W, (1 - el / (PI / 2)) * H
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot((xx - mx) * math.cos(el), yy - my)
    a = a + np.exp(-(d / 60) ** 2)[..., None] * np.array([70, 80, 120]) + (rausch(1024, 1.7, seed=71)[:, np.arange(W) % 1024] - .5)[..., None] * np.array([10, 12, 26])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im, "RGBA"); R = random.Random(14)
    for i in range(1500):
        x, y = R.random() * W, R.random() ** 1.1 * H * .93; r = R.choice([.6, .8, 1.0, 1.0, 1.4]) if i % 40 else 2.4
        c = R.choice([(255, 255, 255), (200, 220, 255), (255, 236, 200)]); dr.ellipse([x - r, y - r, x + r, y + r], fill=c + (R.randint(130, 255),))
        if r > 2: dr.line([x - 7, y, x + 7, y], fill=c + (130,)); dr.line([x, y - 7, x, y + 7], fill=c + (130,))
    return im
def b_salon():  # tylna ściana salonu: ciepłe światło, regały, obrazy, lamele
    W, H = 1536, 720
    a = verlauf(W, H, [(0, "#ffe9bd"), (.5, "#ffcf86"), (1, "#d98a48")]); yy, xx = np.mgrid[0:H, 0:W]
    for cx in (.2, .5, .8): a = a + (np.exp(-(((xx - cx * W) / 190) ** 2 + ((yy - 90) / 260) ** 2)))[..., None] * np.array([50, 40, 20])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); R = random.Random(9)
    for x in range(40, 380, 26): d.rectangle([x, 0, x + 12, H], fill=(178, 104, 52))
    for x in range(1180, 1500, 26): d.rectangle([x, 0, x + 12, H], fill=(178, 104, 52))
    for y in (250, 380, 510):
        for x0 in (70, 1210):
            d.rectangle([x0, y, x0 + 260, y + 12], fill=(92, 52, 30)); x = x0 + 10
            while x < x0 + 240: w = R.randint(12, 34); h = R.randint(35, 95); d.rounded_rectangle([x, y - h, x + w, y], 4, fill=hx(R.choice(["#c8434b", "#2f6ad0", "#f0b020", "#fff2d8", "#3a9a60", "#7a3fb0"]))); x += w + R.randint(3, 18)
    for x, w, c, e in ((450, 260, "#35357a", "#ff8a5c"), (820, 200, "#1f7f86", "#ffd35a")):
        d.rectangle([x - 12, 130, x + w + 12, 420], fill=(96, 56, 32)); d.rectangle([x, 142, x + w, 408], fill=hx(c)); d.ellipse([x + w * .25, 180, x + w * .75, 180 + w * .5], fill=hx(e)); d.polygon([(x, 408), (x + w * .4, 290), (x + w, 408)], fill=(30, 30, 66))
    d.rectangle([0, H - 40, W, H], fill=(120, 70, 40)); return im
BILDER["nacht"] = b_nacht; BILDER["salon"] = b_salon

def niebo():
    flaeche(lambda u, v: (lambda az, el: (SR * math.cos(el) * sin(az), SR * sin(el) - 1, -SR * math.cos(el) * cos(az)))(-PI + 2 * PI * u, v * PI / 2), 72, 20, "#ffffff", "bild:nacht:1.0")
    ball(1.05, "#fff1c8", MOND, m="leucht:1.6", sub=4)
    mx, my, mz = MOND
    for dx, dy, r in ((-.35, .25, .24), (.28, -.18, .30), (.10, .48, .14), (-.20, -.45, .17), (.52, .30, .11)):
        q = math.sqrt(max(0, 1.05 ** 2 - dx * dx - dy * dy)); ball(r, "#e3cc98", (mx + dx, my + dy, mz + q - .02), m="leucht:1.15", s=(1, 1, .18), sub=3)

def grund():
    R = random.Random(31)
    boden(96, 96, "#1d3a34", "gras", (0, -.045, 0), 4)
    boden(9.0, 10.2, "#575a70", "stein", (0, -.022, -.1), .4)
    for j in range(23):  # kostka brukowa
        for i in range(22):
            x = -3.0 + i * .285 + (j % 2) * .14; z = -1.6 + j * .215
            box(.262, .03, .195, R.choice(["#777b90", "#686c82", "#868899", "#726d80"]), (x, -.018 + R.uniform(-.003, .003), z), m="stein", rad=.012, seg=1)
    for e in (-1, 1):  # żywopłot
        for i in range(34):
            z = 2.6 - i * .33
            box(.38, .55, .36, "#1c5034", (e * 4.15, .27, z), m="gras", rad=.12, seg=2)
            for k in range(3): ball(.17 + .05 * R.random(), R.choice(["#236b40", "#2d7d46", "#1d5a38"]), (e * 4.15 + R.uniform(-.1, .1), .55 + R.uniform(-.03, .06), z + R.uniform(-.14, .14)), m="gras", sub=2, rau=.25, seed=i * 3 + k)
    for e in (-1, 1):  # lampki w bruku
        for z in (1.7, .2, -1.4, -3.0):
            zyl(.035, .22, "#1b1d26", (e * 1.85, .11, z), m="metall", n=12); zyl(.05, .05, "#ffd898", (e * 1.85, .245, z), m="leucht:4", n=12)

def basen():
    x0, x1, z0, z1 = 1.75, 3.85, -4.35, -2.0; cx, cz, w, d = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    for a, b, p in ((w + .36, .18, (cx, .07, z0)), (w + .36, .18, (cx, .07, z1))): box(a, .14, b, "#e8e2d8", p, m="stein", rad=.03)
    for p in ((x0, .07, cz), (x1, .07, cz)): box(.18, .14, d - .16, "#e8e2d8", p, m="stein", rad=.03)
    with knoten("wasser", (cx, .08, cz)): boden(w - .16, d - .16, "#ffffff", "bild:pool:1.3", (cx, .08, cz), .3)
    for z in (z0 + .11, z1 - .11): box(w - .3, .012, .012, "#8ff0ff", (cx, .10, z), m="leucht:5", rad=.003)
    for g in (-.14, .14): rohr([(x0 + .2 + 0, .0, z1 - .5 + g), (x0 + .2, .52, z1 - .5 + g), (x0 - .02, .56, z1 - .5 + g), (x0 - .1, .14, z1 - .5 + g)], .018, "#dfe6ee", m="chrom", k=8)
    torus(.19, .065, "#ff5aa0", (cx + .2, .14, cz - .2), (PI / 2, 0, 0), m="plastik", n=32, k=10)

def lautsprecher(x, y, z, f):
    box(.34, .66, .30, "#14161d", (x, y + .33, z), m="lack", rad=.035)
    for q, yy in ((.11, .22), (.058, .50)):
        torus(q, .012, f, (x, y + yy, z + .155), m="leucht:3", n=32, k=6); zyl(q * .86, .016, "#262a35", (x, y + yy, z + .150), (PI / 2, 0, 0), m="gummi", n=28); ball(q * .3, "#8b919f", (x, y + yy, z + .158), m="chrom", s=(1, 1, .5), sub=2)

def lampe(i, p, f):
    x, y, z = p
    with knoten(f"licht{i}", p):
        rohr([(x, y + .2, z), (x, y + .06, z)], .012, "#2a2d38", m="metall", k=6)
        with mit(p, (.45, 0, 0)):
            dreh([(0, .08), (.07, .075), (.085, .03), (.11, -.09), (.095, -.095), (0, -.095)], "#1a1c24", m="lack", n=24)
            zyl(.088, .012, f, (0, -.097, 0), m="leucht:6", n=24); torus(.104, .009, f, (0, -.088, 0), (PI / 2, 0, 0), m="leucht:4", n=30, k=6)

def villa():
    R = random.Random(52); W = "#eef0f6"; WG = GLUT("#4a5478", .55)
    # parter: płyta, podłoga, ściany
    box(6.7, .10, 3.7, "#d8d4cc", (0, .046, -6.95), m="stein", rad=.02)
    boden(6.2, 3.4, "#c48a52", GLUT("#8a5428", .35), (0, .1, -6.9), .5)
    for i in range(22): box(.006, .003, 3.4, "#7a4a24", (-3.0 + i * .285, .1015, -6.9), m="holz", rad=0)
    aufkleber("salon", 6.3, 2.9, (0, 1.55, -8.62), st=1.05, nu=12)
    for e in (-1, 1):
        box(.20, 3.0, 3.55, W, (e * 3.22, 1.5, -6.9), m=WG, rad=.03)
        wand(3.3, 2.85, "#e8a866", (e * 3.11, 1.52, -6.9), (0, -e * PI / 2, 0), GLUT("#b9743c", .55), .4)
    wand(6.2, 3.4, "#f6dcb4", (0, 2.99, -6.9), (PI / 2, 0, 0), GLUT("#c8945c", .5), .5)
    for z in (-5.7, -6.9, -8.1): box(5.6, .02, .05, "#fff0cc", (0, 2.97, z), m="leucht:3.5", rad=.006)
    # piętro: płyta tarasu z drewnianym czołem
    box(6.8, .22, 3.9, W, (0, 3.08, -6.6), m=WG, rad=.045); box(6.82, .016, .02, "#cfe0ff", (0, 3.195, -4.65), m="leucht:2.2", rad=.004)
    box(6.86, .07, .06, "#a8662f", (0, 3.03, -4.64), m="lackholz", rad=.015); box(6.6, .018, .02, "#ffd08a", (0, 2.955, -4.68), m="leucht:4", rad=.004)
    boden(6.2, 3.1, "#b97e48", GLUT("#6e421f", .3), (0, 3.2, -6.55), .5)
    for i in range(14): box(6.2, .003, .006, "#70421f", (0, 3.2015, -5.05 - i * .22), m="holz", rad=0)
    # piętro: tylna ściana z wielkimi oknami i ciepłym wnętrzem
    box(6.5, 2.5, .12, W, (0, 4.45, -8.22), m="putz", rad=.02)
    aufkleber("salon", 4.5, 2.2, (.55, 4.34, -8.145), st=1.15, nu=10)
    for i in range(5): box(.07, 2.26, .08, "#20232e", (-1.70 + i * 1.125, 4.34, -8.11), m="metall", rad=.012)
    for y in (3.23, 5.46): box(4.58, .07, .08, "#20232e", (.55, y, -8.11), m="metall", rad=.012)
    for i in range(10): box(.09, 2.45, .07, ("#a8662f", "#93552a")[i % 2], (-2.98 + i * .128, 4.44, -8.12), m="lackholz", rad=.015)
    for e in (-1, 1):
        box(.20, 2.55, 2.9, W, (e * 3.22, 4.45, -6.95), m=WG, rad=.035)
        box(.022, 2.3, .022, "#ffd08a", (e * 3.11, 4.4, -5.52), m="leucht:3.5", rad=.005)
    # dach i druga biała bryła
    box(6.9, .32, 3.5, W, (0, 5.86, -6.85), m=WG, rad=.05); box(6.92, .018, .02, "#cfe0ff", (0, 6.01, -5.09), m="leucht:2.4", rad=.004)
    wand(6.3, 3.2, "#c8864a", (0, 5.695, -6.85), (PI / 2, 0, 0), GLUT("#8c5426", .45), .5)
    for i in range(22): box(.03, .02, 3.2, "#7a4520", (-3.0 + i * .286, 5.685, -6.85), m="lackholz", rad=.006)
    box(6.9, .025, .02, "#fff0cc", (0, 5.70, -5.09), m="leucht:4", rad=.004)
    box(2.9, 1.0, 2.2, W, (-1.5, 6.5, -7.6), m=WG, rad=.05)
    for i in range(3): box(.66, .52, .03, "#ffd998", (-2.3 + i * .78, 6.52, -6.49), m="leucht:1.3", rad=.012); rahmen(-2.3 + i * .78, 6.52, .70, .56, -6.47, .04, "#20232e", "metall")
    for e in (-1, 1):  # skrzydła boczne
        h = 4.3 if e < 0 else 5.0
        box(2.4, h, 2.8, "#dfe3ee", (e * 4.55, h / 2, -7.6), m=WG, rad=.06); box(2.5, .14, 2.9, "#2a2e3c", (e * 4.55, h + .05, -7.6), m="metall", rad=.03)
        for y in (1.5, 3.55):
            box(1.3, 1.2, .03, "#ffcf88", (e * 4.45, y, -6.19), m="leucht:1.1", rad=.01); rahmen(e * 4.45, y, 1.34, 1.24, -6.17, .06, "#20232e", "metall"); box(.04, 1.2, .03, "#20232e", (e * 4.45, y, -6.165), m="metall", rad=.008)
        for i in range(7): box(.07, h - .2, .06, "#93552a", (e * 3.50 + e * i * .10, (h - .2) / 2, -6.17), m="lackholz", rad=.012)
    # szyby: parter i balustrada tarasu
    with knoten("glas", (0, 0, -5.15)):
        for i in range(4): box(1.52, 2.86, .012, "#bfe4ff", (-2.34 + i * 1.56, 1.53, -5.15), m="glas", rad=.003)
        for i in range(5): box(1.20, .50, .016, "#cfeeff", (-2.48 + i * 1.24, 3.47, -4.74), m="glas", rad=.004)
    for x in (-3.08, -1.56, 0, 1.56, 3.08): box(.05, 2.88, .08, "#1d2029", (x, 1.53, -5.15), m="metall", rad=.012)
    for y in (.12, 2.95): box(6.22, .06, .09, "#1d2029", (0, y, -5.15), m="metall", rad=.012)
    rohr([(-3.1, 3.74, -4.74), (3.1, 3.74, -4.74)], .024, "#dfe6ee", m="chrom", k=10)
    for x in (-3.1, -1.86, -.62, .62, 1.86, 3.1): box(.035, .54, .035, "#dfe6ee", (x, 3.46, -4.74), m="chrom", rad=.008)
    # parter: bufet, kanapa, głośniki, rośliny
    box(2.3, .06, .52, "#8a5530", (.0, .80, -8.22), m="lackholz", rad=.02); box(2.2, .74, .44, W, (0, .43, -8.24), m="lack", rad=.04); box(2.1, .02, .02, "#ff4fa0", (0, .74, -8.015), m="leucht:3", rad=.004)
    for i, x in enumerate((-.95, -.80, -.66)): flasche((x, .83, -8.2), 1.1, ("#c01f2a", "#1f4fb8", "#15a060")[i])
    for i in range(6): dose(i, (-.42 + i * .12, .83, -8.14), .2, i * .7, 18)
    for k in range(2): box(.34, .04, .34, "#c99a60", (.55, .85 + k * .042, -8.2), m="papier", rad=.008)
    dreh([(0, 0), (.07, 0), (.17, .12), (.155, .125), (0, .05)], "#e8eef6", (.95, .83, -8.2), m="keramik", n=28)
    for i in range(14): ball(.035, ("#ffcf4a", "#ff6a3a")[i % 2], (.95 + .09 * cos(i * 2.4) * (i / 14), .93 + .002 * i, -8.2 + .09 * sin(i * 2.4) * (i / 14)), m="plastik", sub=2)
    for e in (-1, 1):
        box(1.0, .30, .46, "#c92a35", (e * 2.1, .30, -8.26), m="leder", rad=.09, seg=4); box(1.0, .44, .16, "#dd3540", (e * 2.1, .62, -8.44), m="leder", rad=.07, seg=4)
        lautsprecher(e * 2.82, .1, -7.95, "#38c8ff" if e < 0 else "#ff4fa0"); lautsprecher(e * 2.82, 3.2, -7.9, "#ff4fa0" if e < 0 else "#38c8ff")
    topf(-1.45, -8.3, 1.0, .1, "#e8e2d6"); topf(1.5, -8.35, 1.1, .1, "#2a2d38", 1)
    box(1.3, .62, .34, "#171a24", (-2.0, 3.51, -7.93), m="lack", rad=.04); box(1.2, .025, .02, "#38c8ff", (-2.0, 3.70, -7.75), m="leucht:4", rad=.005); box(1.34, .04, .38, "#c9ced8", (-2.0, 3.84, -7.93), m="metall", rad=.012)
    for e in (-1, 1): zyl(.16, .025, "#0c0d12", (-2.0 + e * .36, 3.875, -7.93), m="gummi", n=32); zyl(.05, .03, ("#ff3b6e", "#3bd0ff")[e > 0], (-2.0 + e * .36, 3.882, -7.93), m="leucht:2", n=20)
    kopfhoerer((-2.0, 3.90, -7.9), .9, (-PI / 2, 0, .4))
    box(.9, .05, .34, "#8a5530", (2.25, 3.82, -7.93), m="lackholz", rad=.015); box(.82, .60, .28, "#20232e", (2.25, 3.50, -7.95), m="lack", rad=.03)
    for i in range(3): flasche((1.98 + i * .13, 3.845, -7.96), 1.1, ("#c01f2a", "#1f4fb8", "#15a060")[i])
    for i in range(3): dose(i + 2, (2.40 + i * .11, 3.845, -7.88), .18, i, 18)
    # lampy, kula, girlandy
    for i, (x, f) in enumerate(((-2.1, "#ff3b6e"), (0, "#3bd0ff"), (2.1, "#b45cff"))): lampe(i, (x, 2.68, -5.6), f)
    for i, (x, f) in enumerate(((-2.25, "#3bff9a"), (-1.05, "#ff3b6e"), (1.6, "#3bd0ff"))): lampe(3 + i, (x, 5.40, -5.55), f)
    KY, KZ, KQ = 4.98, -5.9, .38
    with knoten("kugel", (0, KY, KZ)):
        ball(KQ * .97, "#8d9cc4", (0, KY, KZ), m="metall", sub=3)
        for j in range(1, 14):
            b = -PI / 2 + PI * j / 14; n = max(6, int(30 * cos(b)))
            for i in range(n):
                a = 2 * PI * (i + .5 * (j % 2)) / n; k = (i * 7 + j * 3) % 9
                f, m = (("#ffffff", "leucht:2.6"), ("#ff7ac8", "leucht:2.2"), ("#7ae0ff", "leucht:2.2"))[k] if k < 3 else (("#dfe8ff", "leucht:0.7") if k < 6 else ("#e8eeff", "chrom"))
                with mit((KQ * cos(b) * sin(a), KY + KQ * sin(b), KZ + KQ * cos(b) * cos(a)), (-b, a, 0)): box(.062, .062, .012, f, m=m, rad=.004, seg=1)
        zyl(.05, .05, "#c9ced8", (0, KY + KQ + .01, KZ), m="chrom", n=12)
    rohr([(0, KY + KQ, KZ), (0, 5.7, KZ)], .008, "#c9ced8", m="chrom", k=6)
    with knoten("girlande", (0, 5.66, -5.05)):
        for a, b in ((-3.1, -1.05), (-1.05, 1.05), (1.05, 3.1)): kette((a, 5.66, -5.05), (b, 5.66, -5.05), 9, .22, .045, st=5)
    with knoten("girlande2", (0, 2.9, -4.62)):
        for a, b in ((-3.2, 0), (0, 3.2)): kette((a, 2.93, -4.62), (b, 2.93, -4.62), 13, .16, .032, st=5)
    for e in (-1, 1):  # palmy w donicach
        x = e * 2.85; box(.55, .50, .55, "#2a2e3c", (x, .25, -4.35), m="stein", rad=.05); box(.60, .06, .60, "#e8e2d8", (x, .52, -4.35), m="stein", rad=.02); palme(x, -4.35, 2.35, e * .25, .5)
        box(.30, .012, .012, "#ffd08a", (x, .40, -4.07), m="leucht:4", rad=.003)

def puszka(i, x, y, z, a=0, liegt=False):
    if liegt:
        with mit((x, y + .033, z), (0, a, 0)): dose(i % 6, (0, 0, 0), .17, 0, 18, (0, 0, PI / 2))
    else: dose(i % 6, (x, y, z), .17, a, 18)

def camper():
    CY, AO, BO, AI, BI_, CI, ZV, ZH = 1.31, 1.28, .95, .93, .69, 1.33, .66, -.70
    rot, creme = "#c4232f", "#f7ead0"
    def ring(a, b, n, cy, u, k=200):
        P = M.se(a, b, n, k); x, y = P[int(round(u * k)) % k]; return x, y + cy
    aussen = lambda u: ring(AO, BO, 6, CY, u); innen = lambda u: ring(AI, BI_, 7, CI, u)
    lack = lambda y: rot if y < .98 else creme
    with knoten("camper", (0, 0, 0)):
        mix = lambda u, v: tuple(innen(u)[i] * (1 - v) + aussen(u)[i] * v for i in (0, 1))
        flaeche(lambda u, v: (*mix(u, v), ZV), 200, 16, lambda u, v: lack(mix(u, v)[1]), "lack", None, 40)
        flaeche(lambda u, v: (*aussen(u), ZV + (ZH - ZV) * v), 200, 4, lambda u, v: lack(aussen(u)[1]), "lack", None, 60)
        flaeche(lambda u, v: (aussen(u)[0] * v, CY + (aussen(u)[1] - CY) * v, ZH), 200, 6, lambda u, v: lack(CY + (aussen(u)[1] - CY) * v), "lack")
        rund = lambda P, q, f, m: rohr(P, q, f, m=m, k=10, zu=True)
        rund([(*aussen(i / 100), ZV) for i in range(100)], .032, "#dfe6ee", "chrom"); rund([(*innen(i / 100), ZV + .012) for i in range(100)], .036, "#e8d9b6", "lack"); rund([(*innen(i / 100), ZV + .04) for i in range(100)], .012, "#dfe6ee", "chrom")
        for e in (-1, 1): box(.30, .028, .02, "#dfe6ee", (e * 1.11, .98, ZV + .012), m="chrom", rad=.006); box(.07, .14, .04, "#ff6a2a", (e * 1.12, .72, ZV + .018), m="leucht:1.4", rad=.02)
        # wnętrze: boazeria
        ia = lambda u: ring(1.20, .87, 6, CY, u)
        flaeche(lambda u, v: (*ia(1 - u), ZV - .02 + (ZH + .04 - ZV + .02) * v), 120, 4, "#c98d50", GLUT("#4a2a10", .55), (6.5, 1.3), 60)
        flaeche(lambda u, v: (ia(u)[0] * v, CY + (ia(u)[1] - CY) * v, ZH + .03), 120, 6, "#d9a262", GLUT("#6b3d18", .6), (2.5, 1.8))
        for i in range(13): x = -1.08 + i * .18; box(.008, 1.55 - .25 * abs(x), .008, "#8a5a2e", (x, 1.35, ZH + .034), m="holz", rad=0)
        box(2.20, .06, 1.30, "#8a5a32", (0, .42, -.02), m="lackholz", rad=.015)
        # nadwozie od dołu, koło, błotnik, nóżki, dyszel, stopień
        box(2.30, .09, 1.20, "#23252e", (0, .36, -.03), m="metall", rad=.025)
        for z in (.60, -.60):
            torus(.205, .075, "#15161b", (.72, .28, z), m="gummi", n=40, k=14); zyl(.14, .09, "#e9edf2", (.72, .28, z), (PI / 2, 0, 0), m="chrom", n=30); zyl(.075, .11, "#dfe6ee", (.72, .28, z), (PI / 2, 0, 0), m="chrom", n=24); zyl(.03, .13, rot, (.72, .28, z), (PI / 2, 0, 0), m="lack", n=14)
        rohr([(.72 - .34 * cos(PI * i / 16), .28 + .34 * sin(PI * i / 16), ZV + .03) for i in range(17)], .045, rot, m="lack", k=10)
        for x in (-1.0, 1.08): zyl(.025, .34, "#9aa1b0", (x, .17, .5), m="metall", n=12); box(.14, .025, .14, "#5a5f6e", (x, .012, .5), m="metall", rad=.008)
        rohr([(1.2, .36, .3), (1.85, .30, 0), (1.2, .36, -.3)], .028, "#2a2d38", m="metall", k=8); zyl(.02, .30, "#9aa1b0", (1.78, .15, 0), m="metall", n=10)
        box(.60, .06, .26, "#a9b0bf", (-.55, .17, .80), m="metall", rad=.015); [box(.04, .14, .22, "#4a4f5e", (-.55 + g * .26, .07, .80), m="metall", rad=.01) for g in (-1, 1)]
        # dach: świetlik, antena, bagaż
        box(.55, .09, .5, "#e9edf2", (-.55, 2.27, -.1), m="plastik", rad=.035); box(.44, .02, .4, "#8fb8d8", (-.55, 2.325, -.1), m="keramik", rad=.008)
        box(.46, .17, .34, "#8a5a32", (.55, 2.34, -.2), m="leder", rad=.05); [box(.04, .18, .35, GOLD, (.55 + g * .13, 2.34, -.2), m="gold", rad=.01) for g in (-1, 1)]
        # zasłonki w kratę
        rohr([(-.92, 1.97, .58), (.92, 1.97, .58)], .012, GOLD, m="gold", k=8)
        for e in (-1, 1):
            x_ = lambda u, v, e=e: e * (.72 + (.20 if e > 0 else .20) * u - .06 * (1 - abs(v - .45) * 1.6 if abs(v - .45) < .6 else 0) * (1 - u))
            vorhang(x_ if e > 0 else (lambda u, v: x_(1 - u, v)), .80, 1.96, .57, 4, .025, "#d8414b", "stoff", 14)
            torus(.075, .012, GOLD, (e * .84, 1.30, .58), (PI / 2, 0, 0), m="gold", n=20, k=6)
        # półki, lampka, wentylator, drobiazgi
        for e in (-1, 1):
            box(.46, .035, .24, "#e2b274", (e * .82, 1.37, ZH + .15), m="lackholz", rad=.01)
            [box(.03, .12, .18, "#8a5a32", (e * .82 + g * .17, 1.30, ZH + .12), m="lackholz", rad=.008) for g in (-1, 1)]
        with mit((-.82, 1.388, ZH + .17)):
            zyl(.075, .05, "#1f7f74", (0, .025, 0), m="lack", n=24); zyl(.048, .13, "#ffd58a", (0, .115, 0), m="leucht:7", n=20)
            for a in range(4): rohr([(.058 * cos(a * PI / 2 + .7), .05, .058 * sin(a * PI / 2 + .7)), (.058 * cos(a * PI / 2 + .7), .18, .058 * sin(a * PI / 2 + .7))], .006, "#1f7f74", m="lack", k=6)
            zyl(.07, .03, "#1f7f74", (0, .195, 0), m="lack", n=24); torus(.045, .006, "#c9ced8", (0, .22, 0), m="chrom", n=24, k=6)
        puszka(2, -.99, 1.388, ZH + .15, .4); puszka(4, -.66, 1.388, ZH + .13, 1.9)
        fx, fy, fz = .80, 1.56, ZH + .18
        zyl(.07, .025, "#e9edf2", (fx, 1.40, fz), m="plastik", n=20); rohr([(fx, 1.40, fz), (fx, fy - .02, fz - .05)], .016, "#e9edf2", m="plastik", k=8); zyl(.045, .08, "#38a8c0", (fx, fy, fz - .04), (PI / 2, 0, 0), m="plastik", n=18)
        for q, z in ((.135, .035), (.135, -.005), (.08, .048)): torus(q, .006, "#dfe6ee", (fx, fy, fz + z), m="chrom", n=30, k=6)
        for a in range(8): rohr([(fx, fy, fz + .055), (fx + .135 * cos(a * PI / 4), fy + .135 * sin(a * PI / 4), fz + .035)], .004, "#dfe6ee", m="chrom", k=5)
        puszka(1, 1.02, 1.388, ZH + .14, .9)
        with knoten("luefter", (fx, fy, fz + .015), "camper"):
            for a in range(3): ball(.055, "#4ac0d8", (fx + .06 * cos(a * 2.1), fy + .06 * sin(a * 2.1), fz + .015), (0, 0, a * 2.1), m="plastik", s=(1.15, .7, .12), sub=3)
            ball(.022, "#e9edf2", (fx, fy, fz + .025), m="plastik", sub=2)
        rahmen(.02, 1.78, .34, .22, ZH + .05, .022, "#8a5a32", "lackholz"); tafel("HOME|SWEET HOME", .32, .20, (.02, 1.78, ZH + .045), bg="#fff3d8", fg="#8e2030", font=GY.RUND)
        kette((-.95, 2.0, ZH + .14), (.95, 2.0, ZH + .14), 8, .07, .016, "#ffcf7a", 2.0)
        kappe((-1.02, 1.63, ZH + .10), .95, .25, "#17181d", "weiss", -.2)
        puszka(0, -.95, .45, .40, .3); puszka(3, .93, .45, .46, 1.1, True); puszka(5, 1.02, .45, .25, .2)
        # przed camperem: wycieraczka, puszki, klapki
        box(.86, .025, .40, "#6b4424", (.14, .014, 1.08), m="stoff", rad=.01)
        tafel("STADT", .76, .31, (.14, .028, 1.08), (-PI / 2, 0, 0), bg="#8a5a30", fg="#fff0c8", rand="#fff0c8")
        for i, (x, z, a, l) in enumerate(((-.98, .92, .3, False), (-.86, 1.02, 1.0, False), (-1.08, 1.12, .6, True), (.86, .86, 2.0, True), (.98, 1.0, .1, False))): puszka(i, x, -.003, z, a, l)
        for x, a in ((.62, .25), (.74, -.1)):
            with mit((x, .028, 1.30), (0, a, 0)): box(.10, .03, .23, "#2f6ad0", (0, 0, 0), m="gummi", rad=.014); rohr([(-.045, .012, .02), (0, .055, .06), (.045, .012, .02)], .010, "#ffd21f", m="gummi", k=6)
    with knoten("bett", (0, .55, -.02), "camper"):
        box(1.92, .12, 1.14, "#a8703c", (0, .50, -.04), m="lackholz", rad=.025)
        box(1.88, .19, 1.11, "#f4efe4", (0, .655, -.04), m="stoff", rad=.07, seg=5)  # góra materaca = 0,75
        for y in (.585, .72): rohr([(-.93, y, .515), (.93, y, .515)], .007, "#b9c4dc", m="stoff", k=6)
        kissen(-.66, .87, -.45, .46, "#ffffff", .55, .2); kissen(-.70, .80, -.20, .34, "#ffc93c", .15, .5)
    with knoten("decke", (.2, .76, .1), "camper"):
        def hd(u, v):
            x = -.48 + 1.38 * u; z = -.30 + 1.0 * v
            if z <= .53: return (x, .757 + .006 * (1 + sin(x * 17 + z * 7)) * (.3 + .7 * v), z)
            t = (z - .53) / .17; return (x, .757 - .22 * t * t + .004 * sin(x * 20), .53 + .045 * math.sin(min(1, t) * PI / 2) + .008 * sin(x * 23) * t)
        rep(flaeche(lambda u, v: hd(u, 1 - v), 40, 44, "#ffffff", "bild:plaid", None, 80), 2.2, 1.6)

def villa14():
    niebo(); grund(); basen(); villa(); camper()

def puppe():  # figurka siedząca na materacu (tylko do klatek próbnych)
    n0 = len(M.TEILE); g = "#20222a"
    ball(.27, g, (0, 1.07, -.16), m="plastik", s=(1.0, 1.1, .78), sub=4)
    for e in (-1, 1):
        rohr([(e * .15, .87, -.10), (e * .19, .875, .20), (e * .21, .86, .42)], [.11, .095, .09], g, k=16); ball(.095, g, (e * .21, .875, .47), s=(.95, 1.25, .9))
        rohr([(e * .22, 1.22, -.16), (e * .37, 1.05, -.08), (e * .38, .88, .08)], [.09, .075, .065], g, k=16); ball(.075, g, (e * .38, .86, .11))
    ball(.31, g, (0, 1.63, -.12), s=(.9, 1.05, .95), sub=4)
    for i, o in enumerate(M.TEILE[n0:]): o.name = f"puppe{i:02d}"
    return M.TEILE[n0:]
B.puppe = puppe

OHNE = ("camper", "bett", "decke", "luefter") + tuple(f"puppe{i:02d}" for i in range(20))
B.SZENEN["villa14"] = villa14
B.KAM["villa14"] = dict(k=[((0, 1.5, 6.0), (0, 2.1, 0), 52, {}), ((0, 1.5, 4.1), (0, 1.32, 0), 50, {}), ((0, 2.3, .6), (0, 2.75, -7), 70, {"weg": OHNE}),
    ((.1, 17, 5.5), (0, 0, -3.6), 52, {}), ((9.5, 4.2, 4.0), (0, 2.2, -3.2), 50, {})], key=(-2.6, 3.4, 4.2, 110, "#c4ccff"), fill=45, rim=0, welt=("#27346a", .8))
if __name__ == "__main__":
    ARG = " ".join(sys.argv[sys.argv.index("--") + 1:]).split() if "--" in sys.argv else []
    try:
        B.baue("villa14")
        mb = os.path.getsize(os.path.join(OUT, "villa14.glb")) / 1048576
        fehlt = [n for n in ["camper", "bett", "decke", "glas", "kugel", "luefter", "wasser"] + [f"licht{i}" for i in range(6)] if n not in WZ]
        print(f"WEZLY rozmiar {mb:.1f} MB, brak: {fehlt}"); assert mb <= 20 and not fehlt, "bramka villa14"
        if "bild" in ARG: B.probe("villa14")
    except Exception as e: print("Error villa14", repr(e)); traceback.print_exc(file=sys.stdout); sys.stdout.flush()
