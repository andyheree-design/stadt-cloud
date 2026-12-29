# tekstura skóry 4096×2048 (wewnątrz monte14.py): mnożona przez kolor wierzchołków. Układ: kąt wokół głowy × wysokość. Własne rysunki, nie kopie prawdziwych tatuaży.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
TW, TH = 4096, 2048; Z0, Z1 = .07, .40; YM = .01; uvp = lambda x, y, z: (.5 + np.arctan2(x, -(np.asarray(y) - YM)) / (2 * PI), (np.asarray(z) - Z0) / (Z1 - Z0))
HB = BVHTree.FromPolygons([Vector(p) for p in B], [list(p.vertices) for p in me.polygons])
def px(x, z):  # punkt widziany z przodu (x, z w układzie rzeźby) → piksel
    h = HB.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]; u, w_ = uvp(x, h.y if h else -.03, z); return float(u) * TW, (1 - float(w_)) * TH
MMX, MMZ = TW / (2 * PI * .09) / 1000, TH / (Z1 - Z0) / 1000   # piksele na milimetr (poziomo, pionowo)
RG = np.random.default_rng(3); bild_ = np.ones((TH, TW, 3), np.float32)
def rausch(sig, amp): a = Image.fromarray((RG.random((TH // max(1, int(sig / 2)), TW // max(1, int(sig / 2)))) * 255).astype(np.uint8)).resize((TW, TH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(sig * .6)); a = np.asarray(a, np.float32) / 255; a = (a - a.mean()) / (a.std() + 1e-6); return a * amp
bild_ *= 1 + rausch(2, .022)[..., None] + rausch(7, .018)[..., None]; rot = np.clip(rausch(40, .035) + rausch(14, .018), -.06, .1); bild_[..., 1] *= 1 - rot; bild_[..., 2] *= 1 - rot * 1.1
def lage(zeichne, farbe, k=1., weich=1.2):
    global bild_
    m = Image.new("L", (TW, TH), 0); zeichne(ImageDraw.Draw(m)); a = np.asarray(m.filter(ImageFilter.GaussianBlur(weich)), np.float32)[..., None] / 255 * k; bild_ = bild_ * (1 - a * (1 - np.array([int(farbe[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)))
def linie(d, pts, b, f=255): q = [px(*p) for p in pts]; d.line(q, fill=f, width=max(1, int(b * MMZ)), joint="curve")
kurve = lambda a, b, c, n=24: [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (i / n for i in range(n + 1))]
ex, ez = float(auge[1][0]), float(auge[1][2]); mz = float(np.mean(B[(AX < .02) & (np.abs(Z - LIP) < .002) & (Y < -.1), 2])); nzu = float(np.percentile(B[(AX < .008) & (np.abs(Z - .2385) < .003) & (Y < -.12), 2], 50)); print("PUNKTY oko", round(ex, 4), round(ez, 4), "usta", round(mz, 4), "nos", round(nzu, 4))
# bruzdy i zmarszczki
for e in (-1, 1):
    lage(lambda d: linie(d, kurve((e * .021, nzu + .003), (e * .036, nzu - .014), (e * .034, mz - .008)), 1.5), "#b5694f", .55, 7)
    lage(lambda d: linie(d, kurve((e * (ex - .013), ez - .011), (e * ex, ez - .019), (e * (ex + .015), ez - .011)), .9), "#a9604c", .55, 5)
    lage(lambda d: linie(d, kurve((e * (ex - .015), ez + .0085), (e * ex, ez + .0125), (e * (ex + .017), ez + .004)), 1.0), "#9c5a48", .75, 3.5)
    for i in range(3): lage(lambda d: linie(d, kurve((e * (ex + .018), ez - .001 - .004 * i), (e * (ex + .023), ez - .001 - .005 * i), (e * (ex + .027), ez + .003 - .008 * i)), .35), "#a8634f", .45, 2)
lage(lambda d: linie(d, kurve((-.013, mz - .0145), (0, mz - .0175), (.013, mz - .0145)), 2.0), "#b06a54", .5, 9)
[lage(lambda d: linie(d, [(e * .003, nzu - .002), (e * .0042, mz + .0085)], .7), "#bd7860", .4, 5) for e in (-1, 1)]
# pory, piegi, jasny zarost
def tupfen(d, n, fl, r0, r1):
    for _ in range(n):
        x, z = fl(); x_, y_ = px(x, z); r = (r0 + (r1 - r0) * RG.random()) * MMZ; d.ellipse([x_ - r, y_ - r, x_ + r, y_ + r], fill=int(120 + 135 * RG.random()))
lage(lambda d: tupfen(d, 2600, lambda: (RG.normal(0, .026), RG.uniform(nzu - .008, ez + .012)), .10, .24), "#c2826b", .30, .8); lage(lambda d: tupfen(d, 170, lambda: (RG.uniform(-.06, .06), RG.uniform(mz - .03, ez + .02)), .2, .5), "#b9745a", .38, 1.2)
bartfl = lambda: next(q for q in iter(lambda: (RG.uniform(-.062, .062), RG.uniform(mz - .052, nzu - .003)), None) if q[1] < mz - .010 or abs(q[0]) > .032 or q[1] > mz + .010); lage(lambda d: tupfen(d, 5200, bartfl, .10, .20), "#8c6a52", .42, .7)
for x, z, r in ((.055, .2505, .75), (.0217, .2326, .5), (-.030, .2230, .4), (.041, .2010, .45), (-.012, .1700, .4)): lage(lambda d: d.ellipse([px(x, z)[0] - r * MMZ, px(x, z)[1] - r * MMZ, px(x, z)[0] + r * MMZ, px(x, z)[1] + r * MMZ], fill=255), "#7a4634", .8, 1)
# tatuaż-dłoń na policzku, pismo na skroni
def hand_t(d):
    cx, cz = -ex - .0175, ez - .0255; P_ = lambda a, b: (cx + a * .001, cz + b * .001)
    d.polygon([px(*P_(a, b)) for a, b in ((-2.6, -1), (-2.9, 2), (2.6, 2.2), (2.8, -1), (1.6, -4), (-1.4, -4))], fill=255)
    for a0, b0, a1, b1 in ((-2.3, 1.5, -3.3, 6.4), (-.8, 2, -1.1, 8), (.8, 2, 1.0, 7.7), (2.1, 1.6, 3.0, 6.0), (-2.4, -1.5, -5.0, 1.6)): linie(d, [P_(a0, b0), P_(a1, b1)], 1.25)
lage(hand_t, "#2f6f86", .95, 1.3)
def schlaefe(d):
    for i in range(5):
        z = ez + .024 - .0085 * i; linie(d, [(-.0635 + .0022 * math.sin(t * 9 + i * 2) - .0006 * i, z - .008 * t) for t in np.linspace(0, 1, 26)], .6); linie(d, kurve((-.066, z), (-.057, z - .003), (-.0645, z - .007)), .45)
lage(schlaefe, "#4a6b7c", .85, 1.0)
# szyja: gotyk, cień, liście, cyfry
FT = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/georgiab.ttf") if os.path.exists(p)); sz = lambda th, z: ((.5 + th / (2 * PI)) * TW, (1 - (z - Z0) / (Z1 - Z0)) * TH)
def frak(d, off=0, f=255):  # gruba gotycka tablica liter: pionowe łamane belki
    G = {"S": ((0, 6, 3, 7), (0, 4, 0, 6), (0, 4, 3, 3), (3, 1, 3, 3), (0, 0, 3, 1)), "T": ((0, 6.4, 4, 6.8), (2, .4, 2, 6.4), (2, .3, 3.4, 1)), "A": ((0, .2, 0, 5.4), (0, 5.4, 2, 7), (2, 7, 3, 6), (3, 0, 3, 6), (0, 3, 3, 3.4)), "D": ((0, .4, 0, 6.6), (0, 6.6, 2.4, 6.2), (2.4, 6.2, 3.2, 4), (3.2, 1.4, 3.2, 4), (0, .4, 3.2, 1.4))}
    for n, c in enumerate("STADT"):
        for x0, y0, x1, y1 in G[c]:
            a, b = sz(-.80 + n * .335 + x0 * .066, .1255 + y0 * .0046), sz(-.80 + n * .335 + x1 * .066, .1255 + y1 * .0046); w_ = (1.9 if abs(x1 - x0) < .5 else 1.25) * MMZ * 1.6 + off; L_ = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6; ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
            q = w_ / 2; d.polygon([(a[0] - ux * q * 1.5, a[1] - uy * q * 1.5), (a[0] - uy * q, a[1] + ux * q), (b[0] - uy * q, b[1] + ux * q), (b[0] + ux * q * 1.5, b[1] + uy * q * 1.5), (b[0] + uy * q, b[1] - ux * q), (a[0] + uy * q, a[1] - ux * q)], fill=f)
lage(lambda d: frak(d, 16), "#6d6a6a", .55, 9); lage(frak, "#161c20", .97, 1.1); lage(lambda d: [d.line([sz(-.92 + 1.84 * i / 60, .1235 + .036 * (i % 2)), sz(-.90 + 1.84 * i / 60, .1255 + .034 * (i % 2))], fill=200, width=4) for i in range(61)], "#3b4348", .5, 2)
def lorbeer(d):
    for e in (-1, 1):
        for i in range(17):
            t = i / 16; th, z = e * (.10 + 1.25 * t), .097 + .036 * t ** 1.6; a_ = math.atan2(.9 * t ** .6 + .15, e)
            for s in (-1, 1): x0, y0 = sz(th, z); b_ = a_ + s * .62 * e; l_ = 7.2 * MMZ; vx, vy = math.cos(b_) * l_, -math.sin(b_) * l_; d.polygon([(x0, y0), (x0 + vx * .5 - vy * .2, y0 + vy * .5 + vx * .2), (x0 + vx, y0 + vy), (x0 + vx * .5 + vy * .2, y0 + vy * .5 - vx * .2)], fill=255)
        d.line([sz(e * (.10 + 1.25 * t), .097 + .036 * t ** 1.6) for t in np.linspace(0, 1, 40)], fill=255, width=int(.8 * MMZ))
lage(lorbeer, "#222b30", .92, 1.1); lage(lambda d: d.text(sz(0, .088), "XII · XXIX", fill=255, font=ImageFont.truetype(FT, int(6.5 * MMZ)), anchor="mm"), "#2a3338", .9, 1)
hin = Image.new("L", (TW, TH), 0); d_ = ImageDraw.Draw(hin)   # tył szyi i boki: ornament
for i in range(46): th = 1.02 + (2 * PI - 2.04) * RG.random(); z = RG.uniform(.09, .165); x0, y0 = sz(((th + PI) % (2 * PI)) - PI, z); r = RG.uniform(4, 9) * MMZ; d_.arc([x0 - r, y0 - r, x0 + r, y0 + r], RG.uniform(0, 180), RG.uniform(200, 360), fill=230, width=int(1.1 * MMZ)); d_.polygon([(x0, y0 - r * .5), (x0 + r * .35, y0), (x0, y0 + r * .5), (x0 - r * .2, y0)], fill=210)
a = np.asarray(hin.filter(ImageFilter.GaussianBlur(1.1)), np.float32)[..., None] / 255; bild_ = bild_ * (1 - a * .8 * (1 - np.array([.16, .2, .23], np.float32)))
bild_ = np.clip(bild_, 0, 1); IMG = os.path.join(os.path.dirname(HIER), "..", "out", "monte", "haut_tex.png"); os.makedirs(os.path.dirname(IMG), exist_ok=True); Image.fromarray((bild_ * 255).astype(np.uint8)).save(IMG)
u_ = kopf.data.uv_layers["UV"]; lo = np.empty(len(kopf.data.loops), int); kopf.data.loops.foreach_get("vertex_index", lo); pv = np.empty(len(kopf.data.vertices) * 3); kopf.data.vertices.foreach_get("co", pv); pv = pv.reshape(-1, 3) / 25 + NULL; U_, W_ = uvp(pv[:, 0], pv[:, 1], pv[:, 2]); u_.data.foreach_set("uv", np.c_[U_[lo], W_[lo]].ravel())
uu = np.empty(len(lo) * 2); u_.data.foreach_get("uv", uu); uu = uu.reshape(-1, 2)
for p in kopf.data.polygons:
    i_ = list(p.loop_indices); q = uu[i_, 0]
    if q.max() - q.min() > .5: uu[i_, 0] = np.where(q < .5, q + 1, q)
u_.data.foreach_set("uv", uu.ravel()); mt = kopf.data.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.abspath(IMG)); ti.image.pack(); LN.new(ti.outputs[0], b.inputs["Base Color"]); HAUTTEX = ti
def haut_mix():  # do Cycles: tekstura × kolor wierzchołków
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; m_ = N.new("ShaderNodeVectorMath"); m_.operation = "MULTIPLY"; LN.new(ti.outputs[0], m_.inputs[0]); LN.new(a.outputs[0], m_.inputs[1]); LN.new(m_.outputs[0], b.inputs["Base Color"])
