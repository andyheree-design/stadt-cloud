# klatki próbne (wewnątrz monte14.py): Monte z miastem na czapce, Cycles
import glob; OB = os.path.join(os.path.dirname(HIER), "..", "out", "monte"); os.makedirs(OB, exist_ok=True); eigen = list(S.collection.objects)
for o in eigen:
    mt = o.data.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; LN.new(a.outputs[0], b.inputs["Base Color"]); t_ = o.name.split(".")[0]; b.inputs["Roughness"].default_value = {"haut": .48, "auge": .08, "zahn": .2, "emblem": .7}.get(t_, .85)
    if t_ == "haut": b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.12, .04, .02)
M = [Vector(((a_ - NULL) * 25).tolist()) for a_ in auge]; a = nm["auge"]; a.location = M[0]; b = a.copy(); S.collection.objects.link(b); b.location = M[1]; augen_ = [a, b]
W12 = OUT; M12 = os.path.join(os.path.dirname(OUT), "m12"); VOR = {}
def setze(n, x, y, z, s, r):
    if n not in VOR:
        alt = set(bpy.data.objects); p = next(q for q in (os.path.join(W12, n + ".glb"), os.path.join(M12, n + ".glb")) if os.path.exists(q)); bpy.ops.import_scene.gltf(filepath=p); VOR[n] = [q for q in bpy.data.objects if q not in alt]
        for q in VOR[n]:
            if q.name in S.collection.objects: S.collection.objects.unlink(q)
    e = bpy.data.objects.new("ort", None); S.collection.objects.link(e); e.location = (x, y, z); e.scale = (s, s, s); e.rotation_euler = (0, 0, r); m_ = {}
    for q in VOR[n]: k = q.copy(); m_[q] = k; S.collection.objects.link(k)
    for q, k in m_.items():
        k.parent = m_.get(q.parent, e)
D0, R0 = S["denko"], S["promien"]; MY = (SY - NULL[1]) * 25; hs = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(W12, "haus_*.glb"))); print("DOMY", len(hs), "denko", D0, "promień", R0)
for rr, anz, vers in ((.80, 17, 0), (.50, 10, 4)):
    for i in range(anz): a = 2 * PI * (i + .5 * (vers > 0)) / anz; setze(hs[(i * 5 + vers) % len(hs)], R0 * rr * math.sin(a), MY - R0 * rr * math.cos(a), D0, .058, a)
setze("turm", 0, MY, D0, .075, 0); [setze("baum", R0 * .655 * math.sin(a), MY - R0 * .655 * math.cos(a), D0, .06, a) for a in (2 * PI * (i + .25) / 13 for i in range(13))]
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .55, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .85; S.world = w
for e_, r_, c_ in ((4.4, (.85, 0, -.6), (1, .9, .76)), (1.6, (1.2, 0, 2.4), (.7, .85, 1))): l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = e_; l.data.color = c_; l.data.angle = .06; l.rotation_euler = r_; S.collection.objects.link(l)
S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 540, 960
MIM = [k.name for k in nm["haut"].data.shape_keys.key_blocks][1:]; print("MIMIKA", MIM)
for i, (loc, ziel, win, ke, bl) in enumerate((((2.2, -15, 4.6), (0, 0, .55), 43, {"hatschi": .55}, .42), ((0, -17, .6), (0, 0, -.2), 40, {"froh": .4}, 0), ((-8.5, -13, 2.5), (0, 0, .4), 40, {}, .3), ((3.2, -8.2, 6.2), (0, 1.5, 2.6), 46, {}, .45))):
    for t in ("haut", "zahn", "schlund"):
        for k in MIM: nm[t].data.shape_keys.key_blocks[k].value = ke.get(k, 0)
    for q in augen_: q.rotation_euler = (-bl, 0, 0)
    k = bpy.data.objects.new("c", bpy.data.cameras.new("c")); k.data.angle = math.radians(win); S.collection.objects.link(k); k.location = loc; k.rotation_euler = (Vector(ziel) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); S.camera = k; S.render.filepath = os.path.abspath(os.path.join(OB, f"monte{i}.png")); bpy.ops.render.render(write_still=True, scene=S.name); print("BILD", i, flush=True)
