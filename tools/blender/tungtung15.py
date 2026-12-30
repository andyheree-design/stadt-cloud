# E15: Tung Tung Sahur (drewniany pień z twarzą i kijem) → wynik/tungtung15.glb + wynik/tungtung.png. Węzły jak w memes15.py, dodatkowo „keule” w prawej dłoni.
import os
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiere14.py"), encoding="utf-8").read()
assert _q.rstrip().endswith("\nmain()"); exec(compile(_q.rstrip()[:-6], "tiere14.py", "exec"))
_rura = rura
def rura(n, pts, rad, f, *a, **k):   # jak w tiere14, ale kolor może być funkcją (d, p) jak w ell
    o = len(NODES[n]["v"]); _rura(n, pts, rad, "#ffffff" if callable(f) else f, *a, **k)
    if callable(f): NODES[n]["c"][o:] = [f(p, p) for p in NODES[n]["v"][o:]]
H1, H2, H3 = "#c98a4e", "#8f5527", "#e3b070"
def maser(d, p):   # słoje biegnące w górę, z falą i ciemnymi żyłkami
    a = math.atan2(p.x, p.z); w = math.sin(a * 13 + 2.2 * math.sin(p.y * 5) + .8 * math.sin(p.y * 17)); z = math.sin(a * 41 + 3 * math.sin(p.y * 7))
    return misch(misch(lin(H1), lin(H3), .5 + .5 * w), lin(H2), (.75 if z > .82 else 0) + .18 * hsh(int(p.y * 60), int(a * 40)))
def pien():   # korpus: walec z zaokrągloną górą i dołem
    N, P = 96, [(.300, .100), (.302, .165), (.315, .205), (.345, .228), (.45, .236), (.62, .238), (.80, .236), (.98, .232), (1.12, .226), (1.20, .214), (1.255, .185), (1.290, .135), (1.305, .070)]
    Q = []   # gęściej, żeby słoje były ostre
    for (y0, r0), (y1, r1) in zip(P, P[1:]):
        k = max(1, int((abs(y1 - y0) + abs(r1 - r0)) / .012)); Q += [(y0 + (y1 - y0) * i / k, r0 + (r1 - r0) * i / k) for i in range(k)]
    Q.append(P[-1]); v, c = [], []
    for y, r in Q:
        for i in range(N): a = 2 * PI * i / N; f = 1 + .010 * math.sin(a * 13 + 2.2 * math.sin(y * 5)); p = V((math.sin(a) * r * f, y, math.cos(a) * r * f)); v.append(p); c.append(maser(p, p))
    M = len(Q); add("koerper", v, [[j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i] for j in range(M - 1) for i in range(N)] + [list(range(N))[::-1], [(M - 1) * N + i for i in range(N)]], c, "stoff")
def tung():
    node("koerper", (0, .32, 0)); node("mund", (0, .80, .22), "koerper")
    for s, e in (("l", 1), ("r", -1)):
        node("arm_" + s, (e * .225, .78, 0), "koerper"); node("bein_" + s, (e * .095, .33, 0)); node("lid_" + s, (e * .088, 1.03, .19), "koerper"); node("braue_" + s, (e * .088, 1.13, .21), "koerper")
    node("keule", (-.372, .415, .075), "arm_r"); pien()
    for x, y in ((.20, .52), (-.17, .58)): ell("koerper", (x, y, .125 if x > 0 else .165), (.030, .040, .012), H2, "stoff", 20, 14, rot=(0, math.atan2(x, .15), 0))   # sęki
    for e in (-1, 1):
        t = "l" if e > 0 else "r"
        ell("koerper", (e * .088, 1.030, .178), (.074, .086, .058), "#fffdf6", "oko", 36, 26)
        ell("koerper", (e * .082, 1.022, .218), (.040, .048, .026), lambda d, p: misch(lin("#2c1509"), lin("#7a4320"), .5 + .5 * math.sin(math.atan2(d.y, d.x) * 17)), "oko", 34, 22)
        ell("koerper", (e * .080, 1.020, .234), (.023, .029, .014), "#080505", "oko", 20, 14); ell("koerper", (e * .070, 1.042, .246), (.010, .011, .005), "#ffffff", "glanz", 12, 8)
        ell("lid_" + t, (e * .088, 1.030, .180), (.079, .091, .063), H2, "stoff", 28, 20)
        rura("braue_" + t, [(e * .020, 1.128, .232), (e * .085, 1.158, .220), (e * .155, 1.130, .172)], [.012, .019, .009], "#4a2610", "stoff", 12)
        ell("koerper", (e * .028, .888, .262), (.013, .011, .010), "#4a2610", "stoff", 14, 10)
    ell("koerper", (0, .915, .238), (.046, .058, .044), maser, "stoff", 30, 22)   # nos
    ell("mund", (0, .785, .212), (.125, .056, .034), "#3a0f10", "glanz", 40, 22); ell("mund", (0, .754, .226), (.070, .020, .024), "#d9575f", "glanz")
    for i in range(-3, 4): ell("mund", (i * .029, .815 - .0016 * i * i, .238 - .0022 * i * i), (.0150, .017, .010), "#fffdf2", "glanz", 14, 10)
    rura("mund", [(-.140, .800, .186), (-.080, .738, .218), (0, .720, .232), (.080, .738, .218), (.140, .800, .186)], [.009, .014, .016, .014, .009], H2, "stoff", 12)
    for s, e in (("l", 1), ("r", -1)):
        a, b = "arm_" + s, "bein_" + s
        rura(a, [(e * .215, .78, 0), (e * .300, .660, .02), (e * .350, .540, .05), (e * .368, .450, .07)], [.036, .030, .027, .025], maser, "stoff", 18)
        ell(a, (e * .372, .415, .075), (.048, .052, .044), maser, "stoff", 28, 20)
        for i in (-1, 0, 1): rura(a, [(e * .372 + i * .026, .385, .085), (e * .372 + i * .028, .350, .100), (e * .372 + i * .024, .335, .080)], [.016, .015, .012], H1, "stoff", 12)
        rura(a, [(e * .330, .415, .090), (e * .318, .385, .118)], [.016, .013], H1, "stoff", 12)
        rura(b, [(e * .095, .34, 0), (e * .100, .20, .012), (e * .102, .075, 0)], [.046, .036, .034], maser, "stoff", 18)
        ell(b, (e * .106, .040, .050), (.064, .042, .115), maser, "stoff", 32, 22)
        for i in (-1, 0, 1): ell(b, (e * .106 + i * .036, .030, .150 - .010 * abs(i)), (.022, .024, .028), H3, "stoff", 14, 10)
    X, Y, Z = -.372, .372, .088   # kij: rękojeść w dłoni, gruby koniec w górę i do przodu
    rura("keule", [(X, Y - .10, Z - .035), (X, Y - .07, Z - .02), (X, Y + .10, Z + .05), (X - .01, Y + .34, Z + .15), (X - .015, Y + .60, Z + .25), (X - .018, Y + .74, Z + .30)], [.030, .019, .021, .036, .055, .050], lambda d, p: misch(lin("#7a4722"), lin("#a9682f"), .5 + .5 * math.sin(p.x * 160 + 3 * math.sin(p.y * 9))), "glanz", 26)
    for k in range(4): y = Y - .035 + .030 * k; rura("keule", [(X, y - .010, Z - .035 + (y - Y + .10) * .42), (X, y + .010, Z - .027 + (y - Y + .10) * .42)], .0245, "#3a2212", "stoff", 18)
def licht():
    sc = bpy.context.scene; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 5.0; cam.location = (0, -9, 1.55); cam.rotation_euler = (math.radians(85), 0, 0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = lin("#bcd6e6"); bg.inputs["Strength"].default_value = .75
    for rot, e in (((50, 0, -35), 2.6), ((65, 0, 120), 1.2)): L = bpy.data.lights.new("s", "SUN"); L.energy = e; L.angle = .2; o = bpy.data.objects.new("s", L); sc.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1100, 480; sc.view_settings.view_transform = "Standard"; sc.render.filepath = os.path.abspath("wynik/tungtung.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True); os.makedirs("wynik", exist_ok=True); wys = [material(n, r) for n, r in MATS]
tung(); root, obj = zbuduj("tungtung15", 1.5, wys)
for o in obj:
    if "lid_" in o.name: o.scale = (.001,) * 3
for k, yaw in enumerate((0, PI / 2, PI, -PI / 4)):
    q = root if k == 0 else kopia(root, obj); q.location = (-1.8 + 1.2 * k, 0, 0); q.rotation_euler.z = yaw
licht()
