# czapka (wykonywane wewnątrz monte14.py): korona z płaskim denkiem, daszek, szwy, emblemat „M”; układ rzeźby po karykaturze
BT = BVHTree.FromPolygons([Vector(p) for p in B], [list(p.vertices) for p in me.polygons]); NK = 192; SY = .012; ztop = float(B[:, 2].max()); zf = lambda y: .3215 - .028 * float(ss(np.array([y]), -.07, .07)[0])
ring = []
for i in range(NK):
    a = 2 * PI * i / NK; d = Vector((math.sin(a), -math.cos(a), 0)); y0 = -.09 * math.cos(a) + SY; h = [BT.ray_cast(Vector((0, SY, zf(y0) + dz)) + d * .4, -d)[0] for dz in (0, .008, .016)]; r = max((q - Vector((0, SY, q.z))).length for q in h if q is not None); ring.append(r * 1.035 + .0052)
ring = np.array(ring)
for _ in range(6): ring = (np.roll(ring, 1) + 2 * ring + np.roll(ring, -1)) / 4
HK = ztop + .062; PK, FK, KK = [], [], []; nz = 22; PR = [(0, 1.0), (.012, 1.012)] + [(t, (1 - t ** 2.9) ** (1 / 2.9) * (1.022 - .03 * t)) for t in 1 - np.linspace(.94, 0, nz) ** 1.6]
for t, q in PR:
    for i in range(NK):
        a = 2 * PI * i / NK; r = ring[i] * q * (1 + .075 * max(0, math.cos(a)) ** 2 * math.sin(PI * min(t, .9))); x, y = r * math.sin(a), SY - r * math.cos(a); zb = zf(-.09 * math.cos(a) + SY); naht = min(abs(((a / PI * 3 + .0) % 1) - k) for k in (0, 1)); PK.append((x, y, zb + (HK - zb) * t)); KK.append(lin("#1d1e24") * (.45 if naht < .02 else 2.6 if .03 < naht < .05 else 1.0) * (.75 if t < .02 else 1))
for k in range(len(PR) - 1): FK += [[k * NK + i, k * NK + (i + 1) % NK, (k + 1) * NK + (i + 1) % NK, (k + 1) * NK + i] for i in range(NK)]
NB, MB, LB = 41, 27, .060; b0 = len(PK)  # daszek: góra i spód
for seite in (0, 1):
    for i in range(NB):
        u = -1 + 2 * i / (NB - 1); a = u * .98; r = np.interp(a % (2 * PI), np.arange(NK + 1) * 2 * PI / NK, np.append(ring, ring[0])) * (.985); x0, y0 = r * math.sin(a), SY - r * math.cos(a); zb = zf(y0) + .004; lae = LB * (1 - abs(u) ** 2.6) ** .55
        for j in range(MB): s_ = j / (MB - 1); x = x0 * (1 + .05 * s_ * (1 - u * u)); y = y0 - lae * s_; PK.append((x, y, zb - .006 * s_ ** 1.5 - .034 * u * u * (.16 + .84 * s_) - seite * .0034 * (1 if j else 0) + .0028 * math.sin(PI * s_) * (1 - u * u))); KK.append(lin("#2c2e38" if not seite else "#1d1e25") * (2.6 if j % 4 == 3 and not seite else 1))
for se in (0, 1): FK += [[b0 + se * NB * MB + i * MB + j, b0 + se * NB * MB + (i + 1) * MB + j, b0 + se * NB * MB + (i + 1) * MB + j + 1, b0 + se * NB * MB + i * MB + j + 1] for i in range(NB - 1) for j in range(MB - 1)]
FK += [[b0 + i * MB + MB - 1, b0 + (i + 1) * MB + MB - 1, b0 + NB * MB + (i + 1) * MB + MB - 1, b0 + NB * MB + i * MB + MB - 1] for i in range(NB - 1)]
netz("kappe", np.array(PK), FK, np.array(KK)); FRONT = min(p[1] for p in PK[:NK * 6]); print("KAPPE", "denko z", round(HK, 4), "promień", ring.min().round(4), ring.max().round(4), "przód", round(FRONT, 4))
KT = BVHTree.FromPolygons([Vector(p) for p in PK[:b0]], FK[:(len(PR) - 1) * NK])
# bluza: od kołnierza (kr_) do ramion i klatki, fałdy, sznurki
RI = [(0, .118, .066, .058, 0), (.18, .111, .076, .062, .004), (.5, .100, .093, .066, .006), (.85, .082, .104, .070, .008), (1, .055, .108, .072, .008), (1, .01, .110, .073, .008), (1, -.035, .110, .073, .008), (1, -.056, .106, .070, .008), (1, -.062, .100, .066, .008), (1, -.070, .096, .062, .008)]; PH, KH = [], []; fr_ = [np.array(r_) for r_ in RI]; fine = [fr_[i] * (1 - t) + fr_[i + 1] * t for i in range(len(RI) - 1) for t in (0, .34, .67)] + [fr_[-1]]
for w_, z_, rx_, ry_, cy_ in fine:
    for i in range(NA):
        a = 2 * PI * i / NA; ca, sa = math.cos(a), math.sin(a); el = np.array([rx_ * math.copysign(abs(ca) ** .85, ca), cy_ + ry_ * math.copysign(abs(sa) ** .85, sa), z_]); q = kr_[i] * (1 - w_) + el * w_; q[2] = min(q[2], kr_[i][2]); f_ = noise.noise(Vector((q[0] * 26, q[1] * 26, q[2] * 9))) * .005 * min(1, w_ * 3) + noise.noise(Vector((q[0] * 60, q[1] * 60, q[2] * 22))) * .0018 * w_
        PH.append(q + np.array([ca, sa, 0]) * f_); KH.append(lin("#282a32") * (1 + 30 * f_))
netz("hoodie", np.array(PH), [[k * NA + i, k * NA + (i + 1) % NA, (k + 1) * NA + (i + 1) % NA, (k + 1) * NA + i] for k in range(len(fine) - 1) for i in range(NA)], np.array(KH))
HT = BVHTree.FromPolygons([Vector(p) for p in PH], [[k * NA + i, k * NA + (i + 1) % NA, (k + 1) * NA + (i + 1) % NA, (k + 1) * NA + i] for k in range(len(fine) - 1) for i in range(NA)]); PS, FS, KS = [], [], []
for e in (-1, 1):
    b1 = len(PS)
    for j in range(17):
        z_ = .078 - .0030 * j; x_ = e * (.021 + .0004 * j + .001 * math.sin(j)); h = HT.ray_cast(Vector((x_, -.6, z_)), Vector((0, 1, 0)))[0]; y_ = (h.y if h else -.1) - .003; r_ = .0021 if j < 14 else .0030
        for k in range(8): b_ = 2 * PI * k / 8; PS.append((x_ + r_ * math.cos(b_), y_ + r_ * math.sin(b_), z_)); KS.append(lin("#0e0f13" if j < 14 else "#cfd3d8"))
    FS += [[b1 + j * 8 + k, b1 + j * 8 + (k + 1) % 8, b1 + (j + 1) * 8 + (k + 1) % 8, b1 + (j + 1) * 8 + k] for j in range(16) for k in range(8)]
netz("band", np.array(PS), FS, np.array(KS))
# ── figurka: rękawy, dłonie, dresy, buty, łańcuszek
class Netz:
    def __init__(s): s.P, s.F, s.K = [], [], []
    def rohr(s, pts, rad, col, n=16, kappen=True):
        pts = [Vector(p) for p in pts]; b0 = len(s.P); up = Vector((.13, .9, .3)).normalized()
        if kappen: pts = [pts[0]] + pts + [pts[-1]]; rad = [rad[0] * .02] + list(rad) + [rad[-1] * .02]; d0 = (pts[2] - pts[1]).normalized(); d1 = (pts[-2] - pts[-3]).normalized(); pts[0] = pts[0] - d0 * rad[1] * .75; pts[-1] = pts[-1] + d1 * rad[-2] * .75; pts.insert(1, pts[1] - d0 * rad[1] * .5); rad.insert(1, rad[1] * .74); pts.insert(-1, pts[-2] + d1 * rad[-2] * .5); rad.insert(-1, rad[-2] * .74)
        for i, p in enumerate(pts):
            t = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); u = (up - t * up.dot(t)).normalized(); w = t.cross(u)
            for k in range(n): a = 2 * PI * k / n; q = p + (u * math.cos(a) + w * math.sin(a)) * rad[i]; s.P.append(tuple(q)); s.K.append(lin(col(i, q) if callable(col) else col))
        s.F += [[b0 + i * n + k, b0 + i * n + (k + 1) % n, b0 + (i + 1) * n + (k + 1) % n, b0 + (i + 1) * n + k] for i in range(len(pts) - 1) for k in range(n)]
    def fertig(s, name): return netz(name, np.array(s.P), s.F, np.array(s.K))
def bogen(p, seg=8):  # gładka krzywa przez punkty (Catmull-Rom)
    p = [np.array(q, float) for q in p]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(1, len(p) - 2):
        for k in range(seg): t = k / seg; a, b, c, d = p[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [p[-2]]
AR, HD, HO, SC, KE = Netz(), Netz(), Netz(), Netz(), Netz(); HAUT = "#ecbfab"
ROHRE = {}; ARMW, BEINW = 3.6, 3.3
def aermel(sch, ell, hand):
    k = bogen([sch, ell, hand], 14); n_ = len(k); ROHRE["arm" + ("0" if sch[0] < 0 else "1")] = (k, [(.038 - .009 * i / n_) + .0011 * math.sin(i * 1.1 + 1.3 * math.sin(i * .7)) * (1 if i > 5 else .3) for i in range(n_)]); AR.rohr(k, [(.038 - .009 * i / n_) + .0011 * math.sin(i * 1.1 + 1.3 * math.sin(i * .7)) * (1 if i > 5 else .3) for i in range(n_)], "#282a32", 28); kd_ = [np.array(k[-5]) * (1 - t) + np.array(k[-1]) * t for t in np.linspace(0, 1, 7)]; AR.rohr(kd_, [.0290 + .0008 * (i % 2) - .0006 * i for i in range(7)], "#1a1b20", 40)
NAG = []
def hand(c, auf, quer, vorn, zeig, seite):  # c = nadgarstek; auf = kierunek palców, quer = ku małemu palcowi, vorn = strona wewnętrzna
    c, auf, quer, vorn = (np.array(q, float) for q in (c, auf, quer, vorn)); m_ = c + auf * .026; HD.rohr([c, c + auf * .010, c + auf * .024, c + auf * .040], [.0150, .0185, .0215, .0190], HAUT, 28)
    for f in range(4):
        b_ = c + auf * .042 + quer * (-.0165 + .0108 * f); L_ = (.030, .034, .031, .025)[f]
        pts = [b_, b_ + auf * L_ * .5, b_ + auf * L_] if (f == 0 or not zeig) else [b_, b_ + auf * .012 + vorn * .010, b_ + auf * .002 + vorn * .021]
        if not zeig: pts = [b_, b_ + auf * L_ * .5 + vorn * .004, b_ + auf * L_ * .85 + vorn * .013]
        q = bogen(pts, 5); NAG.append((q, auf, vorn, .0062)) if not (zeig and f) else None; HD.rohr(q, [.0070 - .0009 * i / len(q) for i in range(len(q))], lambda i, p, f=f: "#3b4a54" if i in (5, 6) and f in (1, 2) else HAUT, 20)
    d_ = c + auf * .018 - quer * .017; HD.rohr(bogen([d_, d_ - quer * .010 + auf * .012 + vorn * .006, d_ - quer * (.004 if zeig else .012) + auf * .026 + vorn * .014], 5), [.0078] * 11, HAUT, 20)
aermel((-.088, .008, .078), (-.150, -.020, .030), (-.158, -.070, .092)); hand((-.158, -.071, .096), (.05, -.05, 1), (-1, 0, .05), (0, -1, -.05), True, -1)
aermel((.088, .008, .078), (.150, .004, .010), (.150, -.040, -.038)); hand((.150, -.042, -.044), (-.05, -.30, -.95), (.93, .25, -.12), (-.25, .93, -.10), False, 1)
for e in (-1, 1): k = bogen([(e * .050, .008, -.045), (e * .054, .004, -.095), (e * .056, .006, -.152)], 10); ROHRE["bein" + ("0" if e < 0 else "1")] = (k, [.054 - .016 * i / len(k) + .0014 * math.sin(i * .9 + e) for i in range(len(k))]); HO.rohr(k, [.054 - .016 * i / len(k) + .0014 * math.sin(i * .9 + e) for i in range(len(k))], "#1c1d23", 20); HO.rohr([(e * .056, .006, -.151), (e * .056, .006, -.158)], [.0375, .0365], "#24262d", 20)
for e in (-1, 1): SC.rohr([(e * .058, .030, -.166), (e * .058, .004, -.164), (e * .060, -.034, -.170), (e * .061, -.052, -.173)], [.024, .029, .026, .021], lambda i, q: "#f3f3f0" if q[1] > -.030 else "#dfe1e4", 32); SC.rohr([(e * .058, .032, -.184), (e * .058, .004, -.184), (e * .060, -.036, -.184), (e * .061, -.056, -.184)], [.0265, .0315, .0295, .0235], "#23252c", 32)
SB = BVHTree.FromPolygons([Vector(p) for p in SC.P], SC.F)
for e in (-1, 1):   # sznurowadła, język, pasek z boku
    for j in range(5):
        y_ = -.018 - .0072 * j; b_ = .0125 - .0008 * j; z_ = []
        for t in np.linspace(-1, 1, 9): h = SB.ray_cast(Vector((e * .0595 + t * b_, y_ - .002 * abs(t), 0)), Vector((0, 0, -1)))[0]; z_.append((e * .0595 + t * b_, y_ - .002 * abs(t), (h.z if h else -.15) + .0008))
        SC.rohr(z_, [.0017] * 9, "#15161b", 8)
for q, auf, vorn, r_ in NAG:   # paznokcie
    p = np.array(q[-1]); ri = p - np.array(q[-3]); ri = ri / np.linalg.norm(ri); r0 = -vorn - ri * float(np.dot(-vorn, ri)); r0 = r0 / np.linalg.norm(r0); HD.rohr([p + r0 * .0036 - ri * .003, p + r0 * .0034 + ri * .0036], [.0036, .0033], "#f6d8cb", 14)
KN = Netz(); KN.rohr([(0, SY, HK - .001), (0, SY, HK + .0015)], [.0055, .0045], "#24262d", 20)   # guzik i oczka wentylacyjne
KB = BVHTree.FromPolygons([Vector(p) for p in PK[:b0]], FK[:(len(PR) - 1) * NK])
for a in [2 * PI * (i + .5) / 6 for i in range(6)]:
    d_ = Vector((math.sin(a), -math.cos(a), .55)).normalized(); h, n_ = KB.ray_cast(Vector((0, SY, HK - .055)) + d_ * .4, -d_)[:2]
    if h: n_ = n_ if n_.dot(d_) > 0 else -n_; t_ = n_.cross(Vector((0, 0, 1))).normalized(); s_ = n_.cross(t_); KN.rohr([tuple(h + n_ * .0004 + (t_ * math.cos(w) + s_ * math.sin(w)) * .0028) for w in np.linspace(0, 2 * PI, 15)], [.0008] * 15, "#3a3d47", 8, False)
KN.fertig("knopf"); TP = Netz(); TB = []   # kieszeń kangurka: płat nad brzuchem z obszytą krawędzią
HT0 = BVHTree.FromPolygons([Vector(p) for p in PH], [[k * NA + i, k * NA + (i + 1) % NA, (k + 1) * NA + (i + 1) % NA, (k + 1) * NA + i] for k in range(len(fine) - 1) for i in range(NA)])
def tk(u, v): z = -.068 + .032 * v; b_ = .066 - .026 * max(0, v - .25) / .75; x = (2 * u - 1) * b_; h = HT0.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0]; return (x, (h.y if h else -.06) - (.0030 if 0 < u < 1 and v < 1 else .0002), z)
for j in range(13):
    for i in range(29): TP.P.append(tk(i / 28, j / 12)); TP.K.append(lin("#3a3d47") if (i in (1, 2, 26, 27) or j in (11,)) else lin("#282a32"))
TP.F = [[j * 29 + i, j * 29 + i + 1, (j + 1) * 29 + i + 1, (j + 1) * 29 + i] for j in range(12) for i in range(28)]; TP.fertig("tasche")
UB = BVHTree.FromPolygons([Vector(p) for p in PH] + [Vector(p) for p in B], [[k * NA + i, k * NA + (i + 1) % NA, (k + 1) * NA + (i + 1) % NA, (k + 1) * NA + i] for k in range(len(fine) - 1) for i in range(NA)] + [[len(PH) + v_ for v_ in p.vertices] for p in me.polygons])
kt = []
for i in range(61): t = i / 60; x_ = -.054 + .108 * t; z_ = .070 + .055 * abs(2 * t - 1) ** 1.5; h = UB.ray_cast(Vector((x_, -.6, z_)), Vector((0, 1, 0)))[0]; kt.append((x_, (h.y if h else -.06) - .0032, z_))
KE.rohr(kt, [.0020 + .0012 * (i % 2) for i in range(61)], "#d5d9de", 8); q = kt[30]; KE.rohr([(0, q[1] - .001, q[2] - .004), (0, q[1] - .002, q[2] - .024)], [.0002, .0002], "#dfe3e8", 6)
RIN = Netz(); rc = np.array((-.158, -.071, .096)) + np.array((.05, -.05, 1)) * .046 + np.array((-1, 0, .05)) * (-.0165 + .0108); RIN.rohr([rc + np.array((0, 0, -.0022)), rc + np.array((0, 0, .0022))], [.0082, .0082], "#d9dde2", 16); RIN.rohr([rc + np.array((0, -.0072, 0)), rc + np.array((0, -.0098, 0))], [.0058, .0052], "#d9dde2", 4); RIN.rohr([rc + np.array((0, -.0098, 0)), rc + np.array((0, -.0108, 0))], [.0040, .0036], "#08080a", 4); RIN.fertig("ring"); hd_ = AR.fertig("aermel"); HD.fertig("haende"); HO.fertig("hosen"); SC.fertig("schuhe"); KE.fertig("kette"); S["schirm"] = [[float(c_) for c_ in (np.array(PK[b0 + i * MB + j]) - NULL) * 25] for i, j in ((12, 15), (16, 19), (24, 19), (28, 15), (20, 15))]; S["denko"] = float((HK - NULL[2]) * 25); S["promien"] = float(ring.min() * 25); o_ = [o for o in S.collection.objects]; assert HK > ztop, "głowa przebija czapkę"
