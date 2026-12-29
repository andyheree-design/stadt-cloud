# klatki próbne (wewnątrz monte14.py): Monte z miastem na czapce, Cycles
import glob; OB = os.path.join(os.path.dirname(HIER), "..", "out", "monte"); os.makedirs(OB, exist_ok=True); [S.collection.objects.unlink(o) for o in list(S.collection.objects) if o.type in ("LIGHT", "CAMERA") or o.name.startswith("auge.")]; eigen = [o for o in S.collection.objects if o.type == "MESH"]
for o in eigen: o.hide_render = False
for o in eigen:
    mt = o.data.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; LN.new(a.outputs[0], b.inputs["Base Color"]) if not o.name.startswith("haut") else None; t_ = o.name.split(".")[0]; b.inputs["Roughness"].default_value = {"haut": .48, "auge": .08, "zahn": .2, "emblem": .7, "kette": .22, "ring": .15, "haende": .5, "schuhe": .5}.get(t_, .85)
    if t_ in ("kette",): b.inputs["Metallic"].default_value = .9
    if t_ in ("haut", "haende"): b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.12, .04, .02)
for o in eigen:
    if o.name.split(".")[0] not in ("haut", "haende", "hoodie", "aermel", "hosen", "kappe"): continue
    N, LN = o.data.materials[0].node_tree.nodes, o.data.materials[0].node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); st = o.name.startswith(("haut", "haende")); g = N.new("ShaderNodeTexCoord"); t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 9 if st else 22; t.inputs["Detail"].default_value = 8; t.inputs["Roughness"].default_value = .72; u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .42 if st else .30; u.inputs["Distance"].default_value = .035; LN.new(g.outputs["Object"], t.inputs["Vector"]); LN.new(t.outputs[0], u.inputs["Height"]); LN.new(u.outputs[0], b.inputs["Normal"])
exec('N, LN = kopf.data.materials[0].node_tree.nodes, kopf.data.materials[0].node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); haut_mix()')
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
hoch = lambda x, y: (lambda h: (h.z - NULL[2]) * 25 if h else D0)(KT.ray_cast(Vector((x / 25, y / 25 + NULL[1], 1)), Vector((0, 0, -1)))[0])
for rr, anz, vers in ((.80, 14, 0), (.52, 9, 4)):
    for i in range(anz): a = 2 * PI * (i + .5 * (vers > 0)) / anz; setze(hs[(i * 5 + vers) % len(hs)], R0 * rr * math.sin(a), MY - R0 * rr * math.cos(a), hoch(R0 * rr * math.sin(a), MY - R0 * rr * math.cos(a)) - .05, .098 + .012 * ((i * 7) % 3), a)
setze("turm", 0, MY, D0 - .03, .135, 0); [setze("baum", R0 * .72 * math.sin(a), MY - R0 * .72 * math.cos(a), hoch(R0 * .72 * math.sin(a), MY - R0 * .72 * math.cos(a)), .09, a) for a in (2 * PI * (i + .25) / 11 for i in range(11))]
for i, (x, y, z) in enumerate(S["schirm"]): n_ = "bus" if i == 4 else "schirm"; setze(n_, x, y, z, .085 if n_ == "bus" else .30, 1.35 if n_ == "bus" else i * .7)
bo = bpy.data.meshes.new("boden"); bo.from_pydata([(-60, -60, -11.62), (60, -60, -11.62), (60, 60, -11.62), (-60, 60, -11.62)], [], [[0, 1, 2, 3]]); bo_ = bpy.data.objects.new("boden", bo); S.collection.objects.link(bo_); bm_ = bpy.data.materials.new("boden"); bm_.use_nodes = True; next(q for q in bm_.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.46, .36, .34, 1); bo.materials.append(bm_)
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.42, .62, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .85; S.world = w
for e_, r_, c_ in ((3.9, (1.0, 0, -.55), (1, .91, .78)), (1.6, (1.2, 0, 2.4), (.7, .85, 1)), (1.5, (1.75, 0, .25), (1, .93, .86))): l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = e_; l.data.color = c_; l.data.angle = .06; l.rotation_euler = r_; S.collection.objects.link(l)
S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 720, 1280
MIM = [k.name for k in nm["haut"].data.shape_keys.key_blocks][1:]; print("MIMIKA", MIM)
for i, (loc, ziel, win, ke, bl) in enumerate((((1.6, -30, 2.2), (0, 0, -3.3), 38, {"froh": .9, "siu": .22}, .05), ((-3.2, -18, .9), (0, 0, .3), 33, {"froh": 1, "siu": .24}, .04), ((4.6, -14.5, 1.4), (0, 0, .5), 42, {"siu": .45}, .14), ((2.0, -11, 8.6), (0, .3, 2.0), 46, {}, .2))):
    for t in ("haut", "zahn", "schlund"):
        for k in MIM: nm[t].data.shape_keys.key_blocks[k].value = ke.get(k, 0)
    for q in augen_: q.rotation_euler = (-bl, 0, 0)
    k = bpy.data.objects.new("c", bpy.data.cameras.new("c")); k.data.angle = math.radians(win); S.collection.objects.link(k); k.location = loc; k.rotation_euler = (Vector(ziel) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); S.camera = k; S.render.filepath = os.path.abspath(os.path.join(OB, f"monte{i}.png")); bpy.ops.render.render(write_still=True, scene=S.name); print("BILD", i, flush=True)
