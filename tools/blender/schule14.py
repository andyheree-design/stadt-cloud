# E14 SCHÜLER GEBEN LEHRERN NOTEN: rekwizyty → public/stadt/w12/<nazwa>.glb (m, y w górę, przód +z)
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import million12 as Q
from modelle12 import neu, TEILE, loft
from million12 import M, box, dreh, zyl, ball, torus, rohr, mit, PI, GOLD, ROT, sin, cos
def kawalek(a0, a1, q, f, y, h, m, n=14):  # wycinek koła jako bryła
    P = [(0, 0)] + [(cos(a0 + (a1 - a0) * i / n) * q, sin(a0 + (a1 - a0) * i / n) * q) for i in range(n + 1)]; loft([[(x, y, z) for x, z in P], [(x, y + h, z) for x, z in P]], f, m=m, winkel=30)
def pizza():  # talerz stoi pochylony do widza, jedna ćwiartka odsunięta (ułamki)
    R = random.Random(5)
    with mit((0, .2, 0), (PI / 2 - .32, 0, 0)):
        zyl(.27, .018, "#f4f1ea", (0, -.02, 0), m="lack", n=56)
        for k in range(4):
            a = PI / 2 * k + PI / 4; v = .05 if k == 0 else .006
            with mit((cos(a + PI / 4) * v, .012 if k == 0 else 0, sin(a + PI / 4) * v)):
                b0, b1 = a + .015, a + PI / 2 - .015; kawalek(b0, b1, .235, "#d9974e", 0, .018, "holz"); kawalek(b0 + .02, b1 - .02, .212, "#d23a22", .017, .006, "lack"); kawalek(b0 + .04, b1 - .04, .203, "#ffd257", .021, .008, "lack")
                rohr([(cos(b0 + (b1 - b0) * i / 12) * .226, .02, sin(b0 + (b1 - b0) * i / 12) * .226) for i in range(13)], .017, "#e2a55c", m="holz", k=10)
                for i in range(3): t, q = b0 + (b1 - b0) * (.22 + .28 * i), (.15, .085, .15)[i]; zyl(.029, .009, "#c22c20", (cos(t) * q, .032, sin(t) * q), m="lack", n=20)
                for i in range(4): t, q = b0 + .2 + R.random() * (b1 - b0 - .4), .06 + R.random() * .12; ball(.011, "#3f8f3a", (cos(t) * q, .032, sin(t) * q), m="blatt", s=(1.5, .4, .8), sub=2)
def nudeln():  # miska Bena z makaronem, sosem i widelcem
    R = random.Random(9); dreh([(0, 0), (.09, 0), (.1, .012), (.165, .09), (.185, .15), (.178, .154), (.15, .095), (0, .07)], "#2f8bff", m="lack", n=56, winkel=60); torus(.182, .007, "#ffffff", (0, .152, 0), (PI / 2, 0, 0), m="lack", n=56, k=8)
    ball(.155, "#f3cf6a", (0, .125, 0), m="lack", s=(1, .42, 1), sub=4)
    for i in range(46):
        a, q, h = R.random() * 6.28, .03 + R.random() * .115, R.random(); c = [(cos(a + t * .55) * q * (1 - .05 * t), .165 + .035 * (1 - q / .15) + .013 * sin(t * 1.4 + h * 6), sin(a + t * .55) * q * (1 - .05 * t)) for t in range(7)]; rohr(c, .0085, ("#ffdf85", "#f6cd62", "#ffe79c")[i % 3], m="lack", k=7)
    ball(.07, "#c9301c", (0, .212, 0), m="lack", s=(1.15, .4, 1.1), sub=4, rau=.12, seed=3); [ball(.026, "#8a4326", (x, .238, z), m="holz", sub=3, rau=.08, seed=i) for i, (x, z) in enumerate(((-.03, .02), (.035, .01), (0, -.035)))]
    with mit((.1, .24, 0), (0, 0, -.75)): rohr([(0, -.08, 0), (0, .15, 0)], .008, "#dfe6ee", m="metall", k=10); box(.036, .05, .008, "#dfe6ee", (0, -.1, 0), m="metall", rad=.004)
def pult():  # ławka szkolna 1,5 m dla dwóch, blat na 0,46; zasłania nogi: postać „siedzi”
    box(1.5, .045, .46, "#f0bf7c", (0, .46, 0), m="holz", rad=.018); box(1.42, .3, .03, "#3f9be0", (0, .3, .17), m="lack", rad=.012); box(1.4, .02, .34, "#c98f4e", (0, .36, -.02), m="holz", rad=.006)
    for e in (-1, 1): [rohr([(e * .68, .44, g * .17), (e * .7, 0, g * .2)], .02, "#dfe6ee", m="metall", k=12) for g in (-1, 1)]; [ball(.028, "#22252e", (e * .7, .012, g * .2), m="gummi", sub=2) for g in (-1, 1)]
    for e, f in ((-1, "#ff4d3d"), (1, "#41c257")):  # zeszyt i ołówek po obu stronach
        with mit((e * .36, .487, .02), (0, e * .08, 0)): box(.27, .012, .2, "#ffffff", m="putz", rad=.004); box(.006, .016, .2, f, m="lack", rad=.002)
        with mit((e * .58, .492, .04), (0, .5, PI / 2)): zyl(.009, .15, GOLD, m="lack", n=8)
M.MOD.clear(); M.MOD.update({n: globals()[n] for n in "pizza nudeln pult".split()})
if __name__ == "__main__": M.alle()
