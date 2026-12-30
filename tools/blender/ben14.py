# E14+: Ben, główna postać, wszystkie detale od włosów po podeszwy → public/stadt/f12/ben_*.glb. Układ stawów jak figur12 (S = 0,2), ruch i mimika zostają w R7.tsx.
# Czerwona bluza na zamek, lamówki, naszywki, pasek z łańcuszkiem, dżinsy z jasnym szwem i wywinięciem, sneakersy. Lewa strona = odbicie w filmie (zewnątrz = +x).
# blender -b --factory-startup -P tools/blender/ben14.py -- [ben_torso …]
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import figur12 as K
from figur12 import linie
from figur12 import M, S, F, g, rb, B, T, R_, platte, sp, naht, verschmelzen, aermel, hosenfalt, sohlenform, strang, schale, P_, hsh, rumpf, FARBE_, TOP
from modelle12 import box, zyl, ball, rohr, loft, neu, mit, PI
from mathutils import Vector, noise
sin, cos = math.sin, math.cos; W, SW, GB, NT, HELL = "#f7f4ec", "#15171e", "#ffc62e", "#f0a63c", "#9fbfe6"
v = lambda p: [x * S for x in p]
def rf(w, h, d, rad, f, m="stoff", p=(0, 0, 0), r=(0, 0, 0), n=6, **o): a = len(M.TEILE); q = rb(w, h, d, rad, m, p, r, n=n, **o); FARBE_(a, f); return q  # bryła w stałym kolorze
def rl(pts, q, f, m="papier", k=6, **o): return rohr([v(p) for p in pts], q * S, f, m=m, k=k, **o)
def pf(P, t, f, m="stoff", p=(0, 0, 0), r=(0, 0, 0)): a = len(M.TEILE); q = platte(P, t, m, p, r); FARBE_(a, f); return q
def stich(pts, f=NT, q=.011, an=.055, aus=.035):  # szew z pojedynczych ściegów wzdłuż łamanej
    P = [Vector(p) for p in pts]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    def bei(s):
        for i in range(len(P) - 1):
            if s <= L[i + 1] or i == len(P) - 2: return P[i].lerp(P[i + 1], max(0, min(1, (s - L[i]) / max(1e-6, L[i + 1] - L[i]))))
    s = 0
    while s + an <= L[-1] + 1e-6: rl([bei(s), bei(s + an)], q, f, k=4); s += an + aus
def text(t, h, p, r=(0, 0, 0), f=W, m="papier", dick=.03, font="Anton-Regular.ttf", weit=1.12, kante=.006):  # napis z brył, środek w p
    c = bpy.data.curves.new("txt", "FONT"); c.body = t; c.size = h * S; c.extrude = dick * S / 2; c.bevel_depth = min(kante, h * .012) * S; c.space_character = weit; c.bevel_resolution = 1; c.resolution_u = 3; c.align_x, c.align_y = "CENTER", "CENTER"; q = os.path.join(os.environ.get("SCHRIFT", ""), font)
    if os.path.exists(q): c.font = bpy.data.fonts.load(q, check_existing=True)
    else: print("BRAK czcionki", q)
    o = bpy.data.objects.new("txt", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(o); assert len(bm.faces) > 20, "pusty napis " + t; return neu(bm, m, f, v(p), r, winkel=35)
def ring(w, d, y, h, f, m="stoff", rad=.2, dick=.02):  # prostokątna opaska wokół bryły
    return rf(w + dick, h, d + dick, min(rad, h * .45), f, m, (0, y, 0), n=6)
def zipper(P, r=(0, 0, 0), breit=.052, tape=SW, q=.013):  # suwak wzdłuż prostej P0→P1 (na płaszczyźnie z = const)
    a, b = Vector(P[0]), Vector(P[1]); d = b - a; L = d.length; t = d.normalized(); s = Vector((-t.y, t.x, 0)); n = int(L / .034)
    pf([(-breit, -L / 2), (breit, -L / 2), (breit, L / 2), (-breit, L / 2)], .022, tape, "stoff", (a + b) / 2 - Vector((0, 0, .008)), (0, 0, math.atan2(t.y, t.x) - PI / 2))
    for i in range(n): c = a + t * (.017 + i * .034) + s * (.012 if i % 2 else -.012); box(.030 * S, .015 * S, .022 * S, "#dfe5ee", v(c + Vector((0, 0, .022))), (0, 0, math.atan2(s.y, s.x)), m="chrom", rad=0)
def schieber(p, l=.17, rz=0):  # wózek suwaka z zawieszką
    with mit(v(p), (0, 0, rz)): box(.075 * S, .085 * S, .045 * S, "#e8edf4", (0, 0, .03 * S), m="chrom", rad=.004, seg=2); K.T(.026, .009, "chrom", (0, -.055, .05), n=14, kk=5); box(.052 * S, l * S, .022 * S, SW, (0, -(.075 + l / 2) * S, .05 * S), m="lack", rad=.0035, seg=2); box(.03 * S, .03 * S, .026 * S, "#ff3b3b", (0, -(.045 + l) * S, .05 * S), m="lack", rad=.002, seg=1)
def niete(p, f="#e6b15a", q=.024): ball(q * S, f, v(p), m="chrom", s=(1, 1, .55), sub=2)

# ───────── włosy: z każdego pasma wiązka cienkich kosmyków w dwóch odcieniach ─────────
def strang(A, Bb, D, w, flach=.6, spitz=.04, k=1.0):
    A, Bb, D = map(Vector, (A, Bb, D)); rnd = random.Random(int(abs(A.x * 977 + A.y * 613 + A.z * 389 + D.x * 211 + D.y * 101) * 1000)); bm = bmesh.new(); C = []; R = 5; N = int(10 + w * 270)
    bez = lambda v: A * (1 - v) ** 2 + Bb * 2 * v * (1 - v) + D * v * v
    for h in range(N):
        a = rnd.uniform(0, 2 * PI); q = rnd.random() ** .5; L = rnd.uniform(.72, 1.16); v0 = rnd.uniform(0, .12); hell = rnd.random() < .34; ton = rnd.uniform(.94, 1.08) if hell else rnd.uniform(.70, .84); r0 = rnd.uniform(.0135, .0195); wx, wy, wz = (rnd.uniform(-1, 1) for _ in range(3)); ph = rnd.uniform(0, 6.3); ringe = []
        for i in range(R):
            u = i / (R - 1); v = v0 + (L - v0) * u; p = bez(v); t = ((Bb - A) * (1 - v) + (D - Bb) * v); t = t.normalized() if t.length > 1e-5 else Vector((0, 1, 0)); aus = Vector((p.x, p.y * .8, p.z)).normalized(); s = t.cross(aus); s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0)); n = s.cross(t).normalized()
            br = w * q * (1.15 - .55 * u); p = p + s * cos(a) * br + n * (sin(a) * br * flach) + Vector((wx, wy, wz)) * (.045 * u * u) + s * (.014 * sin(u * 7 + ph) * u); r = r0 * (1 - .74 * u ** 2); x = t.orthogonal().normalized(); y = t.cross(x)
            ringe.append([bm.verts.new(tuple((p + (x * cos(2 * PI * j / 3) + y * sin(2 * PI * j / 3)) * r) * S)) for j in range(3)]); C += [min(1, ton * (.84 + .24 * u))] * 3
        for x, y in zip(ringe, ringe[1:]):
            for j in range(3): bm.faces.new([x[j], x[(j + 1) % 3], y[(j + 1) % 3], y[j]])
    ob = neu(bm, "haar", "#ffffff", winkel=85); ob.data.color_attributes["Col"].data.foreach_set("color", [c for t in C for c in (lin_(t), lin_(t), lin_(t), 1)])
def lin_(t): t = max(0, min(1, t)); return ((t + .055) / 1.055) ** 2.4 if t > .04045 else t / 12.92

# ───────── faktura: splot, pikowanie, fałdy, rumieniec (w siatce i kolorze wierzchołków; modele nie mają UV) ─────────
def _g(d, w): return math.exp(-(d / w) ** 2)
def faktura(teil, mat, p, n):  # p w jednostkach S (y w górę) → (przesunięcie wzdłuż normalnej, mnożniki r g b)
    x, y, z = p; ang = math.atan2(z, x); rau = noise.noise(Vector((x * 37, y * 37, z * 37))); plam = noise.noise(Vector((x * 7, y * 7, z * 7))); d = 0; k = 1.0; gb = 1.0
    if mat == "stoff1":
        tk = sin(2 * PI * (x + 1.4 * y + z) / .058); k = .925 + .022 * tk + .065 * rau + .03 * plam; d = .0014 * tk + .0018 * rau
        nat = {"ben_torso": (.56, .10, -.40, -.63), "ben_oberarm": (-.24, -.52), "ben_unterarm": (-.40, -.57), "ben_sitz": ()}.get(teil, ())
        if y < .7:
            for q in nat:
                e = y - q; d += -.024 * _g(e, .026) + .010 * _g(abs(e) - .085, .05); k *= 1 - .26 * _g(e, .020)
                if abs(e) < .030: k *= 1.22 if sin((ang * .5 + x + z) * 75) > .25 else 1.0
        if teil == "ben_unterarm": m = _g(y + .10, .17); d += .024 * m * sin(y * 46 + 2.4 * sin(ang * 2 + 1)); k *= 1 - .10 * m * max(0, -sin(y * 46 + 2.4 * sin(ang * 2 + 1)))
        if teil == "ben_oberarm": m = _g(y + .70, .14); d += .020 * m * sin(y * 44 + 2.2 * sin(ang * 2)); k *= 1 - .09 * m * max(0, -sin(y * 44 + 2.2 * sin(ang * 2)))
        rip = None
        if teil == "ben_torso" and y < -.75: rip = cos((x if abs(z) > .4 else z) * 46)
        if teil == "ben_unterarm" and y < -.70: rip = cos(ang * 34)
        if rip is not None: k = (.97 if rip > -.1 else .70) + .05 * rau; d = .008 * rip
    elif mat == "hose":
        tw = sin(2 * PI * (x * .8 + y + z * .8) / .056); k = .81 + .045 * tw + .14 * rau + .07 * plam + (.07 if noise.noise(Vector((x * 9, y * 70, z * 9))) > .25 else 0); d = .0016 * tw + .0022 * rau
        if teil in ("ben_bein_o", "ben_sitz"): k += .17 * _g(x, .26) * _g(y + .55, .38) * max(0, n[2])
        if teil == "ben_bein_u": k += .16 * _g(x, .24) * _g(y - .02, .17) * max(0, n[2])
        m = _g(y + (.02 if teil == "ben_bein_u" else .93), .13)
        if teil != "ben_sitz": d += .016 * m * sin(y * 40 + 2 * sin(ang * 2))
        sz = abs(z)
        if n[0] > .7: k *= 1 - .30 * _g(sz - .055, .014)
    elif mat == "haut":
        k = .965 + .028 * rau + .022 * plam; gb = 1 - .015 * max(0, plam)
        if teil == "ben_kopf":
            m = max(_g(math.hypot(x - q * .37, y + .14), .13) for q in (-1, 1)) * max(0, n[2]); gb -= .17 * m
            if abs(x) > .60: gb -= .10; k *= 1 - .16 * _g(math.hypot(y + .02, z + .0), .075) * max(0, abs(n[0]))
            gb -= .10 * _g(math.hypot(x, y + .10), .08)
        elif teil.startswith("ben_hand"): gb -= .12 * _g(y + .36, .05) * (1 if n[2] < 0 else .3) + .09 * _g(y + .66, .09)
    else: k = .93 + .09 * rau + .03 * plam; d = .002 * rau
    return d, k, k * gb, k * gb * (1 - (.02 if gb < 1 else 0))
KANTE = {"stoff1": .040, "hose": .040, "haut": .050, "schuh": .045}
def veredeln(teil):
    for o in M.TEILE:
        mat = o["mat"]
        if mat not in KANTE: continue
        me = o.data; bm = bmesh.new(); bm.from_mesh(me)
        for i in range(5):
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
            E = [e for e in bm.edges if e.calc_length() > KANTE[mat] * S]
            if not E: break
            bmesh.ops.subdivide_edges(bm, edges=E, cuts=1, use_grid_fill=True)
        bm.normal_update(); bm.to_mesh(me); bm.free(); me.update()
        N = [Vector(v.normal) for v in me.vertices]; a = me.color_attributes["Col"].data
        for v, n in zip(me.vertices, N):
            c = v.co; d, r, g_, b = faktura(teil, mat, (c.x / S, c.z / S, -c.y / S), (n.x, n.z, -n.y)); q = a[v.index].color; a[v.index].color = (q[0] * lin_(r), q[1] * lin_(g_), q[2] * lin_(b), 1); v.co = c + n * d * S
def mit_faktur(n, f): return lambda: (f(), veredeln(n))
def wlokna(n, seed, mitte, rozrzut, dl, f, q=.0045):  # luźne nitki przetarcia
    rnd = random.Random(seed)
    for i in range(n):
        x, y, z = (m + rnd.uniform(-r, r) for m, r in zip(mitte, rozrzut)); dx, dy = rnd.uniform(-1, 1) * dl * .5, rnd.uniform(-1, 1) * dl; rl([(x, y, z), (x + dx * .5, y + dy * .5, z + rnd.uniform(.006, .022)), (x + dx, y + dy, z + .006)], q, f, "papier", 3)

# ───────── tułów ─────────
def ben_torso():
    rumpf(staerke=1.5); Z = F + .012
    for e in (-1, 1): rf(.05, 1.42, .52, .02, "#8f0f18", p=(e * .965, -.08, 0), n=8, falt=lambda x, y, z: .006 * sin(y * 16)); [stich([(e * .994, .60, q), (e * .994, -.74, q)], W, .009) for q in (-.27, .27)]  # ciemne boki z białym szwem
    for zz, e in ((Z, 1), (-Z, -1)):  # karczek z lamówką
        rl([(-.93, .36, zz), (-.5, .33, zz + e * .012), (0, .31, zz + e * .012), (.5, .33, zz + e * .012), (.93, .36, zz)], .024, SW, "gummi", 8); stich([(-.90, .315, zz + e * .004), (-.5, .285, zz + e * .012), (0, .265, zz + e * .012), (.5, .285, zz + e * .012), (.90, .315, zz + e * .004)], "#ffd9d4", .008)
    rb(1.99, .25, 1.045, .09, "stoff1", (0, -.875, 0), k=.80, n=30, falt=lambda x, y, z: .013 * cos((x if abs(z) > .4 else z) * 46)); [ring(1.995, 1.05, y, .034, W) for y in (-.835, -.90)]; ring(1.99, 1.045, -.745, .03, SW, "gummi")
    zipper([(0, -.985, Z + .012), (0, .74, Z + .012)]); schieber((0, .50, Z + .02), .19); [stich([(e * .085, .72, Z + .008), (e * .085, -.74, Z + .008)], "#ffb0a8", .008) for e in (-1, 1)]; [rl([(e * .068, .76, Z + .006), (e * .068, -.74, Z + .006)], .014, SW, "gummi", 6) for e in (-1, 1)]
    n = len(M.TEILE); T(.52, .19, "stoff1", (0, .98, -.06), (PI / 2 + .24, 0, 0), n=44, kk=14); B(.56, "stoff1", (0, .72, -.62), (1.25, .95, .56), sub=4); R_([(sin(a) * .62, .98 - .1 * cos(a), -.55 - .28 * abs(cos(a / 2))) for a in [-1.6 + 3.2 * i / 16 for i in range(17)]], .13, "stoff1", kk=10); verschmelzen(n, .0095, 5)  # kaptur
    rl([(sin(a) * .545, 1.085 + .10 * cos(a), .03 + cos(a) * .50) for a in [-2.2 + 4.4 * i / 30 for i in range(31)]], .022, SW, "gummi", 7); rl([(0, 1.02 - .055 * i, -.885 - .045 * sin(i * .55)) for i in range(10)], .014, "#a8121c", "stoff", 5); stich([(-.52, .56, -.86), (-.25, .43, -.93), (0, .40, -.945), (.25, .43, -.93), (.52, .56, -.86)], "#ffd9d4", .009)
    for e in (-1, 1):  # kieszenie: łata, lamówka, suwak
        Q = [(.13, -.72), (.80, -.72), (.80, -.40), (.52, -.06), (.13, -.06)]; platte(Q if e > 0 else sp(Q), .055, "stoff1", (0, 0, F - .012), k=.92); stich([(e * .165, -.095, Z + .040), (e * .165, -.69, Z + .040), (e * .765, -.69, Z + .040), (e * .765, -.415, Z + .040)], "#ffd9d4", .009); stich([(e * .165, -.095, Z + .040), (e * .50, -.095, Z + .040)], "#ffd9d4", .009)
        zipper([(e * .775, -.385, Z + .040), (e * .535, -.090, Z + .040)], breit=.036); schieber((e * .56, -.12, Z + .045), .09, e * .62)
    # naszywki: tarcza „BEN”, okrągła z miastem, mała metka
    SCH = [(-.17, .17), (.17, .17), (.18, -.02), (.12, -.13), (0, -.20), (-.12, -.13), (-.18, -.02)]
    with mit(v((.50, .09, Z + .002))): pf([(x * 1.14, y * 1.13) for x, y in SCH], .035, W); pf(SCH, .05, SW); text("BEN", .185, (.012, .050, .056), f=GB, dick=.010, weit=1.42, kante=.0008); [box(.045 * S, .05 * S * (1 + i % 2), .012 * S, W, v(((i - 1.5) * .055, -.075 + .012 * (i % 2), .056)), m="papier", rad=0) for i in range(4)]
    with mit(v((-.50, .10, Z + .002))):
        zyl(.185 * S, .036 * S, W, v((0, 0, .015)), (PI / 2, 0, 0), m="stoff", n=36); zyl(.165 * S, .046 * S, "#2f8fe6", v((0, 0, .018)), (PI / 2, 0, 0), m="stoff", n=36); [box(w * S, hh * S, .014 * S, f, v((x, -.10 + hh / 2, .046)), m="papier", rad=.001, seg=1) for x, w, hh, f in ((-.095, .05, .11, W), (-.04, .05, .19, GB), (.018, .05, .14, W), (.075, .055, .10, "#ff4a4a"))]; ball(.030 * S, "#fff1a8", v((.085, .075, .046)), m="papier", s=(1, 1, .3), sub=2)
    rf(.13, .085, .03, .01, GB, p=(.80, -.875, Z + .035)); text("STADT", .055, (.80, -.875, Z + .056), f=SW, dick=.01)
    for q, L in ((-1, .52), (1, .66)):  # sznurki z węzłem i metalową końcówką
        T(.052, .019, "chrom", (q * .25, .80, F + .03), n=20, kk=7); rl([(q * .25, .80, F + .03), (q * .262, .66, F + .085), (q * .255, .80 - L * .6, F + .08), (q * .275, .80 - L, F + .075)], .031, W, "stoff", 9); [rl([(q * .252 - .028, .69 - i * .085, F + .108), (q * .252 + .028, .66 - i * .085, F + .110)], .007, "#cfc8b8", k=4) for i in range(int(L * 9))]; ball(.046 * S, W, v((q * .275, .80 - L, F + .075)), m="stoff", sub=2); rl([(q * .275, .77 - L, F + .075), (q * .277, .67 - L, F + .072)], .034, "#e4e9f0", "chrom", 9)
    text("STADT", .46, (0, -.16, -F - .035), (0, PI, 0), W, dick=.035); text("SEIT 2026", .125, (0, -.47, -F - .030), (0, PI, 0), GB, dick=.03); [rl([(-.62, y, -F - .028), (.62, y, -F - .028)], .014, W, k=5) for y in (.10, -.39)]
    # pasek: skóra, klamra, szlufki, łańcuszek
    rf(1.98, .17, 1.035, .05, "#1b1512", "leder" if "leder" in getattr(M, "FEIN", ()) else "gummi", (0, -1.045, 0), n=8); K.R_([(-.13, -1.115, .545), (.13, -1.115, .545), (.13, -.985, .545), (-.13, -.985, .545)], .026, "chrom", zu=True); box(.02 * S, .06 * S, .02 * S, "#e8edf4", v((.02, -1.05, .56)), m="chrom", rad=.002, seg=1); [rf(.07, .20, .03, .012, "#2f4f8f", p=(x, -1.045, .53)) for x in (-.45, .45)]
    N = 17
    for i in range(N): u = i / (N - 1); K.T(.040, .0125, "chrom", (.40 + .46 * u, -1.09 - .34 * sin(PI * u) ** .8, .565 - .04 * u), (0, PI / 2 if i % 2 else 0, .9 - 1.8 * u), n=14, kk=5)

# ───────── ręce ─────────
def ben_oberarm():
    n = len(M.TEILE); B(.455, "stoff1", (0, 0, 0), (.96, .66, .97), sub=4); rb(.86, .94, .88, .27, "stoff1", (0, -.36, 0), falt=lambda x, y, z: 1.25 * aermel(x, y, z), n=18); verschmelzen(n, .0085, 4)
    for q, f in ((-.105, W), (.105, W), (0, SW)): rl([(.13, .285, q), (.30, .20, q), (.405, .05, q), (.437, -.12, q), (.440, -.45, q), (.436, -.76, q)], .034 if f == W else .020, f, "stoff" if f == W else "gummi", 7)  # lampasy
    rl([(cos(a) * .425, .075 + .05 * cos(a), sin(a) * .435) for a in [2 * PI * i / 36 for i in range(36)]], .012, "#a8121c", "stoff", 5, zu=True); stich([(cos(a) * .440, .015 + .05 * cos(a), sin(a) * .450) for a in [PI * .62 + 2 * PI * .76 * i / 30 for i in range(31)]], "#ffb0a8", .008)
def ben_unterarm():
    f = lambda x, y, z: (x * (1 - .1 * (.5 - y)), y, z * (1 - .1 * (.5 - y))); rb(.78, .98, .78, .24, "stoff1", (0, -.36, 0), falt=lambda x, y, z: 1.5 * aermel(x, y - .1, z), n=20, form=f)
    for q, c in ((-.105, W), (.105, W), (0, SW)): rl([(.402, .06, q), (.402, -.30, q), (.386, -.70, q)], .032 if c == W else .019, c, "stoff" if c == W else "gummi", 7)
    n = len(M.TEILE); platte([(-.17, .17), (-.10, .24), (.10, .24), (.17, .17), (.17, -.17), (.10, -.24), (-.10, -.24), (-.17, -.17)], .045, "stoff1", (0, -.17, -.372), (0, PI, 0)); FARBE_(n, "#8f0f18"); stich([(-.13, .0, -.424), (-.13, -.30, -.424), (0, -.37, -.424), (.13, -.30, -.424), (.13, .0, -.424), (0, .03, -.424), (-.13, 0, -.424)], "#ffd9d4", .009)  # łata na łokciu
    rb(.72, .27, .72, .09, "stoff1", (0, -.835, 0), k=.80, n=22, falt=lambda x, y, z: .014 * cos(math.atan2(z, x) * 34)); [ring(.725, .725, y, .032, W) for y in (-.80, -.865)]; ring(.74, .74, -.715, .035, SW, "gummi"); ring(.70, .70, -.955, .024, SW, "gummi")
def hand_(curl):
    n = len(M.TEILE); rb(.62, .46, .36, .15, "haut", (0, -.2, 0), n=10); B(.17, "haut", (-.2, -.2, .06), (1, 1.2, .9)); E = []
    for i, q in enumerate((-1.5, -.5, .5, 1.5)):
        L = (.27, .33, .35, .27)[i]; c = curl * (.8 + i * .12); x = q * .152; y, z, a = -.36, 0, c; P = [(x, y + .06, z)]
        for j in range(3): y -= cos(a) * L / 2.6; z += sin(a) * L / 2.6; P.append((x + q * .012 * j, y, z)); a += c * .9
        R_(P, [.086, .088, .080, .073], "haut", kk=12); B(.088, "haut", P[1], (1, .8, 1.04)); B(.075, "haut", P[-1]); E.append((P[-1], a - c * .9))
    R_([(-.2, -.12, .05), (-.33, -.22, .1), (-.4, -.36, .15), (-.41, -.45, .17)], [.11, .1, .09, .078], "haut", kk=12); B(.081, "haut", (-.41, -.45, .17)); verschmelzen(n, .0048, 3)
    for (x, y, z), a in E: ball(.050 * S, "#ffe3d3", v((x, y + sin(a) * -.02 + .004, z - cos(a) * .058 - .004)), (a * .9, 0, 0), m="keramik", s=(1, 1.25, .42), sub=2)  # paznokcie
    ball(.052 * S, "#ffe3d3", v((-.452, -.455, .205)), (0, -.8, 0), m="keramik", s=(1, 1.25, .42), sub=2); [rl([(q * .152 - .045, -.345, -.172), (q * .152 + .045, -.345, -.172)], .009, "#d79a78", "papier", 4) for q in (-1.5, -.5, .5, 1.5)]
def ben_uhr():  # smartwatch na lewym nadgarstku
    rf(.70, .15, .70, .06, SW, "gummi", (0, -1.0, 0), n=6); rf(.36, .30, .10, .05, "#d9dee8", "chrom", (0, -1.0, -.37), n=6); rf(.30, .25, .03, .04, "#0c0e14", "lack", (0, -1.0, -.425), n=4); text("14", .15, (0, -.985, -.443), (0, PI, 0), "#5dff9a", "leucht", .008); [box(.05 * S, .014 * S, .008 * S, f, v((.075 - i * .075, -1.085, -.443)), m="leucht", rad=0) for i, f in enumerate(("#ff4a4a", "#ffc62e", "#4ab4ff"))]; zyl(.022 * S, .03 * S, "#ff3b3b", v((.195, -.97, -.37)), (0, 0, PI / 2), m="lack", n=12, fase=.001)

# ───────── nogi (kieszeń i szew zewnętrzny = +x) ─────────
def ben_bein_o():
    rb(.92, 1.14, .92, .2, "hose", (0, -.55, 0), falt=lambda x, y, z: 1.35 * hosenfalt(x, y, z), n=20); Z = .472
    for d in (-.024, .024): stich([(.470, .0, d), (.474, -.5, d), (.468, -1.02, d)], NT)
    rl([(-.05, -.06, Z), (.06, -.22, Z + .010), (.22, -.29, Z + .008), (.37, -.29, .455)], .015, "#1c3260", "stoff", 6); [stich([(-.02 + k, -.06 - k * .3, Z + .010), (.08 + k * .7, -.19 - k, Z + .016), (.23, -.255 - k, Z + .012), (.37, -.255 - k, .462)], NT, .010) for k in (0, .035)]; niete((.0, -.10, Z + .012)); niete((.375, -.29, .458))
    pf([(-.085, -.06), (.085, -.06), (.085, .05), (-.085, .05)], .014, "#355c9f", p=(.235, -.155, Z - .002)); stich([(.16, -.115, Z + .017), (.31, -.115, Z + .017)], NT, .009)  # kieszonka na monety
    n = len(M.TEILE); platte([(-.25, .22), (.25, .22), (.25, -.17), (0, -.27), (-.25, -.17)], .034, "hose", (0, -.40, -.452), (0, PI, 0), k=1.08); stich([(-.22, -.21, -.492), (-.22, -.555, -.492), (0, -.64, -.492), (.22, -.555, -.492), (.22, -.21, -.492), (-.22, -.21, -.492)], NT, .010); stich([(-.2, -.36, -.492), (0, -.44, -.494), (.2, -.36, -.492)], NT, .010); rf(.09, .06, .02, .008, "#e8202a", p=(.225, -.30, -.496)); [niete((e * .235, -.195, -.490)) for e in (-1, 1)]
    for i in range(3): rl([(-.33, -.12 - i * .055, .458), (-.18, -.17 - i * .05, .476), (-.08, -.16 - i * .06, .478)], .012, "#6f97d0", "stoff", 5)  # przetarcia
    wlokna(46, 3, (-.20, -.17, .466), (.14, .09, 0), .06, "#b9cdea")
def ben_bein_u():
    rb(.9, .78, .9, .19, "hose", (0, -.14, 0), falt=lambda x, y, z: hosenfalt(x, y - .6, z) * (1.9 if y < -.1 else 1.0), n=20); Z = .458
    for d in (-.024, .024): stich([(.462, .18, d), (.466, -.1, d), (.462, -.30, d)], NT)
    pf([(-.23, .075), (-.10, .10), (.08, .085), (.22, .10), (.25, -.02), (.19, -.10), (.02, -.085), (-.13, -.11), (-.25, -.05)], .012, "#f0bd98", "papier", (-.02, .05, Z - .002)); [rl([(-.25 + .02 * sin(i * 2.3), .125 - i * .030, Z + .010), (-.02, .118 - i * .030 + .010 * sin(i * 1.7), Z + .024), (.215 + .02 * sin(i * 1.3), .128 - i * .030, Z + .010)], .0085, "#dbe8f8", "papier", 4) for i in range(6)]; [rl([(x, y, Z + .008), (x + .02 * sin(x * 40), y + e * .055, Z + .018)], .007, "#cfe0f5", "papier", 4) for e, y0 in ((1, .135), (-1, -.045)) for i in range(9) for x, y in [(-.23 + i * .055, y0)]]  # dziura na kolanie
    wlokna(90, 5, (-.02, .125, Z + .004), (.24, .012, 0), .055, "#e8f1fd"); wlokna(90, 6, (-.02, -.085, Z + .004), (.23, .012, 0), .055, "#d5e4f8")
    rf(.955, .20, .955, .06, HELL, "stoff", (0, -.415, 0), n=10, falt=lambda x, y, z: .010 * sin(math.atan2(z, x) * 6)); y = -.375  # wywinięcie: jasna lewa strona dżinsu, but zostaje widoczny
    stich([(-.42, y, .490), (.42, y, .490)], NT); stich([(.42, y, -.490), (-.42, y, -.490)], NT); [stich([(e * .490, y, -.40), (e * .490, y, .40)], NT) for e in (-1, 1)]; rf(.03, .21, .12, .012, W, p=(.482, -.415, 0))
def ben_sitz():
    rb(.9, .9, 1.7, .24, "hose", (0, -.48, .42), falt=hosenfalt, n=18); rb(.84, 1.2, .84, .2, "hose", (0, -1.18, .92), falt=hosenfalt, n=16); rf(.95, .24, .95, .07, HELL, "stoff", (0, -1.68, .92), n=8); [stich([(.462, -.30 + d, -.3), (.462, -.30 + d, 1.05)], NT) for d in (-.024, .024)]; stich([(-.4, -1.62, 1.402), (.4, -1.62, 1.402)], NT)

# ───────── but ─────────
def ben_schuh():
    kante = lambda y, k=.448, l=.638: [(math.copysign(abs(sin(t)) ** .75, sin(t)) * k, y, .1 + l * math.copysign(abs(cos(t)) ** .82, cos(t))) for t in [2 * PI * i / 56 for i in range(56)]]
    loft(sohlenform(.0, .055, 1), SW, m="gummi"); loft(sohlenform(.055, .19, 1, .016), W, m="gummi"); rl(kante(.10, .452, .642), .020, "#e8202a", "gummi", 6, zu=True); rl(kante(.18, .446, .636), .013, "#d8d2c4", "gummi", 5, zu=True); [box(2 * .425 * max(0, 1 - min(1, abs((z - .1) / .62)) ** 2.44) ** .375 * S, .022 * S, .034 * S, "#0c0d12", v((0, .003, z)), m="gummi", rad=0) for z in [-.45 + i * .080 for i in range(14)]]; [box(.012 * S, .05 * S, .030 * S, "#cfc8b8", v((e * .462, .145, -.30 + i * .07)), m="gummi", rad=0) for e in (-1, 1) for i in range(9)]
    n = len(M.TEILE); rb(.84, .48, .84, .2, "schuh", (0, .38, -.1), n=12); B(.42, "schuh", (0, .17, .3), (.98, .62, 1.0), sub=4); B(.3, "schuh", (0, .36, .14), (1.1, .7, 1.2), sub=4); verschmelzen(n, .0068, 4)
    a = len(M.TEILE); B(.36, "weiss", (0, .15, .465), (1.06, .50, .80), sub=4); [ball(.012 * S, SW, v(((i - 1) * .085, .325 - .012 * abs(i - 1) - .030 * j, .50 + j * .065)), m="gummi", s=(1, .5, 1), sub=1) for i in range(3) for j in range(2)]  # biały nosek z dziurkami
    T(.33, .072, "schuh", (0, .625, -.12), (PI / 2, 0, 0), k=.72, n=36, kk=10); rf(.42, .10, .50, .04, SW, p=(0, .54, .24), r=(.52, 0, 0), n=6); rf(.20, .09, .02, .008, W, p=(0, .715, .115), r=(-.35, 0, 0), n=3); text("BEN", .07, (0, .717, .130), (-.35, 0, 0), "#e8202a", dick=.01)
    for i in range(5):  # sznurowadła na krzyż, metalowe oczka
        y, z = .655 - i * .060, .045 + i * .098; e = 1 if i % 2 else -1
        if i < 4: rl([(-.23 * e, y - .03, z + .01), (-.08 * e, y + .045, z + .035), (.09 * e, y + .012, z + .085), (.235 * e, y - .095, z + .105)], .030, W, "stoff", 7); rl([(.23 * e, y - .035, z + .005), (.08 * e, y + .025, z + .035), (-.09 * e, y - .008, z + .085), (-.235 * e, y - .095, z + .105)], .027, "#e9e4d8", "stoff", 7)
        [K.T(.032, .012, "chrom", (q * .255, y - .045, z), (.6, q * .6, 0), n=14, kk=5) for q in (-1, 1)]
    for q in (-1, 1): rl([(q * .02, .700, .10), (q * .13, .775, .15), (q * .235, .745, .20), (q * .20, .665, .19), (q * .04, .685, .13)], .023, W, "stoff", 7); rl([(q * .02, .69, .11), (q * .13, .63, .25), (q * .20, .53, .31)], .021, W, "stoff", 7); rl([(q * .20, .53, .31), (q * .215, .49, .33)], .025, "#e8202a", "lack", 7)
    ball(.040 * S, W, v((0, .695, .115)), m="stoff", sub=2)
    for e in (-1, 1):  # trzy paski, szwy, gwiazda
        for i in range(3): rl([(e * .425, .235, .02 - i * .125), (e * .437, .36, -.045 - i * .125), (e * .405, .50, -.105 - i * .125)], .030, W, "stoff", 7)
        stich([(e * .428, .245, .13), (e * .405, .40, .085), (e * .34, .53, .03)], "#ffb0a8", .009); stich([(e * .430, .225, -.40), (e * .430, .225, .12)], "#ffb0a8", .009)
    rf(.26, .34, .05, .02, W, p=(0, .40, -.525), n=5); text("14", .17, (0, .40, -.556), (0, PI, 0), "#e8202a", dick=.012); rl([(-.05, .60, -.515), (-.05, .74, -.55), (.05, .74, -.55), (.05, .60, -.515)], .020, GB, "stoff", 7)

# ───────── fryzura: gęsta, zaczesana do góry i na bok, z pasmami w dwóch odcieniach ─────────
def ben_haar():
    schale(.40, -.36, -.05, .045, True, 34); a = M.TEILE[-1].data.color_attributes["Col"].data
    for q in a: c = q.color; q.color = (c[0] * .74, c[1] * .74, c[2] * .74, 1)
    for i in range(13): a = PI + (i - 6) / 6 * 1.90; strang(P_(a, .44, .52), P_(a, .74, .50), P_(a, .70, .20 + .05 * hsh(i, 1)), .130, .42, .18, .80 + .13 * hsh(i, 2))  # tył i boki leżą przy głowie
    for i in range(11): a = PI + (i - 5) / 5 * 1.75; strang(P_(a, .28, .66), P_(a, .66, .86), P_(a + .14, .73, .50 + .08 * hsh(i, 3)), .160, .48, .12, .86 + .13 * hsh(i, 4))
    for i in range(10): x = -.46 + i * .102; b = .17 * cos(x * 2.7); strang((x * .84, .56, .38), (x * 1.02 + .02, .90 + b, .80 - .22 * x * x), (x * 1.16 + .17 + .05 * hsh(i, 5), .84 + b + .10 * hsh(i, 6), .50 + .12 * hsh(i, 7)), .135, .62, .08, .96 + .15 * (i % 2))  # postawiona, nierówna grzywka
    for i, (x, dx, y) in enumerate(((-.40, -.10, .30), (-.24, .08, .37), (-.04, .14, .40), (.22, .16, .36), (.42, .10, .28))): strang((x, .60, .46), (x + dx * .3, .80, .74), (x + dx, y, .655 - .30 * (x + dx) ** 2), .085, .55, .06, 1.02 + .10 * (i % 2))  # kosmyki na czoło
    for i in range(8): x = -.40 + i * .115; strang((x * .8, .60, .14), (x * 1.05 + .02, 1.02 + .10 * cos(x * 2.6), .34), (x * 1.15 + .20, .92 + .14 * hsh(i, 8), .14), .155, .60, .10, .94 + .15 * hsh(i, 9))
    for i in range(7): x = -.36 + i * .12; strang((x * .8, .60, -.18), (x * 1.05 + .02, .98 + .08 * cos(x * 2.6), -.08), (x * 1.15 + .16, .84 + .12 * hsh(i, 11), -.34), .155, .60, .10, .88 + .15 * hsh(i, 12))
    for i, (x, z, k) in enumerate(((-.30, .52, 1.25), (-.05, .56, 1.30), (.18, .50, 1.22), (-.16, .30, 1.20), (.10, .26, 1.24))): strang((x, .64, z - .10), (x + .04, 1.02, z + .18), (x + .22, .98, z - .02), .060, .8, .08, k)  # jaśniejsze pasemka
    for e in (-1, 1): [strang(P_(e * (1.22 + i * .13), .60, .36), P_(e * (1.22 + i * .13), .70, .10), P_(e * (1.24 + i * .13), .655, -.10 - .05 * i), .075, .5, .2, .86 + .08 * i) for i in range(3)]  # baczki
    for i in range(19): a = (i - 9) * .135; yc = linie(a, .40, -.36, -.05); strang(P_(a, .63, yc + .17), P_(a, .69, yc + .10), P_(a + .09, .655, yc + .005 + .03 * hsh(i, 13)), .055, .35, .1, .9 + .12 * (i % 2))  # włoski na linii czoła: chowają brzeg czapy
def ben_kopf():  # głowa z uszami, nosem, obojczykiem brody i kolczykiem
    K.kopf(); n = len(M.TEILE); [B(.020, "haut", (q * .036, -.150, .655), (1.1, .7, .7), .42, sub=2) for q in (-1, 1)]; ball(.026 * S, "#f2f5fa", v((.640, -.118, .035)), m="chrom", s=(1, 1, .8), sub=2)
NAMEN = [ben_torso, ben_oberarm, ben_unterarm, ben_uhr, ben_bein_o, ben_bein_u, ben_sitz, ben_schuh, ben_haar, ben_kopf]
M.MOD.clear(); M.MOD.update({n: mit_faktur(n, f) for n, f in {**{f.__name__: f for f in NAMEN}, "ben_hand0": lambda: hand_(.4), "ben_hand1": lambda: hand_(.07)}.items()}); M.OHNE_BODEN = True
if __name__ == "__main__": M.alle()
