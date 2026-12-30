# Mieszkańcy (E14) → wynik/mensch_<nazwa>.glb, _klein.glb + arkusz wynik/leute.png (kolumny: 5 ludzi i zając; wiersze: 4 strony).
# Narzędzia (ell, rura, oko, material…) z tiere14.py. three.js: y w górę, przód +z, stopy y=0, lewa strona = +x.
# Węzły (początek = staw): koerper{kopf, arm_l{unterarm_l}, arm_r{unterarm_r}, paczki}, bein_l{schienbein_l{fuss_l}}, bein_r{…}.
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiere14.py"), encoding="utf-8").read().rsplit("\nmain()", 1)[0])
MATS.append(("skora", .55))
D = 1.0  # szczegółowość: 1 = pełna, < 1 = wersja w tle
SUKNO = []  # (węzeł, ściana od, do, kierunek włókna, wzór tkaniny)
HC, HR = (0, .925, .005), (.205, .198, .190)
skala = lambda k, m: tuple(min(1, x * m) for x in k[:3]) + (1.0,)

def E(n, c, r, f, mat="stoff", nu=24, nv=16, **kw): ell(n, c, r, f, mat, max(5, int(nu * D)), max(4, int(nv * D)), **kw)
def R(n, pts, rad, f, mat="stoff", k=10): rura(n, pts, rad, f, mat, max(3, int(k * D)) if D == 1 else 3)
def tkanina(n, f0, wzor, flow=(0, -1, 0)):
    if D == 1 and wzor: SUKNO.append((n, f0, len(NODES[n]["f"]), V(flow), wzor))
def T(n, pts, rad, f, wzor, k=18, mat="stoff"):  # rura z tkaniny
    f0 = len(NODES[n]["f"]); R(n, pts, rad, f, mat, k); tkanina(n, f0, wzor)
def bryla(n, prof, f, wzor=None, mat="stoff", nu=56, fald=0.0, ile=9):  # bryła obrotowa; prof = [(y, rx, rz, cz)]
    nu = max(10, int(nu * D)); k = 5 if D == 1 else 2; P = []
    for a, b in zip(prof, prof[1:]): P += [tuple(x + (y - x) * i / k for x, y in zip(a, b)) for i in range(k)]
    P.append(prof[-1]); v, c = [], []
    for j, (y, rx, rz, cz) in enumerate(P):
        for i in range(nu):
            a = 2 * PI * i / nu; q = 1 + fald * math.sin(a * ile) * (1 - j / len(P))
            p = V((math.sin(a) * rx * q, y, cz + math.cos(a) * rz * q)); v.append(p); c.append(lin(f(p) if callable(f) else f))
    F = [[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(len(P) - 1) for i in range(nu)]
    F += [list(range(nu))[::-1], [(len(P) - 1) * nu + i for i in range(nu)]]
    f0 = len(NODES[n]["f"]); add(n, v, F, c, mat); tkanina(n, f0, wzor)

def splot(p): return 1.0 + .16 * (1 if math.sin((p.x + p.z + p.y * 1.6) * 2 * PI / .021) > 0 else -1)   # skośny splot
def prazki(p): return 1.0 + .18 * (1 if math.sin(math.atan2(p.x, p.z) * 46) > 0 else -1)                 # dzianina w prążki
def krata(p): return 1.0 + .17 * ((math.sin(p.y * 2 * PI / .045) > .5) + (math.sin((p.x + p.z) * 2 * PI / .045) > .5)) - .08
def melanz(p): return .9 + .24 * hsh(int(p.x * 310) + int(p.z * 290) * 97, int(p.y * 300))

def meszek(razem=13000, dl=.011):  # krótkie włókna na ubraniu — z nich widać splot
    rnd = random.Random(5); czesci = []
    for n, f0, f1, flow, wzor in SUKNO:
        d = NODES[n]; tri = []
        for f in d["f"][f0:f1]:
            for i in range(1, len(f) - 1):
                A, Bq, C = d["v"][f[0]], d["v"][f[i]], d["v"][f[i + 1]]; nr = (Bq - A).cross(C - A); pole = nr.length / 2
                if pole > 1e-9: tri.append((pole, A, Bq, C, nr.normalized(), d["c"][f[0]]))
        if tri: czesci.append((n, tri, flow, wzor, sum(t[0] for t in tri)))
    suma = sum(x[4] for x in czesci)
    for n, tri, flow, wzor, pole in czesci:
        v, c, F = [], [], []
        for t in rnd.choices(tri, weights=[t[0] for t in tri], k=int(razem * pole / suma)):
            _, A, Bq, C, nr, kol = t; u, w = rnd.random(), rnd.random()
            if u + w > 1: u, w = 1 - u, 1 - w
            p = A + (Bq - A) * u + (C - A) * w; tg = flow - nr * flow.dot(nr)
            tg = tg.normalized() if tg.length > 1e-6 else nr.orthogonal().normalized()
            k = (tg + nr * .45 + V((rnd.random() - .5, rnd.random() - .5, rnd.random() - .5)) * .5).normalized()
            a = k.orthogonal().normalized(); b = k.cross(a); L = dl * (.7 + .6 * rnd.random()); q = .0021; o = len(v)
            v += [p + (a * math.cos(2 * PI * i / 3) + b * math.sin(2 * PI * i / 3)) * q - nr * .0008 for i in range(3)] + [p + k * L]
            m = wzor(p) * (.93 + .14 * rnd.random()); c += [skala(kol, m * .97)] * 3 + [skala(kol, m * 1.12)]
            F += [[o, o + 1, o + 3], [o + 1, o + 2, o + 3], [o + 2, o, o + 3]]
        add(n, v, F, c, "stoff")
    SUKNO.clear()

def szew(n, pts, kolor, krok=.016, r=.0022):  # przeszycie: krótkie ściegi wzdłuż łamanej
    if D < 1: return
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); N = max(1, int((b - a).length / krok))
        for i in range(N): R(n, [a.lerp(b, (i + .12) / N), a.lerp(b, (i + .68) / N)], r, kolor, "stoff", 4)

def guzik(n, p, kolor, r=.017):
    E(n, p, (r, r, r * .45), kolor, "glanz", 12, 8)
    if D == 1:
        for e in (-1, 1): E(n, (p[0] + e * r * .3, p[1], p[2] + r * .44), (r * .14,) * 3, "#2a2420", "stoff", 6, 4)

def kosmyk(n, pts, r, kolor, j):  # pojedynczy kosmyk: trójkątna rurka zwężana do czubka
    v, c, F = [], [], []; m = len(pts) - 1
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, m)] - pts[max(i - 1, 0)]).normalized(); a = t.orthogonal().normalized(); b = t.cross(a); q = r * (1 - .82 * i / m)
        v += [p + (a * math.cos(2 * PI * k / 3) + b * math.sin(2 * PI * k / 3)) * q for k in range(3)]; c += [skala(kolor, j * (.86 + .34 * i / m))] * 3
    F = [[i * 3 + k, i * 3 + (k + 1) % 3, (i + 1) * 3 + (k + 1) % 3, (i + 1) * 3 + k] for i in range(m) for k in range(3)]
    add(n, v, F, c, "fell")

def wlosy(n, c, r, maska, plyw, ile, L, q, kolor, odstaje=.06, lok=0.0, seed=1):  # kosmyki prowadzone po elipsoidzie
    rnd = random.Random(seed); c = V(c); kol = lin(kolor); ile_ = ile if D == 1 else ile // 7; q_ = q if D == 1 else q * 2.6; seg = 6 if lok else 4; seg = seg if D == 1 else 2
    if lok and D == 1: seg = 8
    for i in range(ile_):
        y = 1 - 2 * (i + .5) / ile_; rr = math.sqrt(1 - y * y); a = 2.39996 * i
        d = V((rr * math.sin(a), y, rr * math.cos(a)))
        if not maska(d): continue
        pts = []; kier = d.copy(); dl = L * (.75 + .5 * rnd.random()); faza = rnd.random() * 6.3
        for s in range(seg + 1):
            u = s / seg; k = 1.0 + odstaje * u + .012 * rnd.random()
            p = c + V((kier.x * r[0], kier.y * r[1], kier.z * r[2])) * k
            fl = V(plyw(d)); tg = fl - kier * fl.dot(kier); tg = tg.normalized() if tg.length > 1e-6 else kier.orthogonal().normalized()
            if lok:
                bk = kier.cross(tg); p += (bk * math.cos(u * 11 + faza) + kier * math.sin(u * 11 + faza)) * lok * (.4 + u)
            pts.append(p); kier = (kier + tg * (dl / seg / r[0]) + V((rnd.random() - .5, rnd.random() - .5, rnd.random() - .5)) * .08).normalized()
        kosmyk(n, pts, q_, kol, .82 + .36 * rnd.random())

def szkielet(bx=.17, by=.68):
    node("koerper", (0, .40, 0)); node("kopf", (0, .745, 0), "koerper")
    for s, e in (("l", 1), ("r", -1)):
        node("arm_" + s, (e * bx, by, 0), "koerper"); node("unterarm_" + s, (e * (bx + .045), by - .145, 0), "arm_" + s)
        node("bein_" + s, (e * .085, .40, 0)); node("schienbein_" + s, (e * .088, .22, 0), "bein_" + s); node("fuss_" + s, (e * .09, .055, 0), "schienbein_" + s)

def nogi(spodnie, wzor, but, podeszwa, r=.064, skarpeta=None):
    for s, e in (("l", 1), ("r", -1)):
        T("bein_" + s, [(e * .085, .40, 0), (e * .087, .31, .004), (e * .088, .22, .002)], [r * 1.08, r, r * .86], spodnie, wzor)
        T("schienbein_" + s, [(e * .088, .225, 0), (e * .089, .15, -.004), (e * .09, .068, 0)], [r * .86, r * .76, r * .66] if not skarpeta else [r * .62, r * .52, r * .45], skarpeta or spodnie, wzor if not skarpeta else prazki)
        n = "fuss_" + s
        E(n, (e * .09, .048, .032), (.062, .046, .105), but, "glanz", 28, 18, e=.85)
        E(n, (e * .09, .016, .034), (.067, .016, .113), podeszwa, "stoff", 28, 10, e=.7)
        R(n, [(e * .09, .062, -.012), (e * .09, .071, .008), (e * .09, .070, .03)], .030, but, "glanz", 12)
        for i in range(3):
            z = .048 + .02 * i; y = .048 + .046 * math.sqrt(max(0, 1 - ((z - .032) / .105) ** 2)) + .002
            R(n, [(e * .09 - .026, y - .006, z), (e * .09, y + .002, z + .004), (e * .09 + .026, y - .006, z)], .0042, podeszwa, "stoff", 5)
        szew(n, [(e * .09 - .058, .034, .0), (e * .09 - .05, .04, .09), (e * .09, .042, .139), (e * .09 + .05, .04, .09), (e * .09 + .058, .034, .0)], "#f3ead8", .012, .0019)

def rece(rekaw, wzor, mankiet, skora, r=.05, bx=.17, by=.68, gole=False, lewa_otw=True):
    for s, e in (("l", 1), ("r", -1)):
        a, u = "arm_" + s, "unterarm_" + s; x0, x1, x2 = e * (bx - .008), e * (bx + .045), e * (bx + .058)
        T(a, [(x0, by + .002, 0), (e * (bx + .028), by - .07, 0), (x1, by - .145, 0)], [r * 1.12, r, r * .88], rekaw, wzor)
        if gole:
            R(u, [(x1, by - .145, 0), (e * (bx + .053), by - .21, .006), (x2, by - .27, .012)], [r * .78, r * .70, r * .52], skora, "skora", 14)
            R(a, [(e * (bx + .040), by - .128, 0), (e * (bx + .047), by - .15, 0)], r * 1.04, mankiet, "stoff", 16)
        else:
            T(u, [(x1, by - .145, 0), (e * (bx + .053), by - .20, .005), (x2, by - .252, .01)], [r * .88, r * .82, r * .78], rekaw, wzor)
            R(u, [(x2, by - .247, .01), (x2, by - .268, .012)], r * .80, mankiet, "stoff", 16)
        y = by - .305
        E(u, (x2, y, .016), (.034, .044, .040), skora, "skora", 20, 14)
        for i in range(4): R(u, [(x2 - e * .004, y - .022, -.010 + .018 * i), (x2 - e * .008, y - .052, -.008 + .018 * i), (x2 - e * .020, y - .062, -.008 + .018 * i)], [.0115, .0105, .0095], skora, "skora", 7)
        R(u, [(x2 - e * .018, y + .006, .03), (x2 - e * .030, y - .018, .050)], [.015, .012], skora, "skora", 8)

def glowa(skora, wlos, maska_wlosow, teczowka, brwi, nos=1.0, rzesy=False, usta="#9c3b33", piegi=False, szyja=True):
    n = "kopf"; kw = lin(wlos)
    def kol(d, p):
        if maska_wlosow(d): return skala(kw, .8)
        r = max(0, 1 - math.hypot((abs(p.x) - .122) / .062, (p.y - .875) / .045)) if p.z > 0 else 0
        k = misch(lin(skora), lin("#f0605a"), r * 1.1)
        return skala(k, .96 + .06 * hsh(int(p.x * 900), int(p.y * 900)))
    E(n, HC, HR, kol, "skora", 52, 36)
    if szyja: R("kopf", [(0, .70, -.01), (0, .77, -.005)], .062, skora, "skora", 18)
    G = lambda x, y, off: na_elipsie(HC, HR, x, y, off)
    for e in (-1, 1):
        x = e * .074; z = G(x, .937, -.014).z
        oko(n, x, .937, z, .040, teczowka)
        R(n, [G(x - .044, .966, .014), G(x - .022, .986, .030), G(x, .992, .034), G(x + .022, .986, .030), G(x + .044, .966, .014)], [.006, .0085, .009, .0085, .006], skora, "skora", 8)  # powieka
        R(n, [G(x - .044, .969, .022), G(x, .996, .041), G(x + .044, .969, .022)], [.0022, .004, .0022], "#2a1a14", "stoff", 6)
        if rzesy:
            for i in range(5):
                q = e * (.012 + .008 * i); p0 = G(x + q, .992 - abs(q) * .45, .040); R(n, [p0, p0 + V((e * .006 + q * .25, .014, .006))], [.0024, .0008], "#1c1210", "stoff", 4)
        for i in range(26 if D == 1 else 4):  # brwi z włosków
            u = i / (25 if D == 1 else 3); bx = e * (.035 + .085 * u); by = 1.015 + .016 * math.sin(PI * (u * .8 + .1))
            R(n, [G(bx, by - .006, .004), G(bx + e * .014, by + .007, .008)], [.0042 if D == 1 else .012, .0015], brwi, "fell", 4)
        E(n, (e * .202, .915, -.01), (.022, .044, .030), skora, "skora", 18, 14)
        E(n, (e * .216, .915, -.006), (.010, .024, .016), "#d98a72", "skora", 12, 10)
        if piegi and D == 1:
            for i in range(14): E(n, tuple(G(e * (.085 + .055 * hsh(i, e + 2)), .872 + .035 * hsh(i, e + 5), .0004)), (.0032, .0032, .0016), "#a8603c", "skora", 6, 4)
    E(n, tuple(G(0, .888, .004)), (.026 * nos, .022 * nos, .024 * nos), misch_hex(skora, "#e8766a", .35), "skora", 22, 16)
    R(n, [G(-.042, .852, .003), G(-.022, .838, .005), G(0, .834, .006), G(.022, .838, .005), G(.042, .852, .003)], [.0035, .006, .0068, .006, .0035], usta, "glanz", 8)
    for e in (-1, 1): R(n, [G(e * .040, .860, .002), G(e * .047, .847, .002)], .0022, "#8a3a30", "skora", 5)

def misch_hex(a, b, u):
    q = [int(a[i:i + 2], 16) * (1 - u) + int(b[i:i + 2], 16) * u for i in (1, 3, 5)]; return "#%02x%02x%02x" % tuple(int(x) for x in q)

def pierscien(y, rx, rz, cz=0, a0=0, a1=2 * PI, N=48): return [(math.sin(a0 + (a1 - a0) * i / N) * rx, y, cz + math.cos(a0 + (a1 - a0) * i / N) * rz) for i in range(N + 1)]

# ───────── piekarz ─────────
def baecker():
    SK, WL, BIALY, FART = "#f0b58c", "#6b3f22", "#f4efe2", "#b5432f"
    szkielet(.195, .675)
    nogi("#4a5266", krata, "#3b2418", "#d9c9a8", .072)
    bryla("koerper", [(.345, .13, .115, 0), (.40, .185, .165, .005), (.49, .212, .198, .018), (.58, .200, .180, .012), (.66, .178, .140, 0), (.715, .12, .095, 0), (.745, .065, .062, 0)], BIALY, splot)
    rece(BIALY, splot, "#e4dcc8", SK, .060, .195, .675, gole=True)
    def przod(x, y, off=0.0):  # powierzchnia brzucha
        P = [(.345, .13, .115, 0), (.40, .185, .165, .005), (.49, .212, .198, .018), (.58, .200, .180, .012), (.66, .178, .140, 0), (.715, .12, .095, 0)]
        for a, b in zip(P, P[1:]):
            if a[0] <= y <= b[0] or (a is P[0] and y < a[0]):
                u = (y - a[0]) / (b[0] - a[0]); rx, rz, cz = (a[i] + (b[i] - a[i]) * u for i in (1, 2, 3)); break
        else: rx, rz, cz = .12, .095, 0
        return V((x, y, cz + rz * math.sqrt(max(.03, 1 - (x / rx) ** 2)) + off))
    def lata(n, y0, y1, w0, w1, f, off, wzor):
        N = 24; v = [przod((-1 + 2 * i / N) * (w0 + (w1 - w0) * j / N), y0 + (y1 - y0) * j / N, off) for j in range(N + 1) for i in range(N + 1)]
        F = [[j * 25 + i, j * 25 + i + 1, (j + 1) * 25 + i + 1, (j + 1) * 25 + i] for j in range(N) for i in range(N)]
        f0 = len(NODES[n]["f"]); add(n, v, F, [lin(f)] * len(v), "stoff"); tkanina(n, f0, wzor)
        O = [przod(s * (w0 + (w1 - w0) * j / 12) * .93, y0 + .012 + (y1 - y0 - .024) * j / 12, off + .012) for s in (-1,) for j in range(13)]
        P = [przod((w0 + (w1 - w0) * j / 12) * .93, y0 + .012 + (y1 - y0 - .024) * j / 12, off + .012) for j in range(13)]
        for l in (O, P): szew(n, l, "#f6dcc4")
        for y, w in ((y0 + .012, w0), (y1 - .012, w1)): szew(n, [przod((-1 + 2 * i / 12) * w * .93, y, off + .012) for i in range(13)], "#f6dcc4")
    lata("koerper", .355, .535, .150, .135, FART, .016, melanz)                       # fartuch
    lata("koerper", .530, .640, .085, .070, FART, .016, melanz)
    lata("koerper", .405, .475, .075, .075, "#9c3626", .026, melanz)                  # kieszeń
    R("koerper", pierscien(.535, .214, .200, .014), .014, "#8c3022", k=8)
    for e in (-1, 1):
        R("koerper", [przod(e * .065, .636, .02), przod(e * .082, .69, .014), (e * .065, .742, .03)], .011, "#8c3022", k=8)
        for y in (.570, .610): guzik("koerper", tuple(przod(e * .118, y, .006)), "#c9a25c")
    R("koerper", pierscien(.740, .072, .070), .017, "#e8e0cc", k=10)                    # kołnierz
    for i, x in enumerate((-.02, .02)): R("koerper", [przod(.0, .535, .032), przod(x * 2.5, .50, .045)], [.009, .006], "#8c3022", k=6)
    E("koerper", tuple(przod(.035, .50, .02)), (.008, .055, .008), "#a9763f", "stoff", 8, 8, rot=(0, 0, .25))
    maska = lambda d: d.z < .12 and -.45 < d.y < .62 or (abs(d.x) > .8 and d.z < .45 and -.25 < d.y < .6)
    glowa(SK, WL, maska, "#4a7fb0", WL, nos=1.35)
    wlosy("kopf", HC, HR, maska, lambda d: (d.x * .3, -1, -.3), 2600, .06, .0036, WL, .07)
    for e in (-1, 1):  # wąsy
        for i in range(70 if D == 1 else 10):
            u = hsh(i, e + 3); w = hsh(i, e + 7) - .5
            p0 = na_elipsie(HC, HR, e * (.004 + .03 * u), .864 + .012 * w, .012)
            kosmyk("kopf", [p0, p0 + V((e * .030, -.008 + .006 * w, .006)), p0 + V((e * .058, -.008 + .030 * u + .008 * w, -.016))], .0045 if D == 1 else .012, lin(WL), .85 + .3 * hsh(i, 9))
    # czapka piekarska: otok i bufiasta góra z zakładkami
    bryla("kopf", [(1.055, .165, .158, -.01), (1.125, .158, .150, -.012)], "#efe9da", prazki)
    bryla("kopf", [(1.12, .150, .145, -.012), (1.165, .200, .192, -.018), (1.215, .208, .200, -.028), (1.255, .165, .158, -.038), (1.278, .085, .080, -.042), (1.283, .01, .01, -.042)], "#faf6ea", splot, fald=.045, ile=14)
    for y in (1.062, 1.116): szew("kopf", pierscien(y, .171 - (y - 1.055) * .1, .164 - (y - 1.055) * .1, -.01), "#b8ab90")
    # bagietka
    a = [(-.33, .30, .02), (-.27, .36, .06), (-.21, .47, .09), (-.17, .56, .08)]
    R("unterarm_r", a, [.026, .038, .037, .022], "#d28a3c", "stoff", 14)
    for i in range(4):
        y = .38 + .045 * i; x = -.262 + .023 * i
        R("unterarm_r", [(x - .022, y - .004, .098 + .006 * i), (x + .012, y + .016, .104 + .006 * i)], [.006, .006], "#f3cf8a", "stoff", 6)

# ───────── starsza pani ─────────
def oma():
    SK, WL, SUK, SW = "#f2bd9c", "#c9c6c8", "#6d4a8c", "#3f8f86"
    szkielet(.150, .66)
    nogi(SK, None, "#5a2f2a", "#3a2a22", .050, skarpeta="#d8b49a")
    bryla("koerper", [(.235, .212, .195, 0), (.245, .214, .197, 0), (.34, .175, .158, 0), (.45, .130, .115, 0)], SUK, lambda p: 1.0 + (.5 if (math.sin(p.x * 130) + math.sin(p.y * 130) + math.sin(p.z * 130)) > 1.9 else -.04), fald=.05, ile=13)
    bryla("koerper", [(.43, .140, .122, 0), (.53, .158, .138, 0), (.62, .150, .125, -.008), (.70, .110, .09, -.012), (.745, .055, .055, -.008)], SW, prazki)  # sweter
    rece(SW, prazki, "#2f736c", SK, .046, .150, .66)
    R("koerper", pierscien(.435, .143, .126), .013, "#2f736c", k=8); R("koerper", pierscien(.245, .218, .201, N=90), .006, "#53366d", k=6)
    szew("koerper", pierscien(.268, .212, .195, N=60), "#d9c4ec")
    for e in (-1, 1): R("koerper", [(e * .005, .45, .128), (e * .012, .56, .147), (e * .035, .66, .110), (e * .065, .735, .040)], .009, "#2f736c", k=8)
    for y in (.475, .525, .575, .62): guzik("koerper", (0, y, .128 + .015 * math.sin((y - .43) * 12)), "#f0dcae", .013)
    for i in range(30):  # perły
        a = 2 * PI * i / 30; E("koerper", (math.sin(a) * .072, .738 - .030 * max(0, math.cos(a)) ** 2, math.cos(a) * .068), (.0105,) * 3, "#fdf6ea", "glanz", 8, 6)
    maska = lambda d: d.y > .60 or (d.z < .30 and d.y > -.50) or (abs(d.x) > .83 and d.y > .0 and d.z < .55)
    glowa(SK, WL, maska, "#5b6f86", "#a8a4a8", nos=1.0, rzesy=True, usta="#b8404a")
    wlosy("kopf", HC, HR, maska, lambda d: (-d.x * .2, .65, -1), 3400, .085, .0034, WL, .075)
    kc, kr = (0, 1.115, -.095), (.092, .080, .090)
    E("kopf", kc, kr, "#b4b0b3", "fell", 24, 18)
    wlosy("kopf", kc, kr, lambda d: True, lambda d: (d.z, .25, -d.x), 900, .10, .0034, WL, .09, seed=4)
    R("kopf", [(-.13, 1.155, -.10), (.11, 1.10, -.08)], .0055, "#c99a3c", "metal", 8); E("kopf", (-.135, 1.158, -.10), (.016,) * 3, "#e0454f", "glanz", 10, 8)
    for e in (-1, 1):  # okulary
        z = na_elipsie(HC, HR, e * .074, .93, -.014).z + .052
        R("kopf", [(e * .074 + .055 * math.cos(2 * PI * i / 28), .930 + .048 * math.sin(2 * PI * i / 28), z - .010 * abs(math.cos(2 * PI * i / 28))) for i in range(29)], .0046, "#b8862f", "metal", 8)
        R("kopf", [(e * .128, .937, z - .012), (e * .200, .945, .085), (e * .214, .93, -.005)], .0038, "#b8862f", "metal", 6)
        E("kopf", (e * .206, .872, -.002), (.012,) * 3, "#fdf6ea", "glanz", 10, 8)
    R("kopf", [(-.019, .940, .232), (0, .949, .242), (.019, .940, .232)], .004, "#b8862f", "metal", 6)
    # torebka na przedramieniu
    v = NODES["unterarm_l"]; n0 = len(v["v"])
    bryla("unterarm_l", [(.225, .050, .030, 0), (.235, .082, .046, 0), (.31, .072, .040, 0), (.335, .055, .026, 0)], "#8a3b2e", melanz, nu=36)
    for i in range(n0, len(v["v"])): v["v"][i] += V((.262, 0, .03))
    R("unterarm_l", [(.215, .33, .03), (.205, .39, .025), (.215, .415, .02), (.232, .39, .022), (.305, .33, .03)], .0075, "#6e2c22", "glanz", 8)
    E("unterarm_l", (.262, .318, .068), (.016, .014, .008), "#e0b64a", "metal", 12, 8)
    szew("unterarm_l", [(.205, .25, .074), (.21, .30, .068), (.315, .30, .068), (.32, .25, .074), (.205, .25, .074)], "#f0c8a0", .012)

# ───────── chłopak z deskorolką ─────────
def junge():
    SK, WL, BL = "#d99a6c", "#2e1c14", "#2f9e5b"
    szkielet(.158, .665)
    nogi("#31548a", splot, "#d8342f", "#f6f2e8", .060)
    for s, e in (("l", 1), ("r", -1)):
        R("schienbein_" + s, [(e * .09, .095, 0), (e * .09, .072, 0)], .048, "#426aa6", k=16)
        szew("bein_" + s, [(e * .147, .39, .01), (e * .146, .23, .005)], "#e0a84a")
        E("schienbein_" + s, (e * .089, .205, .045), (.028, .036, .012), "#6d93c4", "stoff", 14, 10)
        szew("schienbein_" + s, [(e * .089 + .03 * math.sin(i), .205 + .038 * math.cos(i), .057) for i in (0, 1.57, 3.14, 4.71, 6.28)], "#e8e2cf", .010)
    bryla("koerper", [(.37, .132, .112, 0), (.40, .150, .128, 0), (.50, .148, .128, 0), (.62, .163, .128, 0), (.69, .130, .100, -.005), (.745, .060, .058, -.005)], BL, melanz)
    rece(BL, melanz, "#23774a", SK, .052, .158, .665)
    R("koerper", pierscien(.385, .143, .122), .022, "#23774a", k=10)
    R("koerper", pierscien(.738, .090, .082, -.005), .026, "#23774a", k=12)
    E("koerper", (0, .665, -.135), (.125, .095, .075), "#2a8d51", "stoff", 28, 18)   # kaptur na plecach
    szew("koerper", [(-.10, .72, -.17), (0, .74, -.19), (.10, .72, -.17)], "#bfe8cc")
    for e in (-1, 1):
        R("koerper", [(e * .034, .725, .082), (e * .040, .66, .135), (e * .043, .59, .140)], .0065, "#f4f0e4", k=8); E("koerper", (e * .043, .578, .140), (.010, .016, .010), "#c9ced6", "metal", 8, 6)
    kp = [(-.075, .525, .122), (-.095, .435, .124), (.095, .435, .124), (.075, .525, .122), (-.075, .525, .122)]
    R("koerper", [(-.078, .522, .120), (0, .526, .136), (.078, .522, .120)], .008, "#23774a", k=8)
    for e in (-1, 1): R("koerper", [(e * .078, .522, .120), (e * .100, .435, .116)], .008, "#23774a", k=8)
    szew("koerper", [(-.085, .44, .128), (-.045, .44, .140), (0, .44, .144), (.045, .44, .140), (.085, .44, .128)], "#cdeed8")
    E("koerper", (.065, .635, .122), (.030, .030, .008), "#ffd23c", "glanz", 16, 10)
    for x, y in ((.055, .642), (.075, .642)): E("koerper", (x, y, .131), (.004, .006, .003), "#2a1a10", "stoff", 6, 4)
    R("koerper", [(.05, .628, .130), (.065, .620, .132), (.080, .628, .130)], .0028, "#2a1a10", k=5)
    # deskorolka na plecach, ukośnie
    a = V((-.15, .34, -.205)); b = V((.17, .83, -.215)); os_ = (b - a).normalized(); bok = V((os_.y, -os_.x, 0))
    R("koerper", [a.lerp(b, i / 8) + V((0, 0, -.022 * (abs(i / 4 - 1) ** 4))) for i in range(9)], .014, "#e8a33c", "glanz", 8)
    for q in (-1, -.5, 0, .5, 1): R("koerper", [a.lerp(b, i / 8) + bok * q * .058 + V((0, 0, -.022 * (abs(i / 4 - 1) ** 4))) for i in range(9)], .017, "#f2b84a" if abs(q) < .9 else "#d9912c", "glanz", 8)
    R("koerper", [a.lerp(b, .15) + V((0, 0, -.022)), a.lerp(b, .85) + V((0, 0, -.022))], .016, "#e8455a", "glanz", 8)
    for u in (.18, .82):
        m = a.lerp(b, u) + V((0, 0, -.042)); R("koerper", [m - bok * .075, m + bok * .075], .011, "#c8ced8", "metal", 8)
        for q in (-1, 1): E("koerper", tuple(m + bok * q * .083 + V((0, 0, -.006))), (.030, .030, .026), "#f7f3e8", "glanz", 16, 12); E("koerper", tuple(m + bok * q * .083 + V((0, 0, -.031))), (.011, .011, .006), "#3a7bd5", "glanz", 8, 6)
    maska = lambda d: d.y > .66 - .0 * d.x or (d.z < .28 and d.y > -.42) or (abs(d.x) > .82 and d.y > .05 and d.z < .55)
    glowa(SK, WL, maska, "#4a2a14", WL, nos=.95, piegi=True)
    wlosy("kopf", HC, HR, maska, lambda d: (.55, -.25 if d.y < .6 else .15, 1 if d.y > .5 else -.2), 3200, .085, .0042, WL, .15)
    wlosy("kopf", (.03, 1.085, .09), (.10, .065, .085), lambda d: d.y > -.2, lambda d: (.8, .5, .7), 500, .10, .005, WL, .35, seed=8)

# ───────── kobieta z paczkami ─────────
def frau():
    SK, WL, PL = "#a86c48", "#4a2316", "#d9a128"
    szkielet(.150, .675)
    nogi("#2c2f3a", splot, "#5a3018", "#2a1c14", .054)
    PROF = [(.25, .185, .160, 0), (.34, .160, .140, 0), (.48, .122, .108, 0), (.60, .148, .120, 0), (.69, .125, .095, -.005), (.745, .058, .056, -.005)]
    bryla("koerper", PROF, PL, splot, fald=.025, ile=10)
    rece(PL, splot, "#b98414", SK, .047, .150, .675)
    R("koerper", pierscien(.48, .126, .112), .018, "#6e3a1e", "glanz", 10); E("koerper", (.0, .48, .128), (.030, .026, .010), "#e8c261", "metal", 14, 10)
    R("koerper", [(.035, .475, .125), (.055, .42, .150), (.060, .37, .160)], [.012, .013, .011], "#6e3a1e", "glanz", 8)
    for e in (-1, 1):
        R("koerper", [(e * .008, .56, .122), (e * .075, .665, .106), (e * .070, .73, .055), (e * .03, .745, .058)], [.012, .030, .022, .012], "#b98414", k=10)
        szew("koerper", [(e * .03, .57, .137), (e * .093, .665, .125), (e * .09, .72, .09)], "#fbe6a8")
        szew("koerper", [(e * .112, .60, .085), (e * .080, .48, .095), (e * .105, .34, .120), (e * .12, .265, .128)], "#fbe6a8")
    for y in (.535, .41, .33): guzik("koerper", (.022, y, .112 + .13 * max(0, .48 - y) * 1.7 + (.012 if y > .5 else 0)), "#5a2f14", .018)
    R("koerper", pierscien(.738, .068, .066, -.005), .022, "#2f8f8a", k=12); R("koerper", [(-.035, .73, .07), (-.055, .65, .128), (-.05, .57, .135)], [.022, .026, .018], "#2f8f8a", k=10)
    maska = lambda d: d.y > .64 or (d.z < .32 and d.y > -.75) or (abs(d.x) > .80 and d.z < .55 and d.y > -.6)
    glowa(SK, WL, maska, "#3a1d0c", WL, nos=.9, rzesy=True, usta="#a8323c")
    for c, r, s, ile in (((0, .955, -.035), (.232, .225, .200), 2, 1500), ((.165, .855, -.05), (.095, .13, .11), 3, 420), ((-.165, .855, -.05), (.095, .13, .11), 5, 420), ((0, .82, -.11), (.17, .12, .10), 6, 480)):
        m = lambda d, c=c, r=r: not (c[2] + d.z * r[2] > .085 and c[1] + d.y * r[1] < 1.075 and abs(c[0] + d.x * r[0]) < .175)
        E("kopf", (c[0], c[1], c[2] - .015), (r[0] * .84, r[1] * .84, r[2] * .84), WL, "fell", 24, 16) if s != 2 else None
        wlosy("kopf", c, r, m, lambda d: (d.x * .4, -1, -.2), ile, .11, .0052, WL, .06, lok=.016, seed=s)
    R("kopf", pierscien(1.035, .228, .215, -.028, N=64), .016, "#2f8f8a", k=10)
    for e in (-1, 1): R("kopf", [(e * .214 + .022 * math.cos(2 * PI * i / 16), .850 + .030 * math.sin(2 * PI * i / 16), .012) for i in range(17)], .0046, "#e8c261", "metal", 6)
    # paczki (widoczne przy noszeniu)
    node("paczki", (0, .50, .22), "koerper")
    def pudlo(c, w, h, d, kol, sznur, ry):
        M = Matrix.Rotation(ry, 3, "Y"); P = lambda x, y, z: V(c) + M @ V((x * w, y * h, z * d))
        E("paczki", c, (w, h, d), kol, "stoff", 48, 32, e=.12, rot=(0, ry, 0))
        for l in ([(0, -1.02, 1.03), (0, 1.03, 1.03), (0, 1.03, -1.03)], [(-1.03, 1.03, 0), (1.03, 1.03, 0)], [(-1.03, -.9, 0), (-1.03, 1.03, 0)], [(1.03, 1.03, 0), (1.03, -.9, 0)]):
            R("paczki", [P(*q) for q in l], .007, sznur, k=6)
        for dx in (-1, 1): R("paczki", [P(0, 1.05, 0), P(dx * .25, 1.35, .15), P(dx * .35, 1.12, .2)], .006, sznur, k=6)
        E("paczki", tuple(P(.45, -.35, 1.02)), (w * .32, h * .28, .004), "#fbf6e8", "stoff", 12, 8, e=.2, rot=(0, ry, 0))
        for i in range(3): R("paczki", [P(.22, -.25 - .1 * i, 1.09), P(.68 - .08 * i, -.25 - .1 * i, 1.09)], .0022, "#5a4a3a", k=4)
        E("paczki", tuple(P(-.6, .55, 1.02)), (.018, .022, .004), "#d8453a", "glanz", 8, 6, e=.3, rot=(0, ry, 0))
    pudlo((0, .475, .235), .145, .065, .085, "#c08a52", "#f3ead4", .04)
    pudlo((.02, .590, .23), .100, .050, .072, "#a96f9a", "#ffd86a", -.18)

# ───────── listonosz ─────────
def post():
    SK, WL, GR = "#eeb08a", "#c25a1e", "#2f4f8f"
    szkielet(.162, .685)
    nogi("#26304f", splot, "#232026", "#4a4046", .058)
    for s, e in (("l", 1), ("r", -1)): R("bein_" + s, [(e * .148, .39, 0), (e * .145, .24, 0)], .006, "#d8453a", k=5)
    bryla("koerper", [(.36, .135, .112, 0), (.42, .145, .122, 0), (.52, .143, .120, 0), (.64, .166, .125, 0), (.705, .130, .100, -.005), (.75, .058, .056, -.005)], GR, splot)
    rece(GR, splot, "#d8453a", SK, .050, .162, .685)
    R("koerper", pierscien(.405, .146, .124), .019, "#1a1c28", "glanz", 10); E("koerper", (0, .405, .140), (.032, .028, .010), "#d8b45a", "metal", 14, 10, e=.4)
    for e in (-1, 1):
        R("koerper", [(e * .012, .69, .108), (e * .050, .715, .100), (e * .062, .742, .060)], [.010, .026, .012], "#dbe6f5", k=8)
        szew("koerper", [(e * .048, .52, .120), (e * .10, .52, .100)], "#e8d18a", .012); R("koerper", [(e * .035, .595, .130), (e * .075, .598, .122), (e * .105, .59, .105)], .009, "#26407a", k=8)
    for y in (.455, .515, .575, .635): guzik("koerper", (0, y, .126 + .004 * (y > .57)), "#e2bb55", .013)
    R("koerper", [(0, .70, .112), (0, .655, .133), (0, .60, .131)], [.014, .020, .008], "#d8453a", k=8)
    # torba listonosza na biodrze + pasek przez pierś
    E("koerper", (.205, .385, .02), (.062, .095, .125), "#8a5428", "stoff", 40, 28, e=.45)
    f0 = len(NODES["koerper"]["f"]); E("koerper", (.232, .425, .02), (.047, .060, .130), "#a2662f", "stoff", 36, 24, e=.45); tkanina("koerper", f0, melanz)
    E("koerper", (.280, .385, .02), (.008, .018, .018), "#e2bb55", "metal", 10, 8, e=.4)
    szew("koerper", [(.282, .46, -.085), (.282, .375, -.085), (.282, .375, .125), (.282, .46, .125)], "#f3dcb0")
    for z, k in ((-.04, "#fbf7ea"), (.02, "#f2e4b8"), (.07, "#e8f0fa")): E("koerper", (.205, .485, z), (.006, .045, .040), k, "stoff", 12, 8, e=.15, rot=(z * 2, 0, 0))
    pas = [(.215, .47, .06), (.13, .53, .125), (.03, .60, .142), (-.07, .675, .115), (-.12, .715, .05), (-.12, .72, -.03), (-.05, .66, -.125), (.08, .56, -.135), (.19, .48, -.07)]
    R("koerper", pas, .015, "#6e401c", "stoff", 10); szew("koerper", [(x, y, z + (.016 if z > 0 else -.016)) for x, y, z in pas[:4]], "#f3dcb0")
    for u, k in ((0, "#fbf7ea"), (.02, "#f4e9c4")): E("unterarm_r", (-.222, .385 + u, .055 + u), (.008, .040, .058), k, "stoff", 12, 8, e=.12, rot=(.35, u * 6, 0))
    E("unterarm_r", (-.232, .40, .06), (.004, .010, .012), "#d8453a", "glanz", 8, 6)
    maska = lambda d: (d.z < .22 and -.42 < d.y) or (abs(d.x) > .80 and d.y > -.1 and d.z < .52) or (d.y > .72)
    glowa(SK, WL, maska, "#3f8a55", "#a84a18", nos=1.1, piegi=True)
    wlosy("kopf", HC, HR, lambda d: maska(d) and d.y < .66, lambda d: (.35, -1, -.15), 3000, .065, .0038, WL, .08)
    wlosy("kopf", (.0, 1.05, .085), (.13, .05, .09), lambda d: d.y > -.6 and d.z > -.2, lambda d: (1, -.45, .35), 260, .08, .0045, WL, .1, seed=3)
    bryla("kopf", [(1.062, .178, .170, -.01), (1.105, .182, .175, -.012), (1.135, .212, .204, -.02), (1.16, .196, .188, -.025), (1.178, .09, .085, -.028), (1.182, .01, .01, -.028)], GR, splot)
    R("kopf", pierscien(1.085, .182, .175, -.012, N=64), .016, "#d8453a", k=10)
    E("kopf", (0, 1.062, .165), (.135, .014, .075), "#161a2c", "glanz", 30, 12, rot=(.22, 0, 0))
    E("kopf", (0, 1.11, .174), (.040, .030, .008), "#f6edd2", "metal", 16, 10, e=.3)
    for a, b in (((-.03, 1.128), (0, 1.108)), ((0, 1.108), (.03, 1.128))): R("kopf", [(a[0], a[1], .184), (b[0], b[1], .185)], .0032, "#8a6a20", k=5)

# ───────── budowa, eksport, arkusz ─────────
LUDZIE = {"baecker": (baecker, 1.32), "oma": (oma, 1.17), "junge": (junge, 1.17), "frau": (frau, 1.24), "post": (post, 1.29)}

def wyjmij(nazwa, wys, klein):
    global D
    D = .34 if klein else 1.0; NODES.clear(); SIERSC.clear(); SUKNO.clear()
    fn, H = LUDZIE[nazwa]; fn()
    if not klein: meszek()
    ys = [v.y for d in NODES.values() for v in d["v"]]; y0 = min(ys); s = H / (max(ys) - y0); obj = {}
    Tr = lambda v: V((v.x * s, (v.y - y0) * s, v.z * s))
    for n, d in NODES.items():
        piv = Tr(d["p"]); me = bpy.data.meshes.new(n); me.from_pydata([B(Tr(v) - piv) for v in d["v"]], [], d["f"])
        for m in wys: me.materials.append(m)
        for poly, mi in zip(me.polygons, d["m"]): poly.material_index = mi; poly.use_smooth = True
        me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", [x for c in d["c"] for x in c]); me.update()
        o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); obj[n] = (o, piv)
    for n, (o, piv) in obj.items():
        par = NODES[n]["par"]
        if par: o.parent = obj[par][0]; o.location = B(piv - obj[par][1])
        else: o.location = B(piv)
    bpy.ops.object.select_all(action="DESELECT")
    for o, _ in obj.values(): o.select_set(True)
    plik = f"mensch_{nazwa}" + ("_klein" if klein else ""); q = f"wynik/{plik}.glb"; lim = 500 if klein else 8000
    eks = lambda: bpy.ops.export_scene.gltf(filepath=q, export_format="GLB", use_selection=True, export_yup=True, export_apply=True)
    eks()
    for proba in range(4):
        kb = os.path.getsize(q) / 1000
        if kb <= lim or not klein: break
        for o, _ in obj.values():
            m = o.modifiers.get("dec") or o.modifiers.new("dec", "DECIMATE"); m.ratio = (m.ratio if proba else 1.0) * lim / kb * .9
        eks()
    print(plik, round(kb), "kB"); assert kb <= lim, plik
    root = bpy.data.objects.new(plik, None); bpy.context.collection.objects.link(root)
    for n, (o, _) in obj.items():
        o.name = plik + "_" + n
        if not NODES[n]["par"]: o.parent = root
    wszystkie = [o for o, _ in obj.values()]
    if klein:
        for o in wszystkie + [root]: bpy.data.objects.remove(o)
    NODES.clear(); return root, wszystkie

def arkusz():
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs("wynik", exist_ok=True)
    wys = [material(n, r) for n, r in MATS]; sc = bpy.context.scene; figury = []
    for nazwa in LUDZIE:
        wyjmij(nazwa, wys, True); r, o = wyjmij(nazwa, wys, False)
        if nazwa == "frau":  # ręce pod paczkami
            for x in o:
                if x.name.endswith(("_arm_l", "_arm_r")): x.rotation_mode = "XYZ"; x.rotation_euler.x = -.30
                if x.name.endswith(("unterarm_l", "unterarm_r")): x.rotation_mode = "XYZ"; x.rotation_euler.x = -1.25
        figury.append((r, o))
    global D
    D = 1.0; NODES.clear(); hase()
    futro(9000, .024, lambda n, p: n == "kopf" and p.z > .1 and abs(p.x) < .14 and .66 < p.y < .84)
    figury.append(zbuduj("hase14", 1.3, wys))
    for k, (root, obj) in enumerate(figury):
        for j, yaw in enumerate((0, PI / 2, PI, -PI / 4)):
            q = root if j == 0 else kopia(root, obj); q.location = (-2.3 + .92 * k, 0, (3 - j) * 1.45); q.rotation_euler.z = yaw
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 5.9; el = math.radians(7); cel = V((0, 0, 2.86))
    cam.location = cel + V((0, -math.cos(el), math.sin(el))) * 12; cam.rotation_euler = (PI / 2 - el, 0, 0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin("#bcd6e6"); bg.inputs["Strength"].default_value = .75
    for rot, e in (((50, 0, -35), 2.6), ((65, 0, 120), 1.2)):
        L = bpy.data.lights.new("s", "SUN"); L.energy = e; L.angle = .2; o = bpy.data.objects.new("s", L); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 960, 1000
    cam.data.sensor_fit = "VERTICAL"; sc.view_settings.view_transform = "Standard"; sc.render.filepath = os.path.abspath("wynik/leute.png"); bpy.ops.render.render(write_still=True)
arkusz()
