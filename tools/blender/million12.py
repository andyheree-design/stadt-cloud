# E12 MILLION: stadion, armata, rekin, góra pieniędzy, salon Omy, rekwizyty → public/stadt/w12/<nazwa>.glb (m, y w górę, +z przód)
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelle12 as M
from modelle12 import box, dreh, zyl, ball, torus, rohr, mit, PI
import klein12 as K
from klein12 import glatt, malen
M.OHNE_BODEN = False; sin, cos = math.sin, math.cos
GOLD, ROT = "#ffc93c", "#e0303a"
def bogen(R, h, d, y, f, a0=-1.75, a1=1.75, n=30, m="putz", fn=None):  # łuk z klocków za areną (kąt 0 = −z)
    for i in range(n): a = a0 + (a1 - a0) * (i + .5) / n; w = R * (a1 - a0) / n * 1.012; box(w + d * .1, h, d, fn(i) if fn else f, (sin(a) * R, y, -cos(a) * R), (0, -a, 0), m=m, rad=.015, seg=1)
def stadion():
    dreh([(0, -.08), (24, -.08), (24, -.004), (0, -.004)], "#58bb4c", m="putz", n=64); [dreh([(r, -.004), (r + 1.0, -.004), (r + 1.0, .001), (r, .001)], "#6ccb5c", m="putz", n=64) for r in (3.6, 5.6)]
    zyl(3.3, .012, "#d92f3c", (0, .004, 0), m="stoff", n=72, fase=.004); torus(3.3, .055, GOLD, (0, .02, 0), (PI / 2, 0, 0), m="metall", n=80, k=10); torus(2.5, .03, "#ffffff", (0, .008, 0), (PI / 2, 0, 0), m="stoff", n=72, k=6)
    [box(.2, .008, .62, GOLD, (sin(i * PI * .4) * 1.0, .012, cos(i * PI * .4) * 1.0), (0, i * PI * .4, 0), m="metall", rad=.003, seg=1) for i in range(5)]
    bogen(7.7, 1.0, .22, .5, "#1f55d6", fn=lambda i: ("#1f55d6", "#2f6ff0")[i % 2], m="lack"); bogen(7.7, .09, .3, 1.04, GOLD, m="metall")
    F = ["#e8404a", "#3a86f2", "#ffc83a", "#45bf62", "#a566ee"]
    for k in range(8):
        R, h = 8.5 + k * 1.15, .95 + k * .62; bogen(R, h, 1.15, h / 2, "", fn=lambda i, k=k: F[(i // 3 + k // 3) % 5], n=33, m="lack"); bogen(R + .5, .34, .08, h + .17, "#f3f6ff", n=33, m="lack")
    bogen(18.6, 6.6, .4, 3.3, "#e9edf8", n=33); bogen(17.6, .3, 3.0, 7.6, "#f7f9ff", n=33, m="lack"); bogen(16.1, .5, .12, 7.5, ROT, n=33, fn=lambda i: (ROT, "#ffffff")[i % 2], m="lack")
    for i in range(23):
        a = -1.7 + i * 3.4 / 22; p = (sin(a) * 18.3, 7.7, -cos(a) * 18.3); zyl(.035, 1.7, "#e6e9f2", (p[0], 8.5, p[2]), m="metall", n=8); box(.95, .55, .02, F[i % 5], (p[0] + .5 * cos(a), 9.05, p[2] + .5 * sin(a)), (0, -a, .06), m="stoff", rad=.004, seg=1)
    for a in (-1.35, -.62, .62, 1.35):
        x, z = sin(a) * 16.2, -cos(a) * 16.2; rohr([(x, 5.5, z), (x, 12.2, z)], .16, "#8d96ab", m="metall", k=10)
        with mit((x * .985, 12.6, z * .985), (0, -a, 0)): box(2.6, 1.5, .22, "#3b4254", m="lack", rad=.05); [ball(.19, "#fffbe0", (-.95 + i * .475, -.42 + j * .42, .14), m="leucht", s=(1, 1, .5), sub=2) for i in range(5) for j in range(3)]
def anzeige():  # tablica wyników, napis dokłada film (z = 0,13)
    box(5.4, 2.5, .22, "#20263a", m="lack", rad=.12); box(4.9, 2.0, .04, "#0c1020", (0, 0, .11), m="lack", rad=.05); [rohr([(e * 1.9, -1.2, -.05), (e * 1.9, -4.4, -.05)], .11, "#8d96ab", m="metall") for e in (-1, 1)]
    P = [(-2.5 + i * .5, e * 1.13) for i in range(11) for e in (-1, 1)] + [(e * 2.58, -.75 + i * .5) for i in range(4) for e in (-1, 1)]; [ball(.075, ("#ffe36a", "#ff6a5a")[i % 2], (x, y, .12), m="leucht", sub=2) for i, (x, y) in enumerate(P)]
    [ball(.16, ROT, (e * 2.45, 1.34, 0), m="lack", sub=3) for e in (-1, 1)]
def lafette():  # koła i łoże; lufa osobno, oś obrotu lufy na y = 0,62
    for e in (-1, 1):
        with mit((e * .46, .44, 0), (0, PI / 2, 0)):
            torus(.4, .05, "#7a4a24", m="lackholz", n=44, k=12); torus(.445, .016, GOLD, m="metall", n=44, k=8); [box(.05, .74, .04, "#9a6230", (0, 0, 0), (0, 0, i * PI / 5), m="lackholz", rad=.01) for i in range(5)]; dreh([(0, -.08), (.1, -.08), (.11, -.02), (.11, .05), (.06, .09), (0, .09)], GOLD, r=(PI / 2, 0, 0), m="metall", n=28)
        rohr([(e * .3, .66, .1), (e * .28, .5, -.35), (e * .16, .14, -1.05)], .075, "#8a5228", m="lackholz", k=12)
    zyl(.05, .98, "#5a5f70", (0, .44, 0), (0, 0, PI / 2), m="metall"); box(.4, .1, .16, "#8a5228", (0, .14, -1.03), m="lackholz", rad=.03); zyl(.05, .66, GOLD, (0, .62, 0), (0, 0, PI / 2), m="metall")
def kanonenrohr():  # wylot w +y, oś obrotu w 0
    dreh([(0, -.52), (.06, -.5), (.09, -.44), (.05, -.39), (.22, -.36), (.33, -.22), (.36, 0), (.33, .5), (.3, 1.0), (.3, 1.12), (.38, 1.16), (.4, 1.24), (.38, 1.32), (.31, 1.32), (.28, 1.2), (.28, .3), (0, .26)], ROT, m="lack", n=56)
    [torus(q, .024, GOLD, (0, y, 0), (PI / 2, 0, 0), m="metall", n=50, k=8) for y, q in ((-.2, .335), (.14, .355), (.62, .325), (1.24, .398))]
    for i in range(6):
        a = i * PI / 3; [box(.028, .15, .012, GOLD, (sin(a) * .345, .38, cos(a) * .345), (0, a, j * PI * .4), m="metall", rad=.004, seg=1) for j in range(5)]
    rohr([(0, -.3, -.2), (.03, -.34, -.34), (-.02, -.3, -.42)], .014, "#d9c49a", m="stoff", k=8)
def geldberg():
    R = random.Random(4); dreh([(0, 1.36), (.35, 1.22), (.9, .8), (1.5, .36), (2.0, .04), (2.05, 0), (0, 0)], "#3f9a55", m="papier", n=40)
    for i in range(250):
        r = 2.02 * math.sqrt(R.random()); a = R.random() * 2 * PI; y = 1.42 * (1 - r / 2.12) ** 1.05 + .02; c = R.choice(["#58b96c", "#6cc97e", "#4aa95e", "#7ad08a"])
        with mit((sin(a) * r, y, cos(a) * r), ((R.random() - .5) * .7, R.random() * PI, (R.random() - .5) * .7)): box(.36, .1, .18, c, m="papier", rad=.008, seg=1); box(.07, .106, .186, "#fff3cf", m="papier", rad=.004, seg=1); box(.1, .004, .08, "#e9f7ea", (.11, .051, 0), m="papier", rad=.001, seg=1)
    for i in range(120): r = 2.35 * math.sqrt(R.random()); a = R.random() * 2 * PI; y = max(.012, 1.5 * (1 - r / 2.12)) + .03; zyl(.062, .016, GOLD, (sin(a) * r, y, cos(a) * r), ((R.random() - .5) * 1.1, 0, (R.random() - .5) * 1.1), m="metall", n=18, fase=.003)
    for e, h in ((-1, 9), (1, 14)): [zyl(.07, .02, ("#ffc93c", "#ffb52a")[i % 2], (e * 1.95 + sin(i * 2) * .008, .012 + i * .021, .75), m="metall", n=22, fase=.004) for i in range(h)]
HB, HW = "#5f86b8", "#f4f8ff"
def zahnreihe(n, R, Z, y, z0, h, dn):
    for i in range(n): a = ((i / (n - 1)) - .5) * 2.5; dreh([(.038, 0), (.026, h * .5), (0, h)], "#ffffff", (sin(a) * R, y, z0 + cos(a) * Z), (PI if dn else 0, 0, 0), m="keramik", n=10, winkel=70)
def hai():  # nos +z; żuchwa osobno (haikiefer, oś w (0, −0,14, 0,3))
    n = len(M.TEILE); rohr([(0, .05, -1.5), (0, .03, -1.05), (0, 0, -.5), (0, 0, .05), (0, .07, .5), (0, .15, .9), (0, .19, 1.2)], [.07, .2, .4, .5, .47, .33, .12], HB, m="keramik", k=28)
    ball(.2, HB, (0, .55, -.2), (-.5, 0, 0), m="keramik", s=(.26, 1.5, .95), sub=4); [ball(.2, HB, (e * .62, -.2, 0), (0, e * .3, e * -.45), m="keramik", s=(1.9, .2, .8), sub=4) for e in (-1, 1)]; ball(.17, HB, (0, .36, -1.56), (-.55, 0, 0), m="keramik", s=(.24, 2.1, .75), sub=4); ball(.14, HB, (0, -.18, -1.52), (.6, 0, 0), m="keramik", s=(.24, 1.7, .7), sub=4); glatt(n, .021, 5)
    malen(M.TEILE[-1], lambda x, y, z: "#c23a4c" if (y < -.02 and z > .3 and abs(x) < .4 and y > -.5 and z < 1.02) else HW if y < -.13 + max(0, z) * .16 else HB)
    ball(.3, "#d8495a", (0, -.03, .62), m="keramik", s=(1.12, .34, 1.35), sub=4); zahnreihe(15, .33, .44, -.03, .62, .15, True)
    for e in (-1, 1):
        ball(.1, "#ffffff", (e * .31, .32, .62), m="keramik", s=(.75, 1.1, 1), sub=4); ball(.052, "#0c0d12", (e * .375, .32, .66), m="keramik", s=(.55, 1.1, 1), sub=3); ball(.016, "#ffffff", (e * .405, .345, .68), m="leucht", sub=1); box(.05, .055, .27, "#3f6190", (e * .33, .435, .63), (.32, 0, e * .35), m="keramik", rad=.02)
        [box(.02, .22, .022, "#3f6190", (e * .485, .02, .12 - i * .09), (.15, 0, e * -.12), m="keramik", rad=.008, seg=2) for i in range(4)]; ball(.018, "#3f6190", (e * .09, .24, 1.23), m="keramik", sub=2)
def haikiefer():
    n = len(M.TEILE); ball(.3, HW, (0, -.1, .18), m="keramik", s=(1.18, .5, 1.1), sub=4); ball(.26, HW, (0, -.07, .46), m="keramik", s=(1.0, .46, 1.0), sub=4); glatt(n, .018, 4); ball(.27, "#ef6a78", (0, .01, .3), m="keramik", s=(1.05, .3, 1.35), sub=4); ball(.13, "#ff8f9a", (0, .07, .3), m="keramik", s=(1, .45, 1.8), sub=3); zahnreihe(13, .27, .4, .02, .3, .12, False)
def doener():  # leży w dłoni: środek w 0, otwarcie w górę
    n = len(M.TEILE); [ball(.2, "#dfa459", (0, -.01, e * .055), (e * .22, 0, 0), m="ton", s=(1.05, .78, .24), sub=4) for e in (-1, 1)]; ball(.18, "#d4974c", (0, -.09, 0), m="ton", s=(1.0, .42, .5), sub=4); glatt(n, .008, 3); R = random.Random(2)
    [box(.07 + R.random() * .05, .02, .045, R.choice(["#8a4a22", "#a45c2c", "#74391a"]), ((R.random() - .5) * .32, .1 + R.random() * .07, (R.random() - .5) * .1), (R.random() - .5, R.random() * 3, R.random() - .5), m="keramik", rad=.007, seg=2) for _ in range(34)]
    [ball(.05, ("#6cc24a", "#8ad85c")[i % 2], (-.16 + i * .04, .15 + .02 * sin(i * 3), .05 * cos(i * 2.2)), (i, i * 2, 0), m="blatt", s=(1.2, .16, .9), sub=2, rau=.2, seed=i) for i in range(9)]; [zyl(.045, .014, "#e23b30", (-.1 + i * .1, .17, .055 - (i % 2) * .09), (1.1, i, 0), m="keramik", n=22) for i in range(3)]; [torus(.035, .007, "#a44fae", (-.05 + i * .1, .18, -.03), (1.2, i, 0), m="keramik", n=20, k=6) for i in range(2)]
    rohr([(-.14, .19, .04), (-.05, .2, -.02), (.04, .195, .05), (.13, .19, 0)], .014, "#fffaf0", m="keramik", k=8); box(.36, .2, .15, "#f6f1e6", (0, -.12, 0), m="papier", rad=.05); box(.362, .05, .152, ROT, (0, -.1, 0), m="papier", rad=.01)
def handy(): box(.64, 1.24, .075, "#c9ced9", m="chrom", rad=.09, seg=6); box(.615, 1.215, .082, "#14161d", m="lack", rad=.085, seg=6); [box(.012, .12, .03, "#c9ced9", (.324, .25 - i * .17, 0), m="chrom", rad=.004) for i in range(2)]; box(.24, .25, .03, "#2a2e3a", (-.15, .43, -.045), m="lack", rad=.03); [zyl(.045, .02, "#0b0d14", (-.2 + i * .1, .47 - j * .09, -.062), (PI / 2, 0, 0), m="glas" if 0 else "lack", n=22) for i, j in ((0, 0), (1, 0), (0, 1))]
def sessel():  # siedzisko na y = 0,40
    L, D = "#8a4fc4", "#6d38a6"; box(.92, .22, .8, L, (0, .29, .02), m="stoff", rad=.07, seg=5); box(.72, .12, .7, "#a269d8", (0, .4, .06), m="stoff", rad=.055, seg=5); box(.86, .98, .2, L, (0, .82, -.36), (-.12, 0, 0), m="stoff", rad=.09, seg=6)
    for e in (-1, 1): box(.17, .42, .78, D, (e * .44, .48, .0), m="stoff", rad=.075, seg=5); ball(.14, L, (e * .42, 1.08, -.27), m="stoff", s=(.62, 1.5, 1.05), sub=4); [dreh([(.04, .02), (.05, .1), (.035, .2), (0, .2)], "#7a4a24", (e * .36, -.01, z), m="lackholz", n=18) for z in (-.28, .32)]
    [ball(.02, GOLD, (-.24 + i * .16, .72 + j * .24, -.245 - j * .03), m="metall", sub=2) for i in range(4) for j in range(3)]; box(.5, .012, .3, "#fff6e6", (0, 1.2, -.3), (1.3, 0, 0), m="stoff", rad=.004); [ball(.025, "#fff6e6", (-.24 + i * .06, 1.05, -.225), m="stoff", sub=2) for i in range(9)]
def strick():  # druty i początek szalika przed brzuchem
    for e in (-1, 1): rohr([(e * .2, -.05, .02), (e * -.06, .1, .05)], .009, "#ffb52a", m="lack", k=8); ball(.02, ROT, (e * .205, -.053, .02), m="lack", sub=2)
    [box(.2, .032, .03, (ROT, "#ffffff")[(i // 2) % 2], (0, .03 - i * .03, .06 + sin(i * .5) * .006), m="stoff", rad=.012, seg=3) for i in range(9)]
def schal():  # odcinek 0,3 m szalika leżący płasko, wzdłuż z
    [box(.24, .035, .032, (ROT, "#ffffff")[(i // 5) % 2], (0, .02, -.135 + i * .03), m="stoff", rad=.014, seg=3) for i in range(10)]
def wolle(): ball(.13, "#d02a34", (0, .13, 0), m="stoff", sub=4); [torus(.127, .012, (ROT, "#f0525a")[i % 2], (0, .13, 0), (i * .7, i * .45, 0), m="stoff", n=36, k=6) for i in range(9)]
def mikro(): dreh([(0, 0), (.17, 0), (.17, .02), (.05, .045), (0, .045)], "#2a2e3a", m="lack", n=36); zyl(.014, 1.0, "#c9ced9", (0, .52, 0), m="chrom", n=14); rohr([(0, 1.0, 0), (0, 1.04, .06)], .02, "#2a2e3a", m="lack"); ball(.058, "#9aa3b5", (0, 1.07, .09), m="metall", s=(1, 1, 1.1), sub=3); torus(.056, .009, GOLD, (0, 1.063, .075), (.35, 0, 0), m="metall", n=28, k=8)
def alarm(): dreh([(0, 0), (.15, 0), (.15, .05), (.12, .07), (0, .07)], "#2a2e3a", m="lack", n=32); dreh([(.11, .07), (.11, .17), (.08, .24), (0, .27)], "#ff2a2a", m="leucht", n=32)
def stueck():  # kawałek ciasta z tektury na talerzu
    dreh([(0, 0), (.2, 0), (.27, .025), (.275, .035), (.2, .018), (0, .018)], "#ffffff", m="keramik", n=44); import bmesh
    for k, (y, h, f, m) in enumerate(((.02, .05, "#b98a55", "karton"), (.07, .018, "#f3e6d0", "papier"), (.088, .05, "#b98a55", "karton"), (.138, .018, "#f3e6d0", "papier"), (.156, .05, "#a97845", "karton"))):
        bm = bmesh.new(); P = [(-.15, .13), (.15, .13), (0, -.17)]; u = [bm.verts.new((x, y, z)) for x, z in P]; o = [bm.verts.new((x, y + h, z)) for x, z in P]; bm.faces.new(o[::-1]); bm.faces.new(u); [bm.faces.new((u[i], o[i], o[(i + 1) % 3], u[(i + 1) % 3])) for i in range(3)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); M.neu(bm, m, f)
        if m == "karton": [zyl(.011, .012, "#6e4a26", (-.13 + i * .029, y + h / 2, .131), (PI / 2, 0, 0), m="karton", n=10, fase=.001) for i in range(10)]
    ball(.035, "#d8202c", (0, .235, .05), m="lack", sub=3); rohr([(0, .26, .05), (.02, .3, .04)], .004, "#4a7a2a", m="blatt", k=5)
def wz_boden(): [box(5.2, .06, .2, ("#c98f56", "#bd8249", "#d49a60")[i % 3], (0, -.035, -2.3 + i * .205), m="holz", rad=.006, seg=1) for i in range(25)]; zyl(1.35, .014, "#c23a4c", (0, .006, .3), m="stoff", n=60, fase=.004); torus(1.18, .02, "#ffe0a0", (0, .012, .3), (PI / 2, 0, 0), m="stoff", n=60, k=6); torus(.7, .02, "#ffe0a0", (0, .012, .3), (PI / 2, 0, 0), m="stoff", n=50, k=6)
def rahmen_(x, y, w, h, f, g=0): box(w, h, .05, "#c9973c", (x, y, .06), m="metall", rad=.015); box(w - .1, h - .1, .02, f, (x, y, .085), m="papier", rad=.003); ball(min(w, h) * .2, "#f2d2b0", (x, y + .01, .09), m="papier", s=(1, 1.1, .12), sub=3); ball(min(w, h) * .22, "#dcdce4", (x, y + min(w, h) * .13, .085), m="papier", s=(1.1, .7, .12), sub=3)
def wz_wand():  # tylna ściana 5,2 × 3
    box(5.2, 3.0, .1, "#f7dfae", (0, 1.5, 0), m="putz", rad=.01); [box(.1, 2.3, .012, "#efc98a", (-2.45 + i * .35, 1.75, .054), m="papier", rad=.003, seg=1) for i in range(15)]; box(5.2, .62, .06, "#8a5a34", (0, .31, .05), m="lackholz", rad=.012); box(5.2, .06, .1, "#a56f42", (0, .64, .06), m="lackholz", rad=.015); [box(.7, .4, .02, "#9a673c", (-2.2 + i * .88, .32, .085), m="lackholz", rad=.02) for i in range(6)]
    [rahmen_(*q) for q in ((-1.75, 2.1, .62, .74, "#7fb8e8"), (-1.0, 2.35, .48, .48, "#a9d68c"), (-1.05, 1.72, .5, .56, "#f0b0c0"), (1.95, 2.2, .6, .7, "#ffd98a"))]
    with mit((.85, 1.95, .05)): box(1.15, 1.25, .06, "#ffffff", m="lackholz", rad=.02); box(1.0, 1.1, .02, "#8ed0ff", (0, 0, .03), m="lack", rad=.01); box(.05, 1.1, .05, "#ffffff", (0, 0, .045), m="lackholz", rad=.008); box(1.0, .05, .05, "#ffffff", (0, .1, .045), m="lackholz", rad=.008); [box(.3, 1.4, .05, "#e8506a", (e * .6, -.02, .09), (0, 0, e * .05), m="stoff", rad=.03) for e in (-1, 1)]; rohr([(-.85, .72, .1), (.85, .72, .1)], .022, "#c9973c", m="metall")
def wz_schrank():  # witryna z pucharami „ungeschlagen”
    box(1.5, .1, .5, "#7a4a2a", (0, .05, 0), m="lackholz", rad=.02); [box(.06, 2.0, .46, "#8a5a34", (e * .72, 1.05, 0), m="lackholz", rad=.012) for e in (-1, 1)]; box(1.44, 1.95, .03, "#6e4326", (0, 1.05, -.21), m="lackholz", rad=.005); box(1.6, .1, .54, "#7a4a2a", (0, 2.08, 0), m="lackholz", rad=.025); [box(1.4, .035, .42, "#a56f42", (0, y, 0), m="lackholz", rad=.006) for y in (.6, 1.12, 1.62)]
    for j, y in enumerate((.12, .62, 1.14, 1.64)):
        for i in range(4):
            with mit((-.51 + i * .34, y, .04)): s = .8 + ((i * 7 + j * 3) % 4) * .07; dreh([(0, 0), (.075 * s, 0), (.075 * s, .05), (.02, .07), (.018, .13), (.05 * s, .17), (.095 * s, .27 * s), (.1 * s, .33 * s), (.085 * s, .33 * s), (.03, .2), (0, .2)], (GOLD, "#dfe4ec", GOLD, "#e0975a")[(i + j) % 4], m="metall", n=26); [torus(.045 * s, .009, GOLD, (e * .105 * s, .26 * s, 0), m="metall", n=20, k=6) for e in (-1, 1)]
def wz_lampe(): dreh([(0, 0), (.18, 0), (.18, .03), (.03, .05), (.022, 1.4), (0, 1.4)], "#c9973c", m="metall", n=32); dreh([(.3, 1.3), (.17, 1.68), (.16, 1.68), (.285, 1.3)], "#ffe9b0", m="leucht", n=36); [ball(.02, ROT, (sin(i * PI / 7) * .3, 1.28, cos(i * PI / 7) * .3), m="stoff", sub=2) for i in range(14)]
def wz_decke():  # sufit z belkami i ściany boczne salonu
    box(5.4, .1, 6.2, "#fff4dc", (0, 3.05, .95), m="putz", rad=.01); [box(.2, .2, 6.0, "#8a5a34", (-2.0 + i, 2.93, .95), m="lackholz", rad=.02) for i in range(5)]
    for e in (-1, 1):
        box(.1, 3.0, 6.0, "#f7dfae", (e * 2.62, 1.5, 1), m="putz", rad=.01); box(.06, .62, 6.0, "#8a5a34", (e * 2.55, .31, 1), m="lackholz", rad=.012); box(.1, .06, 6.0, "#a56f42", (e * 2.55, .64, 1), m="lackholz", rad=.015); [box(.012, 2.2, .1, "#efc98a", (e * 2.565, 1.78, -1.7 + i * .35), m="papier", rad=.003, seg=1) for i in range(14)]
def schein(): box(.26, .006, .13, "#63c678", m="papier", rad=.002, seg=1); box(.05, .008, .132, "#fff3cf", m="papier", rad=.001, seg=1); zyl(.032, .009, "#d9f5dc", (.075, 0, 0), m="papier", n=18, fase=.001); zyl(.032, .009, "#d9f5dc", (-.075, 0, 0), m="papier", n=18, fase=.001)
def traene(): dreh([(0, -.2), (.12, -.16), (.17, -.04), (.13, .08), (.05, .22), (0, .32)], "#7fd0ff", m="lack", n=24)
def scholle():  # wyrwana ziemia pod lecącym stadionem
    R = random.Random(3); dreh([(23.6, 0), (22.8, -1.0), (17, -2.0), (9, -2.9), (3, -3.6), (0, -3.8)][::-1], "#8a5a3a", m="stein", n=60)
    for i in range(150): a = R.random() * 6.28; r = 3 + 19.5 * math.sqrt(R.random()); ball(.7 + R.random() * 1.2, R.choice(["#7c4f32", "#96653f", "#6b4229", "#a3907c"]), (cos(a) * r, -.6 - 2.8 * (1 - r / 23.6), sin(a) * r), (i, i, 0), m="stein", s=(1, .7, 1), sub=2, rau=.12, seed=i)
def truemmer():  # krater po domu: gruz, cegły, belki
    R = random.Random(8); dreh([(0, .0), (1.5, .015), (2.0, .16), (2.5, .1), (3.0, 0), (0, -.02)], "#7a6a5c", m="stein", n=48)
    for i in range(90): a = R.random() * 2 * PI; r = 1.7 + R.random() * 1.3; q = R.random(); box(.24, .11, .12, R.choice(["#c4573c", "#b04a32", "#d8694a"]), (sin(a) * r, .1 + q * .12, cos(a) * r), (R.random() * 2, R.random() * 3, R.random()), m="stein", rad=.012, seg=1) if i % 4 else box(.09, .09, .5 + q * .5, "#8a5a34", (sin(a) * r, .14 + q * .1, cos(a) * r), (R.random() * .8, R.random() * 3, 0), m="holz", rad=.01, seg=1)
M.MOD.clear(); M.MOD.update({n: globals()[n] for n in "stadion anzeige lafette kanonenrohr geldberg hai haikiefer doener handy sessel strick schal wolle mikro alarm stueck schein traene scholle wz_decke wz_boden wz_wand wz_schrank wz_lampe truemmer".split()})
if __name__ == "__main__": M.alle()
