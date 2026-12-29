# tekstura skóry 4096×2048 (wewnątrz monte14.py): mnożona przez kolor wierzchołków. Układ: kąt wokół głowy × wysokość. Własne rysunki, nie kopie prawdziwych tatuaży.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TW, TH = 4096, 2048; Z0, Z1 = .07, .40; YM = .01; uvp = lambda x, y, z: (.5 + np.arctan2(x, -(np.asarray(y) - YM)) / (2 * PI), (np.asarray(z) - Z0) / (Z1 - Z0))
HB = BVHTree.FromPolygons([Vector(p) for p in B], [list(p.vertices) for p in me.polygons])
def px(x, z):  # punkt widziany z przodu (x, z w układzie rzeźby) → piksel
    h = HB.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]; u, w_ = uvp(x, h.y if h else -.03, z); return float(u) * TW, (1 - float(w_)) * TH
MMX, MMZ = TW / (2 * PI * .09) / 1000, TH / (Z1 - Z0) / 1000   # piksele na milimetr (poziomo, pionowo)
RG = np.random.default_rng(3); bild_ = np.ones((TH, TW, 3), np.float32)
def rausch(sig, amp): a = Image.fromarray((RG.random((TH // max(1, int(sig / 2)), TW // max(1, int(sig / 2)))) * 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(sig * .6)); a = np.asarray(a, np.float32) / 255; a = (a - a.mean()) / (a.std() + 1e-6); return a * amp
bild_ *= 1 + rausch(2, .020)[..., None] + rausch(6, .006)[..., None]; rot = np.clip(rausch(40, .020) + rausch(14, .010), -.04, .06); bild_[..., 1] *= 1 - rot; bild_[..., 2] *= 1 - rot * 1.1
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
    lage(lambda d: linie(d, kurve((e * (ex - .015), ez + .0085), (e * ex, ez + .0125), (e * (ex + .017), ez + .004)), 1.0), "#9c5a48", .75, 3.5)
    for i in range(3): lage(lambda d: linie(d, kurve((e * (ex + .018), ez - .001 - .004 * i), (e * (ex + .023), ez - .001 - .005 * i), (e * (ex + .027), ez + .003 - .008 * i)), .35), "#a8634f", .45, 2)
lage(lambda d: linie(d, kurve((-.013, mz - .0145), (0, mz - .0175), (.013, mz - .0145)), 2.0), "#b06a54", .5, 9)
[lage(lambda d: linie(d, [(e * .003, nzu - .002), (e * .0042, mz + .0085)], .7), "#bd7860", .4, 5) for e in (-1, 1)]
# pory, piegi, jasny zarost
def tupfen(d, n, fl, r0, r1):
    for _ in range(n):
        x, z = fl(); x_, y_ = px(x, z); r = (r0 + (r1 - r0) * RG.random()) * MMZ; d.ellipse([x_ - r, y_ - r, x_ + r, y_ + r], fill=int(120 + 135 * RG.random()))
lage(lambda d: tupfen(d, 1500, lambda: (RG.normal(0, .026), RG.uniform(nzu - .008, ez + .012)), .10, .24), "#d8a690", .10, 1.0); lage(lambda d: tupfen(d, 60, lambda: (RG.uniform(-.06, .06), RG.uniform(mz - .03, ez + .02)), .2, .5), "#b9745a", .38, 1.2)
bartfl = lambda: next(q for q in iter(lambda: (RG.uniform(-.062, .062), RG.uniform(mz - .052, nzu - .003)), None) if q[1] < mz - .010 or abs(q[0]) > .032 or q[1] > mz + .010); lage(lambda d: tupfen(d, 5200, bartfl, .10, .20), "#b08d76", .13, .9)
for x, z, r in ((.055, .2505, .75), (.0217, .2326, .5), (-.030, .2230, .4), (.041, .2010, .45), (-.012, .1700, .4)): lage(lambda d: d.ellipse([px(x, z)[0] - r * MMZ, px(x, z)[1] - r * MMZ, px(x, z)[0] + r * MMZ, px(x, z)[1] + r * MMZ], fill=255), "#7a4634", .8, 1)
lage(lambda d: tupfen(d, 9000, lambda: (RG.uniform(-.075, .075), RG.uniform(mz - .05, ez + .05)), .12, .26), "#c98d78", .30, .7)   # pory jak we wzorze
for i, z in enumerate((.036, .045, .054)): lage(lambda d: linie(d, [(x, ez + z + .0016 * math.cos(x * 60 + i)) for x in np.linspace(-.036 + .004 * i, .036 - .003 * i, 30)], .7), "#b87862", .38, 4)
# tatuaż-dłoń na policzku, pismo na skroni
def hand_t(d):
    cx, cz = -ex - .0175, ez - .0255; P_ = lambda a, b: (cx + a * .001, cz + b * .001)
    d.polygon([px(*P_(a, b)) for a, b in ((-2.6, -1), (-2.9, 2), (2.6, 2.2), (2.8, -1), (1.6, -4), (-1.4, -4))], fill=255)
    for a0, b0, a1, b1 in ((-2.3, 1.5, -3.3, 6.4), (-.8, 2, -1.1, 8), (.8, 2, 1.0, 7.7), (2.1, 1.6, 3.0, 6.0), (-2.4, -1.5, -5.0, 1.6)): linie(d, [P_(a0, b0), P_(a1, b1)], 1.25)
lage(hand_t, "#2f6f86", .95, 1.3)
def schlaefe(d):  # pismo na skroni: prawdziwe litery, pionowo wzdłuż linii włosów
    F_ = ImageFont.truetype(os.path.join(os.environ.get("SCHRIFT", ""), "UnifrakturCook-Bold.ttf"), 200)
    for k, (t, x) in enumerate((("Buxtehude", -.0575), ("nur echt", -.0635))): x0, y0, x1, y1 = F_.getbbox(t); w = Image.new("L", (x1 - x0 + 20, y1 - y0 + 20), 0); ImageDraw.Draw(w).text((10 - x0, 10 - y0), t, fill=255, font=F_, stroke_width=3, stroke_fill=255); w = w.resize((int(36 * MMZ), int(6.6 * MMX)), Image.LANCZOS).rotate(-82, expand=True); cx, cy = px(x, ez + .008); d._image.paste(w, (int(cx - w.width / 2), int(cy - w.height / 2)), w)
lage(schlaefe, "#3f6375", .88, .9)
# szyja: gotyk, cień, liście, cyfry
FT = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/georgiab.ttf") if os.path.exists(p)); sz = lambda th, z: ((.5 + th / (2 * PI)) * TW, (1 - (z - Z0) / (Z1 - Z0)) * TH)
GF = ImageFont.truetype(os.path.join(os.environ.get("SCHRIFT", "C:/Windows/Fonts"), "UnifrakturCook-Bold.ttf") if os.environ.get("SCHRIFT") else FT, int(32 * MMZ))
def frak(d, dick=0):  # „Stadt” gotykiem, przez całą szyję
    x0, y0, x1, y1 = GF.getbbox("STADT", stroke_width=0); t_ = Image.new("L", (x1 - x0 + 80, y1 - y0 + 80), 0); ImageDraw.Draw(t_).text((40 - x0, 40 - y0), "STADT", fill=255, font=GF, stroke_width=int(2 + dick), stroke_fill=255); b_ = int(2.05 / (2 * PI) * TW); t_ = t_.resize((b_, int(29 * MMZ)), Image.LANCZOS); cx, cy = sz(0, .1245); d._image.paste(t_, (int(cx - b_ / 2), int(cy - t_.height / 2)))
lage(lambda d: frak(d, 14), "#77706e", .5, 12); lage(frak, "#141a1e", .97, 1.0)
def ranken(d):  # gęste ornamenty między napisem a kołnierzem i po bokach szyi (własny rysunek)
    r_ = np.random.default_rng(14)
    for _ in range(150):
        th, z = r_.uniform(-2.3, 2.3), r_.uniform(.088, .158)
        if abs(th) < 1.12 and z > .110 or z > .150: continue
        x0, y0 = sz(th, z); dr, w0, L_ = r_.choice((-1, 1)), r_.uniform(0, 6.28), r_.uniform(5, 9) * MMZ; q = [(x0 + L_ * (1 - t) * math.cos(w0 + dr * t * 8), y0 + L_ * (1 - t) * math.sin(w0 + dr * t * 8)) for t in np.linspace(0, .93, 46)]
        for i in range(len(q) - 1): d.line([q[i], q[i + 1]], fill=255, width=max(1, int((1.5 - 1.1 * i / 45) * MMZ)))
        for i in (4, 11, 18): vx, vy = q[i][0] - x0, q[i][1] - y0; d.polygon([q[i], (q[i][0] + vx * .55 - vy * .22, q[i][1] + vy * .55 + vx * .22), (q[i][0] + vx * .8, q[i][1] + vy * .8), (q[i][0] + vx * .4 + vy * .25, q[i][1] + vy * .4 - vx * .25)], fill=235)
lage(ranken, "#8b8480", .62, 18); lage(ranken, "#2b363c", .80, 1.1)
def lorbeer(d):
    for e in (-1, 1):
        for i in range(17):
            t = i / 16; th, z = e * (.10 + 1.25 * t), .082 + .036 * t ** 1.6; a_ = math.atan2(.9 * t ** .6 + .15, e)
            for s in (-1, 1): x0, y0 = sz(th, z); b_ = a_ + s * .62 * e; l_ = 8.6 * MMZ; vx, vy = math.cos(b_) * l_, -math.sin(b_) * l_; d.polygon([(x0, y0), (x0 + vx * .5 - vy * .2, y0 + vy * .5 + vx * .2), (x0 + vx, y0 + vy), (x0 + vx * .5 + vy * .2, y0 + vy * .5 - vx * .2)], fill=255)
        d.line([sz(e * (.10 + 1.25 * t), .089 + .036 * t ** 1.6) for t in np.linspace(0, 1, 40)], fill=255, width=int(.8 * MMZ))
lage(lorbeer, "#222b30", .92, 1.1); lage(lambda d: d.text(sz(0, .084), "XII · XXIX", fill=255, font=ImageFont.truetype(FT, int(6.5 * MMZ)), anchor="mm"), "#2a3338", .9, 1)
GH = ImageFont.truetype(os.path.join(os.environ.get("SCHRIFT", ""), "UnifrakturCook-Bold.ttf"), int(17 * MMZ))
for th, t_, z_ in ((1.85, "Buxtehude", .136), (-1.85, "Get on my lvl", .136), (1.8, "Loyalität", .110), (-1.8, "Familie", .110)):
    lage(lambda d: d.text(sz(th, z_), t_, fill=255, font=GH, anchor="mm", stroke_width=2, stroke_fill=255), "#1c2429", .9, 1.0); lage(lambda d: d.text(sz(th, z_), t_, fill=255, font=GH, anchor="mm", stroke_width=18, stroke_fill=255), "#8a817d", .32, 12)
def fleck(x, z, rx, rz, farbe, k):  # rumieniec: policzki, nos, uszy, broda
    global bild_
    cx, cy = px(x, z); yy, xx = np.mgrid[0:TH, 0:TW]; g = np.exp(-(((xx - cx) / (rx * 1000 * MMX)) ** 2 + ((yy - cy) / (rz * 1000 * MMZ)) ** 2))[..., None] * k; bild_ = bild_ * (1 - g * (1 - np.array([int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)))
for e in (-1, 1): fleck(e * .043, nzu + .006, .017, .014, "#f7a696", .17); fleck(e * .012, nzu + .004, .009, .008, "#f2a08e", .10)
fleck(0, nzu + .008, .012, .009, "#f2a08e", .13); fleck(0, mz - .030, .018, .010, "#f6b3a2", .14); [fleck(e * ex, ez + .002, .019, .011, "#cf9486", .34) for e in (-1, 1)]
bild_ = np.clip(bild_, 0, 1); IMG = os.path.join(os.path.dirname(HIER), "..", "out", "monte", "haut_tex.png"); os.makedirs(os.path.dirname(IMG), exist_ok=True); Image.fromarray((bild_ * 255).astype(np.uint8)).save(IMG)
u_ = kopf.data.uv_layers["UV"]; lo = np.empty(len(kopf.data.loops), int); kopf.data.loops.foreach_get("vertex_index", lo); pv = np.empty(len(kopf.data.vertices) * 3); kopf.data.vertices.foreach_get("co", pv); pv = pv.reshape(-1, 3) / 25 + NULL; U_, W_ = uvp(pv[:, 0], pv[:, 1], pv[:, 2]); u_.data.foreach_set("uv", np.c_[U_[lo], W_[lo]].ravel())
uu = np.empty(len(lo) * 2); u_.data.foreach_get("uv", uu); uu = uu.reshape(-1, 2)
for p in kopf.data.polygons:
    i_ = list(p.loop_indices); q = uu[i_, 0]
    if q.max() - q.min() > .5: uu[i_, 0] = np.where(q < .5, q + 1, q)
u_.data.foreach_set("uv", uu.ravel()); mt = kopf.data.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.abspath(IMG)); ti.image.pack(); LN.new(ti.outputs[0], b.inputs["Base Color"]); HAUTTEX = ti
def haut_mix():  # do Cycles: tekstura × kolor wierzchołków
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; m_ = N.new("ShaderNodeVectorMath"); m_.operation = "MULTIPLY"; LN.new(ti.outputs[0], m_.inputs[0]); LN.new(a.outputs[0], m_.inputs[1]); LN.new(m_.outputs[0], b.inputs["Base Color"])
