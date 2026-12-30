# oczy, brwi, kolor skóry głowy i dłoni (exec na końcu monte_haut.py). 30.12, pomiar z klatek: skóra #dbb098, tęczówka oliwkowobrązowa #4f4234–#5e5040 (ciepłe światło)
import bmesh
ZIEL, ALT = lin("#cda48c"), lin("#d99f78"); LW = np.array((.2126, .7152, .0722))
def farben(o): a = o.data.color_attributes["Col"]; c = np.empty(len(o.data.vertices) * 4, np.float32); a.data.foreach_get("color", c); return c.reshape(-1, 4)
def farben_setzen(o, c): o.data.color_attributes["Col"].data.foreach_set("color", np.clip(c, 0, 1).astype(np.float32).ravel()); o.data.update()
def orte(o): p = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", p); return p.reshape(-1, 3) / 25 + NULL
# ── skóra głowy: koniec z różem i plamkami; cienie (AO, włosy) zostają
c = farben(kopf); P_ = orte(kopf); x_, y_, z_ = P_.T; rgb = c[:, :3].astype(float); L = rgb @ LW; Lz = float(ALT @ LW)
lippe = np.exp(-(((np.abs(x_) / .028) ** 6) + ((z_ - mz) / .011) ** 6)) * (y_ < -.095)
w = ss(L, .05, .17) * (1 - .92 * lippe)
rel = np.clip(L / Lz, .3, 1.15); neu = ZIEL[None, :] * rel[:, None]
brz = (ss(-y_, .08, .1) * np.exp(-((z_ - (ez + .011)) / .011) ** 4) * np.exp(-((np.abs(x_) - ex - .002) / .026) ** 6))
neu = neu * (1 - brz[:, None]) + ZIEL[None, :] * .93 * brz[:, None]
rgb = rgb * (1 - .85 * w[:, None]) + neu * .85 * w[:, None]
e_ = np.empty(len(kopf.data.edges) * 2, int); kopf.data.edges.foreach_get("vertices", e_); ea, eb = e_.reshape(-1, 2).T; grad = np.zeros(len(rgb)); np.add.at(grad, ea, 1); np.add.at(grad, eb, 1)
g_ = w * (L > .12)
for _ in range(4):
    s_ = np.zeros_like(rgb); np.add.at(s_, ea, rgb[eb]); np.add.at(s_, eb, rgb[ea]); rgb = rgb * (1 - .6 * g_[:, None]) + s_ / np.maximum(grad, 1)[:, None] * .6 * g_[:, None]
for a_ in auge:   # różowawy, wilgotny brzeg powieki
    d_ = np.linalg.norm(P_ - a_, axis=1); r_ = np.exp(-((d_ - .0142) / .0011) ** 2) * (y_ < a_[1] - .0085) * (np.abs(z_ - a_[2]) < .0085) * .5; rgb = rgb * (1 - r_[:, None]) + lin("#bd766a") * r_[:, None]
c[:, :3] = rgb; farben_setzen(kopf, c)
# ── oczy: tęczówka z włóknami, ciemna obwódka, źrenica, odblask
def augapfel2():
    r = .0136; nu, nv = 144, 130; P, K = [], []
    ds = np.concatenate([np.linspace(0, .0085, 90), np.linspace(.0085, PI * r, nv - 89)[1:]])
    for d in ds:
        th = d / r
        for j in range(nu):
            ph = 2 * PI * j / nu; p = (r * math.sin(th) * math.cos(ph), -r * math.cos(th) * (1.0 + (.05 if d < .0075 else 0)), r * math.sin(th) * math.sin(ph)); P.append(p)
            f1 = noise.noise(Vector((math.cos(ph) * 17, math.sin(ph) * 17, d * 380))); f2 = noise.noise(Vector((math.cos(ph) * 34, math.sin(ph) * 34, d * 800))); g = noise.noise(Vector((p[0] * 800, p[2] * 800, 3)))
            if d < .0029: k = lin("#060504")
            elif d < .0072:
                t = (d - .0029) / .0043; k = lin("#6b5c3c") * (1 - min(1, t * 1.8)) + lin("#56655f") * min(1, t * 2.1)
                k = k * np.clip(1 + .95 * f1 + .5 * f2, .45, 1.75)
                o_ = float(ss(np.array([d]), .0056, .0068)[0]); k = k * (1 - o_) + lin("#171d1e") * o_
                if d < .0033: k = k * .45
            else:
                k = lin("#e9e0d6") * (1 - .08 * max(0, g)); v = min(1, max(0, (d - .0085) / .006)); k = k * (1 - v * .6) + lin("#d9aea2") * v * .6
                if d < .0077: k = k * .55 + lin("#4a4a3c") * .45
                if d > .0095 and abs(f2) < .05: k = k * .75 + lin("#b9564c") * .25
            if p[1] < 0:   # odblaski okna
                for gx, gz, gr in ((-.0026, .0016, .00125), (.0023, -.0024, .00055)):
                    s_ = float(ss(np.array([math.hypot(p[0] - gx, p[2] - gz)]), gr, gr * .55)[0]); k = k * (1 - s_) + np.ones(3) * s_
            K.append(k)
    F = [[i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j] for i in range(len(ds) - 1) for j in range(nu)]; return np.array(P), F, np.clip(np.array(K), 0, 1)
def ersetze(o, neu_o):   # nowa siatka w starym obiekcie: nazwa, materiał i eksport bez zmian
    m = neu_o.data; mt = o.data.materials[0]; m.materials.clear(); m.materials.append(mt); m.uv_layers.new(name="UV"); o.data = m; bpy.data.objects.remove(neu_o)
P2, F2, K2 = augapfel2(); ersetze(augen, netz("tmp_auge", P2 + NULL, F2, K2))
# ── brwi: ciemnoblond, proste, rzadkie, na powierzchni skóry
for k_, e in enumerate((-1, 1)):
    W = []
    for i in range(430):
        t = RR.random(); x, z = BRAUE(e, t); z += (RR.random() - .5) * .0050 * (1 - .55 * t ** 1.5); h = HB.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))
        if h[0] is None: continue
        p, n_ = np.array(h[0]), np.array(h[1]); n_ = n_ if n_[1] < 0 else -n_; q = np.array([e * 1., 0, .75 - 1.0 * t + (RR.random() - .5) * .35]); q = q - n_ * float(q @ n_); q = q / np.linalg.norm(q) + n_ * .13
        W.append((p + n_ * .00022, q, tuple(n_ * -.18), (.0036 + RR.random() * .0018) * (1 - .35 * t), .00017, lin(RR.choice(("#8a6d4f", "#765a41", "#9d8160", "#81664a")))))
    stara = next(o for o in S.collection.objects if o.name.split(".")[0] == "braue" + str(k_)); ersetze(stara, straehnen(W, "tmp_braue" + str(k_)))
wi = next(o for o in S.collection.objects if o.name.split(".")[0] == "wimpern"); c = farben(wi); c[:, :3] = lin("#4a3424"); farben_setzen(wi, c)
# ── dłonie: ta sama skóra, małe wyblakłe tatuaże zamiast grubych czarnych obrączek
ho = next(o for o in S.collection.objects if o.name.split(".")[0] == "haende"); q_ = bmesh.new(); q_.from_mesh(ho.data); bmesh.ops.subdivide_edges(q_, edges=q_.edges[:], cuts=3, use_grid_fill=True); q_.to_mesh(ho.data); q_.free()
c = farben(ho); P_ = orte(ho); rgb = c[:, :3].astype(float); tinte = lin("#3b4a54")
band = np.clip(1 - np.linalg.norm(rgb - tinte, axis=1) / .22, 0, 1); nagel = np.linalg.norm(rgb - lin("#f6d8cb"), axis=1) < .06
rgb[:] = ZIEL; rgb[nagel] = lin("#dcab98")
n1 = np.array([noise.noise(Vector(p) * 420) for p in P_]); n2 = np.array([noise.noise(Vector(p) * 1000 + Vector((7, 3, 1))) for p in P_])
muster = ss(np.abs(n2), .22, .08) * ss(band, .15, .6)   # cienkie linie tam, gdzie były obrączki
for sx in (-1, 1):
    m = P_[:, 0] * sx > 0
    if m.any():
        mit = P_[m].mean(0); d_ = np.linalg.norm(P_ - mit, axis=1); muster = np.maximum(muster, m * ss(d_, .026, .012) * ss(n1, -.05, .2) * ss(np.abs(n2), .26, .1) * .9)
muster = (muster * ~nagel)[:, None] * .78; rgb = rgb * (1 - muster) + tinte * muster; c[:, :3] = rgb; farben_setzen(ho, c)
print("HAAR: oczy, brwi, skóra, dłonie; haende", len(ho.data.vertices))
