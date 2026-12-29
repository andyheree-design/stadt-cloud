# E14: figurka Montego do filmu (wewnątrz monte14.py, argument „held”) → public/stadt/w14/monte_kopf.glb, monte_koerper.glb, monte_glieder.glb, monte.json
# Metry, stopy na z = 0, przód −y (w filmie +z), wysokość z czapką 1,8 m. Ręce i nogi = rurki z linią środkową w monte.json: Held14.tsx wygina je co klatkę.
import json; from mathutils import Matrix
ZB = -11.62 / 25 + float(NULL[2]); MK_ = 1.8 / (HK - ZB); YC = .006; W14 = os.path.join(os.path.dirname(OUT), "w14"); os.makedirs(W14, exist_ok=True); NV = np.array([0, YC, ZB])
met = lambda p: ((np.asarray(p, float) - NV) * MK_); film = lambda p: [round(float(q), 5) for q in (p[0], p[2], -p[1])]   # rzeźba → metry (osie Blendera) → osie filmu
TM = Matrix.Translation(Vector(met(NULL))) @ Matrix.Scale(MK_ / 25, 4); EX_ = {}
def neu(name, m, ort=(0, 0, 0)): o = bpy.data.objects.new("H_" + name, m); S.collection.objects.link(o); o.location = ort; EX_[name] = o; return o
def nimm(name, src=None): m = nm[src or name].data.copy(); m.transform(TM, shape_keys=True); return neu(name, m)
def teil(m0, maske, name, ort):  # kopia siatki tylko z trójkątami, których środek spełnia warunek; współrzędne względem ort
    import bmesh; m = m0.copy(); m.transform(TM); q = bmesh.new(); q.from_mesh(m); bmesh.ops.delete(q, geom=[f for f in q.faces if not maske(f.calc_center_median())], context="FACES"); bmesh.ops.translate(q, verts=q.verts, vec=-Vector(ort)); q.to_mesh(m); q.free(); return neu(name, m, ort)
# ── głowa: klucze z monte14 + cztery tylko do mowy (auf, rund, breit, wach); powieki w mowie zostają w spoczynku
def spitz(p): x, y, z = p.T; d = np.zeros_like(p); w = np.exp(-((x / .021) ** 2 + ((z - LIP) / .0125) ** 2)) * ss(-y, .088, .112); d[:, 1] = -.0048 * w; return d
MEHR = {"auf": (lambda p: kiefer(p, 13) + oben(p, .0046) + ecken(p, -.0005, .0008), RUHE), "rund": (lambda p: kiefer(p, 2.5) + ecken(p, -.0085, 0) + spitz(p), RUHE), "breit": (lambda p: kiefer(p, 1) + oben(p, .0022) + ecken(p, .0070, .0030), RUHE), "wach": (lambda p: braue(p, .003, .0045), .12)}
exec(next(z.strip() for z in open(os.path.join(HIER, "monte14.py"), encoding="utf-8") if z.strip().startswith("import json; w_ =")))   # form() czyta w_, q_, C_ w chwili wywołania, a monte_kappe je nadpisuje
globals().pop("KA", None)   # KN i KA nadpisuje monte_kappe: glatt() liczy je od nowa
haut = nimm("haut"); grund = np.empty(len(haut.data.vertices) * 3); nm["haut"].data.shape_keys.key_blocks["Basis"].data.foreach_get("co", grund); grund = grund.reshape(-1, 3) / 25 + NULL; KQ = KDTree(n); [KQ.insert(p, i) for i, p in enumerate(B + rand)]; KQ.balance(); wo = [KQ.find(p) for p in grund]; ZU = np.array([w[1] for w in wo]); assert max(w[2] for w in wo) < 1e-5, "eksport: wierzchołki głowy nie pasują"
for k, (g, l_) in MEHR.items(): q = met(alles(ruhe(O) - lid(O, RUHE) + lid(O, l_) + glatt(g(O))) + rand)[ZU]; haut.shape_key_add(name=k).data.foreach_set("co", q.astype(np.float32).ravel())
# powieka domknięta naprawdę (klucz „zu” z rzeźby zostawia szparę): brzegi szpary z promieni, górna powieka jedzie po gałce do dolnej
OR = ruhe(O); RT = BVHTree.FromPolygons([Vector(p) for p in OR], f); LX = np.linspace(EX - .021, EX + .021, 43); LO, LU = [], []
for x in LX:
    zz = np.arange(EZ - .016, EZ + .014, .0003); yy = np.array([(lambda h: h[0].y if h[0] is not None else 9.)(RT.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0)))) for z in zz]); kante = np.where(np.abs(np.diff(yy)) > .0022)[0]; offen_ = zz[kante[0] + 1:kante[-1] + 1] if len(kante) > 1 else zz[:0]; LO.append(offen_.max() if len(offen_) > 2 else np.nan); LU.append(offen_.min() if len(offen_) > 2 else np.nan)
LO, LU = np.array(LO), np.array(LU); ok_ = ~np.isnan(LO); assert ok_.sum() > 15, "eksport: nie widać szpary oka"; LW = np.where(ok_, LO - LU, 0); LM = np.interp(LX, LX[ok_], ((LO + LU) / 2)[ok_]); LOx = np.interp(LX, LX[ok_], LO[ok_]); LW = np.convolve(np.pad(LW, 2, mode="edge"), np.ones(5) / 5, "valid"); print("LID prof", [(round(float(x - EX), 4), round(float(a - EZ), 4), round(float(b - EZ), 4)) for x, a, b in zip(LX[::3], LU[::3], LO[::3])]); print("LID szpara", round(float(LW.max()), 4), "szer", round(float(LX[ok_][-1] - LX[ok_][0]), 4))
ax_, z_ = np.abs(OR[:, 0]), OR[:, 2]; wg, zm_, zo_ = [np.interp(ax_, LX, q, left=l, right=l) for q, l in ((LW, 0), (LM, 9), (LOx, 9))]; k_ = ss(z_, zm_ - .0004, zm_ + .0004) * ss(z_, zo_ + .0150, zo_ + .0010) * ss(-O[:, 1], .078, .088); dl = np.zeros_like(O); dl[:, 2] = -(wg + .0012) * k_ * (wg > 0)
q = alles(OR + dl); r_ = .0147 * 1.0
for a_ in auge:
    v0 = q - a_; ab = np.linalg.norm(v0, axis=1); nah = (k_ > .02) & (ab < r_ + .0016) & (v0[:, 1] < .002); aus_ = (NO * v0).sum(1) > 0; soll = np.where(aus_, r_ + .0016, r_ + .0007); q[nah] = a_ + v0[nah] * (np.maximum(ab, soll) / np.maximum(ab, 1e-6))[nah][:, None]
haut.shape_key_add(name="lidzu").data.foreach_set("co", met(q + rand)[ZU].astype(np.float32).ravel()); LIDWEG = float(LW.max() * 1.16 * MK_)
print("KLUCZE", [k.name for k in haut.data.shape_keys.key_blocks], "WYS", round(MK_, 4))
# tekstura skóry w trzech wycinkach 1024 (umowa: ≤ 1024 px): twarz i szyja gęsto z przodu, reszta rzadko
quell = np.asarray(Image.open(IMG).convert("RGB"), np.float32); FA, FB = (.85, 1.75, .143, .340), (.55, 2.95, .070, .158)
def abtast(th, z):  # kąt, wysokość (tablice) → kolor, dwuliniowo
    x = ((.5 + th / (2 * PI)) * TW - .5) % TW; y = np.clip((1 - (z - Z0) / (Z1 - Z0)) * TH - .5, 0, TH - 1.001); x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[..., None], (y - y0)[..., None]; x1 = (x0 + 1) % TW; return (quell[y0, x0 % TW] * (1 - fx) + quell[y0, x1] * fx) * (1 - fy) + (quell[y0 + 1, x0 % TW] * (1 - fx) + quell[y0 + 1, x1] * fx) * fy
def kachel(name, thf, z0, z1, g=1024, ub=3):
    a = (np.arange(g * ub) + .5) / (g * ub); out = np.zeros((g, g, 3), np.float32)
    for r in range(g): zz = z0 + (z1 - z0) * (1 - (r + (np.arange(ub) + .5) / ub) / g); tt, zz = np.meshgrid(thf(a), zz); out[r] = abtast(tt, zz).reshape(ub, g, ub, 3).mean((0, 2))
    f = os.path.join(TD, name + ".png"); Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(f); m = bpy.data.materials.new(name); m.use_nodes = True; N, LN = m.node_tree.nodes, m.node_tree.links; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(f)); t.image.pack(); LN.new(t.outputs[0], next(q for q in N if q.type == "BSDF_PRINCIPLED").inputs["Base Color"]); return m
hin = lambda th, F: .5 + .5 * np.sin(F[0] * th) / math.sin(F[0] * F[1]); her = lambda F: (lambda u: np.arcsin((2 * u - 1) * math.sin(F[0] * F[1])) / F[0])
MA = [kachel("haut_a", her(FA), *FA[2:]), kachel("haut_b", her(FB), *FB[2:]), kachel("haut_c", lambda u: (u - .5) * 2 * PI, .07, .40)]; hm = haut.data; hm.materials.clear(); [hm.materials.append(m) for m in MA]
ul = hm.uv_layers["UV"]; uq = np.empty(len(hm.loops) * 2); ul.data.foreach_get("uv", uq); uq = uq.reshape(-1, 2); un = uq.copy(); zahl = [0, 0, 0]
for p in hm.polygons:
    i_ = list(p.loop_indices); th = (uq[i_, 0] - .5) * 2 * PI; z = Z0 + uq[i_, 1] * (Z1 - Z0); tm, zm = np.abs(th).max(), z.mean(); r = 1 if z.max() < .1555 and zm < .150 and tm < 2.85 else 0 if zm >= .147 and z.min() > .1435 and z.max() < .339 and tm < 1.70 else 2; p.material_index = r; zahl[r] += 1
    F_ = (FA, FB)[r] if r < 2 else None; un[i_, 0] = hin(th, F_) if F_ else uq[i_, 0]; un[i_, 1] = (z - F_[2]) / (F_[3] - F_[2]) if F_ else (z - .07) / .33
ul.data.foreach_set("uv", un.ravel()); print("SKORA wycinki", zahl)
for k in ("zahn", "schlund", "haar", "wimpern", "braue0", "braue1", "kappe", "knopf", "druck_kappe"): nimm(k)
am = nm["auge"].data.copy(); am.transform(Matrix.Scale(MK_ / 25, 4)); neu("auge", am)
W = []   # włosy pod czapką: widać je tylko, gdy ją zdejmie
for i in RNG.choice(oben_, 6500): vo_ = float(ss(np.array([-Y[i]]), .02, .1)[0]); kl_ = noise.noise(Vector((X[i] * 70, Y[i] * 70, 3))); k2_ = noise.noise(Vector((X[i] * 140, Y[i] * 140, 9))); W.append((B[i] - NO[i] * .0008 + np.array([RR.random() - .5, RR.random() - .5, 0]) * .0032, NO[i] * (.42 + .2 * RR.random()) + np.array([X[i] * 2 + kl_ * .7 + (RR.random() - .5) * .35, -.75 * vo_ + .25 * (1 - vo_) + k2_ * .4, .22]), (kl_ * .3, -.1, -.45), (.0062 + .0038 * vo_) * (.6 + .7 * RR.random()), .00048, lin(RR.choice(("#6d5b48", "#7f6b55", "#59493a", "#94805f", "#665544")))))
ho_ = straehnen(W, "haar_oben"); m = ho_.data.copy(); m.transform(TM); neu("haar_oben", m)
# ── tułów
for k in ("hoodie", "stoff", "band", "tasche", "kette", "druck_brust"): nimm(k)
# ── ręce w pozie wyjściowej (prosto w bok), każda rurka osobno; linie środkowe do wyginania w filmie
class Rec(Netz):
    def __init__(s): Netz.__init__(s); s.T = []
    def rohr(s, pts, rad, col, n=16, kappen=True): a, b = len(s.P), len(s.F); Netz.rohr(s, pts, rad, col, n, kappen); s.T.append(([tuple(p) for p in pts], s.P[a:], [[i - a for i in f] for f in s.F[b:]], s.K[a:]))
QK = open(os.path.join(HIER, "monte_kappe.py"), encoding="utf-8").read().splitlines(); NAGEL = next(z for i, z in enumerate(QK) if z.startswith("for q, auf, vorn, r_ in NAG")); i_ = QK.index(NAGEL); NAGEL = "\n".join([NAGEL] + ([q for q in [QK[i_ + 1]] if q.startswith("    ")]))
ALT, VORN = dict(ROHRE), vorn; INFO = {"arme": [], "beine": []}; TEILE_H = ["ballen", "f0", "f1", "f2", "f3", "daumen"]
def setz(name, P, F, K, ort): m0 = netz("t_" + name, np.array(P), F, np.array(K)).data.copy(); m0.transform(TM); [v_.co.__isub__(Vector(ort)) for v_ in m0.vertices]; return neu(name, m0, ort)
RING0 = None
for s_, e in enumerate((-1, 1)):
    sch = np.array((e * .088, .008, .078)); d = np.array((e * .86, 0, -.51)); d /= np.linalg.norm(d); ort = met(sch); vo = np.array((0, 1., 0)); qu = np.cross(vo, d) * (1 if e < 0 else -1); c_ = sch + d * .168
    AR, HD, NAG = Rec(), Rec(), []; aermel(sch, sch + d * .082, sch + d * .163); hand(c_, d, qu, vo, False, e); nr_ = len(HD.T); q_ = list(NAG); exec(NAGEL); vorn = VORN
    lok = lambda T: [[[round(float((np.array(p) - c_) @ b_) * MK_, 5) for b_ in (d, qu, vo)] for p in t[0]] for t in T[:6]]; offen = lok(HD.T); linie_ = [film(met(p) - ort) for p in AR.T[0][0]]
    for t, k in zip(AR.T, ("aermel", "bund")): setz(f"arm{s_}_{k}", *t[1:], ort)
    for t, k in zip(HD.T, TEILE_H + [f"nagel{i}" for i in range(9)]): setz(f"arm{s_}_{k}", *t[1:], ort)
    naegel = [TEILE_H[next(i for i, t in enumerate(HD.T[:6]) if np.allclose(t[0][-1], q[0][-1] if isinstance(q[0], list) else q[-1]))] for q in q_]
    AR2, HD2 = AR, HD; AR, HD, NAG = Rec(), Rec(), []; hand(c_, d, qu, vo, True, e); zeig_ = lok(HD.T); INFO["arme"].append({"schulter": film(ort), "auf": film(d), "quer": film(qu), "vorn": film(vo), "hand": film(met(c_) - ort), "linie": linie_, "offen": offen, "zeig": zeig_, "naegel": naegel})
    if e > 0:   # napis na rękawie
        k_, r_ = ROHRE["arm1"]; n0 = len(DRUCK); o = aufdruck("druck_arm", zeile("GET ON MY LVL"), am_rohr(k_, r_, (.35, -.90, .30), .95, .14, .86, .0016), 90, 16); m = o.data.copy(); m.transform(TM); [v_.co.__isub__(Vector(ort)) for v_ in m.vertices]; neu("arm1_druck", m, ort)
ROHRE.clear(); ROHRE.update(ALT)
# sygnet: pierwotna dłoń z monte_kappe → układ dłoni (auf, quer, vorn)
z_ = next(z for z in QK if z.startswith("aermel((-.088")); a_ = z_[z_.index("hand(") + 4:]; hc, ha, hq, hv = [np.array(q, float) for q in eval(a_)[:4]]; ha, hq, hv = [q / np.linalg.norm(q) for q in (ha, hq, hv)]; m = nm["ring"].data.copy(); p_ = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", p_); p_ = p_.reshape(-1, 3) / 25 + NULL - hc; p_ = np.c_[p_ @ ha, p_ @ hq, p_ @ hv] * MK_
sch = np.array((-.088, .008, .078)); d = np.array((-.86, 0, -.51)); d /= np.linalg.norm(d); vo = np.array((0, 1., 0)); qu = np.cross(vo, d); p_ = (d * .168 * MK_ + p_[:, :1] * d + p_[:, 1:2] * qu + p_[:, 2:] * vo); m.vertices.foreach_set("co", p_.astype(np.float32).ravel()); m.update(); neu("arm0_ring", m, met(sch))
# ── nogi i buty (podeszwa płaska na ziemi)
for s_, e in enumerate((-1, 1)):
    k_, r_ = ROHRE[f"bein{s_}"]; hu = met(np.array(k_[0])); fu = met(np.array((e * .058, .006, -.158))); INFO["beine"].append({"huefte": film(hu), "fuss": film(fu), "linie": [film(met(np.array(p)) - hu) for p in list(k_) + [np.array((e * .056, .006, -.158))]]}); s1 = lambda c: c.x * e > 0
    teil(nm["hosen"].data, s1, f"bein{s_}_hose", hu); o = teil(nm["schuhe"].data, s1, f"bein{s_}_schuh", fu)
    for v_ in o.data.vertices: v_.co.z = max(v_.co.z, -fu[2] + .0005 * (v_.co.z + fu[2] < -.02))
teil(nm["druck_bein"].data, lambda c: True, "bein0_druck", met(np.array(ROHRE["bein0"][0][0])))
INFO.update({"lidweg": round(LIDWEG, 4), "augen": [film(met(a)) for a in auge], "hals": film(met((0, .012, .130))), "halsZ": [round(float(met((0, 0, z))[2]), 4) for z in (.098, .152)], "kappe": film(met((0, SY, float(zf(-.09))))), "denko": round(float(met((0, 0, HK))[2]), 4), "brauen": [film(met(B[KD.find((e * .037, -.12, BRZ))[1]])) for e in (-1, 1)], "schirm": [film(met(np.array(q) / 25 + NULL)) for q in S["schirm"]], "hueft": film(met((0, .006, -.055)))}); json.dump(INFO, open(os.path.join(W14, "monte.json"), "w"))
def raus(datei, namen):
    bpy.ops.object.select_all(action="DESELECT"); ob = [EX_[k] for k in namen]; [setattr(o.data, "name", k) for o, k in zip(ob, namen)]; [o.data.uv_layers.remove(o.data.uv_layers[0]) for o, k in zip(ob, namen) if k != "haut" and "druck" not in k for _ in range(len(o.data.uv_layers))]
    for o, k in zip(ob, namen): o.name = k + "_"; o.select_set(True)
    bpy.context.view_layer.objects.active = ob[0]; p = os.path.join(W14, datei + ".glb"); bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_yup=True, export_vertex_color="ACTIVE", export_animations=False, export_morph=True, export_morph_normal=True); print("MODELL", datei, os.path.getsize(p) // 1024, "kB", len(namen), "części")
kopf_ = ["haut", "zahn", "schlund", "auge", "kappe", "knopf", "druck_kappe"]; haar_ = ["haar", "haar_oben", "wimpern", "braue0", "braue1"]; rumpf_ = ["hoodie", "stoff", "band", "tasche", "kette", "druck_brust"]
raus("monte_kopf", kopf_); raus("monte_haar", haar_); raus("monte_koerper", rumpf_); raus("monte_glieder", [k for k in EX_ if k.startswith(("arm", "bein"))])
print("HELD", {k: v for k, v in INFO.items() if k not in ("arme", "beine")}, "naegel", INFO["arme"][0]["naegel"], INFO["arme"][1]["naegel"])
