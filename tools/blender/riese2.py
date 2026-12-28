# E13: olbrzym na bazie rzeźby „Human Base Meshes” (Blender Studio, CC0): karykatura, włosy z pasm, mimika jako shape keys → public/stadt/w12/riese.glb
# blender -b human_base_meshes_bundle.blend -P tools/blender/riese2.py -- [podglad.png]   1 jednostka = 10 m; 0 = środek platformy na nosie, twarz w +z filmu
import bpy, sys, os, math, random, time, numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
T0 = time.time(); ARG = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "public", "stadt", "w12"); PI = math.pi; RNG = np.random.default_rng(7); RR = random.Random(7)
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))])
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); ga = lambda v, c, r: np.exp(-(((v - np.array(c)) / np.array(r)) ** 2).sum(1))
S = bpy.data.scenes.new("N"); src = bpy.data.objects["GEO-head_animation_realistic"]; c = src.copy(); c.parent = None; S.collection.objects.link(c); c.matrix_world.translation = (0, 0, 0)
for m in c.modifiers: m.levels = m.render_levels = 1
s = c.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; bpy.context.window.scene = S; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg)); R3 = np.array(c.matrix_world.to_3x3()); S.collection.objects.unlink(c)
n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ R3.T; O = v.copy(); X, Y, Z = O.T; AX = np.abs(X); EX, EY, EZ, LIP = .032, -.104, .279, .2072
bre = 1.0
def form(p):  # stała karykatura; p = punkty w układzie rzeźby
    p = p.copy(); x, y, z = p.T.copy(); ax = np.abs(x); vorn = ss(-y, .02, .09)
    w = np.exp(-((x / .026) ** 2 + ((z - .247) / .024) ** 2) ** 1.6) * ss(-y, .108, .126); p[:, 0] = x * (1 + .46 * w); p[:, 1] = y + (y + .117) * 1.4 * w; p[:, 2] = z + (z - .25) * .42 * w  # nos
    q = np.exp(-(((ax - EX) / .024) ** 2 + ((z - EZ) / .017) ** 2) ** 2) * vorn; p[:, 0] += np.sign(x) * (ax - EX) * .2 * q; p[:, 2] += (z - EZ) * .2 * q  # oczy
    p[:, 1] -= .0064 * np.exp(-((z - .297) / .008) ** 2) * ss(ax, .072, .035) * ss(ax, .007, .017) * vorn  # łuk brwiowy
    k = np.exp(-((z - .185) / .022) ** 2) * ss(y, .06, -.02); p[:, 0] *= 1 + .085 * k * ss(ax, .02, .05); p[:, 0] *= 1 - .02 * ss(z, .2, .165) * vorn  # szczęka: smukły owal (zdjęcie 27.12)
    p[:, 0] -= np.sign(x) * .0066 * np.exp(-(((ax - .052) / .016) ** 2 + ((z - .22) / .018) ** 2)) * vorn; p[:, 0] += np.sign(x) * .0082 * np.exp(-(((ax - .06) / .014) ** 2 + ((z - .252) / .01) ** 2)) * vorn  # policzki
    b = np.exp(-((x / .017) ** 2 + ((z - .17) / .014) ** 2)) * vorn; p[:, 1] -= .0075 * b; p[:, 2] -= .003 * b; p[:, 1] += .0018 * np.exp(-((x / .0032) ** 2 + ((z - .171) / .006) ** 2)) * vorn  # broda z dołkiem
    o_ = ss(ax, .073, .082) * ss(z, .22, .24) * ss(z, .32, .3); p[:, 0] += np.sign(x) * .007 * o_; p[:, 1] -= .003 * o_  # uszy odstają
    mu = np.exp(-((x / .03) ** 2 + ((z - .207) / .012) ** 2)) * ss(-y, .09, .115); p[:, 0] *= 1 + .15 * mu; p[:, 1] -= .0042 * mu
    z = p[:, 2].copy(); p[:, 2] = np.where(z < .262, .262 - (.262 - z) * 1.11, np.where(z > .31, .31 + (z - .31) * 1.1, z)); return p
def plattform(p):
    zp = .2575; w = ss(-p[:, 1], .128, .143) * ss(np.abs(p[:, 0]), .044, .031); t = ss(p[:, 2], .2385, .2455); p = p.copy(); p[:, 2] = p[:, 2] * (1 - w * t) + zp * w * t; return p
def plattform_alt(p):  # grzbiet nosa ścięty na poziomo: tu stoi miasto
    zp = .2735; w = ss(-p[:, 1], .134, .143) * ss(np.abs(p[:, 0]), .045, .036); p = p.copy(); p[:, 2] = np.where(p[:, 2] > zp - .002, p[:, 2] * (1 - w) + (zp - .002 + (p[:, 2] - zp + .002) * .06) * w, p[:, 2]); return p
alles = lambda p: plattform(form(p))
me.vertices.foreach_set("co", O.ravel()); me.update(); N0 = np.empty(n * 3); me.vertices.foreach_get("normal", N0); N0 = N0.reshape(-1, 3)
OT = BVHTree.FromPolygons([Vector(p) for p in O], [list(p.vertices) for p in me.polygons]); INNEN = np.zeros(n, bool)
for i in np.where((np.abs(Z - LIP) < .035) & (AX < .034) & (Y < -.02))[0]: h = OT.ray_cast(Vector((X[i], -.4, Z[i])), Vector((0, 1, 0))); INNEN[i] = h[0] is not None and h[0].y < Y[i] - .003  # jama ustna: zasłonięta od przodu
INNEN &= ~((Z > .2215) & (Y < -.09))  # dziurki nosa to nie usta
GX = np.arange(0, .0285, .0015); GZ = []
for x in GX:
    q = [(h[0].y, z) for z in np.arange(.196, .219, .00025) for h in [OT.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0)))] if h[0] is not None]; ym = max(y for y, _ in q); GZ.append(np.mean([z for y, z in q if y > ym - .0008]))
print("SPALT", [round(float(z), 4) for z in GZ]); GZ = [z if x < .0165 else .2065 for x, z in zip(GX, GZ)]; SP = np.interp(AX, GX, GZ); UNTEN = np.where((np.abs(Z - SP) < .0022), (N0[:, 2] > 0).astype(float), (Z < SP).astype(float))
# ── mimika (przesunięcia w układzie rzeźby, przed karykaturą)
def kiefer(p, grad, unten=None):
    x, y, z = p.T; ax = np.abs(x); innen = ax < .0275; mi_ = np.maximum(ss(ax, .019, .029), ss(y, -.075, -.05)); w = (1 - mi_) * (UNTEN if len(p) == n else (z < LIP).astype(float)) + mi_ * ss(z, LIP + .016 * ss(ax, .02, .05) + .002, LIP - .02 * ss(ax, .02, .05) - .002); w = w * ss(y, .03, -.03) * ss(z, .128, .158)
    if unten is not None: w = unten
    w = w * (1 - .62 * ss(ax, .007, .0275) * ss(ax, .055, .036) * ss(z, LIP - .036, LIP - .006))  # kąciki zostają wyżej: usta w krzyku okrągłe, nie kwadratowe
    a = math.radians(grad); dy, dz = y - .012, z - .232; ny, nz = dy * math.cos(a) - dz * math.sin(a), dy * math.sin(a) + dz * math.cos(a); d = np.zeros_like(p); d[:, 1] = (ny - dy) * w; d[:, 2] = (nz - dz) * w; return d
def oben(p, k):  # cała górna warga (też środek i spód) jednym łukiem, bez progu na wysokości: próg dawał wiszący płatek (27.12)
    x, y, z = p.T; f_ = (1 - UNTEN) if len(p) == n else np.zeros(len(p)); d = np.zeros_like(p); d[:, 2] = k * f_ * np.exp(-(x / .027) ** 2) * np.exp(-(np.maximum(z - .2112, 0) / .0105) ** 2) * ss(-y, .082, .104) * (z > .185); return d
def glatt(d, rund=14):  # wygładza przesunięcie na siatce wokół ust: bez schodków między sąsiednimi punktami
    if "KA" not in globals(): globals()["KA"] = np.array([e.vertices[:] for e in me.edges]); globals()["KN"] = np.bincount(KA.ravel(), minlength=n)[:, None] + 1e-9
    x, y, z = O.T; w = (ss(-y, .055, .085) * ss(np.abs(x), .046, .036) * ss(z, .235, .226) * ss(z, .165, .178))[:, None]; q = d.copy()
    for _ in range(rund): m = np.zeros_like(q); np.add.at(m, KA[:, 0], q[KA[:, 1]]); np.add.at(m, KA[:, 1], q[KA[:, 0]]); q = q + w * .6 * (m / KN - q)
    return q
def ecken(p, dx, dz): x = p[:, 0]; w = np.exp(-(((np.abs(x) - .025) / .012) ** 2 + ((p[:, 2] - LIP) / .012) ** 2)) * ss(-p[:, 1], .08, .105); d = np.zeros_like(p); d[:, 0] = np.sign(x) * dx * w; d[:, 2] = dz * w; ww = np.exp(-(((np.abs(x) - .045) / .015) ** 2 + ((p[:, 2] - .24) / .013) ** 2)) * ss(-p[:, 1], .06, .09); d[:, 2] += abs(dz) * .5 * ww; d[:, 1] -= abs(dz) * .5 * ww; return d
BRZ = .2888  # wysokość brwi (27.12: były za wysoko)
RUHE = .4  # powieki przymknięte już w spoczynku
def lid(p, k): x, y, z = p.T; w = np.exp(-((np.abs(x) - EX) / .0175) ** 4) * ss(-y, .088, .1) * (z > EZ - .0012) * ss(z, EZ + .017, EZ + .0045); d = np.zeros_like(p); d[:, 2] = -(z - (EZ - .0025)) * w * k; d[:, 1] = -.0022 * w * k; return d
def braue(p, innen, aussen): x, z = np.abs(p[:, 0]), p[:, 2]; w = np.exp(-((z - .301) / .011) ** 2) * ss(-p[:, 1], .08, .1); d = np.zeros_like(p); d[:, 2] = w * (innen * np.exp(-((x - .012) / .014) ** 2) + aussen * np.exp(-((x - .045) / .018) ** 2)); return d
ruhe = lambda p: p + lid(p, RUHE)
KEYS = {"siu": lambda p, u=None: kiefer(p, 20, u) + oben(p, .0075) + ecken(p, .004, .003) + braue(p, .003, .006), "froh": lambda p, u=None: ecken(p, .006, .008) + braue(p, .001, .003) + lid(p, .25), "zu": lambda p, u=None: lid(p, 1), "boese": lambda p, u=None: braue(p, -.0075, .0035) + lid(p, .3) + ecken(p, -.001, -.003), "hatschi": lambda p, u=None: kiefer(p, 9, u) + oben(p, .003) + braue(p, .0075, -.002) + lid(p, .7)}
# ── kolor skóry
B = alles(ruhe(v)); f = [list(p.vertices) for p in me.polygons]; tree = BVHTree.FromPolygons([Vector(p) for p in B], f); me.vertices.foreach_set("co", B.ravel()); me.update(); NO = np.empty(n * 3); me.vertices.foreach_get("normal", NO); NO = NO.reshape(-1, 3)
rays = [Vector((math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z)) for i in range(12) for z in [1 - (i + .5) / 12]]; ao = np.ones(n); sichtbar = O[:, 2] > .05
for i in np.where(sichtbar)[0]: q = Vector(NO[i]); w = q.to_track_quat("Z", "Y"); p = Vector(B[i]) + q * .0004; ao[i] = 1 - sum(1 - h[3] / .03 for r in rays for h in [tree.ray_cast(p, w @ r, .03)] if h[0] is not None) / 12
fein = np.array([noise.noise(Vector(p) * 900) for p in O]); mitt = np.array([noise.noise(Vector(p) * 190) for p in O]); grob = np.array([noise.noise(Vector(p) * 55) for p in O])
C = np.tile(lin("#d99f78"), (n, 1)); mi = lambda f, k: C.__setitem__(slice(None), C * (1 - np.clip(k, 0, 1)[:, None]) + lin(f) * np.clip(k, 0, 1)[:, None])
wa = np.exp(-(((AX - .047) / .02) ** 2 + ((Z - .245) / .017) ** 2)) * ss(-Y, .05, .08); na = np.exp(-((X / .02) ** 2 + ((Z - .243) / .013) ** 2)) * ss(-Y, .118, .13); oh = ss(AX, .076, .084) * ss(-Z, -.32, -.3) * ss(Z, .225, .24)
mi("#c4603f", .34 * wa * (.75 + .8 * mitt)); mi("#c0583c", .55 * na * (.8 + .7 * mitt)); mi("#c25f45", .45 * oh); mi("#e2ab78", .45 * np.exp(-((X / .03) ** 2 + ((Z - .325) / .016) ** 2)) * ss(-Y, .09, .11)); mi("#a8694a", .26 * np.clip(grob * 1.4 + .15, 0, 1)); mi("#7e4a2f", .16 * np.clip((fein - .4) * 4, 0, 1) * (Z > .2)); mi("#e9b98c", .3 * np.clip((-fein - .4) * 4, 0, 1))
mi("#7d4a3a", .42 * np.exp(-(((AX - EX) / .017) ** 2 + ((Z - .268) / .006) ** 2)) * ss(-Y, .09, .1)); bart = ss(Z, .222, .205) * ss(Z, .15, .165) * ss(-Y, -.005, .03) * (1 - np.exp(-((X / .027) ** 2 + ((Z - .207) / .008) ** 2))); mi("#5b4236", bart * (.32 + .26 * np.clip(fein, -.5, 1)))
li = np.exp(-(((AX / .0255) ** 2 + ((Z - .2068) / np.where(Z > LIP, .0068, .0082)) ** 2) ** 3)) * ss(-Y, .112, .118); mi("#bd6a5e", li * .9); mund = (AX < .03) & (np.abs(Z - LIP) < .03) & (Y > -.1105 - .008 * (1 - (X / .03) ** 2)) & (Y < -.03) & (ao < .55); mi("#5a1218", (mund | INNEN) * 1.0)
haarl = .341 - .006 * np.cos(X / .055 * PI) + ss(AX, .04, .06) * -.012; seite = ss(AX, .047, .06); kopfh = np.maximum(ss(Z, haarl - .003, haarl + .003), seite * ss(Y, -.062, -.045) * ss(Z, .262, .285)) * (1 - oh) * ss(Z + np.maximum(0, Y) * .6, .235, .262); kopfh = np.maximum(kopfh, ss(Y, .02, .035) * ss(Z, .222, .245)); ver = np.where((Z > haarl) & (AX < .062) & (Y < .055), 1, .62 + .38 * ss(Z, .275, .315)); mi("#1d120d", kopfh * .93 * ver)
bt = np.clip((AX - .0095) / .0465, 0, 1); bz = BRZ + .0034 * np.minimum(1, bt * 1.5) - .0046 * np.maximum(0, bt - .62) * 2.6; bh = .0030 * (1 - .72 * bt ** 2); mi("#3c281c", .85 * ss(np.abs(Z - bz), bh + .0012, bh - .0008) * ss(AX, .0125, .017) * ss(AX, .058, .054) * ss(-Y, .06, .075))
hemd = ss(Z, .118 + .02 * ss(-Y, -.03, .04) * 0 - .03 * np.exp(-((X / .035) ** 2)) * (Y < 0), .1135 - .03 * np.exp(-((X / .035) ** 2)) * (Y < 0)); C *= (.38 + .62 * np.clip(ao, 0, 1) ** 1.25)[:, None]
# ── siatka z mimiką
def netz(name, pts, faces, col, keys=None, glatt=True):
    m = bpy.data.meshes.new(name); P = (pts - NULL) * 25; m.from_pydata(P.tolist(), [], faces); m.polygons.foreach_set("use_smooth", [glatt] * len(faces)); a = m.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[np.clip(col, 0, 1), np.ones(len(pts))].ravel()); m.color_attributes.active_color = a; o = bpy.data.objects.new(name, m); S.collection.objects.link(o); mt = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.materials.append(mt)
    if name != "haut":  # ścianki zawsze na zewnątrz: film ukrywa tylne strony (27.12: oczy bez tęczówek, kołnierz w strzępach)
        import bmesh; q_ = bmesh.new(); q_.from_mesh(m); bmesh.ops.recalc_face_normals(q_, faces=q_.faces); q_.to_mesh(m); q_.free()
    if keys:
        o.shape_key_add(name="Basis")
        for k, q in keys.items(): sk = o.shape_key_add(name=k); sk.data.foreach_set("co", ((q - NULL) * 25).ravel())
    return o
def stufe(d):  # największy skok ruchu między sąsiadami na widocznej krawędzi górnej wargi (B-81: płatek i schodki), w jednostkach rzeźby
    a, b = np.array([e.vertices[:] for e in me.edges]).T; m = lambda i: (UNTEN[i] == 0) & (AX[i] < .02) & (O[i, 2] > .204) & (O[i, 2] < .222) & (O[i, 1] < -.105); q = m(a) & m(b); return float(np.abs(d[a, 2] - d[b, 2])[q].max())
_st = stufe(glatt(KEYS["siu"](O))); print("WARGA", round(_st, 5)); assert _st < .002, "B-81: górna warga ma schodki"
NULL = np.array([0, -.160, .2735]); uv = None; keys = {k: alles(O + (glatt(g(O)) if k in ("siu", "hatschi") else g(O)) + lid(O, max(0, min(RUHE if k not in ("siu", "zu") else .1 if k == "siu" else 0, RUHE)))) for k, g in KEYS.items()}; HE = hemd > .5; rand = NO * (hemd * .0045)[:, None]; col = C.copy(); col[HE] = lin("#d01f2e") * (.55 + .45 * ao[HE][:, None]); kr = HE & (hemd < .999) | (HE & (ss(Z, .1, .112) > .05) & (AX < .05)); kopf = netz("haut", B + rand, f, col, {k: q + rand for k, q in keys.items()})
# ── zęby, język: idą z żuchwą
def kugeln(L):  # [(środek, promienie, kolor, dół?)] w układzie rzeźby
    P, F, K, U = [], [], [], []
    for (cx, cy, cz), (a, b, h), f_, u, rz, ex in L:
        b0 = len(P); nu, nv = 14, 9
        for i in range(nv + 1):
            for j in range(nu): th, ph = PI * i / nv, 2 * PI * j / nu; q = [math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)]; q = [math.copysign(abs(t) ** ex, t) for t in q]; x, y = q[0] * a, q[1] * b; P.append((cx + x * math.cos(rz) - y * math.sin(rz), cy + x * math.sin(rz) + y * math.cos(rz), cz + q[2] * h)); K.append(lin(f_)); U.append(u)
        F += [[b0 + i * nu + j, b0 + (i + 1) * nu + j, b0 + (i + 1) * nu + (j + 1) % nu, b0 + i * nu + (j + 1) % nu] for i in range(nv) for j in range(nu)]
    return np.array(P), F, np.array(K), np.array(U, float)
L = []
for u in (0, 1):
    for i in range(12 if not u else 10): m_ = (11 if not u else 9) / 2; a = (i - m_) / m_; x = a * .0245; y = -.1125 + .021 * a * a; L.append(((x, y, LIP + (.0032 if not u else -.0042)), (.00235, .0019, .0046 if not u else .0038), "#ffffff", u, a * .75, .55))
    L.append(((0, -.099, LIP + (.0088 if not u else -.0095)), (.024, .0125, .0035), "#c9606a", u, 0, 1))
L.append(((0, -.093, LIP - .0055), (.0145, .017, .0042), "#d9626c", 1, 0, 1)); 
P, F, K, U = kugeln(L); breit = lambda q: q * np.array([1.12, 1, 1]); tz = lambda q: alles(breit(q)); LS = [((0, -.07, LIP), (.027, .012, .0135), "#7a1f28", 0, 0, 1), ((0, -.08, LIP - .004), (.02, .01, .009), "#7a1f28", 1, 0, 1)]; Ps, Fs, Ks, Us = kugeln(LS); netz("schlund", tz(Ps), Fs, Ks, {k: tz(Ps + kiefer(Ps, {"siu": 20, "hatschi": 9}.get(k, 0), Us)) for k in KEYS})
zk = {k: tz(P + kiefer(P, {"siu": 20, "hatschi": 9}.get(k, 0), U) * 1.0) for k in KEYS}; netz("zahn", tz(P), F, K, zk)
# ── gałki oczne (osobno: obrót w filmie), środek w pliku
auge = [form(np.array([[e * EX, EY, EZ]]))[0] for e in (-1, 1)]; print("AUGE", [((a - NULL) * 25).round(4).tolist() for a in auge])
def augapfel():
    r = .0136; P, F, K = [], [], []; nu, nv = 48, 40
    for i in range(nv + 1):
        th = PI * i / nv
        for j in range(nu):
            ph = 2 * PI * j / nu; d = th * r; P.append((r * math.sin(th) * math.cos(ph), -r * math.cos(th) * (1.0 + (.05 if d < .0075 else 0)), r * math.sin(th) * math.sin(ph))); g = noise.noise(Vector((math.cos(ph) * 9, math.sin(ph) * 9, d * 900)))
            K.append(lin("#050304") if d < .0031 else lin("#828c74") * (.75 + .5 * g + 60 * (d - .0031)) if d < .0068 else lin("#39463a") if d < .0076 else lin("#fbf4ee") * (1 - .1 * max(0, g)))
    F = [[i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j] for i in range(nv) for j in range(nu)]; return np.array(P), F, np.clip(np.array(K), 0, 1)
# ── włosy: pasma
def straehnen(W, name):  # [(korzeń, kierunek, wygięcie, długość, grubość, kolor)] w układzie po karykaturze
    P, F, K = [], [], []
    for p, d, b, l, g, c_ in W:
        d = Vector(d).normalized(); q = d.orthogonal().normalized(); w = d.cross(q); b0 = len(P); seg = 4 if l > .008 else 2
        for i in range(seg + 1):
            t = i / seg; m_ = Vector(p) + d * l * t + Vector(b) * l * t * t; r = g * (1 - .82 * t ** 1.5)
            for j in range(4): a = j * PI / 2; P.append(m_ + (q * math.cos(a) + w * math.sin(a)) * r); K.append(np.array(c_) * (.62 + .55 * t))
        F += [[b0 + i * 4 + j, b0 + i * 4 + (j + 1) % 4, b0 + (i + 1) * 4 + (j + 1) % 4, b0 + (i + 1) * 4 + j] for i in range(seg) for j in range(4)]
    return netz(name, np.array([tuple(p) for p in P]), F, np.array(K)) if P else None
idx = np.where((kopfh > .6) & (Z > .235))[0]; oben_ = idx[(Z[idx] > haarl[idx]) & (AX[idx] < .067) & (Y[idx] < .06)]; sei = np.setdiff1d(idx, oben_); W = []; T1 = ["#1c130e", "#271a12", "#33231a", "#140d0a", "#3f2c20"]
for i in RNG.choice(oben_, 4200): vorn = float(ss(np.array([-Y[i]]), .02, .1)[0]); l = .0115 + .0075 * vorn + RR.random() * .004; kl_ = noise.noise(Vector((X[i] * 95, Y[i] * 95, 3))) * 2.4; W.append((B[i] + NO[i] * -.001, (X[i] * 3 + kl_ * .55 + (RR.random() - .5) * .12, .35 - .2 * vorn + .3 * kl_, .9), (-kl_ * .75, .55 - .2 * kl_, -.25), l, .00062, lin(RR.choice(T1))))
sei = sei[RNG.random(len(sei)) < ver[sei] ** 1.6]
for i in RNG.choice(sei, 9000): W.append((B[i], NO[i] * .32 + np.array([0, .4, -.85]), (0, 0, -.2), .0046 + RR.random() * .0024, .0003, lin(RR.choice(T1))))
haar = straehnen(W, "haar")
def locken(anz):  # loki: krótkie sprężynki, każda w swoją stronę
    P, F, K = [], [], []; W_ = []
    for i in RNG.permutation(oben_):
        if all(((B[i] - B[j]) ** 2).sum() > .0066 ** 2 for j in W_): W_.append(i)
        if len(W_) >= anz: break
    for i in W_:
        n_ = Vector(NO[i]).normalized(); vor = Vector((X[i] * 5 + RR.random() - .5, -1 if Y[i] < 0 else RR.random() * 2 - 1, .2)); ach = (vor - n_ * vor.dot(n_)).normalized(); q = n_.cross(ach); gr_ = noise.noise(Vector((X[i] * 60, Y[i] * 60, 7))); R_ = (.0036 + RR.random() * .0034) * (1 + .35 * gr_); hoch_ = .003 * gr_ + .0035 * RR.random() + .003 * float(ss(np.array([-Y[i]]), .03, .09)[0]); dr = RR.choice((-1, 1)); ph = RR.random() * 6.3; tn = 1.35 + RR.random() * .6; col = lin(RR.choice(("#17100c", "#20150f", "#2a1b12", "#100b08"))); L_ = .007 + RR.random() * .004
        for st in range(3):
            b0 = len(P); seg = 13; off = Vector((RR.random() - .5, RR.random() - .5, RR.random() - .5)) * .0022; pts = []
            for k in range(seg + 1): t = k / seg; a = ph + dr * t * tn * 2 * PI; rr = R_ * (1 - .45 * t); pts.append(Vector(B[i]) + off + n_ * (.004 + hoch_ * t + rr * math.sin(a) + .0035 * t) + q * rr * math.cos(a) + ach * L_ * (t - .3))
            for k in range(seg + 1):
                d = (pts[min(seg, k + 1)] - pts[max(0, k - 1)]).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); g = .00125 * math.sin(PI * min(1, .18 + k / seg * .8)) ** .6
                for j in range(5): b_ = 2 * PI * j / 5; P.append(tuple(pts[k] + (u * math.cos(b_) + w * math.sin(b_)) * g)); K.append(col * (.7 + .6 * RR.random() * (j % 2) + .35 * math.sin(k / seg * PI)))
            F.extend([[b0 + k * 5 + j, b0 + k * 5 + (j + 1) % 5, b0 + (k + 1) * 5 + (j + 1) % 5, b0 + (k + 1) * 5 + j] for k in range(seg) for j in range(5)])
    print("LOKI", len(W_)); return netz("locken", np.array(P), F, np.array(K))
def bueschel(anz):  # krótkie proste kosmyki postawione do góry i na bok, zbiegające się w czubku (zdjęcie 27.12)
    W_, P, F, K = [], [], [], []; baum = KDTree(len(oben_)); [baum.insert(B[i], int(i)) for i in oben_]; baum.balance()
    for i in RNG.permutation(oben_):
        if all(((B[i] - B[j]) ** 2).sum() > .0056 ** 2 for j in W_): W_.append(i)
        if len(W_) >= anz: break
    for i in W_:
        vo = float(ss(np.array([-Y[i]]), .0, .09)[0]); r1 = noise.noise(Vector((X[i] * 70, Y[i] * 70, 5))); r2 = noise.noise(Vector((X[i] * 70, Y[i] * 70, 15))); n_ = Vector(NO[i])
        d = (n_ * .95 + Vector((-.38 + .8 * r1, -.12 * vo + .4 * (1 - vo) + .45 * r2, .55))).normalized(); L_ = (.0098 + .0098 * vo) * (.82 + .4 * RR.random()); ziel = Vector(B[i]) + d * L_; fall = Vector((-.55 + r1, .1 * vo + .4 * (1 - vo), -.3)) * L_ * .34; col = lin(RR.choice(T1))
        for (co, j, _) in baum.find_n(B[i], 60)[::4]:
            a0 = Vector(B[j]) - Vector(NO[j]) * .001; sp = ziel + Vector((RR.gauss(0, 1), RR.gauss(0, 1), RR.gauss(0, 1))) * .0016 - d * L_ * .28 * RR.random(); b0 = len(P); seg = 5; pts = [a0.lerp(sp, t) + d * L_ * .16 * math.sin(PI * t) + fall * t * t for t in (k / seg for k in range(seg + 1))]
            for k in range(seg + 1):
                t_ = (pts[min(seg, k + 1)] - pts[max(0, k - 1)]).normalized(); u = t_.orthogonal().normalized(); w = t_.cross(u); g = .00092 * (1 - .86 * (k / seg) ** 1.7)
                for q in range(4): b_ = q * PI / 2; P.append(tuple(pts[k] + (u * math.cos(b_) + w * math.sin(b_)) * g)); K.append(col * (.6 + .7 * k / seg + .12 * (q % 2)))
            F.extend([[b0 + k * 4 + q, b0 + k * 4 + (q + 1) % 4, b0 + (k + 1) * 4 + (q + 1) % 4, b0 + (k + 1) * 4 + q] for k in range(seg) for q in range(4)])
    print("KOSMYKI", len(W_), len(P)); return netz("locken", np.array(P), F, np.array(K))
bueschel(460)
def brauen(e):
    W = []
    for i in range(1500):
        t = RR.random(); u = (RR.random() - .5); x = .0135 + t * .0415; z = BRZ + .0034 * min(1, t * 1.5) - .0046 * max(0, t - .62) * 2.6 + u * .0058 * (.72 + .5 * t - 1.0 * t ** 2.4); j = KD.find((e * x, -.12, z))[1]; q_ = np.array([e * (.5 + t * .6), -.18, .75 - 1.15 * t - u]); q_ = q_ - NO[j] * float(q_ @ NO[j]); q_ = q_ / np.linalg.norm(q_) + NO[j] * .16; W.append((B[j] + (np.array([e * x, 0, z]) - np.array([X[j], 0, Z[j]])) * np.array([1.05, 0, 1]) + NO[j] * .0002, q_, tuple(NO[j] * -.2 + np.array([0, 0, -.12])), (.0046 + RR.random() * .0016) * (1 - .45 * t), .0003, lin(RR.choice(("#33231a", "#3f2c20", "#4a3426", "#2a1c14")))))
    return W
KD = KDTree(n)
for i in range(n): KD.insert((X[i], -.12 if Y[i] < -.07 else 9, Z[i]), i)
KD.balance(); [straehnen(brauen(e), "braue" + str(k)) for k, e in enumerate((-1, 1))]
W = []
for e in (-1, 1):
    for i in range(30):
        x = EX - .0125 + .025 * i / 29; q = np.where((np.abs(X * e - x) < .0012) & (Z > EZ - .001) & (Z < EZ + .012) & (Y < -.095))[0]
        if len(q): j = q[np.argmin(Z[q])]; W.append((B[j] + np.array([0, -.0006, 0]), (e * (i / 29 - .4) * .9, -1, .3), (0, .1, .7), .0027, .00026, lin("#120b08")))
straehnen(W, "wimpern")
L = []
for e in (-1, 1): q = np.where((X * e > .072) & (Z < .262) & (Z > .235) & (Y > -.03) & (Y < .03))[0]; j = q[np.argmin(Z[q] - .6 * AX[q])]; L.append((tuple(O[j] + np.array([e * .0014, -.001, .002])), (.0034, .0034, .0034), "#ffffff", 0, .78, .8))
P, F, K, _ = kugeln(L); netz("chrom", form(P), F, K)
P, F, K = [], [], []; NA = 72; kr_ = []
HF = lambda x, y, z: z - (.1158 - .03 * math.exp(-((x / .035) ** 2)) * (y < 0))
for i in range(NA):
    a = 2 * PI * i / NA; d = Vector((math.cos(a), math.sin(a), 0)); g = None
    for z in np.arange(.2, .05, -.0015):
        h = OT.ray_cast(Vector((0, .0, z)) + d * .4, -d)
        if h[0] is not None and HF(*h[0]) < 0: g = h[0]; break
    kr_.append(np.array(g if g is not None else kr_[-1]))
kr_ = np.array(kr_)
for _ in range(4): kr_ = (np.roll(kr_, 1, 0) + 2 * kr_ + np.roll(kr_, -1, 0)) / 4
kr_ = form(kr_)
for i in range(NA):
    m_ = kr_[i]; aus = np.array([m_[0], m_[1], 0]); aus /= np.linalg.norm(aus) + 1e-9
    for j in range(8): b_ = 2 * PI * j / 8; P.append(m_ + aus * (.0046 + .0058 * math.cos(b_)) + np.array([0, 0, 1]) * .0074 * math.sin(b_)); K.append(lin("#0f7a3c" if j % 4 else "#f2c230"))
F = [[i * 8 + j, i * 8 + (j + 1) % 8, ((i + 1) % NA) * 8 + (j + 1) % 8, ((i + 1) % NA) * 8 + j] for i in range(NA) for j in range(8)]; netz("stoff", np.array(P), F, np.array(K))
import bmesh
KRZ = (kr_ - NULL) * 25; KM = KRZ.mean(0); np.save(os.path.join(os.path.dirname(os.path.dirname(OUT)), "..", "out", "kragen.npy"), KRZ); wn = np.arctan2(KRZ[:, 1] - KM[1], KRZ[:, 0] - KM[0]); od = np.argsort(wn); rk = np.hypot(KRZ[:, 0] - KM[0], KRZ[:, 1] - KM[1])[od]; b_ = bmesh.new(); b_.from_mesh(kopf.data); hz_ = lambda q: np.interp(math.atan2(q.co.y - KM[1], q.co.x - KM[0]), wn[od], KRZ[od, 2], period=2 * PI); weg = [q for q in b_.verts if q.co.z < hz_(q) - 1.1 or q.co.z < hz_(q) + .2 and math.hypot(q.co.x - KM[0], q.co.y - KM[1]) > np.interp(math.atan2(q.co.y - KM[1], q.co.x - KM[0]), wn[od], rk, period=2 * PI) + .45]; print("popiersie: usunięte", len(weg)); np.savez(os.path.join(os.path.dirname(os.path.dirname(OUT)), "..", "out", "popiersie.npz"), v=np.array([tuple(q.co) for q in b_.verts]), f=np.array([[q.index for q in p_.verts][:3] + [p_.verts[-1].index] for p_ in b_.faces])); bmesh.ops.delete(b_, geom=weg, context="VERTS"); b_.to_mesh(kopf.data); b_.free()
P, F, K = augapfel(); augen = netz("auge", P + NULL, F, K)
o_ = [o for o in S.collection.objects]; print("TEILE", [(o.name, len(o.data.vertices)) for o in o_], f"{time.time() - T0:.0f} s")
for o in o_:  # UV dla faktury skóry
    m = o.data; u = m.uv_layers.new(name="UV"); lo = np.empty(len(m.loops), int); m.loops.foreach_get("vertex_index", lo); co = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3); q = np.c_[np.arctan2(co[:, 0], 3.6 - co[:, 1] * -1 + 0) * 1.6, co[:, 2] * .35]; u.data.foreach_set("uv", q[lo].ravel())
def ex(name, obs):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; p = os.path.join(OUT, name + ".glb"); bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_yup=True, export_vertex_color="ACTIVE", export_animations=False, export_morph=True, export_morph_normal=True); print("MODELL", name, os.path.getsize(p) // 1024, "kB")
nm = {o.name.split(".")[0]: o for o in o_}
if "export" in ARG: ex("riese", [nm[k] for k in ("haut", "zahn", "schlund", "haar", "locken", "wimpern", "chrom", "stoff")]); ex("riese_braue0", [nm["braue0"]]); ex("riese_braue1", [nm["braue1"]]); ex("riese_auge", [nm["auge"]])
S["auge"] = ((np.array(auge) - NULL) * 25).tolist(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.dirname(OUT)), "..", "out", "riese.blend"), copy=True); print("AUGE", ((np.array(auge) - NULL) * 25).tolist(), f"{time.time() - T0:.0f} s")
