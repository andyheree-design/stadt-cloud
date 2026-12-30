# Gołąb miejski do E14 → wynik/taube14.glb + arkusz wynik/taube.png. Pomocniki (lin, ell, rura, zbuduj…) z tiere14.py.
# Układ: metry, y w górę, przód +z, stopy y=0, lewa strona = +x. Skrzydła: falt_* = złożone; fluegel_*{fluegel2_*} = rozłożone (komponent przełącza).
exec(open("tools/blender/tiere14.py", encoding="utf-8").read().replace("\nmain()", ""))
MATS[:] = [("piora", .62), ("glanz", .16), ("tecza", .24), ("oko", .03), ("skora", .4)]
SZARY, JASNY, CIEMNY, LOTKA, GLOWA = "#8b99b3", "#c3ccdb", "#333949", "#4b5369", "#66748f"
ZIEL, FIOL, NOGA, DZIOB = "#17c48a", "#9a3fd6", "#ee6f7e", "#3d3a44"

def pioro(n, p, d, nrm, L, w, c0, c1, mat="piora", curl=0.0):  # płaskie pióro ze stosiną i jaśniejszym brzegiem
    p, d, nrm = V(p), V(d).normalized(), V(nrm)
    nrm = (nrm - d * nrm.dot(d)).normalized(); side = d.cross(nrm)
    A, B_ = lin(c0), lin(c1); v, c = [], []
    for u, q in ((0, .5), (.3, .95), (.62, .95), (.86, .66)):
        m = p + d * L * u + nrm * curl * u * u; kol = misch(A, B_, u * u)
        rim = misch(kol, lin("#ffffff"), .16 * u)
        v += [m - side * w * q * .5, m + nrm * w * .13, m + side * w * q * .5]; c += [rim, misch(kol, lin("#10131c"), .22), rim]
    v.append(p + d * L + nrm * curl); c.append(misch(B_, lin("#ffffff"), .2))
    F = []
    for s in range(3):
        for k in (0, 1): F.append([s * 3 + k, s * 3 + k + 1, s * 3 + k + 4, s * 3 + k + 3])
    F += [[9, 10, 12], [10, 11, 12]]
    add(n, v, F, c, mat)

def plaszcz(n, c, r, N, maska, L, w, kolor, mat="piora", flow=(0, -.45, -1), rx=0.0, lift=.16, seed=1):  # pióra konturowe na elipsoidzie
    R = Matrix.Rotation(rx, 3, "X"); c = V(c)
    for i in range(N):
        y = 1 - 2 * (i + .5) / N; rr = math.sqrt(1 - y * y); a = 2.39996 * i
        d = V((rr * math.sin(a), y, rr * math.cos(a)))
        p = c + R @ V((d.x * r[0], d.y * r[1], d.z * r[2])); nrm = (R @ V((d.x / r[0], d.y / r[1], d.z / r[2]))).normalized()
        if not maska(d, p): continue
        f = V(flow(p) if callable(flow) else flow); tg = f - nrm * f.dot(nrm)
        if tg.length < .15: tg = V((0, -1, 0)) - nrm * -nrm.y
        k = tg.normalized() + nrm * lift + V((hsh(i, seed) - .5, hsh(i, seed + 1) - .5, hsh(i, seed + 2) - .5)) * .22
        baza, czub = kolor(d, p, i); j = L * (.8 + .4 * hsh(i, seed + 3))
        pioro(n, p - nrm * .004, k, nrm, j, w, baza, czub, mat, -.006)

BC, BR, BRX = V((0, .36, -.02)), (.19, .178, .245), -.22
HC, HR = V((0, .675, .19)), (.128, .118, .128)
EY, EA = .66, .054  # kąt oka od przodu, promień

def koerper():
    n = "koerper"; node(n, (0, .30, 0))
    brzuch = lambda d, p: misch(lin(SZARY), lin(JASNY), (-d.y - .05) * 1.8)
    ell(n, BC, BR, brzuch, "piora", 36, 24, rot=(BRX, 0, 0))
    def kol(d, p, i):
        if d.z > .45 and d.y > .05: return (("#3e8f86", ZIEL) if hsh(i, 9) > .5 else ("#6c4f9c", FIOL))  # wole mieni się
        if d.y < -.25: return "#a7b2c6", "#d9dfe9"
        return (SZARY, ("#a3b0c8", "#97a5bf", "#b1bcd0")[i % 3])
    plaszcz(n, BC, BR, 1500, lambda d, p: True, .060, .030, kol, rx=BRX)

def hals():
    node("hals", (0, .45, .10), "koerper")
    pts = [(0, .40, .09), (0, .49, .14), (0, .57, .165), (0, .645, .185)]; rad = [.135, .108, .09, .088]
    pas = lambda y: misch(lin(FIOL), lin(ZIEL), (y - .515) * 22)
    rura("hals", pts, rad, "#3c6f78", "tecza", 20)
    for j in range(13):
        u = j / 12 * 2.999; s = int(u); f = u - s
        m = V(pts[s]).lerp(V(pts[s + 1]), f); r = rad[s] + (rad[s + 1] - rad[s]) * f
        ile = 30
        for i in range(ile):
            a = 2 * PI * (i + .5 * (j % 2)) / ile; nrm = V((math.sin(a), .15, math.cos(a))).normalized()
            y = m.y + .006 * math.sin(i * 7.3)
            if y < .535: baza, czub = ("#4a2a78", FIOL) if (i + j) % 4 else ("#6a2f8f", "#d063d6")
            elif y < .615: baza, czub = ("#0f6b58", ZIEL) if (i + j) % 4 else ("#127a7c", "#5ff0b0")
            else: baza, czub = ("#4f6680", "#5f8f98")
            pioro("hals", m + nrm * r * .97 + V((0, .012, 0)), V((0, -1, 0)) + nrm * .12, nrm, .048, .021, baza, czub, "tecza" if y < .615 else "piora")

def R_oka(e): return Matrix.Rotation(e * EY, 3, "Y")
def srodek_oka(e): return HC + V((e * math.sin(EY) * .100, .016, math.cos(EY) * .100))

def kopf():
    n = "kopf"; node(n, (0, .62, .175), "hals")
    ell(n, HC, HR, GLOWA, "piora", 30, 22)
    oczy = [srodek_oka(e) for e in (-1, 1)]
    wolne = lambda d, p: all((p - q).length > EA * 1.22 for q in oczy) and not (d.z > .83 and -.55 < d.y < .25)
    plaszcz(n, HC, HR, 900, wolne, .034, .017, lambda d, p, i: (GLOWA, ("#7f8da8", "#73819c", "#8795ae")[i % 3]), flow=(0, -.35, -1), seed=11)
    for i in range(7):  # zawadiacki czubek
        x = (i - 3) * .011
        pioro(n, (x, .782, .215 - .004 * abs(i - 3)), ((i - 3) * .2, .75, .25 - .2 * (i % 2)), (0, .2, 1), .085 - .011 * abs(i - 3), .018, GLOWA, "#b7c3da", curl=-.035)
    for e in (-1, 1):
        R, q = R_oka(e), srodek_oka(e); P = lambda x, y, z: q + R @ V((x, y, z)); rot = (0, e * EY, 0); o = "oko_" + ("l" if e > 0 else "r")
        node(o, q, n)
        ell(o, q, (EA, EA, EA * .8), "#f4efe6", "oko", 26, 18, rot=rot)
        iris = lambda d, p, q=q: misch(lin("#ffa51e"), lin("#d63c0a"), max(0, (p - q).length * 0 + d.x * d.x + d.y * d.y - .25) * 1.5 + .22 * max(0, math.sin(math.atan2(d.y, d.x) * 19)))
        ell(o, P(0, 0, EA * .48), (EA * .80, EA * .80, EA * .40), iris, "oko", 36, 22, rot=rot)
        ell(o, P(-e * .003, 0, EA * .79), (EA * .42, EA * .46, EA * .14), "#08060a", "oko", 20, 14, rot=rot)
        ell(o, P(.013, .017, EA * .93), (.0105, .012, .004), "#ffffff", "glanz", 12, 8, rot=rot)
        ell(o, P(-.012, -.015, EA * .93), (.0048, .0048, .003), "#ffffff", "glanz", 8, 6, rot=rot)
        pts = [P(EA * 1.06 * math.cos(a), EA * 1.06 * math.sin(a), EA * .30) for a in (2 * PI * i / 40 for i in range(41))]
        rura(n, pts, .0065, "#e9e4dc", "skora", 8)  # obrączka oczna
        # powieka: czasza kuli nad okiem, oś obrotu = lokalne x oka
        lid = "lid_" + ("l" if e > 0 else "r"); node(lid, q, n)
        os_ = V((-e * .16, math.cos(.30), -math.sin(.30))).normalized(); a_ = os_.orthogonal().normalized(); b_ = os_.cross(a_)
        K, M = 40, 10; v = []
        for j in range(M + 1):
            th = math.radians(66) * j / M
            for i in range(K):
                ph = 2 * PI * i / K; dv = os_ * math.cos(th) + (a_ * math.cos(ph) + b_ * math.sin(ph)) * math.sin(th)
                v.append(q + R @ (dv * EA * 1.10))
        F = [[j * K + i, (j + 1) * K + i, (j + 1) * K + (i + 1) % K, j * K + (i + 1) % K] for j in range(M) for i in range(K)]
        add(lid, v, F, [lin("#5d6a86")] * len(v), "skora")
        rura(lid, v[M * K:] + [v[M * K]], .0052, "#39405a", "skora", 6)
    # dziób górny z woskówką
    rura(n, [(0, .668, .285), (0, .662, .325), (0, .652, .362), (0, .634, .388)], [.040, .029, .017, .007], DZIOB, "glanz", 18)
    for e in (-1, 1):
        ell(n, (e * .017, .694, .314), (.022, .017, .040), "#f4f1ec", "skora", 18, 12, rot=(.2, e * .28, 0))
        ell(n, (e * .022, .687, .348), (.0045, .003, .011), "#8b8189", "skora", 8, 6)
    s = "schnabel"; node(s, (0, .645, .28), "kopf")
    rura(s, [(0, .636, .280), (0, .632, .325), (0, .631, .360), (0, .634, .376)], [.027, .018, .010, .005], "#57505c", "skora", 14)
    for e in (-1, 1):  # bezczelny półuśmiech
        rura(n, [(e * .040, .650, .296), (e * .056, .650, .280), (e * .066, .662, .264)], [.005, .0042, .003], "#2a2730", "skora", 6)

def na_boku(e, y, z, off):  # punkt na boku tułowia (układ lokalny elipsoidy)
    q = 1 - (y / BR[1]) ** 2 - (z / BR[2]) ** 2
    return BC + Matrix.Rotation(BRX, 3, "X") @ V((e * (BR[0] * math.sqrt(max(.03, q)) + off), y, z))

def falt():
    for s, e in (("l", 1), ("r", -1)):
        n = "falt_" + s; node(n, (e * .17, .44, .07), "koerper")
        RX = Matrix.Rotation(BRX, 3, "X")
        ell(n, BC + RX @ V((e * .155, .005, -.035)), (.052, .105, .165), "#8f9cb5", "piora", 24, 16, rot=(BRX - .1, 0, 0))
        for j in range(6):  # pokrywy: rząd wyższy leży na niższym
            ile = 11 - (j > 3)
            for i in range(ile):
                y = .095 - .030 * j + .006 * math.sin(i * 5 + j); z = .12 - .021 * i - .008 * (j % 2) - .012 * j
                p = na_boku(e, y, z, .040 - .0045 * j)
                t = na_boku(e, y - .030, z - .085, .040 - .0045 * j)
                pasek = j in (3, 5) and i > 2
                pioro(n, p, t - p, V((e, .15, 0)), .060 + .009 * j + .004 * i, .034, "#98a5be" if not pasek else "#8d9ab4", CIEMNY if pasek else ("#bdc7da", "#b1bcd2", "#c8d1e1")[(i + j) % 3], curl=.004)
        for i in range(7):  # lotki pierwszorzędowe krzyżują się nad ogonem
            p = na_boku(e, -.005 - .014 * i, -.07 + .006 * i, .030 - .002 * i)
            t = BC + RX @ V((e * (.045 - .004 * i), .02 - .012 * i, -.355 + .012 * i))
            pioro(n, p, t - p, V((e, .35, 0)), (t - p).length, .040, LOTKA, CIEMNY, curl=.012)

def fluegel():
    UP, C = V((0, 1, 0)), V((0, 0, -1))
    for s, e in (("l", 1), ("r", -1)):
        S = V((e, 0, 0)); sh = V((e * .15, .45, .02)); wr = sh + S * .21; n, m = "fluegel_" + s, "fluegel2_" + s
        node(n, sh, "koerper"); node(m, wr, n)
        rura(n, [sh, sh.lerp(wr, .5) + V((0, .004, .012)), wr], [.040, .028, .021], SZARY, "piora", 12)
        rura(m, [wr, wr + S * .08, wr + S * .15 + C * .02], [.021, .015, .007], SZARY, "piora", 10)
        for i in range(10):
            p = sh + S * (.01 + .022 * i) + V((0, -.001 * i, 0))
            pioro(n, p, C + S * (.04 + .025 * i), UP, .215, .046, "#8593ae", CIEMNY if i % 1 == 0 else LOTKA, curl=.006)
        for i in range(11):
            u = i / 10; p = wr + S * (.11 * u) + C * (.012 * u)
            pioro(m, p + V((0, -.002 * u, 0)), C * (1 - u * .93) + S * (.16 + u * .84), UP, .22 + .09 * math.sin(u * 2.4), .046, LOTKA, CIEMNY, curl=.012)
        for strona in (1, -1):
            for wiersz, (L, off, cofn) in enumerate(((.135, .007, .022), (.090, .013, .008), (.055, .019, -.004))):
                kol = (("#98a5be", CIEMNY), ("#9eabc4", "#c5cede"), ("#8593ae", "#aab6cd"))[wiersz]
                for i in range(12):
                    p = sh + S * (.0 + .0185 * i) + C * (cofn - .006) + V((0, off * strona, 0))
                    pioro(n, p, C + S * (.05 + .02 * i), UP * strona, L, .034, *kol)
                for i in range(7):
                    p = wr + S * (.017 * i) + C * (cofn - .006 + .002 * i) + V((0, off * strona, 0))
                    pioro(m, p, C + S * (.4 + .12 * i), UP * strona, L * .92, .030, *kol)

def schwanz():
    n = "schwanz"; node(n, (0, .34, -.21), "koerper")
    for i in range(11):
        k = (i - 5) / 5
        pioro(n, (k * .055, .338 - .012 * abs(k) - .0015 * i, -.19), (k * .36, -.17, -1), (0, 1, -.1), .245 - .03 * k * k, .062, "#6d7892", "#20242f", curl=.012)
        pioro(n, (k * .055, .348 - .012 * abs(k) - .0015 * i, -.19), (k * .36, -.14, -1), (0, 1, -.1), .150 - .02 * k * k, .054, "#76829d", "#8793ad", curl=.008)
    plaszcz(n, (0, .340, -.205), (.075, .055, .075), 170, lambda d, p: d.z < .5, .060, .028, lambda d, p, i: (SZARY, "#a9b5cc"), flow=(0, -.15, -1), seed=23)

def nogi():
    for s, e in (("l", 1), ("r", -1)):
        b, f = "bein_" + s, "fuss_" + s; x = e * .082
        node(b, (x, .235, .0)); node(f, (x, .048, .008), b)
        ell(b, (x, .212, -.005), (.050, .066, .056), "#a7b2c6", "piora", 18, 12)
        plaszcz(b, (x, .212, -.005), (.050, .066, .056), 130, lambda d, p: d.y < .5, .040, .022, lambda d, p, i: ("#98a5be", "#cbd3e2"), flow=(0, -1, -.2), seed=31 + e)
        def luski(nd, pts, r0, r1, ile):
            P = [V(q) for q in pts]; Q, R = [], []
            for i in range(ile + 1):
                u = i / ile * (len(P) - 1); j = min(int(u), len(P) - 2)
                Q.append(P[j].lerp(P[j + 1], u - j)); R.append((r0 + (r1 - r0) * i / ile) * (1.13 if i % 3 == 1 else 1.0 if i % 3 == 2 else .9))
            rura(nd, Q, R, NOGA, "skora", 10)
        luski(b, [(x, .18, -.005), (x, .11, .0), (x, .048, .008)], .023, .019, 27)
        ell(f, (x, .034, .010), (.026, .022, .030), NOGA, "skora", 16, 10)
        for dx, dz, L in ((-.052, .075, 1), (0, .105, 1), (.052, .075, 1), (0, -.058, 0)):
            kon = V((x + dx, .012, .010 + dz)); pocz = V((x, .032, .012))
            srod = pocz.lerp(kon, .55) + V((0, .010, 0))
            luski(f, [pocz, srod, kon], .0165, .0105, 15)
            kier = (kon - srod); kier.y = 0; kier.normalize()
            rura(f, [kon + V((0, .003, 0)), kon + kier * .016 + V((0, .002, 0)), kon + kier * .028 + V((0, -.008, 0))], [.0068, .0045, .0015], "#3a2b33", "glanz", 8)

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs("wynik", exist_ok=True)
    wys = [material(n, r) for n, r in MATS]; sc = bpy.context.scene
    bs = wys[2].node_tree.nodes["Principled BSDF"]; bs.inputs["Metallic"].default_value = .5
    koerper(); hals(); kopf(); falt(); fluegel(); schwanz(); nogi()
    root, obj = zbuduj("taube14", .8, wys)
    assert os.path.getsize("wynik/taube14.glb") < 12 * 1024 * 1024
    def widok(x, z, yaw, rozl, s=1.0):
        q = kopia(root, obj); q.location = (x, 0, z); q.rotation_euler.z = yaw; q.scale = (s, s, s)
        def idz(o):
            nm = o.name.split(".")[0].replace("taube14_", "")
            base = [c.name for c in obj if c.data == o.data] if o.type == "MESH" else [""]
            nm = base[0].replace("taube14_", "") if base[0] else ""
            if nm.startswith("fluegel"): o.hide_render = not rozl
            if nm.startswith("falt"): o.hide_render = rozl
            for c in o.children: idz(c)
        idz(q)
    for o in [root] + obj: o.hide_render = True
    for k, yaw in enumerate((0, -PI / 4, PI / 2, PI * .8)): widok(-1.2 + .8 * k, 1.02, yaw, False)
    widok(-.75, -.33, -.5, False, 1.75); widok(.62, .1, 0, True)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 3.2; cam.location = (0, -8, 1.82); cam.rotation_euler = (math.radians(83), 0, 0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin("#bcd6e6"); bg.inputs["Strength"].default_value = .75
    for rot, en in (((50, 0, -35), 2.6), ((65, 0, 120), 1.2)):
        L = bpy.data.lights.new("s", "SUN"); L.energy = en; L.angle = .2; o = bpy.data.objects.new("s", L); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.render.resolution_x, sc.render.resolution_y = 1000, 700
    sc.view_settings.view_transform = "Standard"; sc.render.filepath = os.path.abspath("wynik/taube.png"); bpy.ops.render.render(write_still=True)
main()
