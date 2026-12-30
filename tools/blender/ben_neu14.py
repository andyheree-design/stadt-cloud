# Ben od nowa (przepis mieszkańców leute14.py) → wynik/ben14.glb + arkusze wynik/benneu.png (4 strony), benneu_twarz.png.
# Węzły: koerper{kopf{grzywka, oko_l/r, powieka_l/r (morph), brew_l/r, usta_*}, arm_l{unterarm_l{hand_l}}, arm_r{…}}, bein_l{schienbein_l{fuss_l}}, bein_r{…}.
# three.js: y w górę, przód +z, stopy y=0, lewa strona postaci = +x.
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "leute14.py"), encoding="utf-8").read().rsplit("\narkusz()", 1)[0])
import bmesh
HC, HR = (0, .945, .005), (.222, .212, .205)
SK, WL, JAS, RED, CIEMNA, BIEL, CZARNY, DZINS, OKO = "#f2bd98", "#5e341b", "#8d582c", "#d8232e", "#a3141f", "#f7f3ea", "#1b1a21", "#2f5590", "#2e9d58"
G = lambda x, y, off=0.0: na_elipsie(HC, HR, x, y, off)
TULOW = [(.355, .132, .110, 0), (.40, .150, .124, 0), (.48, .152, .128, .002), (.58, .162, .126, 0), (.66, .170, .118, -.004), (.705, .166, .102, -.006), (.735, .118, .084, -.006), (.755, .070, .064, -.006)]

def przekroj(y):
    for a, b in zip(TULOW, TULOW[1:]):
        if y <= b[0]:
            u = max(0, (y - a[0]) / (b[0] - a[0])); return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return TULOW[-1][1:]
def surf(x, y, off=0.0, tyl=False):  # punkt na przedzie / plecach kurtki
    rx, rz, cz = przekroj(y); q = rz * math.sqrt(max(.04, 1 - (x / rx) ** 2)) + off
    return V((x, y, cz - q if tyl else cz + q))
def obwod(y, off=0.0, N=72):
    rx, rz, cz = przekroj(y); return pierscien(y, rx + off, rz + off, cz, N=N)
def lata(cx, cy, w, h, ksztalt, f, off, n="koerper"):  # naszywka przylegająca; ksztalt(t -1..1) = mnożnik szerokości
    N = 16; v = [surf(cx + (-1 + 2 * i / N) * w * ksztalt(-1 + 2 * j / N), cy + (-1 + 2 * j / N) * h, off) for j in range(N + 1) for i in range(N + 1)]
    F = [[j * 17 + i, j * 17 + i + 1, (j + 1) * 17 + i + 1, (j + 1) * 17 + i] for j in range(N) for i in range(N)]
    add(n, v, F, [lin(f)] * len(v), "stoff")
    O = [surf(cx - w * ksztalt(-1 + 2 * j / 12), cy + (-1 + 2 * j / 12) * h, off + .002) for j in range(13)]
    P = [surf(cx + w * ksztalt(1 - 2 * j / 12), cy + (1 - 2 * j / 12) * h, off + .002) for j in range(13)]
    return O + P + [O[0]]

def napis(n, txt, cx, cy, h, f, off, tyl=False):
    c = bpy.data.curves.new("t", "FONT"); c.body = txt; c.size = h; c.extrude = .0012; c.align_x = c.align_y = "CENTER"; c.resolution_u = 3; c.space_character = 1.08
    q = os.path.abspath("public/fonts/Montserrat-Black.ttf"); assert os.path.exists(q); c.font = bpy.data.fonts.load(q, check_existing=True)
    o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); bm.to_mesh(me); bm.free()
    assert len(me.polygons) > 20, "pusty napis"
    s = -1 if tyl else 1
    v = [surf(cx + s * p.co.x, cy + p.co.y, off + p.co.z, tyl) for p in me.vertices]
    add(n, v, [list(p.vertices) for p in me.polygons], [lin(f)] * len(v), "stoff")

def morf(n, baza, cel):  # geometria z baza(); cel() ma tę samą topologię → shape key
    o = len(NODES[n]["v"]); baza(n); k = len(NODES[n]["v"]) - o
    node("_t", NODES[n]["p"]); cel("_t"); t = NODES.pop("_t")
    assert len(t["v"]) == k, "morf: inna liczba wierzchołków"
    NODES[n].setdefault("morf", []).append((o, t["v"]))

# ───────── ciało ─────────
def szkielet_ben():
    node("koerper", (0, .40, 0)); node("kopf", (0, .745, 0), "koerper"); node("grzywka", (0, 1.09, .11), "kopf")
    for s, e in (("l", 1), ("r", -1)):
        node("arm_" + s, (e * .170, .662, -.004), "koerper"); node("unterarm_" + s, (e * .212, .530, -.002), "arm_" + s); node("hand_" + s, (e * .226, .415, .006), "unterarm_" + s)
        node("bein_" + s, (e * .088, .40, 0)); node("schienbein_" + s, (e * .090, .225, 0), "bein_" + s); node("fuss_" + s, (e * .092, .062, 0), "schienbein_" + s)

def rekawy():
    for s, e in (("l", 1), ("r", -1)):
        a, u, h = "arm_" + s, "unterarm_" + s, "hand_" + s
        P0, P1, P2 = V((e * .170, .662, -.004)), V((e * .212, .530, -.002)), V((e * .226, .415, .006))
        # kula dokładnie w stawie: przy każdym obrocie zostaje w tym samym miejscu, więc bark nie ma szwu
        f0 = len(NODES[a]["f"]); E(a, tuple(P0), (.063, .063, .063), RED, "stoff", 28, 20); tkanina(a, f0, melanz)
        T(a, [P0, P0.lerp(P1, .5), P1], [.062, .054, .050], RED, melanz, 22)
        f0 = len(NODES[u]["f"]); E(u, tuple(P1), (.050,) * 3, RED, "stoff", 20, 14); tkanina(u, f0, melanz)
        T(u, [P1, P1.lerp(P2, .5), P2], [.050, .052, .047], RED, melanz, 22)
        for n_, A, Bq, ra, rb in ((a, P0.lerp(P1, .12), P1, .0608, .0508), (u, P1, P1.lerp(P2, .80), .0512, .0502)):
            for dz in (-.017, .009):
                R(n_, [A.lerp(Bq, i / 6) + V((e * math.sqrt(max(0, (ra + (rb - ra) * i / 6) ** 2 - (dz + .004) ** 2)) + e * .001, 0, dz + .004)) for i in range(7)], .0052, BIEL, "stoff", 6)
        R(u, [P1.lerp(P2, .88), P2 + V((0, -.006, 0))], .045, CZARNY, "stoff", 20)
        R(u, [P2 + V((-.001, .004, 0)), P2 + V((0, .001, 0))], .0485, CIEMNA, "stoff", 20)
        R(h, [P2, P2 + V((0, -.028, .002))], .027, SK, "skora", 16)
        x, y = e * .228, .372
        E(h, (x, y, .012), (.033, .045, .042), SK, "skora", 24, 18)
        for i in range(4):
            z = -.015 + .019 * i; d = .006 if i in (1, 2) else 0
            R(h, [(x + e * .006, y - .022, z), (x + e * .002, y - .050 - d, z + .001), (x - e * .012, y - .062 - d, z + .001)], [.0128, .0118, .0104], SK, "skora", 8)
        R(h, [(x - e * .018, y + .012, .030), (x - e * .030, y - .008, .052), (x - e * .031, y - .028, .056)], [.0175, .0135, .0115], SK, "skora", 8)

def tulow():
    bryla("koerper", TULOW, RED, melanz, nu=72)
    R("koerper", obwod(.366, .004), .012, CZARNY, k=10)
    for y in (.392, .408): R("koerper", obwod(y, .0025), .0042, BIEL, k=6)
    R("koerper", pierscien(.754, .078, .071, -.006, N=64), .022, RED, k=12); R("koerper", pierscien(.770, .074, .068, -.006, N=64), .006, CIEMNA, k=6)
    f0 = len(NODES["koerper"]["f"]); E("koerper", (0, .692, -.108), (.122, .085, .062), CIEMNA, "stoff", 36, 24); tkanina("koerper", f0, melanz)
    R("koerper", [(-.112, .725, -.098), (-.07, .700, -.160), (0, .686, -.176), (.07, .700, -.160), (.112, .725, -.098)], .012, "#8c0f19", k=8)
    # zamek
    R("koerper", [surf(0, .372 + .37 * i / 24, .002) for i in range(25)], .0095, CZARNY, "stoff", 8)
    for i in range(34): E("koerper", tuple(surf(.0032 if i % 2 else -.0032, .385 + .0102 * i, .0115)), (.0046, .0036, .0026), "#d5dbe4", "metal", 6, 4)
    E("koerper", tuple(surf(0, .722, .015)), (.008, .012, .005), "#e8edf4", "metal", 10, 8); R("koerper", [surf(0, .714, .018), surf(.001, .694, .020)], [.004, .0055], "#e8edf4", "metal", 6)
    # sznurki
    for e in (-1, 1):
        pts = [V((e * .030, .752, .066)), surf(e * .040, .715, .016), surf(e * .045, .665, .014), surf(e * .047, .615 - .012 * (e > 0), .015)]
        R("koerper", pts, .0062, BIEL, "stoff", 8); E("koerper", tuple(pts[-1] + V((0, -.016, .001))), (.0085, .018, .0085), "#cdd3dc", "metal", 10, 8)
    # naszywka: wykres (prawa strona postaci = -x)
    okr = lambda t: math.sqrt(max(.0, 1 - t * t * .985))
    lata(-.096, .600, .040, .040, okr, BIEL, .004); R("koerper", [surf(-.096 + .040 * math.cos(2 * PI * i / 32), .600 + .040 * math.sin(2 * PI * i / 32), .007) for i in range(33)], .0042, "#2a78d8", k=6)
    for i, (hh, k) in enumerate(((.022, "#2a78d8"), (.040, "#ffc21f"), (.031, "#2a78d8"))):
        x = -.096 + (i - 1) * .018; lata(x, .578 + hh / 2, .0062, hh / 2, lambda t: 1, k, .0085)
    R("koerper", [surf(-.122, .577, .010), surf(-.07, .577, .010)], .0022, CZARNY, k=5)
    # naszywka: tarcza BEN
    tarcza = lambda t: 1.0 if t > -.1 else max(.06, 1 - ((-t - .1) / .9) ** 1.7)
    ob = lata(.096, .598, .043, .046, tarcza, CZARNY, .004); R("koerper", [p + V((0, 0, .003)) for p in ob], .0036, BIEL, k=6)
    napis("koerper", "BEN", .096, .618, .030, "#ffd23c", .0085)
    for i, hh in enumerate((.014, .024, .019)):
        x = .096 + (i - 1) * .014; lata(x, .570 + hh / 2, .0045, hh / 2, lambda t: 1, BIEL, .008)
    # kieszenie i przeszycia
    for e in (-1, 1):
        R("koerper", [surf(e * .052, .525, .004), surf(e * .112, .445, .004)], .0075, CZARNY, k=8)
        E("koerper", tuple(surf(e * .057, .510, .013)), (.005, .013, .004), "#d5dbe4", "metal", 8, 6)
        szew("koerper", [surf(e * .030, y, .003) for y in (.440, .50, .53)] + [surf(e * x, .54, .003) for x in (.07, .11)] + [surf(e * .132, y, .003) for y in (.50, .44)] + [surf(e * x, .432, .003) for x in (.09, .05, .03)], "#ffc9bd", .012, .0017)
        szew("koerper", [surf(e * (.02 + .02 * i), .668 - .006 * math.sin(i), .003) for i in range(8)], "#ffc9bd", .012, .0017)
    # plecy
    szew("koerper", [surf(-.13 + .026 * i, .622, .003, True) for i in range(11)], "#ffc9bd", .012, .0017)
    napis("koerper", "STADT", 0, .545, .058, BIEL, .006, True)
    for y in (.503, .495): R("koerper", [surf(-.095 + .019 * i, y, .004, True) for i in range(11)], .0028, BIEL if y > .5 else "#ffc21f", k=5)

def dol():
    f0 = len(NODES["koerper"]["f"]); bryla("koerper", [(.295, .030, .060, 0), (.325, .105, .090, 0), (.362, .136, .108, 0), (.375, .128, .104, 0)], DZINS, splot); R("koerper", obwod(.350, -.006), .010, "#141318", "glanz", 8)
    E("koerper", (0, .350, .112), (.022, .016, .008), "#dfe4ec", "metal", 14, 10, e=.4); E("koerper", (0, .350, .119), (.012, .008, .004), CZARNY, "stoff", 8, 6, e=.4)
    ogn = [V((-.128, .352, .050)), V((-.156, .318, .058)), V((-.162, .282, .066)), V((-.142, .262, .083)), V((-.115, .285, .098)), V((-.090, .345, .108))]
    pts = []
    for a, b in zip(ogn, ogn[1:]):
        N = max(1, int((b - a).length / .0125)); pts += [a.lerp(b, i / N) for i in range(N)]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); q = t.orthogonal().normalized()
        if i % 2: q = t.cross(q)
        R("koerper", [p + (t * math.cos(2 * PI * k / 10) * .0095 + q * math.sin(2 * PI * k / 10) * .0062) for k in range(11)], .0022, "#d8dee8", "metal", 4)
    for s, e in (("l", 1), ("r", -1)):
        b, g, n = "bein_" + s, "schienbein_" + s, "fuss_" + s
        f0 = len(NODES[b]["f"]); E(b, (e * .088, .385, 0), (.070,) * 3, DZINS, "stoff", 24, 16); tkanina(b, f0, splot)
        T(b, [(e * .088, .385, 0), (e * .089, .30, .002), (e * .090, .225, 0)], [.070, .065, .060], DZINS, splot, 22)
        f0 = len(NODES[g]["f"]); E(g, (e * .090, .225, 0), (.060,) * 3, DZINS, "stoff", 20, 14); tkanina(g, f0, splot)
        T(g, [(e * .090, .225, 0), (e * .091, .15, -.002), (e * .092, .085, 0)], [.060, .056, .056], DZINS, splot, 22)
        ob_ = lambda y, r, x0: [(e * x0 + p[0], p[1], p[2]) for p in pierscien(y, r, r, 0)]
        R(g, ob_(.100, .057, .092), .012, "#8fb0d8", k=8); R(g, ob_(.116, .056, .092), .0032, "#e3b25a", k=4)
        for x0 in (-.047, .047): szew(b, [(e * .088 + x0, .37, .052), (e * .090 + x0 * .9, .25, .044)], "#e3a84a", .012, .0017)
        for nn, y, zz in ((b, .272, .0655), (g, .185, .0575)) if e > 0 else ((b, .300, .066),):  # dziury
            E(nn, (e * .089, y, zz - .007), (.030, .018, .010), "#f0c9a8", "skora", 20, 12)
            for i in range(6):
                yy = y - .014 + .0056 * i; R(nn, [(e * .089 - .033 + .004 * hsh(i, 1), yy, zz - .001), (e * .089, yy + .003 * (hsh(i, 2) - .5), zz + .005), (e * .089 + .033 - .004 * hsh(i, 3), yy + .002, zz - .001)], .0011, "#cfd9ea", "stoff", 4)
        R(g, [(e * .092, .095, 0), (e * .092, .062, .004)], .046, BIEL, k=16)
        E(n, (e * .093, .056, .032), (.072, .050, .112), RED, "glanz", 36, 24, e=.82)
        E(n, (e * .093, .019, .035), (.079, .019, .123), BIEL, "stoff", 36, 12, e=.7)
        R(n, [(e * .093 + math.sin(2 * PI * i / 40) * .079 * .97, .019, .035 + math.cos(2 * PI * i / 40) * .123 * .97) for i in range(41)], .0038, RED, "glanz", 6)
        E(n, (e * .093, .045, .112), (.055, .030, .040), BIEL, "glanz", 24, 16)
        R(n, [(e * .092 + p[0], p[1], p[2]) for p in pierscien(.098, .046, .048, .004)], .011, BIEL, "stoff", 10)
        E(n, (e * .093, .088, .046), (.034, .020, .042), BIEL, "stoff", 20, 12)
        for i in range(3):
            z = .030 + .024 * i; y = .108 - .006 * i
            R(n, [(e * .093 - .032, y - .012, z), (e * .093, y, z + .006), (e * .093 + .032, y - .012, z)], .0048, BIEL, "stoff", 6)
        for q in (-1, 1): R(n, [(e * .093 + q * .071, .040, -.02 + .0), (e * .093 + q * .070, .066, .03), (e * .093 + q * .064, .046, .085)], .0042, BIEL, "stoff", 6)

# ───────── głowa ─────────
def linia_wlosow(d):
    n = .035 * math.sin(d.x * 31 + d.z * 17) * math.sin(d.y * 23 + d.x * 11)
    ucho = abs(d.x) > .86 and -.35 < d.y < .12 and -.30 < d.z < .34
    return not ucho and (d.y > .60 + n or (d.z < .26 + n and d.y > -.56 + n) or (abs(d.x) > .80 + n and d.y > -.05 and d.z < .56))

def glowa_ben():
    n = "kopf"; kw = lin(WL)
    def kol(d, p):
        if linia_wlosow(d): return skala(kw, .85)
        r = max(0, 1 - math.hypot((abs(p.x) - .135) / .062, (p.y - .882) / .042)) if p.z > 0 else 0
        return skala(misch(lin(SK), lin("#f0605a"), r * 1.15), .965 + .05 * hsh(int(p.x * 900), int(p.y * 900)))
    E(n, HC, HR, kol, "skora", 64, 46)
    R(n, [(0, .70, -.01), (0, .79, -.004)], .058, SK, "skora", 22)
    for e in (-1, 1):
        E(n, (e * .220, .932, -.006), (.024, .048, .033), SK, "skora", 22, 16)
        R(n, [(e * .234, .962, -.004), (e * .243, .944, .008), (e * .241, .920, .010), (e * .230, .905, .012)], [.005, .006, .0055, .004], "#dd957c", "skora", 8)
        x = e * .080; z = G(x, .946, -.017).z; a = .046
        E(n, (x, .946, z), (a, a * 1.22, a * .62), "#fdfbf6", "oko", 28, 20)
        for i in range(16):
            px, py = e * (.075 + .085 * hsh(i, e + 2)), .874 + .034 * hsh(i, e + 5); E(n, tuple(G(px, py, .0006)), (.0036, .0036, .0018), "#b06a42", "skora", 6, 4)
    for i in range(7): E(n, tuple(G(-.034 + .0115 * i, .905 + .006 * hsh(i, 4), .001)), (.0024, .0024, .0012), "#b06a42", "skora", 6, 4)
    E(n, tuple(G(0, .888, .005)), (.027, .022, .027), misch_hex(SK, "#ea766a", .32), "skora", 24, 18)

def oczy():
    a = .046
    for s, e in (("l", 1), ("r", -1)):
        x, y = e * .080, .946; z = G(x, y, -.017).z
        node("oko_" + s, (x * .97, y - .004, z), "kopf"); n = "oko_" + s
        promien = lambda d, p: misch(lin(OKO), lin("#e3b04a"), max(0, -d.y) * .7 + .25 * max(0, math.sin(math.atan2(d.y, d.x) * 23))) if d.x * d.x + d.y * d.y < .78 else lin("#16452a")
        E(n, (x * .965, y - a * .08, z + a * .44), (a * .66, a * .82, a * .32), promien, "oko", 44, 28)
        E(n, (x * .96, y - a * .08, z + a * .68), (a * .36, a * .47, a * .15), "#0d0a0e", "oko", 20, 14)
        E(n, (x * .96 + a * .22, y + a * .24, z + a * .84), (a * .19, a * .21, a * .07), "#ffffff", "glanz", 14, 10)
        E(n, (x * .96 - a * .18, y - a * .36, z + a * .84), (a * .085, a * .085, a * .045), "#ffffff", "glanz", 8, 6)
        def powieka(dol_, zamk):  # siatka przylegająca do oka + ciemna krawędź (rzęsy)
            def buduj(nn):
                Nu, Nv = 18, 9; v, edge = [], []
                for j in range(Nv + 1):
                    for i in range(Nu + 1):
                        u = -1 + 2 * i / Nu; q = math.sqrt(max(0, 1 - u * u)); X = u * a * 1.07
                        if not dol_:
                            top = 1.27 * a * q + .002; bot = -1.22 * a * q if zamk else 1.0 * a * q - .002
                        else:
                            top = -1.27 * a * q - .002; bot = -a * (.50 + .22 * u * u) * q - (1 - q) * a * .4 if zamk else -1.20 * a * q
                        Y = top + (bot - top) * j / Nv
                        if zamk: Z = a * (.90 if dol_ else 1.03) * math.sqrt(max(0, 1 - (X / (1.22 * a)) ** 2 - (Y / (1.5 * a)) ** 2)) + .004
                        else: Z = a * .62 * math.sqrt(max(0, 1 - (X / a) ** 2 - (Y / (1.22 * a)) ** 2)) + (.0035 if not dol_ else -.003)
                        p = V((x + X, y + Y, z + Z)); v.append(p)
                        if j == Nv: edge.append(p + V((0, 0, .0012)))
                F = [[j * (Nu + 1) + i, (j + 1) * (Nu + 1) + i, (j + 1) * (Nu + 1) + i + 1, j * (Nu + 1) + i + 1] for j in range(Nv) for i in range(Nu)]
                add(nn, v, F, [lin(misch_hex(SK, "#d98a70", .12))] * len(v), "skora")
                R(nn, edge[1:-1], .0012 if dol_ else .0052, misch_hex(SK, "#c07a62", .5) if dol_ else "#2a1810", "stoff" if not dol_ else "skora", 6)
            return buduj
        for nazwa, d_ in (("powieka_", False), ("dolna_", True)):
            node(nazwa + s, (x, y, z), "kopf"); morf(nazwa + s, powieka(d_, False), powieka(d_, True))
        node("brew_" + s, (e * .084, 1.033, G(e * .084, 1.033, .01).z), "kopf")
        for i in range(70):
            u = i / 69; bx = e * (.036 + .096 * u); by = 1.022 + .017 * math.sin(PI * (u * .8 + .1)) + .007 * (hsh(i, e + 9) - .5)
            kosmyk("brew_" + s, [G(bx, by - .004, .004), G(bx + e * .012, by + .003, .011), G(bx + e * .024, by + .004, .006)], .0052 * (1 - .4 * u), lin("#4a2914"), .85 + .3 * hsh(i, 3))

# usta: (połowa szerokości, otwarcie, wygięcie kącików)
USTA = {"zamk": (.034, 0, .004), "usmiech": (.047, 0, .017), "szeroki": (.062, .038, .020), "otw": (.031, .032, .0), "okrzyk": (.042, .064, -.004), "sad": (.040, 0, -.015),
        "m1": (.037, .009, .008), "m2": (.039, .016, .008), "m3": (.036, .023, .006), "m4": (.044, .029, .008), "m5": (.040, .037, .004), "m6": (.045, .047, .004)}
def usta():
    y0 = .845
    for nazwa, (w, h, c) in USTA.items():
        n = "usta_" + nazwa; node(n, (0, y0, G(0, y0).z), "kopf")
        gora = lambda u: y0 + c * (u * u - .45) + (.006 if h > .02 else 0)
        dol_ = lambda u: gora(u) - h * math.sqrt(max(0, 1 - u * u))
        def pas(f0, f1, kol, off, mat="glanz", um=1.0):
            N = 20; v = []
            for j in range(5):
                for i in range(N + 1):
                    u = (-1 + 2 * i / N) * um; v.append(G(u * w, f0(u) + (f1(u) - f0(u)) * j / 4, off))
            add(n, v, [[j * 21 + i, (j + 1) * 21 + i, (j + 1) * 21 + i + 1, j * 21 + i + 1] for j in range(4) for i in range(N)], [lin(kol)] * len(v), mat)
        linia = lambda f, off, um=1.0: [G(um * (-1 + 2 * i / 12) * w, f(um * (-1 + 2 * i / 12)), off) for i in range(13)]
        warga = "#b8473f"
        if h == 0:
            R(n, linia(gora, .0035), [.0026 + .0035 * math.sin(PI * i / 12) for i in range(13)], "#8e332e", "glanz", 8)
            R(n, linia(lambda u: gora(u) - .011, .001, .5), [.001 + .0035 * math.sin(PI * i / 12) for i in range(13)], misch_hex(SK, "#d8645c", .5), "skora", 8)
        else:
            pas(gora, dol_, "#4d1016", .0025, "stoff")
            if h > .012:
                pas(gora, lambda u: gora(u) - min(.013, h * .34) * (1 - u * u * .5), "#fdfaf2", .0042, um=.84)
            if h > .022:
                pas(lambda u: dol_(u) + h * .36 * (1 - (u / .72) ** 2), dol_, "#e8606c", .0048, um=.72)
            R(n, linia(gora, .0055), .0044, warga, "glanz", 8); R(n, linia(dol_, .0055), .0054, warga, "glanz", 8)
        for e in (-1, 1): R(n, [G(e * (w - .001), gora(1) + .007, .002), G(e * (w + .006), gora(1) - .006, .002)], .0022, "#a8503f", "skora", 5)

def wlosy_ben():
    plyw = lambda d: (.55, -.05, -1) if d.y > .55 else (d.x * .25, -1, -.3)
    wlosy("kopf", HC, HR, linia_wlosow, plyw, 6000, .062, .0046, WL, .055)
    wlosy("kopf", HC, (HR[0] * 1.025, HR[1] * 1.035, HR[2] * 1.03), lambda d: linia_wlosow(d) and d.y > -.25 and (d.z < .2 or d.y > .72) and (abs(d.x) < .82 or d.y > .5), plyw, 2400, .085, .0048, JAS, .075, seed=5)
    # grzywka zaczesana do góry: kosmyki po krzywej od linii czoła w górę i do tyłu
    E("grzywka", (.012, 1.130, .045), (.118, .050, .085), WL, "fell", 32, 20)
    rnd = random.Random(11)
    def bez(a, b, c, d, t): return a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3
    for i in range(1700):
        u = rnd.uniform(-1, 1); g = rnd.random() ** 1.3; X = u * (.160 - .03 * g); Y = 1.076 + .062 * g - .022 * u * u + .008 * math.sin(u * 7.5) + rnd.uniform(-.012, .012)
        p0 = G(X, Y, -.006); k = (1 - .55 * u * u) * (1 - .45 * g) * rnd.uniform(.82, 1.12); los = lambda q: V((rnd.uniform(-q, q), rnd.uniform(-q, q), rnd.uniform(-q, q)))
        p1 = p0 + V((-.004 + .008 * u, .088 * k, .042 * k)) + los(.012)
        p2 = p0 + V((.050 * k + .010 * u, .140 * k, .000)) + los(.012)
        p3 = p0 + V((.085 * k + .008 * u, .098 * k, -.085)) + los(.016)
        kosmyk("grzywka", [bez(p0, p1, p2, p3, t / 7) for t in range(8)], .0046, lin(JAS if rnd.random() < .28 else WL), rnd.uniform(.82, 1.2))
    for i in range(260):  # drobne włoski rozmywają linię czoła
        u = rnd.uniform(-1, 1); p0 = G(u * .17, 1.074 - .024 * u * u + .008 * math.sin(u * 7.5) + rnd.uniform(-.012, .012), .0005); q = rnd.uniform(-.008, .012)
        kosmyk("kopf", [p0, p0 + V((q * .5, .012, .004)), p0 + V((q + .006, .024, .000))], .0016, lin(JAS), rnd.uniform(.9, 1.2))

def ben():
    szkielet_ben(); tulow(); rekawy(); dol(); glowa_ben(); oczy(); usta(); wlosy_ben()

# ───────── budowa, eksport, arkusz ─────────
def eksport(wys):
    ys = [v.y for d in NODES.values() for v in d["v"]]; y0 = min(ys); s = 1.22 / (max(ys) - y0); obj = {}
    Tr = lambda v: V((v.x * s, (v.y - y0) * s, v.z * s))
    for n, d in NODES.items():
        piv = Tr(d["p"]); me = bpy.data.meshes.new(n); me.from_pydata([B(Tr(v) - piv) for v in d["v"]], [], d["f"])
        for m in wys: me.materials.append(m)
        for poly, mi in zip(me.polygons, d["m"]): poly.material_index = mi; poly.use_smooth = True
        me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", [x for c in d["c"] for x in c]); me.update()
        o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); obj[n] = (o, piv)
        if d.get("morf"):
            o.shape_key_add(name="Basis"); k = o.shape_key_add(name="zu", from_mix=False)
            for start, cel in d["morf"]:
                for i, v in enumerate(cel): k.data[start + i].co = B(Tr(v) - piv)
    for n, (o, piv) in obj.items():
        par = NODES[n]["par"]
        if par: o.parent = obj[par][0]; o.location = B(piv - obj[par][1])
        else: o.location = B(piv)
    bpy.ops.object.select_all(action="DESELECT")
    for o, _ in obj.values(): o.select_set(True)
    q = "wynik/ben14.glb"; bpy.ops.export_scene.gltf(filepath=q, export_format="GLB", use_selection=True, export_yup=True, export_morph=True, export_morph_normal=True)
    kb = os.path.getsize(q) / 1000; print("ben14", round(kb), "kB, skala", round(s, 3)); assert kb <= 12000, "za duży"
    root = bpy.data.objects.new("ben", None); bpy.context.collection.objects.link(root)
    for n, (o, _) in obj.items():
        o.name = n
        if not NODES[n]["par"]: o.parent = root
    return root, [o for o, _ in obj.values()]

def main_ben():
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs("wynik", exist_ok=True)
    wys = [material(n, r) for n, r in MATS]; sc = bpy.context.scene
    NODES.clear(); SUKNO.clear(); ben(); meszek(15000, .0072)
    root, obj = eksport(wys)
    def ustaw(o_lista, usta_="usmiech", zam=0.0, smiech=0.0):
        for o in o_lista:
            baza = o.name.split(".")[0]
            if baza.startswith("usta_"): o.hide_render = baza != "usta_" + usta_
            if baza.startswith(("powieka_", "dolna_")):
                o.data = o.data.copy(); o.data.shape_keys.key_blocks["zu"].value = zam if baza.startswith("powieka_") else smiech
    def klon():
        m = {root: root.copy()}
        for o in obj: m[o] = o.copy()
        for o, k in m.items():
            bpy.context.collection.objects.link(k)
            if o.parent: k.parent = m[o.parent]
        return m[root], [m[o] for o in obj]
    kopie = [klon() for _ in range(3)]; twarze = [klon() for _ in range(4)]
    ustaw(obj)
    for k, (r, ob) in enumerate(kopie): ustaw(ob); r.location = (-.33 + .66 * k, 0, 0); r.rotation_euler.z = (PI / 2, PI, -PI / 4)[k]
    root.location = (-.99, 0, 0)
    for k, ((r, ob), st) in enumerate(zip(twarze, (("usmiech", 0, 0), ("szeroki", 0, .9), ("okrzyk", 0, 0), ("m3", .5, 0)))):
        ustaw(ob, *st); r.location = (-.93 + .62 * k, 0, -5); r.rotation_euler.z = (0, -.45, 0, .45)[k]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin("#bcd6e6"); bg.inputs["Strength"].default_value = .75
    for rot, e in (((50, 0, -35), 2.6), ((65, 0, 120), 1.2)):
        L = bpy.data.lights.new("s", "SUN"); L.energy = e; L.angle = .2; o = bpy.data.objects.new("s", L); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.view_settings.view_transform = "Standard"
    el = math.radians(6)
    for plik, cel, skalaK, rx, ry in (("benneu", V((0, 0, .63)), 2.66, 1000, 540), ("benneu_twarz", V((0, 0, -5 + .97)), 2.48, 1000, 300)):
        cam.location = cel + V((0, -math.cos(el), math.sin(el))) * 3; cam.rotation_euler = (PI / 2 - el, 0, 0); cam.data.ortho_scale = skalaK
        sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.filepath = os.path.abspath(f"wynik/{plik}.png"); bpy.ops.render.render(write_still=True)
main_ben()
