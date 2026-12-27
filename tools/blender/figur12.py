# E12+: części postaci z Blendera → public/stadt/f12/<nazwa>.glb. Rig, twarze i taniec zostają w R7.tsx; tu same bryły w układzie stawów R7 (S = 0,2).
# Kolor nadaje film: materiał = kanał (haut, stoff1, stoff2, hose, schuh, sohle, haar, hut1, hut2), wierzchołki niosą odcień i cień.
# blender.exe -b --factory-startup -P tools/blender/figur12.py -- [nazwa …]
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import modelle12 as M
from modelle12 import box, dreh, zyl, ball, torus, rohr, loft, neu, mit, PI
M.OUT = os.path.join(os.path.dirname(M.OUT), "f12"); S = .2
sin, cos = math.sin, math.cos
def g(k): v = max(0, min(255, round(255 * k))); return f"#{v:02x}{v:02x}{v:02x}"  # szarość = mnożnik koloru kanału
def rb(w, h, d, rad, m, p=(0, 0, 0), r=(0, 0, 0), k=1.0, falt=None, n=14, form=None):  # zaokrąglona bryła z fałdami; wymiary w S
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=n, use_grid_fill=True); H = Vector((w / 2, h / 2, d / 2)); rad = min(rad, *H)
    for v in bm.verts:
        q = Vector((v.co.x * H.x, v.co.y * H.y, v.co.z * H.z)); i = Vector([max(-(a - rad), min(a - rad, b)) for a, b in zip(H, q)]); e = q - i; e = e.normalized() if e.length > 1e-6 else Vector((0, 0, 1)); q = i + e * rad
        if form: q = Vector(form(*q))
        if falt: q += e * falt(*q)
        v.co = q * S
    return neu(bm, m, g(k), [x * S for x in p], r, winkel=75)
def B(q, m, p, s=(1, 1, 1), k=1.0, r=(0, 0, 0), sub=3): return ball(q * S, g(k), [x * S for x in p], r, m, s, sub)
def T(R, q, m, p, r=(0, 0, 0), k=1.0, n=36, kk=8, **o): return torus(R * S, q * S, g(k), [x * S for x in p], r, m, n, kk, **o)
def R_(pts, q, m, k=1.0, kk=8, **o): return rohr([[x * S for x in a] for a in pts], [x * S for x in q] if isinstance(q, (list, tuple)) else q * S, g(k), m=m, k=kk, **o)
def platte(P, t, m, p=(0, 0, 0), r=(0, 0, 0), k=1.0, bauch=0):  # wycięty kształt z miękkim brzegiem
    bm = bmesh.new(); vs = [bm.verts.new((x * S, y * S, 0)) for x, y in P]; f = bm.faces.new(vs); q = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, t * S), verts=[v for v in q["geom"] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(.03, t * .4) * S, segments=2, profile=.5, affect="EDGES"); return neu(bm, m, g(k), [x * S for x in p], r, winkel=40)
sp = lambda P: [(-x, y) for x, y in P][::-1]
def naht(pts, m, k=.72, q=.012): R_(pts, q, m, k, 5)
def verschmelzen(n0, voxel, glatt=4):  # bryły od n0 → jedna gładka
    o = M.TEILE[n0:]; mat = o[0]["mat"]; bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; del M.TEILE[n0:]
    a = ob.modifiers.new("r", "REMESH"); a.mode = "VOXEL"; a.voxel_size = voxel; b = ob.modifiers.new("s", "SMOOTH"); b.factor = .5; b.iterations = glatt; bpy.ops.object.modifier_apply(modifier="r"); bpy.ops.object.modifier_apply(modifier="s"); me = ob.data
    if "Col" in me.color_attributes: me.color_attributes.remove(me.color_attributes["Col"])
    c = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", [1.0] * (4 * len(me.vertices))); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); ob["mat"] = mat; M.TEILE.append(ob)

# ───────── ręce i nogi ─────────
def hand(curl):  # lewa i prawa: film odbija w x; kciuk po stronie −x
    n = len(M.TEILE); rb(.6, .44, .34, .15, "haut", (0, -.2, 0), n=8); B(.17, "haut", (-.2, -.2, .06), (1, 1.2, .9))
    for i, q in enumerate((-1.5, -.5, .5, 1.5)):
        L = .25 if i in (0, 3) else .32; c = curl * (.8 + i * .12); x = q * .152; y, z, a = -.36, 0, c; P = [(x, y + .06, z)]
        for j in range(3): y -= cos(a) * L / 2.6; z += sin(a) * L / 2.6; P.append((x + q * .012 * j, y, z)); a += c * .9
        R_(P, [.085, .083, .078, .07], "haut", kk=10); B(.071, "haut", P[-1])
    R_([(-.2, -.12, .05), (-.33, -.22, .1), (-.4, -.36, .15), (-.41, -.45, .17)], [.11, .1, .09, .078], "haut", kk=10); B(.08, "haut", (-.41, -.45, .17)); verschmelzen(n, .0058, 3)
def aermel(x, y, z):  # fałdy rękawa: skośne, mocniejsze przy łokciu
    a = math.atan2(z, x); t = max(0, min(1, (-y - .1) / .8)); return .016 * (.3 + t) * sin(y * 17 + sin(a * 2) * 1.6) + .008 * sin(a * 5 + y * 6)
def oberarm(haut=False, kurz=False):
    m = "haut" if haut else "stoff1"; n = len(M.TEILE); B(.455, m, (0, 0, 0), (.96, .66, .97), sub=4); rb(.86, .94, .88, .27, m, (0, -.36, 0), falt=None if haut else aermel, n=16)
    if haut: B(.36, m, (0, -.34, .14), (.95, 1.1, .85), sub=4)
    verschmelzen(n, .0095, 5)
    if kurz: rb(.93, .12, .95, .05, "stoff1", (0, -.72, 0), k=.82, n=6); naht([(cos(a) * .47, -.68, sin(a) * .47) for a in [i * PI / 12 for i in range(25)]], "stoff1", .65)
def unterarm(haut=False, art="buend"):
    f = lambda x, y, z: (x * (1 - .1 * (.5 - y)), y, z * (1 - .1 * (.5 - y))); rb(.78, .98, .78, .24, "haut" if haut else "stoff1", (0, -.36, 0), falt=None if haut else (lambda x, y, z: aermel(x, y - .1, z) * 1.1), n=16, form=f)
    if haut: return
    if art == "buend":
        rb(.7, .24, .7, .09, "stoff1", (0, -.83, 0), k=.86, n=12, falt=lambda x, y, z: .012 * cos(math.atan2(z, x) * 30)); T(.33, .03, "stoff1", (0, -.73, 0), (PI / 2, 0, 0), k=.8)
    else:
        rb(.72, .14, .72, .05, "weiss", (0, -.88, 0), n=6); rb(.8, .1, .8, .04, "stoff1", (0, -.79, 0), k=.88, n=6); [zyl(.035 * S, .03 * S, "#e2b93a", (.4 * S, -(.5 + i * .12) * S, -.12 * S), (0, 0, PI / 2), m="chrom", n=12) for i in range(3)]
def hosenfalt(x, y, z): a = math.atan2(z, x); return .014 * sin(y * 13 + sin(a) * 2.2) + .007 * sin(a * 4 + y * 5)
def bein_o():
    rb(.92, 1.14, .92, .2, "hose", (0, -.55, 0), falt=hosenfalt, n=16); [naht([(q * .455, .0 - j * .2, .0) for j in range(6)], "hose", .7, .016) for q in (-1, 1)]; naht([(-.28, -.16, .475), (-.1, -.24, .485), (.12, -.24, .485), (.3, -.16, .475)], "hose", .6)
    for q in (-1, 1): platte([(-.2, -.2), (.2, -.2), (.2, .18), (-.2, .18)], .05, "hose", (0, -.3, -.5 if q < 0 else -.5), (0, PI, 0), .92) if q > 0 else None
def bein_u():
    rb(.9, .98, .9, .19, "hose", (0, -.24, 0), falt=lambda x, y, z: hosenfalt(x, y - .6, z) * (1.5 if y < -.2 else .9), n=16); rb(.98, .17, .98, .07, "hose", (0, -.58, 0), k=.82, n=8, falt=lambda x, y, z: .01 * sin(math.atan2(z, x) * 6)); T(.485, .012, "hose", (0, -.525, 0), (PI / 2, 0, 0), k=.6); [naht([(q * .45, .15 - j * .12, .0) for j in range(6)], "hose", .7, .016) for q in (-1, 1)]
def bein_sitz(): rb(.9, .9, 1.7, .24, "hose", (0, -.48, .42), falt=hosenfalt, n=16); rb(.84, 1.2, .84, .2, "hose", (0, -1.18, .92), falt=hosenfalt, n=14); rb(.92, .15, .92, .06, "hose", (0, -1.7, .92), k=.82, n=6)
def sohlenform(y0, y1, k, dick=0): return [[((.43 + dick) * (1 - .1 * sin(max(0, cos(t)) * 0)) * math.copysign(abs(sin(t)) ** .75, sin(t)) * S, y * S, (.1 + (.62 + dick) * math.copysign(abs(cos(t)) ** .82, cos(t))) * S) for t in [2 * PI * i / 40 for i in range(40)]] for y in (y0, y1)]
def schuh():  # sportowy: bieżnik, podeszwa, nosek, język, sznurówki, pasek
    loft(sohlenform(.0, .05, 1), g(.55), m="sohle"); loft(sohlenform(.05, .17, 1, .012), g(1), m="sohle"); T_ = [2 * PI * i / 48 for i in range(49)]; R_([(math.copysign(abs(sin(t)) ** .75, sin(t)) * .448, .11, .1 + .638 * math.copysign(abs(cos(t)) ** .82, cos(t))) for t in T_], .014, "sohle", .6, 5)
    for i in range(14): box(.8 * S, .02 * S, .03 * S, g(.4), (0, .003, (-.44 + i * .083) * S), m="sohle", rad=0)
    n = len(M.TEILE); rb(.84, .44, .84, .2, "schuh", (0, .36, -.1), n=10); B(.42, "schuh", (0, .17, .3), (.98, .62, 1.0)); B(.3, "schuh", (0, .36, .14), (1.1, .7, 1.2)); verschmelzen(n, .0085, 5)
    B(.405, "schuh", (0, .15, .36), (1.03, .56, .98), .86); rb(.7, .13, .74, .06, "schuh", (0, .59, -.12), k=.8, n=8); rb(.4, .08, .46, .035, "schuh", (0, .5, .24), (.52, 0, 0), k=.74, n=6)
    for i in range(4): y, z = .62 - i * .062, .06 + i * .108; R_([(-.24, y - .05, z), (-.1, y + .025, z + .02 * (-1) ** i), (.1, y + .025, z - .02 * (-1) ** i), (.24, y - .05, z)], .028, "weiss"); [T(.03, .012, "chrom", (q * .25, y - .055, z), (.6, q * .5, 0), n=12, kk=5) for q in (-1, 1)]
    for q in (-1, 1): R_([(q * .02, .66, .06), (q * .16, .72, .1), (q * .2, .66, .15), (q * .03, .64, .08)], .02, "weiss", kk=6); R_([(q * .02, .65, .07), (q * .12, .6, .2), (q * .17, .54, .24)], .018, "weiss", kk=6); loft([[(q * x * S, y * S, z * S) for x, y, z in ((.41, .22, -.36), (.41, .3, -.36), (.43, .3, -.36), (.43, .22, -.36))], [(q * x * S, y * S, z * S) for x, y, z in ((.425, .4, .12), (.425, .47, .12), (.45, .47, .12), (.45, .4, .12))]], g(1), m="sohle")
def schuh_fein():
    loft(sohlenform(0, .1, 1), g(1), m="sohle"); n = len(M.TEILE); rb(.82, .44, .82, .2, "schuh", (0, .32, -.1), n=10); B(.41, "schuh", (0, .12, .33), (.98, .66, 1.02)); verschmelzen(n, .0085, 6); R_([(-.36, .16, .34), (-.2, .3, .38), (0, .345, .4), (.2, .3, .38), (.36, .16, .34)], .013, "schuh", .6, 6); rb(.68, .1, .7, .045, "schuh", (0, .54, -.12), k=.7, n=6); [R_([(-.17, .5 - i * .05, .14 + i * .07), (.17, .5 - i * .05, .14 + i * .07)], .02, "schuh", .5, 6) for i in range(3)]; rb(.8, .1, .4, .03, "sohle", (0, .05, -.32), n=4)

# ───────── tułowia (środek 0, od −1 do +1 S) ─────────
F = .5
def rumpf(m="stoff1", staerke=1.0, w=1.94):
    def f(x, y, z): return .016 * staerke * (sin(y * 7 + x * 3.2 + (1.5 if z < 0 else 0)) * (.35 + max(0, -y) * .9) + .5 * sin(x * 9 - y * 5) * max(0, -y)) - .02 * math.exp(-((abs(x) - .85) ** 2 + (y - .5) ** 2) * 9)
    rb(w, 1.96, .98, .22, m, falt=f, n=26); [naht([(q * w / 2 * .995, .55 - j * .3, 0) for j in range(6)], m, .74, .013) for q in (-1, 1)]
def knopf(y, x=0, z=F + .06, m="stoff2", r=.075): zyl(r * S, .045 * S, g(1), (x * S, y * S, z * S), (PI / 2, 0, 0), m=m, n=20, fase=.003); T(r * .74, .012, m, (x, y, z + .024), k=.7, n=18, kk=5); [B(.011, m, (x + a, y + b, z + .026), k=.3, sub=1) for a in (-.02, .02) for b in (-.02, .02)]
def kragen(m, k=1.0, w=.5): [platte(q([(.03, -.16), (w, .12), (w * .92, .32), (.08, .14)]), .08, m, (0, .9, .44), (-.32, 0, 0), k) for q in (lambda P: P, sp)]; R_([(sin(a) * .47, 1.03, cos(a) * .46 - .02) for a in [.5 + (2 * PI - 1) * i / 24 for i in range(25)]], .095, m, k, 10)
def guertel(): rb(2.0, .18, 1.07, .06, "guertel", (0, -.93, 0), n=10); R_([(-.12, -1.02, .57), (.12, -1.02, .57), (.12, -.84, .57), (-.12, -.84, .57)], .026, "gold", zu=True); R_([(0, -.93, .58), (.1, -.93, .59)], .016, "gold"); [box(.09 * S, .24 * S, .03 * S, g(.8), (x * S, -.93 * S, .55 * S), m="hose", rad=.004, seg=1) for x in (-.6, .6)]; [B(.014, "guertel", (.2 + i * .09, -.93, .545), k=.3, sub=1) for i in range(4)]
def tasche(x, y, w, h, m="stoff1", k=.92, klappe=False, z=F):
    rb(w, h, .09, .035, m, (x, y, z), k=k, n=8); naht([(x - w / 2 + .03, y + h / 2 - .04, z + .05), (x - w / 2 + .03, y - h / 2 + .03, z + .05), (x + w / 2 - .03, y - h / 2 + .03, z + .05), (x + w / 2 - .03, y + h / 2 - .04, z + .05)], m, .68, .008)
    if klappe: platte([(-w * .53, h * .5), (w * .53, h * .5), (w * .53, h * .24), (0, h * .06), (-w * .53, h * .24)], .06, m, (x, y + .02, z + .03), k=k * .92); knopf(y + h * .22, x, z + .11, "weiss", .045)
def hals(m="stoff1", k=.86): T(.43, .08, m, (0, .97, 0), (PI / 2, 0, 0), k=k, n=40, kk=10); T(.5, .014, m, (0, .955, 0), (PI / 2, 0, 0), k=.68, n=40, kk=5)
def t_tee(): rumpf(); hals(); guertel()
def t_stripes():
    rumpf(); hals(); guertel()
    for y in (-.62, -.15, .32): rb(1.968, .2, 1.008, .05, "stoff2", (0, y, 0), n=20, falt=lambda x, yy, z, y=y: .016 * (sin((yy + y) * 7 + x * 3.2 + (1.5 if z < 0 else 0)) * (.35 + max(0, -y) * .9)))
def t_blouse(): rumpf(); kragen("weiss"); rb(.17, 1.8, .05, .02, "stoff1", (0, -.05, F), k=.94, n=8); [knopf(y, 0, F + .04, "weiss", .055) for y in (.55, .2, -.15, -.5)]
def t_apron():
    rumpf(); hals(); platte([(-.74, -.97), (.74, -.97), (.74, .1), (.46, .62), (-.46, .62), (-.74, .1)], .08, "stoff2", (0, 0, F)); [R_([(q * .42, .58, F + .05), (q * .44, .85, F - .02), (q * .4, 1.0, .2), (q * .3, 1.02, -.2)], .045, "stoff2", .8) for q in (-1, 1)]; tasche(0, -.55, .84, .44, "stoff2", .92, z=F + .09); naht([(-.7, -.93, F + .09), (-.7, .08, F + .09), (-.44, .58, F + .09), (.44, .58, F + .09), (.7, .08, F + .09), (.7, -.93, F + .09)], "stoff2", .7, .01); [R_([(q * .1, -.3, -F - .06), (q * .34, -.2, -F - .1), (q * .36, -.4, -F - .1), (q * .06, -.32, -F - .07)], .035, "stoff2", .85) for q in (-1, 1)]
def t_hoodie():
    rumpf(staerke=1.35); rb(2.0, .24, 1.05, .09, "stoff1", (0, -.88, 0), k=.86, n=26, falt=lambda x, y, z: .01 * cos((x if abs(z) > .4 else z) * 42)); T(.5, .02, "stoff1", (0, .7, F - .52), (PI / 2, 0, 0), .8) if False else None
    n = len(M.TEILE)  # kaptur leżący na karku
    T(.52, .19, "stoff1", (0, .98, -.06), (PI / 2 + .24, 0, 0), n=44, kk=14); B(.56, "stoff1", (0, .72, -.62), (1.25, .95, .56), sub=4); R_([(sin(a) * .62, .98 - .1 * cos(a), -.55 - .28 * abs(cos(a / 2))) for a in [-1.6 + 3.2 * i / 16 for i in range(17)]], .13, "stoff1", kk=10); verschmelzen(n, .011, 6); naht([(0, .98 - .05 * i, -.9 - .02 * sin(i)) for i in range(9)], "stoff1", .7)
    platte([(-.66, -.36), (.66, -.36), (.66, -.05), (.44, .3), (-.44, .3), (-.66, -.05)], .11, "stoff1", (0, -.4, F - .03), k=.94); [naht([(q * .63, -.44, F + .09), (q * .43, -.13, F + .09)], "stoff1", .62, .012) for q in (-1, 1)]; naht([(-.42, -.13, F + .085), (.42, -.13, F + .085)], "stoff1", .7, .01)
    for q, L in ((-1, .5), (1, .6)): R_([(q * .2, .78, F + .02), (q * .21, .6, F + .06), (q * .23, .78 - L, F + .05)], .032, "stoff2"); R_([(q * .23, .78 - L, F + .05), (q * .232, .68 - L, F + .05)], .042, "chrom"); T(.05, .018, "chrom", (q * .2, .79, F + .02), n=16, kk=6)
def t_suit():
    rumpf(staerke=.6); platte([(-.46, .95), (.46, .95), (0, -.42)], .05, "weiss", (0, 0, F - .035)); platte([(-.1, .7), (.1, .7), (.17, -.22), (0, -.42), (-.17, -.22)], .07, "stoff2", (0, 0, F + .015)); rb(.27, .2, .14, .06, "stoff2", (0, .78, F + .05), k=.85, n=5); [platte(q([(.02, -.46), (.42, .28), (.62, .3), (.56, .5), (.72, .62), (.5, .97), (.4, .97)]), .09, "stoff1", (0, 0, F + .01), k=.84) for q in (lambda P: P, sp)]; kragen("weiss"); [knopf(y, 0, F + .045, "gold") for y in (-.56, -.8)]; tasche(-.6, -.55, .5, .12, k=.85); tasche(.6, -.55, .5, .12, k=.85); rb(.44, .06, .05, .02, "stoff1", (.6, .2, F), k=.8, n=4); platte([(-.16, 0), (.16, 0), (.12, .2), (.02, .1), (-.06, .24)], .04, "weiss", (.6, .22, F)); naht([(0, -.5, F + .015), (0, -.96, F + .01)], "stoff1", .55, .012)
def t_uniform():
    rumpf(staerke=.7); kragen("stoff1", 1.0); rb(.2, 1.8, .05, .02, "stoff1", (0, -.05, F), k=.93, n=8); platte([(-.09, .72), (.09, .72), (.16, -.5), (0, -.7), (-.16, -.5)], .07, "stoff2", (0, 0, F + .025)); rb(.25, .19, .13, .05, "stoff2", (0, .8, F + .06), k=.85, n=5); rb(.32, .055, .04, .015, "gold", (0, .1, F + .11), n=3); [tasche(q * .56, .18, .54, .5, klappe=True) for q in (-1, 1)]; guertel()
    for q in (-1, 1): rb(.5, .08, .56, .03, "stoff2", (q * .78, .99, 0), n=5); [rb(.52, .085, .05, .015, "gold", (q * .78, 1.0, z), n=3) for z in (-.06, .08)]; knopf_ = B(.045, "gold", (q * .6, 1.05, 0), (1, .6, 1), sub=2)
    dreh([(0, .05 * S), (.07 * S, .045 * S), (.1 * S, 0)], "#f0c63c", (-.56 * S, .58 * S, (F + .03) * S), (PI / 2, 0, 0), m="gold", n=8, winkel=15); [R_([(-.56 + cos(a) * .05, .58 + sin(a) * .05, F + .05), (-.56 + cos(a) * .15, .58 + sin(a) * .15, F + .03)], [.03, .008], "gold", kk=5) for a in [i * PI / 4 for i in range(8)]]
def t_cardigan():
    def strick(x, y, z): return .009 * sin((x if abs(z) > .4 else z) * 26) * (1 if abs(y) < .8 else 0) + .01 * sin(y * 7 + x * 3)
    rb(1.95, 1.96, .99, .22, "stoff1", falt=strick, n=34); platte([(-.4, .96), (.4, .96), (0, .12)], .04, "weiss", (0, 0, F - .02)); kragen("weiss", w=.42); [platte(q([(-.09, -.97), (.09, -.97), (.09, .05), (.54, .97), (.36, .97), (-.09, .14)]), .09, "stoff1", (0, 0, F + i * .015), k=.84) for i, q in enumerate((lambda P: P, sp))]; [knopf(y, 0, F + .13, r=.085) for y in (-.05, -.33, -.61, -.87)]
    for q in (-1, 1): tasche(q * .58, -.5, .52, .5, k=.95); rb(.55, .12, .11, .035, "stoff1", (q * .58, -.27, F + .005), k=.82, n=10, falt=lambda x, y, z: .006 * cos(x * 60))
    rb(2.0, .2, 1.04, .07, "stoff1", (0, -.92, 0), k=.84, n=26, falt=lambda x, y, z: .01 * cos((x if abs(z) > .4 else z) * 42))
def t_tank():
    n = len(M.TEILE); rb(1.94, 1.96, .96, .24, "haut", n=16); [B(.42, "haut", (q * .42, .36, .3), (1.1, .78, .62)) for q in (-1, 1)]; [B(.3, "haut", (q * .7, .92, -.05), (1.3, .5, 1)) for q in (-1, 1)]; verschmelzen(n, .013, 5); rb(1.99, 1.27, 1.03, .16, "stoff1", (0, -.36, 0), n=26, falt=lambda x, y, z: .008 * cos((x if abs(z) > .4 else z) * 40) + .012 * sin(y * 9 + x * 3)); guertel()
    P = [(-.93, -.3), (.93, -.3), (.93, .3), (.62, .52), (.52, .98), (.3, .98), (.24, .56), (0, .46), (-.24, .56), (-.3, .98), (-.52, .98), (-.62, .52), (-.93, .3)]; platte(P, .14, "stoff1", (0, 0, F + .03)); platte(P, .1, "stoff1", (0, 0, -F + .03), (0, PI, 0)); [R_([(q * .41, .97, F + .08), (q * .41, 1.03, .1), (q * .41, 1.0, -F)], .1, "stoff1", .95) for q in (-1, 1)]
def rucksack():  # plecy w z = 0, patrzy na −z
    rb(1.3, 1.5, .66, .28, "stoff1", (0, 0, -.33), n=14, falt=lambda x, y, z: .014 * sin(y * 6 + x * 4)); rb(.92, .62, .26, .12, "stoff1", (0, -.32, -.7), k=.86, n=10); R_([(sin(a) * .56, .28 + cos(a) * .4, -.64) for a in [-1.9 + 3.8 * i / 18 for i in range(19)]], .025, "chrom"); R_([(-.36, -.08, -.83), (.36, -.08, -.83)], .022, "chrom"); T(.14, .045, "stoff1", (0, .8, -.3), k=.7, n=20); [R_([(q * .42, .66, -.02), (q * .5, .7, .3), (q * .52, .2, 1.1) if False else (q * .48, .6, .1), (q * .42, -.55, .0)], .07, "stoff1", .75) for q in (-1, 1)]; rb(.14, .1, .04, .02, "gold", (.2, -.16, -.84), n=3)

# ───────── głowa, włosy, czapki (środek głowy 0, twarz +z) ─────────
HR, HH, HC = .62, 1.22, .24
def kopf():
    h = HH / 2; P = [(0, -h)] + [(HR - HC + cos(a) * HC, -h + HC + sin(a) * HC) for a in [-PI / 2 + i * PI / 16 for i in range(9)]] + [(HR, y) for y in (-.2, 0, .2)] + [(HR - HC + cos(a) * HC, h - HC + sin(a) * HC) for a in [i * PI / 16 for i in range(9)]] + [(0, h)]; dreh([(a * S, b * S) for a, b in P], g(1), m="haut", n=56, winkel=80)
    B(.09, "haut", (0, -.1, HR), (1, .86, .9), .98, sub=4)
    for q in (-1, 1):
        with mit((q * HR * 1.02 * S, -.02 * S, -.02 * S), (0, q * .35, -q * .1)): B(.165, "haut", (0, 0, 0), (.4, 1, .8)); R_([(q * .05, -.1, .05), (q * .07, .02, .12), (q * .07, .12, .06), (q * .06, .13, -.05), (q * .05, .02, -.1)], .026, "haut", .96); B(.07, "haut", (q * .05, -.01, .03), (.4, 1, .8), .72, sub=2)
def hals_(): dreh([(.42 * S, -.17 * S), (.36 * S, -.05 * S), (.34 * S, .08 * S), (.36 * S, .17 * S)], g(.96), m="haut", n=32, winkel=80)
hsh = lambda i, k: (lambda x: x - math.floor(x))(sin(i * 127.1 + k * 311.7) * 43758.5453)
gl = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, x)))
def linie(a, st, na, ko): w = abs(a); return st - .05 * gl(w / .95) if w < .95 else st - .05 + (ko - st + .05) * gl((w - .95) / .16) if w < 1.32 else ko + (.2 - ko) * gl((w - 1.32) / .1) if w < 1.78 else .2 + (na - .2) * gl((w - 1.78) / .22)
def netz(nu, nv, f, k, zu=False, m="haar"):
    bm = bmesh.new(); fl = bm.loops.layers  # noqa
    R = [[bm.verts.new([c * S for c in f(i / nu, j / nv)]) for i in range(nu if zu else nu + 1)] for j in range(nv + 1)]
    for a, b in zip(R, R[1:]):
        for i in range(nu): j = (i + 1) % len(a); bm.faces.new([a[i], a[j], b[j], b[i]])
    kk = [k(i / nu, j / nv) for j in range(nv + 1) for i in range(nu if zu else nu + 1)]; bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if x.calc_area() < 1e-12]) if False else None; ob = neu(bm, m, "#ffffff", winkel=85); ob.data.color_attributes["Col"].data.foreach_set("color", [v for q in kk for v in (q, q, q, 1)]); return ob
TOP, R0 = .61, .62 * 1.02
def schale(st, na, ko, dick, dach, ril, hoch=0):
    rc = .24; yo = TOP - rc + dick * .6
    def f(u, v):
        a = (u - .5) * 2 * PI; y0 = linie(a, st, na, ko); rl = 1 + .02 * cos(a * ril) * (1 - gl((v - .72) / .28) if dach else 1)
        if v < .06: r = R0 * .985 + (v / .06) * (dick + R0 * .015); y = y0 - .02 * sin(v / .06 * PI)
        elif not dach: r = R0 + dick; y = y0 + (.5 - y0) * ((v - .06) / .94)
        elif v < .5: r = R0 + dick; y = y0 + (yo - y0) * (v - .06) / .44
        elif v < .75: k = (v - .5) / .25 * PI / 2; r = R0 + dick - rc + rc * cos(k); y = yo + (rc + hoch * .5) * sin(k)
        else: k = (v - .75) / .25; r = (R0 + dick - rc) * (1 - k) + 1e-4; y = yo + rc + hoch * .5 + hoch * .5 * sin(k * PI / 2)
        return (sin(a) * r * rl, y, cos(a) * r * rl)
    netz(ril * 5, 24, f, lambda u, v: .82 + .16 * cos((u - .5) * 2 * PI * ril) * .5 + .1 * v, zu=True)
def strang(A, Bb, D, w, flach=.6, spitz=.04, k=1.0):  # pasmo z rowkami
    A, Bb, D = map(Vector, (A, Bb, D))
    def f(u, v):
        p = A * (1 - v) ** 2 + Bb * 2 * v * (1 - v) + D * v * v; t = ((Bb - A) * (1 - v) + (D - Bb) * v).normalized(); aus = Vector((p.x, p.y * .8, p.z)).normalized(); s = t.cross(aus); s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0)); n = s.cross(t).normalized(); a = 2 * PI * u; q = w * (min(1, .45 + v * 3.2) if v < .18 else 1) * (1 if v < .4 else spitz + (1 - spitz) * (1 - ((v - .4) / .6) ** 1.7)) * (1 + .07 * cos(a * 7)); return p + s * cos(a) * q + n * sin(a) * q * flach
    netz(28, 16, f, lambda u, v: k * (.8 + .24 * v + .07 * cos(2 * PI * u * 7)), zu=True)
P_ = lambda a, r, y: (sin(a) * r, y, cos(a) * r)
def h_messy():
    schale(.38, -.34, -.02, .05, True, 22)
    for i in range(9): a = (i - 4) / 4 * 1.15; strang(P_(a, .42, .56), P_(a, .78, .72 + .05 * hsh(i, 1)), P_(a * 1.04, .86, 1.0 + .1 * hsh(i, 2)), .17, k=.98 + .1 * hsh(i, 3))
    for i in range(11): a = PI + (i - 5) / 5 * 1.8; strang(P_(a, .42, .55), P_(a, .8, .62), P_(a, .9, .86 + .1 * hsh(i, 4)), .18, k=.86 + .1 * hsh(i, 5))
    for i in range(9): a = i * 2 * PI / 9 + .3; strang(P_(a, .2, .62), P_(a, .44, .84), P_(a, .52, 1.16 + .08 * hsh(i, 6)), .18, k=.98 + .1 * hsh(i, 7))
    for i in range(4): a = i * PI / 2 + .6; strang(P_(a, .05, .64), P_(a, .12, .95), P_(a, .16, 1.26), .17, k=1.04)
def h_combed():
    schale(.4, -.34, -.04, .05, True, 26); sx = -.3
    for i in range(7): z = .5 - i * .165; b = math.sqrt(max(.05, .5 - z * z)); strang((sx, .66, z * .92), (sx + .42, .98 - i * .018, z), (b * 1.02 + .02, .5, z * .96 - .06), .17, .5, .25, .92 + .12 * (i % 2))
    for i in range(5): z = .4 - i * .2; b = math.sqrt(max(.05, .5 - z * z)); strang((sx + .02, .66, z), (sx - .18, .8, z), (-b * 1.02 - .02, .44, z - .05), .15, .5, .25, .9 + .12 * (i % 2))
    for i in range(4): strang((sx + .02 + i * .1, .56, .5 - i * .012), (sx + .12 + i * .14, .86 - i * .03, .68 - i * .03), (sx + .46 + i * .145, .6 - i * .05, .6 - i * .075), .15, .6, .15, 1.02 - .07 * (i % 2))
def h_tail():
    schale(.4, -.36, -.2, .055, True, 24, .07)
    for i in range(6): x = -.42 + i * .165; strang((.1 + x * .25, .68, .36), (x * .85, .64, .74), (x * 1.12 - .05, .26 + .05 * abs(x), .66 - x * x * .55), .125, .5, .2, 1.04 - .1 * (i % 2))
    for q in (-1, 1): strang((q * .56, .42, .34), (q * .76, .1, .34), (q * .62, -.34, .36), .1, .55)
    for i in range(9): a = i * 2 * PI / 9; x, y = cos(a) * .1, sin(a) * .1; strang((x, .4 + y, -.66), (x * 2.6, .62 + y * 1.6, -1.18), (x * 1.4, -.5 + .12 * hsh(i, 8), -1.0 - y * .8), .16, .8, k=.92 + .16 * (i % 2))
    T(.15, .065, "hut2", (0, .42, -.74), (.25, 0, 0), n=26, kk=12)
def h_bun():
    schale(.4, -.36, 0, .05, True, 30, .06)
    for q in (-1, 1): [strang((q * .03, .66, .3 - i * .02), (q * (.2 + i * .09), .72 - i * .02, .66 - i * .1), (q * (.5 + i * .05), .34 - i * .02, .48 - i * .12), .12, .45, .3, 1.02 - .08 * (i % 2)) for i in range(4)]
    for i in range(11): a = i * 2 * PI / 11; strang((cos(a) * .27, .68, -.12 + sin(a) * .27), (cos(a + .6) * .42, .98, -.12 + sin(a + .6) * .42), (cos(a + 1.5) * .05, 1.16, -.12 + sin(a + 1.5) * .05), .16, .8, .4, .92 + .12 * (i % 2))
    [R_([(q * .1, .82, -.12 + q * .3), (q * -.25, 1.02, -.12 - q * .28)], .018, "gold") for q in (-1, 1)]
def h_under(): schale(.42, -.34, -.06, .045, False, 26)
def h_kahl(): [strang(((i - 1) * .05, TOP - .03, -.02), ((i - 1) * .2, TOP + .3, .02), ((i - 1) * .34 + .06, TOP + .14, .12), .032, .9) for i in range(3)]
def h_buzz(): schale(.4, -.34, -.02, .035, True, 44)
def schirm(b=.95, l=.62, m="hut1", y=0, k=.86):
    def f(u, v): a = (u - .5) * 2 * b; w = v * 2; un = w > 1; kk = 2 - w if un else w; ln = l * max(0, cos(a / b * PI / 2)) ** .55; r = .68 + ln * kk; return (sin(a) * r, y - .05 - .36 * ln * kk - .12 * kk * kk * ln - (.05 if un else 0), cos(a) * r)
    netz(40, 14, f, lambda u, v: k if v <= .5 else k * .7, m=m)
def m_cap():
    n = 48; P = [(.71, .12), (.735, .16), (.73, .38), (.67, .57), (.52, .73), (.29, .83), (.06, .86), (0, .86)]; dreh([(a * S, b * S) for a, b in P], g(1), m="hut1", n=n, winkel=80); [R_([(sin(a) * r * 1.008, y, cos(a) * r * 1.008) for r, y in P[1:7]], .012, "hut1", .7, 5) for a in [i * PI / 3 for i in range(6)]]; B(.06, "hut1", (0, .86, 0), (1, .6, 1), .85, sub=2); T(.73, .024, "hut1", (0, .15, 0), (PI / 2, 0, 0), .8, n=48, kk=6); schirm(.95, .62, y=.22); [T(.03, .012, "hut1", (sin(a) * .645, .6, cos(a) * .645), (0, a, 0), .6, n=10, kk=5) for a in [i * PI / 3 + PI / 6 for i in range(6)]]
    [R_([(sin(a) * (.69 + .6 * j) , .15 - .36 * .6 * j, cos(a) * (.69 + .6 * j)) for a in [-.7 + 1.4 * i / 14 for i in range(15)]], .008, "hut1", .6, 4) for j in (.25, .5)]
def m_beanie():
    netz(120, 18, lambda u, v: (lambda a, k: (sin(a) * (.71 * cos(k * PI / 2) ** .55 + 1e-4) * (1 + .014 * cos(a * 24)), .2 + .72 * sin(k * PI / 2), cos(a) * (.71 * cos(k * PI / 2) ** .55 + 1e-4) * (1 + .014 * cos(a * 24))))(2 * PI * u, v), lambda u, v: .9 + .1 * cos(2 * PI * u * 24), zu=True, m="hut1"); netz(144, 8, lambda u, v: (lambda a, w: (sin(a) * (.735 + .045 * sin(w)) * (1 + .012 * cos(a * 36)), .24 + .13 * -cos(w), cos(a) * (.735 + .045 * sin(w)) * (1 + .012 * cos(a * 36))))(2 * PI * u, v * PI), lambda u, v: .8 + .1 * cos(2 * PI * u * 36), zu=True, m="hut1")
    for i in range(60): z = 1 - 2 * (i + .5) / 60; a = i * 2.4; q = math.sqrt(1 - z * z); R_([(0, .98, 0), (cos(a) * q * .17, .98 + z * .17, sin(a) * q * .17)], [.03, .022], "hut2", .85 + .15 * hsh(i, 2), 5)
def m_dienst():
    with mit((0, (TOP - .13) * S, 0), (-.06, 0, 0)):
        d = lambda P, m, k=1.0: dreh([(a * S, b * S) for a, b in P], g(k), m=m, n=56, winkel=50); d([(.7, -.1), (.72, -.08), (.72, .13), (.7, .15)], "schwarz"); d([(.7, .13), (.76, .2), (.88, .34), (.9, .4), (.86, .45), (.7, .47), (.4, .45), (0, .44)], "hut1"); T(.895, .02, "hut1", (0, .39, 0), (PI / 2, 0, 0), .7, n=56); T(.722, .014, "gold", (0, .13, 0), (PI / 2, 0, 0), n=56, kk=6); schirm(.98, .5, "schwarz", 0, 1); R_([(sin(a) * .735, .0 + .02 * cos(a * 2), cos(a) * .735) for a in [-1.0 + 2 * i / 14 for i in range(15)]], .024, "gold"); [B(.045, "gold", (sin(q) * .73, .01, cos(q) * .73), sub=2) for q in (-1.03, 1.03)]
        with mit((0, .26 * S, .82 * S), (-.6, 0, 0)): dreh([(0, .05 * S), (.09 * S, .04 * S), (.11 * S, 0)], "#ffffff", (0, 0, 0), (PI / 2, 0, 0), m="gold", n=24); [R_([(cos(a) * .08, sin(a) * .08, .01), (cos(a) * .19, sin(a) * .19, 0)], [.04, .006], "gold", kk=5) for a in [i * PI / 4 + PI / 8 for i in range(8)]]; B(.05, "weiss", (0, 0, .045), (1, 1, .4), sub=2)
def m_zylinder():
    with mit((0, (TOP - .22) * S, 0), (-.05, 0, .04)): d = lambda P, m: dreh([(a * S, b * S) for a, b in P], g(1), m=m, n=56, winkel=45); d([(.69, 0), (.8, -.02), (.92, .015), (.985, .08), (.995, .11), (.96, .105), (.84, .05), (.72, .045), (.665, .09), (.64, .4), (.68, .86), (.7, .92), (.68, .95), (0, .95)], "hut1"); d([(.68, .07), (.685, .09), (.665, .27), (.65, .28)], "hut2"); T(.68, .016, "hut1", (0, .93, 0), (PI / 2, 0, 0), .8, n=56); rb(.12, .26, .06, .03, "gold", (0, .17, .67), n=4)
def m_koch():
    dreh([(a * S, b * S) for a, b in ((.67, .24), (.69, .26), (.69, .6), (.67, .62))], g(.97), m="weiss", n=56); n = len(M.TEILE)
    for i in range(9): a = i * 2 * PI / 9; B(.36, "weiss", (cos(a) * .52, .92, sin(a) * .52), (1, 1.05, 1))
    B(.62, "weiss", (0, 1.05, 0), (1, .75, 1)); verschmelzen(n, .013, 5); [R_([(sin(a) * .692, .28, cos(a) * .692), (sin(a) * .692, .6, cos(a) * .692)], .012, "weiss", .85, 5) for a in [i * PI / 12 for i in range(24)]]
def brille():
    for q in (-1, 1):
        with mit((q * .215 * S, .07 * S, HR * .99 * S), (0, q * .32, 0)): T(.19, .026, "fassung", (0, 0, 0), n=36, kk=10); zyl(.18 * S, .008 * S, "#dff3ff", (0, 0, 0), (PI / 2, 0, 0), m="glas", n=30, fase=0); R_([(q * .19, .02, 0), (q * .2, .02, -.25), (q * .18, -.0, -.52), (q * .15, -.08, -.6)], .018, "fassung")
    R_([(-.05, .08, HR * .99 + .05), (0, .115, HR + .07), (.05, .08, HR * .99 + .05)], .02, "fassung")
def kette(): [T(.055, .021, "gold", (cos(a) * .47, 1.0 - sin(a) * .66, .58 + .12 * sin(a)), (0, PI / 2 if i % 2 else 0, a + PI / 2), n=16, kk=8) for i, a in [(i, PI * (.05 + .9 * i / 18)) for i in range(19)]]; dreh([(0, .03 * S), (.11 * S, .025 * S), (.13 * S, 0), (.11 * S, -.025 * S), (0, -.03 * S)], "#ffffff", (0, .24 * S, .72 * S), (PI / 2, 0, 0), m="gold", n=24)
def perlen(): [B(.06, "perle", (cos(a) * .46, 1.0 - sin(a) * .36, .5 + .06 * sin(a)), sub=3) for a in [PI * (.05 + .9 * i / 15) for i in range(16)]]
def schnauzer():
    for q in (-1, 1): [strang((q * (.02 + i * .012), -.2 - i * .014, HR * 1.0), (q * (.17 + i * .01), -.2 - i * .035, HR * 1.12), (q * (.36 - i * .035), -.3 - i * .025, HR * .86), .055 - i * .006, .8, .15, 1 - i * .06) for i in range(5)]
def armbanduhr(): T(.39, .055, "guertel", (0, -.8, 0), (PI / 2, 0, 0), n=36); zyl(.17 * S, .08 * S, "#ffffff", (0, -.8 * S, .43 * S), (PI / 2, 0, 0), m="gold", n=30, fase=.004); zyl(.13 * S, .02 * S, "#ffffff", (0, -.8 * S, .475 * S), (PI / 2, 0, 0), m="weiss", n=26, fase=0); R_([(0, -.8, .49), (0, -.72, .49)], .009, "schwarz", kk=4); R_([(0, -.8, .49), (.06, -.83, .49)], .009, "schwarz", kk=4)
# ───────── tłum: jedna lekka bryła na część, kolor osoby × odcień wierzchołka; układ jak w Crowd.tsx (ręka/noga od stawu) ─────────
def leicht(ziel):  # wszystkie części → jeden materiał, siatka zredukowana do ok. `ziel` trójkątów
    ges = sum(len(p.vertices) - 2 for o in M.TEILE for p in o.data.polygons)
    for o in M.TEILE:
        o["mat"] = "eins"
        if ges > ziel:
            d = o.modifiers.new("d", "DECIMATE"); d.ratio = max(.05, ziel / ges); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
def c_torso(): rb(1.94, 1.96, .98, .22, "eins", n=12, falt=lambda x, y, z: .02 * (sin(y * 7 + x * 3.2) * (.35 + max(0, -y) * .9))); T(.44, .09, "eins", (0, .97, 0), (PI / 2, 0, 0), .8, n=22, kk=6); rb(2.0, .2, 1.04, .08, "eins", (0, -.9, 0), k=.8, n=4); rb(.5, .46, .08, .03, "eins", (.5, .24, .5), k=.88, n=2); rb(.52, .12, .1, .03, "eins", (.5, .44, .51), k=.76, n=2); leicht(1100)
def c_arm(): n = len(M.TEILE); B(.455, "eins", (0, 0, 0), (.96, .8, .97)); rb(.86, 1.45, .86, .24, "eins", (0, -.5, 0), falt=lambda x, y, z: 1.4 * aermel(x, y, z), n=10); verschmelzen(n, .014, 3); rb(.88, .2, .88, .08, "eins", (0, -1.12, 0), k=.82, n=4); leicht(620)
def c_hand():
    n = len(M.TEILE); rb(.6, .44, .36, .15, "eins", (0, -1.38, 0), n=5); [R_([(q * .15, -1.5, 0), (q * .155, -1.7, .03), (q * .16, -1.84, .09)], [.085, .082, .072], "eins", kk=8) for q in (-1.5, -.5, .5, 1.5)]; R_([(.2, -1.3, .06), (.36, -1.42, .13), (.4, -1.58, .17)], [.11, .095, .08], "eins", kk=8); verschmelzen(n, .009, 2); leicht(420)
def c_leg(): rb(.92, 1.72, .92, .18, "eins", (0, -.88, 0), n=10, falt=lambda x, y, z: hosenfalt(x, y, z) * 1.3); rb(.98, .16, .98, .06, "eins", (0, -1.62, 0), k=.82, n=4); [naht([(q * .46, -.1 - j * .3, 0) for j in range(5)], "eins", .7, .016) for q in (-1, 1)]; leicht(620)
def c_shoe():
    with mit((0, -2 * S, 0), (0, 0, 0)): loft(sohlenform(0, .13, 1), g(1), m="eins"); n = len(M.TEILE); rb(.84, .44, .84, .2, "eins", (0, .34, -.1), n=6); B(.42, "eins", (0, .15, .32), (.98, .66, 1.0)); verschmelzen(n, .013, 4); [R_([(-.22, .55 - i * .07, .1 + i * .12), (.22, .55 - i * .07, .1 + i * .12)], .03, "eins", .55, 5) for i in range(3)]
    leicht(620)
def c_head(): kopf(); B(.34, "eins", (0, -.62, 0), (1, .5, 1), .93, sub=2); leicht(900)
def c_hair(): h_combed(); leicht(1500)
def c_hair2(): h_messy(); leicht(1500)
def c_back(): [strang(((i - 3) * .16, .3, -.6), ((i - 3) * .19, -.1, -.86), ((i - 3) * .17, -.66 - .08 * hsh(i, 3), -.62), .15, .7, .3, .9 + .12 * (i % 2)) for i in range(7)]; leicht(700)
def c_hut(): dreh([(a * S, b * S) for a, b in ((1.1, .46), (1.13, .5), (1.08, .53), (.68, .54), (.65, .62), (.6, .98), (.5, 1.05), (.25, 1.0), (0, 1.02))], g(1), m="eins", n=36, winkel=50); T(.655, .05, "eins", (0, .6, 0), (PI / 2, 0, 0), .55, n=30, kk=6); leicht(800)
def c_muetze(): m_beanie(); leicht(1300)
def c_schal(): T(.52, .18, "eins", (0, 1.05, 0), (PI / 2 + .06, 0, 0), n=30, kk=10); rb(.36, 1.05, .14, .06, "eins", (.32, .5, .6), (0, 0, .08), n=6, falt=lambda x, y, z: .012 * sin(y * 14)); [R_([(.2 + i * .06, .02, .6), (.2 + i * .06, -.12, .61)], .018, "eins", .8, 4) for i in range(6)]; leicht(800)
def c_tasche(): rb(.36, .8, .95, .12, "eins", (1.16, -.95, .1), n=6); rb(.1, .42, .97, .04, "eins", (1.34, -.75, .1), k=.82, n=4); B(.05, "eins", (1.41, -.92, .1), k=1, sub=1); [R_([(-.62, .98, q * .3), (-.3, .5, q * .55), (.3, -.2, q * .56), (1.05, -.62, q * .4)], .05, "eins", .7, 6) for q in (-1, 1)]; leicht(700)
def c_brille(): [T(.19, .03, "eins", (q * .22, .07, .66), n=22, kk=6) for q in (-1, 1)]; R_([(-.05, .08, .67), (0, .11, .69), (.05, .08, .67)], .02, "eins", kk=5); [R_([(q * .41, .08, .64), (q * .62, .06, .3), (q * .66, .0, -.05)], .018, "eins", kk=5) for q in (-1, 1)]; leicht(500)
def c_kappe():
    y = TOP - .13; d = lambda P, c: dreh([(a * S, (b + y) * S) for a, b in P], c, m="eins", n=32, winkel=50); d([(.7, -.1), (.72, -.08), (.72, .13), (.7, .15)], "#10182e"); d([(.7, .13), (.88, .34), (.9, .4), (.86, .45), (.4, .45), (0, .44)], "#1d2a4c"); n = len(M.TEILE); schirm(.98, .5, "eins", y, .012); T(.722, .016, "eins", (0, .13 + y, 0), (PI / 2, 0, 0), n=32, kk=5); FARBE_(n + 1, "#f0c040"); dreh([(0, .06 * S), (.14 * S, .02 * S), (.16 * S, 0)], "#ffd23f", (0, (y + .26) * S, .84 * S), (PI / 2 - .5, 0, 0), m="eins", n=8, winkel=10); leicht(900)
def c_schild():
    def b(w, h, d, c, p): box(w * S, h * S, d * S, c, [x * S for x in p], m="eins", rad=.02, seg=2)
    b(2.1, 3.1, .12, "#24344e", (0, -.3, 1.25)); b(1.86, 2.86, .14, "#8fc4e8", (0, -.3, 1.26)); b(1.86, .5, .17, "#ffffff", (0, -.2, 1.26)); b(1.3, .16, .2, "#1f5fc4", (0, -.2, 1.26)); [box(.08 * S, .08 * S, .06 * S, "#c8d0da", (x * S, yy * S, 1.33 * S), m="eins", rad=.006, seg=1) for x in (-.97, .97) for yy in (-1.7, -.8, .4, 1.1)]; leicht(900)
def FARBE_(n0, c):
    h = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]; k = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in h]
    for o in M.TEILE[n0:]: o.data.color_attributes["Col"].data.foreach_set("color", [v for _ in o.data.color_attributes["Col"].data for v in (*k, 1)])
M.MOD.clear(); M.MOD.update({**{f.__name__: f for f in (c_torso, c_arm, c_hand, c_leg, c_shoe, c_head, c_hair, c_hair2, c_back, c_hut, c_muetze, c_schal, c_tasche, c_brille, c_kappe, c_schild)}, "hand0": lambda: hand(.4), "hand1": lambda: hand(.07), "oberarm": oberarm, "oberarm_kurz": lambda: oberarm(kurz=True), "oberarm_haut": lambda: oberarm(True), "unterarm": unterarm, "unterarm_fein": lambda: unterarm(art="fein"), "unterarm_haut": lambda: unterarm(True), "bein_o": bein_o, "bein_u": bein_u, "bein_sitz": bein_sitz, "schuh": schuh, "schuh_fein": schuh_fein,
    **{"t_" + n: f for n, f in (("tee", t_tee), ("stripes", t_stripes), ("blouse", t_blouse), ("apron", t_apron), ("hoodie", t_hoodie), ("suit", t_suit), ("uniform", t_uniform), ("cardigan", t_cardigan), ("tank", t_tank))}, "rucksack": rucksack, "kopf": kopf, "hals": hals_,
    **{"h_" + n: f for n, f in (("messy", h_messy), ("combed", h_combed), ("tail", h_tail), ("bun", h_bun), ("under", h_under), ("kahl", h_kahl), ("buzz", h_buzz))}, "m_cap": m_cap, "m_beanie": m_beanie, "m_dienst": m_dienst, "m_zylinder": m_zylinder, "m_koch": m_koch, "brille": brille, "kette": kette, "perlen": perlen, "schnauzer": schnauzer, "armbanduhr": armbanduhr})
M.OHNE_BODEN = True
if __name__ == "__main__": M.alle()
