# E14 scenografie zewnętrzne → public/stadt/w14/<nazwa>.glb (m, y w górę, kamera od +z, Monte w 0). Tylko w chmurze: tools/job/kulisse_a.sh
# blender -b --factory-startup -P tools/blender/kulisse_a.py -- bau strasse14 …   |   -- bild strasse14 …  (klatka próbna Cycles → out/kulisse_a)
# Ruchome węzły (punkt obrotu na miejscu): fahneNN (zawias przy słupie), neonNN (materiał neon0…, emisyjny), autoNN, laster, bus, dosenballon, kappe.
# live14: bildschirm (9:16, UV 0..1) | dosen14: sorte0–5 (x = 11·k, punkt 0 = drzwi) + schild0–5 | dosen14_oben | bart14: schaum, brief | absturz14: t00… | statue14: statue (skala y od 0 = wyrasta) | wiese14
import bpy, os, sys, math, random, mathutils
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); import gonrgy
ROOT = os.path.dirname(os.path.dirname(HIER)); OUT = os.path.join(ROOT, "public", "stadt", "w14"); TMP = os.path.join(ROOT, "out", "kulisse_a"); FO = gonrgy.SD
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True); PI, sin, cos = math.pi, math.sin, math.cos; R = random.Random(14)

# ───────── siatka: ściany zbierane na materiał, jeden węzeł = jeden obiekt ─────────
ST = [np.eye(4)]; C4 = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])
def drehm(r):
    a, b, c = r; X = np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]]); Y = np.array([[cos(b), 0, sin(b)], [0, 1, 0], [-sin(b), 0, cos(b)]]); Z = np.array([[cos(c), -sin(c), 0], [sin(c), cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
def matr(p=(0, 0, 0), r=(0, 0, 0), k=1.0): m = np.eye(4); m[:3, :3] = drehm((0, r, 0) if np.isscalar(r) else r) * k; m[:3, 3] = p; return m
class mit:
    def __init__(s, p=(0, 0, 0), r=(0, 0, 0), k=1.0): s.m = matr(p, r, k)
    def __enter__(s): ST.append(ST[-1] @ s.m)
    def __exit__(s, *a): ST.pop()
def bei(p, f, r=0, k=1.0):
    with mit(p, r, k): f()
D = {}
def netz(m, V, F, uv, glatt=False):  # uv: na wierzchołek
    V = np.asarray(V, float); W = V @ ST[-1][:3, :3].T + ST[-1][:3, 3]; d = D.setdefault(m, dict(V=[], F=[], U=[], G=[], n=0)); d["V"].append(W); d["U"].append(np.asarray(uv, float)); d["F"] += [[i + d["n"] for i in f] for f in F]; d["G"] += [glatt] * len(F); d["n"] += len(V)
def q(m, P, uv=None):
    P = np.asarray(P, float)
    if uv is None: n = np.abs(np.cross(P[1] - P[0], P[2] - P[0])); uv = P[:, [(2, 1), (0, 2), (0, 1)][int(np.argmax(n))]] / KACH.get(m, 1.0)
    elif len(uv) == 4 and np.isscalar(uv[0]): u0, v0, u1, v1 = uv; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    netz(m, P, [list(range(len(P)))], uv)
def vorn(m, x, y, w, h, z, uv=None): q(m, [(x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z), (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z)], uv)  # prostokąt przodem do +z, środek (x, y)
def flach(m, x0, x1, z0, z1, y, uv=None): q(m, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], uv)  # leżący, z0 bliżej kamery
def box(m, w, h, d, p=(0, 0, 0), r=None, ohne="", fase=0):  # ohne: v h l r o u = bez tej ściany
    if r is not None:
        with mit(p, r): return box(m, w, h, d, (0, 0, 0), None, ohne, fase)
    x, y, z = p; a, b, c = w / 2, h / 2, d / 2; f = min(fase, a * .8, b * .8, c * .8)
    K = lambda s: [(x + i * (a - (f if s != "x" else 0)), y + j * (b - (f if s != "y" else 0)), z + k * (c - (f if s != "z" else 0))) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    X, Y, Z = K("x"), K("y"), K("z"); FL = {"v": [Z[1], Z[5], Z[7], Z[3]], "h": [Z[4], Z[0], Z[2], Z[6]], "l": [X[0], X[1], X[3], X[2]], "r": [X[5], X[4], X[6], X[7]], "o": [Y[3], Y[7], Y[6], Y[2]], "u": [Y[0], Y[4], Y[5], Y[1]]}
    for s, P in FL.items():
        if s not in ohne: q(m, P)
    if f:
        for i, j in ((0, 1), (2, 3), (4, 5), (6, 7)): q(m, [X[i], X[j], Y[j], Y[i]])
        for i, j in ((0, 2), (1, 3), (4, 6), (5, 7)): q(m, [X[i], X[j], Z[j], Z[i]])
        for i, j in ((0, 4), (1, 5), (2, 6), (3, 7)): q(m, [Y[i], Y[j], Z[j], Z[i]])
        for i in range(8): netz(m, [X[i], Y[i], Z[i]], [[0, 1, 2]], [(0, 0)] * 3)
def gitter(m, P, wahl=None, wu=1, wv=1, glatt=True, uv=None):  # P[j][i] punkty → powierzchnia
    P = np.asarray(P, float); J, I = P.shape[:2]; u0, v0, u1, v1 = uv or (0, 0, wu, wv); uv = [(u0 + i / (I - 1) * (u1 - u0), v0 + j / (J - 1) * (v1 - v0)) for j in range(J) for i in range(I)]
    netz(m, P.reshape(-1, 3), [[j * I + i, j * I + i + 1, (j + 1) * I + i + 1, (j + 1) * I + i] for j in range(J - 1) for i in range(I - 1) if wahl is None or wahl(i, j)], uv, glatt)
def dreh(m, pr, n=20, p=(0, 0, 0), r=(0, 0, 0), wu=1, vv=None, u0=0):  # bryła obrotowa (promień, y); szew z tyłu
    L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(pr, pr[1:])])]; L = L / max(L[-1], 1e-6) if vv is None else np.array(vv); k = n + 1
    V = [(-a * sin(2 * PI * i / n), y, -a * cos(2 * PI * i / n)) for a, y in pr for i in range(k)]; uv = [(i / n * wu + u0, L[j]) for j in range(len(pr)) for i in range(k)]
    with mit(p, r): netz(m, V, [[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(len(pr) - 1) for i in range(n)], uv, True)
def zyl(m, a, h, p=(0, 0, 0), r=(0, 0, 0), n=16, b=None):
    b = a if b is None else b
    with mit(p, r):
        dreh(m, [(a, -h / 2), (b, h / 2)], n)
        for y, k in ((-h / 2, a), (h / 2, b)): netz(m, [(k * sin(2 * PI * i / n), y, k * cos(2 * PI * i / n)) for i in range(n)], [list(range(n))[::1 if y > 0 else -1]], [(0, 0)] * n)
def kugel(m, a, p=(0, 0, 0), s=(1, 1, 1), n=14, k=9, rau=0):
    P = []
    for j in range(k + 1):
        t = PI * j / k; Z = []
        for i in range(n + 1): w = 2 * PI * i / n; g = a * (1 + rau * sin(i % n * 2.3 + j * 1.7) * sin(t)); Z.append((g * sin(t) * sin(w) * s[0], -g * cos(t) * s[1], g * sin(t) * cos(w) * s[2]))
        P.append(Z)
    with mit(p): gitter(m, P)
def rohr(m, pts, rad, k=8, wu=1, wv=1):
    P = np.asarray(pts, float); n = len(P); rad = np.broadcast_to(rad, n); up = None; Z = []
    for i in range(n):
        t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; t = t / np.linalg.norm(t); h = up if up is not None else (np.array([1., 0, 0]) if abs(t[0]) < .8 else np.array([0, 0, 1.])); u = h - t * h.dot(t); u = u / np.linalg.norm(u); up = u; v = np.cross(t, u); Z.append([P[i] + (u * cos(2 * PI * j / k) + v * sin(2 * PI * j / k)) * rad[i] for j in range(k + 1)])
    gitter(m, Z, wu=wu, wv=wv)

# ───────── materiały: „art:#kolor” albo tekstura z TEX ─────────
KACH, TEX, BM = {}, {}, {}
def lin(h): return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
ART = dict(matt=(.85, 0, 0), putz=(.9, 0, 0), stein=(.8, 0, 0), lack=(.22, 0, 0), glanz=(.35, 0, 0), metall=(.28, .85, 0), stoff=(.95, 0, 0), blatt=(.6, 0, 0), leucht=(.5, 0, 1))
def tex(name, a, kachel=1.0, rauh=.8, metall=0, leucht=0, hoehe=None, qual=80):
    f = os.path.join(TMP, name + ".jpg"); Image.fromarray(np.clip(np.asarray(a, float), 0, 255).astype(np.uint8)).save(f, quality=qual); g = None
    if hoehe is not None: H, k = hoehe; dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * k; N = np.dstack([-dx, dy, np.ones_like(H)]); N /= np.linalg.norm(N, axis=2, keepdims=True); g = os.path.join(TMP, name + "_n.jpg"); Image.fromarray(((N * .5 + .5) * 255).astype(np.uint8)).save(g, quality=80)
    TEX[name] = (f, g, rauh, metall, leucht); KACH[name] = kachel
def stoffm(m):
    if m in BM: return BM[m]
    x = bpy.data.materials.new(m.replace(":#", "_")); x.use_nodes = True; N, L = x.node_tree.nodes, x.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    if m in TEX:
        f, g, ra, me, le = TEX[m]; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f, check_existing=True); t.image.pack(); L.new(t.outputs[0], b.inputs["Base Color"])
        if le: L.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = le
        if g: t2 = N.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(g, check_existing=True); t2.image.colorspace_settings.name = "Non-Color"; t2.image.pack(); nm = N.new("ShaderNodeNormalMap"); L.new(t2.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"])
    else:
        a, h = m.split(":"); ra, me, le = ART[a]; c = lin(h) + [1]; b.inputs["Base Color"].default_value = c
        if le: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = 1.6
        if a == "lack": b.inputs["Coat Weight"].default_value = 1; b.inputs["Coat Roughness"].default_value = .05
    b.inputs["Roughness"].default_value = ra; b.inputs["Metallic"].default_value = me; BM[m] = x; return x
def fertig(name, p=(0, 0, 0), eltern=None):  # zebrane ściany → węzeł z punktem obrotu p
    global D
    assert D, name + " pusty"; me = bpy.data.meshes.new(name); V, F, U, G, MI = [], [], [], [], []; n = 0
    for i, (m, d) in enumerate(D.items()): me.materials.append(stoffm(m)); v = np.vstack(d["V"]); V.append(v); U.append(np.vstack(d["U"])); F += [[k + n for k in f] for f in d["F"]]; G += d["G"]; MI += [i] * len(d["F"]); n += len(v)
    V = np.vstack(V) - np.array(p); U = np.vstack(U); me.from_pydata(np.c_[V[:, 0], -V[:, 2], V[:, 1]].tolist(), [], F); l = me.uv_layers.new(name="UV"); vi = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); l.data.foreach_set("uv", U[vi].ravel()); me.polygons.foreach_set("material_index", MI); me.polygons.foreach_set("use_smooth", G); me.update(); D = {}
    return setze(name, me, p, eltern=eltern)
def bm4(p, r=0, k=1.0): return mathutils.Matrix((C4 @ matr(p, r, k) @ C4.T).tolist())
def setze(name, me, p=(0, 0, 0), r=0, k=1.0, eltern=None):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if eltern: o.parent = eltern; o.matrix_basis = eltern.matrix_basis.inverted() @ bm4(p, r, k)
    else: o.matrix_basis = bm4(p, r, k)
    return o
def vorlage(name, f): f(); o = fertig(name); m = o.data; bpy.data.objects.remove(o); return m
def knoten(name, f, p=(0, 0, 0), r=0, k=1.0): return setze(name, vorlage(name, f), p, r, k)  # f buduje wokół 0 = punkt obrotu

# ───────── tekstury ─────────
def rausch(n=512, a=1.4, seed=0):  # szum bez szwu, 0..1
    g = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; r = np.hypot(*np.meshgrid(f, f)); r[0, 0] = 1; x = np.real(np.fft.ifft2(np.fft.fft2(g.standard_normal((n, n))) / r ** a)); x -= x.mean(); return np.clip(.5 + x / (x.std() * 5), 0, 1)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def misch(a, b, t): return rgb(a) * (1 - t[..., None]) + rgb(b) * t[..., None]
def glas(name, oben, unten, rahmen, seed, warm=.10, n=4, px=512, vorh=.25, le=.05):
    g = random.Random(seed); A = np.zeros((px, px, 3)); c = px // n; Y = np.linspace(0, 1, c)[:, None] * np.ones((1, c)); X = Y.T; W = rausch(px, 1.8, seed)
    for j in range(n):
        for i in range(n):
            t = np.clip(Y * .9 + (X - .5) * .25 * g.choice((-1, 1)) + g.uniform(-.2, .2), 0, 1); z = misch(oben, unten, t) * (.72 + .5 * g.random()); k = g.random()
            if k < warm: z = misch("#ffd890", "#d98a3c", np.clip(Y * .8 + .1, 0, 1))
            elif k < warm + vorh: m = np.abs(X - .5) > .22 + .1 * g.random(); z[m] = z[m] * .45 + rgb(g.choice(["#e9e2d2", "#d9c9ae", "#c7d4dd"])) * .5
            s = np.abs((X + Y * .7 + g.random()) % 1.1 - .3) < .07; z[s] = z[s] * .82 + 44; z = z * (1 - .55 * np.exp(-Y * 9))[..., None] * (1 - .25 * np.exp(-X * 14))[..., None]
            b = max(2, c // 26); f = (X * c < b) | (X * c > c - b) | (Y * c < b) | (Y * c > c - b) | (np.abs(X - .5) * c < b * .5) | (np.abs(Y - .34) * c < b * .4); z[f] = rgb(rahmen); A[j * c:(j + 1) * c, i * c:(i + 1) * c] = z
    tex(name, A * (.93 + .14 * W[..., None]), rauh=.16, leucht=le)
def fugen(n, reihen, spalten, fuge, seed=0, weich=6):  # mur: wysokość i numer kamienia
    y, x = np.mgrid[0:n, 0:n] / n; r = np.floor(y * reihen).astype(int); sx = x * spalten + .5 * (r % 2); s = np.floor(sx).astype(int) % spalten; dx = np.minimum(sx % 1, 1 - sx % 1) / spalten; dy = np.minimum(y * reihen % 1, 1 - y * reihen % 1) / reihen; d = np.minimum(dx, dy) - fuge; return np.clip(d * n / weich, 0, 1), np.random.default_rng(seed).random((reihen, spalten))[r, s]
def grundtex():
    N = rausch(512, 1.0, 1); N2 = rausch(512, 2.2, 2); K = np.random.default_rng(3).random((512, 512)); g3 = lambda a: a[..., None]
    tex("asphalt", misch("#3a404c", "#565d6a", np.clip(N * .7 + K * .3 - .05, 0, 1)) * g3(.9 + .2 * N2), 5, .92, qual=70)
    h, z = fugen(512, 2, 2, .006, 4, 3); tex("platten", misch("#d6d6d4", "#f0efeb", z) * g3(.94 + .1 * N) * g3(h) + rgb("#5c6470") * g3(1 - h), 3.2, .7)
    h, z = fugen(512, 6, 5, .006, 5, 16); M = rausch(512, 1.7, 6); tex("pflaster", misch("#c79c8b", "#ecc9b8", z) * g3(.82 + .3 * M) * g3(h) + rgb("#b18a7c") * g3(1 - h), 2.4, .85, hoehe=(h + M * .5, 1.5))
    h, z = fugen(512, 16, 6, .0035, 7, 3); tex("backstein", misch("#a8492f", "#cc6a47", z) * g3(h) + rgb("#e2cdb8") * g3(1 - h), 1.9, .9); tex("backhell", misch("#ddb48e", "#f0cfab", z) * g3(h) + rgb("#f6ead8") * g3(1 - h), 1.9, .9)
    y, x = np.mgrid[0:512, 0:512] / 512; r = np.floor(y * 8); sx = x * 8 + .5 * (r % 2); c = np.abs(sx % 1 - .5); hz = np.clip(y * 8 % 1 + .25 - c * c * 1.8, 0, 1); zz = np.random.default_rng(8).random((8, 8))[r.astype(int), np.floor(sx).astype(int) % 8]
    for n_, a, b in (("dach_rot", "#a53f2a", "#d9674a"), ("dach_blau", "#33507a", "#5a7fb0"), ("dach_braun", "#6a4634", "#94674c")): tex(n_, misch(a, b, zz) * g3(.45 + .62 * hz), 2.0, .8, hoehe=(hz, 2.5))
    tw = .5 + .5 * np.sin((x + y) * 2 * PI * 64); tex("kappenstoff", misch("#14151a", "#2a2c34", np.clip(tw * .6 + N * .4, 0, 1)), 9, .95)
    st = np.repeat(rausch(512, .8, 9)[:1], 512, 0) * .6 + rausch(512, 1.6, 10) * .4; tex("haar", misch("#2f2016", "#7d5a3c", np.clip(st * 1.5 - .25, 0, 1)), 1, .5, hoehe=(st, 2.0)); rg = .5 + .5 * np.sin(y * 2 * PI * 7 + np.sin(x * 2 * PI * 5) * .5); tex("rinde", misch("#7a5232", "#c08a55", np.clip(rg * .7 + N * .4, 0, 1)), 1, .95)
    tex("rasen", misch("#558a34", "#8db653", np.clip(N * .6 + K * .4, 0, 1)), 3, .95, qual=65); tex("weg", misch("#d9bd92", "#f3dfba", np.clip(N * .7 + K * .3, 0, 1)), 3, .95, qual=70); tex("haut", misch("#e2a288", "#f4c5ab", N2), 4, .55); tex("beton", misch("#a49b90", "#d6cdbf", np.clip(N * .8 + K * .2, 0, 1)), 2.5, .95); tex("holz", misch("#7c4c2a", "#b77a47", np.clip(rausch(512, 1.2, 12)[:, :1] * .75 + st.T * .5, 0, 1)), 1.2, .7)
    glas("glas_dunkel", "#7fb2d8", "#2c4a70", "#3b4350", 21); glas("glas_schwarz", "#5a7086", "#141b28", "#2a2418", 22, warm=.2, vorh=.1); glas("glas_gruen", "#8fe0cc", "#1d7a70", "#e8f0ee", 23, warm=.04, vorh=.12); glas("glas_blau", "#b4e2ff", "#2a78c4", "#e6eef4", 24, warm=.02, vorh=.04); glas("glas_haus", "#a8d4ee", "#4f7fa6", "#f8f2e4", 25, warm=.12, n=2, vorh=.6)
    tex("leer", np.full((64, 64, 3), 244), 1, .35, leucht=.25); x = rausch(256, 1.2, 30); tex("schaumweiss", misch("#e9f0f6", "#ffffff", x), 1, .75, leucht=.06, hoehe=(x, 1.0)); w = rausch(256, 1.0, 31); tex("pappe", misch("#b07a45", "#cf9a62", np.clip(w * .8 + .1, 0, 1)), .9, .92)
def rund_dose(E, w, h):  # płaski obrazek puszki z cieniowaniem walca (regały)
    Z = np.asarray(E.crop((40, 0, 472, 1024)).resize((w, h), Image.LANCZOS), float); u = np.linspace(-1, 1, w); Z = Z * (.42 + .66 * np.sqrt(1 - u * u * .96))[None, :, None] + (np.exp(-((u + .45) / .1) ** 2) * 60)[None, :, None]; return Image.fromarray(np.clip(Z, 0, 255).astype(np.uint8))
def dosentex():
    E = [gonrgy.etikett(s) for s in SMAK]; fach = lambda d, y: d.rectangle([0, y, 512, y + 22], fill="#e9b83c")
    for k, e in enumerate(E):
        tex(f"dose{k}", np.asarray(e), 1, .28, metall=.2, qual=72); tex(f"dosek{k}", np.asarray(e.resize((512, 512), Image.LANCZOS)), 1, .28, metall=.2, qual=80); J = Image.new("RGB", (512, 512), "#fff2d6"); d = ImageDraw.Draw(J); Z = rund_dose(e, 78, 200)
        for r in range(2): [(d.ellipse([7 + i * 85, 14 + r * 256, 77 + i * 85, 40 + r * 256], fill="#cfd5da", outline="#8f98a1", width=3), J.paste(Z, (3 + i * 85, 30 + r * 256))) for i in range(6)]; fach(d, 232 + r * 256)
        tex(f"regal{k}", np.asarray(J), 1, .4, leucht=.5)
    J = Image.new("RGB", (512, 512), "#ffcf86"); d = ImageDraw.Draw(J)  # sklep Montego: puszki, czarne czapki, kartony
    for r in range(4):
        y = r * 128; d.rectangle([0, y, 512, y + 118], fill=("#ffcf86", "#f7b765")[r % 2])
        for i in range(8 if r % 2 == 0 else 5):
            X = 16 + i * 100
            if r % 2 == 0: J.paste(rund_dose(E[(i * 5 + r) % 6], 42, 96), (12 + i * 63, y + 20))
            elif i % 2 == 0: d.pieslice([X, y + 38, X + 74, y + 150], 180, 360, fill="#17181d"); d.rounded_rectangle([X + 40, y + 86, X + 98, y + 98], 6, fill="#23252d"); M = MK.copy(); M.thumbnail((26, 26)); J.paste("#ffffff", (X + 26, y + 54), M)
            else: d.rectangle([X, y + 50, X + 84, y + 117], fill=("#d3131f", "#f4f0e6")[i // 2 % 2]); d.rectangle([X - 3, y + 44, X + 87, y + 62], fill="#22252d")
        d.rectangle([0, y + 117, 512, y + 128], fill="#7a4a24")
    tex("regal", np.asarray(J), 1, .5, leucht=.45)
SMAK = list(gonrgy.SORTEN); assert SMAK == ["raspberry", "tropical", "blaubeere", "pflaume", "cherry", "acai"]
FN = {"a": "anton/Anton-Regular.ttf", "k": "archivoblack/ArchivoBlack-Regular.ttf", "s": "lobster/Lobster-Regular.ttf", "f": "unifrakturcook/UnifrakturCook-Bold.ttf", "r": gonrgy.RUND, "m": gonrgy.MONO}; FC = {}
def schrift(n, s): FC[(n, s)] = FC.get((n, s)) or gonrgy.schrift(FN[n], s); return FC[(n, s)]
def marke_():
    gonrgy.schrift(FN["a"], 20); s = open(os.path.join(HIER, "monte_marke.py"), encoding="utf-8").read(); s = s[s.index("def marke("):s.index("def zeile(")]; g = dict(Image=Image, ImageDraw=ImageDraw, ImageFont=ImageFont, SA=os.path.join(FO, "Anton-Regular.ttf")); exec(s, g); return g["marke"]()
def schreib(t, w, h, f="a", farbe="#ffffff", rand=None, dick=0):  # napis dokładnie w w×h
    Q = schrift(f, 220); x0, y0, x1, y1 = Q.getbbox(t, stroke_width=dick * 8); L = Image.new("RGBA", (int(x1 - x0), int(y1 - y0)), (0, 0, 0, 0)); ImageDraw.Draw(L).text((-x0, -y0), t, font=Q, fill=farbe, stroke_width=dick * 8, stroke_fill=rand); return L.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS)
def tafel(zeilen, w, h, bg, farbe, f="a", rahmen="#e9b83c", dreh_=False, rand=None, dick=0, luft=.09, bg2=None):
    W, H = (h, w) if dreh_ else (w, h); V = np.linspace(0, 1, H)[:, None]; I = Image.fromarray(np.repeat((rgb(bg) * (1 - V) + rgb(bg2 or bg) * V)[:, None].astype(np.uint8), W, 1)); d = ImageDraw.Draw(I); b = max(3, min(W, H) // 22)
    if rahmen: d.rectangle([0, 0, W - 1, H - 1], outline=rahmen, width=b)
    l = int(min(W, H) * luft) + b; zeilen = [zeilen] if isinstance(zeilen, str) else zeilen; zh = (H - 2 * l) / len(zeilen)
    for i, t in enumerate(zeilen):
        Q = schrift(f, 220).getbbox(t); a = (Q[2] - Q[0]) / (Q[3] - Q[1]); hh = zh * .86; ww = min(W - 2 * l, hh * a * 1.12); hh = min(hh, ww / a * 1.25); S = schreib(t, ww, hh, f, farbe, rand, dick); I.paste(S, (int((W - ww) / 2), int(l + zh * i + (zh - hh) / 2)), S)
    return I.rotate(90, expand=True) if dreh_ else I
def emblem(px=300, ring="#ff3b30", bg="#101116"): I = Image.new("RGB", (px, px), bg); ImageDraw.Draw(I).ellipse([4, 4, px - 5, px - 5], outline=ring, width=px // 16); M = MK.copy(); M.thumbnail((int(px * .62), int(px * .62))); I.paste("#ffffff", ((px - M.width) // 2, (px - M.height) // 2), M); return I
def plakat():
    I = Image.new("RGB", (400, 520), "#d3131f"); d = ImageDraw.Draw(I); [d.polygon([(200, 230), (200 + 700 * cos(a), 230 + 700 * sin(a)), (200 + 700 * cos(a + .13), 230 + 700 * sin(a + .13))], fill="#e83a35") for a in np.arange(0, 6.28, .26)]; M = MK.copy(); M.thumbnail((290, 330)); I.paste("#ffffff", ((400 - M.width) // 2, 50), M); S = schreib("BUXTEHUDE", 320, 70, "a", "#ffd24a"); I.paste(S, (40, 415), S); d.rectangle([0, 0, 399, 519], outline="#ffd24a", width=10); return I
def goenplakat():  # billboard: trzy puszki i hasło
    I = Image.new("RGB", (620, 400), "#f7b51c"); d = ImageDraw.Draw(I); [d.polygon([(310, 200), (310 + 800 * cos(a), 200 + 800 * sin(a)), (310 + 800 * cos(a + .12), 200 + 800 * sin(a + .12))], fill="#ffd04a") for a in np.arange(0, 6.28, .24)]
    for i, k in enumerate((0, 2, 3)): Z = rund_dose(gonrgy.etikett(SMAK[k]), 104, 262).convert("RGBA").rotate((8, 0, -8)[i], expand=True, resample=Image.BICUBIC); I.paste(Z, (18 + i * 112, 26), Z)
    for t, y, h, w in (("Gönnt", 70, 76, 210), ("euch!", 160, 76, 210)): S = schreib(t, w, h, "r", "#c4121f", "#ffffff", 1); I.paste(S, (388, y), S)
    d.rectangle([0, 312, 620, 400], fill="#c4121f"); S = schreib("GÖNRGY", 250, 62, "r", "#f6f4ec"); I.paste(S, (28, 325), S); S = schreib("Eiskalt genießen", 290, 42, "m", "#ffffff"); I.paste(S, (304, 336), S); d.rectangle([0, 0, 619, 399], outline="#ffffff", width=8); return I
def ortstafel(): I = Image.new("RGB", (460, 300), "#ffcc00"); d = ImageDraw.Draw(I); d.rounded_rectangle([7, 7, 452, 292], 20, outline="#17181d", width=8); [I.paste(S, (int(230 - S.width / 2), y), S) for S, y in ((schreib("Buxtehude", 360, 92, "k", "#17181d"), 66), (schreib("Kreis Stade", 180, 38, "k", "#17181d"), 200))]; return I
def fahnentuch(): I = Image.new("RGB", (170, 420), "#101116"); M = MK.copy(); M.thumbnail((130, 180)); I.paste("#ffffff", ((170 - M.width) // 2, 60), M); S = schreib("GET ON MY LVL", 150, 34, "a", "#ffffff").rotate(90, expand=True); I.paste(S, (68, 235), S); ImageDraw.Draw(I).rectangle([0, 0, 169, 419], outline="#d3131f", width=9); return I
RO, WE, SW, GO = "#c4121f", "#ffffff", "#101116", "#ffd24a"; NEON = ("emblem", "turm", "get_v", "goen_v", "goen_b", "bux_v", "gang")
SCHILDER = {"emblem": emblem, "marke": plakat, "goenplakat": goenplakat, "ort": ortstafel, "fahne": fahnentuch, "turm": lambda: tafel(["GET", "ON", "MY", "LVL"], 250, 700, "#0c0c10", "#ff4335"), "get_v": lambda: tafel("GET ON MY LVL", 110, 760, SW, WE, dreh_=True), "goen_v": lambda: tafel("GÖNRGY", 150, 640, "#c01f2a", "#f6f4ec", "r", rahmen="#f6f4ec", dreh_=True, bg2="#8e1220"), "goen_b": lambda: tafel("GÖNRGY", 150, 640, "#2f9fd6", "#f6f4ec", "r", rahmen="#f6f4ec", dreh_=True, bg2="#17629f"),
    "bux_v": lambda: tafel("BUXTEHUDE", 120, 640, "#8e1420", "#ffe9b8", dreh_=True), "digga": lambda: tafel("Digga!", 460, 230, "#ffc21e", "#d3131f", "s", rahmen=WE, bg2="#ff9a1e"), "diggi": lambda: tafel(["Diggi's", "Kiosk"], 460, 260, RO, WE, "s", rahmen=GO, bg2="#a80f22", luft=.05), "kiosk": lambda: tafel("Diggi's Kiosk", 520, 120, RO, WE, "s", rahmen=GO), "get": lambda: tafel("GET ON MY LVL", 620, 130, "#0e0f13", WE), "goen": lambda: tafel("GÖNRGY", 520, 150, "#c01f2a", "#f6f4ec", "r", rahmen="#f6f4ec", bg2="#8e1220"),
    "onkel": lambda: tafel("Onkel Monte", 520, 120, "#14161c", "#f2c14a", "s"), "yallah": lambda: tafel("Yallah!", 380, 150, "#1f8f3f", WE, "s", rahmen=GO), "freunde": lambda: tafel("So Freunde…", 460, 120, "#1f62c9", WE, "s", rahmen=GO), "gang": lambda: tafel("GANG", 300, 110, SW, "#ff4335", "a", rahmen="#ff4335"), "baecker": lambda: tafel(["richtig köstlich", "schmöchtlich"], 620, 190, "#fff3dc", "#8e3a14", "s", rahmen="#d98a2c", luft=.05), "meer": lambda: tafel("MEERBLICK: JO. GEHT.", 760, 120, "#0f5f9c", WE, "a", rahmen=GO), "frueher": lambda: tafel("Früher war alles besser", 760, 130, "#3a2416", "#f2c97a", "f", rahmen="#d9a544"),
    "zocker": lambda: tafel("Wir sind alles Zocker", 640, 120, "#5a2f9e", WE, "k", rahmen="#c9a4ff"), "letzte": lambda: tafel("14 Letzte Reihe", 420, 80, "#0c0c10", "#ffb52a", "m", rahmen=None), "preis": lambda: tafel(["1,49 €", "Freunde"], 220, 260, "#ffd21c", RO, "k", rahmen=RO), "eiskalt": lambda: tafel("Eiskalt genießen", 560, 100, "#c01f2a", "#f6f4ec", "m", rahmen="#f6f4ec"), "gsteht": lambda: tafel("G steht für Gönnen", 560, 90, "#17181d", "#f6f4ec", "m", rahmen=GO), "euch": lambda: tafel("Gönnt euch!", 460, 130, "#ffc21e", RO, "r", rahmen=WE), "zero": lambda: tafel("alle Zero, alle vegan", 560, 90, "#1f8f3f", WE, "m", rahmen=WE)}
SCH = {}
def atlas(T, name="schild", leucht=.4):  # {klucz: obraz} → strony ≤ 1024 × 1024
    if not T: return
    S, x, y, zh = [Image.new("RGB", (1024, 1024))], 0, 0, 0
    for k, I in sorted(T.items(), key=lambda t: -t[1].height):
        w, h = I.size; assert w <= 1020 and h <= 1020, k
        if x + w + 4 > 1024: x = 0; y += zh + 4; zh = 0
        if y + h > 1024: S.append(Image.new("RGB", (1024, 1024))); x = y = zh = 0
        S[-1].paste(I, (x, y)); SCH[k] = (f"{name}{len(S) - 1}", (x / 1024 + .0008, 1 - (y + h) / 1024 + .0008, (x + w) / 1024 - .0008, 1 - y / 1024 - .0008), w / h); x += w + 4; zh = max(zh, h)
    for i, I in enumerate(S): tex(f"{name}{i}", np.asarray(I), 1, .4, leucht=leucht, qual=84)
def anfang(schilder, mehr=None, fein=False):
    global D, DK, NR
    bpy.ops.wm.read_factory_settings(use_empty=True); BM.clear(); SCH.clear(); D = {}; NR = {}; DK = "dose" if fein else "dosek"; T = {**{k: SCHILDER[k]() for k in schilder.split()}, **(mehr or {})}; atlas({k: v for k, v in T.items() if k not in NEON}); atlas({k: v for k, v in T.items() if k in NEON}, "neon", .85)
def nr(name): NR[name] = NR.get(name, -1) + 1; return f"{name}{NR[name]:02d}"
def schild(k, w, p=(0, 0, 0), r=0, t=.18, seite="#1c1d22", beide=False, h=None):  # tablica z napisem k, szer. w, środek p
    m, uv, a = SCH[k]; h = h or w / a
    with mit(p, r):
        box("glanz:" + seite, w + .1, h + .1, t, ohne="v" + ("h" if beide else "")); vorn("glanz:" + seite, 0, 0, w + .1, h + .1, t / 2 - .01); vorn(m, 0, 0, w, h, t / 2, uv)
        if beide:
            with mit((0, 0, 0), PI): vorn("glanz:" + seite, 0, 0, w + .1, h + .1, t / 2 - .01); vorn(m, 0, 0, w, h, t / 2, uv)

# ───────── GÖNRGY i świat Montego ─────────
def dose(k, r, p=(0, 0, 0), ry=0, n=20, kipp=0, gold=False):  # proporcje jak gonrgy.dose: r = 0,197 h; napis patrzy na +z
    h = r / .197; A = "metall:#e8b53c" if gold else "metall:#dfe4e8"
    with mit(p, (0, ry, kipp)):
        dreh(A if gold else f"{DK}{k}", [(r * .90, h * .012), (r, h * .045), (r, h * .905), (r * .93, h * .945)], n, vv=[0, .035, .957, 1], u0=.75); dreh(A, [(0, h * .03), (r * .78, 0), (r * .84, 0), (r * .90, h * .012)], n); dreh(A, [(r * .93, h * .945), (r * .80, h * .972), (r * .83, h * .985), (r * .83, h), (r * .76, h * .992), (r * .74, h * .97), (0, h * .97)], n); box("metall:#aab3bc", r * .34, h * .008, r * .8, (0, h * .985, r * .2))
    return h
def dose_mini(k, r, p, n=8): h = r / .197; dreh(f"{DK}{k}", [(r, 0), (r, h * .93), (r * .8, h)], n, p, vv=[0, .95, 1], u0=.75); netz("metall:#dfe4e8", [(p[0] + r * .8 * sin(2 * PI * i / n), p[1] + h, p[2] + r * .8 * cos(2 * PI * i / n)) for i in range(n)], [list(range(n))], [(0, 0)] * n); return h
def dosenhaus(k, r, p, ry=0, n=36, stock=3.0):  # wieżowiec-puszka: okna po bokach, napis z przodu zostaje czysty
    h = r / .197
    with mit(p, ry):
        dose(k, r, n=n); ns = int(h * .82 / stock)
        for j in range(ns):
            y = h * .08 + (j + .5) * h * .82 / ns
            for e in (1, -1):
                for w in np.arange(PI * .33, PI * .69, min(.32, 2.1 / r)):
                    with mit((e * r * sin(w), y, r * cos(w)), e * w): u = R.randrange(4) / 4; b = min(1.5, r * .24); hh = min(1.7, stock * .55); vorn("glas_dunkel", 0, 0, b, hh, .06, (u, u, u + .25, u + .25)); [box("metall:#e2b24c", .1, hh + .2, .16, (g * b / 2, 0, .05), ohne="hou") for g in (-1, 1)]; [box("metall:#e2b24c", b + .3, .12, .3, (0, g * (hh / 2 + .05), .08), ohne="h") for g in (-1, 1)]
        for y in (.05, .90): dreh("metall:#e2b24c", [(r * 1.0, h * y - .12), (r * 1.05, h * y - .12), (r * 1.05, h * y + .12), (r * 1.0, h * y + .12)], n)
    return h
def ortsschild(): schild("ort", 1.7, (0, 2.0, 0), t=.05, seite="#8d949c"); [zyl("metall:#aab2bb", .045, 2.6, (e * .7, 1.3, -.06), n=8) for e in (-1, 1)]
def bild_(k, x, y, w, h, z): vorn(SCH[k][0], x, y, w, h, z, SCH[k][1])
def automat(k=0):  # automat z puszkami, podświetlony
    c = "lack:" + ("#c01f2a", "#e0a516", "#2f9fd6", "#5a2f9e", "#8e1220", "#3a1f50")[k]; S_ = "glanz:#15161a"; box(c, 1.15, 2.05, .85, (0, 1.06, 0), fase=.05); box("matt:#15161a", .98, .1, .75, (0, .05, 0)); vorn(f"regal{k}", -.13, 1.22, .74, 1.1, .432, (0, 0, .67, 1)); box(S_, .8, .06, .05, (-.13, .64, .43)); box(S_, .72, .22, .04, (-.13, .36, .42)); box(S_, .17, .5, .04, (.41, 1.2, .42)); vorn("leucht:#8ff0a0", .41, 1.36, .12, .08, .442); [vorn("glanz:#e8ecf0", .41 + (i % 3 - 1) * .045, 1.24 - i // 3 * .05, .03, .03, .442) for i in range(9)]; bild_("goen", 0, 1.92, .9, .24, .432); [bei((e * .58, 1.05, 0), lambda: bild_("goen_v", 0, 0, .42, 1.75, .002), e * PI / 2) for e in (-1, 1)]
def bude():  # Diggi's Kiosk: wolno stojąca budka, przód +z
    c, w = "lack:#c4121f", "lack:#ffffff"; box(c, 3.0, 1.05, 2.0, (0, .53, 0), fase=.03); box(w, 3.2, .09, .5, (0, 1.1, 1.0), fase=.02); [box(w, .14, 1.5, .14, (e * 1.43, 1.85, g * .93)) for e in (-1, 1) for g in (-1, 1)]; box("putz:#ffe9b8", 2.8, 1.5, .06, (0, 1.85, -.92)); vorn("regal", 0, 1.85, 2.7, 1.45, -.86, (0, 0, 1.5, .5)); [box(w, .06, 1.5, 1.8, (e * 1.44, 1.85, 0)) for e in (-1, 1)]; box("lack:#8e1220", 3.4, .22, 2.4, (0, 2.7, 0), fase=.04); markise(3.1, 2.62, "stoff:#c4121f", "stoff:#fff6ea", .9, 9, z=1.05)
    schild("kiosk", 3.0, (0, 3.2, 1.0), t=.12, seite="#ffd24a"); dose(1, .3, (-1.1, 2.8, -.3), .4, 16); dose(0, .36, (-.2, 2.8, -.4), 0, 16); dose(2, .3, (.8, 2.8, -.3), -.3, 16); bild_("preis", -1.0, .53, .66, .78, 1.012); bild_("fahne", 1.15, .53, .32, .78, 1.012); [dose_mini(i % 6, .07, (-1.3 + i * .16, 1.15, 1.05)) for i in range(6)]; [box("glanz:" + ("#e8c86a", "#d3131f", "#2f8bd0")[i % 3], .16, .22, .02, (.25 + i * .2, 1.27, 1.08), (-.3, 0, 0)) for i in range(5)]
def rad(x, y, z, r=.42):
    with mit((x, y, z), PI / 2 if x > 0 else -PI / 2): dreh("matt:#15161a", [(r * .6, .14), (r * .88, .14), (r, .09), (r, -.14)], 20, r=(PI / 2, 0, 0)); zyl("metall:#cfd4da", r * .64, .03, (0, 0, .1), (PI / 2, 0, 0), 16); [zyl("metall:#8a919b", .025, .04, (r * .35 * sin(i * 1.257), r * .35 * cos(i * 1.257), .125), (PI / 2, 0, 0), 6) for i in range(5)]
def laster(k=0):  # dostawczak GÖNRGY, przód +z, 6,2 m
    c, W, S_ = "lack:#c01f2a", "lack:#ffffff", "lack:#10151f"; box(W, 2.15, 2.3, 4.2, (0, 1.85, -.95), fase=.05); box("matt:#1a1c22", 1.9, .3, 5.6, (0, .55, 0)); P = [[(x * 1.02, y, z) for x in (-1, 1)] for y, z in ((.45, 2.95), (1.05, 3.0), (1.3, 2.9), (2.15, 2.3), (2.35, 2.0), (2.35, 1.2))]; gitter(c, P[:3], glatt=False); gitter(S_, P[2:4], glatt=False); gitter(c, P[3:], glatt=False)
    for e in (-1, 1): netz(c, [(e * 1.02, y, z) for y, z in ((.45, 1.2), (.45, 2.95), (1.05, 3.0), (1.3, 2.9), (2.15, 2.3), (2.35, 2.0), (2.35, 1.2))], [list(range(7))], [(0, 0)] * 7); netz(S_, [(e * 1.026, y, z) for y, z in ((1.3, 1.45), (1.3, 2.7), (2.05, 2.2), (2.05, 1.45))], [[0, 1, 2, 3]], [(0, 0)] * 4); box("leucht:#fff6dc", .34, .18, .06, (e * .72, .85, 2.98)); [rad(e * 1.0, .42, z) for z in (2.15, -1.6)]; box("glanz:#15161a", .12, .34, .1, (e * 1.18, 1.6, 2.55)); bei((e * 1.08, 1.85, -.95), lambda: bild_("goenplakat", 0, .03, 3.4, 2.15, .006), e * PI / 2)
    box("glanz:#15161a", 1.1, .26, .05, (0, .85, 2.99)); box("glanz:#ffffff", .5, .12, .03, (0, .6, 2.99)); bild_("goen", 0, 2.62, 1.9, .5, 1.165); bei((0, 1.85, -3.06), lambda: (bild_("goen", 0, .55, 1.7, .5, .006), bild_("euch", 0, -.3, 1.4, .4, .006), box("matt:#1a1c22", .03, 2.2, .02)), PI); dose(k, .3, (0, 2.4, 1.55), 0, 18)
def linienbus():  # autobus „14 Letzte Reihe”, przód +z, 9 m
    c = "lack:#ffc21e"; box(c, 2.4, 1.05, 9, (0, .85, 0), fase=.08); box("glanz:#141a24", 2.34, 1.05, 8.9, (0, 1.88, 0), fase=.05); box(c, 2.4, .5, 9, (0, 2.62, 0), fase=.1); [box(c, 2.42, 1.1, .12, (0, 1.88, -3.9 + i * 1.5)) for i in range(5)]; [rad(e * 1.14, .45, z, .46) for e in (-1, 1) for z in (2.9, -2.7)]; bild_("letzte", 0, 2.6, 1.9, .36, 4.51); [box("leucht:#fff6dc", .36, .18, .05, (e * .85, .75, 4.5)) for e in (-1, 1)]; vorn("glanz:#ffffff", 0, .5, .5, .12, 4.51); [bei((e * 1.21, .95, 0), lambda: (bild_("get", 0, 0, 3.6, .72, .004), bild_("letzte", 2.4, 1.68, 1.7, .32, .004)), e * PI / 2) for e in (-1, 1)]
def palette(k, s=3):
    [box("holz", 1.2, .03, .13, (0, .14, -.36 + i * .18)) for i in range(5)]; [box("holz", .12, .11, .8, (x, .06, 0)) for x in (-.5, 0, .5)]; h = .085 / .197
    for j in range(s): [dose_mini(k, .085, (-.5 + a * .2, .16 + j * (h + .02), -.3 + b * .2)) for a in range(6) for b in range(4) if b == 3 or a in (0, 5) or j == s - 1]; box("pappe", 1.18, .018, .8, (0, .155 + j * (h + .02), 0))
def aufsteller(k="preis"): [schild(k, .72, (0, .55, e * .16), (-.28, 0 if e > 0 else PI, 0), t=.03, seite="#ffffff") for e in (1, -1)]
def fahne(b=.66, h=1.63):  # punkt 0 = zawias przy słupie, materiał wisi pod poprzeczką w stronę +x
    m, uv, a = SCH["fahne"]; rohr("glanz:#17191f", [(0, 0, 0), (b + .1, 0, 0)], .022, 6); P = [[(.06 + b * i / 5, -.02 - h * j / 7, .07 * (j / 7) * sin(i * 1.1 + j * .9)) for i in range(6)] for j in range(8)][::-1]; gitter(m, P, uv=uv); Q = [[(x, y, z - .008) for x, y, z in r[::-1]] for r in P]; gitter(m, Q, uv=uv)
def mast(h=6.5): zyl("metall:#d9dde2", .05, h, (0, h / 2, 0), n=10, b=.035); kugel("metall:#e2b24c", .09, (0, h + .05, 0), n=10, k=7)
def ballon(k=0):  # balon w kształcie puszki z koszem
    dose(k, 2.7, (0, 0, 0), .2, 36); [rohr("matt:#5a3a22", [(1.7 * cos(a), .1, 1.7 * sin(a)), (.5 * cos(a), -3.2, .5 * sin(a))], .03, 4) for a in np.arange(.4, 6.5, PI / 3)]; box("holz", 1.1, .85, 1.1, (0, -3.6, 0), fase=.06); box("stoff:#c4121f", 1.2, .12, 1.2, (0, -3.2, 0))
def kappe_klein(p=(0, 0, 0), k=1.0, m="stoff:#17181d", s="stoff:#1d1f26", z="stoff:#f4f2ea", fein=False):  # czapka z daszkiem, przód +z; fein = duża: panele, guzik, znak
    with mit(p, 0, k):
        if not fein: kugel(m, .2, (0, .04, 0), (1, .95, 1.05), 12, 8); netz(s, [(x, .05 - .02 * abs(x) / .18, z_) for x, z_ in ((-.18, .12), (-.17, .28), (-.09, .37), (.09, .37), (.17, .28), (.18, .12))], [list(range(6))], [(0, 0)] * 6); box(z, .15, .11, .012, (0, .12, .185), (-.35, 0, 0)); return
        K = lambda t, w, r=.2: (r * cos(t) ** .75 * sin(w), .24 * sin(t) ** .9, r * 1.06 * cos(t) ** .75 * cos(w)); T = np.linspace(0, PI / 2 * .995, 14); dreh(m, [(.2, -.02), (.2, 0)], 48); gitter(m, [[K(t, w) for w in np.linspace(-PI, PI, 49)] for t in T]); kugel(m, .02, (0, .24, 0), n=12, k=8)
        for w in np.arange(0, 2 * PI, PI / 3) + PI / 6: rohr(z, [K(t, w, .2015) for t in T], .0022, 5)
        B = lambda u, v, y=0: (.185 * sin(u) * (1 + .12 * v), .012 + .02 * cos(u) * (1 - v) + y - .035 * abs(sin(u)) ** 2 * v, .2 * cos(u) + .19 * v * max(0, cos(u)) ** .55); U = np.linspace(-PI * .47, PI * .47, 25); [gitter(s, [[B(u, v, y) for u in U] for v in np.linspace(0, 1, 8)]) for y in (0, -.012)]; rohr(s, [B(u, 1, -.006) for u in U], .0068, 8); [rohr(z, [B(u, v, .002) for u in U], .0014, 5) for v in (.3, .55, .8)]
        M, uv, a = SCH["znak"] if "znak" in SCH else SCH["fahne"]; gitter(M, [[(lambda p_: (p_[0], p_[1], p_[2] + .002))(K(t, w, .2015)) for w in np.linspace(-.42, .42, 13)] for t in np.linspace(.18, .98, 11)], uv=uv)

# ───────── wieżowce ─────────
def fassade(w, h, nx, ny, gl, wand, band=None, pw=.4, sh=.55, t=.35, rot=0):  # przód z = 0
    vorn(gl, 0, h / 2, w, h, -t, (rot, rot, rot + nx / 4, rot + ny / 4)); band = band or wand
    for i in range(nx + 1): box(wand, pw if 0 < i < nx else pw * 1.7, h, t, (-w / 2 + i * w / nx + (pw * .85 if i == 0 else -pw * .85 if i == nx else 0), h / 2, -t / 2), ohne="hou")
    for j in range(ny + 1): box(band, w, sh, t * .72, (0, min(max(j * h / ny, sh / 2), h - sh / 2), -t * .64), ohne="hlr")
STIL = {"beige": ("glas_dunkel", "putz:#efdfc2", "putz:#d9c4a0", 2.0, 3.0, .55, .7), "weiss": ("glas_dunkel", "putz:#f3f1ec", "putz:#cfd3d8", 1.7, 3.0, .5, .6), "gold": ("glas_schwarz", "metall:#d9a544", "metall:#a87a2c", 2.2, 3.2, .26, .34), "ziegel": ("glas_dunkel", "backstein", "putz:#efe0c8", 2.3, 3.2, .95, .8), "orange": ("glas_dunkel", "putz:#e0936a", "putz:#f3dcc0", 2.2, 3.1, .8, .62), "schwarz": ("glas_schwarz", "glanz:#1b1d25", "metall:#d9a544", 2.4, 3.2, .42, .16), "sand": ("glas_dunkel", "backhell", "putz:#fff3dc", 2.2, 3.1, .9, .55), "blau": ("glas_blau", "glanz:#eef3f7", "glanz:#9fc4e4", 2.6, 3.2, .14, .2)}
SEITEN = lambda w, d: (("v", w, d, 0), ("r", d, w, PI / 2), ("l", d, w, -PI / 2), ("h", w, d, PI))
def klotz(w, d, h, y, stil, seiten="vlrh"):
    gl, wand, band, bx, by, pw, sh = STIL[stil]
    for s, a, b, ry in SEITEN(w, d):
        nx, ny = max(2, round(a / bx)), max(1, round(h / by))
        with mit((0, y, 0), ry), mit((0, 0, b / 2)):
            if s in seiten: fassade(a, h, nx, ny, gl, wand, band, pw, sh, rot=(ord(s) % 4) / 4)
            else: vorn(gl, 0, h / 2, a, h, 0, (0, 0, nx / 4, ny / 4))
    box(wand, w + .3, .5, d + .3, (0, y + h + .05, 0)); box(wand, w + .7, .22, d + .7, (0, y + h + .3, 0), ohne="u"); flach("beton", -w / 2, w / 2, d / 2, -d / 2, y + h + .42)
def dachzeug(w, d, y, seed, k=None):
    g = random.Random(seed); box("stein:#b9b2a6", w * .42, 2.2, d * .4, (w * .12, y + 1.1, -d * .1), ohne="u"); box("stein:#8d8b88", w * .46, .2, d * .44, (w * .12, y + 2.3, -d * .1)); X, Z = -w * .24, d * .12
    if k is None: zyl("holz", .95, 1.9, (X, y + 2.0, Z), n=14); dreh("dach_braun", [(1.1, 2.95), (0, 3.7)], 14, (X, y, Z))
    else: dose(k % 6, 1.15, (X, y + 1.1, Z), g.uniform(-.4, .4), 20)  # wieża ciśnień = puszka
    [rohr("metall:#5c6470", [(X + a * .6, y, Z + b * .6), (X + a * .6, y + 1.1, Z + b * .6)], .06, 5) for a in (-1, 1) for b in (-1, 1)]; [box("metall:#b8bfc7", 1.1, .8, .8, (g.uniform(-.35, .35) * w, y + .4, g.uniform(.2, .4) * d), ohne="u") for i in range(2)]; g.random() < .6 and rohr("metall:#8b939e", [(w * .12, y + 2.3, -d * .1), (w * .12, y + 8, -d * .1)], [.12, .03], 6)
def turmhaus(x, z, w, d, h, stil, seed=0, stufen=2, seiten="vlr", dk=None):
    with mit((x, 0, z)):
        y, a, b, H = 0, w, d, [h] if stufen == 1 else [h * .62, h * .25, h * .13][:stufen]; H[-1] += h - sum(H)
        for i, k in enumerate(H): klotz(a, b, k, y, stil, seiten); y += k + .4; ax, bx = a, b; a *= .78; b *= .78
        dachzeug(ax, bx, y, seed, dk)
def rundhaus(x, z, w, d, h, gl="glas_gruen", band="glanz:#f4f7f6", by=3.1):
    r = min(w, d) * .42; P = [(sx * (w / 2 - r) + r * cos(a), sz * (d / 2 - r) + r * sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)) for a in np.linspace(a0, a0 + PI / 2, 5)]; P.append(P[0]); L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(P, P[1:])])]; ny = round(h / by)
    with mit((x, 0, z)):
        for i in range(len(P) - 1): a, b = P[i + 1], P[i]; q(gl, [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], h, b[1]), (a[0], h, a[1])], (L[i + 1] / 8.4, 0, L[i] / 8.4, ny / 4))
        for j in range(1, ny + 1): y = j * h / ny; gitter(band, [[(u * (1 + e / w * 2), y + v, s * (1 + e / d * 2)) for u, s in P[::-1]] for e, v in ((0, -.5), (.42, -.42), (.42, .05), (0, .12))], glatt=False)
        netz(band, [(u, h + .1, s) for u, s in P[:-1]], [list(range(len(P) - 1))[::-1]], [(0, 0)] * (len(P) - 1)); dachzeug(w * .8, d * .8, h + .1, 3)
def gitterhaus(x, z, w, d, h, seiten="vlr"):  # szkło z białą kratą po skosie
    with mit((x, 0, z)):
        for s, a, b, ry in SEITEN(w, d):
            with mit((0, 0, 0), ry), mit((0, 0, b / 2)):
                nx, ny = max(2, round(a / 5)), max(2, round(h / 7)); cx, cy = a / nx, h / ny; vorn("glas_blau", 0, h / 2, a, h, 0, (0, 0, a / 8, h / 11))
                if s in seiten: L, w_ = math.hypot(cx, cy), math.atan2(cy, cx); [box("glanz:#f4f7fa", L, .34, .3, (-a / 2 + (i + .5) * cx, (j + .5) * cy, .1), (0, 0, e * w_), ohne="hlr") for i in range(nx) for j in range(ny) for e in (-1, 1)]; [box("glanz:#dfe8ef", a, .3, .24, (0, j * cy, .08), ohne="hlr") for j in range(ny + 1)]
        [box("glanz:#f4f7fa", .5, h, .5, (e * w / 2, h / 2, g * d / 2), ohne="ou") for e in (-1, 1) for g in (-1, 1)]; box("glanz:#f4f7fa", w + .5, .8, d + .5, (0, h, 0)); dachzeug(w, d, h + .4, 5)

# ───────── Buxtehude (B-104): miasto Montego zamiast nowojorskich wieżowców ze wzoru ─────────
# Cegła ze schodkowym szczytem, mur pruski, czerwone dachy, kościół św. Piotra, pomnik zająca i jeża. Nazwy i miejsca wywołań zostają, zmienia się bryła.
BALKEN = ("holz", "matt:#3a2418", "matt:#5a1f18", "matt:#1f3a2c"); GEFACH = ("putz:#fbf3e2", "putz:#ffe2a8", "putz:#f4c9a8", "backstein")
hoch = lambda h: 15 + .24 * h  # dawna wysokość wieżowca → dom
def hausfront(w, h, art, seed, giebel=True, voll=True):  # przód z = 0; szczyt nad h
    g = random.Random(seed); fach = art == "fach"; ny = max(2, round(h / 3.2)); nx = max(2, round(w / 2.5)); sy, sx = h / ny, w / nx; wand = g.choice(GEFACH) if fach else ("backstein" if seed % 3 else "backhell"); bk = g.choice(BALKEN); wr = "lack:#ffffff"; T_ = .16
    vorn(wand, 0, h / 2, w, h, 0)
    def fe(x, y, a, b):
        u = g.randrange(2) / 2; vorn(wr, x, y, a + .22, b + .22, .05); vorn("glas_haus", x, y, a, b, .07, (u, u, u + .5, u + .5)); vorn(wr, x, y, .07, b, .09); vorn(wr, x, y + b * .12, a, .07, .09)
        if voll: box(wr if fach else "putz:#e9e2d4", a + .4, .10, .24, (x, y - b / 2 - .12, .10), ohne="h")
        if voll and not fach: box("putz:#e9e2d4", a + .3, .20, .12, (x, y + b / 2 + .20, .05), ohne="h")
    for j in range(ny):
        for i in range(nx): fe(-w / 2 + (i + .5) * sx, j * sy + sy * .52, min(1.15, sx * .5), sy * .54)
    if fach:
        for j in range(ny + 1): box(bk, w + .1, .24, T_ * 1.5, (0, min(j * sy, h - .12) if j else .12, T_ / 2), ohne="h")
        for i in range(nx + 1): box(bk, .20, h, T_, (-w / 2 + min(max(i * sx, .1), w - .1), h / 2, T_ / 2), ohne="hou")
        for j in range(ny):
            box(bk, w, .13, T_ * .8, (0, j * sy + sy * .20, T_ * .4), ohne="hlr")
            for e in (-1, 1): L = math.hypot(sx * .30, sy * .9); box(bk, .15, L, T_ * .8, (e * (w / 2 - sx * .17), (j + .5) * sy, T_ * .4), (0, 0, e * math.atan2(sx * .24, sy * .9)), ohne="h")
    else:
        for j in range(1, ny): box("putz:#d8cfbd" if j % 2 else "backhell", w, .16, .12, (0, j * sy, .05), ohne="h")
        [box("backstein", .34, h, .16, (e * (w / 2 - .17), h / 2, .06), ohne="hou") for e in (-1, 1)]
    if not giebel: return
    H = w * (.62 if fach else .60)
    if fach:
        netz(wand, [(-w / 2, h, 0), (w / 2, h, 0), (0, h + H, 0)], [[0, 1, 2]], [(0, 0), (w / 4, 0), (w / 8, H / 4)])
        for k in (.0, .34, .66): a = w * (1 - k); box(bk, a, .22, T_, (0, h + H * k + .1, T_ / 2), ohne="h")
        for i in range(-2, 3): x = i * w / 6; b = H * (1 - abs(x) / (w / 2)); b > .5 and box(bk, .18, b, T_, (x, h + b / 2, T_ / 2), ohne="hou")
        for e in (-1, 1): L = math.hypot(w / 2, H); box(bk, L + .5, .34, .5, (e * w / 4, h + H / 2 + .05, .12), (0, 0, -e * math.atan2(H, w / 2)))
        [fe(x, h + y, 1.0, 1.3) for x, y in ((-w * .13, H * .19), (w * .13, H * .19), (0, H * .50))]
    else:  # schodkowy szczyt
        n = 6
        for k in range(n):
            a = w * (1 - k / n) + .1; y = h + H * k / n; box("backstein" if wand == "backstein" else wand, a, H / n + .02, .5, (0, y + H / n / 2, -.24)); [box("putz:#f3ead8", w / n / 2 + .16, .16, .66, (e * (a / 2 - w / n / 4 - .02), y + H / n + .06, -.24)) for e in (-1, 1)]
        box("putz:#f3ead8", w / n + .3, .18, .7, (0, h + H + .08, -.24)); [fe(x, h + y, .9, 1.4) for x, y in ((-w * .17, H * .18), (0, H * .18), (w * .17, H * .18), (0, H * .55))]; voll and (zyl("metall:#e2b24c", .55, .1, (0, h + H * .80, .06), (PI / 2, 0, 0), n=20), zyl("putz:#ffffff", .45, .12, (0, h + H * .80, .07), (PI / 2, 0, 0), n=20), box("matt:#17181d", .06, .34, .04, (0, h + H * .80 + .12, .15)), box("matt:#17181d", .26, .06, .04, (.1, h + H * .80, .15)))
def satteldach(w, d, h, H, m="dach_rot", quer=None):  # grzbiet wzdłuż z; quer = drugi dach w poprzek
    for e in (-1, 1):
        L = math.hypot(w / 2, H); q(m, [(e * (w / 2 + .3), h - H * .3 / (w / 2), e * d / 2), (e * (w / 2 + .3), h - H * .3 / (w / 2), -e * d / 2), (0, h + H, -e * d / 2), (0, h + H, e * d / 2)], [(0, 0), (d / 4, 0), (d / 4, L / 4), (0, L / 4)])
    rohr(m, [(0, h + H + .03, -d / 2), (0, h + H + .03, d / 2)], .16, 6)
def giebelhaus(x, z, w, d, h, art, seed=0, seiten="vlr"):
    with mit((x, 0, z)):
        for s, a, b, ry in SEITEN(w, d):
            with mit((0, 0, 0), ry), mit((0, 0, b / 2)):
                if s in seiten: hausfront(a, h, art, seed, True, voll="v" == s or len(seiten) < 3)
                else: vorn("backstein", 0, h / 2, a, h, 0)
        r = .62 if art == "fach" else .60; satteldach(w, d - .5, h, w * r - .25, ("dach_rot", "dach_braun", "dach_rot")[seed % 3])
        if any(k in seiten for k in "lr"):
            with mit((0, 0, 0), PI / 2): satteldach(d, w - .5, h, d * r - .25, ("dach_rot", "dach_braun", "dach_rot")[seed % 3])
        for e, k in ((-.24, .55), (.27, .40)): y = h + w * r * (1 - abs(e) * 2); box("backstein", 1.1, 3.0, .9, (e * w, y + .8, -d * .22)); box("putz:#e9e2d4", 1.4, .2, 1.2, (e * w, y + 2.35, -d * .22)); [zyl("matt:#8a4a34", .16, .5, (e * w + g_ * .28, y + 2.7, -d * .22), n=8) for g_ in (-1, 1)]
def turmhaus(x, z, w, d, h, stil, seed=0, stufen=2, seiten="vlr", dk=None): giebelhaus(x, z, w, d, hoch(h), "fach" if (int(seed) + len(stil)) % 2 else "stein", int(seed), seiten)
def gitterhaus(x, z, w, d, h, seiten="vlr"): giebelhaus(x, z, w, d, hoch(h), "fach", 7, seiten)
def rundhaus(x, z, w, d, h, *a, **k): giebelhaus(x, z, w, d, hoch(h), "stein", 4, "vlr")
def kirche(h=66):  # św. Piotra: ceglana wieża, wysoki hełm z miedzi, tarcze zegara; przód +z
    b = 12; H = h * .46; K = "lack:#4fa88c"; hausfront(b, H, "stein", 1, False); [bei((e * b / 2, 0, -b / 2), lambda: hausfront(b, H, "stein", 1, False), e * PI / 2) for e in (-1, 1)]; [box("backhell", 1.3, H + 1.2, 1.3, (e * b / 2, H / 2, g_)) for e in (-1, 1) for g_ in (0, -b)]; box("putz:#f3ead8", b + 1.2, .5, b + 1.2, (0, H + .2, -b / 2))
    for i in range(8): a, c = PI / 8 + i * PI / 4, PI / 8 + (i + 1) * PI / 4; P = [[(r * cos(t), y, r * sin(t) - b / 2) for t in (c, a)] for r, y in ((b * .60, H + .4), (b * .40, H + 6), (b * .16, H + 22), (.05, h))]; gitter(K, P, glatt=False)
    for e in (-1, 1): [dreh(K, [(1.0, 0), (.05, 6.0)], 8, (e * b * .46, H + .4, -b / 2 + g_ * b * .46)) for g_ in (-1, 1)]
    kugel("metall:#f0c040", .7, (0, h + .4, -b / 2)); box("metall:#f0c040", .18, 3, .18, (0, h + 2.2, -b / 2)); box("metall:#f0c040", 1.4, .18, .18, (0, h + 2.6, -b / 2)); zyl("metall:#f0c040", 2.5, .3, (0, H * .86, .15), (PI / 2, 0, 0), n=32); zyl("putz:#17181d", 2.2, .34, (0, H * .86, .17), (PI / 2, 0, 0), n=32); [box("metall:#f0c040", .18, .5, .06, (1.8 * sin(k * PI / 6), H * .86 + 1.8 * cos(k * PI / 6), .37), (0, 0, -k * PI / 6)) for k in range(12)]; box("metall:#f0c040", .2, 1.6, .06, (.0, H * .86 + .7, .40)); box("metall:#f0c040", 1.1, .2, .06, (.5, H * .86, .40))
def hase_igel():  # „Hase und Igel”, bajka z Buxtehude: brąz na cokole
    B_ = "metall:#b0793c"; box("stein:#cfc8bb", 1.5, .7, 1.0, (0, .35, 0), fase=.05); box("stein:#e2dccf", 1.65, .12, 1.15, (0, .74, 0), fase=.03); kugel(B_, .22, (-.32, 1.12, 0), (.85, 1.25, .8)); kugel(B_, .15, (-.28, 1.52, .06)); [rohr(B_, [(-.30 + e * .05, 1.62, .04), (-.34 + e * .07, 1.84, 0), (-.40 + e * .09, 2.05, -.05)], [.04, .05, .015], 7) for e in (-1, 1)]; [kugel(B_, .09, (-.32 + e * .12, .87, .12), (.8, .7, 1.7)) for e in (-1, 1)]; [rohr(B_, [(-.32 + e * .14, 1.25, .08), (-.32 + e * .2, 1.05, .2)], .045, 6) for e in (-1, 1)]; kugel(B_, .075, (-.28, 1.49, .19))
    kugel(B_, .24, (.36, 1.02, 0), (1.05, .9, 1.0)); dreh(B_, [(.12, 0), (.03, .2), (0, .22)], 10, (.36, .97, .18), (PI / 2, 0, 0)); g = random.Random(4)
    for i in range(70): a, c = g.random() * PI * 1.3 + PI * .85, g.uniform(.0, 1.25); p_ = np.array([cos(a) * sin(c + .2), cos(c), sin(a) * sin(c + .2) * 1.0]); rohr(B_, [np.array([.36, 1.02, 0]) + p_ * .21, np.array([.36, 1.02, 0]) + p_ * .34], [.016, .003], 4)

# ───────── niskie domy przy ulicy ─────────
def fenster(x, y, w, h, rahmen="lack:#fff8ea", einf="putz:#fff3dc", balkon=False, laden=None, t=.22):
    u = R.randrange(2) / 2; vorn("glas_haus", x, y + h / 2, w, h, -t, (u, u, u + .5, u + .5))
    for e in (-1, 1): box(rahmen, .09, h, .12, (x + e * (w / 2 - .045), y + h / 2, -t + .06), ohne="hou"); box(einf, .16, h + .2, .16 + abs(t), (x + e * (w / 2 + .08), y + h / 2, .08 - t / 2), ohne="h")
    for yy in (.045, h - .045): box(rahmen, w, .09, .12, (x, y + yy, -t + .06), ohne="hlr")
    box(rahmen, .05, h, .07, (x, y + h / 2, -t + .035), ohne="hou"); box(einf, w + .5, .13, .36, (x, y - .06, .1), ohne="h"); box(einf, w + .42, .24, .22 + abs(t), (x, y + h + .1, .11 - t / 2), ohne="h"); box(einf, w + .6, .09, .42, (x, y + h + .26, .14), ohne="h")
    if laden: [box(laden, w * .42, h, .06, (x + e * (w * .71 + .16), y + h / 2, .04), ohne="h") for e in (-1, 1)]; [vorn("glanz:#2b2d36", x + e * (w * .71 + .16), y + .16 + i * (h - .3) / 5, w * .34, .03, .075) for e in (-1, 1) for i in range(6)]
    if balkon:
        box(einf, w + .9, .16, .9, (x, y - .2, .42)); E_ = "glanz:#1b1d24"; box(E_, w + .9, .06, .06, (x, y + .8, .84)); [vorn(E_, x - (w + .84) / 2 + i * (w + .84) / 9, y + .33, .04, .95, .84) for i in range(10)]; [box(E_, .05, .06, .84, (x + e * (w + .85) / 2, y + .8, .42)) for e in (-1, 1)]
        for i in range(6): kugel(("blatt:#4fae3f", "blatt:#77cc52", "blatt:#ff5a7c")[i % 3], .16, (x - w * .45 + i * w * .18, y + .02, .74), n=6, k=4)
def markise(w, y, a, b, t=1.5, n=None, z=0):
    n = n or max(5, round(w / .5))
    for i in range(n): x0, x1 = -w / 2 + i * w / n, -w / 2 + (i + 1) * w / n; m = (a, b)[i % 2]; q(m, [(x0, y - .62, z + t), (x1, y - .62, z + t), (x1, y, z), (x0, y, z)]); vorn(m, (x0 + x1) / 2, y - .76, x1 - x0, .28, z + t + .01); netz(m, [((x0 + x1) / 2 + (x1 - x0) / 2 * cos(k), y - .9 - .13 * sin(k), z + t + .01) for k in np.linspace(0, PI, 7)], [list(range(7))[::-1]], [(0, 0)] * 7)
    for e in (-1, 1): netz(a, [(e * w / 2, y, z), (e * w / 2, y - .62, z + t), (e * w / 2, y - .62, z)], [[0, 1, 2]], [(0, 0)] * 3)
def geschaeft(w, st, wand, sch, mark=("stoff:#e0202c", "stoff:#fff6ea"), d=9, einf="putz:#fff3dc", sims="putz:#fff3dc", balkon=False, laden=None, front="glanz:#22242c", h0=4.2, hs=3.1, dachsch=None, mitte=None, blick=0):  # przód z = 0, do −d
    H = h0 + st * hs; nx = max(2, round(w / 2.7)); fw, fh = min(1.35, w / nx * .55), 1.9; X = [-w / 2 + (i + .5) * w / nx for i in range(nx)]; G_ = "metall:#e2b24c"
    for a, b in zip([-w / 2] + [x + fw / 2 for x in X], [x - fw / 2 for x in X] + [w / 2]): vorn(wand, (a + b) / 2, (h0 + H) / 2, b - a, H - h0, 0)
    for x in X:
        for j in range(st): y0 = h0 + j * hs; vorn(wand, x, y0 + .375, fw, .75, 0); vorn(wand, x, (y0 + .75 + fh + y0 + hs) / 2, fw, hs - .75 - fh, 0); fenster(x, y0 + .75, fw, fh, einf=einf, balkon=balkon and j % 2 == 0, laden=laden)
    for e, ry in ((-1, -PI / 2), (1, PI / 2)):
        with mit((e * w / 2, 0, -d / 2), ry): vorn(wand, 0, H / 2, d, H, 0); [fenster(-d / 4 + i * d / 2, h0 + j * hs + .75, fw, fh, einf=einf, t=-.03) if blick in (0, e) else vorn("glas_haus", -d / 4 + i * d / 2, h0 + j * hs + 1.7, fw, fh, .02, (0, 0, .5, .5)) for i in range(2) for j in range(st)]
    bei((0, 0, -d), lambda: vorn(wand, 0, H / 2, w, H, 0), PI); flach("beton", -w / 2, w / 2, 0, -d, H); [box(sims, .5, st * hs, .14, (e * (w / 2 - .25), h0 + st * hs / 2, .06), ohne="hou") for e in (-1, 1)]; box(sims, w + .5, .3, .5, (0, h0 + .1, .15)); box(sims, w + .5, .5, d + .4, (0, H + .1, -d / 2 + .15)); box(sims, w + 1.1, .22, d + .9, (0, H + .45, -d / 2 + .2)); nd = round(w / .8); [box(sims, .2, .26, .3, (-w / 2 + .2 + i * (w - .4) / nd, H - .26, .2), ohne="ho") for i in range(nd + 1)]
    vorn("regal", 0, h0 / 2, w - .4, h0 - 1, -.9, (0, 0, round(w / 3), 1)); flach("holz", -w / 2, w / 2, 0, -.9, .1); flach("putz:#fff0cf", -w / 2, w / 2, 0, -.9, h0 - .5); n = max(3, round(w / 2.2)); n += 1 - n % 2; bw = w / n  # parter
    for i in range(n + 1): x = -w / 2 + i * bw + (.14 if i == 0 else -.14 if i == n else 0); box(front, .28, h0 - .3, .3, (x, (h0 - .3) / 2, -.05), ohne="hou"); box(G_, .34, .12, .36, (x, h0 - .62, -.05), ohne="h"); box(G_, .34, .16, .36, (x, .1, -.05), ohne="h")
    for i in range(n):
        x = -w / 2 + (i + .5) * bw; mi = i == n // 2; box(front, bw, .1 if mi else .55, .24, (x, .05 if mi else .27, -.08), ohne="hlr"); box(front, bw, .1, .16, (x, 2.75, -.08), ohne="hlr"); box(front, bw, .5, .3, (x, h0 - .3, -.05), ohne="hlr")
        if mi: [box(front, .08, 2.7, .1, (x + k, 1.4, -.06), ohne="hou") for k in (-bw / 2 + .2, 0, bw / 2 - .2)]; [box(G_, .05, .7, .07, (x + e * .12, 1.25, .02)) for e in (-1, 1)]; box("stein:#d8d2c6", bw + .5, .14, .8, (x, .07, .4), ohne="u")
        else:
            for k in range(2): h_ = .7 + .25 * k; p = (x - .45 + k * .9, .1 + h_, -.5); box("glanz:#e8c08a", .5, h_, .3, (p[0], .1 + h_ / 2, -.55), ohne="hu"); kappe_klein(p) if (i + k) % 2 else dose(R.randrange(3), .11, p, 0, 10)
    if sch: a = SCH[sch][2]; b = min(w * .82, 1.2 * a); schild(sch, b, (0, h0 + .15, .5))
    if mitte: k, b, y = mitte; schild(k, b, (0, y, .32), t=.3, seite="#e2b24c")
    if mark: markise(w - .5, h0 - .62, *mark, z=.12)
    if not front.startswith("glanz:#262a36") and wand != "glanz:#262a36":  # Buxtehude: belki na tynku, dach ze szczytem
        if wand.startswith("putz"):
            bk = "matt:#4a2a1a"; [box(bk, w, .20, .10, (0, h0 + .3 + j * hs, .05), ohne="h") for j in range(st + 1)]; [box(bk, .17, H - h0, .10, (-w / 2 + .55 + i * (w - 1.1) / nx, (h0 + H) / 2, .05), ohne="hou") for i in range(nx + 1)]; [box(bk, .14, math.hypot(.8, hs * .85), .08, (e * (w / 2 - 1.0), h0 + (j + .5) * hs, .04), (0, 0, e * math.atan2(.8, hs * .85)), ohne="h") for e in (-1, 1) for j in range(st)]
        with mit((0, H + .5, -1.2)): W_, G2 = w - .6, (w - .6) * .52; netz(wand, [(-W_ / 2, 0, 0), (W_ / 2, 0, 0), (0, G2, 0)], [[0, 1, 2]], [(0, 0), (W_ / 4, 0), (W_ / 8, G2 / 4)]); [box("matt:#4a2a1a", math.hypot(W_ / 2, G2) + .4, .30, .4, (e * W_ / 4, G2 / 2 + .05, .06), (0, 0, -e * math.atan2(G2, W_ / 2))) for e in (-1, 1)]; box("matt:#4a2a1a", W_ * .55, .18, .12, (0, G2 * .45, .04)); vorn("lack:#ffffff", 0, G2 * .24, 1.5, 1.7, .05); vorn("glas_haus", 0, G2 * .24, 1.25, 1.45, .07, (0, 0, .5, .5))
        with mit((0, H + .5, -d / 2 - .6)): satteldach(w - .6, d - 1.4, 0, (w - .6) * .52 - .05)
    if dachsch: a = SCH[dachsch][2]; b = min(w * .8, 3.4 * a); schild(dachsch, b, (0, H + 1.1 + b / a / 2, -.4), beide=True, seite="#e2b24c"); [box("glanz:#1b1d24", .12, 1.4, .12, (e * b * .35, H + .7, -.55)) for e in (-1, 1)]
    for e in (-1, 1): box("glanz:#1b1d24", .1, .1, .5, (e * (w / 2 - .3), 3.0, .3)); kugel("leucht:#ffe2a0", .17, (e * (w / 2 - .3), 2.85, .52), n=10, k=6)

# ───────── meble uliczne, zieleń, auta ─────────
def palme(h=6.5, a=.9, seed=0): baum(h * .82, seed + 11)  # Buxtehude: lipy zamiast palm ze wzoru
def palme_alt(h=6.5, a=.9, seed=0):
    g = random.Random(seed); n = 12; P = [(a * (i / n) ** 2, h * i / n, .25 * sin(i / n * 3)) for i in range(n + 1)]; rohr("rinde", P, [.24 - .10 * (i / n) + (.10 if i == 0 else 0) for i in range(n + 1)], 10, 1, h / 1.1); t = P[-1]; kugel("rinde", .26, t, (1, 1.1, 1), n=8, k=6)
    for i in range(17):
        w = i * 2.399 + g.random() * .3; L = 2.5 + g.random() * .5; st = .95 - 1.15 * (i / 17); f = ("blatt:#3c9a3a", "blatt:#5cbb45", "blatt:#2c7f35")[i % 3]
        K = lambda s: np.array([t[0] + cos(w) * L * s * (1 - .12 * s), t[1] + .15 + L * (st * s - (.75 + .2 * st) * s * s), t[2] + sin(w) * L * s * (1 - .12 * s)]); S_ = np.array([-sin(w), 0, cos(w)]); rohr("blatt:#8a9a3c", [K(s) for s in (0, .25, .5, .75, 1)], [.035, .03, .024, .016, .006], 4)
        for j in range(1, 17):
            s = j / 17; p = K(s); v = K(min(1, s + .05)) - p; v = v / (np.linalg.norm(v) + 1e-9); ln = .72 * sin(PI * min(1, s * .85 + .16)) ** .7 + .08
            for e in (-1, 1): z = p + S_ * e * ln * .8 + v * ln * .55 + np.array([0, -.34 * ln, 0]); b = v * .06; m_ = (p + z) / 2 + np.array([0, .05, 0]); netz(f, [p - b * .5, p + b, m_ + b * 1.1, z, m_ - b * 1.1], [[0, 1, 2, 3, 4]], [(0, 0)] * 5)
    [kugel("glanz:#7a4a24", .13, (t[0] + .22 * cos(k * 2.1), t[1] - .16, t[2] + .22 * sin(k * 2.1)), n=8, k=6) for k in range(4)]
GRUEN = ("blatt:#4c9c36", "blatt:#6cba44", "blatt:#377f2f")
def laub(c, r, n, g, s0):
    for k in range(n): a, b = g.random() * 6.28, math.acos(g.uniform(-.8, 1)); m = np.array([sin(b) * cos(a), cos(b), sin(b) * sin(a)]); p = np.array(c) + m * r * g.uniform(.85, 1.08); u = np.cross(m, [g.random(), 1, g.random()]); u = u / (np.linalg.norm(u) + 1e-6); v = np.cross(m, u) + m * .55; s = s0 * g.uniform(.8, 1.3); netz(GRUEN[k % 3], [p - u * s, p - v * s * .6, p + u * s, p + v * s], [[0, 1, 2, 3]], [(0, 0)] * 4)
def baum(h=5, seed=0):
    g = random.Random(seed); rohr("rinde", [(0, 0, 0), (.08, h * .25, 0), (0, h * .5, .06)], [.26, .17, .12], 9, 1, 2)
    for i in range(9): x, y, z, r = g.uniform(-1, 1) * h * .2, h * (.5 + .36 * g.random()), g.uniform(-1, 1) * h * .2, h * (.15 + .07 * g.random()); rohr("rinde", [(0, h * .42, 0), (x * .6, y * .85, z * .6), (x, y, z)], [.09, .05, .02], 5); kugel(GRUEN[2], r * .82, (x, y, z), n=9, k=6, rau=.12); laub((x, y, z), r, 95, g, .15)
def busch(r=.5, seed=0, bluete=None):
    g = random.Random(seed); kugel(GRUEN[2], r * .85, (0, r * .8, 0), n=10, k=7, rau=.08); laub((0, r * .8, 0), r, 110, g, r * .17)
    if bluete: [kugel("blatt:" + bluete, r * .07, (r * 1.05 * sin(b) * cos(a), r * .8 + r * 1.05 * cos(b), r * 1.05 * sin(b) * sin(a)), n=6, k=4) for a, b in ((g.random() * 6.28, g.uniform(.1, 1.7)) for i in range(16))]
def laterne(h=4.6):
    S_ = "glanz:#17191f"; dreh(S_, [(.24, 0), (.24, .12), (.17, .2), (.15, .6), (.085, .75), (.065, 1.0), (.055, h - .3), (.09, h - .25), (.05, h - .1), (.05, h + .3), (0, h + .4)], 12)
    for e in (-1, 1): rohr(S_, [(0, h - .35, 0), (e * .25, h - .15, 0), (e * .52, h - .18, 0), (e * .55, h - .02, 0)], .035, 7); zyl(S_, .13, .06, (e * .55, h, 0), n=12); kugel("leucht:#ffe6ae", .23, (e * .55, h + .24, 0), n=16, k=10); zyl(S_, .07, .07, (e * .55, h + .48, 0), n=10)
def auto(f):  # przód +z, 4,5 m
    K = np.array([(2.27, .60, .66), (2.2, .72, .80), (1.9, .84, .90), (1.0, .98, .94), (.55, 1.22, .94), (.15, 1.40, .94), (-.6, 1.44, .94), (-1.2, 1.34, .94), (-1.7, 1.10, .92), (-2.1, 1.02, .87), (-2.26, .72, .74)]); Z = np.r_[2.27, np.linspace(2.2, -2.2, 36), -2.26]; T = np.interp(-Z, -K[:, 0], K[:, 1]); B = np.interp(-Z, -K[:, 0], K[:, 2]); T[2:-2] = np.convolve(T, [.25, .5, .25], "same")[2:-2]; P = []
    for z, t, b in zip(Z, T, B): g = min(.93, t - .05); k = b * (.94 if t < 1.08 else .74 + .1 * max(0, 1.24 - t) / .16); h = [(0, .24), (b * .9, .24), (b * .99, .34), (b * 1.01, .58), (b * .985, .8), (b * .95, g), (k, t - .05), (k * .82, t - .008), (k * .4, t + .012), (0, t + .016)]; P.append([(-x, y, z) for x, y in h] + [(x, y, z) for x, y in h[::-1][1:]])
    n = len(P[0]); zm = (Z[1:] + Z[:-1]) / 2; tm = (T[1:] + T[:-1]) / 2; sg = lambda i, j: (i in (5, 12) and tm[j] > 1.12 and not (-.42 < zm[j] < -.30) and -1.62 < zm[j] < .62) or (6 <= i <= 11 and (.2 < zm[j] < .92 or -1.72 < zm[j] < -1.18))
    gitter("lack:" + f, P, lambda i, j: not sg(i, j)); gitter("lack:#10151f", P, sg); [netz("lack:" + f, P[j], [list(range(n))], [(0, 0)] * n) for j in (0, -1)]
    for x in (-1, 1):
        for z in (1.42, -1.42): zyl("matt:#0b0c10", .41, .05, (x * .925, .37, z), (0, 0, PI / 2), 18); rad(x * .87, .34, z, .34)
        box("leucht:#fff6dc", .36, .11, .1, (x * .56, .68, 2.17), (0, x * .32, 0), ohne="h"); box("leucht:#ff2a22", .38, .1, .06, (x * .55, .84, -2.21), (0, PI - x * .2, 0), ohne="h"); kugel("lack:" + f, .1, (x * 1.02, .98, .52), (1.1, .7, .7), n=8, k=5); [box("matt:#1a1c22", .012, .5, .012, (x * .957, .6, z)) for z in (.5, -.36, -1.18)]; [box("metall:#d9dde2", .02, .03, .16, (x * .962, .78, z)) for z in (.2, -.62)]
    box("matt:#0d0e12", 1.0, .16, .04, (0, .44, 2.255)); box("metall:#d9dde2", .7, .03, .05, (0, .6, 2.27)); [box("glanz:#ffffff", .5, .12, .03, (0, y, z)) for y, z in ((.44, 2.28), (.6, -2.285))]; box("matt:#0d0e12", 1.5, .1, .1, (0, .3, -2.2))
def kuebel(f="stein:#f0ede6", w=1.4): box(f, w, .55, w * .7, (0, .275, 0), fase=.05); box("glanz:#4a3222", w - .16, .05, w * .7 - .16, (0, .55, 0))
def beet(s=0): kuebel(); [bei((x, .5, 0), lambda: busch(.42, s + int(x * 10)), x * 9) for x in (-.35, .35)]
def schirm(f, f2="stoff:#fff6ea"):
    K = lambda i, y, r=1.25: (r * sin(i * PI / 4), y, r * cos(i * PI / 4)); zyl("metall:#e8e4da", .03, 2.3, (0, 1.15, 0), n=8); [(netz((f, f2)[i % 2], [(0, 2.65, 0), K(i, 2.15), K(i + 1, 2.15)], [[0, 1, 2]], [(0, 0)] * 3), q((f, f2)[i % 2], [K(i, 2.0), K(i + 1, 2.0), K(i + 1, 2.15), K(i, 2.15)])) for i in range(8)]
    zyl("lack:#ffffff", .42, .04, (0, .74, 0), n=18); dose_mini(R.randrange(3), .05, (.1, .76, .1)); [(box("lack:#c98a4a", .4, .05, .4, (e * .8, .45, 0)), box("lack:#c98a4a", .05, .45, .4, (e * .98, .7, 0)), [box("metall:#5c6470", .03, .45, .03, (e * .8 + a * .17, .22, b * .17)) for a in (-1, 1) for b in (-1, 1)]) for e in (-1, 1)]
def ampel(): rohr("glanz:#1b1d24", [(0, 0, 0), (0, 4.8, 0), (-1.2, 5.3, 0), (-3.6, 5.35, 0)], .07, 8); [(box("glanz:#1b1d24", .36, 1.0, .26, (x, y, .05), fase=.04), [kugel(("leucht:#ff3b30", "glanz:#5a4a1a", "glanz:#1a4a2a")[i], .11, (x, y + .3 - i * .3, .17), (1, 1, .4), n=10, k=6) for i in range(3)]) for x, y in ((-3.4, 4.75), (0, 3.4))]
def bank(): [box("holz", 1.7, .05, .13, (0, .45, -.16 + i * .16)) for i in range(3)]; [box("holz", 1.7, .13, .04, (0, .62 + i * .17, -.27 - i * .03)) for i in range(2)]; [box("glanz:#1b1d24", .06, .45, .42, (e * .7, .22, -.02)) for e in (-1, 1)]; [box("glanz:#1b1d24", .06, .45, .05, (e * .7, .68, -.31)) for e in (-1, 1)]
def lichterkette(x0, x1, y, z, tief=1.5, n=14): P = [(x0 + (x1 - x0) * i / n, y - tief * (1 - (2 * i / n - 1) ** 2), z) for i in range(n + 1)]; rohr("matt:#15161a", P, .03, 4); [kugel("leucht:#ffd98a", .13, (a[0], a[1] - .16, a[2]), n=8, k=5) for a in P[1:-1]]
# ruchome węzły
def neon(k, b, p, r=0, arm=0):  # arm: strona ściany (−1 lewa, 1 prawa, 0 bez wysięgnika); punkt 0 = środek neonu
    h = b / SCH[k][2]; knoten(nr("neon"), lambda: (schild(k, b, t=.3, seite="#e2b24c", beide=True), arm and [box("glanz:#1b1d24", .5, .1, .1, (arm * (b / 2 + .22), g * h * .3, 0)) for g in (-1, 1)]), p, r)
def fahnen(L_, k=1.0): m = vorlage("fahne", fahne); [setze(nr("fahne"), m, p, r, k) for p, r in L_]

# ───────── strasse14 ─────────
def kappenrand(r=205, h=62, z=0):  # brzeg czarnej czapki: horyzont miasta
    A = np.linspace(-PI * .98, -PI * .02, 73); pr = [(r - 26, -3), (r - 14, 2), (r - 7, h * .3), (r - 3, h * .62), (r, h * .86), (r + 5, h * .98), (r + 13, h), (r + 24, h * .9)]; gitter("kappenstoff", [[(a * cos(w), y, a * sin(w) + z) for w in A[::-1]] for a, y in pr], wu=70, wv=8)
    for a, y in ((r - 4.0, h * .60), (r - 1.9, h * .74), (r + 3, h * .965)): [box("stoff:#f4f2ea", 3.2, .6, .6, (a * cos(w), y, a * sin(w) + z), (0, -w - PI / 2, 0), ohne="h") for w in np.linspace(-PI * .85, -PI * .15, 96)]
    for w in A[6::12]: rohr("matt:#0a0b0e", [((a - .4) * cos(w), y, (a - .4) * sin(w) + z) for a, y in pr[1:]], .7, 6)
def mittelturm(p, h=66):  # wieża kościoła na końcu ulicy; neon i tarcza to osobne węzły
    h = h * .72
    with mit(p): bei((0, 0, 7), lambda: kirche(h)); schild("get", 9, (0, h * .17, 7.6), t=.4, seite="#d9a544")
    global D
    alt, D = D, {}; W = np.linspace(0, 2 * PI, 37)[:-1]; m, uv, _ = SCH["emblem"]; u = (uv[0] + uv[2]) / 2; v = (uv[1] + uv[3]) / 2; k = (uv[2] - uv[0]) / 2 * .985
    def tarche(): zyl("glanz:#101116", 4.4, 1.6, r=(PI / 2, 0, 0), n=36); netz(m, [(4.2 * cos(a), 4.2 * sin(a), .83) for a in W], [list(range(36))], [(u + k * cos(a), v + k * sin(a)) for a in W]); [kugel("leucht:#ffd070", .16, (4.45 * cos(a), 4.45 * sin(a), .75), n=6, k=4) for a in W]
    knoten(nr("neon"), tarche, (p[0], p[1] + h * .36, p[2] + 7.9)); D = alt  # czapka jako tarcza zegara
SG = dict(einf="metall:#d9a544", sims="metall:#d9a544"); L_ = "stoff:#fff6ea"; WM = "glanz:#f6f6f2"
AUTOF = (("gruen", "#3fae2a"), ("gelb", "#ffc21e"), ("silber", "#d5dae0"), ("schwarz", "#17181d"), ("rot", "#d8202e"))
def autos(L):
    A = {n: vorlage("auto_" + n, lambda: auto(f)) for n, f in AUTOF if any(n == l[2] for l in L)}
    for x, y, z, n, r in ((x, y, z, n, r) for x, y, n, z, r in L): setze(nr("auto"), A[n], (x, y, z), r)
def strasse14():
    anfang("emblem marke goenplakat ort fahne turm get_v goen_v goen_b bux_v digga diggi kiosk get goen onkel yallah freunde gang baecker meer zocker letzte preis euch"); b = 4.7; z0, z1 = 16, -150; flach("asphalt", -b, b, z0, z1, 0)
    for e in (-1, 1): box("platten", 14.5, .16, z0 - z1, (e * (b + 7.25), .08, (z0 + z1) / 2), ohne="u"); box("stein:#c9c6bf", .28, .2, z0 - z1, (e * (b + .14), .1, (z0 + z1) / 2), ohne="u")
    [flach(WM, x - .08, x + .08, z, z - 3, .012) for z in np.arange(z0 - 2, z1, -6.0) for x in (-2.35, 2.35)]; [flach(WM, x - .07, x + .07, z0, z1, .012) for x in (-.16, .16, -b + .35, b - .35)]; [flach(WM, -b + .6 + i, -b + 1.15 + i, -32.4, -35.6, .014) for i in range(8)]; flach("rasen", -230, 230, 60, -230, -.05); fertig("boden")
    ry = {-1: PI / 2, 1: -PI / 2}; X0 = 8.2; an = lambda e, z, f, x=X0: bei((e * x, .16, z), f, ry[e])
    an(-1, -14.5, lambda: geschaeft(12, 4, "putz:#ffb347", "baecker", balkon=True, sims="putz:#fff3ea", dachsch="digga", mitte=("goenplakat", 5.2, 9.6), blick=-1)); an(1, -13.5, lambda: geschaeft(12, 5, "glanz:#262a36", "get", ("stoff:#17181d", "stoff:#e2b24c"), balkon=True, dachsch="goen", mitte=("marke", 3.0, 9.8), blick=1, **SG))
    an(-1, -27.5, lambda: geschaeft(12.5, 5, "putz:#f4a9b4", "zocker", ("stoff:#e0202c", "stoff:#ffd24a"), dachsch="diggi", blick=-1)); an(1, -26.5, lambda: geschaeft(12.5, 5, "backhell", "meer", ("stoff:#0f5f9c", L_), balkon=True, dachsch="yallah", blick=1)); fertig("haeuser_vorn")
    turmhaus(-16.5, 1, 16, 15, 26, "sand", 11, 1, "r"); turmhaus(16.5, 1.5, 16, 16, 30, "orange", 12, 1, "l")
    turmhaus(-16.5, -42, 16, 15, 40, "orange", 1, 2, "vr", dk=1); gitterhaus(-17, -60, 17, 17, 58, "vr"); dosenhaus(0, 7.6, (-16.6, 0, -80), .55, 40, 4.2); turmhaus(-16.5, -100, 16, 17, 70, "beige", 4, 3, "vr"); turmhaus(-16.5, -120, 16, 18, 52, "sand", 5, 2, "vr")
    turmhaus(16.5, -41, 16, 15, 48, "gold", 6, 3, "vl", dk=0); dosenhaus(2, 7.6, (16.6, 0, -59), -.5, 40, 4.0); turmhaus(16.5, -78, 16, 17, 72, "weiss", 8, 3, "vl"); rundhaus(16, -99, 15, 18, 56, "glas_blau", "glanz:#dfe9f0"); turmhaus(16.5, -121, 16, 18, 60, "orange", 10, 2, "vl"); fertig("tuerme")
    for x, z, w, h, s in ((-38, -40, 18, 66, "weiss"), (-40, -70, 20, 84, "beige"), (38, -44, 19, 78, "orange"), (39, -78, 20, 60, "blau"), (38, -108, 19, 88, "sand"), (-29, -146, 17, 74, "gold"), (30, -146, 18, 70, "weiss"), (-50, -138, 20, 58, "orange"), (52, -136, 20, 62, "beige")): turmhaus(x, z, w, w, h, s, abs(x), 2, "v")
    mittelturm((0, 0, -140)); fertig("skyline")
    for e, z, k, b_, y in ((-1, 7.5, "goen_v", 1.3, 8.4), (1, 8, "get_v", 1.2, 9), (-1, -8.2, "bux_v", 1.3, 9.5), (1, -7.2, "goen_v", 1.5, 10), (-1, -21, "get_v", 1.4, 11.5), (1, -20, "goen_b", 1.8, 12), (1, -33.2, "get_v", 1.7, 14), (-1, -34.4, "goen_v", 2.2, 15), (1, -49.5, "bux_v", 2.2, 20), (-1, -50.5, "get_v", 2.0, 20)): neon(k, b_, (e * (X0 - .4 - b_ / 2), y, z), arm=e)
    neon("gang", 7, (X0 + .1, 6, -78), -PI / 2)
    for e, z, k, b_, y in ((-1, -42, "digga", 9, 17), (1, -41, "marke", 7, 17), (-1, -60, "goenplakat", 11, 22), (-1, -100, "goen", 13, 24), (1, -78, "digga", 9, 22), (1, -41, "euch", 9, 7), (-1, -42, "onkel", 9, 5.2), (-1, -60, "freunde", 9, 5.2)): an(e, z, lambda: schild(k, b_, (0, y, 0), t=.6, seite="#e2b24c"), X0 + .25)
    fertig("schilder"); [lichterkette(-X0, X0, 11.5, z) for z in (-20.5, -44)]
    for e, z in ((-1, -4.5), (1, -22.5), (-1, -36)): bei((e * 6.6, .16, z), lambda: beet(int(z)), PI / 2)
    for e, z in ((-1, -11.5), (-1, -15.5), (1, -28)): bei((e * 6.7, .16, z), lambda: schirm(("stoff:#e0202c", "stoff:#ffc21e")[int(z) % 2]), .4 * z)
    for e, z in ((-1, -1), (1, -18.6)): an(e, z, bank, 6.6)
    bei((6.7, .16, -6.2), bude, -.8, .9); bei((-7.2, .16, -20.4), lambda: automat(0), .9); bei((-6.5, .16, 2.2), hase_igel, .8); bei((-5.9, .16, -9.2), ortsschild, .2); bei((5.6, .16, -4.0), aufsteller, -.35); bei((6.6, .16, -11), lambda: palette(1), -.5); bei((5.2, .16, -36), ampel); bei((-5.2, .16, -40), ampel, PI)
    FM = [(-5.4, -3), (5.4, -9.5), (-5.4, -24), (5.4, -23.4)]; [bei((x, .16, z), mast) for x, z in FM]; fertig("moebel"); P2 = [vorlage("palme0", lambda: palme(6.2, .5, 1)), vorlage("palme1", lambda: palme(7.4, -.5, 2))]; LA = vorlage("laterne", laterne); BA = vorlage("baum", lambda: baum(5.0, 3)); LL = [(e * 5.3, z) for z in (-6.5, -19.6, -31, -46, -62, -84) for e in (-1, 1)]
    for i, (e, z) in enumerate([(s, z) for z in (1.5, -13, -26.5, -39, -53, -70, -88, -106) for s in (-1, 1)]): setze(f"palme{i:02d}", P2[i % 2], (e * 5.7, .16, z - (1.5 if e > 0 else 0)), i * 1.3, .86 + .1 * (i % 3))
    for i, (x, z) in enumerate(LL): setze(f"laterne{i:02d}", LA, (x, .16, z))
    fahnen([((x, 6.4, z), 0 if x > 0 else PI) for x, z in FM], 1.3); fahnen([((x + (-.05 if x < 0 else .05), 3.7, z), 0 if x > 0 else PI) for x, z in LL])
    for i, (x, z) in enumerate(((-7, -47), (7, -47), (-7, -76), (7, -74))): setze(f"baum{i}", BA, (x, .16, z), i)
    autos([(x, .01, n, z, r) for x, z, n, r in ((-3.6, -4.8, "gruen", 0), (-3.6, -11, "silber", 0), (3.6, -17.5, "gelb", PI), (-3.6, -17.4, "gelb", 0), (3.6, -24, "silber", PI), (-3.6, -25, "schwarz", 0), (3.6, -31, "rot", PI), (1.5, -48, "schwarz", PI), (-3.6, -46, "rot", 0), (3.6, -60, "gruen", PI), (-1.5, -60, "schwarz", 0), (-3.6, -72, "gelb", 0), (1.5, -76, "silber", PI), (-1.5, -88, "rot", 0))])
    knoten("laster", laster, (3.4, .01, -9.5)); knoten("bus", linienbus, (-1.55, .01, -36)); knoten("dosenballon", lambda: ballon(1), (-7.5, 38, -66), .1); kappenrand(h=46, z=-15); fertig("kappe"); raus("strasse14")

# ───────── wiese14: pierwsza klatka filmu ─────────
def weg_x(z): return 2.6 + 1.5 * sin((z - 3) * .16) - .028 * max(0, 3 - z) ** 1.35  # środek ścieżki
def halme(n, x0, x1, z0, z1, h, br, g):  # źdźbła: trójkąty, omijają ścieżkę
    F = ("blatt:#6a9c3a", "blatt:#86b54c", "blatt:#558a32", "blatt:#a3c763"); V = {f: [] for f in F}
    while n:
        x, z = g.uniform(x0, x1), g.uniform(z0, z1)
        if abs(x - weg_x(z)) < 1.0 + .12 * sin(z * 5): continue
        w = g.random() * PI; H = h * g.uniform(.5, 1.25); b = br * g.uniform(.7, 1.3); nx, nz = g.uniform(-.45, .45) * H, g.uniform(-.45, .45) * H; V[F[g.randrange(4)]] += [(x - cos(w) * b, 0, z - sin(w) * b), (x + cos(w) * b, 0, z + sin(w) * b), (x + nx, H, z + nz)]; n -= 1
    for f, P in V.items(): netz(f, P, [[i, i + 1, i + 2] for i in range(0, len(P), 3)], [(0, 0)] * len(P))
def wiese14():
    anfang("emblem marke goenplakat ort fahne turm get_v goen_v goen_b bux_v digga get goen kiosk preis euch"); g = random.Random(6); flach("rasen", -70, 70, 14, -42, 0); flach("rasen", -230, 230, 60, -230, -.06); ZZ = np.linspace(12, -41, 60); gitter("weg", [[(weg_x(z) + u * (1.0 + .12 * sin(z * 5)), .02 + .012 * (1 - u * u), z) for u in (-1, -.5, 0, .5, 1)] for z in ZZ], wu=.7, wv=17)
    for z in np.arange(11, -40, -.42): [kugel("stein:" + g.choice(("#cfc8bb", "#b5ada0", "#e2dccf")), g.uniform(.07, .14), (weg_x(z) + e * (1.08 + .12 * sin(z * 5)), .03, z + g.uniform(-.1, .1)), (1.2, .7, 1), 6, 4, .15) for e in (-1, 1)]
    fertig("boden"); halme(9000, -5.5, 6.5, -7, 6.5, .17, .012, g); halme(5000, -14, 14, -24, -6, .24, .026, g); halme(2200, -5, 7, -4, 5, .30, .011, g)
    for i in range(240):
        x, z = g.uniform(-7, 7), g.uniform(-13, 4.5)
        if abs(x - weg_x(z)) > 1.2 and math.hypot(x, z) > .7: c = g.choice(("#ffffff", "#ffd23f", "#ff5a7c", "#e0202c")); y = g.uniform(.16, .3); rohr("blatt:#4a9a32", [(x, 0, z), (x + .02, y, z)], .006, 3); [kugel("blatt:" + c, .028, (x + .02 + cos(k * 1.2566) * .034, y, z + sin(k * 1.2566) * .034), (1, .5, 1), 5, 3) for k in range(5)]; kugel("blatt:#ffb52a", .022, (x + .02, y + .01, z), n=5, k=3)
    fertig("gras"); BU = vorlage("busch_r", lambda: busch(.8, 1, "#e0202c")), vorlage("busch_w", lambda: busch(.7, 2, "#ffffff")), vorlage("busch_g", lambda: busch(.9, 3)); BA = vorlage("baum_a", lambda: baum(6.2, 3)), vorlage("baum_b", lambda: baum(5.2, 8)); PA = vorlage("palme_a", lambda: palme(6.6, .9, 1))
    for x, z, k, s in ((-3.1, -1.6, 0, .75), (-4.2, -2.8, 2, 1.1), (-2.7, -4.2, 1, .8), (-5.2, -.6, 2, .95), (4.9, -.4, 0, .7), (5.6, -2.2, 2, 1.0), (4.4, -4.6, 1, .85), (-3.6, -7.5, 2, 1.2), (-6.3, -5.5, 0, 1.2), (5.2, -8.6, 0, 1.1), (-4.6, -11, 1, 1.0), (3.6, -13, 2, 1.2), (-5.6, -14, 0, 1.3), (6.6, -16, 1, 1.3), (-3, -19, 2, 1.3), (2.4, -22, 0, 1.2)): setze(nr("busch"), BU[k], (x, -.04, z), x * 3, s)
    for x, z, k, s in ((-5.4, -5.0, 0, 1.0), (6.6, -5.6, 1, 1.05), (-9.5, -12, 1, 1.4), (9.8, -13, 0, 1.3), (-6.8, -21, 0, 1.3), (7.6, -24, 1, 1.4), (-13, -26, 1, 1.6), (13.5, -28, 0, 1.6), (-4.4, -33, 1, 1.2), (4.6, -35, 0, 1.1)): setze(nr("baum"), BA[k], (x, -.03, z), x, s)
    [setze(nr("palme"), PA, (x, 0, z), x, s) for x, z, s in ((5.0, -11.5, 1.0), (-3.9, -26, 1.2), (5.6, -31, 1.2))]; bei((-2.75, 0, -6.4), ortsschild, .25); bei((4.6, 0, -16.5), bude, -.5); bei((1.7, 0, -7.6), lambda: aufsteller("preis"), -.2); bei((-2.9, 0, -9.6), bank, .7); bei((-3.4, 0, -14), lambda: automat(2), .35); [bei((x, 0, z), mast) for x, z in ((-4.0, -17), (4.6, -11.5))]
    for x in np.arange(-34, 35, 1.7): abs(x - weg_x(-40)) > 2 and (box("stein:#efe8da", .3, 1.0, .3, (x, .5, -40), ohne="hu"), box("stein:#efe8da", 1.8, .16, .4, (x, 1.05, -40), ohne="h"))
    fertig("moebel"); fahnen([((-4.0, 6.4, -17), PI), ((4.6, 6.4, -11.5), 0)], 1.7); flach("asphalt", -60, 60, -42, -50, .01); box("platten", 130, .2, 100, (0, .1, -100), ohne="uh"); fertig("vorplatz")
    turmhaus(-14.5, -58, 13, 13, 40, "ziegel", 1, 3, "vr", dk=1); turmhaus(-28, -60, 13, 13, 56, "beige", 2, 3, "vr"); gitterhaus(-17, -82, 14, 14, 60, "vr"); turmhaus(15.5, -58, 13, 13, 62, "weiss", 3, 3, "vl"); dosenhaus(0, 6.4, (30, 0, -62), -.25, 36, 3.6); rundhaus(14, -82, 13, 14, 52); dosenhaus(2, 5.6, (-15, 0, -104), .1, 36, 3.6); turmhaus(9.5, -108, 11, 12, 58, "gold", 5, 2, "vl"); bei((-14.5, 0, -51.4), lambda: schild("goenplakat", 9, (0, 9, 0), t=.5, seite="#e2b24c")); bei((15.5, 0, -51.4), lambda: schild("marke", 6.4, (0, 10, 0), t=.5, seite="#e2b24c")); bei((-17, 0, -74.6), lambda: schild("digga", 9, (0, 22, 0), t=.5, seite="#e2b24c")); fertig("tuerme")
    for x, z, w, h, s in ((-46, -78, 16, 70, "orange"), (-30, -98, 16, 84, "weiss"), (-52, -110, 18, 60, "blau"), (31, -96, 16, 88, "beige"), (48, -84, 17, 66, "orange"), (52, -112, 18, 78, "sand")): turmhaus(x, z, w, w, h, s, abs(x), 2, "v")
    mittelturm((0, 0, -132), 74); fertig("skyline"); neon("get_v", 2.0, (-6.6, 13, -51), arm=-1); neon("goen_v", 2.2, (7.4, 13, -51), arm=1); neon("bux_v", 2.0, (-20.2, 14, -52)); bei((2.55, 0, -9.4), hase_igel, -.3); fertig("denkmal")
    knoten("dosenballon", lambda: ballon(1), (-11.5, 37, -62), .2); autos([(-7, .03, "gelb", -45, PI / 2), (8, .03, "gruen", -47.5, -PI / 2), (18, .03, "rot", -45, PI / 2)]); knoten("laster", laster, (0.5, .03, -47.8), -PI / 2); kappenrand(r=200, h=64, z=-10); fertig("kappe"); raus("wiese14")

# ───────── live14 ─────────
def live14():
    H_ = Image.new("RGB", (900, 190), RO); d = ImageDraw.Draw(H_); d.rectangle([0, 160, 900, 190], fill="#a30d19"); M = MK.copy(); M.thumbnail((150, 146)); H_.paste("#ffffff", (28, 20), M); S = schreib("MONTE", 330, 104, "k", WE); H_.paste(S, (205, 43), S); d.rounded_rectangle([590, 38, 872, 152], 26, fill=WE); d.ellipse([612, 74, 654, 116], fill="#e0101c"); S = schreib("LIVE", 186, 72, "k", "#e0101c"); H_.paste(S, (668, 59), S)
    anfang("emblem marke goenplakat ort fahne turm get_v goen_v goen_b bux_v digga diggi kiosk get goen freunde onkel preis euch", {"live": H_}); sw, sh, zs = 2.25, 4.0, -2.18; y0 = .95; xs = .45; hh = sw / (900 / 190)
    flach("platten", -26, 26, 14, -9, 0); flach("asphalt", -60, 60, 14, -90, -.04); box("stein:#c9c6bf", 52, .2, .3, (0, -.02, -9.1), ohne="u"); [flach(WM, x - 1.2, x + 1.2, -13.9, -14.1, -.025) for x in range(-30, 31, 5)]; box("platten", 60, .16, 5, (0, .0, -20), ohne="u"); fertig("boden")
    with mit((xs, 0, zs - .12)):
        G_, S_ = "metall:#d9a544", "glanz:#1b1d24"; T_ = y0 + sh + hh + .1; bw = .16; ym = (T_ + y0) / 2
        for e in (-1, 1): box(S_, bw, T_ - y0 + .3, .5, (e * (sw / 2 + bw / 2), ym, -.1), fase=.02); box(G_, .05, T_ - y0 + .1, .06, (e * (sw / 2 + .025), ym, .16)); box(G_, .05, T_ - y0 + .3, .06, (e * (sw / 2 + bw), ym, .14)); box(S_, .16, y0, .3, (e * sw * .36, y0 / 2, -.1), fase=.02); box(S_, .5, .1, .9, (e * sw * .36, .05, -.1), fase=.02); [kugel("metall:#d9dde2", .035, (e * sw * .36 + k * .17, .11, .22), n=8, k=5) for k in (-1, 1)]; [kugel("leucht:#ffe2a0", .045, (e * (sw / 2 + bw * .55), y0 + .1 + i * .31, .17), n=8, k=5) for i in range(19)]
        box(S_, sw + 2 * bw, .2, .5, (0, y0 - .1, -.1), fase=.02); box(G_, sw + .1, .05, .06, (0, y0 - .02, .16)); box(S_, sw + 2 * bw + .1, .18, .56, (0, T_ + .12, -.1), fase=.02); box(G_, sw + .3, .05, .06, (0, T_ + .02, .18)); box(S_, sw, T_ - y0, .3, (0, ym, -.18)); bild_("live", 0, y0 + sh + .06 + hh / 2, sw, hh, .13); box(G_, sw, .05, .08, (0, y0 + sh + .03, .14))
        for i in range(5): x = -sw * .42 + i * sw * .21; rohr(S_, [(x, T_ + .2, 0), (x, T_ + .42, .2), (x, T_ + .4, .5)], .02, 6); dreh(S_, [(.04, .06), (.11, -.05)], 12, (x, T_ + .38, .53), (.7, 0, 0)); kugel("leucht:#ffe6ae", .06, (x, T_ + .34, .55), n=8, k=5)
        bei((0, 0, -.36), lambda: bild_("marke", 0, ym, 2.15, 2.8, .01), PI)
    fertig("rahmen"); vorn("leer", xs, y0 + sh / 2, sw, sh, zs, (0, 0, 1, 1)); fertig("bildschirm", (xs, y0 + sh / 2, zs))
    bei((-13.5, .08, -18), lambda: geschaeft(12, 3, "putz:#f4a9b4", "onkel", balkon=True, dachsch="diggi")); bei((-1, .08, -18), lambda: geschaeft(12, 2, "putz:#ffc94d", "freunde", ("stoff:#1f62c9", L_), laden="glanz:#2f7d52")); bei((12, .08, -18), lambda: geschaeft(13, 3, "backstein", "kiosk", balkon=True, dachsch="goen")); bei((8.4, 0, -7.0), lambda: geschaeft(9, 4, "glanz:#262a36", "get", ("stoff:#17181d", "stoff:#e2b24c"), d=6, mitte=("marke", 2.6, 9.4), **SG), -1.15)
    fertig("haeuser"); turmhaus(-10, -36, 15, 14, 44, "beige", 1, 3, "vr", dk=1); gitterhaus(-27, -34, 16, 14, 52, "vr"); dosenhaus(0, 6.6, (4.5, 0, -36), .1, 40, 3.6); turmhaus(18, -38, 13, 14, 50, "weiss", 2, 3, "vl", dk=2); rundhaus(32, -34, 15, 14, 48); turmhaus(27, -56, 18, 14, 74, "orange", 3, 2, "v"); turmhaus(-24, -58, 18, 14, 78, "sand", 4, 2, "v"); mittelturm((-7, 0, -60), 62); fertig("tuerme")
    for x, y, z, k, b in ((3.75, 5.2, -4.4, "goen_v", 1.0), (4.95, 6.0, -4.0, "get_v", 1.0), (3.4, 9.0, -9.2, "bux_v", 1.3), (-3.0, 9.4, -17.0, "goen_v", 1.7), (-6.9, 8.6, -17.0, "get_v", 1.4), (5.3, 8.6, -17.0, "bux_v", 1.5)): neon(k, b, (x, y, z)); z > -10 and box("glanz:#1b1d24", .12, y + 2, .12, (x + b / 2 + .1, (y + 2) / 2, z - .1))
    [bei((x, 0, z), lambda: beet(int(x))) for x, z in ((-3.4, -4.6), (-3.4, -6.4), (3.6, -7.2))]; bei((-5.6, 0, -5.4), lambda: schirm("stoff:#e0202c"), .4); bei((-7.9, 0, -4.4), lambda: schirm("stoff:#ffc21e"), .1); bei((-2.3, 0, -3.4), lambda: laterne(4.4)); bei((4.6, 0, -8.6), lambda: laterne(4.4)); bei((-6.2, 0, -8.2), lambda: palme(6.6, .8, 1)); bei((3.2, 0, -11), lambda: palme(7.4, -.8, 2)); bei((-8.8, 0, -7.2), mast)
    bei((2.75, 0, -3.1), lambda: automat(0), -.35); bei((-4.7, 0, -7.6), bude, .45); bei((-2.55, 0, -5.6), ortsschild, .2); bei((-1.2, 0, -7.4), hase_igel, .3); bei((-1.75, 0, -2.6), aufsteller, .3); [lichterkette(-14, 14, 9.6, z) for z in (-8, -15.5)]; fertig("moebel"); fahnen([((-2.35, 3.5, -3.4), PI), ((4.65, 3.5, -8.6), 0), ((-8.8, 6.4, -7.2), 0)])
    autos([(-11, -.03, "gruen", -12, PI / 2), (9.5, -.03, "gelb", -15.6, -PI / 2)]); knoten("laster", laster, (-2.0, -.03, -12.2), PI / 2); knoten("dosenballon", lambda: ballon(2), (-12, 21, -30), .3); raus("live14")

# ───────── dosen14 ─────────
FARB = [("#c01f2a", "#8e1220"), ("#e0a516", "#b8720a"), ("#2f9fd6", "#17629f"), ("#6a3ab2", "#3c1c74"), ("#a01828", "#2a1216"), ("#5b2a78", "#1d1526")]
def sorte(k):
    a, b = FARB[k]; x = 11 * k; W, HB = 9.4, 5.7; lack = f"lack:{a}"; dk = f"glanz:{b}"; G_ = "metall:#e2b24c"; w = "lack:#ffffff"; cr = "putz:#fff6e6"
    with mit((x, 0, -5)):
        with mit((0, .16, 0)):
            vorn(cr, 0, (3.5 + HB) / 2, W, HB - 3.5, 0); box(cr, W, HB, 7, (0, HB / 2, -3.51), ohne="vuo"); flach("beton", -W / 2, W / 2, 0, -7, HB); box(dk, W + .5, .34, 7.6, (0, HB + .1, -3.5)); box(G_, W + .8, .16, 7.9, (0, HB + .36, -3.5)); [box(G_, .18, .22, .26, (-W / 2 + .2 + i * (W - .4) / 16, HB - .2, .14), ohne="h") for i in range(17)]
            vorn(f"regal{k}", 0, 1.9, W - .6, 3.2, -.8, (0, 0, 3, 2)); flach("putz:#fff0cf", -W / 2, W / 2, 0, -.8, 3.5); flach("holz", -W / 2, W / 2, 0, -.8, .06)
            for u in (-3.35, -1.15, 1.15, 3.35): box(w, .2, 3.6, .24, (u, 1.8, 0), ohne="hou"); box(G_, .28, .12, .3, (u, 3.2, 0)); box(G_, .28, .16, .3, (u, .08, 0))
            for u in (-2.25, 2.25): box(dk, 2.0, .45, .2, (u, .22, -.02), ohne="h"); box(w, 2.0, .08, .14, (u, 2.75, 0), ohne="h"); [dose(k, .13, (u - .6 + i * .4, .45, -.35), 0, 12) for i in range(4)]
            [box(w, .08, 2.75, .1, (u, 1.38, -.02), ohne="hou") for u in (-.85, 0, .85)]; box(w, 2.0, .1, .1, (0, 2.75, -.02)); [box(G_, .06, .8, .08, (e * .14, 1.3, .06)) for e in (-1, 1)]; box("stein:#e8e2d6", 2.6, .12, .9, (0, .06, .45), ohne="u"); flach(lack, -.9, .9, 2.2, .9, .012); markise(6.4, 3.6, f"stoff:{a}", L_, 1.3, 13, z=.15)
            for e in (-1, 1): dose(k, .74, (e * 4.12, 0, .3), -e * .2, 28)
            box(dk, 6.9, 1.42, .2, (0, 4.72, .2)); box(G_, 6.7, 1.28, .1, (0, 4.72, .3)); [kugel("leucht:#ffe2a0", .07, (-3.2 + i * .4, 4.72 + g * .585, .36), n=6, k=4) for i in range(17) for g in (-1, 1)]
            zyl(G_, 2.5, .4, (0, HB + .6, -3.0), n=32); dosenhaus(k, 2.15, (0, HB + .8, -3.0), 0, 36, 2.5); [dosenhaus(k, 1.35, (e * 3.4, HB + .44, -2.2), -e * .25, 24, 2.3) for e in (-1, 1)]; [dose(k, 1.5, (-3.9 + i * 2.6, j * 7.6, -10.5), .3 * i, 20) for i in range(4) for j in range(1 + (i * 7 + k * 3) % 2 + (i in (0, 3)))]
            schild("goen", 3.0, (0, HB + 1.05, .1), t=.16, seite="#f6f4ec"); [rohr("glanz:#1b1d24", [(e * 1.1, HB + .4, .0), (e * 1.1, HB + .8, .0)], .04, 5) for e in (-1, 1)]; schild(("eiskalt", "gsteht", "zero")[k % 3], 3.1, (0, 2.62, 1.53), t=.04, seite="#ffffff", h=.4)
        bei((-3.0, .16, 1.55), lambda: (kuebel(lack, .8), bei((0, .5, 0), lambda: busch(.4, k)))); bei((3.25, .16, 1.15), lambda: automat(k), -.25); bei((-4.5, .16, 2.3), lambda: schirm(f"stoff:{a}"), k); bei((-1.75, .16, 1.9), aufsteller, .35); bei((4.6, .16, 2.0), lambda: palette(k), -.5)
    o = fertig(f"sorte{k}", (x, .16, -5)); bild_(f"s{k}", x, 4.88, 6.4, 1.07, -4.64); fertig(f"schild{k}", (x, 4.88, -4.64), o); neon(("get_v", "bux_v")[k % 2], (.62, .8)[k % 2], (x + 5.05, 6.8, -4.6))
def dosen14():
    anfang("goen goen_v get_v bux_v eiskalt gsteht zero preis fahne euch goenplakat ort", {f"s{k}": tafel(gonrgy.SORTEN[s][2], 900, 150, FARB[k][0], "#f6f4ec", "a", rahmen="#f6f4ec", bg2=FARB[k][1]) for k, s in enumerate(SMAK)}, fein=True)
    flach("asphalt", -30, 85, 14, -1.6, 0); box("platten", 115, .16, 30, (27.5, .08, -16.6), ohne="u"); box("stein:#c9c6bf", 115, .2, .28, (27.5, .1, -1.6), ohne="u"); [flach(WM, x - 1.3, x + 1.3, 3.28, 3.12, .012) for x in range(-28, 84, 5)]; [flach(WM, -30, 85, z + .06, z - .06, .012) for z in (-1.1, 7.5)]; fertig("boden")
    for k in range(6): sorte(k)
    for i, (x, h, s) in enumerate(((-22, 46, "beige"), (-6, 38, "weiss"), (24, 44, "orange"), (52, 40, "beige"), (78, 46, "weiss"))): turmhaus(x, -36, 14, 12, h, s, i, 2, "v", dk=i)
    rundhaus(9, -38, 14, 13, 50); gitterhaus(38, -38, 15, 13, 52, "v"); rundhaus(65, -38, 14, 13, 44, "glas_blau", "glanz:#dfe9f0"); [turmhaus(-13 + 81 * i, -13, 11, 12, 24, "ziegel", i, 2, "vlr") for i in range(2)]; fertig("tuerme"); LA = vorlage("lat", lambda: laterne(4.4)); PA = vorlage("pal", lambda: palme(5.2, .6, 1)); [(setze(f"laterne{i}", LA, (-5.5 + 11 * i, .16, -2.1)), setze(f"palme{i}", PA, (-5.5 + 11 * i, .16, -3.6), i * 1.4, .55)) for i in range(7)]; fahnen([((-5.45 + 11 * i, 3.5, -2.1), 0) for i in range(7)])
    knoten("ortsschild", ortsschild, (-3.6, .16, -2.3), .3); knoten("laster", laster, (16.5, .01, .1), PI / 2); knoten("dosenballon", lambda: ballon(4), (20, 23, -22), .2); raus("dosen14")
def dosen14_oben():
    F6 = [f[0] for f in FARB]; NM = [gonrgy.SORTEN[s][2] for s in SMAK] + ["GÖNRGY", "KAPPEN", "DIGGI'S KIOSK", "ONKEL MONTE", "GET ON MY LVL", "YALLAH!", "BUXTEHUDE", "DIGGA!", "ZOCKER", "1,49 € FREUNDE", "GÖNNT EUCH!", "SO FREUNDE…"]; FB = F6 + ["#c01f2a", "#f6f2e8", "#c4121f", "#17181d", "#0e0f13", "#1f8f3f", "#ffcc00", "#ffc21e", "#5a2f9e", "#ffd21c", "#e0202c", "#1f62c9"]
    anfang("goen fahne preis euch goenplakat", {f"n{i}": tafel(n, 330, 92, FB[i], "#17181d" if FB[i] in ("#f6f2e8", "#ffcc00", "#ffd21c", "#ffc21e") else "#ffffff", "r" if i in (6, 16) else "k" if len(n) < 13 else "a", rahmen=("#ffffff", "#ffd24a")[i % 2]) for i, n in enumerate(NM)}); flach("rasen", -60, 60, 20, -120, -.04); flach("pflaster", -13.6, 13.6, 16, -9, 0)
    B, N, J, TI, HS = 5.3, 5, 10, 4.4, 3.15; flach("asphalt", -9, 9, -53, -110, J * HS + .05); w = "lack:#ffffff"
    for j in range(J):
        z, y = -9 - j * TI, j * HS; box("putz:#d9a866", B * N + 1, HS, TI, (0, y + HS / 2, z - TI / 2), ohne="uh"); flach("rasen" if j % 3 == 2 else "stein:#5d6a5a", -B * N / 2 - .5, B * N / 2 + .5, z, z - TI, y + HS + .01); box("metall:#d9a544", B * N + 1.2, .12, .3, (0, y + HS - .05, z + .1))
        for i in range(N):
            k = (i * 7 + j * 5) % 18; s = k if k < 6 else (i + j) % 6
            with mit((-B * N / 2 + (i + .5) * B, y, z)):
                vorn(f"regal{s}", 0, 1.2, 4.6, 2.2, .02, (0, 0, 2, 1)); [box(w, .14, 2.4, .2, (u, 1.2, .06), ohne="hou") for u in (-2.35, -.8, .8, 2.35)]; box(w, 4.8, .14, .2, (0, 2.36, .06), ohne="h"); box(f"lack:{F6[s]}", 4.6, .4, .12, (0, .2, .08), ohne="h"); markise(4.7, 2.62, f"stoff:{F6[s]}", f"stoff:{FARB[s][1]}", .95, 9, z=.08); schild(f"n{k}", 4.3, (0, HS + .72, .12), t=.24, seite="#1c1d22"); [dose(s, .24, (e * 2.25, HS, -.3), 0, 12) for e in (-1, 1)]
                if j % 2 == i % 2: [(zyl(w, .3, .05, (u, HS + .6, -2.3), n=10), zyl("metall:#5c6470", .04, .6, (u, HS + .3, -2.3), n=6), dose_mini(s, .06, (u, HS + .62, -2.3)), box(f"lack:{F6[s]}", .3, .4, .3, (u + .55, HS + .2, -2.3), ohne="u")) for u in (-1.2, .8)]
                else: box(f"stoff:{F6[(s + 2) % 6]}", 1.7, .06, 1.7, (0, HS + 1.35, -2.5), (0, .4, 0)); zyl("metall:#e8e4da", .03, 1.3, (0, HS + .65, -2.5), n=6)
    fertig("ladenwand"); X = B * N / 2
    for e in (-1, 1): [turmhaus(e * (X + 11 + 3 * (j % 2)), -24 - j * 17, 10, 11, 18 + 14 * j, ("orange", "beige", "sand", "weiss")[j], j, 2, "v" + ("l" if e > 0 else "r"), dk=j) for j in range(4)]; [dosenhaus((i * 2 + (e > 0)) % 6, 2.0 + .5 * i, (e * (X + 3.6 + .5 * i), 0, -12 - i * 13), -e * .3, 32, 2.4) for i in range(3)]
    with mit((0, J * HS, 0)): turmhaus(-15, -70, 15, 12, 26, "beige", 1, 2, "v"); turmhaus(15, -70, 15, 12, 30, "ziegel", 2, 2, "v"); dosenhaus(0, 3.4, (0, 0, -66), 0, 36, 3)
    fertig("tuerme"); [bei((-13 + i * 2.4, 0, -5.5 + 3.4 * (i % 3) - (0 if i % 2 else 1.5)), lambda: schirm(f"stoff:{F6[i % 6]}"), i) for i in range(12) if abs(-13 + i * 2.4) > 1.6]; [bei((x, 0, z), lambda: palme(5.5, .6, int(x) % 3), x) for x, z in ((-15.5, -7), (15.5, -7), (-15, 1), (15, 1))]; [bei((x, 0, -7.5), mast) for x in (-7.8, 7.8)]; fertig("moebel"); fahnen([((x, 6.4, -7.5), 0) for x in (-7.8, 7.8)], 1.6); knoten("laster", laster, (9.5, 0, 3.0), -.8); raus("dosen14_oben")

# ───────── statue14: złota czapka na puszce, wyrasta z ziemi (wzór 11) ─────────
def statue14():
    Z = Image.new("RGB", (360, 300), "#15161b"); ImageDraw.Draw(Z).rectangle([6, 6, 353, 293], outline="#e8b53c", width=9); M = MK.copy(); M.thumbnail((230, 240)); Z.paste("#f2c14a", ((360 - M.width) // 2, (300 - M.height) // 2), M); anfang("goen", {"znak": Z}); G_, G2 = "metall:#e8b53c", "metall:#c9922a"; TEX["schild0"] = TEX["schild0"][:2] + (.3, .5, .15)
    zyl("stein:#efe8da", 2.6, .24, (0, .12, 0), n=48); zyl("stein:#d8cfbd", 2.3, .24, (0, .36, 0), n=48); dreh("glanz:#8e1220", [(1.9, .48), (1.75, .7), (1.75, 1.25), (1.95, 1.45), (0, 1.45)], 48); [dreh(G_, [(r_, y - .05), (r_ + .07, y), (r_, y + .05)], 48) for r_, y in ((1.78, .72), (1.92, 1.42), (2.3, .47))]; [bei((0, 1.0, 0), lambda: schild("goen", 1.5, (0, 0, 1.76), t=.06, seite="#e2b24c"), a) for a in (0, PI)]; fertig("sockel")
    zyl(G2, 1.72, .3, (0, 1.6, 0), n=48); [dose(k, .2, (1.5 * sin(a), 1.45, 1.5 * cos(a)), 0, 14, gold=True) for k, a in enumerate(np.arange(.9, 5.5, .55))]; bei((0, 1.95, 0), lambda: bei((0, 0, 0), lambda: kappe_klein((0, 0, -.35), 12.5, G_, G2, G2, True), (-.13, 0, 0)), .62); fertig("statue")
    flach("platten", -14, 14, 16, -18, 0); fertig("plac")
    atlas({k: SCHILDER[k]() for k in ("get", "diggi", "yallah", "goen", "digga", "marke")}, "laden")
    for x, z, ry, st, wand, sch, mk, mt, ds in ((0, -6.6, 0, 2, "putz:#ffd9a0", "get", ("stoff:#e0202c", "stoff:#fff6ea"), "goen", "digga"), (-5.6, -6.2, .2, 3, "putz:#f4a9b4", "diggi", ("stoff:#0f5f9c", "stoff:#fff6ea"), "marke", None), (5.6, -6.2, -.2, 2, "putz:#cfe8c8", "yallah", ("stoff:#17181d", "stoff:#e2b24c"), "goen", None)):
        with mit((x, 0, z), ry): geschaeft(6.2 if x == 0 else 5.2, st, wand, sch, mk, d=5, balkon=st > 2, mitte=(mt, min(3.6 if x == 0 else 2.6, 1.7 * SCH[mt][2]), 7.45), dachsch=ds)
    fertig("laeden"); raus("statue14")

# ───────── bart14 ─────────
def altbau(w, st, wand, dach, seed, laden=None, d=6, h0=3.4, hs=2.6, schief=.0, holz="holz"):
    g = random.Random(seed); H = h0 + st * hs; vor = .28
    with mit((0, 0, 0), (0, 0, schief)):
        for j in range(st):
            z = vor * (j + 1); y = h0 + j * hs; W = w + vor * (j + 1) * .7; nx = max(2, round(W / 1.9)); X = [-W / 2 + (i + .5) * W / nx for i in range(nx)]; box(wand, W, hs, d + z, (0, y + hs / 2, (z - d) / 2), ohne="ouh")
            with mit((0, 0, z)):
                for yy, t in ((y + .1, .26), (y + hs - .1, .2)): box(holz, W + .12, t, .16, (0, yy, .05), (0, 0, g.uniform(-.008, .008)))
                for i in range(nx + 1): box(holz, .2, hs, .14, (-W / 2 + .1 + i * (W - .2) / nx, y + hs / 2, .05), (0, 0, g.uniform(-.02, .02)), ohne="h")
                for i, x in enumerate(X):
                    if i % 2 == (j + seed) % 2 or nx == 2: fenster(x, y + .75, .85, 1.2, einf="holz", t=-.04); [box("glanz:" + ("#2f7d52", "#b3352a", "#2f5f9a")[seed % 3], .42, 1.24, .06, (x + e * .72, y + 1.35, .12), (0, -e * .3, 0)) for e in (-1, 1)]; box("holz", 1.1, .2, .24, (x, y + .56, .22)); [kugel(("blatt:#4fae3f", "blatt:#ff5a7c", "blatt:#ffcf3f", "blatt:#77cc52")[(k + i) % 4], .12, (x - .48 + k * .16, y + .74, .24), n=7, k=5) for k in range(7)]
                    else: L = math.hypot(W / nx, hs) * .92; [box(holz, .16, L, .1, (x, y + hs / 2, .04 + .01 * e), (0, 0, e * math.atan2(W / nx, hs)), ohne="h") for e in (-1, 1)]
                [box(holz, .16, .22, vor + .2, (-W / 2 + .3 + i * (W - .6) / 6, y - .08, -vor / 2)) for i in range(7)]
        z = vor * st; W = w + vor * st * .7; gh = W * .55; gz = z + .02; netz(wand, [(-W / 2, H, gz), (W / 2, H, gz), (0, H + gh, gz)], [[0, 1, 2]], [(0, 0)] * 3); al = math.atan2(gh, W / 2); L = math.hypot(gh, W / 2) + .55; D_ = d + z + .9
        for e in (-1, 1):
            with mit((0, H + gh + .16, z + .45 - D_ / 2), (0, 0, -e * al)): q(dach, [(0, 0, D_ / 2), (e * L, 0, D_ / 2), (e * L, 0, -D_ / 2), (0, 0, -D_ / 2)], [(D_ / 2, L / 2), (D_ / 2, 0), (0, 0), (0, L / 2)]); box(holz, L, .24, .1, (e * L / 2, -.14, D_ / 2 - .05)); box(holz, L, .06, D_, (e * L / 2, -.06, 0)); [box(dach, .04, .1, .22, (e * L, .0, -D_ / 2 + .13 + i * D_ / 24)) for i in range(24)]
        [zyl(dach, .13, D_ / 14 * 1.05, (0, H + gh + .18, z + .45 - (i + .5) * D_ / 14), (PI / 2, 0, 0), 9, .115) for i in range(14)]; [box(holz, .16, L * .72, .1, (e * W * .2, H + gh * .36, gz + .03), (0, 0, e * .62)) for e in (-1, 1)]; box(holz, .18, gh, .12, (0, H + gh / 2, gz + .03)); box(holz, W, .2, .14, (0, H + .05, gz + .03)); bei((0, 0, gz + .06), lambda: fenster(0, H + .5, .6, .8, einf="holz", t=-.03))
        box("backstein", .7, 1.8, .7, (W * .26, H + gh * .95, -d * .4)); box("stein:#cdbfae", .9, .16, .9, (W * .26, H + gh * .95 + .95, -d * .4)); zyl("glanz:#b8553a", .14, .4, (W * .26, H + gh * .95 + 1.2, -d * .4), n=10); box("stein:#c9b8a4", w, h0, d, (0, h0 / 2, -d / 2), ohne="vou")
        if laden:
            fr = laden; vorn("regal", 0, h0 / 2 + .15, w - .4, h0 - .9, -.7, (0, 0, round(w / 3), 1)); flach("holz", -w / 2, w / 2, 0, -.7, .1); flach("putz:#fff0cf", -w / 2, w / 2, 0, -.7, h0 - .3); n = 5; b = w / n; box(fr, w + .1, .55, .4, (0, h0 - .15, .06)); box("metall:#d9a544", w + .2, .07, .5, (0, h0 + .13, .08))
            for i in range(n + 1): x = -w / 2 + i * b; box(fr, .26, h0, .32, (x, h0 / 2, .0), fase=.02); box("metall:#d9a544", .32, .08, .38, (x, h0 - .62, 0)); 0 < i < n and (box("glanz:#1b1d24", .05, .05, .3, (x, 2.5, .28)), kugel("leucht:#ffd98a", .12, (x, 2.4, .42), n=10, k=6))
            for i in range(n):
                x = -w / 2 + (i + .5) * b
                if i == 2: [box(fr, .1, 2.4, .12, (x + k, 1.2, 0)) for k in (-b / 2 + .2, 0, b / 2 - .2)]; box("stein:#cdbfae", b + .3, .16, .7, (x, .08, .4)); [box("metall:#d9a544", .05, .5, .08, (x + e * .1, 1.15, .1)) for e in (-1, 1)]
                else: box(fr, b, .7, .26, (x, .35, .02)); box("holz", b - .5, .4, .06, (x, .36, .17)); box(fr, .06, h0 - 1.2, .08, (x, 1.8, 0)); box(fr, b, .07, .08, (x, 2.3, 0)); [kappe_klein((x + e * .4, .75, -.4), 1.1) if (i + e) % 3 else dose(i % 3, .1, (x + e * .4, .72, -.4), 0, 10) for e in (-1, 1)]
        else: vorn(wand, 0, h0 / 2, w, h0, 0); box("stein:#b7a592", w + .1, .7, .12, (0, .35, .03)); box(holz, w + .1, .24, .16, (0, h0 - .1, .05)); [box(holz, .22, h0, .16, (e * (w / 2 - .1), h0 / 2, .05)) for e in (-1, 1)]; [fenster(x, 1.15, 1.0, 1.35, einf="holz", t=-.04) for x in (-w * .3, w * .3)]; box("holz", 1.05, 2.2, .14, (0, 1.1, .04)); box("glanz:#5a2c1a", .85, 2.0, .06, (0, 1.05, .12)); kugel("metall:#e2b24c", .05, (.3, 1.05, .18), n=8, k=5); box("stein:#cdbfae", 1.4, .16, .6, (0, .08, .35))
def grosshaar(x, z, h, r, seed, neig=0, wurzel=True):
    g = random.Random(seed); a, b, c = g.random() * 6.28, g.uniform(.5, 1.6) + neig, g.random() * 6; P = [(x + cos(a) * b * (s ** 1.8) * 1.6 + .12 * sin(s * 7 + c), h * s - .1, z + sin(a) * b * (s ** 1.8) * .8 + .1 * cos(s * 6 + c)) for s in np.linspace(0, 1, 11)]; rohr("haar", P, [r * (1.12 if i == 0 else 1) * (1 - .82 * (i / 10) ** 2.2) for i in range(11)], 9, 1, 1.5); wurzel and dreh("haut", [(r * 3.0, -.06), (r * 2.3, .05), (r * 1.7, .2), (r * 1.25, .26), (r * .98, .16)], 14, (x, 0, z))
def karton(w, h, d, p, ry=0, k=None, offen=False):
    with mit(p, ry):
        box("pappe", w, h, d, (0, h / 2, 0), ohne="o" if offen else ""); box("glanz:#d9b27c", .08, h * .3, .006, (0, h * .85, d / 2 + .002)); box("glanz:#d9b27c", .08, .006, d, (0, h + .003, 0)) if not offen else [box("pappe", w, .012, d * .5, (0, h + .03, e * d * .7), (e * .5, 0, 0)) for e in (-1, 1)]
        if k: a = SCH[k][2]; b = min(w * .72, h * .4 * a); bild_(k, 0, h * .22 + b / a / 2, b, b / a, d / 2 + .004)
def sofa():
    f = "stoff:#c81e2a"; box(f, 1.9, .3, .85, (0, .32, 0), fase=.05); [box("stoff:#d92c36", .82, .2, .7, (e * .42, .54, .05), fase=.06) for e in (-1, 1)]; box(f, 1.9, .7, .24, (0, .75, -.36), fase=.08); [box(f, .24, .5, .85, (e * .95, .58, 0), fase=.08) for e in (-1, 1)]; [zyl("holz", .03, .17, (e * .85, .09, g * .33), n=8) for e in (-1, 1) for g in (-1, 1)]
def bart14():
    g = lambda t: tafel(t, 230, 70, "#c08a52", "#4a2c14", "k", rahmen=None); B = Image.new("RGB", (480, 680), "#fffdf6"); d = ImageDraw.Draw(B); d.rectangle([0, 0, 479, 679], outline="#d8d2c2", width=4)
    def z_(t, x, y, h, c="#17181d", w=400): a = schrift("k", 220).getbbox(t); S = schreib(t, min(w, h * (a[2] - a[0]) / (a[3] - a[1])), h, "k", c); B.paste(S, (x, y), S)
    M = MK.copy(); M.thumbnail((62, 62)); B.paste(RO, (40, 28), M); z_("WOHNUNGSAMT BART", 116, 46, 22, w=320); d.rectangle([40, 104, 440, 107], fill=RO); z_("Räumungsbescheid", 40, 134, 40, RO); z_("Betreff: Rasur der Wohngegend", 40, 196, 20)
    [d.rectangle([40, 240 + i * 20, 440 - (i * 37) % 130, 246 + i * 20], fill="#a9a698") for i in range(7)]; d.rectangle([40, 392, 440, 460], fill="#f6e7c4"); z_("BARTSTRASSE 14, LINKS", 54, 414, 24, w=370); [d.rectangle([40, 484 + i * 20, 400 - (i * 53) % 120, 490 + i * 20], fill="#a9a698") for i in range(3)]; d.line([(50, 610), (80, 580), (100, 615), (130, 585), (170, 606), (220, 592)], fill="#1f3fa8", width=5); d.ellipse([310, 540, 430, 660], outline=RO, width=7); d.ellipse([326, 556, 414, 644], outline=RO, width=3); S = schreib("AMT", 60, 30, "k", RO); B.paste(S, (340, 585), S)
    anfang("ort get goen goen_v fahne frueher baecker onkel preis", {"kueche": g("KÜCHE"), "schuhe": g("SCHUHE"), "hood_k": g("HOODIES"), "kap_k": g("KAPPEN"), "quark": g("MAGERQUARK"), "goen_k": g("GÖNRGY"), "brief": B, "stoppel": tafel("Zum Stoppel", 900, 250, "#22242c", "#d3131f", "f", rahmen="#d9a544", rand="#ffffff", dick=1, luft=.05), "oel": tafel(["BARTÖL", "2,50"], 200, 120, "#2a2018", "#f6cf6a"), "kamm": tafel(["KAMM", "4,00"], 200, 120, "#2a2018", "#f6cf6a"), "bart": tafel("Bartstraße", 420, 90, "#1f4fb0", "#ffffff", "k", rahmen="#ffffff")})
    flach("pflaster", -16, 16, 12, -26, 0); flach("haut", -60, 60, 40, -80, -.05); fertig("boden")
    with mit((.3, 0, -5.6)): altbau(6.0, 2, "putz:#f6e6c8", "dach_rot", 1, "glanz:#2a2d38"); schild("stoppel", 5.6, (0, 4.05, 1.0), t=.24, seite="#d9a544"); [schild(k, .85, (x, 2.72, .24), t=.05, seite="#d9a544") for k, x in (("oel", -2.0), ("kamm", -.8), ("oel", .8), ("kamm", 2.0))]
    for x, z, ry, a, k in ((-6.9, -1.6, 1.15, (6.4, 2, "putz:#f2b8a0", "dach_braun", 2), "frueher"), (7.2, -1.8, -1.15, (6.4, 2, "putz:#cfe0c4", "dach_blau", 3), "onkel"), (-9.8, -10, .7, (6.5, 3, "putz:#fff3dc", "dach_rot", 4), "baecker"), (9.9, -10.5, -.7, (6.5, 3, "putz:#f7d48a", "dach_braun", 5), "get"), (-5.2, -17, .25, (6, 3, "putz:#d9e4ee", "dach_blau", 6), None), (5.6, -17.5, -.2, (6, 3, "putz:#f2c8b0", "dach_rot", 7), None)):
        with mit((x, 0, z), ry): altbau(*a, laden="glanz:#3a2a22" if k in ("frueher", "baecker") else None, schief=(-1) ** a[4] * .012); k and schild(k, min(4.6, .75 * SCH[k][2]), (0, 3.45, .5), t=.12, seite="#d9a544")
    fertig("haeuser")
    for i, (x, z, h, r) in enumerate(((-3.0, -4.3, 12, .2), (3.15, -4.4, 12.5, .21), (-2.2, -13, 25, .5), (2.6, -13, 26, .5), (.4, -14, 28, .55), (-3.45, -4.9, 11, .27), (-4.1, -6.2, 13, .36), (-5.2, -5.2, 14, .32), (3.95, -4.9, 11, .28), (4.7, -6.2, 14, .36), (5.7, -5.0, 13, .33), (-4.4, 1.6, 9, .24), (4.7, 1.7, 9.5, .25), (-7.6, -6.8, 15, .4), (8.2, -6.6, 15, .4), (0, -13.5, 17, .42), (-2.3, -14.6, 16, .4), (2.4, -14.4, 18, .44))): grosshaar(x, z, h, r, i)
    k = 0; g2 = random.Random(8)
    while k < 95:
        x, z = g2.uniform(-24, 24), g2.uniform(-44, -13)
        if abs(x) >= 9 or z <= -22: grosshaar(x, z, g2.uniform(14, 21), g2.uniform(.32, .5), 50 + k, .6, False); k += 1
    fertig("barthaare")
    for w, h, t, p, ry, k in ((.8, .6, .6, (-2.35, 0, -.7), .25, "kueche"), (.7, .5, .55, (-2.3, .6, -.75), .05, "goen_k"), (.6, .42, .5, (-2.4, 1.1, -.7), .4, "quark"), (.75, .6, .6, (-2.7, 0, .35), .5, "hood_k"), (.62, .45, .5, (-1.7, 0, -1.6), -.2, "kap_k"), (.85, .65, .6, (2.55, 0, -1.6), -.3, "goen_k"), (.65, .5, .5, (2.5, .65, -1.6), -.1, "kueche"), (.7, .5, .55, (3.2, 0, -.7), -.6, "kap_k"), (.6, .45, .5, (1.7, 0, -2.6), .3, "schuhe")): karton(w, h, t, p, ry, k)
    karton(.75, .5, .6, (-1.9, 0, .55), .7, "kap_k", True); kappe_klein((-1.95, .42, .55), 1.1); kappe_klein((-1.7, .4, .65), 1.05); dose(0, .1, (2.4, 1.15, -1.55), 0, 14); dose(2, .1, (2.65, 1.15, -1.6), .3, 14); bei((-3.2, 0, -2.4), sofa, .75); bei((3.6, 0, -2.4), lambda: palette(0, 2), -.6); bei((-1.9, 0, -3.4), ortsschild, .15, .85)
    with mit((2.2, 0, -.45), -.5): zyl("holz", .02, 1.5, (0, .75, -.08), n=8); box("holz", .7, .95, .05, (0, 1.2, -.05)); [zyl("holz", .025, 1.3, (e * .28, .62, .02), (.12, 0, e * .06), 8) for e in (-1, 1)]
    with mit((3.3, 0, -3.5)): zyl("glanz:#1b1d24", .16, .04, (0, .02, 0)); zyl("glanz:#1b1d24", .02, 1.5, (0, .76, 0), n=8); dreh("stoff:#ffe2a0", [(.26, 1.35), (.16, 1.7)], 16)
    bei((-3.9, 0, -.4), lambda: (dreh("glanz:#c8643e", [(.16, 0), (.24, .4), (.26, .42), (.2, .4), (0, .36)], 14), bei((0, .35, 0), lambda: busch(.4, 2)))); bei((3.55, 0, -3.3), lambda: laterne(3.2)); bei((-2.95, 0, -4.4), lambda: (zyl("glanz:#1b1d24", .05, 3, (0, 1.5, 0), n=8), schild("bart", 1.3, (0, 2.85, .08), t=.05, seite="#ffffff")))
    fertig("umzug"); fahnen([((3.6, 2.6, -3.3), 0)]); knoten("brief", lambda: (box("glanz:#fffdf6", .52, .74, .008, ohne="v"), bild_("brief", 0, 0, .52, .74, .004), [kugel("lack:#c4121f", .016, (e * .22, .33, .008), n=8, k=5) for e in (-1, 1)]), (2.2, 1.24, -.45), -.5); schaum(); raus("bart14")
def schaum():  # fala piany do golenia: punkt 0 z tyłu przy ziemi, więc skala z/y = zalewanie w stronę kamery
    import bmesh; g = random.Random(2); bm = bmesh.new()
    for i in range(230): x = g.uniform(-4.4, 4.4); t = g.random(); r = g.uniform(.24, .5) * (1 - .35 * t); y = (1.05 - .8 * t ** 1.5) * g.uniform(.3, 1) * (.75 + .25 * cos(x * 1.3 + 1)); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r, matrix=mathutils.Matrix.Translation((x, -t * (2.1 + .5 * sin(x * 1.7)), max(y - r * .3, r * .3))))
    me = bpy.data.meshes.new("s0"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("schaum", me); bpy.context.scene.collection.objects.link(o)
    for t, k in (("REMESH", dict(mode="VOXEL", voxel_size=.055)), ("SMOOTH", dict(factor=.6, iterations=5)), ("DECIMATE", dict(ratio=.34))):
        md = o.modifiers.new(t, t); [setattr(md, a, b) for a, b in k.items()]
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = m2; m2.name = "schaum"; m2.materials.clear(); m2.materials.append(stoffm("schaumweiss")); l = m2.uv_layers[0] if len(m2.uv_layers) else m2.uv_layers.new(name="UV"); vi = np.empty(len(m2.loops), int); m2.loops.foreach_get("vertex_index", vi); co = np.empty(len(m2.vertices) * 3); m2.vertices.foreach_get("co", co); co = co.reshape(-1, 3); l.data.foreach_set("uv", (co[vi][:, [0, 1]] + co[vi][:, [2, 2]]).ravel()); m2.polygons.foreach_set("use_smooth", [True] * len(m2.polygons)); m2.polygons.foreach_set("material_index", [0] * len(m2.polygons)); o.location = (0, 4.6, 0)

# ───────── absturz14 ─────────
def splitter(k, w, h, seed, tief=.35):  # kawał fasady: poszarpany obrys, okna z ramami, przełom z betonu, pręty
    g = random.Random(seed); n = 13; P = []
    for i in range(n): a = 2 * PI * i / n; r = g.uniform(.72, 1.05); c, s = cos(a), sin(a); f = 1 / max(abs(c), abs(s)); P.append((c * f * r * w / 2, s * f * r * h / 2))
    gl, wand, band, bx, by, pw, sh = STIL[k]; netz(wand, [(x, y, tief / 2) for x, y in P], [list(range(n))], [(x / 1.9, y / 1.9) for x, y in P]); netz("beton", [(x * .97, y * .97, -tief / 2) for x, y in P], [list(range(n))[::-1]], [(x / 2.5, y / 2.5) for x, y in P])
    for i in range(n): a, b = P[i], P[(i + 1) % n]; m = ((a[0] + b[0]) / 2 * g.uniform(.94, 1.05), (a[1] + b[1]) / 2 * g.uniform(.94, 1.05), 0); netz("beton", [(a[0], a[1], tief / 2), (a[0] * .97, a[1] * .97, -tief / 2), (b[0] * .97, b[1] * .97, -tief / 2), (b[0], b[1], tief / 2), m], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], [(0, 0), (0, .2), (.4, .2), (.4, 0), (.2, .1)])
    nx, ny = max(1, round(w * .62 / 1.5)), max(1, round(h * .62 / 1.9)); fw, fh = min(1.0, w * .6 / nx * .68), min(1.4, h * .6 / ny * .72); z = tief / 2
    for i in range(nx):
        for j in range(ny): x, y = (i + .5 - nx / 2) * w * .62 / nx, (j + .5 - ny / 2) * h * .62 / ny; u = R.randrange(4) / 4; vorn(gl, x, y, fw, fh, z + .015, (u, u, u + .25, u + .25)); [box(band, .11, fh + .22, .16, (x + e * (fw / 2 + .04), y, z + .05), ohne="h") for e in (-1, 1)]; [box(band, fw + .4, .13, .22, (x, y + e * (fh / 2 + .05), z + .07), ohne="h") for e in (-1, 1)]
    for i in range(4): a = P[g.randrange(n)]; rohr("metall:#7a4a34", [(a[0] * .9, a[1] * .9, 0), (a[0] * 1.12, a[1] * 1.12, g.uniform(-.1, .1)), (a[0] * 1.2 + g.uniform(-.15, .15), a[1] * 1.2 + g.uniform(-.15, .15), g.uniform(-.25, .25))], .018, 5)
def brocken(r, m, seed):
    K = np.array([[(sin(PI * j / 5) * sin(2 * PI * (i % 7) / 7), -cos(PI * j / 5), sin(PI * j / 5) * cos(2 * PI * (i % 7) / 7)) for i in range(8)] for j in range(6)]); f = .62 + .6 * np.random.default_rng(seed).random((6, 8)); f[:, 7] = f[:, 0]; f[0] = f[0, 0]; f[5] = f[5, 0]; gitter(m, K * f[..., None] * r * np.array([1.2, .7, .9]), wu=2, wv=1, glatt=False)
def absturz14():
    anfang("get goen goen_v digga diggi kiosk marke ort preis fahne goenplakat euch"); T = []; a = T.append; S8 = ["ziegel", "beige", "gold", "weiss", "orange", "schwarz", "sand", "blau"]; hoch = lambda y, f: (lambda: bei((0, -y, 0), f)); dd = ("dach_rot", "dach_blau", "dach_braun")
    for i in range(16): a(lambda i=i: splitter(S8[i % 8], 2.0 + (i * 7 % 5) * .55, 2.2 + (i * 3 % 4) * .7, 100 + i))
    for i in range(7): a(lambda i=i: brocken(.45 + .16 * (i % 4), ("backstein", "beton", "dach_rot", "beton")[i % 4], i))
    def fen(f, w=1.2, h=1.7): vorn("glas_haus", 0, 0, w, h, 0, (0, 0, .5, .5)); [box(f, .1, h + .1, .14, (e * w / 2, 0, 0)) for e in (-1, 0, 1)]; [box(f, w + .1, .1, .14, (0, e * h / 2, 0)) for e in (-1, .3, 1)]
    for i in range(4): a(lambda i=i: fen(("lack:#fff8ea", "metall:#d9a544", "lack:#c4121f")[i % 3], 1.0 + .2 * (i % 3), 1.5 + .2 * (i % 2)))
    for f in ("#3fae2a", "#ffc21e", "#d5dae0"): a(hoch(.75, lambda f=f: auto(f)))
    a(hoch(1.5, laster)); [a(lambda i=i: paneel(2.2 + .3 * i, 1.4 + .2 * i)) for i in range(3)]; [a(lambda i=i: dose(i, .42 + .16 * (i % 3), (0, -(.42 + .16 * (i % 3)) / .394, 0), 0, 24)) for i in range(6)]
    for k, w in (("get", 4.2), ("digga", 3), ("goen", 3.6), ("ort", 1.8), ("marke", 2.2)): a(lambda k=k, w=w: schild(k, w, t=.2, beide=True, seite="#e2b24c"))
    a(hoch(2.4, lambda: laterne(4.4))); a(hoch(1.2, lambda: schirm("stoff:#e0202c"))); a(hoch(1.0, lambda: automat(0))); a(hoch(1.7, bude)); a(hoch(.45, bank)); a(lambda: bei((0, 0, -.6), lambda: (markise(3.4, .5, "stoff:#e0202c", L_), box("glanz:#1b1d24", 3.5, .1, .1, (0, .5, 0))))); a(lambda: kappe_klein((0, 0, 0), 4))
    for i in range(3): a(lambda i=i: (box(dd[i], 2.2, .14, 1.7), [box("holz", .1, .12, 2.0 + .2 * k, (-.9 + k * .6, -.12, 0)) for k in range(4)], [box(dd[i], .26, .1, .3, (1.2, -.05 + .04 * k, -.7 + k * .34), (.2 * k, .3 * k, .2)) for k in range(4)]))
    assert 40 <= len(T) <= 60, len(T); g = random.Random(77)
    for i, f in enumerate(T): w = i * 2.399; r = 2.6 + 9.5 * math.sqrt((i + .5) / len(T)) * g.uniform(.8, 1.1); knoten(f"t{i:02d}", lambda: (bei((0, 0, 0), f, 0, .5), verbrauch(g), truemmer(random.Random(500 + i), 24)), (cos(w) * r * .8, 4.5 + g.random() * 13, -13 + sin(w) * r * .9), (g.random() * 6.28, g.random() * 6.28, g.random() * 6.28))
    # dodatkowe chmury drobnicy t55…: 6 siatek współdzielonych (prawie nie ważą), rozrzucone w górnych 2/3 kadru
    def chmura(i): g_ = random.Random(900 + i); truemmer(g_, 26, 2.6); bei((0, 0, 0), T[(3, 8, 17, 23, 31, 33)[i]], (g_.random(), g_.random(), g_.random()), .38)
    C = [vorlage(f"chmura{i}", lambda: chmura(i)) for i in range(6)]; g2 = random.Random(5)
    for i in range(44):
        d = 13 + 23 * ((i * .618) % 1); e = math.radians(10 + 36 * (i + g2.random()) / 44); h = math.radians(-18 + 36 * ((i * .381 + .1) % 1))
        setze(f"t{55 + i:02d}", C[i % 6], (.5 + d * math.tan(h), 1.25 + d * math.tan(e), 6.2 - d), (g2.random() * 6.28, g2.random() * 6.28, g2.random() * 6.28))
    print("TEILE", len(T) + 44); raus("absturz14")

def verbrauch(g):  # zużywa z g tyle losowań, co dawne odpryski → punkty obrotu t00…t54 bez zmian
    for _ in range(11):
        for i in range(6): g.random()
        k = g.randrange(6); g.random()
        if k < 3: [g.random() for i in range(20)]
        elif k == 3: g.randrange(3)
        elif k == 4: g.randrange(3); g.random()
        else: g.randrange(2)
def paneel(w, h):  # panel słoneczny z ramą i podziałem
    box("glanz:#1c3766", w, h, .06)
    for i in range(5): box("metall:#d5dae0", .035, h, .02, (-w / 2 + i * w / 4, 0, .04), ohne="h")
    for i in range(4): box("metall:#d5dae0", w, .035, .02, (0, -h / 2 + i * h / 3, .04), ohne="h")
def truemmer(g, n, weit=2.6):  # drobne odłamki: beton, cegły, listwy, szkło, panele, okienka
    for _ in range(n):
        a, b, r = g.random() * 6.28, g.uniform(-1, 1), g.uniform(.4, weit); c = math.sqrt(1 - b * b); w = (g.random() * 6.28, g.random() * 6.28, g.random() * 6.28)
        with mit((r * c * cos(a), r * b * .75, r * c * sin(a)), w):
            k = g.randrange(8); s = g.uniform(.09, .22)
            if k < 2: P = [(cos(i * 1.57 + .5 * g.random()) * s * g.uniform(.6, 1.1), sin(i * 1.57 + .5 * g.random()) * s * g.uniform(.6, 1.1)) for i in range(4)]; netz(("beton", "backstein")[k], [(x, y, .04) for x, y in P] + [(x * .8, y * .8, -.04) for x, y in P], [[0, 1, 2, 3], [7, 6, 5, 4]] + [[i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4] for i in range(4)], [(x, y) for x, y in P] * 2)
            elif k == 2: box(g.choice(("glanz:#c4512e", "putz:#efdfc2", "metall:#d9a544", "putz:#fff6ea")), .18, .07, .09)
            elif k == 3: box(g.choice(("holz", "putz:#fff6ea", "glanz:#1b1d24", "metall:#d5dae0")), .045, g.uniform(.35, .75), .045)
            elif k == 4: netz(g.choice(("glanz:#7db4e0", "glanz:#bfe2f6")), [(-s, -s * .7, 0), (s * 1.2, -s * .3, 0), (-s * .2, s * 1.3, 0)], [[0, 1, 2]], [(0, 0)] * 3)
            elif k == 5: paneel(s * 2.6, s * 1.7)
            elif k == 6: f = g.choice(("lack:#fff8ea", "lack:#c4121f", "glanz:#1b1d24")); vorn("glas_haus", 0, 0, .3, .42, 0, (0, 0, .5, .5)); [box(f, .04, .46, .05, (e * .15, 0, 0)) for e in (-1, 0, 1)]; [box(f, .34, .04, .05, (0, e * .21, 0)) for e in (-1, 1)]
            else: box(g.choice(("putz:#ffb347", "putz:#f4a9b4", "putz:#e8ded0", "beton")), s * 2.2, s * 1.6, .05)

# ───────── kappe14: miasteczko na czapce Montego (kamera z≈+6, y≈1.4, kadr 9:16) ─────────
def kante_x(z): return 6.2 - 2.8 * min(1, max(0, (-z - 8) / 10))  # brzeg daszka: za nim przepaść
def boden_y(x): return -.035 * max(0, -x - 5.5) ** 2  # lewa strona opada jak czapka
KU = dict(cx=-.8, cz=-70, rx=19.5, ry=35.0, rz=13.0)
def kup(t, w, d=0): c = max(0, cos(t)) ** .8; return np.array([KU["cx"] + (KU["rx"] + d) * c * sin(w), (KU["ry"] + d) * sin(t), KU["cz"] + (KU["rz"] + d) * c * cos(w)])
def kappentex():
    n = 2048; y, x = np.mgrid[0:n, 0:n] / n; N = rausch(n, 1.0, 41)
    rip = (.5 + .5 * np.sin((x * 9 + y * 3) * 2 * PI)) ** 1.5; fad = .5 + .5 * np.sin((x * 32 - y * 96) * 2 * PI)  # skośny splot: 8 żeber na kafel
    tex("koper", misch("#07080b", "#545965", np.clip(rip * .82 + fad * .16 + N * .14 - .1, 0, 1)), 2.4, .82, hoehe=(rip * 3 + fad * .5, 4.0), qual=82)
    W, H = 2 * KU["rx"], KU["ry"]; X = (x - .5) * W; Y = (1 - y) * H; rip = .5 + .5 * np.sin((X + Y) * 2 * PI / 1.1)
    A = misch("#0d0e12", "#262830", np.clip(rip * .7 + N * .35 - .05, 0, 1))
    mw = 15.5; mh = mw * MK.height / MK.width; px = lambda m: int(m / W * n); py = lambda m: int(m / H * n)
    L = Image.new("L", (n, n), 0); L.paste(MK.resize((px(mw), py(mh)), Image.LANCZOS), (px((0 - KU["cx"]) + W / 2 - mw / 2), py(H - 23.6 - mh / 2)))
    M = np.asarray(L, float) / 255; st = .86 + .14 * np.sin((X * 1.0 + Y * .55) * 2 * PI / .34)  # ściegi haftu
    schatten = np.roll(np.roll(M, 18, 0), 12, 1); A *= (1 - .7 * np.clip(schatten - M, 0, 1))[..., None]
    A = A * (1 - M[..., None]) + rgb("#f7f6f0") * (M * st)[..., None]
    tex("krone", A, 1, .85, leucht=.06, hoehe=(M * 5 + rip * .6 * (1 - M), 3.2), qual=88)
def naht(P, lang=.24, luecke=.08, m="stoff:#918f89", ab=.11):  # szew po materiale: wypukła bruzda i dwa rzędy grubych, skośnych nici
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda s: np.array([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])])
    for s in np.arange(lang / 2, L[-1] - lang, lang + luecke):
        t = at(s + .05) - at(max(0, s - .05)); t /= np.linalg.norm(t); n = np.array([-t[1], t[0]])
        for k in (-1, 1):
            Q = [at(s) + n * (ab * k - .035), at(s + lang * .33) + n * ab * k, at(s + lang * .66) + n * ab * k, at(s + lang) + n * (ab * k + .035)]
            rohr(m, [(p[0], boden_y(p[0]) + y, p[1]) for p, y in zip(Q, (.0, .032, .032, .0))], [.01, .019, .019, .01], 6)
    rohr("stoff:#24262f", [(p[0], boden_y(p[0]) - .045, p[1]) for p in P], .09, 7)
def kwiaty(x, y, z, b, g):  # skrzynka z kwiatami pod oknem, przód +z
    box("holz", b, .22, .28, (x, y, z), fase=.04); f = g.choice(("#e0202c", "#ff6fa5", "#ffd21e", "#f4f2ea", "#8a4fd0"))
    for i in range(int(b / .11)): p = (x - b / 2 + .07 + i * .11, y + .16 + g.random() * .06, z + g.uniform(-.06, .1)); kugel(GRUEN[i % 3], .085, p, n=6, k=4, rau=.2); kugel("glanz:" + f, .05, (p[0] + g.uniform(-.04, .04), p[1] + .08, p[2] + .03), n=6, k=4)
def ziegel(w, d, h, H, g):  # dachówki jedna przy drugiej na dwóch połaciach satteldach(w, d, h, H)
    w2 = w / 2 + .3; y0 = h - H * .3 / (w / 2); L = math.hypot(w2, h + H - y0); a = math.atan2(h + H - y0, w2); n = int(L / .3); m = int((d + .1) / .26)
    for e in (-1, 1):
        for j in range(n):
            t = (j + .5) / n
            for i in range(m):
                z = -d / 2 + (i + .5 + .5 * (j % 2)) * d / (m + .5); box(g.choice(("glanz:#b94a30", "glanz:#c95a3a", "glanz:#a63f2a")), L / n * 1.35, .05, d / m * .9, (e * w2 * (1 - t), y0 + (h + H - y0) * t + .07, z), (0, 0, -e * (a - .09)), ohne="u")
def kappe14():
    anfang("emblem marke goen get digga diggi kiosk goenplakat baecker meer"); kappentex()
    # boden: czarny materiał czapki do brzegu po prawej
    Z = np.linspace(12, -68, 81)
    gitter("koper", [[(x, boden_y(x), z) for x in np.r_[np.linspace(-26, -5.5, 15), np.linspace(-5, kante_x(z) - .15, 12)]] for z in Z], wu=1, wv=1, uv=(0, 0, 32 / 2.4, 80 / 2.4))
    xs = np.linspace(-14, 6.3, 160)
    for z0, k, x0 in ((1.6, .16, 3.0), (-3.2, .13, -3.5), (-11, .10, 4.0), (-21, .07, -4.0), (-36, .03, 0)):
        naht([(x, z0 - k * (x - x0) ** 2) for x in xs if x < kante_x(z0 - k * (x - x0) ** 2) - .7 and z0 - k * (x - x0) ** 2 > -50])
    # wydeptana jasna uliczka
    g = random.Random(3); Z = np.linspace(11, -52, 160); mx = lambda z: .28 * sin(z * .23) - .05
    ra = [.46 + .08 * sin(z * 1.9) + .07 * g.random() for z in Z]; rb = [.46 + .08 * sin(z * 1.4 + 2) + .07 * g.random() for z in Z]
    gitter("weg", [[(mx(z) - a, .006, z), (mx(z) - a * .4, .012, z), (mx(z) + b * .4, .012, z), (mx(z) + b, .006, z)] for z, a, b in zip(Z, ra, rb)], glatt=False, uv=(0, 0, 1, 24))
    for i in range(170): z = g.uniform(-30, 8); e = g.choice((-1, 1)); kugel("stein:#cdb489", g.uniform(.015, .045), (mx(z) + e * g.uniform(.42, .7), .005, z), (1.3, .5, 1), n=6, k=4)
    fertig("boden")
    # krempe: gruby zaokrąglony brzeg z obszyciem
    Z = np.linspace(12, -60, 145); K = [kante_x(z) for z in Z]
    pr = [(-.45, -.02), (-.25, .2), (.05, .33), (.38, .3), (.62, .1), (.72, -.22), (.62, -.58), (.3, -.85), (-.2, -1.0), (-1.2, -1.15)]
    gitter("koper", [[(k + a, y, z) for k, z in zip(K, Z)] for a, y in pr[::-1]], wu=44, wv=2)
    for a, y, m in ((-.32, .17, "stoff:#c4c7ce"), (.02, .335, "stoff:#c4c7ce"), (.43, .29, "stoff:#c4c7ce"), (.73, -.25, "stoff:#c4c7ce")):
        for i in range(0, len(Z) - 1): p, p2 = np.array([K[i] + a, y + .012, Z[i]]), np.array([K[i + 1] + a, y + .012, Z[i + 1]]); rohr(m, [p + (p2 - p) * .12, p + (p2 - p) * .8], .04, 5)
    fertig("krempe")
    # kuppel: wielka kopuła z haftem, szwami i guzikiem
    T = np.linspace(0, PI / 2, 80); W = np.linspace(-PI, PI, 193)
    for vornw, m in ((True, "krone"), (False, "koper")):
        Wt = [w for w in W if (abs(w) <= PI / 2 + 1e-6) == vornw] if vornw else np.r_[np.linspace(PI / 2, 3 * PI / 2, 97)]
        P = np.array([[kup(t, w) for w in Wt] for t in T]); uvf = [((p[0] - KU["cx"]) / (2 * KU["rx"]) + .5, p[1] / KU["ry"]) if vornw else (p[0] / 3, p[1] / 3) for p in P.reshape(-1, 3)]; J, I = P.shape[:2]
        netz(m, P.reshape(-1, 3), [[j * I + i, j * I + i + 1, (j + 1) * I + i + 1, (j + 1) * I + i] for j in range(J - 1) for i in range(I - 1)], uvf, True)
    for w0 in (-1.12, 1.12, -2.2, 2.2):
        rohr("stoff:#2c2e36", [kup(t, w0, .05) for t in np.linspace(0, 1.5, 30)], .22, 6)
        for dw in (-.045, .045):
            P = [kup(t, w0 + dw / max(.25, cos(t)), .15) for t in np.linspace(0, 1.45, 90)]; [rohr("stoff:#c4c7ce", P[i:i + 2], .11, 5) for i in range(0, 89, 2)]
    rohr("stoff:#22242b", [kup(.035, w, .25) for w in np.linspace(-PI, PI, 120)], .75, 8)
    for dt in (.012, .06): [rohr("stoff:#c4c7ce", [kup(dt, w, 1.0 if dt < .03 else .45), kup(dt, w + .016, 1.0 if dt < .03 else .45)], .11, 5) for w in np.arange(-1.6, 1.6, .03)]
    kugel("stoff:#2a2c34", 2.0, (KU["cx"], KU["ry"] + .3, KU["cz"]), (1, .62, 1), n=28, k=14); rohr("stoff:#c4c7ce", [(KU["cx"] + 2.05 * sin(a), KU["ry"] + .15, KU["cz"] + 2.05 * cos(a)) for a in np.linspace(0, 2 * PI, 40)], .14, 6)
    for a in (-.55, .55):
        o = kup(1.2, a * 1.35, .25); rohr("stoff:#c4c7ce", [o + np.array([cos(v) * .8, sin(v) * .7, 0]) for v in np.linspace(0, 2 * PI, 24)], .2, 6)
    # daszek: łuk wystający z kopuły w stronę kamery, po bokach opada
    Wd = np.linspace(-1.45, 1.45, 73)
    def da(u, w, dy=0): p = kup(0, w); return np.array([p[0] * (1 + .03 * u), 13.6 - 8.5 * abs(w / 1.45) ** 2.2 - 2.8 * u + dy, p[2] - .6 + 13.0 * u * max(0, cos(w * 1.05)) ** .6])
    for dy, m in ((0, "koper"), (-1.1, "stoff:#7f8598")): gitter(m, [[da(u, w, dy) for w in Wd] for u in np.linspace(0, 1, 9)], wu=14, wv=4)
    gitter("stoff:#15161c", [[da(1, w, dy) + np.array([0, 0, z]) for w in Wd] for dy, z in ((0, 0), (-.3, .5), (-.8, .5), (-1.1, 0))])
    rohr("stoff:#d9d4c4", [da(1, w, .05) + np.array([0, 0, .2]) for w in Wd], .26, 8); rohr("stoff:#d9d4c4", [da(1, w, -1.12) + np.array([0, 0, .2]) for w in Wd], .2, 8)
    for u, dy in ((.86, .2), (.72, .2), (.86, -1.28), (.66, -1.28), (.46, -1.28)): [rohr("stoff:#d9d4c4", [da(u, w, dy), da(u, w + .024, dy)], .13, 5) for w in np.arange(-1.38, 1.36, .042)]
    fertig("kuppel")
    # domy: osobne węzły, obrót w środku podstawy, lekko pochylone na zewnątrz
    def laden_(w, st, wand, sch, **kw):
        def f():
            g = random.Random(int(w * 10) + st); nx = max(2, round(w / 2.7)); H = 4.2 + st * 3.1; fw = min(1.35, w / nx * .55)
            with mit((0, 0, 2.6)):
                geschaeft(w, st, wand, sch, d=5.2, laden=g.choice(("lack:#2f6b46", "lack:#24507e", "lack:#8e2a22")), **kw)
                for i in range(nx):
                    for j in range(st): kwiaty(-w / 2 + (i + .5) * w / nx, 4.2 + j * 3.1 + .66, .26, fw + .25, g)
                with mit((0, H + .5, -5.2 / 2 - .6)): ziegel(w - .6, 3.8, 0, (w - .6) * .52 - .05, g)
        return f
    def giebel_(w, h, art, seed):
        def f():
            g = random.Random(seed); giebelhaus(0, 0, w, 5.0, h, art, seed); ny = max(2, round(h / 3.2)); nx = max(2, round(w / 2.5)); sy, sx = h / ny, w / nx; bw = min(1.15, sx * .5)
            for j in range(1, ny):
                for i in range(nx): x = -w / 2 + (i + .5) * sx; kwiaty(x, j * sy + sy * .52 - sy * .27 - .22, 2.72, bw + .2, g); [box("lack:#2f6b46" if seed % 2 else "lack:#8e2a22", .26, sy * .54, .08, (x + e * (bw / 2 + .26), j * sy + sy * .52, 2.6)) for e in (-1, 1)]
            ziegel(w, 4.5, h, w * (.62 if art == "fach" else .60) - .25, g)
        return f
    HAUS = [  # x, z, k, obraz (przód +z)
        (-4.4, -6.6, .60, laden_(7.0, 1, "putz:#ffb347", "baecker")),
        (-4.2, -11.6, .66, giebel_(6.4, 6.4, "fach", 2)),
        (-4.2, -17.0, .64, laden_(7.2, 1, "putz:#f4a9b4", "goen", dachsch="goen")),
        (-4.5, -23.6, .70, giebel_(6.6, 7.0, "stein", 4)),
        (-5.0, -31.0, .75, laden_(8.0, 2, "putz:#9fd0e8", "meer")),
        (4.6, -4.4, .56, laden_(7.0, 1, "putz:#ffe2a8", "diggi", dachsch="get")),
        (4.6, 1.6, .56, giebel_(6.0, 5.6, "fach", 5)),
        (-9.5, -27.0, .65, giebel_(5.6, 5.2, "stein", 7))]
    for i, (x, z, k, f) in enumerate(HAUS):
        e = -1 if x < 0 else 1; knoten(f"haus{i:02d}", f, (x, boden_y(x) - .05, z), (-.075, -e * (PI / 2 - .5), 0), k)
    def drzewo():
        baum(5.0, 3); g = random.Random(31)
        for i in range(14): laub((g.uniform(-1.1, 1.1), 5.0 * (.52 + .36 * g.random()), g.uniform(-1.1, 1.1)), g.uniform(.7, 1.0), 150, g, .13)
    BA = vorlage("baum", drzewo); LA = vorlage("laterne", laterne)
    for i, (x, z, k) in enumerate(((-3.0, -8.4, .62), (3.1, -14.2, .42), (-3.0, -20.4, .7), (-3.4, -27.5, .8), (-5.5, -38, 1.0), (-9.5, -36, 1.1))): setze(f"baum{i:02d}", BA, (x, boden_y(x), z), i * 1.7, k)
    for i, (x, z) in enumerate(((-1.95, -3.6), (2.0, -8.6), (-2.1, -13.8), (2.6, -20.5), (-2.3, -26), (2.2, -31))): setze(f"laterne{i:02d}", LA, (x, 0, z), 0, .72)
    for i, (x, z, f, r) in enumerate(((1.95, -10.6, "#d8202e", -.25), (-2.05, -16.2, "#ffc21e", .15), (1.5, -27.5, "#d5dae0", PI + .1))): knoten(f"auto{i:02d}", lambda: auto(f), (x, 0, z), r, .62)
    raus("kappe14")

# ───────── zapis i klatka próbna ─────────
def schlank(f):  # zbędne UV przy materiałach bez tekstury precz (ok. 20 % pliku)
    import json, struct
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; mt = [("Texture" in json.dumps(m)) for m in J["materials"]]
    for m in J["meshes"]:
        for p in m["primitives"]: mt[p["material"]] or p["attributes"].pop("TEXCOORD_0", None)
    use = sorted({a for m in J["meshes"] for p in m["primitives"] for a in [*p["attributes"].values(), p["indices"]]}); neu = {a: i for i, a in enumerate(use)}; J["accessors"] = [J["accessors"][a] for a in use]
    for m in J["meshes"]:
        for p in m["primitives"]: p["attributes"] = {k: neu[v] for k, v in p["attributes"].items()}; p["indices"] = neu[p["indices"]]
    V, out = [], bytearray(); vn = {}
    for x in J["accessors"] + J.get("images", []):
        v = x["bufferView"]
        if v not in vn: w = dict(J["bufferViews"][v]); o = w.get("byteOffset", 0); w["byteOffset"] = len(out); out += B[o:o + w["byteLength"]]; out += b"\0" * (-len(out) % 4); vn[v] = len(V); V.append(w)
        x["bufferView"] = vn[v]
    J["bufferViews"] = V; J["buffers"] = [{"byteLength": len(out)}]; j = json.dumps(J, separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * (-len(j) % 4); open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(out)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(out), b"BIN\0") + out)
def raus(name):
    bpy.context.view_layer.update(); f = os.path.join(OUT, name + ".glb"); bpy.ops.export_scene.gltf(filepath=f, export_format="GLB", export_yup=True, export_animations=False, export_cameras=False, export_lights=False, export_image_format="AUTO", export_apply=False); schlank(f); O = bpy.context.scene.objects
    mb = os.path.getsize(f) / 1e6; bi = sum(os.path.getsize(p) for m in BM if m in TEX for p in TEX[m][:2] if p) / 1e6; print(f"MODELL {name}: {mb:.2f} MB (tekstury {bi:.2f}), {len(O)} węzłów, {sum(len(o.data.polygons) for o in O)} ścian, {len(BM)} materiałów", flush=True); print("KNOTEN", name, " ".join(sorted(o.name for o in O))[:900], flush=True); print("GROSS", sorted(((len(o.data.vertices) * 32 // 1000, o.name) for o in O), reverse=True)[:8]); assert mb <= 40, f"{name} {mb:.2f} MB > 40 MB"
# nazwa: [(kamera, cel, kąt pionowy, ukryty węzeł)]
KAM = {"kappe14": [((0, 1.4, 6), (0, 3.6, -8), 48, ""), ((9, 11, 15), (-1, 7, -30), 56, "")], "strasse14": [((.5, 1.25, 6.2), (.05, 3.3, -8), 58, ""), ((2.2, 6, 4), (-.5, 7.5, -20), 58, "")], "wiese14": [((0, 1.45, 4.9), (0, 3.4, -10), 60, "")], "live14": [((-.35, 1.7, 5.0), (.2, 3.2, -2.3), 60, "")], "dosen14": [((0, 2.2, 10.5), (0, 6.6, -5), 60, ""), ((33, 2.2, 10.5), (33, 6.6, -5), 60, "")], "dosen14_oben": [((0, 27, 23), (0, 11, -26), 56, "")], "statue14": [((.3, 1.9, 11.2), (.3, 3.5, -3), 58, "")], "bart14": [((.2, 1.6, 6.2), (.2, 3.4, -4), 62, "schaum"), ((1.6, 5.2, 6.4), (-.1, 1.5, -3.2), 58, "")], "absturz14": [((.5, 1.25, 6.2), (.05, 5.3, -8), 62, ""), ((0, 9, 3), (0, 9, -12), 62, "")]}
def welt(S):
    W = bpy.data.worlds.new("W"); S.world = W; W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; N.clear(); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); cr = N.new("ShaderNodeValToRGB"); bg = N.new("ShaderNodeBackground"); o = N.new("ShaderNodeOutputWorld"); L.new(tc.outputs["Generated"], sp.inputs[0]); L.new(sp.outputs[2], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = 0; e[0].color = lin("#cfe8fb") + [1]; e[1].position = 1; e[1].color = lin("#0a49b4") + [1]
    for p, c in ((.10, "#8cc6f2"), (.35, "#2f83dc")): z = e.new(p); z.color = lin(c) + [1]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 4.2); L.new(tc.outputs["Generated"], mp.inputs[0]); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 2.2; no.inputs["Detail"].default_value = 7; L.new(mp.outputs[0], no.inputs["Vector"]); c2 = N.new("ShaderNodeValToRGB"); c2.color_ramp.elements[0].position = .52; c2.color_ramp.elements[1].position = .72; L.new(no.outputs[0], c2.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(c2.outputs[0], mx.inputs[0]); L.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.95, .97, 1, 1); L.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.25; L.new(bg.outputs[0], o.inputs[0])
def bild(name):
    global D
    V = mathutils.Vector; T3 = lambda p: V((p[0], -p[2], p[1])); bpy.ops.wm.read_factory_settings(use_empty=True); BM.clear(); D = {}; S = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, name + ".glb"))
    if name == "statue14": [setattr(o, "location", o.location + V((0, 3, 0))) for o in S.objects if not o.parent];
    if name == "absturz14": bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, "strasse14.glb"))
    G_ = "matt:#9a9da3"; dreh(G_, [(0, .78), (.2, .8), (.24, 1.1), (.25, 1.35), (.1, 1.46), (.07, 1.5), (0, 1.5)], 16); kugel(G_, .15, (0, 1.65, 0)); [rohr(G_, [(e * .11, .84, 0), (e * .12, .0, 0)], .085, 10) for e in (-1, 1)]; [rohr(G_, [(e * .25, 1.38, 0), (e * .36, 1.05, .02), (e * .38, .8, .06)], .055, 8) for e in (-1, 1)]; fertig("manekin")
    welt(S); s = bpy.data.lights.new("S", "SUN"); s.energy = 4.6; s.angle = .02; s.color = (1, .93, .82); so = bpy.data.objects.new("S", s); S.collection.objects.link(so); so.rotation_euler = V((-.32, -.85, 1.05)).to_track_quat("Z", "Y").to_euler(); c = bpy.data.cameras.new("K"); K = bpy.data.objects.new("K", c); S.collection.objects.link(K); S.camera = K; c.sensor_fit = "VERTICAL"; c.clip_end = 900; r = S.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100; r.image_settings.file_format = "PNG"; S.view_settings.view_transform = "Khronos PBR Neutral"; S.view_settings.exposure = .15
    y = S.cycles; y.device = "CPU"; y.samples = 64; y.use_adaptive_sampling = True; y.use_denoising = True; y.max_bounces = 6; y.diffuse_bounces = 3; r.use_persistent_data = True
    for i, (a, b, w, weg) in enumerate(KAM[name]):
        for o in S.objects: o.hide_render = bool(weg) and o.name.startswith(weg)
        K.location = T3(a); K.rotation_euler = (T3(b) - T3(a)).to_track_quat("-Z", "Y").to_euler(); c.angle = math.radians(w); r.filepath = os.path.join(TMP, f"{name}_{i}.png"); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); px = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(px); h = float(px.reshape(-1, 4)[:, :3].mean()); print(f"BILD {name}_{i} jasność {h:.2f}", flush=True); assert .15 < h < .9, "klatka za ciemna albo przepalona"
if __name__ == "__main__":
    was, *namen = sys.argv[sys.argv.index("--") + 1:]
    if was == "bau":
        MK = marke_(); grundtex(); dosentex()
        for n in namen: globals()[n]()
    else: [bild(n) for n in namen]
