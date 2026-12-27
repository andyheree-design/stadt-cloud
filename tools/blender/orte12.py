# E12 MILLION: miejsca rund (plaża, wesołe miasteczko, boisko, dach, ogród) → public/stadt/w12/ort_<nazwa>.glb (m, y w górę, kamera od +z)
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import million12 as Q
from million12 import M, box, dreh, zyl, ball, torus, rohr, mit, PI, GOLD, ROT, sin, cos
B5 = ["#e8404a", "#3a86f2", "#ffc83a", "#45bf62", "#a566ee"]
def zaun(z, x0, x1, n, f, h=.7, r=0):
    [box(.1, h, .04, f, (x0 + (x1 - x0) * i / (n - 1), h / 2, z), m="lackholz", rad=.015, seg=1) for i in range(n)]; [box(abs(x1 - x0) + .1, .06, .03, f, ((x0 + x1) / 2, y * h, z - .03), m="lackholz", rad=.01, seg=1) for y in (.3, .75)]
def palme(x, z, h, a):
    p = [(x + a * (i / 8) ** 2, h * i / 8, z) for i in range(9)]; [rohr([p[i], p[i + 1]], .13 - .007 * i, ("#a8743c", "#94632f")[i % 2], m="rinde", k=10) for i in range(8)]; t = p[-1]
    for i in range(9):
        w = i * 2 * PI / 9 + x; P = [(t[0] + cos(w) * 1.5 * s, t[1] + .5 * s - 1.25 * s * s, t[2] + sin(w) * 1.5 * s) for s in (0, .25, .5, .75, 1)]; rohr(P, .025, "#3a8f3c", m="blatt", k=6)
        for j in range(1, 9):
            s = j / 8; q = (t[0] + cos(w) * 1.5 * s, t[1] + .5 * s - 1.25 * s * s, t[2] + sin(w) * 1.5 * s); [box(.15, .02, .62 * (1.12 - s * .6), ("#4bb04a", "#5cc454")[j % 2], (q[0] - sin(w) * e * .24, q[1] - .08, q[2] + cos(w) * e * .24), (e * .4, -w, 0), m="blatt", rad=.004, seg=1) for e in (-1, 1)]
    [ball(.1, "#7a4a24", (t[0] + .13 * cos(i * 2.1), t[1] - .08, t[2] + .13 * sin(i * 2.1)), m="keramik", sub=3) for i in range(3)]
def ort_strand():
    R = random.Random(5); box(30, .3, 13, "#ffe2a0", (0, -.17, 3.0), m="putz", rad=.1); [box(9, .05, .5, "#ffeab8", (-6 + i * 4, -.03, -1.8 + (i % 2) * 2.6), (0, .1 * (-1) ** i, 0), m="putz", rad=.02) for i in range(4)]; box(160, .05, 90, "#1fb4e8", (0, -.09, -48), m="lack", rad=.01, seg=1); [box(16 + i * 3, .03, .16 + .03 * i, "#f4fdff", ((i % 2) * 1.5, -.045 + .004 * i, -4.2 - i * 1.5), (0, .03 * (-1) ** i, 0), m="putz", rad=.014, seg=1) for i in range(6)]
    palme(-2.7, -1.6, 4.4, .7); palme(2.9, -2.3, 5.0, -.8); palme(-4.6, -3.0, 3.7, -.6)
    for x, z, c in ((-1.95, -.6, 0), (2.15, -.9, 1)):  # parasol i leżak
        zyl(.03, 2.0, "#ffffff", (x, 1.0, z), m="metall", n=12)
        for i in range(8):
            with mit((x, 2.02, z), (0, i * PI / 4, 0)): box(.62, .025, .8, (B5[c], "#ffffff")[i % 2], (0, -.12, .42), (.32, 0, 0), m="stoff", rad=.01, seg=1)
        ball(.05, GOLD, (x, 2.1, z), m="metall", sub=2); box(.5, .05, 1.1, B5[c + 2], (x + .15, .25, z + .55), m="stoff", rad=.02); box(.5, .05, .6, B5[c + 2], (x + .15, .46, z - .1), (-.9, 0, 0), m="stoff", rad=.02); [zyl(.02, .25, "#e8b06a", (x + .15 + e * .2, .12, z + .55 + g * .45), m="holz", n=8) for e in (-1, 1) for g in (-1, 1)]
    with mit((-1.2, 0, .55)): [dreh([(.17, 0), (.15, .24), (0, .24)], "#ecca82", (px, 0, pz), m="putz", n=20) for px, pz in ((-.28, 0), (.28, 0), (0, -.2))]; box(.55, .18, .12, "#ecca82", (0, .09, 0), m="putz", rad=.01); rohr([(0, .24, -.2), (0, .5, -.2)], .01, "#8a5a34", m="holz", k=6); box(.16, .1, .01, ROT, (.09, .45, -.2), m="stoff", rad=.003)
    for i in range(26): a, r = R.random() * 6.28, 1.2 + R.random() * 3.5; ball(.035 + R.random() * .03, R.choice(["#ffffff", "#ffc0b0", "#ffe6c0"]), (cos(a) * r, 0, sin(a) * r * .6 + .6), m="keramik", s=(1, .4, .8), sub=2)
    with mit((3.9, .05, -7)): box(2.6, .5, 1.0, ROT, (0, .2, 0), m="lack", rad=.2); box(1.2, .5, .7, "#ffffff", (.2, .65, 0), m="lack", rad=.08); rohr([(-.2, .8, 0), (-.2, 3.0, 0)], .04, "#8a5a34", m="holz"); [box(.02 + .15 * (9 - i), .2, .02, "#ffffff", (-.1 + .075 * (9 - i), 1.05 + i * .2, 0), m="stoff", rad=.004, seg=1) for i in range(9)]
def ort_kirmes():
    dreh([(0, -.2), (16, -.2), (16, -.02), (0, -.02)], "#e9b98a", m="putz", n=60); [box(.96, .016, .96, ("#f6d2a6", "#eab27c")[(i + j) % 2], (-5 + i, -.012, -5.5 + j), m="stein", rad=.02, seg=1) for i in range(11) for j in range(11)]
    with mit((0, 0, -4.6)):  # karuzela
        zyl(1.75, .22, ROT, (0, .11, 0), m="lack", n=56); torus(1.75, .05, GOLD, (0, .22, 0), (PI / 2, 0, 0), m="metall", n=60, k=8); zyl(.4, 2.4, "#fff3d0", (0, 1.4, 0), m="lack", n=32)
        for i in range(16):
            with mit((0, 2.6, 0), (0, i * PI / 8, 0)): box(.74, .05, 1.95, (ROT, "#ffffff")[i % 2], (0, .3, .93), (.36, 0, 0), m="stoff", rad=.015, seg=1); ball(.07, "#ffe36a", (0, -.05, 1.86), m="leucht", sub=2)
        ball(.16, GOLD, (0, 3.3, 0), m="metall", sub=3)
        for i in range(8):
            a = i * PI / 4; x, z = cos(a) * 1.3, sin(a) * 1.3; zyl(.022, 2.2, GOLD, (x, 1.3, z), m="metall", n=10); y = .85 + .2 * (i % 2)
            with mit((x, y, z), (0, -a, 0)): ball(.2, "#ffffff", m="lack", s=(.7, .8, 1.35), sub=3); ball(.1, "#ffffff", (0, .26, .27), m="lack", s=(.8, 1.4, 1), sub=3); box(.18, .06, .2, B5[i % 5], (0, .16, -.02), m="stoff", rad=.02); [zyl(.03, .26, "#ffffff", (e * .08, -.24, g * .17), m="lack", n=8) for e in (-1, 1) for g in (-1, 1)]; ball(.06, B5[i % 5], (0, .3, .15), m="fell", s=(.5, 1.6, 1), sub=2)
    for x, z, r, c in ((-3.1, -.9, .75, 0), (3.1, -1.1, -.75, 1), (-3.7, -4.6, .5, 3), (3.8, -4.8, -.5, 4)):  # budki
        with mit((x, 0, z), (0, r, 0)):
            box(2.1, .95, .8, B5[c], (0, .48, 0), m="lackholz", rad=.03); box(2.3, .07, 1.0, "#ffe6b0", (0, .98, .05), m="lackholz", rad=.02); box(2.1, 1.3, .06, "#fff3d6", (0, 1.6, -.4), m="lackholz", rad=.01); [box(.07, 1.35, .07, "#ffffff", (e * 1.0, 1.6, .38), m="lackholz", rad=.01) for e in (-1, 1)]
            [box(.29, .05, 1.25, (B5[c], "#ffffff")[i % 2], (-1.02 + i * .29, 2.36, .08), (.24, 0, 0), m="markise", rad=.015, seg=1) for i in range(8)]; [ball(.055, ("#ffe36a", "#ff8a7a")[i % 2], (-1.05 + i * .23, 2.18, .72), m="leucht", sub=2) for i in range(10)]
            [ball(.13, B5[(i + c) % 5], (-.8 + i * .32, 1.55 + .3 * (i % 2), -.3), m="fell", s=(1, 1.15, .8), sub=3) for i in range(6)]
def ort_schulhof():
    box(24, .1, 24, "#7f8aa3", (0, -.07, -4), m="stein", rad=.01, seg=1); [box(.07, .006, 6.6, "#ffffff", (e * 2.6, -.016, -1.4), m="putz", rad=.002, seg=1) for e in (-1, 1)]; torus(1.1, .035, "#ffffff", (0, -.02, .7), (PI / 2, 0, 0), m="putz", n=60, k=6); [box(.55, .006, .55, B5[i % 5], (-2.1, -.016, 1.6 - i * .6), m="putz", rad=.01, seg=1) for i in range(6)]
    with mit((0, 0, -6.2)):  # szkoła
        box(11, 5.4, 1.4, "#d8694a", (0, 2.7, -.7), m="backstein", rad=.03); box(11.3, .3, 1.8, "#fff3dc", (0, 5.5, -.7), m="putz", rad=.05); box(2.5, 1.1, 1.6, "#d8694a", (0, 6.1, -.7), m="backstein", rad=.03); zyl(.42, .1, "#ffffff", (0, 6.15, .13), (PI / 2, 0, 0), m="lack", n=40); torus(.42, .05, GOLD, (0, 6.15, .17), (0, 0, 0), m="metall", n=40, k=8); box(.05, .3, .03, "#222222", (0, 6.27, .2), m="lack", rad=.005); box(.24, .05, .03, "#222222", (.1, 6.15, .2), m="lack", rad=.005)
        for j in range(2):
            for i in range(6):
                x = -4.6 + i * 1.84
                if j == 0 and i in (2, 3): continue
                with mit((x, 1.5 + j * 2.3, .02)): box(1.2, 1.5, .1, "#fff3dc", m="lackholz", rad=.03); box(1.02, 1.32, .06, "#8fd3ff", (0, 0, .04), m="scheibe", rad=.01); box(.05, 1.32, .05, "#fff3dc", (0, 0, .07), m="lackholz", rad=.005); [ball(.09, B5[(i + k) % 5], (-.3 + k * .3, -.45, .09), m="papier", s=(1, 1, .2), sub=2) for k in range(3)]
        box(2.1, 2.5, .12, "#fff3dc", (0, 1.25, .04), m="lackholz", rad=.03); [box(.88, 2.25, .08, "#2f6ff0", (e * .46, 1.13, .1), m="lack", rad=.02) for e in (-1, 1)]; [ball(.05, GOLD, (e * .1, 1.1, .17), m="metall", sub=2) for e in (-1, 1)]; [box(2.8 + k * .4, .16, .5, "#cfd5e2", (0, .24 - k * .16, .3 + k * .25), m="stein", rad=.02) for k in range(2)]
    for e in (-1, 1):  # kosze
        with mit((e * 2.9, 0, -2.2), (0, -e * .55, 0)): rohr([(0, 0, 0), (0, 2.9, 0), (0, 3.15, .4)], .06, "#5a6378", m="metall"); box(1.25, .85, .06, "#ffffff", (0, 3.2, .45), m="lack", rad=.03); box(.5, .36, .02, ROT, (0, 3.08, .485), m="lack", rad=.01); box(.42, .28, .03, "#ffffff", (0, 3.08, .488), m="lack", rad=.01); torus(.24, .022, "#ff7a2a", (0, 2.92, .74), (PI / 2, 0, 0), m="metall", n=32, k=8); [rohr([(cos(i * PI / 5) * .235, 2.92, .74 + sin(i * PI / 5) * .235), (cos(i * PI / 5 + .3) * .14, 2.55, .74 + sin(i * PI / 5 + .3) * .14)], .008, "#ffffff", m="stoff", k=4) for i in range(10)]
    with mit((-2.4, 0, .1), (0, .6, 0)): [box(1.3, .06, .3, "#e8b06a", (0, .42 + k * .3, -.12 * k), (k * .9, 0, 0), m="holz", rad=.02) for k in range(2)]; [box(.07, .42, .3, "#5a6378", (e * .5, .21, 0), m="metall", rad=.01) for e in (-1, 1)]
    [box(.34, .42, .22, B5[i], (1.75 + i * .36, .21, -1.0 + .1 * (i % 2)), (0, i * .5, .06 * (i - 1)), m="stoff", rad=.07) for i in range(3)]
def ort_dach():
    box(6.4, .3, 6.0, "#c96a4c", (0, -.17, -.6), m="ziegel", rad=.02); [box(6.6, .5, .26, "#f3e6cf", (0, .23, -3.6), m="putz", rad=.04)]; [box(.26, .5, 6.2, "#f3e6cf", (e * 3.2, .23, -.6), m="putz", rad=.04) for e in (-1, 1)]; box(6.0, 9, 5.6, "#e8cfa4", (0, -4.8, -.6), m="putz", rad=.03)
    with mit((-2.2, 0, -2.4)): box(.9, 1.7, .7, "#c4573c", (0, .85, 0), m="backstein", rad=.02); box(1.05, .14, .85, "#f3e6cf", (0, 1.75, 0), m="putz", rad=.03); [zyl(.12, .4, "#a8472e", (e * .22, 2.0, 0), m="ton", n=20) for e in (-1, 1)]
    with mit((2.1, 0, -2.3)): [rohr([(cos(a) * .55, 0, sin(a) * .55), (cos(a) * .5, 1.3, sin(a) * .5)], .05, "#8a5a34", m="holz") for a in (.8, 2.35, 3.9, 5.5)]; [box(.3, 1.5, .06, ("#a9713f", "#97622f")[i % 2], (sin(i * PI / 8) * .72, 2.05, cos(i * PI / 8) * .72), (0, i * PI / 8, 0), m="holz", rad=.01, seg=1) for i in range(16)]; [torus(.755, .025, "#6b7488", (0, y, 0), (PI / 2, 0, 0), m="metall", n=44, k=6) for y in (1.5, 2.05, 2.6)]; dreh([(.9, 2.78), (0, 3.4), (0, 2.78)], "#3f6fd8", m="ziegel", n=40)
    with mit((.6, 0, -3.0)): rohr([(0, 0, 0), (0, 2.6, 0)], .03, "#aab2c4", m="metall"); [rohr([(-.5 + .05 * i, 1.7 + i * .2, 0), (.5 - .05 * i, 1.7 + i * .2, 0)], .015, "#aab2c4", m="metall", k=6) for i in range(5)]
    rohr([(-3.0, 1.9, -1.2), (-1, 1.72, -1.5), (1, 1.72, -1.5), (3.0, 1.9, -1.2)], .012, "#ffffff", m="stoff", k=6); [box(.42, .5, .02, B5[i], (-1.9 + i * .95, 1.46, -1.45), (0, 0, .05 * (-1) ** i), m="stoff", rad=.008) for i in range(5)]; [rohr([(e * 3.0, 0, -1.2), (e * 3.0, 1.95, -1.2)], .04, "#8a5a34", m="holz") for e in (-1, 1)]
    [(dreh([(0, 0), (.15, 0), (.2, .3), (.17, .3), (.15, .26), (0, .26)], "#c96a4c", (x, 0, z), m="ton", n=24), [ball(.13, ("#55b04a", "#6cc65c")[i % 2], (x + sin(i * 2) * .11, .42 + .07 * (i % 3), z + cos(i * 2) * .11), m="blatt", rau=.1, seed=i, sub=2) for i in range(6)], [ball(.045, ROT, (x + sin(i * 2.4) * .18, .5 + .05 * i, z + .12), m="lack", sub=2) for i in range(3)]) for x, z in ((-2.75, .9), (2.75, .7), (-2.7, -.4))]
def ort_garten():
    dreh([(0, -.2), (60, -.2), (60, -.03), (0, -.03)], "#62bf50", m="putz", n=64); [zyl(.24 - .02 * (i % 3), .05, "#d9d2c4", (.12 * (-1) ** i, -.01, 2.9 - i * .52), m="stein", n=18) for i in range(4)]
    zaun(-3.0, -4.6, 4.6, 27, "#ffffff"); R = random.Random(9)
    for x, z in ((-2.5, -1.0), (2.6, -1.3)):  # grządki
        box(1.3, .16, .8, "#8a5a34", (x, .06, z), m="holz", rad=.03); box(1.18, .1, .68, "#5c3a22", (x, .12, z), m="ton", rad=.03)
        for i in range(12):
            a, b = x - .5 + (i % 6) * .2, z + (-.18, .18)[i // 6]; h = .25 + R.random() * .2; rohr([(a, .15, b), (a + .02, .15 + h, b)], .012, "#3f9440", m="blatt", k=5); [ball(.05, B5[i % 5], (a + .02 + cos(k * 1.256) * .055, .16 + h, b + sin(k * 1.256) * .055), m="blatt", s=(1, .5, 1), sub=2) for k in range(5)]; ball(.038, GOLD, (a + .02, .18 + h, b), m="blatt", sub=2)
    for i in range(130): a, r = R.random() * 6.28, 1.9 + R.random() * 5; box(.018, .14, .018, "#7ad466", (cos(a) * r, .03, sin(a) * r * .7 - .6), (R.random() * .5, a, R.random() * .5), m="blatt", rad=.004, seg=1)
    with mit((-1.75, 0, -2.4)): dreh([(0, 0), (.13, 0), (.16, .12), (.1, .3), (0, .3)], "#3a6fd8", m="keramik", n=26); ball(.12, "#f2c39a", (0, .38, 0), m="keramik", sub=3); dreh([(.14, .43), (.08, .6), (0, .82)], ROT, m="keramik", n=26); ball(.09, "#ffffff", (0, .31, .08), m="keramik", s=(1, 1.3, .6), sub=3)
def ort_brett():  # szkolny plac i dach mają puste niebo: transparent z chorągiewkami
    rohr([(-3, .3, 0), (-1.5, .05, 0), (0, 0, 0), (1.5, .05, 0), (3, .3, 0)], .012, "#ffffff", m="stoff", k=6); [box(.24, .24, .012, B5[i % 5], (-2.8 + i * .4, .04 + .029 * (abs(i - 7) * .4) ** 2 - .12, 0), (0, 0, PI / 4), m="stoff", rad=.005, seg=1) for i in range(15)]
M.MOD.clear(); M.MOD.update({n: globals()[n] for n in "ort_strand ort_kirmes ort_schulhof ort_dach ort_garten ort_brett".split()})
if __name__ == "__main__": M.alle()
