# E13 RONALDO: rekwizyty i miejsca na nosie → public/stadt/w12/<nazwa>.glb (m, y w górę, przód +z)
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import million12 as Q
from modelle12 import neu, TEILE
from million12 import M, box, dreh, zyl, ball, torus, rohr, mit, PI, GOLD, ROT, sin, cos
B5 = ["#e8404a", "#3a86f2", "#ffc83a", "#45bf62", "#a566ee"]; HAUT = ["#e09a6c", "#d98d60", "#cf7f55"]; W = "#ffffff"
def tor():  # bramka 3,6 × 1,9 m
    [rohr(p, .06, W, m="lack", k=14) for p in ([(-1.8, 0, 0), (-1.8, 1.9, 0)], [(1.8, 0, 0), (1.8, 1.9, 0)], [(-1.8, 1.9, 0), (1.8, 1.9, 0)])]; [ball(.075, W, (e * 1.8, 1.9, 0), m="lack", sub=3) for e in (-1, 1)]
    [rohr([(e * 1.8, 1.9, 0), (e * 1.75, 1.8, -.6), (e * 1.7, 0, -1.3)], .03, "#dfe6ee", m="lack", k=8) for e in (-1, 1)]; rohr([(-1.7, 0, -1.3), (1.7, 0, -1.3)], .03, "#dfe6ee", m="lack", k=8)
    P = lambda a, b: (a, 1.9 - .1 * b * 2 if b < .5 else 1.8 * (1 - (b - .5) * 2), -.6 * b * 2 if b < .5 else -.6 - .7 * (b - .5) * 2)
    [rohr([P(-1.75 + 3.5 * i / 16, b / 8) for b in range(9)], .009, "#f6f9ff", m="stoff", k=5) for i in range(17)]; [rohr([P(a, j / 12) for a in (-1.75, 1.75)], .009, "#f6f9ff", m="stoff", k=5) for j in range(1, 12)]
    [rohr([(e * 1.78, y, 0), (e * 1.74, y, -.6 - .7 * (1 - y / 1.8))], .009, "#f6f9ff", m="stoff", k=5) for e in (-1, 1) for y in (.35, .7, 1.05, 1.4, 1.75)]
def rasen():  # boisko: pasy, linie, bandy, maszty
    [box(44, .3, 3, ("#4cb648", "#5fca58")[i % 2], (0, -.15, 9 - i * 3), m="putz", rad=.01, seg=1) for i in range(14)]
    [box(w, .012, d, W, (x, .004, z), m="putz", rad=.004, seg=1) for w, d, x, z in ((30, .12, 0, -9), (14, .12, 0, -3), (.12, 6, -7, -6), (.12, 6, 7, -6), (7, .12, 0, -6.6), (.12, 2.4, -3.5, -7.8), (.12, 2.4, 3.5, -7.8))]; zyl(.14, .012, W, (0, .006, -1.2), m="putz", n=30)
    for i in range(9): box(3.3, .9, .14, B5[i % 5], (-13.6 + i * 3.4, .45, -12), m="lack", rad=.03); [box(.5, .14, .02, W, (-14.4 + i * 3.4 + k * .8, .48, -11.92), (0, 0, .5), m="lack", rad=.01, seg=1) for k in range(3)]
    for e in (-1, 1):
        for x, z in ((e * 13, -13), (e * 15, 2)):
            zyl(.14, 11, "#c9d2de", (x, 5.5, z), m="metall", n=14); box(2.2, 1.5, .2, "#39435a", (x - e * .2, 11, z), (.25, -e * .5, 0), m="lack", rad=.04); [ball(.17, "#fff6cc", (x - e * .2 - .75 + i * .5, 10.65 + j * .6, z + .2), m="leucht", sub=2) for i in range(4) for j in range(2)]
def tribuene():  # zakrzywiona trybuna z szalikami, 24 m
    R = random.Random(3)
    for k in range(8):
        for i in range(16): a = -1.05 + 2.1 * (i + .5) / 16; q = 20 + k * 1.2; box(2.1 * q / 16 + .06, .8 + k * .7, 1.25, ("#c94452", "#2f8f4e", "#e9e4da")[(i // 3 + k // 3) % 3], (sin(a) * q, (.8 + k * .7) / 2 - .4, -cos(a) * q + 6), (0, -a, 0), m="putz", rad=.03, seg=1)
def nasenloch():  # jaskinia w prawej dziurce: widok do środka od +z, wejście za plecami kamery
    pr = [(3.4, 3.2), (3.3, 1.8), (3.15, 0), (2.9, -1.6), (2.3, -2.8), (1.3, -3.4), (0, -3.6)]
    dreh(pr, HAUT[1], (0, 1.75, 0), (PI / 2, 0, 0), m="putz", n=64, winkel=80); R = random.Random(8)
    [ball(.5 + R.random() * .5, HAUT[i % 3], (cos(a) * 3.15, 1.75 + sin(a) * 3.0, z), m="putz", s=(1, .8, 1.2), sub=3, rau=.06, seed=i) for i in range(20) for a, z in [(R.random() * PI * .9 + .15, -2.4 + R.random() * 4.4)]]
    [box(.42, .07, 6.4, ("#b9794a", "#a96a3e", "#c4854f")[i % 3], (-2.73 + i * .43, -.035, -.2), m="holz", rad=.015, seg=1) for i in range(14)]
    for i in range(34):  # włosy z sufitu
        a, z = PI * (.12 + .76 * R.random()), -2.6 + R.random() * 4.0; x, y = cos(a) * 3.05, 1.75 + sin(a) * 3.05; L = .5 + R.random() * .8; b = (R.random() - .5) * .5; pts = [(x * (1 - .05 * k) + b * (k / 5) ** 2, y - L * k / 5, z + .1 * sin(k)) for k in range(6)]; [rohr([pts[k], pts[k + 1]], .035 * (1 - .17 * k), "#2a1a12", m="fell", k=7) for k in range(5)]; ball(.035, "#2a1a12", pts[0], m="fell", sub=2)
    box(2.5, 1.4, .08, "#8a5a34", (0, 1.65, -2.35), m="holz", rad=.03); box(2.3, 1.2, .04, "#1f6b4a", (0, 1.65, -2.3), m="putz", rad=.01)
    with mit((-1.35, 0, -.55), (0, .35, 0)): box(1.1, .06, .55, "#e8b06a", (0, .62, 0), m="holz", rad=.02); [box(.06, .6, .06, "#8a5a34", (e * .48, .3, g * .2), m="holz", rad=.01) for e in (-1, 1) for g in (-1, 1)]; [box(.26, .035, .19, B5[i], (-.25, .67 + i * .037, 0), (0, i * .3, 0), m="stoff", rad=.008) for i in range(4)]; ball(.07, ROT, (.3, .71, .05), m="keramik", sub=3)
    for x, y, z, q in ((1.75, 0, -1.3, .34), (2.1, 0, -.7, .2), (-2.2, 0, -1.6, .26)): ball(q, "#a8cf4a", (x, q * .7, z), m="lack", s=(1, .85, 1), sub=4, rau=.12, seed=int(x * 9))  # „meble” z nosa
    [rohr([(-2.4 + i * .8, 3.35 - .25 * abs(sin(i * 1.57)), -.9), (-1.6 + i * .8, 3.35 - .25 * abs(sin(i * 1.57 + 1.57)), -.9)], .012, "#2a1a12", m="stoff", k=5) for i in range(6)]; [ball(.075, ("#ffe36a", "#ff8a7a", "#8ad8ff")[i % 3], (-2.2 + i * .55, 3.13 - .06 * (i % 2), -.9), m="leucht", sub=2) for i in range(9)]
def strasse13():  # rampa z wargi do dziurki: początek (0,0,6), koniec (0,2.6,0)
    f = lambda u: (1.5 * sin(u * PI) * (1 - u * .3), 2.6 * (u * u * (3 - 2 * u)), 6 - 6 * u); N = 26
    for i in range(N):
        a, b = f(i / N), f((i + 1) / N); m = [(p + q) / 2 for p, q in zip(a, b)]; import math; dx, dy, dz = [q - p for p, q in zip(a, b)]; L = math.sqrt(dx * dx + dy * dy + dz * dz); ry = math.atan2(dx, dz); rx = -math.asin(dy / L)
        with mit(tuple(m), (0, ry, 0)):
            with mit((0, 0, 0), (rx, 0, 0)): box(1.5, .1, L * 1.12, "#4a5164", (0, 0, 0), m="putz", rad=.01, seg=1); (i % 2) and box(.07, .02, L * .8, W, (0, .055, 0), m="putz", rad=.004, seg=1); [box(.06, .05, L * 1.12, (ROT, W)[i // 2 % 2], (e * .74, .36, 0), m="lack", rad=.012, seg=1) for e in (-1, 1)]; i % 2 or [zyl(.025, .36, "#c9d2de", (e * .74, .18, 0), m="metall", n=8) for e in (-1, 1)]
        if i % 5 == 2 and m[1] > .3: zyl(.07, m[1], "#c9b08a", (m[0], m[1] / 2, m[2]), m="holz", n=12)
def piste():  # stok: szczyt (0,3.4,-7), dół (0,0,0) i skocznia
    import math; f = lambda u: (0, 3.4 * (1 - u) ** 1.6 + .5 * max(0, (u - .86) / .14) ** 2, -7 + 7 * u); N = 22; R = random.Random(4)
    import bmesh; bm = bmesh.new(); nu, nv = 30, 90; R_ = []  # jedna gładka tafla śniegu z zaokrąglonym brzegiem i śladami nart (27.12: schodki z desek)
    for v in range(nv + 1):
        _, y, z = f(v / nv); Q_ = []
        for u in range(nu + 1): x = (u / nu - .5) * 2; k = abs(x); m_ = .6 * math.sin(v / nv * 11) * (1 - max(0, min(1, (v / nv - .7) / .2))); spur = sum(.03 * math.exp(-((x * 1.85 - m_ - e * .11) / .045) ** 2) for e in (-1, 1)); Q_.append(bm.verts.new((x * 1.85, y - .02 - spur + .16 * max(0, k - .8) / .2 * (1 - max(0, k - .93) / .07 * 2.2) + .015 * math.sin(x * 9 + z * 2.3) * math.sin(z * 5.1), z)))
        R_.append(Q_)
    [bm.faces.new((R_[v][u], R_[v + 1][u], R_[v + 1][u + 1], R_[v][u + 1])) for v in range(nv) for u in range(nu)]; neu(bm, "putz", W, winkel=80)
    for i in range(N):
        a = f(i / N); b = f((i + 1) / N); L = math.hypot(b[1] - a[1], b[2] - a[2]); box(3.5, .4, L * 1.05, "#eaf4ff", (0, (a[1] + b[1]) / 2 - .32, (a[2] + b[2]) / 2), (-math.atan2(b[1] - a[1], b[2] - a[2]), 0, 0), m="putz", rad=.02); [ball(.2 + R.random() * .22, W, (e * (1.8 + R.random() * .25), (a[1] + b[1]) / 2 - .1, (a[2] + b[2]) / 2 + R.random() * .2), m="putz", s=(1.2, .6, 1.2), sub=3, rau=.12, seed=i) for e in (-1, 1)]
        if i in (5, 9, 13, 17): c = (ROT, "#2f7df0")[i // 4 % 2]; e = (-1) ** (i // 4); [rohr([(e * x, a[1], a[2]), (e * x, a[1] + .8, a[2])], .022, c, m="lack", k=8) for x in (.55, 1.1)]; box(.55, .3, .02, c, (e * .825, a[1] + .62, a[2]), m="stoff", rad=.005)
    for i, (x, u) in enumerate(((-2.0, .1), (2.05, .2), (-2.15, .42), (2.1, .52), (-2.1, .72), (2.2, .82))):
        y, z = f(u)[1:]; zyl(.06, .4, "#7a4a2a", (x, y + .1, z), m="rinde", n=10); [dreh([(.42 - k * .1, 0), (.03, .42), (0, .42)], "#2f7d46", (x, y + .22 + k * .26, z), m="blatt", n=18) for k in range(3)]; [dreh([(.2 - k * .05, 0), (.02, .1), (0, .1)], W, (x, y + .46 + k * .26, z), m="putz", n=16) for k in range(3)]
def ski(): [(box(.09, .025, 1.15, "#ff4d8d", (e * .11, .012, .05), m="lack", rad=.01), box(.09, .025, .22, "#ff4d8d", (e * .11, .05, .7), (-.5, 0, 0), m="lack", rad=.01), box(.1, .05, .16, "#22252e", (e * .11, .05, 0), m="plastik", rad=.012)) for e in (-1, 1)]
def stock(): rohr([(0, 0, 0), (0, .8, 0)], .012, "#c9d2de", m="metall", k=8); torus(.05, .008, "#22252e", (0, .08, 0), (PI / 2, 0, 0), n=20, k=6); zyl(.02, .12, "#ff4d8d", (0, .78, 0), m="plastik", n=10)
def flasche(f, inhalt, etikett):
    dreh([(0, 0), (.075, 0), (.085, .02), (.085, .16), (.07, .21), (.08, .28), (.03, .4), (.028, .47), (0, .47)], inhalt, m="lack", n=36, winkel=60); zyl(.087, .1, etikett, (0, .115, 0), m="stoff", n=36); zyl(.034, .04, f, (0, .485, 0), m="metall", n=20); box(.06, .012, .01, W, (0, .12, .087), (0, 0, .4), m="lack", rad=.003)
def cola(): flasche(ROT, "#3a1408", ROT)
def wasser(): flasche("#2f7df0", "#a9e2ff", "#2f7df0")
def koffer():  # otwarta, przepełniona
    box(.9, .26, .55, "#c4572f", (0, .13, 0), m="stoff", rad=.05); box(.82, .04, .47, "#ffe9c8", (0, .26, 0), m="stoff", rad=.015)
    with mit((0, .27, -.28), (-.5, 0, 0)): box(.9, .52, .14, "#c4572f", (0, .28, 0), m="stoff", rad=.05); box(.8, .42, .02, "#ffe9c8", (0, .28, .075), m="stoff", rad=.01)
    [box(.05, .28, .57, "#8a3a1c", (e * .28, .13, .002), m="stoff", rad=.01) for e in (-1, 1)]; rohr([(-.12, .15, .28), (-.1, .15, .36), (.1, .15, .36), (.12, .15, .28)], .018, "#8a3a1c", m="stoff", k=8); R = random.Random(2)
    [box(.26, .07, .2, B5[i % 5], (-.28 + (i % 3) * .28, .31 + (i // 3) * .07, -.08 + (i % 2) * .14), (R.random() * .3, R.random() * 2, R.random() * .3), m="stoff", rad=.03) for i in range(9)]; [ball(.06, B5[i], (.36 - i * .1, .5, .1), m="fell", sub=2) for i in range(2)]
def tropfen(): dreh([(0, -.5), (.2, -.46), (.38, -.3), (.42, -.12), (.36, .08), (.2, .34), (.08, .6), (.03, .8), (0, .82)], "#bfe86a", m="lack", n=48, winkel=80); ball(.07, W, (-.17, -.08, .34), m="lack", s=(1, 1.5, .5), sub=3)
def tuch():  # pudełko chusteczek z serduszkiem i miękką, pofałdowaną chusteczką (27.12: kanciasta miska)
    import bmesh, math
    box(.95, .42, .55, "#3aa0ff", (0, .21, 0), m="lackholz", rad=.07, seg=5); box(.97, .1, .57, "#ffd23a", (0, .1, 0), m="lackholz", rad=.04, seg=4); zyl(.2, .012, "#1c5fb0", (0, .422, 0), m="plastik", n=36); [ball(.06, "#ff4d6d", (e * .042, .27, .277), m="lack", s=(1, 1, .3)) for e in (-1, 1)]; ball(.075, "#ff4d6d", (0, .235, .277), (0, 0, PI / 4), m="lack", s=(.85, .85, .28))
    bm = bmesh.new(); nu, nv = 96, 22; R_ = []
    for v in range(nv + 1):
        t = v / nv; q = []
        for u in range(nu): a = 2 * PI * u / nu; f = math.sin(a * 5 + .6) * .5 + math.sin(a * 8 + 2) * .28; rr = .055 + .3 * t ** 1.25 + f * .085 * t; q.append(bm.verts.new((rr * math.cos(a), .4 + .5 * t ** .8 + .1 * t * math.sin(a * 2 + 1) - .07 * f * t * t, rr * .8 * math.sin(a))))
        R_.append(q)
    [bm.faces.new((R_[v][u], R_[v][(u + 1) % nu], R_[v + 1][(u + 1) % nu], R_[v + 1][u])) for v in range(nv) for u in range(nu)]
    d = bmesh.ops.duplicate(bm, geom=list(bm.faces)); fn = [g for g in d["geom"] if isinstance(g, bmesh.types.BMFace)]; bmesh.ops.scale(bm, vec=(.965, .995, .965), verts=list({w for g in fn for w in g.verts})); neu(bm, "stoff", W, winkel=80); TEILE[-1].data.flip_normals() if 0 else None
def fahne(): zyl(.035, 2.6, "#c9d2de", (0, 1.3, 0), m="metall", n=12); ball(.06, GOLD, (0, 2.63, 0), m="metall", sub=3); [box(.13, .72, .02, ("#1f8a46" if i < 4 else "#e0202c"), (.1 + i * .125, 2.2 + .02 * sin(i), .05 * sin(i * .9)), (0, .4 * cos(i * .9), 0), m="stoff", rad=.004, seg=1) for i in range(10)]; zyl(.13, .03, GOLD, (.56, 2.2, .05), (PI / 2, 0, 0), m="metall", n=24)
def nest():  # dywanik Omy: lampa, telewizor, pranie
    zyl(.62, .035, "#b03a5a", (0, 0, 0), m="stoff", n=48); torus(.62, .03, "#ffd98a", (0, .005, 0), (PI / 2, 0, 0), m="stoff", n=48, k=8); zyl(.02, .95, GOLD, (-.46, .47, -.16), m="metall", n=10); dreh([(.2, .85), (.1, 1.1), (0, 1.1)], "#ffe0a0", (-.46, 0, -.16), m="stoff", n=26)
    box(.34, .26, .2, "#7a4a2a", (.47, .2, .14), (0, -.7, 0), m="holz", rad=.03); box(.24, .17, .02, "#8ad8ff", (.41, .2, .22), (0, -.7, 0), m="leucht", rad=.02); [rohr([(.47, .33, .14), (.47 + e * .1, .5, .14)], .006, "#c9d2de", m="metall", k=5) for e in (-1, 1)]
def schirm(): [box(.02, .02, .02, "#22252e", (0, 0, 0), m="metall", rad=.004)]; dreh([(.62, .0), (.5, .16), (.28, .27), (0, .31)], ROT, (0, .75, 0), m="stoff", n=8, winkel=5); zyl(.014, .85, "#22252e", (0, .5, 0), m="metall", n=8); torus(.05, .014, "#7a4a2a", (.05, .08, 0), (0, 0, PI), m="holz", n=16, k=6, bogen=PI)
def nasenplatz():  # brukowany plac na nosie, promień 12,2 (układ miasta przed skalą)
    dreh([(0, -.9), (11.6, -.9), (12.5, -.5), (12.6, -.12), (12.2, -.02), (0, -.02)], "#b99a78", m="stein", n=72); R = random.Random(6)
    for k in range(1, 19):
        q = k * .64; n = max(6, int(q * 2 * PI / .95)); [box(q * 2 * PI / n - .05, .05, .58, ("#d9c3a0", "#cdb48f", "#e2cfae", "#c3a986")[R.randrange(4)], (sin(a) * q, -.022, cos(a) * q), (0, a, 0), m="stein", rad=.02, seg=1) for a in [2 * PI * (i + .5 * (k % 2)) / n for i in range(n)]]
    for i in range(44): a = 2 * PI * i / 44; (abs(sin(a / 2)) > .25 or True) and zyl(.05, .62, "#6a4a34", (sin(a) * 12.1, .3, cos(a) * 12.1), m="holz", n=8)
    [rohr([(sin(2 * PI * i / 44) * 12.1, y, cos(2 * PI * i / 44) * 12.1) for i in range(45)], .028, "#c9a06a", m="holz", k=6) for y in (.32, .56)]
M.MOD.clear(); M.MOD.update({n: globals()[n] for n in "tor rasen tribuene nasenloch strasse13 piste ski stock cola wasser koffer tropfen tuch fahne nest schirm nasenplatz".split()})
if __name__ == "__main__": M.alle()
