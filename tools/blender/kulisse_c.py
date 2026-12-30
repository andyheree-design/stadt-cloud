# E14: pokój streamowy Montego (bogata wersja buehne14) → public/stadt/w14/studio14.glb. Układ, scena pod figurką i kamery jak w buehne14.
# blender -b -P tools/blender/kulisse_c.py -- "studio14 [bild]"   (tylko w chmurze: tools/job/kulisse_c.sh)
# Ruchome węzły: fisch00…fisch15 (punkt obrotu w środku ryby, przód = ±x), licht_a. Reszta pomocników z kulisse_b / kulisse_b_teile.
import os, sys, math, random, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kulisse_b as B
from kulisse_b import hexe, wabe, trikot, kappenregal, rechner, zockerstuhl
from kulisse_b_teile import *

Z = -2.45
AZ, AW, AH, AD, AY = Z + .33, 3.30, 1.38, .56, .78   # akwarium: środek z, szerokość, wysokość, głębokość, dno

def neon(a, b, f, q=.012, st=3.0): rohr([a, b], q, f, m=f"leucht:{st}", k=6)

def schrift_(d, xy, t, s, f, anker="la"): d.text(xy, t, font=GY.schrift(GY.FETT, s), fill=f, anchor=anker)

def b_wasser():  # toń: gradient, snopy światła, dalekie skały, drobinki
    W, H = 2048, 920; yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    stufen = [(0, (120, 215, 255)), (.25, (48, 160, 250)), (.62, (24, 96, 222)), (1, (16, 42, 140))]
    a = np.stack([np.interp(yy, [s for s, _ in stufen], [c[i] for _, c in stufen]) for i in range(3)], 2)
    R = random.Random(8); licht = np.zeros((H, W))
    for _ in range(26):
        x0, br, k = R.random() * 1.2 - .1, .006 + .022 * R.random(), R.uniform(-.16, .16); licht += np.exp(-((xx - x0 - k * yy) / br) ** 2) * R.uniform(.12, .40)
    a += (licht * np.clip(1 - yy * 1.15, 0, 1))[..., None] * np.array([120, 170, 150])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for lage, (f, n, hmax) in enumerate((((30, 78, 190, 170), 26, .34), ((20, 46, 138, 220), 20, .22))):
        for i in range(n):
            x = R.random() * W; r = R.uniform(40, 130); top = H * (1 - R.uniform(.06, hmax) * (.45 + abs(x / W - .5) * 1.6))
            d.polygon([(x - r * 1.4, H), (x - r * .8, top + r * .5), (x - r * .2, top), (x + r * .5, top + r * .3), (x + r * 1.3, H)], fill=f)
    for _ in range(500):
        x, y, r = R.random() * W, R.random() * H, R.uniform(1, 3.2); d.ellipse([x - r, y - r, x + r, y + r], fill=(210, 240, 255, R.randint(40, 150)))
    return im
def b_chat():
    im = Image.new("RGB", (768, 432), "#10121c"); d = ImageDraw.Draw(im); R = random.Random(5)
    d.rectangle([0, 0, 768, 58], fill="#1d2031"); d.rounded_rectangle([16, 11, 132, 47], 8, fill="#e0202c"); schrift_(d, (74, 29), "LIVE", 28, "#ffffff", "mm"); schrift_(d, (750, 29), "CHAT", 30, "#ffffff", "rm")
    for i, (n, t, f) in enumerate((("Kevin_44", "DIGGA DIE FISCHE", "#ff6a6a"), ("hbx.lisa", "GÖNRGY wann neu?", "#62d8ff"), ("BuxteBoy", "W Stream", "#b48cff"), ("Ben", "bin auf deiner Kappe", "#ffd23a"), ("jonas7", "LEVEL UP", "#6dff8e"), ("Mara", "er ist RIESIG", "#ff8ad2"), ("tim.exe", "Ehrenmann", "#62d8ff"))):
        y = 84 + i * 50; schrift_(d, (20, y), n + ":", 26, f); schrift_(d, (230, y), t, 26, "#eef0f8")
    return im
def b_cam():
    im = Image.new("RGB", (768, 432), "#123a9c"); d = ImageDraw.Draw(im); R = random.Random(6)
    for i in range(432): d.line([(0, i), (768, i)], fill=(int(40 - i * .06), int(130 - i * .2), int(240 - i * .28)))
    for _ in range(60):
        x, y = R.random() * 768, R.uniform(300, 432); r = R.uniform(14, 46); d.ellipse([x - r, y - r, x + r, y + r], fill=R.choice(["#7a3cc0", "#e0508c", "#2aa878", "#f08a30", "#35306e"]))
    for x, y, f in ((150, 120, "#ffd020"), (560, 170, "#ff7a20"), (420, 90, "#ffd020"), (250, 240, "#40e0ff")): d.ellipse([x, y, x + 70, y + 38], fill=f); d.polygon([(x + 66, y + 19), (x + 96, y), (x + 96, y + 38)], fill=f); d.ellipse([x + 12, y + 10, x + 22, y + 20], fill="#101018")
    d.rounded_rectangle([18, 18, 150, 66], 10, fill="#e0202c"); schrift_(d, (84, 42), "LIVE", 34, "#ffffff", "mm"); d.rounded_rectangle([566, 18, 750, 66], 10, fill="#101320"); schrift_(d, (658, 42), "48.216", 32, "#ffffff", "mm")
    return im
def b_poster():
    im = Image.new("RGB", (1024, 384), "#0b0c12"); d = ImageDraw.Draw(im)
    for i in range(-6, 30): d.line([(i * 60, 384), (i * 60 + 170, 0)], fill="#151826", width=20)
    d.rectangle([0, 0, 1024, 14], fill="#ff2436"); d.rectangle([0, 370, 1024, 384], fill="#ff2436"); schrift_(d, (512, 138), "GET ON MY LVL", 128, "#ffffff", "mm"); schrift_(d, (512, 288), "MONTANABLACK", 66, "#ff4050", "mm")
    return im
BILDER.update(wasser_c=b_wasser, chat_c=b_chat, cam_c=b_cam, poster_c=b_poster)

# ───────── akwarium ─────────
def sandh(x, z): return .075 + .030 * sin(x * 4.1) * cos(z * 11) + .018 * sin(x * 11.3 + 2) + .05 * (abs(x) / (AW / 2)) ** 2 - .10 * (z / AD)
def ast_(p, richt, l, q, f, R, tiefe):  # koralowiec gałęzisty
    e = (p[0] + richt[0] * l, p[1] + richt[1] * l, p[2] + richt[2] * l); m = ((p[0] + e[0]) / 2 + R.uniform(-.012, .012), (p[1] + e[1]) / 2, (p[2] + e[2]) / 2)
    rohr([p, m, e], q, f, m="glut:.42", k=6)
    if tiefe:
        for s in (-1, 1): ast_(e, (richt[0] * .6 + s * R.uniform(.35, .7), richt[1] * .75 + .25, richt[2] + R.uniform(-.25, .25)), l * .74, q * .72, f, R, tiefe - 1)
    else: ball(q * 1.5, "#fff2ff", e, m="glut:.55", sub=1)
def anemone(p, f, f2, R, n=34, l=.11):
    ball(.05, f, p, m="glut:.3", s=(1.2, .6, 1.0), sub=2)
    for i in range(n):
        a = i * 2.39996; r = .048 * math.sqrt((i + .5) / n); b = (p[0] + r * cos(a), p[1] + .02, p[2] + r * sin(a) * .8); h = l * R.uniform(.7, 1.15); bie = R.uniform(-.02, .02)
        t = (b[0] + cos(a) * .045 + bie, b[1] + h, b[2] + sin(a) * .030); rohr([b, ((b[0] + t[0]) / 2 + bie, b[1] + h * .62, (b[2] + t[2]) / 2), t], .0075, f, m="glut:.45", k=5); ball(.011, f2, t, m="glut:.75", sub=1)
def faecher(p, f, R, s=1.0):
    for k in range(9):
        a = -1.15 + k * .29; P = [(p[0] + sin(a) * s * .30 * t + .012 * sin(t * 9 + k), p[1] + cos(a) * s * .34 * t, p[2]) for t in (0, .35, .7, 1.0)]; rohr(P, .006, f, m="glut:.4", k=5)
        for t in (1, 2): neben = P[t]; rohr([neben, (neben[0] + sin(a + .55) * s * .09, neben[1] + cos(a + .55) * s * .09, neben[2])], .004, f, m="glut:.4", k=4)
    for r in (.14, .23): rohr([(p[0] + sin(-1.15 + k * .29) * s * r, p[1] + cos(-1.15 + k * .29) * s * r * 1.12, p[2] + .002) for k in range(9)], .0035, f, m="glut:.4", k=4)
def fisch(i, p, art, s, e):  # e = kierunek głowy (+1/-1 po x)
    F = [("#ffd414", "#ffe85a", None), ("#ff7a14", "#ff9a30", "#ffffff"), ("#1d6bff", "#ffd414", None), ("#8a3cf0", "#ffb020", None), ("#fff4e0", "#ff8a1f", "#181a24"), ("#24e0c0", "#1d8bff", None)][art]
    hoch_ = (1.25, .85, 1.05, .70, 1.45, .75)[art]; x, y, z = p
    with knoten(f"fisch{i:02d}", p), mit(p, (0, 0, 0), s):
        Q = [(-.085, .010), (-.062, .022), (-.030, .040), (.005, .048), (.040, .042), (.068, .027), (.086, .008)]
        def ring(xx, r): return [(xx * e, r * hoch_ * sin(2 * PI * k / 14), r * .42 * cos(2 * PI * k / 14)) for k in range(14)]
        loft([ring(a, b) for a, b in Q], F[0], m="glut:.24")
        if F[2]:
            for a, r in ((-.030, .040), (.030, .046)): loft([ring(a - .008, r * 1.035), ring(a + .008, r * 1.045)], F[2], m="glut:.22")
        flaeche(lambda u, v: (-e * (.078 + .060 * v), (u - .5) * (.018 + .085 * v) * hoch_, 0), 6, 2, F[1], "glut:.26")
        for o in (1, -1): flaeche(lambda u, v: (e * (.045 - .095 * u), o * hoch_ * (.040 * sin(PI * (.15 + .75 * u)) + v * .034 * (.3 + u) * (1 - u * .5)), 0), 8, 2, F[1], "glut:.26")
        for o in (1, -1):
            ball(.0105, "#ffffff", (e * .056, .012 * hoch_, o * .0135), m="glut:.35", s=(1, 1, .45), sub=2); ball(.0058, "#07080c", (e * .059, .012 * hoch_, o * .0175), m="lack", s=(1, 1, .5), sub=2)
            flaeche(lambda u, v: (e * (.022 - .040 * v), -.010 + (u - .5) * .045 * v, o * (.020 + .022 * v)), 3, 2, F[1], "glut:.26")
def akwarium():
    R = random.Random(11); zv, zh = AZ + AD / 2, AZ - AD / 2
    with mit((0, AY, AZ)):
        aufkleber("wasser_c", AW - .03, AH, (0, AH / 2, -AD / 2 + .012), st=1.05)
        flaeche(lambda u, v: ((u - .5) * (AW - .06), sandh((u - .5) * AW, (.5 - v) * (AD - .05)), (.5 - v) * (AD - .05)), 90, 12, lambda u, v: "#f3dfc0" if (int(u * 90) * 7 + int(v * 12) * 3) % 5 else "#e2c49c", "sand", (AW, AD))
        flaeche(lambda u, v: ((u - .5) * (AW - .06), sandh((u - .5) * AW, (AD - .05) / 2) * v, (AD - .05) / 2), 90, 1, "#c9ab86", "sand", (AW, .15))
        for i in range(240): x, z = R.uniform(-AW / 2 + .06, AW / 2 - .06), R.uniform(-.15, .24); ball(R.uniform(.006, .016), R.choice(["#fff3e0", "#d8b090", "#b890c8", "#8a7490"]), (x, sandh(x, z) + .004, z), m="keramik", s=(1.2, .6, 1), sub=1)
        # skały: wysokie po bokach, za postacią nisko – czarne ubranie stoi na jasnej toni
        steine = [(-1.45, .10, .17), (-1.18, .09, .15), (-1.38, .34, .12), (-1.50, .56, .09), (-.92, .08, .13), (-1.02, .27, .09), (-.62, .07, .10), (-.30, .06, .075), (.12, .05, .065), (.40, .07, .09), (.70, .09, .12), (.98, .11, .15), (1.30, .12, .17), (1.20, .36, .11), (1.47, .42, .12), (1.52, .66, .08), (.86, .29, .08)]
        for i, (x, y, r) in enumerate(steine): ball(r, ("#6a4a92", "#4c5a9c", "#8a5688", "#565080")[i % 4], (x, y, -.10 + .04 * sin(i * 2.1)), m="stein", s=(1.15, .95, .8), sub=3, rau=.30, seed=i + 3); [ball(r * .22, ("#c64fa8", "#d86aa0", "#5fb890", "#e8a050")[(i + k) % 4], (x + r * .8 * sin(k * 2.2 + i), y + r * .55 * cos(k * 1.7), -.10 + .04 * sin(i * 2.1) + r * .7), m="glut:.25", s=(1.2, .8, .5), sub=1, rau=.3, seed=k) for k in range(3)]
        for x, y, z, f in ((-1.38, .46, -.02, "#ff5fae"), (-.98, .34, .02, "#ffa23a"), (-.34, .12, .03, "#7df0ff"), (1.02, .25, .01, "#c470ff"), (1.45, .53, -.02, "#4dff9a"), (.68, .20, .06, "#ff6a5a"), (-1.55, .63, -.05, "#ffd34a")):
            for s in (-1, 0, 1): ast_((x + s * .02, y - .03, z), (s * .45, .9, R.uniform(-.15, .15)), .085 + .015 * abs(s), .014, f, R, 2)
        KF = ("#ff3f8e", "#ff8a1a", "#ffd21a", "#a64cff", "#1fe0a0", "#ff4a3a", "#e860ff", "#8cf02a")
        for i, (x, y, r) in enumerate(((-1.47, .80, .12), (-1.30, .66, .14), (-1.55, .40, .13), (-1.12, .50, .13), (-.90, .36, .11), (-.70, .24, .09), (.55, .22, .09), (.80, .42, .12), (1.06, .52, .13), (1.30, .70, .13), (1.50, .88, .11), (1.52, .30, .14))):
            ball(r, ("#4a3470", "#35427c", "#663a66")[i % 3], (x, y, -.19), m="stein", s=(1.25, 1.0, .5), sub=3, rau=.34, seed=50 + i)
            f = KF[(i * 3) % 8]; top = (x, y + r * .7, -.13)
            if i % 3 == 0: [ast_(top, (q * .5, .9, .1 * q), .07, .013, f, R, 2) for q in (-1, 0, 1)]
            elif i % 3 == 1: [dreh([(0, 0), (.012, 0), (.016, .05), (.026, .10 + .02 * (k % 3)), (.020, .11 + .02 * (k % 3)), (0, .085)], f, (x + (k - 2.5) * .035, y + r * .55, -.12 + .02 * (k % 2)), (0, 0, -(k - 2.5) * .12), m="glut:.5", n=12) for k in range(6)]
            else: [ball(.032 - .004 * (k % 3), f, (x + .06 * cos(k * 1.3), y + r * .8 + .03 * sin(k * 1.3), -.12), m="glut:.42", s=(1, .85, .8), sub=2, rau=.2, seed=k) for k in range(8)]
            for k in range(14): a = R.uniform(0, PI); ball(R.uniform(.008, .017), KF[(i + k) % 8], (x + r * 1.1 * cos(a), y + r * .75 * sin(a), -.11), m="glut:.5", sub=1)
        # filary żywej skały: tuż obok postaci i przy szybach bocznych, z talerzami, gąbkami i polipami
        for j, (x0, hmax, w0) in enumerate(((-.80, .86, .17), (.80, .94, .18), (-1.50, 1.08, .17), (1.50, 1.12, .16))):
            y = .05; k = 0
            while y < hmax:
                q = w0 * (1 - .45 * y / hmax); x = x0 + .055 * sin(k * 2.3 + j); ball(q, ("#59407e", "#3f4a88", "#74466f", "#4a3c6c")[(j + k) % 4], (x, y + q * .4, -.11), m="stein", s=(1.05, .8, .75), sub=4, rau=.42, seed=70 + j * 9 + k)
                for m_ in range(16): a = R.uniform(-.3, PI + .3); c = KF[(j * 3 + k + m_ // 5) % 8]; ball(R.uniform(.010, .022), c, (x + q * cos(a), y + q * .4 + q * .7 * sin(a), -.11 + q * .7 + R.uniform(-.02, .02)), m="glut:.38", s=(1, .8, .8), sub=1)
                if k % 2 == 0:
                    e = -1 if (j + k // 2) % 2 else 1; c = KF[(j + k * 3 + 1) % 8]; px, py = x + e * q * .85, y + q * .55
                    for t in range(2): dreh([(0, -.012), (.03, -.01), (.095 - .025 * t, .012), (.102 - .025 * t, .024), (.085 - .025 * t, .022), (.02, .006), (0, .008)], c, (px + e * t * .03, py + t * .055, -.02), (.28, 0, -e * .18), m="glut:.34", n=22)
                else: ast_((x, y + q * .9, -.02), (R.uniform(-.5, .5), .9, .1), .075, .015, KF[(j * 2 + k) % 8], R, 2)
                y += q * 1.05; k += 1
            top = (x0, y + .03, -.08); f = KF[(j * 2 + 3) % 8]; anemone(top, f, "#fff4d8", R, 30, .095)
        anemone((-1.12, .20, .12), "#ff66c4", "#ffe6fa", R); anemone((.52, .14, .13), "#46e8a0", "#e8fff2", R, 30, .09); anemone((1.32, .28, .09), "#ff8a3c", "#fff0b0", R); anemone((-.55, .13, .14), "#9a6cff", "#f0e4ff", R, 26, .08); anemone((1.50, .12, .17), "#46c8ff", "#ffffff", R, 22, .08)
        faecher((-1.30, .44, -.19), "#ff4a72", R, 1.25); faecher((1.33, .50, -.20), "#b45cff", R, 1.35); faecher((.82, .30, -.19), "#ffb02e", R, .8); faecher((-.74, .20, -.20), "#38d8c8", R, .75)
        for x, z, f in ((-.80, .10, "#e8506a"), (.25, .12, "#f0c040"), (1.10, .16, "#38c0e8"), (-1.55, .14, "#58d870")):  # grzybki i mózgowce
            y = sandh(x, z); ball(.062, f, (x, y + .022, z), m="glut:.3", s=(1.1, .72, 1), sub=3, rau=.10, seed=int(x * 9 + 40)); [torus(.062 * cos(k * .42), .0045, "#fff2d0", (x, y + .022 + .045 * sin(k * .42), z), (PI / 2, 0, 0), m="glut:.35", n=30, k=4) for k in range(3)]
            for k in range(4): a = k * 1.6; dreh([(0, 0), (.006, 0), (.007, .035), (.028, .048), (.026, .056), (0, .052)], f, (x + .09 * cos(a), y - .004, z + .04 * sin(a)), m="glut:.45", n=14)
        for i in range(30):  # trawy
            x = (-1.60 + R.random() * .55) if i < 13 else (1.05 + R.random() * .55) if i < 26 else R.uniform(-.7, .6); h = R.uniform(.16, .50) if i < 26 else R.uniform(.07, .14); fz = R.uniform(-.21, -.12)
            rohr([(x + .030 * sin(k * 1.4 + i), sandh(x, fz) + h * k / 4, fz) for k in range(5)], .007, R.choice(["#35c06a", "#62d850", "#1f9a78"]), m="glut:.3", k=4)
        for x, n in ((-1.02, 16), (.95, 14), (1.56, 9)):  # bąbelki
            for i in range(n): torus(.007 + .006 * R.random(), .0016, "#eafaff", (x + .025 * sin(i * 1.7), .2 + i * (AH - .28) / n, .02 * cos(i)), m="leucht:1.5", n=12, k=3)
        for i, (x, y, z, art, s, e) in enumerate(((-.62, 1.10, .05, 0, 1.15, 1), (.55, 1.22, .00, 0, .95, -1), (-1.05, .76, .12, 1, .90, -1), (.30, .52, .14, 1, .75, 1), (.92, .72, .06, 2, 1.20, -1), (-.20, 1.27, -.10, 3, .85, 1), (1.30, 1.08, .08, 4, 1.05, -1), (-1.35, 1.14, -.02, 5, 1.0, 1), (.12, .93, -.14, 0, .70, 1), (-.48, .62, .10, 2, .85, -1), (.68, .98, -.12, 5, .75, 1), (-.95, 1.29, .10, 0, .80, 1), (1.12, 1.30, -.08, 3, .80, -1), (-.10, .36, .16, 1, .70, -1), (.45, .80, .12, 4, .70, 1), (-.72, .92, -.12, 3, .70, -1))):
            fisch(i, (x, min(y, 1.20), z), art, s * 1.42, e)
        flaeche(lambda u, v: ((u - .5) * (AW - .05), AH - .045 + .010 * sin(u * 80) * cos(v * 9), (.5 - v) * (AD - .04)), 120, 6, "#cdf4ff", "glas")
        neon((-AW / 2 + .03, AH - .045, AD / 2 - .022), (AW / 2 - .03, AH - .045, AD / 2 - .022), "#dff8ff", .006, 2.2)
        # grube szkło: tafla, zielonkawe krawędzie, silikon, odblaski
        flaeche(lambda u, v: ((u - .5) * AW, AH * v, AD / 2), 1, 1, "#dff2ff", "glas")
        for e in (-1, 1): box(.026, AH, .030, "#8ff0dc", (e * (AW / 2 - .02), AH / 2, AD / 2 - .012), m="glut:.55", rad=.006); box(.05, AH + .02, AD + .02, "#0e1016", (e * (AW / 2 + .018), AH / 2, 0), m="lack", rad=.012); neon((e * (AW / 2 + .012), .03, AD / 2 + .016), (e * (AW / 2 + .012), AH - .03, AD / 2 + .016), "#7fd8ff", .004, 2.0)
        box(AW - .04, .022, .020, "#8ff0dc", (0, .012, AD / 2 - .006), m="glut:.5", rad=.005)
        for x0, b in ((-1.42, .09), (-1.28, .025), (.98, .05), (1.08, .014)): flaeche(lambda u, v: (x0 + u * b + v * .34, .05 + v * (AH - .12), AD / 2 + .003), 1, 1, "#ffffff", "strahl")
        box(AW + .12, .11, AD + .07, "#101219", (0, AH + .05, 0), m="lack", rad=.022); box(AW + .12, .075, AD + .07, "#101219", (0, -.032, 0), m="lack", rad=.018)
        neon((-AW / 2, AH + .02, AD / 2 + .042), (AW / 2, AH + .02, AD / 2 + .042), "#38a8ff", .006, 3.5)
        for i in range(34): box(.045, .008, .010, "#343a4c", (-.99 + i * .06, AH + .068, AD / 2 + .032), m="metall", rad=.002, seg=1)
    # szafka pod akwarium
    box(AW + .08, AY - .085, .60, "#171922", (0, (AY - .085) / 2, AZ), m="lack", rad=.018)
    n = 6; b = (AW + .02) / n
    for i in range(n):
        x = -(AW + .02) / 2 + b * (i + .5); box(b - .025, AY - .20, .022, "#e8ecf6" if i in (0, 5) else "#232634", (x, (AY - .09) / 2 + .02, AZ + .305), m="lack", rad=.012); box(.018, .16, .024, "#d8dee8", (x + (b / 2 - .06) * (1 if i % 2 == 0 else -1), .50, AZ + .328), m="chrom", rad=.007)
        if i in (2, 3): [box(b - .16, .012, .012, "#3c4152", (x, .14 + k * .030, AZ + .319), m="metall", rad=.003, seg=1) for k in range(6)]
    neon((-AW / 2, AY - .094, AZ + .322), (AW / 2, AY - .094, AZ + .322), "#ff2a48", .008, 3.5); neon((-AW / 2, .045, AZ + .312), (AW / 2, .045, AZ + .312), "#8a5cff", .007, 2.6)

# ───────── drobiazgi ─────────
def kabel(P, f="#14151b", q=.010): rohr(P, q, f, m="gummi", k=7)
def playbutton(x, y, z, metall_f, s=1.0):
    box(.34 * s, .42 * s, .030, "#101116", (x, y, z), m="lack", rad=.010); rahmen(x, y, .34 * s, .42 * s, z + .018, .020, metall_f, "gold" if metall_f == GOLD else "chrom")
    box(.21 * s, .150 * s, .022, metall_f, (x, y + .055 * s, z + .026), m="gold" if metall_f == GOLD else "chrom", rad=.035 * s, seg=4)
    flaeche(lambda u, v: (x - .028 * s + u * .075 * s, y + .055 * s + (v - .5) * .080 * s * (1 - u), z + .040), 4, 4, "#101116", "lack")
    box(.20 * s, .040 * s, .008, "#d8dce6", (x, y - .11 * s, z + .020), m="chrom", rad=.003)
def monitor(p, dy, bildname, w=.50):
    h = w * .5625
    with mit(p, (0, dy, 0)):
        box(.20, .014, .13, "#16181f", (0, .007, 0), m="lack", rad=.006); box(.035, .14, .025, "#16181f", (0, .08, -.02), m="metall", rad=.008)
        box(w + .025, h + .025, .028, "#0d0e13", (0, .11 + h / 2, 0), m="lack", rad=.008); aufkleber(bildname, w - .004, h - .004, (0, .11 + h / 2, .0165), st=1.0)
        neon((-w / 2 + .04, .11 + h / 2 - .06, -.035), (w / 2 - .04, .11 + h / 2 - .06, -.035), "#b04cff", .010, 3.0)
def tastatur(p, dy=0):
    F = ("#ff3b5c", "#ffb020", "#48e070", "#38c8ff", "#8a5cff", "#ff4fd0")
    with mit(p, (0, dy, 0)):
        box(.40, .022, .15, "#14161d", (0, .011, 0), m="lack", rad=.008)
        for j in range(4):
            for i in range(13): box(.024, .012, .026, "#262a36", (-.174 + i * .029, .027, -.052 + j * .034), m="plastik", rad=.004, seg=2); box(.022, .003, .022, F[(i // 2 + j) % 6], (-.174 + i * .029, .023, -.052 + j * .034), m="leucht:2.0", rad=0)
def maus(p, dy=0):
    with mit(p, (0, dy, 0)): ball(.040, "#16181f", (0, .018, 0), m="lack", s=(.8, .48, 1.35), sub=3); box(.006, .010, .022, "#38c8ff", (0, .036, -.020), m="leucht:3", rad=.002); torus(.033, .003, "#8a5cff", (0, .006, 0), (PI / 2, 0, 0), m="leucht:2.5", n=28, k=4)
def tisch(x, z, dy, seite):
    TH = .60
    with mit((x, 0, z), (0, dy, 0)):
        box(.78, .040, .48, "#15161d", (0, TH, 0), m="lack", rad=.016); neon((-.37, TH - .012, .244), (.37, TH - .012, .244), "#ff2a48" if seite < 0 else "#38c8ff", .006, 3.5)
        for a in (-.33, .33):
            for c in (-.18, .18): box(.035, TH - .02, .035, "#2a2e3a", (a, (TH - .02) / 2, c), m="metall", rad=.010)
        box(.66, .025, .025, "#2a2e3a", (0, .13, -.18), m="metall", rad=.006); box(.60, .004, .30, "#20222c", (0, TH + .022, .05), m="stoff", rad=.001)
        if seite < 0:
            monitor((-.04, TH + .02, -.11), .06, "chat_c", .52); tastatur((-.05, TH + .024, .10)); maus((.23, TH + .024, .11), -.2); dose("tropical", (-.31, TH + .02, .09), .19, .4, 26)
            with mit((.31, TH + .02, -.08)): dreh([(0, 0), (.045, 0), (.048, .11), (.042, .11), (.040, .012), (0, .012)], "#c01f2a", m="keramik", n=30); torus(.028, .008, "#c01f2a", (.058, .058, 0), m="keramik", n=20, k=7)
        else:
            monitor((.06, TH + .02, -.11), -.06, "cam_c", .50); mikro((-.28, TH + .02, -.02), .80, .1, arm=True); kopfhoerer((.26, TH + .085, .12), .80, (-.5, .3, 0)); controller((-.05, TH + .045, .13), .9, (0, .3, 0))
            [dose(q, (.34, TH + .02, -.16 + i * .12), .19, i * .5, 26) for i, q in enumerate(("raspberry", "blaubeere"))]
        for i in range(3): kabel([(-.1 + i * .09, TH - .02, -.22), (-.14 + i * .12, .34, -.27), (-.05 + i * .05, .03, -.24), (.2 * seite + i * .03, .012, -.42)])
def turnschuh(p, dy, f):
    with mit(p, (0, dy, 0)):
        box(.11, .035, .27, "#f4f2ec", (0, .018, 0), m="gummi", rad=.017, seg=4); ball(.062, f, (0, .056, .055), m="leder", s=(.85, .65, 1.35), sub=3); ball(.060, f, (0, .072, -.060), m="leder", s=(.85, 1.0, 1.1), sub=3); torus(.033, .009, "#1a1b20", (0, .125, -.065), (PI / 2, 0, 0), m="stoff", n=22, k=7)
        for i in range(4): neon((-.026, .098 - i * .006, .006 + i * .026), (.026, .098 - i * .006, .006 + i * .026), "#fffdf5", .0045, .4)
def pizzakarton(p, dy):
    with mit(p, (0, dy, 0)): box(.38, .045, .38, "#c99a60", (0, .023, 0), m="papier", rad=.008); tafel("PIZZA", .24, .09, (0, .047, .03), (-PI / 2, 0, 0), bg="#c01f2a", fg="#fff6e2")
def regal(x, z, dy):  # półki z puszkami, figurkami, książkami
    R = random.Random(int(x * 10) + 60)
    with mit((x, 0, z), (0, dy, 0)):
        for e in (-1, 1): box(.035, 2.05, .30, "#14161e", (e * .42, 1.025, 0), m="lack", rad=.012); neon((e * .42, .08, .157), (e * .42, 2.00, .157), "#b04cff" if x < 0 else "#38c8ff", .006, 3.0)
        box(.84, 2.05, .012, "#23263a", (0, 1.025, -.145), m="lack", rad=.002)
        for j, y in enumerate((.10, .58, 1.06, 1.54, 2.03)):
            box(.86, .032, .31, "#eef1f8", (0, y, 0), m="lack", rad=.009)
            if j < 4: neon((-.37, y + .44, .10), (.37, y + .44, .10), "#f4f8ff", .005, 2.6)
        for i in range(5): dose(i, (-.30 + i * .15, .596, .03), .26, .3 * i, 24); dose((i + 2) % 6, (-.30 + i * .15, 1.556, .03), .26, -.25 * i, 24)
        xx = -.36
        while xx < .10: b = R.uniform(.035, .065); h = R.uniform(.24, .34); box(b - .006, h, .20, R.choice(["#c01f2a", "#2f6ad0", "#f0b020", "#e8e4da", "#3a9a60"]), (xx + b / 2, 1.076 + h / 2, 0), m="papier", rad=.006); xx += b
        with mit((.26, 1.076, .02)): box(.11, .09, .09, "#ffd21f", (0, .09, 0), m="plastik", rad=.02); ball(.075, "#ffd21f", (0, .20, 0), m="plastik", sub=3); [ball(.012, "#15171c", (e * .028, .215, .068), m="lack", sub=2) for e in (-1, 1)]; [box(.035, .045, .06, "#1f4fb8", (e * .033, .022, .01), m="plastik", rad=.012) for e in (-1, 1)]
        controller((-.2, .19, .03), 1.1, (PI / 2 - .25, 0, 0)); kopfhoerer((.2, .17, .03), .95, (0, -.4, 0)); topf(-.24, 0, .35, 2.046); topf(.22, 0, .28, 2.046)

# ───────── scena ─────────
def studio14():
    R = random.Random(23)
    # podłoga i okrągła scena 1:1 z buehne14
    boden(12, 11, "#6d739a", "schach", (0, -.004, 2), .6); [box(.03, .004, 7.0, "#eaf3ff", (e * 3.2, .001, 1.4), m="leucht:2.4", rad=0) for e in (-1, 1)]
    zyl(1.62, .016, "#6a5fd0", (0, .006, -.1), m="stoff", n=80); torus(1.60, .013, "#4a7dff", (0, .016, -.1), (PI / 2, 0, 0), m="leucht:2.6", n=90, k=6); torus(1.2, .008, "#8a5cff", (0, .016, -.1), (PI / 2, 0, 0), m="leucht:1.6", n=80, k=5)
    marke_("creme", .66, (0, .0155, .78), (-PI / 2, 0, 0), st=.6)
    wand(12, 4.6, "#35468f", (0, 2.3, Z), m="putz"); [wand(11, 4.6, "#35468f", (e * 3.4, 2.3, 2), (0, -e * PI / 2, 0), m="putz") for e in (-1, 1)]; wand(12, 11, "#252c5c", (0, 4.4, 2), (PI / 2, 0, 0), m="putz"); box(12, .10, .05, "#15171d", (0, .05, Z + .03), m="lack"); box(12, .022, .022, "#5a7dff", (0, 4.30, Z + .05), m="leucht:3", rad=.003)
    akwarium()
    # nad akwarium: plakat, przyciski YouTube, czapki
    box(1.02, .39, .04, "#0d0e14", (0, 2.50, Z + .05), m="lack", rad=.014); aufkleber("poster_c", .98, .3675, (0, 2.50, Z + .073), st=.9); rahmen(0, 2.50, 1.04, .41, Z + .08, .016, "#ff2a48", "leucht:3")
    playbutton(-.72, 2.50, Z + .05, "#dfe4ee", .92); playbutton(.72, 2.50, Z + .05, GOLD, .92)
    for e in (-1, 1): kappenregal(*sorted((e * 1.10, e * 2.20)), (2.55, 2.93), Z, sd=2 + e)
    # góra ściany: plastry, logo, linie LED, sześciokąty na suficie
    wabe(-2.6, 3.34, Z + .03, .215, 17, 3, {(2, 0), (3, 1), (4, 0), (12, 0), (13, 1), (14, 0), (6, 2), (10, 2), (0, 1), (16, 1)}, "#4256a8", f2="#596cc4")
    with mit((0, 3.62, Z + .12)): zyl(.40, .05, "#0c0d13", (0, 0, 0), (PI / 2, 0, 0), m="lack", n=60); torus(.40, .015, "#ff2a48", (0, 0, .03), m="leucht:3.5", n=70, k=6); torus(.35, .007, "#5a9dff", (0, 0, .032), m="leucht:3", n=60, k=5); marke_("weiss", .50, (0, 0, .033), st=2.0)
    for e in (-1, 1):
        neon((e * .55, 4.12, Z + .06), (e * 2.6, 4.12, Z + .06), "#b04cff", .014); neon((e * 2.6, 4.12, Z + .06), (e * 3.3, 3.45, Z + .06), "#b04cff", .014); neon((e * 1.80, .12, Z + .05), (e * 1.80, 2.36, Z + .05), "#38a8ff", .016, 3.5); neon((e * 1.87, .12, Z + .05), (e * 1.87, 2.36, Z + .05), "#ff2a48", .008, 3.0)
    for i in range(7):
        for j in range(3): hexe((i - 3) * .62, 4.37, -1.7 + j * .72 + (i % 2) * .36, .36, st=2.6, q=.015, dreh_=(PI / 2, 0, 0))
    # rogi: regał i lodówka GÖNRGY
    regal(-2.36, Z + .28, .06); kuehlschrank((2.34, 0, Z + .36), .78, 2.10, .52, 4, 5, -.10)
    topf(-3.0, -1.55, 1.55, tf="#e8e2d6"); topf(2.98, -1.45, 1.3, tf="#2a2d38", art=1)
    # ściany boczne: koszulki, panele, linie LED, ekran
    for e in (-1, 1):
        with mit((e * 3.38, 0, -.6), (0, -e * PI / 2, 0)):
            wabe(-1.5, 2.70, .02, .21, 10, 4, {(1, 1), (2, 2), (5, 0), (6, 1), (8, 3), (4, 3)}, "#3d50a0", f2="#5265ba")
            for k, (f, g_, n) in enumerate((("#5b2ea6", "#ffc62e", "23"), ("#c4202c", "#ffffff", "8"), ("#17181d", "#ff3b3b", "1")) if e < 0 else (("#1f4fb8", "#ffffff", "30"), ("#f2f2ee", "#c8102e", "23"), ("#0f4d2a", "#ffc62e", "7"))):
                x = -.95 + k * .85; box(.66, .84, .03, "#e9edf2", (x, 1.95, .02), m="papier", rad=.010); rahmen(x, 1.95, .68, .86, .045, .040, "#101115", "lack"); trikot((x, 1.95, .075), f, g_, n, 1.0); neon((x - .28, 2.45, .09), (x + .28, 2.45, .09), "#f4f8ff", .008, 3.0)
            for k in range(3): neon((-2.2, .35 + k * .28, .02), (1.9, .55 + k * .28, .02), ("#ff2a48", "#8a5cff", "#38a8ff")[k], .012)
            box(1.7, .46, .42, "#161822", (0, .23, .23), m="lack", rad=.020); neon((-.82, .44, .445), (.82, .44, .445), "#8a5cff", .006)
            for i in range(7): dose(i % 6, (-.66 + i * .22, .46, .22), .24, i * .7, 20)
    # biurka, fotel
    tisch(-1.03, -1.10, .36, -1); tisch(1.03, -1.10, -.36, 1); zockerstuhl((1.02, 0, -1.72), -.42, "#ff2a48")
    rechner((-1.62, 0, -.98), .55)
    # podłoga wokół sceny (widać z góry w finale)
    for e in (-1, 1): neon((e * 2.95, .012, -1.9), (e * 2.95, .012, 3.6), "#8a5cff" if e < 0 else "#38a8ff", .012)
    for x, z, dy, f in ((-1.95, .55, .5, "#c01f2a"), (-2.12, .66, .9, "#c01f2a"), (2.05, 1.25, -.7, "#20222a"), (2.22, 1.12, -1.1, "#20222a")): turnschuh((x, 0, z), dy, f)
    pizzakarton((1.95, 0, .10), .4); pizzakarton((1.98, .047, .13), -.15); eiskiste((-2.15, 0, -.28), .45)
    for i, (x, z) in enumerate(((1.75, -.45), (1.90, -.55), (-1.85, 1.35), (-2.4, 1.9), (2.55, .75), (1.7, 1.95), (-1.55, 1.95))): dose(i % 6, (x, 0, z), .22, i * 1.3, 24)
    for i, (x, z, a) in enumerate(((-1.68, 1.05, .4), (1.78, .62, 2.1), (-2.5, .9, 1.2))):
        with mit((x, .035, z), (0, a, 0)): dose((i * 2) % 6, (0, 0, 0), .22, 0, 24, (0, 0, PI / 2))
    for x, z, f in ((2.55, -.55, "#c01f2a"), (-2.65, 1.45, "#4a3ab0")): ball(.36, f, (x, .19, z), m="stoff", s=(1.1, .55, 1.0), sub=4, rau=.05, seed=4)
    for x, z, a in ((2.35, 1.85, .7), (2.62, 2.0, -.3)):
        with mit((x, .075, z), (0, a, 0)): zyl(.016, .26, "#c9ced8", (0, 0, 0), (0, 0, PI / 2), m="chrom", n=14); [zyl(.072, .06, "#17181f", (e * .12, 0, 0), (0, 0, PI / 2), m="gummi", n=8, fase=.012) for e in (-1, 1)]
    for x, z, dy in ((-2.85, .2, .9), (2.9, 1.55, -.9)):
        with mit((x, 0, z), (0, dy, 0)): box(.30, .62, .28, "#14161d", (0, .31, 0), m="lack", rad=.030); [(torus(q, .012, "#38a8ff", (0, y, .146), m="leucht:2.6", n=34, k=6), zyl(q * .85, .012, "#262a35", (0, y, .143), (PI / 2, 0, 0), m="gummi", n=30)) for q, y in ((.095, .20), (.055, .46))]
    for x, z, f in ((2.25, -.95, "#2b2f3d"), (-2.05, 2.5, "#8e1220")): box(.62, .012, .42, f, (x, .006, z), (0, x * .2, 0), m="stoff", rad=.005)
    kabel([(-1.7, .011, -1.2), (-1.95, .011, -.7), (-1.78, .011, -.1), (-2.2, .011, .25), (-2.9, .011, .2)]); kabel([(1.65, .011, -1.25), (2.1, .011, -.9), (1.82, .011, -.15), (2.4, .011, .4), (2.2, .011, .9)], "#c9ced8", .007); kabel([(-1.6, .011, -1.0), (-2.3, .011, -1.25), (-2.6, .011, -.7), (-2.9, .011, -.9)], "#c01f2a", .008)
    for e in (-1, 1):
        neon((e * .25, .006, 1.95), (e * 1.55, .006, 1.95), "#ff2a48", .008, 2.4); neon((e * 1.55, .006, 1.95), (e * 2.15, .006, 1.25), "#ff2a48", .008, 2.4); neon((e * .25, .006, 2.95), (e * 2.6, .006, 2.95), "#38a8ff", .008, 2.4)
        for k in range(6): hexe(e * (1.0 + (k % 3) * .52), .006, 2.25 + (k // 3) * .44 + (k % 2) * .08, .22, "#eaf3ff" if k % 2 else "#8a5cff", 2.2, .007, (PI / 2, 0, 0))
    box(.74, .010, .50, "#0d0e13", (0, .006, 2.42), m="stoff", rad=.004); marke_("weiss", .40, (0, .0125, 2.42), (-PI / 2, 0, 0), st=.6)
    controller((-.66, .02, 2.12), 1.2, (0, .7, 0)); kopfhoerer((.70, .06, 2.22), 1.1, (-PI / 2, 0, .6)); kabel([(-.66, .011, 2.08), (-.9, .011, 1.9), (-1.35, .011, 2.05), (-1.9, .011, 1.6), (-2.6, .011, 1.75)])
    for i, (x, z) in enumerate(((.55, 2.75), (-.55, 2.68), (1.35, 2.35), (-1.6, 2.6))): dose((i + 3) % 6, (x, 0, z), .22, i * 2.1, 24)
    with knoten("licht_a"): ball(.002, "#ffffff", (0, 4.2, -2), m="leucht:1", sub=1)

B.SZENEN["studio14"] = studio14
B.KAM["studio14"] = dict(k=[((0, 1.22, 2.85), (0, 1.17, 0), 33, {}), ((0, 1.30, 5.0), (0, 1.32, 0), 27, {}), ((0, 1.5, 7.0), (0, 1.80, 0), 34, {}), ((.3, 4.2, 3.0), (0, 0, .4), 66, {}), ((2.5, 1.7, 1.9), (-.7, 1.2, -1.9), 48, {}), ((-.95, 1.5, .1), (.15, 1.05, -2.2), 46, {})], key=(-2.6, 3.8, 4.2, 190, "#ffedd2"), fill=70, rim=170, welt=("#c9d6ff", .75))
_lin = B.lin; B.lin = lambda c: _lin("#17181d" if c == "#8f939c" else c)   # próba: figurka w czarnym, jak Monte
if __name__ == "__main__":
    ARG = " ".join(sys.argv[sys.argv.index("--") + 1:]).split() if "--" in sys.argv else []
    try:
        B.baue("studio14")
        if "bild" in ARG: B.probe("studio14")
    except Exception as e: print("Error studio14", repr(e)); traceback.print_exc(file=sys.stdout); sys.stdout.flush()
