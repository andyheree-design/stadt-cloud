# E14: figurka Montego do filmu (wewnątrz monte14.py, argument „held”) → public/stadt/w14/monte_kopf.glb, monte_koerper.glb, monte_glieder.glb, monte.json
# Metry, stopy na z = 0, przód −y (w filmie +z), wysokość z czapką 1,8 m. Ręce i nogi = rurki z linią środkową w monte.json: Held14.tsx wygina je co klatkę.
# Miary są zdejmowane z gotowej siatki (podłoga, barki, szyja, usta, czapka, brwi), a ręce powstają przez ponowne wywołanie aermel()/hand() z monte_kappe.py: zmiana wyglądu nie wymaga zmian tutaj.
import json, re; from mathutils import Matrix
QK = open(os.path.join(HIER, "monte_kappe.py"), encoding="utf-8").read().splitlines(); QM = open(os.path.join(HIER, "monte_marke.py"), encoding="utf-8").read().splitlines()
zahlen = lambda t: [np.array(q, float) if isinstance(q, tuple) else q for q in eval(t, globals())]
def aufruf(zeile, fn): i = zeile.index(fn + "(") + len(fn); t = 0; j = next(j for j in range(i, len(zeile)) if (t := t + (zeile[j] == "(") - (zeile[j] == ")")) == 0); return zahlen(zeile[i:j + 1])   # argumenty wywołania z tekstu źródła
def block(quelle, anfang): i = next((i for i, z in enumerate(quelle) if z.startswith(anfang)), None); assert i is not None, "eksport: brak w źródle: " + anfang; j = i + 1; j = next((k for k in range(i + 1, len(quelle)) if quelle[k] and not quelle[k].startswith(" ")), len(quelle)); return "\n".join(quelle[i:j])
ORIG = [(aufruf(z, "aermel"), aufruf(z, "hand")) for z in QK if z.startswith("aermel((")]; ORIG.sort(key=lambda q: q[0][0][0]); assert len(ORIG) == 2 and ORIG[0][0][0][0] < 0 < ORIG[1][0][0][0], "eksport: w monte_kappe mają być dwa wywołania aermel(...); hand(...)"
TEILE = {"haut": "kopf", "zahn": "kopf", "schlund": "kopf", "auge": "kopf", "kappe": "kopf", "knopf": "kopf", "druck_kappe": "kopf", "haar": "haar", "wimpern": "haar", "braue0": "haar", "braue1": "haar", "hoodie": "koerper", "stoff": "koerper", "band": "koerper", "tasche": "koerper", "kette": "koerper", "druck_brust": "koerper", "aermel": "arm", "haende": "arm", "ring": "arm", "druck_arm": "arm", "hosen": "bein", "schuhe": "bein", "druck_bein": "bein"}
fehlt = [k for k in TEILE if k not in {o.name.split(".")[0] for o in S.collection.objects}]; assert not fehlt, f"eksport: brak części {fehlt}"; nm = {**{o.name.split(".")[0]: o for o in S.collection.objects if o.type == "MESH"}, **{k: nm[k] for k in nm}}
ZB = float(re.search(r'"boden", \[\(-?[\d.]+, -?[\d.]+, (-[\d.]+)\)', open(os.path.join(HIER, "monte_bild.py"), encoding="utf-8").read()).group(1)) / 25 + float(NULL[2]); MK_ = 1.8 / (HK - ZB); YC = float(np.mean([p[1] for r_ in ("bein0", "bein1") for p in ROHRE[r_][0]])); W14 = os.path.join(os.path.dirname(OUT), "w14"); os.makedirs(W14, exist_ok=True); [os.remove(os.path.join(W14, q)) for q in os.listdir(W14) if q.startswith("monte")]; NV = np.array([0, YC, ZB])
met = lambda p: ((np.asarray(p, float) - NV) * MK_); film = lambda p: [round(float(q), 5) for q in (p[0], p[2], -p[1])]   # rzeźba → metry (osie Blendera) → osie filmu
vorne = B[(AX < .02) & (B[:, 1] < -.09)]; KINN = float(vorne[vorne[:, 1] < vorne[:, 1].min() + .035][:, 2].min()); KRAG = float(np.mean(kr_[:, 2])); KRAG = min(KRAG, KINN - .035); KANTE = zf(-.09); HALSY = float(np.mean(B[np.abs(B[:, 2] - (KRAG + KINN) / 2) < .004][:, 1])); print("MIARY broda", round(KINN, 4), "kołnierz", round(KRAG, 4), "czapka", round(KANTE, 4), "szyja y", round(HALSY, 4), "podłoga", round(ZB, 4), "środek y", round(YC, 4))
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
q = alles(OR + dl); r_ = max(v_.co.length for v_ in nm["auge"].data.vertices) / 25
for a_ in auge:
    v0 = q - a_; ab = np.linalg.norm(v0, axis=1); nah = (k_ > .02) & (ab < r_ + .0016) & (v0[:, 1] < .002); aus_ = (NO * v0).sum(1) > 0; soll = np.where(aus_, r_ + .0016, r_ + .0007); q[nah] = a_ + v0[nah] * (np.maximum(ab, soll) / np.maximum(ab, 1e-6))[nah][:, None]
haut.shape_key_add(name="lidzu").data.foreach_set("co", met(q + rand)[ZU].astype(np.float32).ravel()); LIDWEG = float(LW.max() * 1.16 * MK_)
print("KLUCZE", [k.name for k in haut.data.shape_keys.key_blocks], "WYS", round(MK_, 4))
# tekstura skóry w trzech wycinkach 1024 (umowa: ≤ 1024 px): twarz i szyja gęsto z przodu, reszta rzadko
quell = np.asarray(Image.open(IMG).convert("RGB"), np.float32); FA, FB = (.85, 1.75, KINN - .010, KANTE + .032), (.55, 2.95, Z0, KINN + .006)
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
    i_ = list(p.loop_indices); th = (uq[i_, 0] - .5) * 2 * PI; z = Z0 + uq[i_, 1] * (Z1 - Z0); tm, zm = np.abs(th).max(), z.mean(); r = 1 if z.max() < FB[3] - .0025 and zm < KINN - .002 and tm < 2.85 else 0 if zm >= KINN - .005 and z.min() > FA[2] + .0005 and z.max() < FA[3] - .001 and tm < 1.70 else 2; p.material_index = r; zahl[r] += 1
    F_ = (FA, FB)[r] if r < 2 else None; un[i_, 0] = hin(th, F_) if F_ else uq[i_, 0]; un[i_, 1] = (z - F_[2]) / (F_[3] - F_[2]) if F_ else (z - .07) / .33
ul.data.foreach_set("uv", un.ravel()); print("SKORA wycinki", zahl)
for k, wo_ in TEILE.items(): nimm(k) if wo_ in ("kopf", "haar") and k not in ("haut", "auge") else None
am = nm["auge"].data.copy(); am.transform(Matrix.Scale(MK_ / 25, 4)); neu("auge", am)
W = []   # włosy pod czapką: widać je tylko, gdy ją zdejmie
for i in RNG.choice(oben_, 6500): vo_ = float(ss(np.array([-Y[i]]), .02, .1)[0]); kl_ = noise.noise(Vector((X[i] * 70, Y[i] * 70, 3))); k2_ = noise.noise(Vector((X[i] * 140, Y[i] * 140, 9))); W.append((B[i] - NO[i] * .0008 + np.array([RR.random() - .5, RR.random() - .5, 0]) * .0032, NO[i] * (.42 + .2 * RR.random()) + np.array([X[i] * 2 + kl_ * .7 + (RR.random() - .5) * .35, -.75 * vo_ + .25 * (1 - vo_) + k2_ * .4, .22]), (kl_ * .3, -.1, -.45), (.0062 + .0038 * vo_) * (.6 + .7 * RR.random()), .00048, lin(RR.choice(("#6d5b48", "#7f6b55", "#59493a", "#94805f", "#665544")))))
ho_ = straehnen(W, "haar_oben"); m = ho_.data.copy(); m.transform(TM); neu("haar_oben", m)
# ── tułów
for k, wo_ in TEILE.items(): nimm(k) if wo_ == "koerper" else None
# ── ręce w pozie wyjściowej (prosto w bok), każda rurka osobno; linie środkowe do wyginania w filmie
class Rec(Netz):
    def __init__(s): Netz.__init__(s); s.T = []
    def rohr(s, pts, rad, col, n=16, kappen=True): a, b = len(s.P), len(s.F); Netz.rohr(s, pts, rad, col, n, kappen); s.T.append(([tuple(p) for p in pts], s.P[a:], [[i - a for i in f] for f in s.F[b:]], s.K[a:]))
NAGEL, AUFARM = block(QK, "for q, auf, vorn, r_ in NAG"), block(QM, "for nm_, (k, r) in ROHRE.items()")
ALT, VORN = dict(ROHRE), vorn; INFO = {"arme": [], "beine": []}; TEILE_H = ["ballen", "f0", "f1", "f2", "f3", "daumen"]
def setz(name, P, F, K, ort): m0 = netz("t_" + name, np.array(P), F, np.array(K)).data.copy(); m0.transform(TM); [v_.co.__isub__(Vector(ort)) for v_ in m0.vertices]; return neu(name, m0, ort)
for s_, e in enumerate((-1, 1)):
    (os_, oe_, oh_), hd0 = ORIG[s_]; sch = np.array(os_); L1, L2, LG = [float(np.linalg.norm(a - b)) for a, b in ((oe_, os_), (oh_, oe_), (hd0[0], oh_))]; d = np.array((e * .86, 0, -.51)); d /= np.linalg.norm(d); ort = met(sch); vo = np.array((0, 1., 0)); qu = np.cross(vo, d) * (1 if e < 0 else -1); c_ = sch + d * (L1 + L2 + LG)
    AR, HD, NAG = Rec(), Rec(), []; aermel(sch, sch + d * L1, sch + d * (L1 + L2)); hand(c_, d, qu, vo, False, e); nr_ = len(HD.T); q_ = list(NAG); exec(NAGEL); vorn = VORN; assert nr_ >= 6 and len(HD.T) > nr_, "eksport: hand() ma dawać śródręcze, 4 palce, kciuk i paznokcie"
    lok = lambda T: [[[round(float((np.array(p) - c_) @ b_) * MK_, 5) for b_ in (d, qu, vo)] for p in t[0]] for t in T[:6]]; offen = lok(HD.T); linie_ = [film(met(p) - ort) for p in AR.T[0][0]]
    for t, k in zip(AR.T, ("aermel", "bund")): setz(f"arm{s_}_{k}", *t[1:], ort)
    for t, k in zip(HD.T, TEILE_H + [f"extra{i}" for i in range(nr_ - 6)] + [f"nagel{i}" for i in range(len(HD.T) - nr_)]): setz(f"arm{s_}_{k}", *t[1:], ort)
    naegel = [TEILE_H[next(i for i, t in enumerate(HD.T[:6]) if np.allclose(t[0][-1], q[0][-1] if isinstance(q[0], list) else q[-1]))] for q in q_]
    AR2, HD2 = AR, HD; AR, HD, NAG = Rec(), Rec(), []; hand(c_, d, qu, vo, True, e); zeig_ = lok(HD.T); INFO["arme"].append({"schulter": film(ort), "auf": film(d), "quer": film(qu), "vorn": film(vo), "hand": film(met(c_) - ort), "linie": linie_, "offen": offen, "zeig": zeig_, "naegel": naegel})
    vor_, alle_ = set(S.collection.objects), dict(ROHRE); arm_ = ROHRE[f"arm{s_}"]; ROHRE.clear(); ROHRE[f"arm{s_}"] = arm_; exec(AUFARM); ROHRE.update(alle_); vorn = VORN   # napisy na rękawie: ten sam kod co w monte_marke, na rękawie w pozie wyjściowej
    for i, o in enumerate([o for o in S.collection.objects if o not in vor_]): m = o.data.copy(); m.transform(TM); [v_.co.__isub__(Vector(ort)) for v_ in m.vertices]; neu(f"arm{s_}_druck{i or ''}", m, ort)
ROHRE.clear(); ROHRE.update(ALT)
# sygnet i inne ozdoby dłoni (też nowe, których tu nie wymieniono): pierwotna dłoń z monte_kappe → układ dłoni (auf, quer, vorn) → dłoń wyjściowa
def an_hand(o, s_, name):
    e = (-1, 1)[s_]; (os_, oe_, oh_), hd0 = ORIG[s_]; hc = hd0[0]; ha, hq, hv = [q / np.linalg.norm(q) for q in hd0[1:4]]; m = o.data.copy(); p_ = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", p_); p_ = p_.reshape(-1, 3) / 25 + NULL - hc; p_ = np.c_[p_ @ ha, p_ @ hq, p_ @ hv]; d = np.array((e * .86, 0, -.51)); d /= np.linalg.norm(d); vo = np.array((0, 1., 0)); qu = np.cross(vo, d) * (1 if e < 0 else -1); L_ = sum(float(np.linalg.norm(a - b)) for a, b in ((oe_, os_), (oh_, oe_), (hc, oh_)))
    p_ = (d * L_ + p_[:, :1] * d + p_[:, 1:2] * qu + p_[:, 2:] * vo) * MK_; m.vertices.foreach_set("co", p_.astype(np.float32).ravel()); m.update(); neu(name, m, met(os_))
mitte = lambda o: np.mean([tuple(v_.co) for v_ in o.data.vertices], 0) / 25 + NULL
an_hand(nm["ring"], int(mitte(nm["ring"])[0] > 0), f"arm{int(mitte(nm['ring'])[0] > 0)}_ring")
for k, o in list(nm.items()):   # nowe części od innych skryptów: przy nadgarstku → do dłoni, nad kołnierzem → głowa, poniżej bioder → noga, reszta → tułów
    if k in TEILE or not o.data or o.type != "MESH" or k.startswith("t_") or k.startswith("H_") or k == "haar_oben": continue
    c = mitte(o); w_h = [float(np.linalg.norm(c - q[1][0])) for q in ORIG]; art_ = "arm" if min(w_h) < .06 else "haar" if c[2] > KINN - .01 else "bein" if c[2] < -.06 else "koerper"; print("NOWA CZESC", k, "->", art_)
    if art_ == "arm": an_hand(o, int(np.argmin(w_h)), f"arm{int(np.argmin(w_h))}_{k}")
    elif art_ == "bein": TEILE[k] = "bein"
    else: nimm(k); TEILE[k] = art_
# ── nogi i buty (podeszwa płaska na ziemi)
for s_, e in enumerate((-1, 1)):
    k_, r_ = ROHRE[f"bein{s_}"]; hu = met(np.array(k_[0])); sc_ = np.array([tuple(v_.co) for v_ in nm["schuhe"].data.vertices if v_.co.x * e > 0]) / 25 + NULL; hz_ = min(v_.co.z for v_ in nm["hosen"].data.vertices) / 25 + NULL[2]; fu = met(np.array((k_[-1][0], k_[-1][1], hz_))); INFO["beine"].append({"huefte": film(hu), "fuss": film(fu), "linie": [film(met(np.array(p)) - hu) for p in list(k_) + [np.array((k_[-1][0], k_[-1][1], hz_))]]}); s1 = lambda c: c.x * e > 0
    teil(nm["hosen"].data, s1, f"bein{s_}_hose", hu); o = teil(nm["schuhe"].data, s1, f"bein{s_}_schuh", fu)
    for v_ in o.data.vertices: v_.co.z = max(v_.co.z, -fu[2] + .0005 * (v_.co.z + fu[2] < -.02))
[teil(nm[k].data, (lambda c, e=e: c.x * e > 0), f"bein{s_}_{'druck' if k == 'druck_bein' else k}", met(np.array(ROHRE[f"bein{s_}"][0][0]))) for k, wo_ in TEILE.items() if wo_ == "bein" and k not in ("hosen", "schuhe") for s_, e in enumerate((-1, 1)) if any(v_.co.x * e > 0 for v_ in nm[k].data.vertices)]
INFO.update({"lidweg": round(LIDWEG, 4), "augen": [film(met(a)) for a in auge], "hals": film(met((0, HALSY, (KRAG + KINN) / 2))), "halsZ": [round(float(met((0, 0, z))[2]), 4) for z in (KRAG, KINN)], "mund": film(met((0, float(vorne[:, 1].min()), mz))), "seite": film(met((float(B[np.abs(B[:, 2] - KANTE) < .006][:, 0].max()), 0, KANTE))), "handversatz": round(LG * MK_, 4), "kappe": film(met((0, SY, float(zf(-.09))))), "denko": round(float(met((0, 0, HK))[2]), 4), "brauen": [film(met(B[KD.find((e * .037, -.12, BRZ))[1]])) for e in (-1, 1)], "schirm": [film(met(np.array(q) / 25 + NULL)) for q in S["schirm"]], "hueft": film(met((0, YC, float(np.mean([ROHRE[q][0][0][2] for q in ("bein0", "bein1")])) - .010))), "schirmrand": film(met(max((np.array(q) for q in PK[b0:b0 + NB * MB]), key=lambda q: -q[0] - 1.5 * q[1] )))})
def raus(datei, namen):
    bpy.ops.object.select_all(action="DESELECT"); ob = [EX_[k] for k in namen]; [setattr(o.data, "name", k) for o, k in zip(ob, namen)]; [o.data.uv_layers.remove(o.data.uv_layers[0]) for o, k in zip(ob, namen) if k != "haut" and "druck" not in k for _ in range(len(o.data.uv_layers))]
    for o, k in zip(ob, namen): o.name = k + "_"; o.select_set(True)
    bpy.context.view_layer.objects.active = ob[0]; p = os.path.join(W14, datei + ".glb"); bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_yup=True, export_vertex_color="ACTIVE", export_animations=False, export_morph=True, export_morph_normal=True); print("MODELL", datei, os.path.getsize(p) // 1024, "kB", len(namen), "części")
# brwi z włosów jadą dokładnie tak jak skóra pod nimi: przesunięcie [wewnątrz, na zewnątrz] w pionie i w przód dla każdego klucza
kb_ = haut.data.shape_keys.key_blocks; gr_ = np.array([tuple(q.co) for q in kb_["Basis"].data]); bv_ = np.array([tuple(v_.co) for v_ in EX_["braue1"].data.vertices])[::7]; NQ = KDTree(len(gr_)); [NQ.insert(q, i) for i, q in enumerate(gr_)]; NQ.balance(); xs_ = np.quantile(bv_[:, 0], (.3, .7)); wz_ = [np.array(sorted({NQ.find(q)[1] for q in t})) for t in (bv_[bv_[:, 0] < xs_[0]], bv_[bv_[:, 0] > xs_[1]])]; wg_ = {}
for k in kb_:
    if k.name != "Basis": D_ = np.array([tuple(q.co) for q in k.data]) - gr_; wg_[k.name] = [round(float(np.median(D_[w_][:, a_])) * v_, 5) for a_, v_ in ((2, 1), (1, -1)) for w_ in wz_]
INFO["brauenweg"] = wg_; INFO["brauenbreite"] = round(float(np.mean(gr_[wz_[1]][:, 0]) - np.mean(gr_[wz_[0]][:, 0])), 4); print("BRAUEN", INFO["brauenbreite"], wg_); assert abs(wg_["boese"][0]) > 1e-4, "eksport: brwi nie ruszają się z kluczem boese"
raus("monte_kopf", ["haut", "auge"] + [k for k, w_o in TEILE.items() if w_o == "kopf" and k not in ("haut", "auge")]); raus("monte_haar", ["haar_oben"] + [k for k, w_o in TEILE.items() if w_o == "haar"]); raus("monte_koerper", [k for k, w_o in TEILE.items() if w_o == "koerper"]); raus("monte_glieder", [k for k in EX_ if k.startswith(("arm", "bein"))]); json.dump(INFO, open(os.path.join(W14, "monte.json"), "w"))
print("HELD", {k: v for k, v in INFO.items() if k not in ("arme", "beine")}, "naegel", INFO["arme"][0]["naegel"], INFO["arme"][1]["naegel"])
