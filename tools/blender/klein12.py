# E12+: zwierzęta i drobiazgi ulicy z Blendera → public/stadt/w12/<nazwa>.glb (układ: m, y w górę, +z przód)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import modelle12 as M
from modelle12 import box, dreh, zyl, ball, torus, rohr, mit, PI
import figur12 as FI
M.OUT = os.path.join(os.path.dirname(M.OUT), "w12"); M.OHNE_BODEN = False; sin, cos = math.sin, math.cos
GR, DU, WE, RO = "#9a929f", "#69636f", "#f8f0e4", "#f2909a"
def glatt(n0, v, k=4): FI.verschmelzen(n0, v, k)
def malen(ob, f):  # kolor wg położenia (x, y, z w układzie filmu)
    a = ob.data.color_attributes["Col"].data
    for v in ob.data.vertices: x, z, y = v.co.x, -v.co.y, v.co.z; a[v.index].color = (*M.lin(f(x, y, z))[:3], 1)
def katze():  # siedzi: tułów, łapy, pierś; głowa i ogon osobno
    n = len(M.TEILE); q = lambda r, p, s: ball(r, GR, p, m="fell", s=s, sub=4); q(.115, (0, .115, -.05), (1.05, .95, 1.1)); q(.09, (0, .2, .005), (.92, 1.25, .85)); [q(.07, (e * .075, .08, -.03), (.7, 1, 1.25)) for e in (-1, 1)]; [rohr([(e * .045, .2, .05), (e * .045, .1, .085), (e * .045, .03, .09)], .027, GR, m="fell") for e in (-1, 1)]; [q(.033, (e * .045, .02, .105), (1, .7, 1.35)) for e in (-1, 1)]; [q(.034, (e * .1, .02, .045), (.95, .65, 1.6)) for e in (-1, 1)]; glatt(n, .0062, 4)
    malen(M.TEILE[-1], lambda x, y, z: WE if (y < .036 and z > .02) or (z > .052 and abs(x) < .045 and y > .1) else DU if sin(y * 62 + z * 26) > .55 and z < .05 else GR)
    [box(.003, .012, .02, DU, (e * .045 + i * .012, .02, .143), m="fell", rad=.001, seg=1) for e in (-1, 1) for i in (-1, 1)]; torus(.066, .011, "#e8323e", (0, .285, .012), (PI / 2 + .25, 0, 0), m="lack", n=30, k=8); ball(.017, "#f0c63c", (0, .262, .08), m="chrom", sub=3); box(.004, .012, .004, "#5a4208", (0, .254, .096), m="papier", rad=0)
def katzekopf():  # oś obrotu = szyja
    n = len(M.TEILE); ball(.092, GR, (0, .06, .015), m="fell", s=(1.1, .95, .95), sub=4); [ball(.038, GR, (e * .03, .035, .09), m="fell", s=(1.05, .8, .8), sub=3) for e in (-1, 1)]; [ball(.045, GR, (e * .06, .035, .05), m="fell", s=(1, .9, .9), sub=3) for e in (-1, 1)]; glatt(n, .0052, 3); malen(M.TEILE[-1], lambda x, y, z: WE if (z > .075 and y < .062) or (abs(x) < .012 and z > .06 and y < .12) else DU if y > .085 and abs(sin(x * 95)) > .75 and z > .0 else GR)
    for e in (-1, 1):
        with mit((e * .062, .125, .005), (-.1, 0, -e * .22)): dreh([(.04, 0), (.03, .03), (.013, .062), (0, .072)], GR, m="fell", n=20, winkel=80); ball(.03, RO, (0, .022, .018), m="fell", s=(.75, 1.15, .4), sub=3)
        ball(.026, "#ffffff", (e * .039, .075, .087), m="keramik", s=(.95, 1.05, .5), sub=3); ball(.02, "#5fbf4a", (e * .039, .075, .096), m="keramik", s=(1, 1.05, .4), sub=3); ball(.012, "#0c0d12", (e * .038, .075, .1035), m="keramik", s=(.62, 1.25, .35), sub=2); ball(.005, "#ffffff", (e * .038 + .006, .083, .108), m="leucht", sub=1)
        [rohr([(e * .03, .037 + i * .007, .115), (e * .075, .04 + i * .016, .12), (e * .125, .03 + i * .026, .095)], .0016, "#ffffff", m="papier", k=4) for i in (-1, 0, 1)]; rohr([(0, .038, .127), (e * .01, .027, .126), (e * .026, .03, .12)], .0025, "#5a3a40", m="papier", k=5)
    ball(.011, RO, (0, .049, .124), m="keramik", s=(1.25, .85, .8), sub=3)
def zunge(): ball(.02, "#f58a94", (0, 0, .02), m="keramik", s=(.95, .35, 1.6), sub=3)
def schwanz():  # od nasady: łuk w bok i w górę
    P = [(0, 0, 0), (.06, -.005, -.05), (.13, 0, -.045), (.18, .03, .0), (.185, .085, .035), (.16, .135, .03)]; Q = []
    for i in range(len(P) - 1): Q += [tuple(a + (b - a) * j / 5 for a, b in zip(P[i], P[i + 1])) for j in range(5)]
    Q.append(P[-1]); n = len(M.TEILE); rohr(Q, [.027 - .008 * i / len(Q) for i in range(len(Q))], GR, m="fell", k=14); ball(.021, GR, P[-1], m="fell"); glatt(n, .0052, 5); malen(M.TEILE[-1], lambda x, y, z: WE if y > .118 else DU if sin((x + y) * 90) > .45 else GR)
def pfote(): n = len(M.TEILE); rohr([(0, 0, 0), (0, -.05, .015), (0, -.1, .02)], [.027, .025, .024], GR, m="fell"); ball(.031, GR, (0, -.115, .026), m="fell", s=(1, .8, 1.2)); glatt(n, .005, 3); malen(M.TEILE[-1], lambda x, y, z: WE if y < -.088 else GR)
def taube(k):
    A, B_ = (("#8d97a8", "#5b6478"), ("#dfe4ec", "#a9b2c0"))[k]; n = len(M.TEILE); ball(.08, A, (0, 0, 0), m="fell", s=(.92, .92, 1.55), sub=4); ball(.05, A, (0, .055, .085), m="fell", s=(.9, 1.3, .9)); ball(.044, A, (0, .115, .1), m="fell", s=(.92, 1, 1.05)); ball(.05, A, (0, .0, -.12), m="fell", s=(.8, .5, 1.3)); glatt(n, .0052, 4); malen(M.TEILE[-1], lambda x, y, z: "#3f9a86" if .045 < y < .085 and z > .04 else "#7a5aa8" if .02 < y <= .045 and z > .06 else A)
    [box(.026, .006, .13, B_ if i % 2 else A, (i * .017, -.008 - abs(i) * .002, -.2), (0.08, -i * .09, 0), m="fell", rad=.003, seg=2) for i in range(-2, 3)]; box(.1, .007, .018, "#3b4254", (0, -.012, -.258), (.08, 0, 0), m="fell", rad=.003)
    dreh([(.012, 0), (.009, .018), (0, .036)], "#3a3f4c", (0, .112, .14), (PI / 2 + .15, 0, 0), m="keramik", n=14); ball(.009, "#ffffff", (0, .121, .146), m="keramik", s=(1.3, .7, 1), sub=2)
    for e in (-1, 1): ball(.0125, "#ff7a2a", (e * .036, .122, .115), m="keramik", s=(.5, 1, 1), sub=2); ball(.006, "#0c0d12", (e * .042, .122, .117), m="keramik", s=(.5, 1, 1), sub=2)
def taubenbein(): rohr([(0, 0, 0), (0, -.045, -.004), (0, -.07, 0)], .0065, "#e07a6a", m="gummi", k=8); [rohr([(0, -.07, 0), (sin(a) * .035, -.074, cos(a) * .035)], [.006, .003], "#e07a6a", m="gummi", k=6) for a in (-.6, 0, .6, PI)]
def fluegel():  # prawy; nasada w 0, wzdłuż +x; film odbija i macha
    for i in range(7): a = -.15 - i * .19; L = .19 - i * .012; box(L, .006, .034, "#5b6478" if i < 2 else "#a9b2c0" if i % 2 else "#8d97a8", (.05 + cos(a) * L * .5, -.002 * i, sin(a) * L * -.5 * -1 - .0), (0, -a, 0), m="fell", rad=.003, seg=2)
    ball(.05, "#a9b2c0", (.045, .006, .01), m="fell", s=(1.25, .28, .8), sub=3); [box(.012, .008, .06, "#3b4254", (.06 + i * .035, .009, -.03), (0, .3, 0), m="fell", rad=.002, seg=1) for i in range(2)]
def fluegel_zu(): ball(.075, "#a9b2c0", (0, 0, -.02), m="fell", s=(.3, .72, 1.5), sub=4); [box(.012, .04 - i * .006, .13, ("#8d97a8", "#5b6478", "#8d97a8")[i], (.012, -.012 - i * .012, -.075 - i * .02), (0.12, 0, 0), m="fell", rad=.004, seg=2) for i in range(3)]; [box(.01, .05, .014, "#3b4254", (.021, .0, -.03 - i * .035), (.35, 0, 0), m="fell", rad=.003, seg=1) for i in range(2)]
def flasche(k):
    c = ("#2f9a48", "#7a4a26", "#7cc3f0")[k]; dreh([(0, .006), (.034, 0), (.04, .008), (.041, .12), (.038, .145), (.02, .178), (.0165, .2), (.0165, .245)], c, m="keramik", n=28, winkel=60); dreh([(.0415, .035), (.0425, .037), (.0425, .098), (.0415, .1)], "#fff8e8", m="papier", n=28); dreh([(.0427, .055), (.0432, .056), (.0432, .076), (.0427, .077)], ("#ffc021", "#ff4d3d", "#2f6fe0")[k], m="papier", n=28); torus(.018, .003, c, (0, .236, 0), (PI / 2, 0, 0), m="keramik", n=20, k=6); zyl(.0185, .014, "#e8c040", (0, .25, 0), m="chrom", n=21, fase=.002); [box(.003, .013, .003, "#b88a18", (cos(a) * .0188, .25, sin(a) * .0188), m="chrom", rad=0) for a in [i * PI / 7 for i in range(14)]]
def becher(): dreh([(0, .004), (.032, 0), (.034, .003), (.046, .118), (.049, .121), (.046, .124), (.043, .119), (.033, .01), (0, .012)], "#fdfaf2", m="papier", n=32, winkel=50); dreh([(.0385, .035), (.0405, .036), (.0445, .085), (.0435, .086)], "#17a05a", m="karton", n=32); dreh([(.049, .12), (.051, .124), (.049, .134), (.043, .138), (.041, .134), (0, .133)], "#2a2d38", m="plastik", n=32); box(.012, .003, .02, "#0c0d12", (0, .135, .028), m="plastik", rad=.001, seg=1); torus(.013, .003, "#ffffff", (0, .062, .0435), (.08, 0, 0), m="papier", n=18, k=5)
def spielball():
    from mathutils import Vector; import bmesh
    n = 6
    for i in range(n): c = ("#ff4d7a", "#ffffff", "#ffc021", "#ffffff", "#2f8bff", "#ffffff")[i]; netz_ball(.14, i * 2 * PI / n, (i + 1) * 2 * PI / n, c)
    [zyl(.022, .006, "#ffffff", (0, e * .139, 0), m="lack", n=20, fase=.002) for e in (-1, 1)]; [torus(.1402, .0022, "#c8ccd8", (0, 0, 0), (0, i * PI / 3, 0), m="lack", n=48, k=5) for i in range(3)]
def netz_ball(R, a0, a1, c):
    import bmesh; bm = bmesh.new(); G = [[bm.verts.new((R * sin(t) * cos(a), R * cos(t), R * sin(t) * sin(a))) for a in [a0 + (a1 - a0) * i / 8 for i in range(9)]] for t in [.02 + (PI - .04) * j / 24 for j in range(25)]]
    for x, y in zip(G, G[1:]): [bm.faces.new([x[i], x[i + 1], y[i + 1], y[i]]) for i in range(8)]
    o = M.neu(bm, "lack", c, winkel=80); import mathutils; me = o.data; s = me.polygons[100]; me.flip_normals() if s.normal.dot(s.center) < 0 else None
def konfetti(k):  # garść papierków na bruku 6,2 × 9 m, trzy odmiany w filmie obrócone
    import random; r = random.Random(k + 3)
    for i in range(46):
        c = ("#ffb0c8", "#ffd23f", "#8fe05a", "#6fd3ff", "#ff7a2d")[i % 5]; p = ((r.random() - .5) * 6.2, .012, 4.6 - r.random() * 9); w = r.random() * 6.3
        if i % 4 == 3: rohr([(p[0] + cos(w) * j * .012 + sin(j * 1.1) * .012, .012 + .012 * abs(sin(j * .8)), p[2] + sin(w) * j * .012 + cos(j * 1.1) * .012) for j in range(12)], .0035, c, m="papier", k=5)
        else: box(.045, .003, .026, c, p, (r.random() * .3, w, r.random() * .35), m="papier", rad=.001, seg=1)
def glied(): rohr([(.03 * sin(a) * 1.25, .085 * cos(a), 0) for a in [i * PI / 14 for i in range(28)]], .017, "#a3afc4", m="chrom", k=12, zu=True)
def gurt():  # 1,1 m wzdłuż y, środek 0: taśma, szwy, klamra
    box(.06, 1.1, .014, "#ff4d3d", m="stoff", rad=.005); [box(.004, 1.06, .017, "#ffd9a0", (e * .021, 0, 0), m="stoff", rad=.001, seg=1) for e in (-1, 1)]; [box(.066, .11, .022, "#c4242c", (0, e * .49, 0), m="stoff", rad=.006) for e in (-1, 1)]; [box(.05, .006, .025, "#ffd9a0", (0, e * (.46 + i * .03), 0), m="stoff", rad=.001, seg=1) for e in (-1, 1) for i in range(3)]; box(.09, .1, .03, "#c8d0dc", (0, .12, .004), m="chrom", rad=.01); box(.05, .05, .012, "#2a2d38", (0, .12, .022), m="gummi", rad=.004); [torus(.03, .008, "#c8d0dc", (0, e * .565, 0), m="chrom", n=24, k=10) for e in (-1, 1)]
def zettel(k):  # kartka DIN A4 z wygiętym rogiem i nadrukiem
    import bmesh; bm = bmesh.new(); h = lambda x, z: .012 * sin(x * 9) * sin(z * 7 + 1) + .05 * max(0, (x + z - .16)) ** 1.0 * 3 * (x + z > .16); G = [[bm.verts.new((x, h(x, z), z)) for x in [-.1 + .2 * i / 12 for i in range(13)]] for z in [-.135 + .27 * j / 16 for j in range(17)]]; [bm.faces.new([a[i], b[i], b[i + 1], a[i + 1]]) for a, b in zip(G, G[1:]) for i in range(12)]; r = bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=.0016); M.neu(bm, "papier", "#fffdf6", winkel=60)
    [rohr([(x, h(x, z) + e * .003, z) for x in [-.075 + (.15 if j % 3 else .09) * i / 10 for i in range(11)]], .0032, ("#5a8ae0", "#ff4d3d")[k] if j else "#26283a", m="papier", k=4) for j, z in enumerate([-.1 + .028 * j for j in range(7)]) for e in (-1, 1)]
def glasmutter():  # mała nakrętka: sześciokąt z otworem
    n = 6; P = [(.024, -.012), (.05, -.014), (.054, -.01), (.054, .01), (.05, .014), (.024, .012), (.022, .008), (.022, -.008), (.024, -.012)]; dreh(P, "#ffffff", m="chrom", n=6, winkel=20)
def glascent(): dreh([(0, -.006), (.05, -.006), (.055, -.004), (.055, .004), (.05, .0065), (.047, .0045), (0, .0045)], "#ffffff", m="chrom", n=36, winkel=30); [box(.004, .003, .02, "#ffffff", (-.012 + i * .012, .0055, 0), m="chrom", rad=.001, seg=1) for i in range(3)]
def marke(): box(.62, .2, .03, "#1d4fd8", m="lack", rad=.03, seg=5); [zyl(.012, .006, "#dfe4ec", (e * .285, 0, .017), (PI / 2, 0, 0), m="chrom", n=16, fase=.002) for e in (-1, 1)]
def barbier():  # słup fryzjera; spirala osobno (obraca się)
    [(dreh([(0, 0), (.1, 0), (.105, .02), (.1, .05), (.085, .07), (.08, .1), (0, .1)], "#d8dde6", (0, e * .29, 0), (0 if e > 0 else PI, 0, 0), m="chrom", n=36, winkel=30)) for e in (-1, 1)]; ball(.07, "#ffc021", (0, .43, 0), m="lack", sub=4); zyl(.082, .58, "#eaf6ff", (0, 0, 0), m="scheibe2", n=36, fase=0); [box(.05, .05, .2, "#8d96a6", (0, e * .3, -.12), m="chrom", rad=.012) for e in (-1, 1)]
def barbierspirale():
    import bmesh; from mathutils import Vector
    for k in range(6):
        c = ("#e8202a", "#ffffff", "#2f6fe0", "#ffffff", "#e8202a", "#ffffff")[k]; bm = bmesh.new(); G = [[bm.verts.new((.07 * cos(a + y * 9), y, .07 * sin(a + y * 9))) for a in [(k + i / 5) * PI / 3 for i in range(6)]] for y in [-.28 + .56 * j / 40 for j in range(41)]]; [bm.faces.new([x[i], y[i], y[i + 1], x[i + 1]]) for x, y in zip(G, G[1:]) for i in range(5)]; M.neu(bm, "lack", c, winkel=80)
def zeiger(): box(.012, .19, .006, "#e8402f", (0, .06, 0), m="lack", rad=.003, seg=2); zyl(.016, .008, "#e8402f", (0, 0, 0), (PI / 2, 0, 0), m="lack", n=20, fase=.002)
M.MOD.clear(); M.MOD.update({"glied": glied, "gurt": gurt, "zettel0": lambda: zettel(0), "zettel1": lambda: zettel(1), "glasmutter": glasmutter, "glascent": glascent, "marke": marke, "barbier": barbier, "barbierspirale": barbierspirale, "zeiger": zeiger, "katze": katze, "katzekopf": katzekopf, "zunge": zunge, "schwanz": schwanz, "pfote": pfote, "taube0": lambda: taube(0), "taube1": lambda: taube(1), "taubenbein": taubenbein, "fluegel": fluegel, "fluegel_zu": fluegel_zu, **{f"flasche{k}": (lambda k=k: flasche(k)) for k in range(3)}, "becher": becher, "spielball": spielball, "konfetti0": lambda: konfetti(0), "konfetti1": lambda: konfetti(1)})
if __name__ == "__main__": M.alle()
