# E13: olbrzym (karykatura w stylu serii, bez logo) → public/stadt/w12/r_*.glb. Jednostka = 10 m miasta; grzbiet nosa płaski na y = 0, twarz patrzy w +z.
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelle12 as M
from modelle12 import box, dreh, zyl, ball, torus, rohr, mit, PI
import klein12 as K
from klein12 import glatt, malen
M.OHNE_BODEN = False; sin, cos = math.sin, math.cos
H1, H2 = "#d99a68", "#f0c7a0"  # skóra: olbrzym, sąsiad
mischen = lambda a, b, k: "#" + "".join(f"{int(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))
kl = lambda x: max(0, min(1, x))
def kopf(v):
    S = (H1, H2)[v]; n = len(M.TEILE); q = lambda r, p, s=(1, 1, 1), rot=(0, 0, 0): ball(r, S, p, rot, m="keramik", s=s, sub=4)
    q(1, (0, .55, -4.35), (2.05, 2.75, 2.15)); q(1, (0, -1.55, -3.75), (1.72, 1.35, 1.62)); q(.6, (0, -2.72, -2.62), (1.25, .72, .85)); [q(.66, (e * 1.42, -1.75, -3.7), (.85, 1, 1.1)) for e in (-1, 1)]; [q(.72, (e * 1.32, -.2, -2.68), (1, .62, .62)) for e in (-1, 1)]
    rohr([(-1.75, 1.95, -2.85), (-1.0, 2.2, -2.42), (0, 2.02, -2.36), (1.0, 2.2, -2.42), (1.75, 1.95, -2.85)], [.22, .32, .27, .32, .22], S, m="keramik", k=20); q(.62, (0, -1.35, -2.75), (1.5, .95, .85))
    box(1.78, .86, 3.1, S, (0, -.44, -.95), m="keramik", rad=.3, seg=6); q(.56, (0, -.5, .55), (1.18, .86, .8)); [q(.44, (e * .66, -.52, .18), (1, .92, 1.1)) for e in (-1, 1)]; rohr([(0, -.2, -2.3), (0, .55, -2.42), (0, 1.35, -2.5), (0, 2.0, -2.5)], [.62, .42, .3, .3], S, m="keramik", k=20)
    [q(.42, (e * 2.08, .45, -4.35), (.42, 1.25, .9), (0, e * .35, 0)) for e in (-1, 1)]; rohr([(0, -2.2, -4.4), (0, -3.4, -4.55), (0, -4.2, -4.7)], [1.05, 1.0, 1.15], S, m="keramik", k=28); glatt(n, .045, 7)
    DU = ("#1d1310", "#5a3720")[v]
    def farbe(x, y, z):
        c = S; b = max(0, 1 - ((abs(x) - 1.35) ** 2 + (y + .55) ** 2 * 1.3) / .4) if z > -3.4 else 0; c = mischen(c, "#e07a5a", .42 * b)
        if z < 0 and y > .1: c = mischen(c, DU, kl((y - 1.05 + max(0, -3.6 - z) * .35) * 1.6) * kl((abs(x) - 1.35) * 4 + kl(-4.2 - z) * 4) * .92)  # wygolone boki
        bart = kl((-1.0 - y) * 2.2) * kl((-2.0 - z) * 9 if False else 1) * (1 if z < -1.6 else 0) * kl((y + 3.3) * 4)
        return mischen(c, "#8a5a40" if v == 0 else "#7a4524", bart * (.22 if v == 0 else .85))
    malen(M.TEILE[-1], farbe)
    for e in (-1, 1):
        zyl(.24, .05, "#3b1712", (e * .42, -.7, .93), (PI / 2 + .55, 0, e * .12), m="stoff", n=36, fase=.01); torus(.25, .045, mischen(S, "#b0603e", .35), (e * .42, -.69, .94), (.55, 0, 0), m="keramik", n=40, k=12)
        ball(.3, mischen(S, "#c4704a", .5), (e * 2.14, .45, -4.22), (0, e * .35, 0), m="keramik", s=(.3, 1.05, .7), sub=3); [dreh([(0, -.1), (.1, .02), (.07, .07), (0, .07)], "#ffffff", (e * 2.27, -.02, -4.15), (0, 0, -e * PI / 2), m="chrom", n=8, winkel=10) for _ in (0,) if v == 0]
    R = random.Random(5 + v); n = len(M.TEILE)  # włosy: czub do tyłu (0) albo zaczesane na bok (1)
    ball(1, DU, (0, 1.05, -4.5), m="lack", s=(1.72, 2.42, 1.9), sub=4)
    if v == 0: [rohr([(x, 2.55 + .22 * (1 - abs(x) / 1.4), -2.75 - abs(x) * .25), (x * 1.05, 3.35 + R.random() * .22 - abs(x) * .28, -2.62 - abs(x) * .3), (x * 1.05, 3.72 - abs(x) * .3, -3.4), (x, 3.55 - abs(x) * .25, -4.6)], [.2, .25, .22, .1], DU, m="lack", k=12) for x in [-1.4 + i * .2 for i in range(15)]]
    else: [rohr([(-1.2 + i * .1, 2.95 + .05 * sin(i), -3.0), (-.5 + i * .11, 3.35 - i * .02, -2.65), (.35 + i * .1, 3.0 - i * .05, -2.6 - i * .02), (1.1 + i * .06, 2.45 - i * .05, -2.95 - i * .06)], [.16, .22, .2, .08], DU, m="lack", k=12) for i in range(12)]
    glatt(n, .04, 2); malen(M.TEILE[-1], lambda x, y, z: mischen(DU, ("#5a4030", "#9a6a3c")[v], .5 + .5 * sin(x * 26 + z * 3)) if y > 1.6 else DU)
    if v: n = len(M.TEILE); [ball(.3, "#7a4524", (sin(a) * 1.62, -1.75 - cos(a * 1.1) * .95 + abs(a) * .12, -2.35 - abs(a) * .62), m="stoff", s=(1, .9, .6), sub=3) for a in [-1.3 + i * .2 for i in range(14)]]; glatt(n, .04, 3)
def r_auge(): ball(.66, "#ffffff", m="keramik", s=(1.08, .84, .62), sub=5); torus(.66, .035, "#8a4a30", (0, 0, .02), m="keramik", n=48, k=8)
def r_iris(): ball(.3, "#6a3c1a", m="keramik", s=(1, 1, .32), sub=4); ball(.235, "#8f5526", (0, 0, .03), m="keramik", s=(1, 1, .32), sub=4); ball(.155, "#0b0708", (0, 0, .062), m="keramik", s=(1, 1, .34), sub=4); ball(.07, "#ffffff", (.09, .11, .1), m="leucht", s=(1, 1, .4), sub=3); ball(.03, "#ffffff", (-.09, -.08, .1), m="leucht", s=(1, 1, .4), sub=2)
def lid(v): P = [(cos(i * PI / 2 / 14) * .71, sin(i * PI / 2 / 14) * .71) for i in range(15)]; dreh(P + [(0, .67), (.66, 0), (.71, 0)], mischen((H1, H2)[v], "#a85a3c", .18), m="keramik", n=48); torus(.69, .03, "#2a1510", (0, 0, 0), (PI / 2, 0, 0), m="keramik", n=48, k=8)
def braue(v): n = len(M.TEILE); rohr([(-.62, -.1, 0), (-.25, .1, .1), (.2, .14, .1), (.68, -.08, -.08)], [.1, .16, .15, .05], ("#1d1310", "#5a3720")[v], m="stoff", k=14); [rohr([(-.55 + i * .11, -.08 + .1 * sin(i * .3), .1), (-.46 + i * .11, .14 + .06 * sin(i * .3), .14)], .035, ("#1d1310", "#5a3720")[v], m="stoff", k=6) for i in range(11)]; glatt(n, .02, 1)
LI = "#b5584a"
def r_mund0():  # pewny siebie półuśmiech
    rohr([(-.78, .06, -.16), (-.4, -.06, .06), (0, -.08, .1), (.45, .02, .06), (.86, .26, -.14)], [.05, .09, .1, .1, .05], LI, m="keramik", k=14); rohr([(-.5, -.17, .0), (0, -.24, .06), (.5, -.12, 0)], [.05, .1, .05], "#c96a58", m="keramik", k=14); rohr([(.93, .4, -.2), (.99, .22, -.2), (.9, .08, -.2)], .03, "#a8603e", m="keramik", k=8)
def r_mund1():  # wielki okrzyk
    ball(1, "#3a0d12", (0, -.1, -.02), m="stoff", s=(.86, .72, .2), sub=5); torus(.8, .1, LI, (0, -.1, .06), m="keramik", n=60, k=14, ); M.TEILE[-1].scale = M.TEILE[-1].scale
    for i in range(9): a = (i - 4) / 4.4; box(.16, .2 - abs(a) * .05, .1, "#ffffff", (a * .62, .4 - a * a * .2, .1), (0, a * .3, -a * .5), m="keramik", rad=.03, seg=4)
    for i in range(7): a = (i - 3) / 3.4; box(.15, .14, .1, "#ffffff", (a * .48, -.62 + a * a * .14, .1), (0, a * .3, a * .45), m="keramik", rad=.03, seg=4)
    ball(.4, "#e8606a", (0, -.42, .06), m="keramik", s=(1.05, .5, .4), sub=4); box(.02, .3, .02, "#b8404c", (0, -.4, .22), m="keramik", rad=.008)
def r_mund2():  # zbiera się na kichnięcie
    ball(1, "#3a0d12", (0, -.05, 0), m="stoff", s=(.4, .5, .16), sub=4); rohr([(.42 * cos(a) * (1 + .1 * sin(a * 5)), -.05 + .54 * sin(a), .07) for a in [i * 2 * PI / 30 for i in range(31)]], .08, LI, m="keramik", k=12); [box(.13, .13, .08, "#ffffff", ((i - 1) * .15, .3, .08), m="keramik", rad=.025) for i in range(3)]
def r_koerper():  # poza okrzyku: nogi szeroko, ręce w dół i do tyłu; pasuje pod kopf, y = −4 do −17
    T, W, S = "#d3202e", "#ffffff", H1; n = len(M.TEILE); [ball(r, T, p, m="stoff", s=s, sub=4) for r, p, s in ((2.0, (0, -5.0, -4.7), (1.45, .7, .85)), (1.9, (0, -6.6, -4.7), (1.15, 1.1, .82)), (1.7, (0, -8.6, -4.7), (1.05, 1, .8)))]; [rohr([(e * 2.3, -4.9, -4.8), (e * 3.4, -6.1, -5.4)], [.95, .8], T, m="stoff", k=20) for e in (-1, 1)]; glatt(n, .07, 5)
    n = len(M.TEILE); [rohr([(e * .8, -9.6, -4.7), (e * 1.9, -12.0, -4.5)], [1.15, 1.05], W, m="stoff", k=22) for e in (-1, 1)]; ball(1.6, W, (0, -9.7, -4.7), m="stoff", s=(1.15, .7, .85), sub=4); glatt(n, .07, 4); torus(1.02, .1, "#ffc93c", (0, -3.9, -4.65), (PI / 2, 0, 0), m="stoff", n=48)
    for e in (-1, 1):
        n = len(M.TEILE); rohr([(e * 3.2, -5.9, -5.3), (e * 4.3, -7.6, -6.0), (e * 5.0, -9.2, -6.3)], [.62, .56, .44], S, m="keramik", k=20); ball(.55, S, (e * 5.15, -9.7, -6.35), m="keramik", s=(.8, 1.1, .95), sub=4); [rohr([(e * (4.95 + i * .13), -10.0, -6.7 + i * .24), (e * (5.05 + i * .18), -10.65, -6.75 + i * .27)], [.16, .13], S, m="keramik", k=12) for i in range(4)]; glatt(n, .05, 4)
        n = len(M.TEILE); rohr([(e * 1.8, -11.7, -4.5), (e * 2.5, -13.4, -4.3), (e * 3.0, -14.2, -4.5)], [.78, .7, .62], S, m="keramik", k=20); glatt(n, .05, 3); rohr([(e * 2.75, -13.8, -4.4), (e * 3.4, -15.6, -4.8), (e * 3.7, -16.4, -4.9)], [.74, .68, .5], T, m="stoff", k=22); torus(.72, .08, "#ffc93c", (e * 2.85, -14.0, -4.42), (PI / 2, 0, e * .35), m="stoff", n=36)
        n = len(M.TEILE); ball(.7, "#ffc93c", (e * 3.8, -16.75, -4.3), m="lack", s=(.85, .55, 1.6), sub=4); ball(.6, "#ffc93c", (e * 3.75, -16.55, -4.9), m="lack", s=(.9, .8, .9), sub=3); glatt(n, .04, 3); [zyl(.09, .2, "#ffffff", (e * 3.8 + a * .3, -17.15, -4.6 + b * .8), m="lack", n=10) for a in (-1, 1) for b in (0, 1)]
def r_hand():  # wskazujący palec w +z, przedramię w −z
    S = H1; n = len(M.TEILE); rohr([(0, 0, -3.4), (0, 0, -2.0), (0, 0, -.7)], [.62, .5, .4], S, m="keramik", k=24); ball(.62, S, (0, 0, -.1), m="keramik", s=(1.05, .62, 1.1), sub=4); rohr([(-.36, .1, .4), (-.38, .14, 1.0), (-.38, .1, 1.65)], [.2, .185, .15], S, m="keramik", k=16); [rohr([(-.1 + i * .25, .08, .42), (-.1 + i * .25, .02, .8 - i * .06), (-.1 + i * .25, -.3, .72 - i * .06), (-.1 + i * .25, -.36, .35)], .175 - i * .012, S, m="keramik", k=14) for i in range(3)]; rohr([(-.5, -.1, -.2), (-.62, -.25, .35), (-.3, -.36, .62)], [.22, .19, .16], S, m="keramik", k=14); glatt(n, .035, 4)
    ball(.13, "#ffe3cf", (-.38, .2, 1.62), m="keramik", s=(.85, .45, 1.1), sub=3); rohr([(0, 0, -3.5), (0, 0, -2.6)], [.78, .7], "#ffffff", m="stoff", k=30)
def r_ball():  # piłka, promień 0,35 m (skala miasta: 1 = 1 m)
    ball(.35, "#ffffff", m="lack", sub=5); g = (1 + 5 ** .5) / 2
    for v in [(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(a * g, 0, b) for a in (-1, 1) for b in (-1, 1)]: L = math.sqrt(sum(c * c for c in v)); ball(.105, "#1c2030", tuple(c / L * .31 for c in v), m="lack", sub=3)
def r_gel(): dreh([(0, 0), (.62, 0), (.68, .06), (.68, .85), (.6, .93), (0, .93)], "#2fb8ff", m="lack", n=44); dreh([(0, .93), (.7, .93), (.72, 1.0), (.72, 1.2), (.66, 1.26), (0, 1.26)], "#ffffff", m="lack", n=44)
def r_tuch(): n = len(M.TEILE); [box(.9, .02, .9, "#ffffff", (0, .02 + i * .012, 0), (.03 * i, i * .4, .04), m="stoff", rad=.008) for i in range(3)]
M.MOD.clear(); M.MOD.update({"r_kopf": lambda: kopf(0), "m_kopf13": lambda: kopf(1), "r_lid": lambda: lid(0), "m_lid13": lambda: lid(1), "r_braue": lambda: braue(0), "m_braue13": lambda: braue(1), **{n: globals()[n] for n in "r_auge r_iris r_mund0 r_mund1 r_mund2 r_koerper r_hand r_ball r_gel".split()}})
if __name__ == "__main__": M.alle()
