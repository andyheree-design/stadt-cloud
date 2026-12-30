# E15: Patrick (wielki zając), kartofel, choinka → wynik/patrick15.glb, kartoffel15.glb, baum15.glb + wynik/memes.png.
# Układ i narzędzia z tiere14.py (y w górę, przód +z, lewa = +x, początek węzła = staw).
import os, sys
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiere14.py"), encoding="utf-8").read()
assert _q.rstrip().endswith("\nmain()"); exec(compile(_q.rstrip()[:-6], "tiere14.py", "exec"))

def patrick():   # stoi; do siedzenia na tronie silnik zgina bein (biodro) i unter (kolano)
    F1, F2, BAUCH, DUNKEL, SCHW, ROSA = "#9a7550", "#6f5136", "#e9dcc4", "#4b3524", "#1d1613", "#c98d7c"
    node("koerper", (0, .42, 0)); node("kopf", (0, .86, .02), "koerper"); node("kiefer", (0, .905, .11), "kopf"); node("schwanz", (0, .44, -.17), "koerper")
    for s, e in (("l", 1), ("r", -1)):
        node("ohr_" + s, (e * .055, 1.09, -.02), "kopf"); node("lid_" + s, (e * .112, 1.005, .10), "kopf"); node("arm_" + s, (e * .135, .78, .05), "koerper")
        node("bein_" + s, (e * .105, .43, 0), "koerper"); node("unter_" + s, (e * .118, .24, .02), "bein_" + s)
    # agouti: ciemniejszy grzbiet, plamki, kremowy brzuch
    def fell(d, p):
        g = misch(lin(F1), lin(F2), max(0, -d.z) * .8 + .35 * hsh(int(p.x * 90) + 57 * int(p.y * 90), int(p.z * 90)))
        return g
    def bauch(d, p):
        g = fell(d, p); return misch(g, lin(BAUCH), (1.08 - math.hypot(p.x / .115, (p.y - .55) / .27)) * 4) if p.z > 0 else g
    ell("koerper", (0, .54, -.01), (.185, .235, .165), bauch, nu=46, nv=34, fu=(0, -1, -.15))
    ell("koerper", (0, .74, .01), (.135, .15, .125), bauch, nu=40, nv=26, fu=(0, -1, -.1))
    ell("koerper", (0, .865, .015), (.098, .085, .092), fell, nu=34, nv=20, fu=(0, -1, 0))   # szyja
    # głowa zająca: wydłużony pysk, oczy z boku
    kf = lambda d, p: misch(fell(d, p), lin(BAUCH), max((.93 - p.y) * 16 if p.z > .02 else 0, (1 - math.hypot((abs(p.x) - .112) / .05, (p.y - 1.005) / .06, (p.z - .10) / .07)) * 2.5))
    ell("kopf", (0, 1.0, .03), (.125, .122, .135), kf, nu=48, nv=34, fu=lambda p: p - V((0, .95, .26)))
    rura("kopf", [(0, .975, .08), (0, .962, .150), (0, .952, .205), (0, .948, .232)], [.098, .082, .066, .050], F1, k=24, fu=(0, -.1, -1))
    for e in (-1, 1):
        ell("kopf", (e * .032, .935, .222), (.043, .036, .040), BAUCH, fu=lambda p: p - V((0, .95, .30)))
        # duże bursztynowe oko z ciemną oprawą
        c = (e * .108, 1.005, .098)
        ell("kopf", c, (.036, .050, .046), SCHW, "glanz", 26, 18, rot=(0, e * .65, 0))
        ell("kopf", (e * .117, 1.005, .108), (.033, .043, .040), lambda d, p: misch(lin("#c9781e"), lin("#f3b04a"), .5 + .5 * math.sin(math.atan2(d.y, d.x) * 19)), "oko", 40, 26, rot=(0, e * .65, 0))
        ell("kopf", (e * .131, 1.003, .124), (.021, .029, .025), "#0b0808", "oko", 24, 16, rot=(0, e * .65, 0))
        ell("kopf", (e * .143, 1.018, .143), (.0075, .0085, .006), "#ffffff", "glanz", 12, 8)
        for i in range(4):
            y = .945 - i * .012; rura("kopf", [(e * .05, y, .245), (e * .15, y + .02 - i * .012, .245), (e * .27, y + .03 - i * .03, .19)], [.0022, .0018, .0009], "#f4ecdc", "glanz", 5)
        for i in range(4): ell("kopf", (e * (.030 + .013 * i), .940 - .010 * (i % 2), .258 - .004 * i), (.0026,) * 3, DUNKEL, nu=8, nv=6)
        rura("kopf", [(e * .012, .968, .272), (e * .024, .973, .264)], [.0055, .004], SCHW, "glanz", 8)     # nozdrza
        rura("kopf", [(e * .058, 1.066, .112), (e * .096, 1.072, .102), (e * .128, 1.052, .080)], [.008, .013, .007], DUNKEL, k=10, fu=(0, 0, -1))  # brew = wyraz znudzenia
        lid = "lid_" + ("l" if e > 0 else "r")
        ell(lid, (e * .118, 1.005, .108), (.041, .053, .048), F2, rot=(0, e * .65, 0), nu=26, nv=18)          # powieka: silnik skaluje ją od góry
    ell("kopf", (0, .966, .262), (.024, .017, .016), ROSA, "glanz")
    rura("kopf", [(0, .953, .272), (0, .922, .264)], .0032, SCHW, k=6)
    # żuchwa: osobny węzeł do ziewania
    ell("kiefer", (0, .902, .185), (.050, .026, .062), BAUCH, fu=(0, -.3, -1)); ell("kiefer", (0, .915, .190), (.036, .010, .048), "#8d2f35", "glanz"); ell("kiefer", (0, .922, .205), (.022, .008, .034), "#e57f86", "glanz")
    ell("kopf", (0, .925, .185), (.038, .012, .046), "#4a1218", "glanz")
    for e in (-1, 1): ell("kopf", (e * .0095, .908, .240), (.009, .020, .006), "#fffdf2", "glanz", e=.5)
    for s, e in (("l", 1), ("r", -1)):
        n = "ohr_" + s; w = .15; q = lambda dy, dz=0: (e * .055 + e * math.sin(w) * dy, 1.09 + math.cos(w) * dy, -.02 + dz - dy * .10)
        ell(n, q(.215), (.047, .245, .026), lambda d, p: misch(fell(d, p), lin(SCHW), (d.y - .66) * 7), rot=(-.10, 0, -e * w), nu=30, nv=34, fu=(0, 1, 0))
        ell(n, q(.205, .022), (.028, .200, .010), lambda d, p: misch(lin("#d9a893"), lin("#8a5a4a"), abs(d.x) * 1.1), rot=(-.10, 0, -e * w), nu=22, nv=26)
        a = "arm_" + s
        rura(a, [(e * .130, .785, .045), (e * .172, .680, .085), (e * .150, .565, .160), (e * .125, .500, .190)], [.060, .046, .034, .030], F1, k=18, fu=(0, -1, .2))
        ell(a, (e * .122, .478, .200), (.034, .044, .038), F2, fu=(0, -1, 0))
        for i in (-1, 0, 1): ell(a, (e * .122 + i * .017, .446, .212), (.0115, .018, .014), F1, nu=12, nv=8)
        b, u = "bein_" + s, "unter_" + s
        ell(b, (e * .112, .345, .005), (.092, .150, .112), fell, nu=36, nv=26, fu=(0, -1, 0))
        rura(u, [(e * .118, .265, .02), (e * .122, .150, -.01), (e * .124, .070, -.02)], [.066, .043, .035], F1, k=18, fu=(0, -1, 0))
        ell(u, (e * .126, .044, .085), (.055, .044, .170), lambda d, p: misch(lin(F1), lin(BAUCH), (p.z - .13) * 10), nu=34, nv=22, fu=(0, 0, 1))
        for i in (-1, 0, 1): ell(u, (e * .126 + i * .030, .034, .240 - .012 * abs(i)), (.020, .025, .030), F1, nu=14, nv=10)
    ell("schwanz", (0, .455, -.195), (.060, .066, .056), lambda d, p: misch(lin("#fffaf0"), lin(SCHW), (d.y - .1) * 4), fu=(0, 0, -1))

def omin_p(n, p):
    if n != "kopf": return False
    return any(math.hypot(p.x - e * .125, (p.y - 1.005) / 1.25, p.z - .11) < .047 for e in (-1, 1)) or (p.z > .225 and p.y < .98 and abs(p.x) < .03)

def kartoffel():   # własny kartofel: gruszkowaty, skórka z oczkami, falbanka z frytek, szpilki rąk i nóg
    A, B2, D, POM = "#e9b04a", "#c98529", "#8d5718", "#f6cf6a"
    node("koerper", (0, .30, 0)); node("mund", (0, .60, .20), "koerper"); node("rock", (0, .46, 0), "koerper")
    for s, e in (("l", 1), ("r", -1)): node("arm_" + s, (e * .235, .62, 0), "koerper"); node("bein_" + s, (e * .09, .30, 0)); node("lid_" + s, (e * .075, .80, .19), "koerper"); node("braue_" + s, (e * .075, .905, .18), "koerper")
    skora = lambda d, p: misch(misch(lin(A), lin(POM), max(0, d.y) * .6), lin(B2), .55 * hsh(int(p.x * 70) + 31 * int(p.y * 70), int(p.z * 70)) + max(0, -d.y) * .35)
    ell("koerper", (0, .58, 0), (.255, .315, .215), skora, nu=56, nv=44, e=.94); ell("koerper", (0, .80, 0), (.205, .220, .180), skora, nu=50, nv=36)
    for i in range(46):   # oczka i grudki skórki
        y = 1 - 2 * (i + .5) / 46; r = math.sqrt(1 - y * y); a = 2.39996 * i; d = V((r * math.sin(a), y, r * math.cos(a)))
        if d.z > .45 and -.35 < d.y: continue
        p = V((d.x * .253, .60 + d.y * .33, d.z * .213)); ell("koerper", p, (.013 + .010 * hsh(i), .008 + .005 * hsh(i, 2), .010), D if i % 3 else B2, nu=10, nv=8)
    for e in (-1, 1):
        ell("koerper", (e * .077, .795, .150), (.066, .080, .046), "#fffdf6", "oko", 34, 24)
        ell("koerper", (e * .072, .785, .180), (.038, .047, .026), lambda d, p: misch(lin("#7a3d12"), lin("#e08a2c"), .5 + .5 * math.sin(math.atan2(d.y, d.x) * 17)), "oko", 34, 22)
        ell("koerper", (e * .070, .783, .195), (.022, .029, .016), "#0c0807", "oko", 20, 14); ell("koerper", (e * .062, .803, .208), (.009, .010, .005), "#ffffff", "glanz", 12, 8)
        ell("lid_" + ("l" if e > 0 else "r"), (e * .077, .795, .152), (.070, .084, .051), B2, nu=26, nv=18)
        rura("braue_" + ("l" if e > 0 else "r"), [(e * .022, .895, .188), (e * .075, .915, .180), (e * .130, .892, .150)], [.012, .018, .010], "#5b3110", k=12)
        ell("koerper", (e * .150, .665, .150), (.032, .022, .016), "#f0874f", rot=(0, e * .7, 0))
    ell("mund", (0, .625, .195), (.088, .058, .030), "#5a1418", "glanz", 34, 22); ell("mund", (0, .592, .206), (.052, .022, .022), "#ec6b72", "glanz"); ell("mund", (0, .664, .206), (.064, .013, .018), "#ffffff", "glanz", e=.6)
    for r_, y, L, k in ((.250, .455, .115, 34), (.246, .425, .095, 30)):   # falbanka z frytek
        for i in range(k):
            a = 2 * PI * (i + .5 * (k == 30)) / k; x, z = math.sin(a), math.cos(a); j = .8 + .4 * hsh(i, k)
            rura("rock", [(x * r_, y + .02, z * r_ * .86), (x * (r_ + .030), y - L * .5 * j, z * (r_ + .030) * .86), (x * (r_ + .052), y - L * j, z * (r_ + .052) * .86)], .0145, ("#ffd45e", "#f7bd3a", "#ffe08a")[i % 3], "stoff", 4)
    for i in range(73): pass
    rura("rock", [(math.sin(2 * PI * i / 72) * .262, .468, math.cos(2 * PI * i / 72) * .226) for i in range(73)], .020, "#e0322f", "stoff", 12)
    for s, e in (("l", 1), ("r", -1)):
        a, b = "arm_" + s, "bein_" + s
        rura(a, [(e * .235, .62, 0), (e * .320, .545, .02), (e * .350, .440, .05)], [.032, .027, .025], A, k=16)
        ell(a, (e * .354, .405, .062), (.048, .050, .044), "#ffffff", "stoff", 26, 18); rura(a, [(e * .345, .452, .050), (e * .350, .440, .052)], .040, "#ffffff", "stoff", 16)
        for i in (-1, 0, 1): ell(a, (e * .354 + i * .024, .362, .068), (.015, .024, .016), "#ffffff", "stoff", 14, 10)
        ell(a, (e * .312, .405, .080), (.016, .024, .016), "#ffffff", "stoff", 14, 10)
        rura(b, [(e * .09, .30, 0), (e * .095, .18, .01), (e * .097, .085, 0)], [.040, .033, .030], A, k=16)
        ell(b, (e * .100, .045, .045), (.062, .046, .105), "#e0322f", "glanz", 30, 20); ell(b, (e * .100, .014, .045), (.066, .016, .110), "#ffffff", "stoff", 28, 12)
        for i in range(3): rura(b, [(e * .100 - .030, .076 - .006 * i, .045 + .025 * i), (e * .100 + .030, .076 - .006 * i, .045 + .025 * i)], .0055, "#ffffff", "stoff", 8)

def baum():   # choinka: 4 piętra z setek igieł, bombki, łańcuch, gwiazda, buty
    G1, G2, G3 = "#14672f", "#1f8a3e", "#4fb85a"
    node("koerper", (0, .22, 0)); node("stern", (0, 1.23, 0), "koerper"); node("mund", (0, .60, .22), "koerper")
    for s, e in (("l", 1), ("r", -1)): node("arm_" + s, (e * .20, .62, .06), "koerper"); node("bein_" + s, (e * .075, .22, 0)); node("lid_" + s, (e * .065, .78, .19), "koerper")
    rura("koerper", [(0, .18, 0), (0, .32, 0)], .085, "#7a4a26", k=22)
    pieta = ((.24, .37, .30), (.46, .315, .27), (.68, .25, .25), (.88, .175, .30))   # y dołu, promień, wysokość
    for yo, R_, h in pieta:
        N, M = 64, 14; v, c = [], []
        for j in range(M + 1):
            u = j / M
            for i in range(N):
                a = 2 * PI * i / N; f = 1 + (.075 * math.cos(a * 9) + .03 * math.sin(a * 17)) * (1 - u); q = R_ * (1 - u) ** .82 * f + .012
                v.append(V((math.sin(a) * q, yo + h * u - .035 * (1 - u) ** 4 * (1 + math.cos(a * 9)), math.cos(a) * q))); c.append(misch(lin(G1), lin(G2), u + .3 * hsh(i, j)))
        F = [[j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i] for j in range(M) for i in range(N)] + [list(range(N))[::-1], [M * N + i for i in range(N)]]
        add("koerper", v, F, c, "stoff")
        for i in range(int(1500 * R_ / .37)):   # igły
            a = 2 * PI * hsh(i, 1 + yo); u = hsh(i, 2 + yo) ** 1.25; q = R_ * (1 - u) ** .82 * (1 + .075 * math.cos(a * 9) * (1 - u)) + .010; p = V((math.sin(a) * q, yo + h * u - .03 * (1 - u) ** 4, math.cos(a) * q))
            if p.z > .10 and abs(p.x) < .145 and .53 < p.y < .90: continue
            kolec("koerper", p, (math.sin(a) + .5 * (hsh(i, 5) - .5), -.42 + .5 * (hsh(i, 6) - .5), math.cos(a) + .5 * (hsh(i, 7) - .5)), .048 + .022 * hsh(i, 8), .0062, (G1, G2)[i % 2], (G3, G2, "#7fd07a")[i % 3], 4)
    FARB = ("#e5262d", "#ffc52e", "#2c7be0", "#e5262d", "#c04bd8")
    for t, (yo, R_, h) in enumerate(pieta):   # bombki i łańcuch
        k = 9 - t
        for i in range(k):
            a = 2 * PI * (i + .5 * (t % 2)) / k; q = R_ * .93 + .02; p = (math.sin(a) * q, yo + .012, math.cos(a) * q)
            if p[2] > .1 and abs(p[0]) < .13 and .53 < p[1] < .9: continue
            f = FARB[(i + t) % 5]; ell("koerper", p, (.032,) * 3, f, "oko", 24, 18); rura("koerper", [(p[0], p[1] + .030, p[2]), (p[0], p[1] + .042, p[2])], .009, "#e9c65a", "metal", 10)
        L = [2 * PI * i / 60 for i in range(61)]; pk = [(math.sin(a) * (R_ * .66 + .03), yo + h * .34 + .020 * math.cos(a * 6), math.cos(a) * (R_ * .66 + .03)) for a in L]
        for i, p in enumerate(pk[:-1]):
            if not (p[2] > .08 and abs(p[0]) < .16 and .53 < p[1] < .9): ell("koerper", p, (.011,) * 3, ("#ffe27a", "#fff6d0")[i % 2], "glanz", 10, 8)
    # twarz: gładka jaśniejsza maska z igieł
    ell("koerper", (0, .705, .085), (.168, .190, .150), lambda d, p: misch(lin("#2c9a49"), lin("#57c063"), max(0, d.z) * .7), "stoff", 44, 32)
    for e in (-1, 1):
        ell("koerper", (e * .066, .770, .205), (.056, .068, .038), "#fffdf6", "oko", 32, 22); ell("koerper", (e * .062, .762, .230), (.034, .043, .022), lambda d, p: misch(lin("#4a2412"), lin("#a8622a"), .5 + .5 * math.sin(math.atan2(d.y, d.x) * 17)), "oko", 32, 20)
        ell("koerper", (e * .060, .760, .243), (.021, .028, .013), "#0c0807", "oko", 18, 12); ell("koerper", (e * .053, .778, .254), (.008, .009, .004), "#ffffff", "glanz", 10, 8)
        ell("lid_" + ("l" if e > 0 else "r"), (e * .066, .770, .207), (.060, .072, .043), "#1f8a3e", nu=26, nv=18); ell("koerper", (e * .118, .665, .195), (.024, .017, .012), "#ff7d6b", rot=(0, e * .6, 0))
    ell("mund", (0, .630, .222), (.070, .048, .026), "#5a1418", "glanz", 32, 20); ell("mund", (0, .606, .234), (.040, .018, .017), "#ec6b72", "glanz"); ell("mund", (0, .662, .234), (.052, .011, .014), "#ffffff", "glanz", e=.6)
    pts = []   # gwiazda
    for i in range(10): a = PI / 2 + PI * i / 5; r = .115 if i % 2 == 0 else .050; pts.append((math.cos(a) * r, 1.28 + math.sin(a) * r))
    add("stern", [V((x, y, 0)) for x, y in pts] + [V((0, 1.28, .040)), V((0, 1.28, -.040))], [[i, (i + 1) % 10, 10] for i in range(10)] + [[(i + 1) % 10, i, 11] for i in range(10)], [lin("#ffc61a")] * 10 + [lin("#fff0a0")] * 2, "metal")
    for s, e in (("l", 1), ("r", -1)):
        a, b = "arm_" + s, "bein_" + s
        rura(a, [(e * .20, .62, .06), (e * .320, .580, .10), (e * .385, .500, .14)], [.030, .026, .024], "#7a4a26", k=14)
        ell(a, (e * .395, .470, .150), (.046, .048, .042), "#e5262d", "stoff", 26, 18); ell(a, (e * .355, .476, .166), (.017, .025, .017), "#e5262d", "stoff", 14, 10); ell(a, (e * .388, .508, .145), (.044, .017, .040), "#ffffff", "stoff", 22, 12)
        rura(b, [(e * .075, .22, 0), (e * .080, .13, .005), (e * .082, .075, 0)], [.036, .031, .030], "#7a4a26", k=14)
        ell(b, (e * .086, .044, .048), (.062, .046, .105), "#e5262d", "glanz", 30, 20); ell(b, (e * .086, .013, .048), (.066, .015, .110), "#ffffff", "stoff", 28, 12); ell(b, (e * .086, .096, .004), (.052, .020, .052), "#ffffff", "stoff", 26, 12)

def licht():
    sc = bpy.context.scene; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = 5.2; cam.location = (0, -9, 2.95); cam.rotation_euler = (math.radians(85), 0, 0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin("#bcd6e6"); bg.inputs["Strength"].default_value = .75
    for rot, e in (((50, 0, -35), 2.6), ((65, 0, 120), 1.2)):
        L = bpy.data.lights.new("s", "SUN"); L.energy = e; L.angle = .2; o = bpy.data.objects.new("s", L); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1100, 1250
    sc.view_settings.view_transform = "Standard"; sc.render.filepath = os.path.abspath("wynik/memes.png"); bpy.ops.render.render(write_still=True)

bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs("wynik", exist_ok=True); wys = [material(n, r) for n, r in MATS]
patrick(); futro(15500, .021, omin_p); P = zbuduj("patrick15", 1.5, wys); NODES.clear()
kartoffel(); K = zbuduj("kartoffel15", 1.1, wys); NODES.clear()
baum(); T = zbuduj("baum15", 1.5, wys)
for (root, obj), z in ((P, 3.45), (K, 2.05), (T, .25)):
    for o in obj:
        if "_lid_" in o.name or o.name.startswith("lid_"): o.scale = (1, 1, .12) if False else (.001, .001, .001)   # powieki otwarte
    for k, yaw in enumerate((0, PI / 2, PI, -PI / 4)):
        q = root if k == 0 else kopia(root, obj); q.location = (-1.75 + 1.17 * k, 0, z); q.rotation_euler.z = yaw
licht()
