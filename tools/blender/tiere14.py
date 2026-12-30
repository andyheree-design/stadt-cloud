# Zając i jeż do „Hase und Igel” (E14) → wynik/hase14.glb, igel14.glb + arkusz wynik/tiere.png (4 strony).
# Układ jak w three.js: metry, y w górę, przód +z, stopy na y=0, lewa strona zwierzaka = +x.
# Węzły (początek = staw): koerper{kopf{ohr_l,ohr_r}, arm_l, arm_r, schwanz, kolce}, bein_l, bein_r.
import math, os, random
import bpy
from mathutils import Vector as V, Matrix

PI = math.pi
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1.0,)
def hsh(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1
def misch(a, b, u): u = max(0, min(1, u)); return tuple(x + (y - x) * u for x, y in zip(a, b))

NODES = {}
MATS = [("fell", .78), ("glanz", .16), ("stoff", .9), ("oko", .04), ("metal", .28)]
SIERSC = []  # powierzchnie pod futro: (węzeł, pierwsza ściana, ostatnia, kierunek włosa)
def node(n, pivot, parent=None): NODES[n] = dict(p=V(pivot), par=parent, v=[], c=[], f=[], m=[])
def add(n, verts, faces, cols, mat="fell", fu=None):
    d = NODES[n]; o = len(d["v"])
    if fu is not None: SIERSC.append((n, len(d["f"]), len(d["f"]) + len(faces), fu))
    d["v"] += [V(v) for v in verts]; d["c"] += cols
    d["f"] += [[o + i for i in f] for f in faces]; d["m"] += [[m for m, _ in MATS].index(mat)] * len(faces)

def ell(n, c, r, f, mat="fell", nu=28, nv=18, e=1.0, rot=(0, 0, 0), fu=None):  # elipsoida; f = kolor albo fun(dir, pkt)
    nu, nv = int(nu * 1.6), int(nv * 1.6)
    R = Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[0], 3, "X")
    pw = lambda x: math.copysign(abs(x) ** e, x)
    D = [V((0, -1, 0))]
    for j in range(1, nv):
        a = -PI / 2 + PI * j / nv
        for i in range(nu):
            b = 2 * PI * i / nu; D.append(V((pw(math.cos(a)) * pw(math.sin(b)), pw(math.sin(a)), pw(math.cos(a)) * pw(math.cos(b)))))
    D.append(V((0, 1, 0)))
    P = [V(c) + R @ V((d.x * r[0], d.y * r[1], d.z * r[2])) for d in D]
    id_ = lambda j, i: 1 + (j - 1) * nu + i % nu
    F = [[0, id_(1, i + 1), id_(1, i)] for i in range(nu)]
    F += [[id_(j, i), id_(j, i + 1), id_(j + 1, i + 1), id_(j + 1, i)] for j in range(1, nv - 1) for i in range(nu)]
    F += [[id_(nv - 1, i), id_(nv - 1, i + 1), len(D) - 1] for i in range(nu)]
    add(n, P, F, [f(d, p) if callable(f) else lin(f) for d, p in zip(D, P)], mat, fu)

def rura(n, pts, rad, f, mat="fell", k=10, fu=None):  # rura o zmiennym promieniu, zaokrąglone końce
    k = max(k + 4, int(k * 1.6)); P = [V(p) for p in pts]; R = rad if isinstance(rad, (list, tuple)) else [rad] * len(P)
    T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
    S = [(P[0] - T[0] * R[0] * .9, R[0] * .45, T[0]), (P[0] - T[0] * R[0] * .55, R[0] * .84, T[0])] + list(zip(P, R, T)) + [(P[-1] + T[-1] * R[-1] * .55, R[-1] * .84, T[-1]), (P[-1] + T[-1] * R[-1] * .9, R[-1] * .45, T[-1])]
    a = T[0].orthogonal().normalized(); v = []
    for p, r, t in S:
        a = (a - t * a.dot(t)).normalized(); b = t.cross(a)
        v += [p + (a * math.cos(2 * PI * i / k) + b * math.sin(2 * PI * i / k)) * r for i in range(k)]
    F = [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(len(S) - 1) for i in range(k)]
    F += [list(range(k))[::-1], [(len(S) - 1) * k + i for i in range(k)]]
    add(n, v, F, [lin(f)] * len(v), mat, fu)

def kolec(n, p, d, L, r, ciemny, jasny, k=6):  # kolec: ciemna nasada, jasny czubek
    p, d = V(p), V(d).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); v, c = [], []
    S = ((-.08, 1.0, ciemny), (.30, .76, ciemny), (.56, .54, ciemny), (.68, .42, jasny), (.86, .22, jasny))
    for u, q, kol in S:
        v += [p + d * L * u + (a * math.cos(2 * PI * i / k) + b * math.sin(2 * PI * i / k)) * r * q for i in range(k)]; c += [lin(kol)] * k
    v.append(p + d * L); c.append(lin(jasny)); m = len(S) - 1
    F = [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(m) for i in range(k)]
    F += [[m * k + i, m * k + (i + 1) % k, (m + 1) * k] for i in range(k)]
    add(n, v, F, c)

def futro(gestosc, dl, omin, seed=7):  # krótkie futro: tysiące włosków o kolorze skóry pod nimi
    rnd = random.Random(seed); ile = 0
    for n, f0, f1, flow in SIERSC:
        d = NODES[n]; faces = d["f"][f0:f1]; V_, C_ = d["v"], d["c"]; tri = []
        for f in faces:
            for i in range(1, len(f) - 1):
                A, B_, C = V_[f[0]], V_[f[i]], V_[f[i + 1]]; nr = (B_ - A).cross(C - A); pole = nr.length / 2
                if pole > 1e-9: tri.append((pole, A, B_, C, nr.normalized(), C_[f[0]], C_[f[i]], C_[f[i + 1]]))
        if not tri: continue
        wagi = [t[0] for t in tri]; N = int(sum(wagi) * gestosc); v, c, F = [], [], []
        for t in rnd.choices(tri, weights=wagi, k=N):
            _, A, B_, C, nr, ca, cb, cc = t; u, w = rnd.random(), rnd.random()
            if u + w > 1: u, w = 1 - u, 1 - w
            p = A + (B_ - A) * u + (C - A) * w
            if p.y < .03 or omin(n, p): continue
            fl = flow(p) if callable(flow) else V(flow); tg = fl - nr * fl.dot(nr)
            tg = tg.normalized() if tg.length > 1e-6 else nr.orthogonal().normalized()
            k = (tg + nr * .55 + V((rnd.random() - .5, rnd.random() - .5, rnd.random() - .5)) * .5).normalized()
            a = k.orthogonal().normalized(); b = k.cross(a); L = dl * (.7 + .6 * rnd.random()); q = dl * .16; o = len(v)
            v += [p + (a * math.cos(2 * PI * i / 3) + b * math.sin(2 * PI * i / 3)) * q - nr * .001 for i in range(3)] + [p + k * L]
            kol = tuple(ca[i] + (cb[i] - ca[i]) * u + (cc[i] - ca[i]) * w for i in range(4)); j = .86 + .22 * rnd.random()
            jas = lambda x: tuple(min(1, y * x) for y in kol[:3]) + (1.0,)
            c += [jas(j * .95)] * 3 + [jas(j * 1.18)]; F += [[o, o + 1, o + 3], [o + 1, o + 2, o + 3], [o + 2, o, o + 3]]; ile += 1
        add(n, v, F, c)
    SIERSC.clear(); print("włoski:", ile)

def na_elipsie(c, r, x, y, off):  # punkt na przedzie elipsoidy
    q = 1 - ((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2
    return V((x, y, c[2] + r[2] * math.sqrt(max(.02, q)) + off))

def numer(n, c, r, y0, w, h, cyfra, ramka):  # numer startowy przyklejony do brzucha
    N = 28; v = []
    for j in range(N + 1):
        t = -1 + 2 * j / N
        for i in range(N + 1):
            s = -1 + 2 * i / N; v.append(na_elipsie(c, r, s * w * (1 - .06 * t ** 8), y0 + t * h * (1 - .06 * s ** 8), .012))
    F = [[j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i] for j in range(N) for i in range(N)]
    add(n, v, F, [lin("#fffdf4" if (k // (N + 1) + k % (N + 1)) % 2 else "#e9e4d4") for k in range(len(v))], "stoff")
    def linia(P, q, f, off):
        pts = []
        for (ax, ay), (bx, by) in zip(P, P[1:]):
            pts += [na_elipsie(c, r, (ax + (bx - ax) * i / 6) * w, y0 + (ay + (by - ay) * i / 6) * h, off) for i in range(6)]
        pts.append(na_elipsie(c, r, P[-1][0] * w, y0 + P[-1][1] * h, off)); rura(n, pts, q, f, "stoff", 8)
    linia([(-.96, -.96), (.96, -.96), (.96, .96), (-.96, .96), (-.96, -.96)], .007, ramka, .014)
    for bok in range(4):  # przeszycie
        for i in range(12):
            pkt = []
            for u in (i + .2, i + .7):
                q = -.84 + 1.68 * u / 12; x, y = ((q, -.84), (.84, q), (-q, .84), (-.84, -q))[bok]; pkt.append(na_elipsie(c, r, x * w, y0 + y * h, .014))
            rura(n, pkt, .0021, "#8d8779", "stoff", 4)
    for ex in (-.84, .84):  # agrafki
        for ey in (-.84, .84):
            P = lambda dx, dy, o: na_elipsie(c, r, ex * w + dx, y0 + ey * h + dy, o)
            rura(n, [P(-.014, .004, .016), P(-.004, .007, .026), P(.012, .004, .022), P(.016, -.002, .019), P(.012, -.006, .022), P(-.014, .002, .017)], .0024, "#cfd6e0", "metal", 6)
    if cyfra == 1:
        linia([(-.32, .28), (.08, .66), (.08, -.60)], .016, "#15161d", .022); linia([(-.28, -.62), (.42, -.62)], .014, "#15161d", .022)
    else:
        linia([(-.40, .30), (-.30, .56), (-.05, .68), (.24, .60), (.38, .36), (.28, .10), (-.40, -.62), (.44, -.62)], .016, "#15161d", .022)

def oko(n, x, y, z, a, teczowka):
    ell(n, (x, y, z), (a, a * 1.22, a * .62), "#fdfbf6", "oko", 26, 18)
    promien = lambda d, p: misch(lin(teczowka), lin("#e3a04a"), max(0, -d.y) * .75 + .22 * max(0, math.sin(math.atan2(d.y, d.x) * 23)) if d.x * d.x + d.y * d.y < .8 else -1)
    ell(n, (x * .97, y - a * .08, z + a * .42), (a * .68, a * .84, a * .34), promien, "oko", 40, 24)
    ell(n, (x * .96, y - a * .08, z + a * .66), (a * .42, a * .54, a * .18), "#0d0a0e", "oko", 18, 12)
    ell(n, (x * .96 + a * .2, y + a * .24, z + a * .82), (a * .2, a * .22, a * .08), "#ffffff", "glanz", 12, 8)
    ell(n, (x * .96 - a * .16, y - a * .36, z + a * .82), (a * .09, a * .09, a * .05), "#ffffff", "glanz", 8, 6)

# ───────── zając ─────────
def hase():
    FUTRO, KREM, CIEMNY, ROZ, CZERW = "#b9763c", "#fff1d8", "#7a4722", "#ff9d9a", "#e02d32"
    node("koerper", (0, .30, 0)); node("kopf", (0, .58, .02), "koerper"); node("schwanz", (0, .34, -.13), "koerper")
    for s, e in (("l", 1), ("r", -1)):
        node("ohr_" + s, (e * .07, .88, 0), "kopf"); node("arm_" + s, (e * .15, .53, 0), "koerper"); node("bein_" + s, (e * .09, .30, -.02))
    c, r = (0, .42, 0), (.165, .20, .145)
    brzuch = lambda d, p: misch(lin(FUTRO), lin(KREM), (1.05 - math.hypot(p.x / .125, (p.y - .40) / .18)) * 5) if p.z > 0 else lin(FUTRO)
    ell("koerper", c, r, brzuch, nu=44, nv=30, fu=(0, -1, -.25))
    numer("koerper", c, r, .425, .092, .082, 1, CZERW)
    hc, hr = (0, .735, .02), (.19, .175, .17)
    ell("kopf", hc, hr, lambda d, p: misch(lin(FUTRO), lin(KREM), (1.0 - math.hypot(p.x / .14, (p.y - .665) / .085)) * 4) if p.z > .05 else lin(FUTRO), nu=44, nv=30, fu=lambda p: p - V((0, .70, .24)))
    for e in (-1, 1):
        oko("kopf", e * .074, .775, .165, .046, "#6b3a17")
        rura("kopf", [(e * .035, .838, .180), (e * .075, .853, .175), (e * .120, .836, .150)], [.006, .009, .006], CIEMNY, k=8)
        ell("kopf", (e * .040, .682, .172), (.056, .045, .045), KREM, fu=lambda p, e=e: p - V((0, .70, .24)))  # poduszki pyszczka
        ell("kopf", (e * .128, .700, .142), (.033, .024, .018), "#f58d7c", rot=(0, e * .7, 0))
        for i in range(3):
            y = .712 - i * .022
            rura("kopf", [(e * .055, y - .012, .212), (e * .140, y - .004 + (1 - i) * .008, .212), (e * .245, y - .012 + (1 - i) * .035, .165)], [.0034, .0028, .0018], "#fffaf0", "glanz", 6)
        for i in range(3): ell("kopf", (e * (.030 + .016 * i), .694 - .012 * (i % 2), .214 - .003 * i), (.0032,) * 3, CIEMNY, nu=8, nv=6)
        ell("kopf", (e * .019, .627, .188), (.018, .030, .010), "#ffffff", "glanz", e=.45)  # zęby
    rura("kopf", [(-.045, .652, .192), (-.022, .641, .204), (0, .657, .212), (.022, .641, .204), (.045, .652, .192)], .0045, "#5a2a1c", k=8)
    ell("kopf", (0, .722, .212), (.030, .021, .020), "#f2657a", "glanz")
    rura("kopf", [(0, .708, .220), (0, .668, .216)], .004, "#5a2a1c", k=6)
    def opaska(dy, q, f, off):
        pts = []
        for i in range(145):
            a = 2 * PI * i / 144; y = .852 - .735 + .012 * math.cos(a) + dy; k = math.sqrt(1 - (y / hr[1]) ** 2)
            pts.append((math.sin(a) * (hr[0] * k + off), .735 + y, .02 + math.cos(a) * (hr[2] * k + off)))
        rura("kopf", pts, [q * (1 + (.09 if i % 2 else -.05)) for i in range(len(pts))], f, "stoff", 10)
    opaska(0, .020, CZERW, .002); opaska(0, .0065, "#ffffff", .019)
    for dx in (-.02, .02): rura("kopf", [(dx * .5, .85, -.135), (dx * 2.2, .80, -.19), (dx * 3.4, .735, -.205)], [.012, .013, .008], CZERW, "stoff")
    for i in range(3): kolec("kopf", ((i - 1) * .026, .895, .045), ((i - 1) * .35, 1, .55), .07 - .01 * abs(i - 1), .022, FUTRO, "#d29456", 7)  # grzywka
    for s, e in (("l", 1), ("r", -1)):
        n = "ohr_" + s; rz = -e * .17
        q = lambda dy, dz=0: (e * .07 + e * math.sin(.17) * dy, .88 + math.cos(.17) * dy, dz)
        ell(n, q(.205), (.060, .225, .034), lambda d, p: misch(lin(FUTRO), lin("#4a2a18"), (d.y - .78) * 7), rot=(0, 0, rz), nu=28, nv=28, fu=(0, 1, 0))
        ell(n, q(.195, .027), (.036, .175, .015), ROZ, rot=(0, 0, rz), nu=20, nv=24)
        a = "arm_" + s
        rura(a, [(e * .148, .525, 0), (e * .215, .440, .005), (e * .222, .385, .095)], [.050, .040, .034], FUTRO, fu=(0, -1, 0))
        rura(a, [(e * .2205, .400, .070), (e * .2215, .390, .087)], .041, CZERW, "stoff", 14)
        ell(a, (e * .224, .372, .125), (.044, .042, .050), KREM, fu=(0, -.3, 1))
        for i in (-1, 0, 1): ell(a, (e * .224 + i * .024, .362, .163), (.015, .017, .019), KREM, nu=12, nv=8)
        b = "bein_" + s
        ell(b, (e * .098, .255, -.025), (.075, .105, .095), FUTRO, fu=(0, -1, -.3))
        rura(b, [(e * .098, .23, -.02), (e * .100, .14, .005), (e * .100, .07, -.035)], [.062, .040, .033], FUTRO, fu=(0, -1, 0))
        ell(b, (e * .103, .046, .055), (.064, .046, .150), lambda d, p: misch(lin(FUTRO), lin(KREM), (p.z - .07) * 25), fu=(0, 0, 1))
        for i in (-1, 0, 1): ell(b, (e * .103 + i * .034, .035, .185 - .012 * abs(i)), (.022, .026, .030), KREM, nu=14, nv=10)
        ell(b, (e * .103, .008, .05), (.030, .008, .060), ROZ, nu=14, nv=8)
    ell("schwanz", (0, .345, -.175), (.072, .072, .065), "#fffaf0")
    for i in range(26):
        y = 1 - 2 * (i + .5) / 26; q = math.sqrt(1 - y * y); a = 2.39996 * i
        ell("schwanz", (.060 * q * math.cos(a), .345 + .060 * y, -.175 + .054 * q * math.sin(a)), (.030,) * 3, "#fffaf0", nu=10, nv=8)

# ───────── jeż ─────────
def igel():
    SKORA, TWARZ, BRZUCH, CIEMNY = "#4a2f20", "#f4d3a4", "#e8bd86", "#3a2317"
    node("koerper", (0, .16, 0)); node("kopf", (0, .45, .03), "koerper"); node("schwanz", (0, .19, -.15), "koerper"); node("kolce", (0, .34, -.01), "koerper")
    for s, e in (("l", 1), ("r", -1)): node("arm_" + s, (e * .17, .40, .06), "koerper"); node("bein_" + s, (e * .085, .16, .02))
    c, r = (0, .33, -.01), (.195, .22, .165)
    ell("koerper", c, r, lambda d, p: misch(lin(SKORA), lin(BRZUCH), (d.z - .38) * 7), nu=44, nv=30, fu=(0, -1, 0))
    numer("koerper", c, r, .285, .090, .082, 2, "#1f7fd6")
    hc, hr = (0, .56, .055), (.170, .158, .150)
    przod = V((0, -.22, 1)).normalized()
    ell("kopf", hc, hr, lambda d, p: misch(lin(SKORA), lin(TWARZ), (d.normalized().dot(przod) - .40) * 9), nu=48, nv=34, fu=lambda p: p - V((0, .53, .34)))
    rura("kopf", [(0, .545, .150), (0, .535, .215), (0, .530, .270), (0, .532, .315)], [.082, .056, .036, .023], TWARZ, k=20, fu=(0, 0, -1))  # spiczasty nosek
    ell("kopf", (0, .540, .345), (.033, .029, .028), "#17100f", "glanz")
    ell("kopf", (.010, .553, .368), (.008, .006, .005), "#ffffff", "glanz", 10, 8)
    rura("kopf", [(-.062, .488, .183), (-.032, .470, .203), (0, .465, .210), (.032, .470, .203), (.062, .488, .183)], .0052, "#4a2015", k=8)
    for e in (-1, 1):
        oko("kopf", e * .068, .607, .180, .037, "#3b1d10")
        rura("kopf", [(e * .040, .665, .190), (e * .075, .678, .182), (e * .110, .662, .160)], [.005, .0085, .005], CIEMNY, k=8)
        ell("kopf", (e * .112, .525, .150), (.030, .022, .016), "#f08673", rot=(0, e * .75, 0))
        ell("kopf", (e * .138, .668, .095), (.043, .048, .022), SKORA, rot=(0, e * .5, 0)); ell("kopf", (e * .140, .666, .113), (.027, .031, .012), "#f2a38e", rot=(0, e * .5, 0))
        for i in range(2): rura("kopf", [(e * .018, .528 - .012 * i, .322), (e * .09, .524 - .02 * i, .305), (e * .15, .53 - .045 * i, .26)], [.0024, .002, .0013], CIEMNY, k=5)
    def plaszcz(n, c, r, N, maska, L, q):
        ile = 0
        for i in range(N):
            y = 1 - 2 * (i + .5) / N; rr = math.sqrt(1 - y * y); a = 2.39996 * i
            d = V((rr * math.sin(a), y, rr * math.cos(a)))
            p = V((c[0] + d.x * r[0], c[1] + d.y * r[1], c[2] + d.z * r[2]))
            if not maska(d, p): continue
            nrm = V((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
            k = nrm + V((0, .10, -.75)) + V((hsh(i, 1) - .5, hsh(i, 2) - .5, hsh(i, 3) - .5)) * .42
            if k.dot(nrm) < .35: k = k + nrm * .7
            jasny = ("#fbeccb", "#d69a55", "#f3d9a2")[i % 3]
            kolec(n, p - nrm * .006, k, L * (.82 + .42 * hsh(i, 4)), q, ("#33200f", "#5a371f")[int(hsh(i, 5) * 2)], jasny); ile += 1
        return ile
    a = plaszcz("kopf", hc, hr, 800, lambda d, p: d.dot(przod) < .47 and d.y > -.72 and not (abs(p.x) > .09 and p.y > .625 and p.z > .075), .100, .0122)
    b = plaszcz("kolce", c, r, 1150, lambda d, p: d.z < .36 and d.y > -.78 and not (abs(d.x) > .82 and d.z > 0 and d.y > .0), .112, .0132)
    print("kolce:", a, b); assert a + b >= 800
    for s, e in (("l", 1), ("r", -1)):
        n = "arm_" + s
        rura(n, [(e * .172, .400, .065), (e * .232, .322, .085), (e * .226, .292, .160)], [.044, .036, .030], "#c9935f", fu=(0, -1, 0))
        ell(n, (e * .224, .288, .188), (.038, .036, .042), TWARZ)
        for i in (-1, 0, 1): ell(n, (e * .224 + i * .020, .280, .222), (.012, .013, .020), TWARZ, nu=10, nv=8)
        b_ = "bein_" + s
        rura(b_, [(e * .085, .17, .015), (e * .092, .10, .025), (e * .095, .05, .025)], [.058, .044, .036], "#c9935f", fu=(0, -1, 0))
        ell(b_, (e * .098, .036, .065), (.058, .036, .098), "#b57c4b")
        for i in (-1, 0, 1): ell(b_, (e * .098 + i * .031, .027, .153 - .01 * abs(i)), (.019, .021, .028), TWARZ, nu=12, nv=8)
    ell("schwanz", (0, .19, -.17), (.05, .045, .05), SKORA)
    for i in range(22): kolec("schwanz", (.03 * (hsh(i, 1) - .5), .19 + .04 * (hsh(i, 2) - .5), -.195), ((hsh(i, 3) - .5) * 1.4, (hsh(i, 4) - .4) * 1.2, -1), .085, .014, "#33200f", "#f3d9a2")

# ───────── budowa, eksport, arkusz ─────────
B = lambda v: (v.x, -v.z, v.y)  # three → Blender
def material(nazwa, rough):
    m = bpy.data.materials.new(nazwa); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    if nazwa == "oko": p.inputs["Coat Weight"].default_value = 1; p.inputs["Coat Roughness"].default_value = .02
    if nazwa == "metal": p.inputs["Metallic"].default_value = 1
    return m

def zbuduj(plik, H, wys):
    ys = [v.y for d in NODES.values() for v in d["v"]]; y0 = min(ys); s = H / (max(ys) - y0)
    T = lambda v: V((v.x * s, (v.y - y0) * s, v.z * s)); obj = {}
    for n, d in NODES.items():
        piv = T(d["p"]); me = bpy.data.meshes.new(n)
        me.from_pydata([B(T(v) - piv) for v in d["v"]], [], d["f"])
        for m in wys: me.materials.append(m)
        for poly, mi in zip(me.polygons, d["m"]): poly.material_index = mi; poly.use_smooth = True
        col = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        col.data.foreach_set("color", [x for c in d["c"] for x in c]); me.update()
        o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); obj[n] = (o, piv)
    for n, (o, piv) in obj.items():
        par = NODES[n]["par"]
        if par: o.parent = obj[par][0]; o.location = B(piv - obj[par][1])
        else: o.location = B(piv)
    bpy.ops.object.select_all(action="DESELECT")
    for o, _ in obj.values(): o.select_set(True)
    q = f"wynik/{plik}.glb"; bpy.ops.export_scene.gltf(filepath=q, export_format="GLB", use_selection=True, export_yup=True)
    kb = os.path.getsize(q) // 1024; print(plik, kb, "kB", sum(len(d["f"]) for d in NODES.values()), "ścian, skala", round(s, 3)); assert kb <= 15000
    root = bpy.data.objects.new(plik, None); bpy.context.collection.objects.link(root)
    for n, (o, _) in obj.items():
        o.name = plik + "_" + n
        if not NODES[n]["par"]: o.parent = root
    NODES.clear(); return root, [o for o, _ in obj.values()]

def kopia(root, obj):
    m = {root: root.copy()}
    for o in obj: m[o] = o.copy()
    for o, k in m.items():
        bpy.context.collection.objects.link(k)
        if o.parent: k.parent = m[o.parent]
    return m[root]

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs("wynik", exist_ok=True)
    wys = [material(n, r) for n, r in MATS]; sc = bpy.context.scene
    hase()
    def omin_z(n, p):
        if n == "koerper": return abs(p.x) < .102 and .325 < p.y < .525 and p.z > .08
        if n != "kopf": return False
        oczy = any(math.hypot(p.x - e * .074, (p.y - .775) / 1.2) < .058 for e in (-1, 1)) and p.z > .1
        opaska = abs(p.y - .852 - .012 * (p.z - .02) / .17) < .022
        return oczy or opaska or (p.z > .17 and p.y < .73 and abs(p.x) < .085)
    futro(21000, .021, omin_z); h = zbuduj("hase14", 1.3, wys); NODES.clear(); igel()
    def omin_j(n, p):
        if n == "koerper": return abs(p.x) < .10 and .185 < p.y < .385 and p.z > .08
        if n != "kopf": return False
        return (any(math.hypot(p.x - e * .068, (p.y - .607) / 1.2) < .046 for e in (-1, 1)) and p.z > .12) or (p.z > .17 and p.y < .50)
    futro(17000, .013, omin_j); i = zbuduj("igel14", .85, wys)
    for (root, obj), z in ((h, .98), (i, 0)):
        for k, yaw in enumerate((0, PI / 2, PI, -PI / 4)):
            q = root if k == 0 else kopia(root, obj); q.location = (-1.12 + .75 * k, 0, z); q.rotation_euler.z = yaw
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 3.02; cam.location = (0, -8, 2.08); cam.rotation_euler = (math.radians(83), 0, 0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin("#bcd6e6"); bg.inputs["Strength"].default_value = .75
    for rot, e in (((50, 0, -35), 2.6), ((65, 0, 120), 1.2)):
        L = bpy.data.lights.new("s", "SUN"); L.energy = e; L.angle = .2; o = bpy.data.objects.new("s", L); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.render.resolution_x, sc.render.resolution_y = 1000, 800
    sc.view_settings.view_transform = "Standard"; sc.render.filepath = os.path.abspath("wynik/tiere.png"); bpy.ops.render.render(write_still=True)
main()
