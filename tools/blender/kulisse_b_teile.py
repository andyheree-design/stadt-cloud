# E14: wspólne części scenografii Montego (tekstury, materiały, węzły, czapki, puszki, sprzęt); używa ich kulisse_b.py
# Kolor siedzi w wierzchołkach × tekstura materiału; węzły ruchome = knoten(nazwa, punkt obrotu, rodzic).
import os, sys, math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import modelle12 as M
import gonrgy as GY
from modelle12 import box, dreh, zyl, ball, torus, rohr, loft, mit, PI, lin, C3
sin, cos = math.sin, math.cos
ROOT = os.path.dirname(os.path.dirname(HIER)); OUT = os.path.join(ROOT, "public", "stadt", "w14"); TD = os.path.join(ROOT, "out", "kulisse_b"); os.makedirs(OUT, exist_ok=True); os.makedirs(TD, exist_ok=True)
SA = os.path.join(GY.SD, "Anton-Regular.ttf"); GY.schrift(GY.FETT, 20)
_q = open(os.path.join(HIER, "monte_marke.py"), encoding="utf-8").read(); exec(_q[_q.index("def marke"):_q.index("def frak_z")])  # marke(), zeile(): ten sam znak co na ubraniu
GOLD, ROT, NAVY = "#e9ab32", "#d3202c", "#1b2338"; SO = list(GY.SORTEN)

# ───────── tekstury (własne, powtarzalne) ─────────
def rausch(n=512, a=1.8, sx=1.0, sy=1.0, lo=1, seed=0):  # szum bez szwu, 0..1; sx, sy = rozciągnięcie
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(n)[:, None] * n * sy; fx = np.fft.fftfreq(n)[None] * n * sx; f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1e9; f[f < lo] = 1e9
    b = np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) / f ** a)); b = (b - b.mean()) / b.std(); return np.clip(.5 + b * .2, 0, 1)
def grau(a): return Image.fromarray((np.clip(np.repeat(a[..., None], 3, 2), 0, 1) * 255).astype(np.uint8), "RGB")
def nmap(h, st):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * st; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * st; n = np.dstack([-gx, gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8), "RGB")
def t_holz(): h = rausch(512, 1.35, 1.6, .10, 1, 3) * .75 + rausch(512, 1.0, 3, .04, 6, 4) * .25; return .70 + .38 * h, h, 5
def t_putz(): h = rausch(512, 1.1, lo=3, seed=5); return .90 + .12 * h, h, 3
def t_stoff(): yy, xx = np.mgrid[0:512, 0:512]; w = .5 + .25 * np.sin(xx * PI / 4) * np.cos(yy * PI / 8) + .25 * np.sin(yy * PI / 4); h = .55 * w + .45 * rausch(512, 1.2, lo=2, seed=6); return .80 + .22 * h, h, 3
def t_stein(): h = rausch(512, .7, lo=5, seed=8); return .82 + .2 * h, h, 2.5
def t_sand(): h = rausch(512, .9, lo=2, seed=9) * .6 + .4 * rausch(512, 1.8, .6, 2.2, 3, 10); return .86 + .16 * h, h, 4
def t_leder(): h = np.abs(rausch(512, 1.0, lo=10, seed=11) - .5) * 2; return .86 + .16 * h, h, 3
def fugen(nx, ny, fuge, versatz):  # maska spoin i fazy, 0 = spoina
    yy, xx = np.mgrid[0:512, 0:512] / 512; r = np.floor(yy * ny); x = (xx * nx + (r % 2) * .5 * versatz) % 1; y = (yy * ny) % 1; d = np.minimum(np.minimum(x, 1 - x) / nx, np.minimum(y, 1 - y) / ny) * 512; return np.clip((d - fuge) / 4, 0, 1), np.floor(xx * nx + (r % 2) * .5 * versatz) % nx + r * 17
def t_fliesen(): k, i = fugen(4, 8, 1.6, 1); return (.70 + .30 * k) * (.97 + .03 * np.sin(i * 12.9)), k, 2.2
def t_platten(): k, i = fugen(2, 2, 2.0, 0); return (.66 + .34 * k) * (.96 + .04 * np.sin(i * 3.1)) * (.95 + .08 * rausch(512, 1.3, seed=12)), k, 2
def t_schach():
    k, i = fugen(2, 2, 1.2, 0); yy, xx = np.mgrid[0:512, 0:512] // 256; s = (xx + yy) % 2; return np.where(s[..., None] == 1, np.array([.97, .96, .93]), np.array([.075, .10, .17])) * (.6 + .4 * k)[..., None], k, 2
TX = {}
def tex(n):
    if n not in TX:
        c, h, st = globals()["t_" + n](); f = [os.path.join(TD, f"{n}.jpg"), os.path.join(TD, f"{n}_n.jpg")]; (Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), "RGB") if c.ndim == 3 else grau(c)).save(f[0], quality=86); nmap(h, st).save(f[1], quality=84); TX[n] = [bpy.data.images.load(q) for q in f]; TX[n][1].colorspace_settings.name = "Non-Color"
    return TX[n]
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def bunt(maske, farbe): a = Image.new("RGBA", maske.size, hx(farbe) + (0,)); a.putalpha(maske); return a
def verlauf(w, h, stufen):  # [(0 góra … 1 dół, kolor)]
    y = np.linspace(0, 1, h); s = np.array([q[0] for q in stufen]); c = np.array([hx(q[1]) for q in stufen], float); return np.repeat(np.stack([np.interp(y, s, c[:, i]) for i in range(3)], 1)[:, None], w, 1)
def himmel(stufen, wolken, staerke, hor, seed):  # tło: niebo + chmury; pod linią hor morze; w poziomie bez szwu
    n = 1024; a = verlauf(n, n, stufen); w = rausch(n, 1.75, 2.0, 1.0, 1, seed); w = np.clip((w - .52) / .30, 0, 1) ** 1.3; yy = np.linspace(0, 1, n)[:, None]; w = w * np.clip((hor - yy) / .10, 0, 1) * staerke; licht = np.clip(rausch(n, 1.6, 1.5, .8, 2, seed + 1), 0, 1)[..., None]; a = a * np.where(yy > hor, .80 + .42 * rausch(n, 1.2, 3.0, .5, 6, seed + 2), 1)[..., None]; a = a * (1 - w[..., None]) + (np.array(hx(wolken), float) * (.86 + .22 * licht)) * w[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
def wasserbild(tief, hell, linie, st=1.0, seed=20):  # siatka światła na wodzie
    a, b = rausch(512, 1.9, lo=3, seed=seed), rausch(512, 1.9, lo=3, seed=seed + 1); l = np.clip(1 - np.abs(a - .5) * 22, 0, 1) ** 1.6 * .8 + np.clip(1 - np.abs(b - .5) * 26, 0, 1) ** 2 * .6; g = rausch(512, 2.2, seed=seed + 2)[..., None]; c = np.array(hx(tief)) * (1 - g) + np.array(hx(hell)) * g; l = np.clip(l * st, 0, 1)[..., None]; return Image.fromarray(np.clip(c * (1 - l) + np.array(hx(linie)) * l, 0, 255).astype(np.uint8), "RGB")
def zeilen(t, w, h, bg, fg, font, rand, mk=None):  # szyld: wiersze dopasowane do pola, opcjonalnie znak z lewej
    a = Image.new("RGB", (w, h), hx(bg)); d = ImageDraw.Draw(a); x0 = h * .10
    if mk: m = marke(); mh = int(h * .78); m = m.resize((int(mh * m.width / m.height), mh), Image.LANCZOS); a.paste(Image.new("RGB", m.size, hx(mk)), (int(h * .16), (h - mh) // 2), m); x0 = h * .16 + m.width + h * .06
    Z = t.split("|"); g = h * .84 / len(Z)
    for i, z in enumerate(Z):
        q = GY.text(z, GY.schrift(font, 200), hx(fg) + (255,), 0); k = min((w - x0 - h * .12) / q.width, g * .86 / q.height); q = q.resize((max(1, int(q.width * k)), max(1, int(q.height * k))), Image.LANCZOS); a.paste(q, (int(x0 + (w - x0 - h * .10 - q.width) / 2), int(h * .08 + g * (i + .5) - q.height / 2)), q)
    if rand: d.rounded_rectangle([w * .012, w * .012, w * .988, h - w * .012], radius=int(h * .08), outline=hx(rand), width=max(4, h // 24))
    return a
def b_plan():  # zielona tablica z planem miasta
    n = rausch(1024, 1.3, seed=30)[..., None]; a = Image.fromarray((np.array(hx("#1f6a4d")) * (.86 + .22 * n)).clip(0, 255).astype(np.uint8), "RGB").resize((900, 1024)); d = ImageDraw.Draw(a); R = random.Random(4); a.paste(zeilen("MASTERPLAN", 900, 170, "#cf2430", "#fffaee", GY.FETT, None, "#fffaee"), (0, 0))
    for i in range(7):
        for j in range(8):
            x, y = 62 + i * 112, 205 + j * 98
            if i == 5: continue
            if R.random() < .2: d.rectangle([x, y, x + 92, y + 78], outline=(236, 244, 236), width=5); d.line([x + 14, y + 40, x + 78, y + 40], fill=(236, 244, 236), width=4); continue
            for a_, b_ in ((0, 0), (1, 0), (0, 1), (1, 1)): d.rectangle([x + a_ * 48, y + b_ * 41, x + a_ * 48 + 42, y + b_ * 41 + 35], fill=hx(R.choice(["#e0333a", "#e0333a", "#f4c542", "#f6ead0", "#ef7f3a"])))
    P = [(655 + 26 * math.sin(k * .9), 180 + k * 44) for k in range(20)]; d.line(P, fill=hx("#54b6ee"), width=58, joint="curve"); d.line(P, fill=hx("#8fd4f7"), width=14, joint="curve"); d.line([(110, 930), (300, 700), (420, 760), (760, 330)], fill=(255, 255, 250), width=15, joint="curve"); d.polygon([(800, 280), (700, 330), (782, 400)], fill=(255, 255, 250)); return a
def b_plaid():  # koc w kratę
    a = np.ones((512, 512, 3)) * np.array(hx("#c62a30")); yy, xx = np.mgrid[0:512, 0:512]
    for q in (xx, yy): a = np.where(((q % 256) > 60)[..., None] & ((q % 256) < 150)[..., None], a * .55 + np.array(hx("#2b2c4e")) * .45, a); a = np.where(((q % 256) > 196)[..., None] & ((q % 256) < 212)[..., None], a * .25 + np.array(hx("#ffd98a")) * .75, a); a = np.where((np.abs(q % 256 - 105) < 5)[..., None], a * .4 + np.array(hx("#fff1d0")) * .6, a)
    w = .86 + .10 * np.sin(xx * PI / 3) * np.sin(yy * PI / 3) + .08 * rausch(512, 1, seed=31); return Image.fromarray(np.clip(a * w[..., None], 0, 255).astype(np.uint8), "RGB")
def b_wald():  # widok z okna kampera: zmierzch, góry, jodły
    a = Image.fromarray(verlauf(1024, 640, [(0, "#3d5fa8"), (.45, "#f0a06a"), (.72, "#ffd58a"), (1, "#ffe2a8")]).astype(np.uint8), "RGB"); d = ImageDraw.Draw(a); R = random.Random(6); d.ellipse([640, 270, 760, 390], fill=(255, 244, 205))
    for f, h0, am in (("#7f7fb0", 330, 110), ("#4f6a8c", 420, 80)): d.polygon([(0, 640)] + [(x, h0 - am * abs(math.sin(x * .0061 + h0)) - 30 * abs(math.sin(x * .023))) for x in range(0, 1025, 8)] + [(1024, 640)], fill=hx(f))
    for k in range(70):
        x, y, s = R.random() * 1024, 520 + R.random() * 110, 40 + R.random() * 55; c = R.choice(["#1f4a44", "#28584c", "#183c3a"]); [d.polygon([(x - s * (.5 - j * .1), y - j * s * .5), (x, y - s * .95 - j * s * .5), (x + s * (.5 - j * .1), y - j * s * .5)], fill=hx(c)) for j in range(3)]
    return a
def b_berg():  # widok z okna biura jak we wzorze: skały i zielony las
    a = Image.fromarray(verlauf(700, 700, [(0, "#8fc4f2"), (1, "#dcefff")]).astype(np.uint8), "RGB"); d = ImageDraw.Draw(a); R = random.Random(8); n = (rausch(1024, 1.2, seed=33)[:700, :700] * 90 + 110).astype(np.uint8); fels = Image.merge("RGB", [Image.fromarray(n)] * 3); mk = Image.new("L", (700, 700), 0); ImageDraw.Draw(mk).polygon([(0, 700)] + [(x, 250 - 130 * abs(math.sin(x * .009 + 1)) - 40 * abs(math.sin(x * .031))) for x in range(0, 701, 7)] + [(700, 700)], fill=255); a.paste(fels, (0, 0), mk)
    for k in range(900): y = 270 + 430 * R.random() ** .8; x = R.random() * 700; s = 10 + (y - 250) * .05 + R.random() * 8; c = R.choice(["#2f8f3a", "#3fae44", "#55c24e", "#237a34"]); d.ellipse([x - s, y - s * 1.1, x + s, y + s], fill=hx(c))
    return a
FAR = {"weiss": "#f6f4ee", "gold": "#ffcf5a", "rot": "#ea1f33", "creme": "#fff3d2"}; _m = marke(); MKV = _m.height / _m.width; _g = GY.schriftzug(); GOV = _g.height / _g.width
BILDER = {**{"marke_" + n: (lambda f=f: bunt(_m.resize((512, int(512 * MKV)), Image.LANCZOS), f)) for n, f in FAR.items()}, **{"gon_" + n: (lambda f=f: GY.schriftzug(farbe=f).resize((512, int(512 * GOV)), Image.LANCZOS)) for n, f in FAR.items()}, **{"dose_" + s: (lambda s=s: GY.etikett(s).resize((640, 640), Image.LANCZOS)) for s in SO},
    "plan": b_plan, "plaid": b_plaid, "wald": b_wald, "berg": b_berg,
    "tag": lambda: himmel([(0, "#1f6fe0"), (.35, "#4a9cf0"), (.62, "#a9d8fb"), (.695, "#dff2ff"), (.70, "#2c9fdc"), (1, "#22b4e0")], "#ffffff", .9, .70, 40),
    "abend": lambda: himmel([(0, "#8088b4"), (.22, "#c7a5a4"), (.42, "#f3b36c"), (.60, "#ffc56a"), (.695, "#ffb060"), (.70, "#2b6f9e"), (1, "#1a5688")], "#fff0dc", .85, .70, 47),
    "garagenhimmel": lambda: himmel([(0, "#2468d8"), (.5, "#5ba6f5"), (.85, "#bfe0ff"), (1, "#e4f3ff")], "#ffffff", .6, .95, 52),
    "pool": lambda: wasserbild("#0fa0e6", "#35bdf5", "#c8f3ff", .85, 60), "meer": lambda: wasserbild("#0f8fd2", "#22aee4", "#8fdcf6", .35, 70), "abendmeer": lambda: wasserbild("#17588c", "#2f7fae", "#ffd9a0", .30, 80)}
BI = {}
def bild(n):
    if n not in BI: a = BILDER[n](); f = os.path.join(TD, n + (".png" if a.mode == "RGBA" else ".jpg")); a.save(f, **({} if a.mode == "RGBA" else {"quality": 86})); BI[n] = (bpy.data.images.load(f), a.mode == "RGBA")
    return BI[n]

# ───────── materiały: (szorstkość, metal, lakier, tekstura, powtórzeń na metr, siła reliefu) ─────────
STOFF = {"lack": (.30, 0, 1, None, 1, 0), "chrom": (.14, 1, 0, None, 1, 0), "metall": (.30, .85, 0, None, 1, 0), "gold": (.26, .9, 0, None, 1, 0), "holz": (.55, 0, .15, "holz", .8, .5), "lackholz": (.38, 0, .5, "holz", .7, .25), "putz": (.92, 0, 0, "putz", .7, .4), "stoff": (.92, 0, 0, "stoff", 5, .6), "samt": (.72, 0, 0, "stoff", 7, .25), "kappe": (.88, 0, 0, "stoff", 9, .5), "leder": (.45, 0, .1, "leder", 1.2, .10), "buehne": (.55, 0, .05, "holz", .7, .25), "papier": (.8, 0, 0, None, 1, 0), "keramik": (.20, 0, .7, None, 1, 0), "plastik": (.42, 0, 0, None, 1, 0), "gummi": (.8, 0, 0, None, 1, 0), "blatt": (.6, 0, 0, None, 1, 0),
    "stein": (.9, 0, 0, "stein", .8, .6), "asphalt": (.78, 0, 0, "stein", .6, .35), "sand": (.95, 0, 0, "sand", .45, .8), "gras": (.95, 0, 0, "stein", 1.5, .8), "fliesen": (.18, 0, .5, "fliesen", 1.6, .8), "platten": (.45, 0, .1, "platten", .8, .6), "schach": (.12, 0, .6, "schach", 1.1, .4), "glas": (.05, 0, .5, None, 1, 0), "strahl": (1, 0, 0, None, 1, 0)}
def material(k):
    if k in bpy.data.materials: return bpy.data.materials[k]
    mt = bpy.data.materials.new(k); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); I = b.inputs; t = k.split(":"); mt.use_backface_culling = False; I["Base Color"].default_value = (1, 1, 1, 1)
    def bildn(im): n = N.new("ShaderNodeTexImage"); n.image = im; return n
    if t[0] == "leucht": I["Base Color"].default_value = (0, 0, 0, 1); I["Emission Color"].default_value = lin(t[2]); I["Emission Strength"].default_value = float(t[1]); return mt
    if t[0] == "glut": I["Emission Color"].default_value = lin(t[2]); I["Emission Strength"].default_value = float(t[1]); I["Roughness"].default_value = .6; return mt
    if t[0] == "bild":  # bild:nazwa[:siła świecenia]
        im, alfa = bild(t[1]); n = bildn(im); st = float(t[2]) if len(t) > 2 else 0; dose = t[1].startswith("dose_"); I["Roughness"].default_value = .12 if t[1] in ("pool", "meer", "abendmeer") else .28 if dose else .7; I["Metallic"].default_value = .3 if dose else 0
        if st: L.new(n.outputs[0], I["Emission Color"]); I["Emission Strength"].default_value = st; I["Base Color"].default_value = (0, 0, 0, 1)
        if not st or st < .8: L.new(n.outputs[0], I["Base Color"])
        if alfa: L.new(n.outputs[1], I["Alpha"])
        return mt
    r, me, la, tx, _, rel = STOFF[t[0]]; I["Roughness"].default_value = r; I["Metallic"].default_value = me; I["Coat Weight"].default_value = la; I["Coat Roughness"].default_value = .08
    if tx: c, n = tex(tx); L.new(bildn(c).outputs[0], I["Base Color"]); q = N.new("ShaderNodeNormalMap"); q.inputs["Strength"].default_value = rel; L.new(bildn(n).outputs[0], q.inputs["Color"]); L.new(q.outputs[0], I["Normal"])
    if t[0] == "glas": I["Alpha"].default_value = .07
    if t[0] == "strahl": I["Alpha"].default_value = .025; I["Emission Color"].default_value = lin("#ffc890"); I["Emission Strength"].default_value = .8
    return mt

# ───────── części i węzły ─────────
KN = ["raum"]; WZ = {}  # węzeł → (punkt obrotu, rodzic)
class knoten:
    def __init__(s, n, p=(0, 0, 0), eltern=None): s.n = n; WZ[n] = (M.STAPEL[-1] @ Vector(p), eltern)
    def __enter__(s): KN.append(s.n)
    def __exit__(s, *a): KN.pop()
_neu = M.neu; RU = random.Random(3)
key = lambda m, f: f"{m}:{f}" if m.split(":")[0] in ("leucht", "glut") and m.count(":") < 2 else m
def skala(m): return STOFF[m][4] if m in STOFF else 1
def neu(bm, mat, farbe, p=(0, 0, 0), r=(0, 0, 0), glatt=True, winkel=40):
    if mat == "leucht": mat = "leucht:3"
    bm.normal_update(); uv = bm.loops.layers.uv.new("UV"); V = [v.co for v in bm.verts]; E = [max(v[i] for v in V) - min(v[i] for v in V) for i in range(3)]; k = skala(mat); o = (RU.random(), RU.random()) if mat in STOFF and STOFF[mat][3] in ("holz", "putz", "stoff") else (0, 0)
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); a, b = [i for i in range(3) if i != ax]
        if E[a] < E[b]: a, b = b, a
        for l in f.loops: l[uv].uv = (l.vert.co[a] * k + o[0], l.vert.co[b] * k + o[1])
    ob = _neu(bm, key(mat, farbe), farbe, p, r, glatt, winkel); ob["kn"] = KN[-1]; return ob
M.neu = neu
def flaeche(fn, nu, nv, f="#ffffff", m="papier", uv=None, winkel=60):  # płat fn(u, v) → (x, y, z); normalna = du × dv; uv = rozmiar w metrach albo None (0..1)
    T = C3 @ M.STAPEL[-1]; P = [T @ Vector(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new("t"); me.from_pydata(P, [], F); a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); C = [lin(f(i / nu, j / nv)) if callable(f) else lin(f) for j in range(nv + 1) for i in range(nu + 1)]; a.data.foreach_set("color", [q for c in C for q in c]); k = skala(m); su, sv = (uv[0] * k, uv[1] * k) if uv else (1, 1); l = me.uv_layers.new(name="UV"); ix = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", ix); U = np.array([(i / nu * su, j / nv * sv) for j in range(nv + 1) for i in range(nu + 1)]); l.data.foreach_set("uv", U[ix].ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(winkel)); ob = bpy.data.objects.new("t", me); bpy.context.collection.objects.link(ob); ob["mat"] = key(m, f if isinstance(f, str) else "#ffffff"); ob["kn"] = KN[-1]; M.TEILE.append(ob); return ob
def wand(w, h, f, p=(0, 0, 0), r=(0, 0, 0), m="putz", ra=.3):  # ściana przodem do +z, siatka gęsta pod cień
    with mit(p, r): return flaeche(lambda u, v: ((u - .5) * w, (v - .5) * h, 0), max(1, round(w / ra)), max(1, round(h / ra)), f, m, (w, h))
def boden(w, d, f, m, p=(0, 0, 0), ra=.3): return wand(w, d, f, p, (-PI / 2, 0, 0), m, ra)
def aufkleber(n, w, h, p, r=(0, 0, 0), st=None, nu=1, f="#ffffff"):
    with mit(p, r): return flaeche(lambda u, v: ((u - .5) * w, (v - .5) * h, 0), nu, nu, f, f"bild:{n}" + (f":{st}" if st else ""))
def marke_(n, w, p, r=(0, 0, 0), st=None): return aufkleber("marke_" + n, w, w * MKV, p, r, st)
def gon_(n, w, p, r=(0, 0, 0), st=None): return aufkleber("gon_" + n, w, w * GOV, p, r, st)
def rep(ob, a, b): U = ob.data.uv_layers["UV"].data; q = np.empty(len(U) * 2); U.foreach_get("uv", q); U.foreach_set("uv", (q.reshape(-1, 2) * (a, b)).ravel()); return ob
SK = {}
def schild_(t, v, bg, fg, font, rand=None, mk=None):  # obraz szyldu o proporcji v = szer./wys.
    k = (t, round(v, 2), bg, fg, font, rand, mk)
    if k not in SK: SK[k] = f"s{len(SK)}"; pw = 512 if v < 3.2 else 768; BILDER[SK[k]] = lambda: zeilen(t, pw, max(64, int(pw / v)), bg, fg, font, rand, mk)
    return SK[k]
def tafel(t, w, h, p, r=(0, 0, 0), bg="#15171c", fg="#ffffff", font=GY.FETT, st=None, rand=None, mk=None, dick=0, rahmen=None, rm="lackholz"):  # szyld z napisem; dick = płyta pod spodem
    with mit(p, r):
        if dick: q = .05 if rahmen else 0; box(w + q, h + q, dick, rahmen or bg, (0, 0, -dick / 2 - .002), m=rm if rahmen else "lack", rad=min(.012, dick * .4))
        return aufkleber(schild_(t, w / h, bg, fg, font, rand, mk), w, h, (0, 0, .001), st=st)
def himmelwand(n, R, y0, h, hor, rp=3, arc=1.35): return rep(flaeche(lambda u, v: (sin(-arc + 2 * arc * u) * R, y0 - (1 - hor) * h + h * v, -cos(-arc + 2 * arc * u) * R), 40, 1, "#ffffff", f"bild:{n}:1.0"), rp, 1)
def birne(p, q=.035, f="#ffe2a0", st=4, sub=1): return ball(q, f, p, m=f"leucht:{st}", sub=sub)
def blink(i, p, q=.034, f="#fff0c4", st=6):  # żarówka sceny: matowa bańka zostaje, świecąca powłoka w licht_a / licht_b miga
    ball(q * .93, "#8a6a3a", p, m="keramik", sub=1); KN.append(("licht_a", "licht_b")[i % 2]); birne(p, q, f, st, 2); KN.pop()
def kette(a, b, n, tief, q=.035, f="#ffd98a", st=4):
    P = [tuple(a[k] + (b[k] - a[k]) * t - (tief * 4 * t * (1 - t) if k == 1 else 0) for k in range(3)) for t in [i / (n * 2) for i in range(n * 2 + 1)]]; rohr(P, .007, "#2a2320", m="gummi", k=5)
    for x, y, z in P[1::2]: zyl(q * .45, q * .9, "#3a2c20", (x, y - q * .4, z), m="gummi", n=8); birne((x, y - q * 1.5, z), q, f, st, 2)
def vorhang(x, y0, y1, z, falten, tief, f, m="samt", nv=14, glut=0):  # x(u, v) → poziome położenie
    d = lambda u, v: sin(u * falten * 2 * PI) * (.7 + .3 * sin(u * falten * 1.7 + 2)); dunkel = lambda u, v: "#" + "".join(f"{int(max(0, min(255, c * (.74 + .30 * (.5 + .5 * d(u, v)))))):02x}" for c in hx(f))
    return flaeche(lambda u, v: (x(u, v), y0 + (y1 - y0) * v, z + tief * d(u, v) * (.55 + .45 * (1 - v))), falten * 8, nv, dunkel, f"glut:{glut}:{f}" if glut else m, (4, y1 - y0), 80)
def topf(x, z, s=1, y=0, tf="#d9673c", art=0):  # roślina w doniczce
    with mit((x, y, z), (0, x * 3, 0), s):
        dreh([(0, 0), (.12, 0), (.17, .24), (.18, .28), (.15, .28), (.14, .24), (0, .24)], tf, m="keramik", n=28)
        for i in range(16 if art else 13): a = i * 2.4; M.blatt(.55 + .12 * (i % 3), .055 if art else .085, ("#2f9a45", "#48b455", "#237d3a")[i % 3], (0, .24, 0), (-1.05 + .09 * (i % 5), a, 0), .30 if art else .5)
def palme(x, z, h, a, y=0):
    P = [(x + a * (i / 10) ** 2, y + h * i / 10, z) for i in range(11)]; rohr(P, [.12 - .005 * i + .012 * (i % 2) for i in range(11)], "#a27548", m="holz", k=12); [torus(.118 - .005 * i, .014, "#7d5730", P[i], (PI / 2, 0, 0), m="holz", n=14, k=5) for i in range(1, 10)]; t = P[-1]
    for i in range(11):
        w = i * 2 * PI / 11 + x; L = 1.45 + .2 * (i % 2); dx, dz = cos(w), sin(w); q = lambda s: (t[0] + dx * L * s, t[1] + .55 * s - 1.35 * s * s, t[2] + dz * L * s)
        rohr([q(s / 6) for s in range(7)], [.022 - .003 * s for s in range(7)], "#5d9a3a", m="blatt", k=5)
        for e in (-1, 1): flaeche(lambda u, v: (lambda p, b: (p[0] - dz * e * b * v, p[1] - .22 * v * b / .3 - (.05 if int(u * 28) % 2 else 0) * v, p[2] + dx * e * b * v))(q(.04 + .96 * u), (.34 * sin(PI * min(1, u * .88 + .12)) ** .6) * (1 if int(u * 28) % 2 else .72)), 28, 2, ("#3fa244", "#57ba4c", "#2f8d3d")[i % 3], "blatt")
    [ball(.085, "#6d4522", (t[0] + .12 * cos(i * 2.1), t[1] - .09, t[2] + .12 * sin(i * 2.1)), m="keramik", sub=2) for i in range(4)]
KR = .112
def kappenform(a, h):  # punkt na głowie czapki: a = kąt od przodu, h 0..1
    r = KR * math.sqrt(max(0, 1 - h ** 2.6)); v = .5 + .5 * cos(a); return (sin(a) * r * .95, .118 * h * (.94 + .06 * v), cos(a) * r * 1.06)
def kappe(p, s=1.0, dy=0.0, f="#17181d", mk="weiss", kipp=0, m="kappe", fu="#2c2d34"):  # czapka z daszkiem, przód +z
    fein = m != "kappe"
    with mit(p, (kipp, dy, 0), s):
        flaeche(lambda u, v: kappenform(-PI + 2 * PI * u, v), 30 if fein else 18, 9 if fein else 6, f, m, (.7, .2)); ball(.011, f, (0, .119, 0), m=m, sub=2 if fein else 1)
        def S(u, v, d=0): a = (2 * u - 1) * 1.32; e = .098 * max(0, cos(a)) ** .55; return (sin(a) * KR * .95 + sin(a) * .018 * v, .004 - d - .012 * v - .040 * (abs(2 * u - 1) ** 2.2) * (.35 + .65 * v), cos(a) * KR * 1.06 + e * v)
        flaeche(lambda u, v: S(1 - u, v), 12, 3, f, m, (.2, .1)); flaeche(lambda u, v: S(u, v, .007), 12, 2, fu, m, (.2, .1)); flaeche(lambda u, v: S(1 - u, 1, .007 * (1 - v)), 12, 1, fu, m, (.2, .01))
        if mk: flaeche(lambda u, v: tuple(c * k for c, k in zip(kappenform((u - .5) * .92, .16 + v * .60), (1.02, 1.0, 1.02))), 5, 4, "#ffffff", "bild:marke_" + mk)
def flasche(p, s=1.0, etikett="#15171c", glas="#f7f1e2", deckel="#15171c", n=18):
    with mit(p, (0, 0, 0), s): dreh([(0, 0), (.040, 0), (.044, .006), (.044, .15), (.040, .175), (.018, .225), (.015, .29), (.017, .305), (0, .305)], glas, m="keramik", n=n); dreh([(.0452, .035), (.0452, .135)], etikett, m="papier", n=n); dreh([(.0185, .285), (.0185, .318), (0, .32)], deckel, m="lack", n=n)
def schirm(x, z, h=2.2, f="#df2230", g="#df2230", R=1.05, y=0, kipp=0, wort=True):  # parasol z napisem na falbanie
    with mit((x, y, z), (kipp, 0, kipp * .7)):
        zyl(.028, h, "#f3ede0", (0, h / 2, 0), m="lack", n=14); n = 8; hy = lambda v: h + .02 - .36 * v ** 1.5
        for i in range(n):
            a0, a1 = 2 * PI * (i + .5) / n, 2 * PI * (i + 1.5) / n; flaeche(lambda u, v: (lambda a, r: (cos(a) * r, hy(v) - .05 * sin(PI * u) * v, sin(a) * r))(a0 + (a1 - a0) * u, R * v), 5, 5, (f, g)[i % 2], "stoff", (.8, 1)); rohr([(0, h, 0), (cos(a0) * R * .55, h - .14, sin(a0) * R * .55), (cos(a0) * R, h - .355, sin(a0) * R)], .010, "#f3ede0", m="lack", k=5)
            va = lambda u, v, k=1.004: (lambda a: (cos(a) * R * k, h - .34 - .17 * v - .05 * sin(PI * u), sin(a) * R * k))(a0 + (a1 - a0) * u); flaeche(va, 6, 1, "#fffaf0", "stoff", (.8, .1))
            if wort and sin((a0 + a1) / 2) > -.2: flaeche(lambda u, v: va(.84 - .68 * u, .88 - .76 * v, 1.012), 6, 1, "#ffffff", "bild:gon_rot")
            if wort and i in (1, 0, 2): flaeche(lambda u, v: (lambda a, q: (cos(a) * R * q, hy(q) + .012, sin(a) * R * q))(a1 - (a1 - a0) * (.24 + .52 * u), .88 - .40 * v), 5, 4, "#ffffff", "bild:marke_creme")
        ball(.045, GOLD, (0, h + .05, 0), m="gold", sub=2); zyl(.20, .09, "#f3ede0", (0, .045, 0), m="stein", n=24)
def liege(x, z, dy, f, y=0):  # leżak
    with mit((x, y, z), (0, dy, 0)):
        [box(.045, .05, 1.35, "#c78a4a", (e * .27, .24, .1), m="holz", rad=.012) for e in (-1, 1)]; [box(.04, .25, .04, "#c78a4a", (e * .27, .12, g), m="holz", rad=.01) for e in (-1, 1) for g in (-.42, .68)]; [box(.54, .02, .07, "#d99a58", (0, .265, -.35 + i * .1), m="holz", rad=.006, seg=1) for i in range(11)]
        box(.5, .075, .95, f, (0, .315, .28), m="stoff", rad=.035); box(.5, .075, .66, f, (0, .50, -.42), (.85, 0, 0), m="stoff", rad=.035); box(.36, .08, .17, "#ffffff", (0, .72, -.55), (.85, 0, 0), m="stoff", rad=.035); [box(.502, .012, .05, "#ffffff", (0, .352, .1 + i * .22), m="stoff", rad=.004, seg=1) for i in range(3)]
def rahmen(x, y, w, h, z, q, f=GOLD, m="gold"): [box(w + q, q, q, f, (x, y + e * h / 2, z), m=m, rad=q * .35, seg=2) for e in (-1, 1)]; [box(q, h + q, q, f, (x + e * w / 2, y, z), m=m, rad=q * .35, seg=2) for e in (-1, 1)]
def bogenform(w, y0, y1, n=20): r = w / 2; return [(-r, y0), (-r, y1)] + [(-cos(PI * i / n) * r, y1 + sin(PI * i / n) * r) for i in range(1, n)] + [(r, y1), (r, y0)]
def kissen(x, y, z, w, f, kipp, r, mk=None):
    fo = lambda a, b: (w / 2 * math.copysign(abs(cos(a)) ** .45, cos(a)) * abs(cos(b)) ** .30, w * .34 * math.copysign(abs(sin(a)) ** .45, sin(a)) * abs(cos(b)) ** .30, .105 * sin(b))
    with mit((x, y, z), (-kipp, r, 0)): flaeche(lambda u, v: fo(2 * PI * u, -PI / 2 + PI * v), 36, 14, f, "stoff", (1, .5), 85); mk and marke_(mk, w * .42, (0, 0, .112))

# ───────── świat Montego: puszki, lodówka, sprzęt, kuchnia ─────────
def dose(s, p, h=.17, dy=0.0, n=16, r=(0, 0, 0)):  # ten sam obrys i ta sama etykieta co gonrgy.dose(), mniej ścian (stoją rzędami)
    q = h * .197; A = [(.90, .012), (1, .045), (1, .905), (.93, .945)]; TV = [0, .035, .957, 1]
    with mit(p, r):
        with mit((0, 0, 0), (0, dy, 0)):
            fl = flaeche(lambda u, v: (lambda a, k: (sin(a) * q * A[k][0], A[k][1] * h, cos(a) * q * A[k][0]))((u - .25) * 2 * PI, int(round(v * 3))), n, 3, "#ffffff", "bild:dose_" + (s if isinstance(s, str) else SO[s % 6]))
            for k in fl.data.uv_layers["UV"].data: k.uv = (k.uv[0], TV[int(round(k.uv[1] * 3))])
            dreh([(q * a, h * b) for a, b in ((.93, .945), (.80, .972), (.83, 1), (.76, .992), (.74, .97), (0, .97))], "#d5d9e0", m="chrom", n=n); dreh([(0, .004), (q * .80, 0), (q * .90, h * .012)], "#c9ced6", m="chrom", n=n); zyl(q * .26, h * .008, "#eef1f5", (0, h * .982, q * .12), m="chrom", n=10, fase=0)
def kuehlschrank(p, w, h, d, sp, eta, dy=0, f="#15171d", name=None, kopf=.17):  # podświetlona lodówka z rzędami puszek, dno na p; name = węzeł drzwi (zawias z lewej)
    with mit(p, (0, dy, 0)):
        t = .035; hi = h - kopf - .10; box(w, .08, d, f, (0, .04, 0), m="lack", rad=.015); box(w, kopf, d, f, (0, h - kopf / 2, 0), m="lack", rad=.02); [box(t, h - .05, d, f, (e * (w / 2 - t / 2), h / 2, 0), m="lack", rad=.012) for e in (-1, 1)]; box(w - .02, h - .04, .03, f, (0, h / 2, -d / 2 + .015), m="lack", rad=.01)
        wand(w - 2 * t, hi, "#dff3ff", (0, .09 + hi / 2, -d / 2 + .035), m="leucht:1.5", ra=2); [box(.014, hi, .014, "#f4fbff", (e * (w / 2 - t - .010), .09 + hi / 2, d / 2 - .05), m="leucht:5", rad=.004, seg=1) for e in (-1, 1)]
        tafel("GÖNRGY", w * .92, kopf * .74, (0, h - kopf / 2, d / 2 + .003), bg="#c01f2a", fg="#fff6e2", font=GY.RUND, st=1.2); eh = hi / eta; H = min(eh * .84, (w - 2 * t) / sp / .197 / 2 * .94)
        for j in range(eta):
            y = .09 + j * eh; box(w - 2 * t, .010, d - .07, "#cfe0ea", (0, y + .004, 0), m="chrom", rad=.002, seg=1); box(w - 2 * t, .022, .008, "#f6f8fa", (0, y + .008, d / 2 - .045), m="papier", rad=.002, seg=1)
            for i in range(sp): [dose(j + (i // 2 if sp > 4 else i), ((i - (sp - 1) / 2) * (w - 2 * t) / sp, y + .010, zz), H, .12 * sin(i * 3 + j), 14) for zz in ([d / 2 - .06 - H * .2] + ([d / 2 - .06 - H * .62] if d > .42 else []))]
        def tuer(): [box(w - .01, .03, .025, "#20242e", (0, yy, d / 2 + .012), m="lack", rad=.006) for yy in (.095, .085 + hi)]; [box(.028, hi, .025, "#20242e", (e * (w / 2 - .018), .09 + hi / 2, d / 2 + .012), m="lack", rad=.006) for e in (-1, 1)]; flaeche(lambda u, v: ((u - .5) * (w - .05), .10 + (hi - .02) * v, d / 2 + .014), 1, 1, "#e6f6ff", "glas"); box(.018, hi * .45, .03, "#e8edf2", (w / 2 - .035, .09 + hi * .5, d / 2 + .04), m="chrom", rad=.007)
        if name:
            with knoten(name, (-w / 2 + .01, .09, d / 2 + .012)): tuer()
        else: tuer()
def mikro(p, s=1.0, dy=0, arm=False):  # mikrofon studyjny
    with mit(p, (0, dy, 0), s):
        if arm: zyl(.045, .03, "#15171c", (0, .015, 0), m="lack"); rohr([(0, .02, 0), (-.05, .38, -.02), (.02, .42, 0), (.22, .30, .10)], .010, "#2a2f3a", m="metall", k=8); q = (.24, .20, .11)
        else: dreh([(0, 0), (.14, 0), (.14, .02), (.03, .04), (.012, .06), (.012, 1.12), (0, 1.12)], "#2a2f3a", m="metall", n=26); q = (0, 1.20, .02)
        with mit(q, (.25, 0, 0)): dreh([(0, -.09), (.036, -.085), (.040, -.01), (.040, .0)], "#15171c", m="lack", n=26); dreh([(.041, 0), (.043, .06), (.034, .10), (0, .115)], "#aeb6c2", m="metall", n=26); torus(.043, .005, GOLD, (0, 0, 0), (PI / 2, 0, 0), m="gold", n=26, k=6); [torus(.0425 - .004 * i, .0025, "#5d6675", (0, .025 + i * .022, 0), (PI / 2, 0, 0), m="metall", n=24, k=4) for i in range(4)]; torus(.062, .006, "#15171c", (0, .01, 0), m="lack", n=26, k=6)
def kopfhoerer(p, s=1.0, r=(0, 0, 0)):
    with mit(p, r, s): rohr([(cos(a) * .095, .06 + sin(a) * .115, 0) for a in [PI * i / 18 for i in range(19)]], .012, "#1b1d24", m="lack", k=10); rohr([(cos(a) * .088, .06 + sin(a) * .105, 0) for a in [PI * (.2 + .6 * i / 12) for i in range(13)]], .014, "#c01f2a", m="stoff", k=8); [(zyl(.052, .030, "#1b1d24", (e * .100, .035, 0), (0, 0, PI / 2), m="lack", n=26), zyl(.046, .028, "#c01f2a", (e * .078, .035, 0), (0, 0, PI / 2), m="stoff", n=26, fase=.012), torus(.036, .004, "#7fe0ff", (e * .117, .035, 0), (0, PI / 2, 0), m="leucht:3", n=24, k=5)) for e in (-1, 1)]
def kamera(p, s=1.0, dy=0):  # kamera na statywie, obiektyw +z
    with mit(p, (0, dy, 0), s):
        [rohr([(0, 1.12, 0), (sin(a) * .36, 0, cos(a) * .36)], .016, "#20242c", m="metall", k=8) for a in (.4, .4 + 2 * PI / 3, .4 + 4 * PI / 3)]; zyl(.05, .10, "#20242c", (0, 1.15, 0), m="lack"); rohr([(0, 1.18, -.05), (.05, 1.05, -.38)], .012, "#20242c", m="metall", k=7); box(.16, .17, .30, "#1b1d23", (0, 1.31, -.02), m="plastik", rad=.02); box(.05, .035, .22, "#2a2d36", (0, 1.43, -.02), m="plastik", rad=.012); [box(.03, .05, .03, "#2a2d36", (0, 1.40, z), m="plastik", rad=.006) for z in (-.10, .07)]
        dreh([(.052, 0), (.056, .02), (.056, .10), (.066, .11), (.066, .17), (.058, .17), (.05, .12)], "#101116", (0, 1.31, .12), (PI / 2, 0, 0), m="lack", n=30); ball(.05, "#27408f", (0, 1.31, .24), m="keramik", s=(1, 1, .35), sub=3); torus(.058, .005, "#d3202c", (0, 1.31, .20), m="lack", n=30, k=6); box(.13, .09, .02, "#101116", (-.13, 1.36, -.05), (0, .5, 0), m="lack", rad=.006); ball(.010, "#ff2020", (.055, 1.385, .134), m="leucht:6", sub=1); rohr([(.0, 1.46, .05), (.0, 1.46, .22)], .022, "#33363f", m="stoff", k=10)
def controller(p, s=1.0, r=(0, 0, 0), f="#f2f3f6"):
    with mit(p, r, s): loft([[(a * k, y, b * k - .004) for a, b in M.se(.075, .042, 3, 30)] for y, k in ((-.016, .8), (-.008, 1), (.008, 1), (.016, .84))], f, m="plastik"); [ball(.034, f, (e * .062, -.004, .035), (0, e * -.3, 0), m="plastik", s=(.8, .6, 1.45), sub=3) for e in (-1, 1)]; [zyl(.013, .012, "#15171c", (e * .030, .020, .018), m="gummi", n=16) for e in (-1, 1)]; [ball(.0055, c, (.052 + a, .017, -.010 + b), m="lack", sub=1) for a, b, c in ((.011, 0, "#e4202e"), (-.011, 0, "#2f8fe0"), (0, .011, "#2fb04a"), (0, -.011, "#ffc93c"))]; box(.022, .005, .007, "#15171c", (-.052, .017, -.010), m="plastik", rad=.002); box(.007, .005, .022, "#15171c", (-.052, .017, -.010), m="plastik", rad=.002)
def quark(p, s=1.0, dy=0):
    with mit(p, (0, dy, 0), s): dreh([(0, 0), (.050, 0), (.066, .080), (.070, .082), (.070, .088), (0, .088)], "#f7f9fc", m="plastik", n=32); flaeche(lambda u, v: (lambda a, q: (sin(a) * q, .010 + .062 * v, cos(a) * q))((u - .5) * 2.2, .0522 + .0118 * v), 14, 1, "#ffffff", f"bild:{schild_('MAGER-|QUARK', 1.8, '#1f5fc4', '#ffffff', GY.RUND)}"); dreh([(.069, .089), (0, .091)], "#2f7fe0", m="plastik", n=32)
def nusscreme(p, s=1.0, dy=0):
    with mit(p, (0, dy, 0), s): dreh([(0, 0), (.048, 0), (.055, .010), (.055, .085), (.046, .100), (0, .100)], "#5a2c14", m="keramik", n=32); dreh([(.050, .098), (.051, .128), (.046, .132), (0, .132)], "#fff6e4", m="plastik", n=32); flaeche(lambda u, v: (lambda a: (sin(a) * .0558, .018 + .060 * v, cos(a) * .0558))((u - .5) * 2.2), 14, 1, "#ffffff", f"bild:{schild_('NUSS-|CREME', 1.9, '#fff3da', '#7a3512', GY.RUND)}")
def ortstafel(p, dy=0, s=1.0, pfahl=1.2):  # żółta tablica miejscowości
    with mit(p, (0, dy, 0), s): pfahl and [zyl(.018, pfahl + .42, "#b9c0cc", (e * .30, (pfahl + .42) / 2, -.03), m="metall", n=10) for e in (-1, 1)]; tafel("BUXTEHUDE|Kreis GET ON MY LVL", .86, .44, (0, pfahl + .22, .014), bg="#ffcc1a", fg="#15171c", font=GY.FETT, rand="#15171c", dick=.025)
def hemd(p, s=1.0, f="#17181d", mk="weiss"):  # koszulka na wieszaku
    P = [(-.05, .30), (-.15, .27), (-.27, .14), (-.20, .07), (-.145, .13), (-.15, -.30), (.15, -.30), (.145, .13), (.20, .07), (.27, .14), (.15, .27), (.05, .30), (0, .275)]
    with mit(p, (0, 0, 0), s): loft([[(x * k, y * k, z) for x, y in P] for z, k in ((-.03, .97), (-.015, 1), (.015, 1), (.03, .97))], f, m="stoff", winkel=30); marke_(mk, .17, (0, .06, .033)); rohr([(-.13, .275, 0), (0, .335, 0), (.13, .275, 0)], .007, "#c98f56", m="holz", k=6); rohr([(0, .335, 0), (0, .38, 0), (.02, .40, 0)], .004, "#c9ced8", m="chrom", k=6)
def eiskiste(p, dy, s=1.0):  # czerwona skrzynka z lodem i puszkami
    with mit(p, (0, dy, 0), s): box(.56, .30, .36, "#c01f2a", (0, .17, 0), m="lack", rad=.03); box(.58, .04, .38, "#fff6e2", (0, .31, 0), m="lack", rad=.012); gon_("creme", .44, (0, .17, .182)); box(.48, .02, .28, "#dff3ff", (0, .325, 0), m="keramik", rad=.006); [dose(i, (-.18 + (i % 4) * .12, .27, -.06 + .12 * (i // 4)), .19, .3 * i, 18) for i in range(8)]; [ball(.03, "#eaf8ff", (-.22 + i * .05, .335, .02 * (-1) ** i), m="keramik", sub=1) for i in range(10)]
