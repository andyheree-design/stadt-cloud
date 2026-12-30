# tekstura skóry 4096×2048 (wewnątrz monte14.py): mnożona przez kolor wierzchołków. Układ: kąt wokół głowy × wysokość. Własne rysunki, nie kopie prawdziwych tatuaży.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TW, TH = 4096, 2048; Z0, Z1 = .07, .40; YM = .01; uvp = lambda x, y, z: (.5 + np.arctan2(x, -(np.asarray(y) - YM)) / (2 * PI), (np.asarray(z) - Z0) / (Z1 - Z0))
HB = BVHTree.FromPolygons([Vector(p) for p in B], [list(p.vertices) for p in me.polygons])
def px(x, z):  # punkt widziany z przodu (x, z w układzie rzeźby) → piksel
    h = HB.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]; u, w_ = uvp(x, h.y if h else -.03, z); return float(u) * TW, (1 - float(w_)) * TH
MMX, MMZ = TW / (2 * PI * .09) / 1000, TH / (Z1 - Z0) / 1000   # piksele na milimetr (poziomo, pionowo)
RG = np.random.default_rng(3); bild_ = np.ones((TH, TW, 3), np.float32)
def rausch(sig, amp): a = Image.fromarray((RG.random((TH // max(1, int(sig / 2)), TW // max(1, int(sig / 2)))) * 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(sig * .6)); a = np.asarray(a, np.float32) / 255; a = (a - a.mean()) / (a.std() + 1e-6); return a * amp
bild_ *= 1 + rausch(2, .020)[..., None] + rausch(6, .006)[..., None]; rot = np.clip(rausch(40, .009) + rausch(14, .005), -.02, .025); bild_[..., 1] *= 1 - rot; bild_[..., 2] *= 1 - rot * 1.1
def lage(zeichne, farbe, k=1., weich=1.2):
    global bild_
    m = Image.new("L", (TW, TH), 0); zeichne(ImageDraw.Draw(m)); a = np.asarray(m.filter(ImageFilter.GaussianBlur(weich)), np.float32)[..., None] / 255 * k; bild_ = bild_ * (1 - a * (1 - np.array([int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)))
def linie(d, pts, b, f=255): q = [px(*p) for p in pts]; d.line(q, fill=f, width=max(1, int(b * MMZ)), joint="curve")
kurve = lambda a, b, c, n=24: [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (i / n for i in range(n + 1))]
ex, ez = float(auge[1][0]), float(auge[1][2]); mz = float(np.mean(B[(AX < .02) & (np.abs(Z - LIP) < .002) & (Y < -.1), 2])); nzu = float(np.percentile(B[(AX < .008) & (np.abs(Z - .2385) < .003) & (Y < -.12), 2], 50)); print("PUNKTY oko", round(ex, 4), round(ez, 4), "usta", round(mz, 4), "nos", round(nzu, 4))
# bruzdy i zmarszczki
for e in (-1, 1):
    lage(lambda d: linie(d, kurve((e * .021, nzu + .003), (e * .036, nzu - .014), (e * .034, mz - .008)), 2.6), "#c07a60", .34, 16)
    lage(lambda d: linie(d, kurve((e * (ex - .013), ez - .011), (e * ex, ez - .019), (e * (ex + .015), ez - .011)), .9), "#a9604c", .55, 5)
    lage(lambda d: linie(d, kurve((e * (ex - .015), ez + .0085), (e * ex, ez + .0125), (e * (ex + .017), ez + .004)), 1.0), "#a8705a", .50, 3.5)
    for i in range(3): lage(lambda d: linie(d, kurve((e * (ex + .018), ez - .001 - .004 * i), (e * (ex + .023), ez - .001 - .005 * i), (e * (ex + .027), ez + .003 - .008 * i)), .35), "#a8634f", .45, 2)
lage(lambda d: linie(d, kurve((-.013, mz - .0145), (0, mz - .0175), (.013, mz - .0145)), 2.0), "#b06a54", .5, 9)
[lage(lambda d: linie(d, [(e * .003, nzu - .002), (e * .0042, mz + .0085)], .7), "#bd7860", .4, 5) for e in (-1, 1)]
# pory i krótki ciemnoblond zarost (30.12: bez piegów; zmierzona skóra z klatek #dbb098, kolor bazy ustawia monte_haar.py)
def tupfen(d, n, fl, r0, r1):
    for _ in range(n):
        x, z = fl(); x_, y_ = px(x, z); r = (r0 + (r1 - r0) * RG.random()) * MMZ; d.ellipse([x_ - r, y_ - r, x_ + r, y_ + r], fill=int(120 + 135 * RG.random()))
lage(lambda d: tupfen(d, 5000, lambda: (RG.uniform(-.075, .075), RG.uniform(mz - .05, ez + .05)), .12, .24), "#c4977a", .22, .7)
def bartfl():
    while True:
        x, z = RG.uniform(-.066, .066), RG.uniform(mz - .052, nzu - .003)
        if z < mz - .010 or abs(x) > .030 or (z > mz + .006 and abs(x) > .003): return x, z
def bartgrund(d):   # miękki cień zarostu: szczęka, broda, nad wargą
    for e in (-1, 1): linie(d, kurve((e * .062, mz + .006), (e * .048, mz - .040), (0, mz - .032)), 15); linie(d, kurve((e * .003, mz + .0115), (e * .016, mz + .012), (e * .031, mz + .001)), 5)
lage(bartgrund, "#b09a7e", .42, 26)
lage(lambda d: tupfen(d, 15000, bartfl, .09, .17), "#8a6a48", .50, .6)
for x, z, r in ((.050, .2505, .65), (.0217, .2326, .45)): lage(lambda d: d.ellipse([px(x, z)[0] - r * MMZ, px(x, z)[1] - r * MMZ, px(x, z)[0] + r * MMZ, px(x, z)[1] + r * MMZ], fill=255), "#8a5a44", .75, 1)
for i, z in enumerate((.034, .043, .052)): lage(lambda d: linie(d, [(x, ez + z + .0016 * math.cos(x * 60 + i)) for x in np.linspace(-.036 + .004 * i, .036 - .003 * i, 30)], .6), "#b08464", .36, 4)
# brwi: miękki podkład pod włoskami (włoski robi monte_haar.py)
BRAUE = lambda e, t: (e * (ex - .0185 + .042 * t), ez + .0128 + .0011 * math.sin(PI * min(1, t * 1.15)) - .0022 * max(0, t - .72) / .28)
for e in (-1, 1): lage(lambda d: linie(d, [BRAUE(e, t) for t in np.linspace(.04, .93, 24)], 3.0), "#a98866", .28, 9)
# tusz: wyblakły, pod skórą (ziarno)
korn = .80 + .20 * np.clip(rausch(5, .9) + .5, 0, 1)
def tusz(zeichne, farbe, k, weich=1.1):
    global bild_
    m = Image.new("L", (TW, TH), 0); zeichne(ImageDraw.Draw(m)); a = (np.asarray(m.filter(ImageFilter.GaussianBlur(weich)), np.float32) / 255 * k * np.clip(korn, 0, 1))[..., None]; bild_ = bild_ * (1 - a * (1 - np.array([int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)))
# mała dłoń na jego PRAWYM policzku (x<0), pod okiem: miejsce liczone od oka i rozstawu oczu
def hand_t(d):
    cx, cz = -ex - .27 * 2 * ex, ez - .35 * 2 * ex; P_ = lambda a, b: px(cx + (a * .985 - b * .17) * .001, cz + (b * .985 + a * .17) * .001)
    d.polygon([P_(a, b) for a, b in ((-3.0, -1), (-3.2, 2), (3.0, 2.2), (3.2, -1), (2.0, -5), (-1.8, -5))], fill=255)
    for a0, b0, a1, b1, w in ((-2.4, 1.5, -3.4, 5.8, 1.35), (-.8, 2, -1.1, 7.6, 1.45), (.9, 2, 1.1, 7.4, 1.45), (2.4, 1.6, 3.4, 5.6, 1.3), (-2.6, -1.8, -5.2, 1.2, 1.5)): d.line([P_(a0, b0), P_(a1, b1)], fill=255, width=int(w * MMZ)); x_, y_ = P_(a1, b1); d.ellipse([x_ - w * MMZ / 2, y_ - w * MMZ / 2, x_ + w * MMZ / 2, y_ + w * MMZ / 2], fill=255)
tusz(hand_t, "#47708a", .92, 1.3)
def netzwerk(d):   # prawa skroń: cienka pajęczyna z drobnymi liśćmi (własny rysunek), obok oka, od linii włosów w dół
    r_ = np.random.default_rng(5); c = (-ex - .030, ez + .012); ringe = []
    for k in range(9):
        w = 2 * PI * k / 9 + r_.uniform(-.2, .2); L_ = r_.uniform(.012, .021); q = [(c[0] + math.cos(w) * L_ * t * .8 + .0012 * math.sin(t * 7 + k), c[1] + math.sin(w) * L_ * t) for t in np.linspace(0, 1, 14)]; linie(d, q, .42); ringe.append(q)
    for j in (4, 8, 12):
        for k in range(9): a, b = ringe[k][j], ringe[(k + 1) % 9][j]; linie(d, kurve(a, ((a[0] + b[0]) / 2 * .8 + c[0] * .2, (a[1] + b[1]) / 2 * .8 + c[1] * .2), b, 8), .3)
    for _ in range(14): x, z = c[0] + r_.normal(0, .006), c[1] + r_.normal(0, .009); w = r_.uniform(0, 6.28); linie(d, [(x, z), (x + .0022 * math.cos(w), z + .0022 * math.sin(w))], r_.uniform(.4, .9))
tusz(netzwerk, "#8b96a0", .34, 11); tusz(netzwerk, "#64808f", .55, 1.0)
# szyja: ornament na środku i pod brodą, wieniec z liści na obojczyki, cyfry rzymskie (własny rysunek)
FT = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", "C:/Windows/Fonts/georgia.ttf") if os.path.exists(p)); sz = lambda th, z: ((.5 + th / (2 * PI)) * TW, (1 - (z - Z0) / (Z1 - Z0)) * TH)
KZ = mz - .052; assert KZ <= mz - .045, 'B-113: tatuaż szyi zachodzi na brodę'; NP = lambda a, b: sz(a / 52., KZ - b * .001)   # a, b w milimetrach: w bok od środka, w dół od brody
def bez(p0, p1, p2, p3, n=30): return [tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i] + 3 * (1 - t) * t * t * p2[i] + t ** 3 * p3[i] for i in (0, 1)) for t in (k / n for k in range(n + 1))]
def schwung(d, pts, w0, w1, f=255):   # pociągnięcie o zmiennej grubości (mm), lustrzanie po obu stronach
    for e in (-1, 1):
        q = bez(*pts)
        for i in range(len(q) - 1):
            w = max(1, int((w0 + (w1 - w0) * i / len(q)) * MMZ)); a, b = NP(e * q[i][0], q[i][1]), NP(e * q[i + 1][0], q[i + 1][1]); d.line([a, b], fill=f, width=w); d.ellipse([b[0] - w / 2, b[1] - w / 2, b[0] + w / 2, b[1] + w / 2], fill=f)
def herz(d):
    for e in (-1, 1): d.polygon([NP(e * a, b) for a, b in ((0, 7), (6, 12), (15, 9), (11, 17), (19, 22), (10, 24), (13, 32), (5, 29), (0, 42))], fill=205)
    schwung(d, ((0, 10), (9, -1), (27, 5), (24, 17)), 4.8, .7); schwung(d, ((24, 17), (22, 24), (13, 21), (17, 15)), 1.8, .4)
    schwung(d, ((2, 24), (17, 17), (32, 27), (27, 38)), 4.0, .6); schwung(d, ((27, 38), (22, 44), (16, 36), (22, 33)), 1.5, .4)
    schwung(d, ((0, 30), (9, 33), (12, 45), (3, 50)), 3.2, .5); schwung(d, ((10, 10), (20, 14), (28, 10), (36, 2)), 2.6, .3)
    schwung(d, ((19, 23), (30, 20), (40, 24), (46, 12)), 2.8, .3); schwung(d, ((5, 4), (7, -2), (13, -4), (19, -3)), 1.8, .3)
    d.polygon([NP(a, b) for a, b in ((0, -2), (3.5, 7), (1.6, 20), (0, 46), (-1.6, 20), (-3.5, 7))], fill=255)
def lichter(d):
    schwung(d, ((1, 13), (8, 6), (19, 7), (20, 15)), 1.3, .2); schwung(d, ((3, 23), (14, 21), (25, 27), (24, 35)), 1.2, .2); d.line([NP(0, 3), NP(0, 40)], fill=255, width=int(.7 * MMZ))
def rauch(d):   # szaro-czarne cieniowanie po bokach, aż pod uszy
    r_ = np.random.default_rng(14)
    for _ in range(330):
        a, b = r_.uniform(-118, 118), r_.uniform(-6, 56)
        if abs(a) < 24 and b < 3: continue
        x_, y_ = NP(a, b); rx, ry = r_.uniform(2, 6.5) * MMX, r_.uniform(1.5, 5) * MMZ; d.ellipse([x_ - rx, y_ - ry, x_ + rx, y_ + ry], fill=int(r_.uniform(60, 255)))
def rauchlinien(d):
    r_ = np.random.default_rng(23)
    for _ in range(46):
        a, b = r_.uniform(28, 105), r_.uniform(0, 48); schwung(d, ((a, b), (a + r_.uniform(-9, 9), b - r_.uniform(2, 11)), (a + r_.uniform(-12, 12), b + r_.uniform(-6, 6)), (a + r_.uniform(-6, 6), b - r_.uniform(4, 13))), r_.uniform(.7, 1.7), .2)
def lorbeer(d, rippe=False):
    for e in (-1, 1):
        q = bez((62, 12), (50, 40), (28, 56), (2.5, 55), 60)
        d.line([NP(e * a, b) for a, b in q], fill=255, width=int((.35 if rippe else 1.0) * MMZ))
        for i in range(4, 58, 5):
            (a0, b0), (a1, b1) = q[i - 2], q[i + 2]; w = math.atan2(b0 - b1, a0 - a1)   # liście ku górze gałązki
            for s in (-1, 1):
                v, u = w + s * .55, 10.5 - 3.5 * i / 58; c_ = (q[i][0] + math.cos(v) * u * .5, q[i][1] + math.sin(v) * u * .5); ende = (q[i][0] + math.cos(v) * u, q[i][1] + math.sin(v) * u); n_ = (-math.sin(v) * u * .22, math.cos(v) * u * .22)
                if rippe: d.line([NP(e * q[i][0], q[i][1]), NP(e * (q[i][0] + math.cos(v) * u * .8), q[i][1] + math.sin(v) * u * .8)], fill=255, width=int(.35 * MMZ))
                else: d.polygon([NP(e * a, b) for a, b in (q[i], (c_[0] + n_[0], c_[1] + n_[1]), ende, (c_[0] - n_[0], c_[1] - n_[1]))], fill=255)
def schrift(text, a, b, hoch, winkel, kursiv=False):
    def z(d):
        F_ = ImageFont.truetype(FT, int(hoch * MMZ * 2)); x0, y0, x1, y1 = F_.getbbox(text); w = Image.new("L", (x1 - x0 + 16, y1 - y0 + 16), 0); ImageDraw.Draw(w).text((8 - x0, 8 - y0), text, fill=255, font=F_)
        w = w.resize((max(1, int(w.width / 2 * MMX / MMZ)), w.height // 2), Image.LANCZOS)
        if kursiv: w = w.transform(w.size, Image.AFFINE, (1, .25, -.25 * w.height / 2, 0, 1, 0), Image.BICUBIC)
        w = w.rotate(winkel, expand=True, resample=Image.BICUBIC); x_, y_ = NP(a, b); d._image.paste(w, (int(x_ - w.width / 2), int(y_ - w.height / 2)), w)
    return z
tusz(rauch, "#8c8a88", .50, 16); tusz(rauch, "#6f7274", .26, 5)
tusz(rauchlinien, "#566064", .62, 1.6)
def gotik(d):   # duże gotyckie litery jego hasła (LVL) na środku szyi, z wąsami; wcześniejszy ornament czytał się jak motyl (30.12)
    F_ = ImageFont.truetype(os.path.join(os.environ["SCHRIFT"], "UnifrakturCook-Bold.ttf"), int(52 * MMZ)); t_ = "LVL"; x0, y0, x1, y1 = F_.getbbox(t_); w = Image.new("L", (x1 - x0 + 40, y1 - y0 + 40), 0)
    ImageDraw.Draw(w).text((20 - x0, 20 - y0), t_, fill=255, font=F_, stroke_width=int(.7 * MMZ), stroke_fill=255); w = w.resize((int(74 * MMX), int(43 * MMZ)), Image.LANCZOS); x_, y_ = NP(0, 24); d._image.paste(w, (int(x_ - w.width / 2), int(y_ - w.height / 2)), w)
    schwung(d, ((36, 8), (44, -2), (56, 6), (64, -4)), 3.2, .4); schwung(d, ((37, 38), (48, 46), (58, 34), (70, 40)), 3.0, .4); schwung(d, ((39, 24), (50, 18), (60, 26), (74, 16)), 2.6, .4)
tusz(gotik, "#6d6a69", .50, 18); tusz(gotik, "#23292d", .86, 1.5)
m_ = Image.new("L", (TW, TH), 0); lichter(ImageDraw.Draw(m_)); a_ = np.asarray(m_.filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255 * .0; bild_ = bild_ * (1 - a_) + np.array((.86, .84, .82), np.float32) * a_
tusz(lorbeer, "#727577", .45, 9); tusz(lorbeer, "#3d474c", .74, 1.1); tusz(lambda d: lorbeer(d, True), "#c9c2bb", .45, .8)
for t_, a, b, h, w, k_ in (("XI · IV · XCV", -48, 42, 6.0, -36, False), ("II · IX · MMV", 48, 42, 6.0, 36, False), ("MMXIV", 0, 60.5, 5.2, 0, False), ("für immer", -74, 30, 7.0, -48, True), ("Heimat", 76, 30, 7.0, 48, True)): tusz(schrift(t_, a, b, h, w, k_), "#2f383d", .82, .8)
def fleck(x, z, rx, rz, farbe, k):  # rumieniec: policzki, nos, uszy, broda
    global bild_
    cx, cy = px(x, z); yy, xx = np.mgrid[0:TH, 0:TW]; g = np.exp(-(((xx - cx) / (rx * 1000 * MMX)) ** 2 + ((yy - cy) / (rz * 1000 * MMZ)) ** 2))[..., None] * k; bild_ = bild_ * (1 - g * (1 - np.array([int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)))
for e in (-1, 1): fleck(e * .043, nzu + .006, .017, .014, "#eeb39a", .10); fleck(e * ex, ez + .002, .019, .011, "#d2a488", .20)
fleck(0, nzu + .008, .012, .009, "#eeac94", .07)
bild_ = np.clip(bild_, 0, 1); IMG = os.path.join(os.path.dirname(HIER), "..", "out", "monte", "haut_tex.png"); os.makedirs(os.path.dirname(IMG), exist_ok=True); Image.fromarray((bild_ * 255).astype(np.uint8)).save(IMG)
u_ = kopf.data.uv_layers["UV"]; lo = np.empty(len(kopf.data.loops), int); kopf.data.loops.foreach_get("vertex_index", lo); pv = np.empty(len(kopf.data.vertices) * 3); kopf.data.vertices.foreach_get("co", pv); pv = pv.reshape(-1, 3) / 25 + NULL; U_, W_ = uvp(pv[:, 0], pv[:, 1], pv[:, 2]); u_.data.foreach_set("uv", np.c_[U_[lo], W_[lo]].ravel())
uu = np.empty(len(lo) * 2); u_.data.foreach_get("uv", uu); uu = uu.reshape(-1, 2)
for p in kopf.data.polygons:
    i_ = list(p.loop_indices); q = uu[i_, 0]
    if q.max() - q.min() > .5: uu[i_, 0] = np.where(q < .5, q + 1, q)
u_.data.foreach_set("uv", uu.ravel()); mt = kopf.data.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.abspath(IMG)); ti.image.pack(); LN.new(ti.outputs[0], b.inputs["Base Color"]); HAUTTEX = ti
def haut_mix():  # do Cycles: tekstura × kolor wierzchołków
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; m_ = N.new("ShaderNodeVectorMath"); m_.operation = "MULTIPLY"; LN.new(ti.outputs[0], m_.inputs[0]); LN.new(a.outputs[0], m_.inputs[1]); LN.new(m_.outputs[0], b.inputs["Base Color"])
exec(open(os.path.join(HIER, "monte_haar.py"), encoding="utf-8").read())
