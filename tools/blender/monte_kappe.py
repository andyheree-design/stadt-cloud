# czapka (wykonywane wewnątrz monte14.py): korona z płaskim denkiem, daszek, szwy, emblemat „M”; układ rzeźby po karykaturze
BT = BVHTree.FromPolygons([Vector(p) for p in B], [list(p.vertices) for p in me.polygons]); NK = 96; SY = .012; ztop = float(B[:, 2].max()); zf = lambda y: .3145 - .016 * float(ss(np.array([y]), -.07, .07)[0])
ring = []
for i in range(NK):
    a = 2 * PI * i / NK; d = Vector((math.sin(a), -math.cos(a), 0)); y0 = -.09 * math.cos(a) + SY; h = [BT.ray_cast(Vector((0, SY, zf(y0) + dz)) + d * .4, -d)[0] for dz in (0, .008, .016)]; r = max((q - Vector((0, SY, q.z))).length for q in h if q is not None); ring.append(r * 1.035 + .0045)
ring = np.array(ring)
for _ in range(6): ring = (np.roll(ring, 1) + 2 * ring + np.roll(ring, -1)) / 4
HK = ztop + .007; PK, FK, KK = [], [], []; nz = 22; PR = [(0, 1.0), (.012, 1.012)] + [(t, (1 - t ** 9) ** (1 / 9) * (1.012 - .035 * t)) for t in np.linspace(.06, .9995, nz - 6)] + [(1.0, q) for q in (.36, .18, 0)]
for t, q in PR:
    for i in range(NK):
        a = 2 * PI * i / NK; r = ring[i] * q; x, y = r * math.sin(a), SY - r * math.cos(a); zb = zf(-.09 * math.cos(a) + SY); naht = min(abs(((a / PI * 3 + .0) % 1) - k) for k in (0, 1)); PK.append((x, y, zb + (HK - zb) * t)); KK.append(lin("#1b1c22") * (.62 if naht < .035 and q > .3 else 1.0) * (.75 if t < .02 else 1))
for k in range(len(PR) - 1): FK += [[k * NK + i, k * NK + (i + 1) % NK, (k + 1) * NK + (i + 1) % NK, (k + 1) * NK + i] for i in range(NK)]
NB, MB, LB = 41, 12, .086; b0 = len(PK)  # daszek: góra i spód
for seite in (0, 1):
    for i in range(NB):
        u = -1 + 2 * i / (NB - 1); a = u * 1.12; r = np.interp(a % (2 * PI), np.arange(NK + 1) * 2 * PI / NK, np.append(ring, ring[0])) * (.985); x0, y0 = r * math.sin(a), SY - r * math.cos(a); zb = zf(y0) + .004; lae = LB * (1 - abs(u) ** 2.6) ** .55
        for j in range(MB): s_ = j / (MB - 1); x = x0 * (1 + .05 * s_ * (1 - u * u)); y = y0 - lae * s_; PK.append((x, y, zb - .0065 * s_ ** 1.6 - .021 * u * u * (.35 + .65 * s_) - seite * .0034 * (1 if j else 0) + .0028 * math.sin(PI * s_) * (1 - u * u))); KK.append(lin("#1b1c22" if not seite else "#121317") * (.6 if (j in (4, 7, 10)) and not seite else 1))
for se in (0, 1): FK += [[b0 + se * NB * MB + i * MB + j, b0 + se * NB * MB + (i + 1) * MB + j, b0 + se * NB * MB + (i + 1) * MB + j + 1, b0 + se * NB * MB + i * MB + j + 1] for i in range(NB - 1) for j in range(MB - 1)]
FK += [[b0 + i * MB + MB - 1, b0 + (i + 1) * MB + MB - 1, b0 + NB * MB + (i + 1) * MB + MB - 1, b0 + NB * MB + i * MB + MB - 1] for i in range(NB - 1)]
netz("kappe", np.array(PK), FK, np.array(KK)); FRONT = min(p[1] for p in PK[:NK * 6]); print("KAPPE", "denko z", round(HK, 4), "promień", ring.min().round(4), ring.max().round(4), "przód", round(FRONT, 4))
tc = bpy.data.curves.new("M", "FONT"); tc.body = "M"; tc.align_x = "CENTER"; tc.align_y = "CENTER"; tc.size = 1; tc.extrude = .12; tc.bevel_depth = .035; tc.offset = .035; tob = bpy.data.objects.new("M", tc); S.collection.objects.link(tob); bpy.context.view_layer.update(); tm = bpy.data.meshes.new_from_object(tob.evaluated_get(bpy.context.evaluated_depsgraph_get())); S.collection.objects.unlink(tob)
KT = BVHTree.FromPolygons([Vector(p) for p in PK[:b0]], FK[:(len(PR) - 1) * NK]); zm = .5 * (zf(-.09) + HK) + .002; PM = []
for q in tm.vertices: X_, Z_ = q.co.x * .040, zm + q.co.y * .040; h = KT.ray_cast(Vector((X_, -.5, Z_)), Vector((0, 1, 0)))[0]; PM.append((X_, (h.y if h else FRONT) - .0012 - max(0, q.co.z + .15) * .008, Z_))
netz("emblem", np.array(PM), [list(p.vertices) for p in tm.polygons], np.tile(lin("#f4f4f2"), (len(PM), 1)), glatt=False)
# bluza: od kołnierza (kr_) do ramion i klatki, fałdy, sznurki
RI = [(0, .118, .066, .058, 0), (.10, .112, .080, .066, .004), (.28, .100, .118, .078, .008), (.55, .080, .168, .090, .012), (.8, .050, .204, .102, .014), (1, .005, .224, .110, .014), (1, -.05, .230, .114, .012), (1, -.12, .228, .114, .010), (1, -.20, .224, .112, .010)]; PH, KH = [], []; fr_ = [np.array(r_) for r_ in RI]; fine = [fr_[i] * (1 - t) + fr_[i + 1] * t for i in range(len(RI) - 1) for t in (0, .34, .67)] + [fr_[-1]]
for w_, z_, rx_, ry_, cy_ in fine:
    for i in range(NA):
        a = 2 * PI * i / NA; ca, sa = math.cos(a), math.sin(a); el = np.array([rx_ * math.copysign(abs(ca) ** .85, ca), cy_ + ry_ * math.copysign(abs(sa) ** .85, sa), z_]); q = kr_[i] * (1 - w_) + el * w_; q[2] = min(q[2], kr_[i][2]); f_ = noise.noise(Vector((q[0] * 26, q[1] * 26, q[2] * 9))) * .005 * min(1, w_ * 3) + noise.noise(Vector((q[0] * 60, q[1] * 60, q[2] * 22))) * .0018 * w_
        PH.append(q + np.array([ca, sa, 0]) * f_); KH.append(lin("#202228") * (1 + 26 * f_))
netz("hoodie", np.array(PH), [[k * NA + i, k * NA + (i + 1) % NA, (k + 1) * NA + (i + 1) % NA, (k + 1) * NA + i] for k in range(len(fine) - 1) for i in range(NA)], np.array(KH))
HT = BVHTree.FromPolygons([Vector(p) for p in PH], [[k * NA + i, k * NA + (i + 1) % NA, (k + 1) * NA + (i + 1) % NA, (k + 1) * NA + i] for k in range(len(fine) - 1) for i in range(NA)]); PS, FS, KS = [], [], []
for e in (-1, 1):
    b1 = len(PS)
    for j in range(17):
        z_ = .078 - .0062 * j; x_ = e * (.021 + .0004 * j + .001 * math.sin(j)); h = HT.ray_cast(Vector((x_, -.6, z_)), Vector((0, 1, 0)))[0]; y_ = (h.y if h else -.1) - .003; r_ = .0021 if j < 14 else .0030
        for k in range(8): b_ = 2 * PI * k / 8; PS.append((x_ + r_ * math.cos(b_), y_ + r_ * math.sin(b_), z_)); KS.append(lin("#e9e7e0" if j < 14 else "#8d8f94"))
    FS += [[b1 + j * 8 + k, b1 + j * 8 + (k + 1) % 8, b1 + (j + 1) * 8 + (k + 1) % 8, b1 + (j + 1) * 8 + k] for j in range(16) for k in range(8)]
netz("band", np.array(PS), FS, np.array(KS))
S["schirm"] = [[float(c_) for c_ in (np.array(PK[b0 + i * MB + j]) - NULL) * 25] for i in (6, 11, 16, 20, 24, 29, 34) for j in (5, 9)]; S["denko"] = float((HK - NULL[2]) * 25); S["promien"] = float(ring.min() * 25); o_ = [o for o in S.collection.objects]; assert HK > ztop, "głowa przebija czapkę"
