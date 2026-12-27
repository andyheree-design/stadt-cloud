# E13: ciało olbrzyma (rzeźba Human Base Meshes, CC0) w stroju z „7” bez logo → public/stadt/w12/riese_koerper.glb; ten sam układ co riese2.py
# blender -b human_base_meshes_bundle.blend -P tools/blender/riese_koerper.py -- [podglad.png]
import bpy, sys, os, math, time, numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
T0 = time.time(); ARG = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, "public", "stadt", "w12")
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
S = bpy.data.scenes.new("N"); c = bpy.data.objects["GEO-body_male_realistic"].copy(); c.parent = None; S.collection.objects.link(c); c.matrix_world.translation = (0, 0, 0)
for m in c.modifiers: m.levels = m.render_levels = 2
bpy.context.window.scene = S; me = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); R3 = np.array(c.matrix_world.to_3x3()); S.collection.objects.unlink(c); n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ R3.T; NO = np.empty(n * 3); me.vertices.foreach_get("normal", NO); NO = NO.reshape(-1, 3) @ R3.T; X, Y, Z = v.T; AX = np.abs(X)
arm = AX > np.interp(Z, [.7, .8, .95, 1.1, 1.2, 1.4], [.3, .27, .23, .19, .18, .21]); da = np.hypot(AX - .2, Z - 1.38); aermel = ss(da, .262, .256); hemd = np.where(arm, aermel, ss(Z, .902, .908)); hose = np.where(arm, 0, ss(Z, .598, .604) * (1 - hemd)); schuh = ss(Z, .088, .084); stutz = np.where(arm, 0, ss(Z, .43, .425)) * (1 - schuh)
f1 = np.array([noise.noise(Vector((p[0] * 13, p[1] * 13, p[2] * 5))) for p in v]); f2 = np.array([noise.noise(Vector((p[0] * 32 + p[2] * 14, p[1] * 30, p[2] * 9))) for p in v])
saum = np.where(arm, ss(da, .16, .26), ss(Z, 1.12, .91)); d = hemd * (.009 + .017 * saum + .0065 * f1 + .004 * f2) + hose * (.012 + .013 * ss(Z, .86, .6) + .008 * f1 + .004 * f2) + stutz * (.004 + .002 * np.sin(Z * 700)) + schuh * .009; B = v + NO * d[:, None]
zb = np.arange(.58, .94, .01); sl = hose > .5; vz = np.array([np.percentile(B[sl & (np.abs(Z - q) < .012) & (AX > .085) & (AX < .13) & (Y < 0), 1], 8) if (sl & (np.abs(Z - q) < .012) & (AX > .085) & (AX < .13) & (Y < 0)).sum() > 5 else np.nan for q in zb]); gut = ~np.isnan(vz); vz = np.interp(zb, zb[gut], vz[gut]); vz = np.convolve(np.pad(vz, 4, "edge"), np.ones(9) / 9, "valid")
fr = np.interp(Z, zb, vz) + .008 * (1 - (AX / .1) ** 2); pw = hose * (Y < 0) * ss(AX, .125, .09) * ss(Z, .76, .8); B[:, 1] = np.where((pw > 0), B[:, 1] * (1 - pw) + (fr + .003 * f1) * pw, B[:, 1])  # przód spodenek: płaski materiał od uda do uda
C = np.tile(lin("#d99f78"), (n, 1)); mi = lambda f, k: C.__setitem__(slice(None), C * (1 - np.clip(k, 0, 1)[:, None]) + lin(f) * np.clip(k, 0, 1)[:, None])
mi("#8f5434", .3 * np.clip(f1 + .2, 0, 1)); mi("#d01f2e", hemd); mi("#0f7a3c", hose); mi("#d01f2e", stutz); mi("#f2c230", hemd * np.where(arm, ss(da, .243, .246), ss(Z, .924, .921)) + hose * ss(Z, .616, .613) + stutz * ss(Z, .405, .408)); mi("#ffffff", schuh); mi("#f2c230", schuh * ss(Z, .022, .018)); mi("#1a1a22", schuh * (np.sin(Y * 90) > .72) * (Z > .03))
F = [list(p.vertices) for p in me.polygons]; tree = BVHTree.FromPolygons([Vector(p) for p in B], F); K0 = .86
rays = [Vector((math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z)) for i in range(7) for z in [1 - (i + .5) / 7]]; stufe = 3; ao = np.ones(n)  # AO na co trzecim wierzchołku, reszta z sąsiada
for i in range(0, n, stufe): q = Vector(NO[i]); w = q.to_track_quat("Z", "Y"); p = Vector(B[i]) + q * .002; ao[i] = 1 - sum(1 - h[3] / .12 for r in rays for h in [tree.ray_cast(p, w @ r, .12)] if h[0] is not None) / 7
E = np.array([list(e.vertices) for e in me.edges]); ok = np.zeros(n); ok[::stufe] = 1; a_ = ao * ok
for _ in range(5): s_ = a_.copy(); g_ = ok.copy(); np.add.at(s_, E[:, 0], a_[E[:, 1]]); np.add.at(s_, E[:, 1], a_[E[:, 0]]); np.add.at(g_, E[:, 0], ok[E[:, 1]]); np.add.at(g_, E[:, 1], ok[E[:, 0]]); a_, ok = s_ / np.maximum(g_, 1e-9), (g_ > 0).astype(float)
C *= (.42 + .58 * np.clip(a_, 0, 1) ** 1.2)[:, None]
B[:, 2] -= .02 * ss(AX, .145, .105) * ss(Z, 1.33, 1.38)  # brzeg przy szyi chowa się pod kołnierzem
def welt(p): q = (p - np.array([0, 0, 1.392])) * K0; q[:, 1] += .017; q[:, 2] += .083; return (q - np.array([0, -.160, .2735])) * 25
KR = np.load(os.path.join(ROOT, "out", "kragen.npy")); KM = KR.mean(0)
PO = np.load(os.path.join(ROOT, "out", "popiersie.npz")); HT = BVHTree.FromPolygons([Vector(q) for q in PO["v"]], [list(map(int, dict.fromkeys(q))) for q in PO["f"].tolist()])  # nieobcięte popiersie
def hals(q):  # koszulka przy szyi leży na popiersiu głowy, brzeg siatki schowany pod kołnierzem (27.12: kolce na barkach)
    q = q.copy(); wk = np.arctan2(KR[:, 1] - KM[1], KR[:, 0] - KM[0]); od = np.argsort(wk); dx, dy = q[:, 0] - KM[0], q[:, 1] - KM[1]; r = np.hypot(dx, dy); w0 = np.arctan2(dy, dx); d = r - np.interp(w0, wk[od], np.hypot(KR[:, 0] - KM[0], KR[:, 1] - KM[1])[od], period=2 * math.pi); hoehe = np.interp(w0, wk[od], KR[od, 2], period=2 * math.pi)
    for i in np.where((d < 1.7) & (q[:, 2] > KM[2] - 3) & (np.abs(q[:, 0]) < 5))[0]:
        h = HT.find_nearest(Vector(q[i]))
        if h[0] is None: continue
        n_ = h[1]; n_ = n_ if n_.dot(h[0] - Vector((0, KM[1], KM[2] - 2))) > 0 else -n_; z = np.array(h[0] + n_ * (.07 if d[i] > .32 else .07 - min(.4, (.32 - d[i]) * .9))); g = float(ss(d[i], 1.7, .5)) * float(ss(q[i, 2], hoehe[i] - 2.6, hoehe[i] - 1.2)); q[i] = q[i] * (1 - g) + z * g
    return q
def pose(p, warm, wa, bein):  # ramiona wokół barku, nogi wokół biodra; wa = waga ramienia
    p = p.copy(); sg = np.sign(p[:, 0]); x, z = np.abs(p[:, 0]) - .2, p[:, 2] - 1.37; a = math.radians(warm) * wa; p[:, 0] = sg * (.2 + x * np.cos(a) - z * np.sin(a)); p[:, 2] = 1.37 + x * np.sin(a) + z * np.cos(a)
    wb = ss(Z, .9, .8) * (~arm); x, z = np.abs(p[:, 0]) - .09, p[:, 2] - .9; a = math.radians(bein) * wb; q = p.copy(); q[:, 0] = sg * (.09 + x * np.cos(a) - z * np.sin(a)); q[:, 2] = .9 + x * np.sin(a) + z * np.cos(a); return q
WA = ss(AX, .15, .235) * np.where(arm | (Z > 1.2), 1, 0); keep = (Z < 1.392 - (Y < 0) * .03 * np.exp(-(X / .05) ** 2) + .002) | (AX > .13); keep &= Z < 1.45
_w = welt(B); _w0 = np.arctan2(_w[:, 1] - KM[1], _w[:, 0] - KM[0]); _wk = np.arctan2(KR[:, 1] - KM[1], KR[:, 0] - KM[0]); _od = np.argsort(_wk); RAND = np.hypot(_w[:, 0] - KM[0], _w[:, 1] - KM[1]) - np.interp(_w0, _wk[_od], np.hypot(KR[:, 0] - KM[0], KR[:, 1] - KM[1])[_od], period=2 * math.pi)
RH = np.interp(_w0, _wk[_od], KR[_od, 2], period=2 * math.pi); keep |= (RAND > -.2) & (_w[:, 2] < RH + .1) & (Z > 1.3) & (Z < 1.5) & ~arm; keep &= ~((_w[:, 2] > RH + .25) & (RAND < .6) & (Z > 1.3))
idx = -np.ones(n, int); idx[keep] = np.arange(keep.sum()); FF = [[idx[i] for i in f] for f in F if all(keep[i] for i in f)]; mw = np.where(schuh > .5, 2, np.where((hemd + hose + stutz) > .5, 1, 0)); FM = [int(np.median([mw[i] for i in f])) for f in F if all(keep[i] for i in f)]
def netz(name, P, faces, col, mats, fm, keys={}):
    m = bpy.data.meshes.new(name); m.from_pydata(P.tolist(), [], [list(map(int, f)) for f in faces]); a = m.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[np.clip(col, 0, 1), np.ones(len(P))].ravel()); m.color_attributes.active_color = a; [m.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k)) for k in mats]; m.polygons.foreach_set("material_index", fm); m.polygons.foreach_set("use_smooth", [True] * len(faces)); u = m.uv_layers.new(name="UV"); lo = np.empty(len(m.loops), int); m.loops.foreach_get("vertex_index", lo); u.data.foreach_set("uv", np.c_[P[:, 0] * .35 + P[:, 1] * .2, P[:, 2] * .35][lo].ravel()); o = bpy.data.objects.new(name, m); S.collection.objects.link(o)
    if keys: o.shape_key_add(name="Basis"); [o.shape_key_add(name=k).data.foreach_set("co", q.ravel()) for k, q in keys.items()]
    return o
kp = netz("koerper", hals(welt(B))[keep], FF, C[keep], ["k_haut", "k_stoff", "k_lack"], FM, {"siu": hals(welt(pose(B, 30, WA, 15)))[keep], "hoch": hals(welt(pose(B, 112, WA, 6)))[keep]})
def sieben(seite, gr, z0):  # cyfra na materiale: siatka punktów wewnątrz „7”, rzut na koszulkę
    N = 46; P, idx_, fa = [], {}, []; inn = lambda a, b: (b > .8 and .04 < a < .96) or (0 <= b <= .8 and abs(a - (.36 + .5 * (b / .8) ** 1.25)) < .125)
    for i in range(N):
        for j in range(N):
            a, b = (i + .5) / N, (j + .5) / N
            if not inn(a, b): continue
            q = []
            for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                k = (i + di, j + dj)
                if k not in idx_: x = ((k[0] / N) - .5) * gr * .72 * (1 if seite < 0 else -1); z = z0 + (k[1] / N - .5) * gr; h = tree.ray_cast(Vector((x, seite * .6, z)), Vector((0, -seite, 0))); idx_[k] = len(P); P.append((x, h[0].y + seite * .0025, z))
                q.append(idx_[k])
            fa.append(q)
    P = np.array(P); return netz("n7" + ("v" if seite < 0 else "h"), welt(P), fa, np.tile(lin("#f2c230"), (len(P), 1)), ["k_stoff"], [0] * len(fa))
def unterlage():  # podkład koszulki z nieobciętego popiersia: zamyka każdą szczelinę między szyją a barkiem (B-78)
    V, G = PO["v"], PO["f"]; w0 = np.arctan2(V[:, 1] - KM[1], V[:, 0] - KM[0]); d = np.hypot(V[:, 0] - KM[0], V[:, 1] - KM[1]) - np.interp(w0, _wk[_od], np.hypot(KR[:, 0] - KM[0], KR[:, 1] - KM[1])[_od], period=2 * math.pi); hz = np.interp(w0, _wk[_od], KR[_od, 2], period=2 * math.pi)
    g = (d > np.where(np.abs(V[:, 0]) > .85, .1, .26)) & (d < 1.6) & (V[:, 2] < hz + np.where(np.abs(V[:, 0]) > .95, .5, -.02)) & (V[:, 2] > KM[2] - 3); fa = [list(dict.fromkeys(q)) for q in G.tolist() if g[q].all()]; nr = sorted({i for q in fa for i in q}); um = {k: i for i, k in enumerate(nr)}; N = np.zeros_like(V)
    for q in fa: n = np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]); N[q] += n
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; print("PODKLAD", len(nr), "punktów"); return netz("podklad", V[nr] + N[nr] * (-.06 + .06 * ss(d[nr], .1, .27) - .12 * ss(d[nr], .8, 1.2))[:, None], [[um[i] for i in q] for q in fa], np.tile(lin("#b81a28"), (len(nr), 1)), ["k_stoff"], [0] * len(fa))
o7 = [unterlage(), sieben(-1, .15, 1.19), sieben(1, .24, 1.17)]; bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in [kp] + o7]; bpy.context.view_layer.objects.active = kp
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "riese_koerper.glb"), export_format="GLB", use_selection=True, export_yup=True, export_vertex_color="ACTIVE", export_animations=False, export_morph=True, export_morph_normal=True); print("MODELL", len(kp.data.vertices), os.path.getsize(os.path.join(OUT, "riese_koerper.glb")) // 1024, "kB", f"{time.time() - T0:.0f} s", flush=True)
if ARG:
    with bpy.data.libraries.load(os.path.join(ROOT, "out", "riese.blend")) as (a, b): b.objects = [x for x in a.objects if x.split(".")[0] in ("haut", "schlund", "haar", "locken", "zahn", "braue0", "braue1", "stoff", "auge")]
    for o in b.objects: S.collection.objects.link(o)
    ey = next(o for o in b.objects if o.name.startswith("auge")); ey.location = (-.8, 1.4, .1375); e2 = ey.copy(); S.collection.objects.link(e2); e2.location = (.8, 1.4, .1375)
    for m in {m for o in S.collection.objects for m in o.data.materials}: m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; bs = next(q for q in N if q.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; L.new(a.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .8 if "stoff" in m.name else .4
    w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .62, .95, 1); S.world = w; l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = 4; l.rotation_euler = (.85, 0, -.6); S.collection.objects.link(l); S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.engine = "CYCLES"; S.cycles.samples = 6; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 330, 440
    for i, (k_, y) in enumerate((("siu", -1), ("hoch", -1))):
        kp.data.shape_keys.key_blocks["siu"].value = k_ == "siu"; kp.data.shape_keys.key_blocks["hoch"].value = k_ == "hoch"; k = bpy.data.objects.new("c", bpy.data.cameras.new("c")); k.data.angle = math.radians(40); S.collection.objects.link(k); k.location = ((0, -42, -17) if i == 0 else (14, -30, 2)); k.rotation_euler = (Vector((0, 0, -18 if i == 0 else -5)) - Vector(k.location)).to_track_quat("-Z", "Y").to_euler(); S.camera = k; S.render.filepath = os.path.abspath(ARG[0]).replace(".png", f"{i}.png"); bpy.ops.render.render(write_still=True); print("BILD", i, f"{time.time() - T0:.0f} s", flush=True)
