# nadruki (wewnątrz monte14.py, po monte_haut.py): znak GET ON MY LVL rysowany od nowa, kładziony na powierzchnię jako osobna siatka z przezroczystą teksturą
SA = os.path.join(os.environ["SCHRIFT"], "Anton-Regular.ttf"); TD = os.path.join(os.path.dirname(HIER), "..", "out", "monte")
def marke(b=1024):
    L_ = Image.new("L", (1200, 1500), 0); d = ImageDraw.Draw(L_)
    def wort(t, y, h, br, f): F_ = ImageFont.truetype(SA, 600); x0, y0, x1, y1 = F_.getbbox(t); w = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(w).text((-x0, -y0), t, fill=255, font=F_); w = w.resize((br, h), Image.LANCZOS); L_.paste(f, (600 - br // 2, y), w)
    wort("GET", 90, 560, 860, 255); d.rectangle([90, 690, 1110, 960], fill=255); wort("ON MY", 725, 200, 900, 0); wort("LVL", 1000, 420, 860, 255)
    L_ = L_.transform((1200, 1500), Image.AFFINE, (1, 0, 0, .20, 1, -120), Image.BICUBIC); L_ = L_.transform((1200, 1500), Image.AFFINE, (1, .16, -120, 0, 1, 0), Image.BICUBIC); return L_.crop(L_.getbbox())
def zeile(t):
    F_ = ImageFont.truetype(SA, 300); x0, y0, x1, y1 = F_.getbbox(t); L_ = Image.new("L", (x1 - x0 + 20, y1 - y0 + 20), 0); ImageDraw.Draw(L_).text((10 - x0, 10 - y0), t, fill=255, font=F_); return L_
def frak_z(t): F_ = ImageFont.truetype(os.path.join(os.environ["SCHRIFT"], "UnifrakturCook-Bold.ttf"), 260); x0, y0, x1, y1 = F_.getbbox(t); L_ = Image.new("L", (x1 - x0 + 20, y1 - y0 + 20), 0); ImageDraw.Draw(L_).text((10 - x0, 10 - y0), t, fill=255, font=F_); return L_
def aufdruck(name, maske_, punkt, nu=48, nv=48, farbe=(244, 244, 242), faden=False):  # punkt(u, v) → Vector w układzie rzeźby, u, v 0..1, v od dołu
    P, uv_ = [], []
    for j in range(nv + 1):
        for i in range(nu + 1): P.append(tuple(punkt(i / nu, j / nv))); uv_.append((i / nu, j / nv))
    F = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)]; o = netz(name, np.array(P), F, np.ones((len(P), 3))); m = o.data
    a = np.asarray(maske_.resize((1024, max(64, int(1024 * maske_.height / maske_.width))), Image.LANCZOS), np.float32) / 255; rgb = np.ones(a.shape + (3,), np.float32) * np.array(farbe, np.float32) / 255
    if faden: yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; rgb *= (.86 + .14 * np.sin((xx + yy * .6) * .9))[..., None]
    else: rgb *= (1 - .05 * RG.random(a.shape))[..., None]
    f = os.path.join(TD, name + ".png"); Image.fromarray((np.dstack([rgb, a]) * 255).clip(0, 255).astype(np.uint8), "RGBA").save(f)
    u_ = m.uv_layers.new(name="UV"); lo = np.empty(len(m.loops), int); m.loops.foreach_get("vertex_index", lo); u_.data.foreach_set("uv", np.array(uv_)[lo].ravel())
    mt = m.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.abspath(f)); ti.image.pack(); LN.new(ti.outputs[0], b.inputs["Base Color"]); LN.new(ti.outputs[1], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .7; DRUCK.append(name); return o
DRUCK = []; MK = marke(); FH = lambda N_: [[k * N_ + i, k * N_ + (i + 1) % N_, (k + 1) * N_ + (i + 1) % N_, (k + 1) * N_ + i] for k in range(len(fine) - 1) for i in range(N_)]
AT = BVHTree.FromPolygons([Vector(p) for p in AR.P], AR.F); OT_ = BVHTree.FromPolygons([Vector(p) for p in HO.P], HO.F)
def vorn(baum, cx, cz, br, ho, ab=.0012):
    def f(u, v): x, z = cx + (u - .5) * br, cz + (v - .5) * ho; h = baum.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]; return Vector((x, (h.y if h else -.06) - ab, z))
    return f
vh = MK.height / MK.width; aufdruck("druck_brust", MK, vorn(HT, 0, .009, .098, .074)); kb = .046; kz = zf(-.09) + .45 * (HK - zf(-.09)); aufdruck("druck_kappe", MK, vorn(KT, 0, kz, kb, kb * vh * .92, .0010), faden=True)
def am_rohr(k, rad, a0, spann, t0, t1, ab=.0011, dreh=False):  # wzdłuż rękawa/nogawki: u = wzdłuż, v = wokół
    k = [Vector(q) for q in k]; zi = Vector(a0).normalized()  # a0 = strona rękawa, na której leży napis
    def f(u, v):
        s_ = (t0 + (t1 - t0) * u) * (len(k) - 1); i = min(len(k) - 2, int(s_)); g = s_ - i; p = k[i].lerp(k[i + 1], g); t = (k[min(len(k) - 1, i + 2)] - k[max(0, i - 1)]).normalized(); q = (zi - t * zi.dot(t)).normalized(); w = q.cross(t); a = (v - .5) * spann; r = rad[i] * (1 - g) + rad[i + 1] * g + ab; return p + (q * math.cos(a) + w * math.sin(a)) * r
    return f
for nm_, (k, r) in ROHRE.items():
    if nm_ == "arm1": aufdruck("druck_arm", zeile("GET ON MY LVL"), am_rohr(k, r, (.62, -.78, .15), .95, .14, .86, .0016), 90, 16)
    if nm_ == "bein0": aufdruck("druck_bein", zeile("GET ON MY LVL"), am_rohr(k, r, (-.45, -.89, 0), .55, .30, .97, .0016), 60, 14)
o_ = [o for o in S.collection.objects]
