# E12: modele z Blendera (fazy, wygładzenie, obroty, wypalony cień kontaktowy w kolorach wierzchołków) → public/stadt/m12/<nazwa>.glb
# "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b -P tools/blender/modelle12.py -- [nazwa …]
# Układ jak w three: x w prawo, y w górę, z do widza. Nazwa materiału = rodzaj wykończenia w src/videos/stadt/Modell12.tsx.
import bpy, bmesh, math, os, random, sys, time
from mathutils import Matrix, Vector, Euler
PI = math.pi; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "public", "stadt", "m12")
C3 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # three → Blender
BUNT = ["#ff4d3d", "#2f8bff", "#ffc021", "#41c257", "#a05cf6", "#ff7a2d", "#ff5f9a", "#17b5b0"]
def lin(h):
    q = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in q) + (1,)
TEILE, STAPEL = [], [Matrix.Identity(4)]
class mit:  # przesunięcie i obrót grupy części
    def __init__(s, p=(0, 0, 0), r=(0, 0, 0), k=1.0): s.m = Matrix.Translation(p) @ Euler(r, "XYZ").to_matrix().to_4x4() @ Matrix.Scale(k, 4)
    def __enter__(s): STAPEL.append(STAPEL[-1] @ s.m)
    def __exit__(s, *a): STAPEL.pop()
def neu(bm, mat, farbe, p=(0, 0, 0), r=(0, 0, 0), glatt=True, winkel=40):
    me = bpy.data.meshes.new("t"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("t", me); bpy.context.collection.objects.link(ob)
    me.transform(C3 @ STAPEL[-1] @ Matrix.Translation(p) @ Euler(r, "XYZ").to_matrix().to_4x4()); ob["mat"] = mat; c = lin(farbe); a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", [v for _ in me.vertices for v in c])
    if glatt: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(winkel))
    TEILE.append(ob); return ob
def box(w, h, d, f, p=(0, 0, 0), r=(0, 0, 0), m="plastik", rad=.012, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts); rad = min(rad, min(w, h, d) * .48)
    if rad > .0005: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=rad, segments=seg, profile=.5, affect="EDGES")
    return neu(bm, m, f, p, r)
def dreh(profil, f, p=(0, 0, 0), r=(0, 0, 0), m="plastik", n=40, winkel=35):  # bryła obrotowa wokół y: [(promień, y)…]
    bm = bmesh.new(); ringe = []
    for q, y in profil: ringe.append([bm.verts.new((0, y, 0))] if q < 1e-5 else [bm.verts.new((q * math.cos(2 * PI * i / n), y, q * math.sin(2 * PI * i / n))) for i in range(n)])
    for a, b in zip(ringe, ringe[1:]):
        for i in range(n):
            j = (i + 1) % n; v = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]; v = [x for k, x in enumerate(v) if x not in v[:k]]
            if len(v) > 2: bm.faces.new(v)
    return neu(bm, m, f, p, r, winkel=winkel)
def zyl(q, h, f, p=(0, 0, 0), r=(0, 0, 0), m="plastik", n=28, fase=.008, q2=None):
    a, b = q, q if q2 is None else q2; k = min(fase, h * .4, min(a, b) * .4) if min(a, b) > .002 else 0; return dreh([(0, -h / 2), (max(a - k, 0), -h / 2), (a, -h / 2 + k), (b, h / 2 - k), (max(b - k, 0), h / 2), (0, h / 2)], f, p, r, m, n)
def ball(q, f, p=(0, 0, 0), r=(0, 0, 0), m="plastik", s=(1, 1, 1), sub=3, rau=0, seed=0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=q); rd = random.Random(seed)
    if rau:
        for v in bm.verts: v.co *= 1 + rau * (math.sin(v.co.x * 23 / q * .12 + seed) * math.sin(v.co.y * 19 / q * .12 + seed * 2) + (rd.random() - .5) * .6)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts); return neu(bm, m, f, p, r, winkel=70)
def torus(R, q, f, p=(0, 0, 0), r=(0, 0, 0), m="plastik", n=40, k=12, bogen=2 * PI):
    pts = [(R * math.cos(bogen * i / n), R * math.sin(bogen * i / n), 0) for i in range(n if bogen > 6.28 else n + 1)]; return rohr(pts, q, f, p, r, m, k, zu=bogen > 6.28)
def rohr(pts, q, f, p=(0, 0, 0), r=(0, 0, 0), m="plastik", k=12, zu=False):
    P = [Vector(x) for x in pts]; n = len(P); bm = bmesh.new(); R = []; up = None
    for i in range(n):
        t = ((P[(i + 1) % n] - P[i - 1]) if zu else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])).normalized(); u = (up - t * up.dot(t)).normalized() if up else t.orthogonal().normalized(); up = u; v = t.cross(u); rr = q[i] if isinstance(q, (list, tuple)) else q
        R.append([bm.verts.new(P[i] + (u * math.cos(2 * PI * j / k) + v * math.sin(2 * PI * j / k)) * rr) for j in range(k)])
    for a, b in list(zip(R, R[1:])) + ([(R[-1], R[0])] if zu else []):
        for j in range(k): bm.faces.new([a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]])
    if not zu: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    return neu(bm, m, f, p, r, winkel=50)
def loft(S, f, p=(0, 0, 0), r=(0, 0, 0), m="lack", winkel=50):  # przekroje: listy punktów tej samej długości
    bm = bmesh.new(); R = [[bm.verts.new(x) for x in s] for s in S]; k = len(S[0])
    for a, b in zip(R, R[1:]):
        for j in range(k): bm.faces.new([a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]])
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return neu(bm, m, f, p, r, winkel=winkel)
def se(a, b, n=4.5, k=40):  # superelipsa: zaokrąglony prostokąt
    o = []
    for i in range(k): t = 2 * PI * i / k; c, s = math.cos(t), math.sin(t); o.append((a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)))
    return o
def schnitt(ob, mk):  # odjęcie bryły
    n = len(TEILE); mk(); w = TEILE[n:]; del TEILE[n:]
    for x in w: md = ob.modifiers.new("b", "BOOLEAN"); md.object = x; md.operation = "DIFFERENCE"; md.solver = "EXACT"; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(x)
    ob.data.set_sharp_from_angle(angle=math.radians(40))
def blatt(L, B, f, p, r, bieg=.35, m="blatt"):  # liść z wygięciem i nerwem
    bm = bmesh.new(); V = []
    for i in range(6):
        t = i / 5; w = B * math.sin(PI * min(1, t * .92 + .08)) ** .8; y = math.sin(t * bieg * PI) * L * .3; V.append([bm.verts.new((-w, y + w * .35, t * L)), bm.verts.new((0, y, t * L)), bm.verts.new((w, y + w * .35, t * L))])
    for a, b in zip(V, V[1:]):
        for j in (0, 1): bm.faces.new([a[j], a[j + 1], b[j + 1], b[j]])
    return neu(bm, m, f, p, r, winkel=80)

# ───────── zawartość półek (stoi na y = 0, szer. ok. 1,08) ─────────
def buch(w, h, d, f, x, y=0, z=0, kipp=0):
    with mit((x, y, z), (0, 0, kipp)):
        ob = loft([[(a, b * 1, 0) for a, b in []]] , f) if False else None
        box(w, h, d, f, (0, h / 2, 0), m="papier", rad=min(.012, w * .3), seg=2); box(w * .74, h - .024, d - .01, "#fff3dc", (0, h / 2, -.012), m="papier", rad=.002, seg=1); box(w + .003, .02, d * .3, "#ffe08a", (0, h * .8, d * .36), m="metall", rad=.001, seg=1); box(w + .003, .01, d * .3, "#ffe08a", (0, h * .2, d * .36), m="metall", rad=.001, seg=1)
        if w > .06: box(w * .5, h * .26, .004, "#ffffff", (0, h * .52, d / 2 + .0015), m="papier", rad=.001, seg=1)
def buecher(x0, y, br, seed, hmax=.44):
    rd = random.Random(seed); x, i = x0, 0
    while x < x0 + br - .07: w = .045 + rd.random() * .05; k = -.16 if i % 7 == 5 else 0; buch(w, hmax * (.68 + rd.random() * .32), .28 + rd.random() * .05, BUNT[rd.randrange(8)], x + w / 2 + (.03 if k else 0), y, .06, k); x += w + .004 + (.06 if k else 0); i += 1
def topfpflanze(x=0, s=1.0, seed=1, topf="#e2643a"):
    rd = random.Random(seed)
    with mit((x, 0, 0), k=s):
        dreh([(0, 0), (.13, 0), (.15, .02), (.19, .26), (.215, .27), (.215, .33), (.19, .335), (.18, .3), (0, .3)], topf, m="ton"); dreh([(0, .3), (.18, .295)], "#4a2f1c", m="ton"); dreh([(0, 0), (.2, 0), (.23, .03), (.21, .035), (0, .03)], topf, m="ton")
        for i in range(30): a = i * 2.4; L = .26 + rd.random() * .26; h = .32 + rd.random() * .12; e = .25 + (i / 30) * .95; rohr([(0, .3, 0), (math.sin(a) * .03, h, math.cos(a) * .03)], .008, "#2f7f3f", m="blatt", k=5); blatt(L, .055 + rd.random() * .03, ["#2fae4a", "#58cc4e", "#1f8a3f", "#8be05a"][i % 4], (math.sin(a) * .03, h - .02, math.cos(a) * .03), (-(1.35 - e), a, 0), bieg=.55)
def globus(x=0):
    with mit((x, 0, 0)):
        dreh([(0, 0), (.17, 0), (.175, .02), (.12, .05), (.03, .07), (.022, .16), (0, .16)], "#8a5a34", m="holz"); torus(.255, .012, "#e8b93c", (0, .42, 0), (0, 0, -.9), m="metall", bogen=PI * 1.02)
        ball(.225, "#2f9bf0", (0, .42, 0), sub=4, m="lack"); rd = random.Random(5)
        for i in range(16): th = rd.random() * 2 * PI; ph = math.acos(2 * rd.random() - 1); q = .205; ball(.05 + rd.random() * .05, ["#6fd04a", "#ffd45c", "#58b83e"][i % 3], (q * math.sin(ph) * math.cos(th), .42 + q * math.cos(ph), q * math.sin(ph) * math.sin(th)), (0, i, i), s=(1, .8, .7), sub=2, rau=.25, seed=i, m="lack")
def teddy(x=0, f="#c47f42", h="#f0cd98"):
    with mit((x, 0, 0)):
        ball(.2, f, (0, .21, 0), s=(1, 1.1, .88), sub=4, m="fell", rau=.03); ball(.13, h, (0, .21, .085), s=(1, 1.1, .6), m="fell"); ball(.165, f, (0, .53, .02), s=(1.08, .96, .95), sub=4, m="fell", rau=.03); ball(.075, h, (0, .49, .155), s=(1.1, .85, .8), m="fell"); ball(.026, "#17131a", (0, .52, .218), s=(1.2, .8, .7), m="lack", sub=2)
        rohr([(-.035, .47, .213), (0, .458, .217), (.035, .47, .213)], .005, "#17131a", m="lack", k=6); box(.16, .07, .03, "#e8202a", (0, .385, .14), m="stoff", rad=.014); ball(.03, "#c4161c", (0, .385, .16), m="stoff", sub=2)
        for q in (-1, 1): ball(.062, f, (q * .125, .67, 0), s=(1, 1, .6), m="fell"); ball(.036, h, (q * .125, .668, .028), s=(1, 1, .5), m="fell"); ball(.021, "#17131a", (q * .06, .565, .168), m="lack", sub=2); ball(.006, "#ffffff", (q * .06 + .008, .573, .186), m="lack", sub=1); ball(.075, f, (q * .19, .27, .07), (0, 0, q * .6), s=(.85, 1.7, .85), m="fell"); ball(.085, f, (q * .125, .07, .15), s=(.95, .95, 1.5), m="fell"); ball(.05, h, (q * .125, .075, .265), s=(1, 1, .35), m="fell")
def pokal(x=0):
    with mit((x, 0, 0)):
        box(.27, .13, .22, "#2b2430", (0, .065, 0), m="lack", rad=.015); box(.16, .05, .006, "#ffd45c", (0, .065, .112), m="metall", rad=.002); dreh([(0, .13), (.085, .13), (.08, .15), (.028, .19), (.022, .26), (.05, .29), (.13, .36), (.165, .47), (.17, .57), (.182, .575), (.18, .59), (.16, .59), (.15, .47), (0, .4)], "#ffc93c", m="metall", n=48)
        for q in (-1, 1): rohr([(q * .15, .53, 0), (q * .22, .54, 0), (q * .245, .47, 0), (q * .2, .4, 0), (q * .135, .39, 0)], .014, "#ffc93c", m="metall", k=10)
def karton(w, h, d, p, ry=0):
    with mit(p, (0, ry, 0)): box(w, h, d, "#d8a463", (0, h / 2, 0), m="karton", rad=.008); box(.07, h + .004, d + .004, "#f4e2b4", (0, h / 2, 0), m="papier", rad=.002, seg=1); box(w * .3, h * .22, .004, "#1d4fd8", (w * .28, h * .7, d / 2 + .001), m="papier", rad=.001, seg=1); box(w * .3, .015, .004, "#8a5a2c", (-w * .28, h * .25, d / 2 + .001), m="papier", rad=.001, seg=1)
def vase(x, f, i):
    with mit((x, 0, 0)):
        dreh([(0, 0), (.07, 0), (.12, .06), (.14, .16), (.11, .28), (.055, .36), (.05, .42), (.075, .46), (.065, .465), (.04, .42), (0, .4)], f, m="keramik", n=44); torus(.128, .007, "#ffffff", (0, .2, 0), (PI / 2, 0, 0), m="keramik")
        for q in range(5): a = q * 1.257 + i; hx, hz = math.sin(a) * .09, math.cos(a) * .07; y = .72 + (q % 3) * .07; rohr([(0, .42, 0), (hx * .4, .58, hz * .4), (hx, y, hz)], .006, "#3fae45", m="blatt", k=6); c = BUNT[(i * 3 + q) % 8]; [ball(.026, c, (hx + math.cos(k * 1.047) * .036, y + .012, hz + math.sin(k * 1.047) * .036), s=(1, .5, 1), sub=2, m="blatt") for k in range(6)]; ball(.022, "#ffd23f", (hx, y + .02, hz), sub=2, m="blatt")
def ordner(x, f):
    with mit((x, 0, 0)): box(.1, .46, .33, f, (0, .23, 0), m="papier", rad=.008); box(.07, .17, .004, "#ffffff", (0, .3, .166), m="papier", rad=.002, seg=1); torus(.021, .006, "#d8dde6", (0, .1, .168), m="metall", n=20, k=8); [box(.05, .006, .005, "#5a6478", (0, .34 - k * .025, .169), m="papier", rad=.001, seg=1) for k in range(4)]
def topf(x=0):
    with mit((x, 0, 0)):
        dreh([(0, 0), (.2, 0), (.215, .02), (.22, .22), (.232, .23), (.228, .24), (0, .24)], "#ff4d3d", m="keramik", n=48); dreh([(.228, .24), (.225, .255), (.12, .29), (.03, .3), (0, .3)], "#e8eef6", m="chrom", n=48); ball(.032, "#26283a", (0, .325, 0), m="plastik")
        for q in (-1, 1): rohr([(q * .215, .17, -.05), (q * .27, .175, -.045), (q * .285, .175, 0), (q * .27, .175, .045), (q * .215, .17, .05)], .014, "#26283a", m="plastik", k=10)
INH = {"buecher": lambda k: (buecher(-.53, 0, 1.06, k), box(1.1, .035, .44, "#e8bd80", (0, .6, 0), m="holz", rad=.006), buecher(-.53, .62, .6, k + 9), ball(.13, "#ffc93c", (.32, .75, .05), m="metall", sub=4)),
 "pflanze": lambda k: (topfpflanze(-.18, 1.05, k), topfpflanze(.33, .62, k + 3, "#2f8bff")), "globus": lambda k: (globus(-.24), buecher(.1, 0, .42, k)), "kiste": lambda k: (karton(.6, .4, .42, (-.18, 0, 0), .06), karton(.42, .3, .34, (-.12, .4, 0), -.2), karton(.3, .26, .3, (.33, 0, .06), .3)),
 "vasen": lambda k: [vase((i - 1) * .36, ["#ff5f9a", "#17b5b0", "#ffc021"][i], i) for i in range(3)], "akten": lambda k: [ordner((i - 4) * .115, "#2b3b6a" if i % 3 else "#ff4d3d") for i in range(9)], "topf": lambda k: (topf(-.2), [dreh([(0, 0), (.08, 0), (.14, .018), (.135, .024), (0, .012)], ["#ffffff", "#6fd3ff"][i % 2], (.3, i * .022, 0), m="keramik") for i in range(6)]), "pokal": lambda k: (pokal(-.22), buecher(.1, 0, .42, k)), "teddy": lambda k: (teddy(-.2), karton(.32, .24, .3, (.3, 0, 0), .2), topfpflanze(.3, .0001, 2) if False else None)}
ART = list(INH)
# ───────── regał EGÅL ─────────
FB, FH, FT, FD = 1.12, 1.36, .6, .07
def regal(sp, re, leer, k, f="#edc083", dk="#c98f4c"):
    W, H = sp * FB + (sp + 1) * FD, re * FH + (re + 1) * FD
    for i in range(sp + 1):
        x = -W / 2 + FD / 2 + i * (FB + FD); box(FD, H, FT, f, (x, H / 2, 0), m="holz", rad=.012); box(FD * .9, H - .02, .006, dk, (x, H / 2, FT / 2), m="holz", rad=.002, seg=1)
        for j in range(re + 1):
            y = FD / 2 + j * (FH + FD); dreh([(0, 0), (.03, 0), (.028, .008), (.012, .011), (.01, .004), (0, .004)], "#d8dde6", (x, y, FT / 2 + .002), (PI / 2, 0, 0), m="chrom", n=24); box(.034, .005, .006, "#6a7488", (x, y, FT / 2 + .011), (0, 0, .7), m="metall", rad=.001, seg=1)
    for j in range(re + 1): y = FD / 2 + j * (FH + FD); box(W - .01, FD, FT - .012, f, (0, y, 0), m="holz", rad=.01); box(W - .03, FD * .9, .006, dk, (0, y, FT / 2 - .004), m="holz", rad=.002, seg=1)
    box(W + .1, .075, FT + .08, dk, (0, H + .035, 0), m="holz", rad=.022, seg=4)
    for i in range(sp):
        for j in range(re):
            if (i, j) in leer: continue
            px, py = (i - (sp - 1) / 2) * (FB + FD), FD + j * (FH + FD); box(FB, FH, .018, "#fbe2b4", (px, py + FH / 2, -FT / 2 + .02), m="holz", rad=.003, seg=1)
            with mit((px, py, .02)): INH[ART[(i * 4 + j * 5 + k) % len(ART)]](i * 7 + j * 3 + k)
# ───────── rekwizyty ─────────
def mutter():
    bm = bmesh.new(); a = [bm.verts.new((math.cos(i * PI / 3 + PI / 6), math.sin(i * PI / 3 + PI / 6), -.36)) for i in range(6)]; f = bm.faces.new(a); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, .72), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.07, segments=5, profile=.5, affect="EDGES")
    ob = neu(bm, "chrom", "#dfe6f2"); schnitt(ob, lambda: zyl(.56, 2, "#dfe6f2", r=(PI / 2, 0, 0), n=64, fase=0))
    for q in (-1, 1): dreh([(.56, 0), (.66, .05), (.88, .055), (.9, .0)], "#eef3fb", (0, 0, q * .35), (q * PI / 2, 0, 0), m="chrom", n=64)
    pts = [(.545 * math.cos(t * .3), .545 * math.sin(t * .3), -.34 + t * .3 / (2 * PI) * .1) for t in range(143)]; rohr(pts, .034, "#aab6cc", m="chrom", k=8)
def schrauber():
    O, K = "#ff7a1a", "#23252f"
    loft([[(a, b + .175, z) for a, b in se(w, h, 3.2)] for z, w, h in ((-.135, .045, .045), (-.12, .066, .068), (-.03, .075, .08), (.08, .075, .08), (.15, .068, .072), (.2, .055, .058))], O, m="plastik")
    loft([[(a, b + .175, z) for a, b in se(w, h, 2)] for z, w, h in ((-.165, .035, .035), (-.155, .052, .052), (-.115, .058, .058))], K); [box(.012, .05, .02, "#0f1016", (math.sin(a) * .058, .175 + math.cos(a) * .058, -.13), (0, 0, -a), rad=.003, seg=1) for a in [i * PI / 5 for i in range(10)]]
    loft([[(a, y, b + z) for a, b in se(w, d, 3)] for y, w, d, z in ((-.17, .046, .06, .012), (-.1, .038, .05, .004), (0, .037, .05, 0), (.07, .042, .058, .004), (.13, .05, .075, .012))], K, m="gummi"); [box(.078, .008, .06, "#3a3e4e", (0, -.12 + i * .026, -.004), m="gummi", rad=.003, seg=1) for i in range(7)]
    loft([[(a, y, b + .028) for a, b in se(w, d, 5)] for y, w, d in ((-.262, .066, .1), (-.25, .075, .11), (-.19, .076, .112), (-.175, .06, .09))], O); box(.156, .02, .226, K, (0, -.205, .028), rad=.006); box(.05, .03, .006, "#7dff6a", (0, -.225, .142), m="leucht", rad=.002)
    box(.03, .066, .03, "#ff4d3d", (0, .055, .062), (.25, 0, 0), rad=.01); box(.07, .018, .1, "#7dff6a", (0, .258, .03), m="leucht", rad=.006); box(.004, .05, .13, "#ffffff", (.0765, .175, .02), m="papier", rad=.001, seg=1); box(.004, .05, .13, "#ffffff", (-.0765, .175, .02), m="papier", rad=.001, seg=1)
def futter():  # kręci się wokół z
    dreh([(0, 0), (.05, 0), (.056, .012), (.056, .055), (.05, .062), (.05, .07), (.044, .1), (.024, .13), (0, .13)], "#2b2f3a", r=(PI / 2, 0, 0), m="metall", n=36); [box(.008, .045, .006, "#4a5064", (math.cos(a) * .056, math.sin(a) * .056, .035), (PI / 2, 0, a + PI / 2), m="metall", rad=.002, seg=1) for a in [i * PI / 9 for i in range(18)]]; zyl(.015, .11, "#d8dde6", (0, 0, .18), (PI / 2, 0, 0), m="chrom", n=6); dreh([(0, 0), (.011, 0), (.006, .03), (0, .034)], "#c8ccd8", (0, 0, .234), (PI / 2, 0, 0), m="chrom", n=8)
def glas():
    dreh([(0, 0), (.2, 0), (.235, .03), (.24, .06), (.24, .42), (.22, .47), (.19, .5), (.19, .54)], "#d6f1ff", m="glas", n=56, winkel=60); dreh([(.2, .52), (.215, .525), (.215, .6), (.205, .615), (0, .615)], "#ffc93c", m="metall", n=56); [box(.008, .07, .008, "#e8a51c", (math.cos(i * PI / 18) * .215, .563, math.sin(i * PI / 18) * .215), (0, -i * PI / 18, 0), m="metall", rad=.002, seg=1) for i in range(36)]
def megafon():
    dreh([(.045, 0), (.05, .1), (.075, .2), (.13, .32), (.215, .42), (.235, .43), (.24, .445), (.225, .447), (.2, .43), (.12, .33), (.06, .2), (0, .16)], "#ffffff", r=(0, 0, -PI / 2), m="lack", n=56); dreh([(.232, .425), (.25, .43), (.25, .455), (.232, .46), (.225, .447)], "#ff4d3d", r=(0, 0, -PI / 2), m="lack", n=56); zyl(.085, .16, "#ff4d3d", (-.05, 0, 0), (0, 0, PI / 2), m="lack", n=40, fase=.02); zyl(.04, .06, "#26283a", (-.15, 0, 0), (0, 0, PI / 2)); zyl(.03, .12, "#26283a", (.3, 0, 0), (0, 0, PI / 2), q2=.055)
    rohr([(-.05, -.07, 0), (-.03, -.16, 0), (-.045, -.27, 0)], [.03, .027, .03], "#26283a", m="gummi"); box(.02, .05, .025, "#ffc021", (0, -.12, 0)); rohr([(-.1, .08, 0), (-.06, .16, 0), (.03, .16, 0), (.06, .1, 0)], .012, "#26283a")
def rad(x, z, R=.21, B=.17):
    s = 1 if z > 0 else -1
    with mit((x, R, z), (s * PI / 2, 0, 0)):
        dreh([(R * .62, -B / 2), (R * .92, -B / 2), (R, -B / 2 + .03), (R, B / 2 - .03), (R * .92, B / 2), (R * .62, B / 2)], "#1b1c22", m="gummi", n=48); [box(.012, B * .9, .012, "#101116", (math.cos(i * PI / 18) * R, 0, math.sin(i * PI / 18) * R), (0, -i * PI / 18, 0), m="gummi", rad=.003, seg=1) for i in range(36)]
        dreh([(R * .64, B / 2 - .03), (R * .64, B / 2 - .005), (R * .56, B / 2 - .012), (R * .5, B / 2 - .05), (0, B / 2 - .05)], "#e6ebf4", m="chrom", n=48); [box(R * .5, .02, .035, "#e6ebf4", (math.cos(i * 2 * PI / 5) * R * .32, B / 2 - .025, math.sin(i * 2 * PI / 5) * R * .32), (0, -i * 2 * PI / 5, 0), m="chrom", rad=.008) for i in range(5)]; zyl(.035, .03, "#ff4d3d", (0, B / 2 - .012, 0), m="lack")
def auto():
    W = "#ffffff"  # biel = kolor nadaje film
    S = [(-.99, .25, .2, .5), (-.97, .34, .17, .58), (-.9, .4, .16, .63), (-.7, .435, .155, .66), (-.2, .445, .15, .655), (.3, .445, .15, .64), (.62, .435, .155, .6), (.86, .41, .165, .54), (.96, .35, .18, .48), (.99, .26, .22, .42)]
    K = loft([[(x, (a + b) / 2 + v, u) for u, v in se(w, (b - a) / 2, 5, 48)] for x, w, a, b in S], W, m="lack")
    schnitt(K, lambda: [zyl(.255, .24, W, (x, .21, q * .42), (PI / 2, 0, 0), n=48, fase=0) for x in (-.6, .6) for q in (-1, 1)])
    for x in (-.6, .6):
        for q in (-1, 1): torus(.262, .018, "#2a2c36", (x, .21, q * .425), m="gummi", bogen=PI, n=30); rad(x, q * .36)
    g = [(.6, -.76, .47, .405), (.7, -.7, .4, .385), (.82, -.62, .28, .35), (.92, -.52, .16, .315), (.95, -.46, .1, .29)]
    loft([[((a + b) / 2 + u * (b - a) / 2, y, v) for u, v in se(1, w, 6, 48)] for y, a, b, w in g], "#8fd6ff", m="scheibe")
    loft([[((a + b) / 2 + u * (b - a) / 2, y, v) for u, v in se(1, w, 6, 48)] for y, a, b, w in ((.915, -.55, .17, .325), (.945, -.53, .15, .325), (.975, -.46, .07, .28), (.985, -.36, -.03, .2))], W, m="lack")
    for q in (-1, 1):
        rohr([(.47, .6, q * .395), (.3, .8, q * .36), (.15, .93, q * .315)], .024, W, m="lack", k=8); rohr([(-.75, .6, q * .395), (-.64, .82, q * .35), (-.53, .93, q * .315)], .034, W, m="lack", k=8); rohr([(-.1, .62, q * .41), (-.14, .93, q * .32)], .024, "#20222c", k=8); rohr([(-.7, .655, q * .43), (.45, .645, q * .43)], .01, "#e6ebf4", m="chrom", k=8)
        loft([[(.4 + z, .7 + b, q * (.43 + a_ * .5) + q * a) for a, b in se(.045, .035, 3, 20)] for z, a_ in ((-.04, .1), (.0, .1), (.04, .1))], W, m="lack"); box(.13, .022, .022, "#e6ebf4", (.02, .5, q * .447), m="chrom", rad=.009); box(.13, .022, .022, "#e6ebf4", (-.5, .52, q * .447), m="chrom", rad=.009)
        for x in (.24, -.12, -.6): rohr([(x, .22, q * .447), (x + .01, .4, q * .452), (x, .62, q * .44)], .0035, "#3a3e4e", m="gummi", k=5)
        dreh([(0, 0), (.075, 0), (.08, .02), (.06, .035), (0, .045)], "#fff8d8", (.955, .43, q * .25), (0, 0, -PI / 2), m="leucht"); torus(.08, .012, "#e6ebf4", (.968, .43, q * .25), (0, PI / 2, 0), m="chrom"); box(.03, .15, .09, "#ff2a35", (-.965, .5, q * .27), m="leucht", rad=.012); ball(.02, "#ffa53a", (.955, .33, q * .3), m="leucht", sub=2)
    box(.06, .1, .74, "#2a2c36", (.955, .23, 0), rad=.03); box(.06, .1, .74, "#2a2c36", (-.955, .24, 0), rad=.03); box(.02, .075, .3, "#17181f", (.985, .36, 0), rad=.008); [box(.012, .008, .28, "#e6ebf4", (.997, .335 + i * .024, 0), m="chrom", rad=.002, seg=1) for i in range(3)]; zyl(.03, .012, "#e6ebf4", (1.0, .43, 0), (0, 0, PI / 2), m="chrom"); box(.012, .08, .3, "#ffffff", (-.99, .33, 0), m="papier", rad=.004); rohr([(-.85, .15, .2), (-1.02, .14, .2)], .025, "#c8ccd8", m="chrom"); rohr([(-.42, .98, .1), (-.55, 1.16, .1)], .005, "#17181f", k=6)
    for q in (-1, 1): rohr([(.42, .625, q * .02 + .1), (.3, .74, q * .16 + .02)], .006, "#17181f", k=6); loft([[(.02 - .3 * i, .72 + b, q * .16 + a) for a, b in se(.1, .13, 3, 20)] for i in (0, .25)], "#26283a", m="stoff")
def roller():
    W = "#ffffff"; loft([[(x, .135 + b, a) for a, b in se(w, h, 4, 28)] for x, w, h in ((-.36, .05, .02), (-.33, .085, .028), (.2, .085, .028), (.27, .05, .03), (.33, .035, .045))], "#23252f"); box(.46, .008, .13, "#3a3e4e", (-.07, .165, 0), m="gummi", rad=.003); [box(.42, .005, .008, W, (-.07, .17, -.05 + i * .02), m="lack", rad=.001, seg=1) for i in range(6)]
    for x in (-.45, .46): torus(.085, .028, "#17181c", (x, .11, 0), m="gummi", n=36, k=12); zyl(.05, .035, "#e6ebf4", (x, .11, 0), (PI / 2, 0, 0), m="chrom"); zyl(.02, .06, W, (x, .11, 0), (PI / 2, 0, 0), m="lack")
    torus(.13, .014, W, (-.45, .11, 0), (0, 0, .4), m="lack", bogen=2, n=20); torus(.13, .014, W, (.46, .11, 0), (0, 0, .6), m="lack", bogen=2, n=20); rohr([(.33, .13, 0), (.4, .24, 0), (.36, .6, 0), (.31, 1.02, 0)], [.032, .03, .026, .024], W, m="lack"); [rohr([(.46, .11, q * .035), (.4, .25, q * .03)], .013, "#23252f") for q in (-1, 1)]
    rohr([(.28, 1.03, -.23), (.31, 1.04, -.1), (.31, 1.04, .1), (.28, 1.03, .23)], .015, "#23252f"); [zyl(.024, .11, W, (.29, 1.035, q * .19), (PI / 2, 0, 0), m="gummi") for q in (-1, 1)]; box(.05, .05, .09, "#23252f", (.33, 1.07, 0), rad=.014); box(.006, .034, .07, "#7dff6a", (.304, 1.078, 0), (0, 0, .3), m="leucht", rad=.002); ball(.032, "#fff8d8", (.375, .95, 0), m="leucht", sub=3); box(.012, .1, .1, "#1d4fd8", (.385, .62, 0), (0, 0, .1), m="papier", rad=.004); rohr([(.31, 1.02, .08), (.39, .9, .05), (.38, .6, .035), (.42, .2, .03)], .005, "#17181c", k=6)
def laterne():
    E = "#24405c"; dreh([(0, 0), (.19, 0), (.2, .03), (.17, .07), (.13, .1), (.12, .24), (.135, .27), (.1, .32), (.06, .4), (.052, .5), (.066, .53), (.05, .56), (.042, 1.3), (.055, 1.33), (.042, 1.36), (.036, 2.5), (.06, 2.54), (.05, 2.58), (.09, 2.62), (0, 2.62)], E, m="lack", n=36); [box(.02, .13, .02, E, (math.cos(i * PI / 4) * .122, .17, math.sin(i * PI / 4) * .122), (0, -i * PI / 4, 0), m="lack", rad=.006) for i in range(8)]
    dreh([(0, 2.62), (.1, 2.62), (.155, 2.9), (0, 2.9)], "#fff0b8", m="leucht", n=6); dreh([(.17, 2.9), (.2, 2.905), (.16, 2.97), (.07, 3.05), (.05, 3.1), (0, 3.1)], E, m="lack", n=6, winkel=20); ball(.035, "#ffc93c", (0, 3.13, 0), m="metall")
    for i in range(6): a = i * PI / 3; rohr([(math.cos(a) * .1, 2.62, math.sin(a) * .1), (math.cos(a) * .158, 2.9, math.sin(a) * .158)], .011, E, m="lack", k=6)
    for q in (-1, 1): rohr([(0, 2.3, 0), (q * .12, 2.36, 0), (q * .24, 2.32, 0), (q * .28, 2.24, 0), (q * .23, 2.2, 0)], .012, E, m="lack", k=8); dreh([(0, 0), (.12, .02), (.17, .1), (.15, .1), (0, .06)], "#8a5a34", (q * .27, 1.98, 0), m="ton"); rohr([(q * .27, 2.22, 0), (q * .27, 2.06, 0)], .006, E, k=5)
    rd = random.Random(3)
    for q in (-1, 1):
        for i in range(40): a = i * 2.4; R = .05 + .15 * math.sqrt(i / 40); y = 2.12 - (R - .1) * .7; (ball(.03, BUNT[(i // 2) % 8], (q * .27 + math.cos(a) * R, y + .02, math.sin(a) * R), sub=1, m="blatt") if i % 2 else blatt(.13, .03, ["#2fae4a", "#58cc4e"][i % 4 // 2], (q * .27 + math.cos(a) * R * .7, y, math.sin(a) * R * .7), (rd.random() * .9, PI / 2 - a, 0)))
def baum():
    rd = random.Random(7); B = "#8a5a38"; rohr([(0, -.05, 0), (.02, .4, .01), (-.03, .9, 0), (.02, 1.4, .02)], [.17, .11, .095, .08], B, m="rinde", k=14); [rohr([(0, .1, 0), (math.cos(a) * .13, .03, math.sin(a) * .13), (math.cos(a) * .27, -.05, math.sin(a) * .27)], [.07, .05, .02], B, m="rinde", k=8) for a in [i * 1.257 for i in range(5)]]
    K = [(0, 2.15, 0, .62), (.5, 1.85, .12, .46), (-.52, 1.9, .05, .48), (.15, 1.8, .48, .44), (-.12, 1.85, -.45, .46), (.3, 2.45, -.1, .4), (-.32, 2.45, .12, .4)]
    for x, y, z, q in K: rohr([(0, 1.25, 0), (x * .5, (1.25 + y) / 2 + .05, z * .5), (x, y, z)], [.06, .04, .02], B, m="rinde", k=8); ball(q * .86, "#2f8f3c", (x, y, z), sub=3, rau=.12, seed=int(q * 100), m="blatt")
    bm = bmesh.new(); cols = []
    for x, y, z, q in K:
        for _ in range(int(560 * q)):
            u = rd.random() * 2 - 1; t = rd.random() * 2 * PI; s = math.sqrt(1 - u * u); n = Vector((s * math.cos(t), u, s * math.sin(t))); c = Vector((x, y, z)) + n * q * (.88 + rd.random() * .2); a = (n.orthogonal().normalized() * math.cos(t * 7) + n.cross(n.orthogonal().normalized()) * math.sin(t * 7)); b = n.cross(a); L, Wd = .085 + rd.random() * .05, .04 + rd.random() * .02; up = n * .035
            v = [bm.verts.new(c - a * L), bm.verts.new(c + b * Wd + up), bm.verts.new(c + a * L), bm.verts.new(c - b * Wd + up)]; bm.faces.new(v); f = lin(["#3fae45", "#58cc4e", "#86e05a", "#2f9a40", "#b4ee6a"][rd.randrange(5)]); cols += [f] * 4
    ob = neu(bm, "blatt", "#ffffff", glatt=False); ob.data.color_attributes["Col"].data.foreach_set("color", [x for c in cols for x in c])
def tisch():
    box(1.0, .045, .56, "#f0bd78", (0, .4775, 0), m="holz", rad=.02, seg=4); box(.92, .02, .48, "#2f8bff", (0, .445, 0), m="lack", rad=.008); box(.9, .1, .42, "#2f6fd8", (0, .385, -.01), m="lack", rad=.012)
    for q in (-1, 1): rohr([(q * .45, .43, -.2), (q * .46, .2, -.21), (q * .47, .03, -.23), (q * .47, .02, .23), (q * .46, .2, .21), (q * .45, .43, .2)], .021, "#ff7a2d", m="lack", k=12); [zyl(.03, .02, "#26283a", (q * .47, .01, z), m="gummi") for z in (-.22, .22)]
    with mit((-.28, .5, .03), (0, .2, 0)): box(.25, .03, .33, "#ff5f9a", (0, .015, 0), m="papier", rad=.005); box(.235, .02, .315, "#ffffff", (.006, .034, 0), m="papier", rad=.003, seg=1); [box(.18, .002, .006, "#6a9adf", (0, .045, -.12 + i * .034), m="papier", rad=.0005, seg=1) for i in range(8)]
    with mit((.3, .5, .13), (0, -.2, 0)): loft([[(x, .035 + b, a) for a, b in se(.042, .033, 2.6, 24)] for x in (-.12, -.11, .11, .12)], "#a05cf6", m="stoff"); rohr([(-.11, .069, 0), (.11, .069, 0)], .004, "#ffc93c", m="metall", k=6)
    for i in range(3): rohr([(.02 + i * .05, .508, .02), (.06 + i * .05, .508, .2)], .0085, BUNT[i * 3 % 8], m="lack", k=6); dreh([(0, 0), (.0085, 0), (.002, .024), (0, .026)], "#f4d9a8", (.06 + i * .05, .508, .2), (PI / 2, .2, 0), m="holz", n=6)
    dreh([(0, .012), (.03, .0), (.05, .02), (.056, .055), (.045, .088), (.022, .094), (.008, .08), (0, .08)], "#ff2f3a", (.4, .5, -.12), m="keramik", n=32); rohr([(.4, .58, -.12), (.408, .612, -.118)], .004, "#6a4326", k=5); blatt(.06, .016, "#58cc4e", (.405, .6, -.12), (0, 1.2, 0))
    with mit((.64, 0, .04), (0, -.3, .06)): loft([[(a, y, b) for a, b in se(w, d, 3.4, 32)] for y, w, d in ((.0, .15, .08), (.03, .17, .1), (.26, .165, .1), (.36, .12, .075), (.385, .05, .035))], "#17b5b0", m="stoff"); loft([[(a, y, b + .1) for a, b in se(w, .035, 3.4, 28)] for y, w in ((.05, .1), (.07, .12), (.18, .12), (.2, .1))], "#0f8f8b", m="stoff"); rohr([(-.04, .38, 0), (-.03, .43, 0), (.03, .43, 0), (.04, .38, 0)], .01, "#26283a", m="stoff"); zyl(.03, .008, "#ffe03a", (.06, .27, .1), (PI / 2, 0, 0), m="papier")
MOD = {"regal32": lambda: regal(3, 2, {(1, 0)}, 0), "regal22": lambda: regal(2, 2, set(), 4), "regal23": lambda: regal(2, 3, set(), 2), "mutter": mutter, "schrauber": schrauber, "futter": futter, "glas": glas, "megafon": megafon, "auto": auto, "roller": roller, "laterne": laterne, "baum": baum, "tisch": tisch, "teddy": lambda: teddy(0), "pflanze": lambda: topfpflanze(0, 1, 4)}

def backe(name):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    TEILE.clear(); t0 = time.time(); MOD[name](); mats = {}
    for o in TEILE: mats.setdefault(o["mat"], []).append(o)
    fertig = []
    for m, obs in mats.items():
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = o.data.name = m; o.data.materials.clear(); mt = bpy.data.materials.get(m) or bpy.data.materials.new(m); o.data.materials.append(mt)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode="OBJECT"); fertig.append(o)
    # cień kontaktowy: promienie z każdego wierzchołka po półkuli (BVH), z podłogą na y = 0
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for o in fertig:
        if o.name in ("glas", "leucht"): continue
        b = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons]
    G = max(max(abs(v.x) for v in V), max(abs(v.z) for v in V)); boden = name not in ("mutter", "schrauber", "futter", "megafon")
    if boden: b = len(V); V += [Vector((x * 9, y * 9, -.002)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F.append([b, b + 1, b + 2, b + 3])
    T = BVHTree.FromPolygons(V, F); D = min(.5, .3 * G); R = []; N = 26
    for i in range(N): z = 1 - (i + .5) / N; q = math.sqrt(1 - z * z); a = i * 2.39996; R.append(Vector((q * math.cos(a), q * math.sin(a), z)))
    for o in fertig:
        if o.name in ("glas", "leucht"): continue
        at = o.data.color_attributes["Col"].data; me = o.data
        for v in me.vertices:
            n = v.normal; w = n.to_track_quat("Z", "Y"); s = 0; p = v.co + n * .004
            for r in R:
                h = T.ray_cast(p, w @ r, D)
                if h[0] is not None: s += 1 - h[3] / D
            k = max(.28, 1 - 1.15 * s / N); k = k ** 1.1; c = at[v.index].color; at[v.index].color = (c[0] * k, c[1] * k * (.985 + .015 * k), c[2] * k, 1)
    for o in fertig: o.data.color_attributes.active_color = o.data.color_attributes["Col"]; o.data.color_attributes.render_color_index = 0
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, name + ".glb"); bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", export_yup=True, export_materials="EXPORT", export_vertex_color="ACTIVE", export_animations=False, export_apply=True)
    print(f"MODELL {name}: {sum(len(o.data.polygons) for o in fertig)} ścian, {os.path.getsize(p) // 1024} kB, materiały {sorted(mats)}, {time.time() - t0:.1f} s", flush=True)
wahl = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for n in wahl or MOD: backe(n)
