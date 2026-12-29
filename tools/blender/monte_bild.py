# klatki próbne (wewnątrz monte14.py): Monte z miastem na czapce, Cycles
import glob; OB = os.path.join(os.path.dirname(HIER), "..", "out", "monte"); os.makedirs(OB, exist_ok=True); [S.collection.objects.unlink(o) for o in list(S.collection.objects) if o.type in ("LIGHT", "CAMERA") or o.name.startswith("auge.")]; eigen = [o for o in S.collection.objects if o.type == "MESH"]
for o in eigen: o.hide_render = False
for o in eigen:
    if o.name.split(".")[0] in DRUCK: continue
    mt = o.data.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; LN.new(a.outputs[0], b.inputs["Base Color"]) if not o.name.startswith("haut") else None; t_ = o.name.split(".")[0]; b.inputs["Roughness"].default_value = {"haut": .48, "auge": .08, "zahn": .2, "emblem": .7, "kette": .22, "ring": .15, "haende": .5, "schuhe": .5}.get(t_, .85)
    if t_ in ("kette",): b.inputs["Metallic"].default_value = .9
    if t_ in ("haut", "haende"): b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.12, .04, .02)
for o in eigen:
    if o.name.split(".")[0] not in ("haut", "haende", "hoodie", "aermel", "hosen", "kappe", "tasche"): continue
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
for rr, anz, vers in ((.84, 12, 0), (.55, 7, 4)):
    for i in range(anz): a = 2 * PI * (i + .5 * (vers > 0)) / anz; setze(hs[(i * 5 + vers) % len(hs)], R0 * rr * math.sin(a), MY - R0 * rr * math.cos(a), hoch(R0 * rr * math.sin(a), MY - R0 * rr * math.cos(a)) - .05, .135 + .018 * ((i * 7) % 3), a)
setze("turm", 0, MY, D0 - .03, .17, 0); [setze("baum", R0 * .72 * math.sin(a), MY - R0 * .72 * math.cos(a), hoch(R0 * .72 * math.sin(a), MY - R0 * .72 * math.cos(a)), .09, a) for a in (2 * PI * (i + .25) / 11 for i in range(11))]
for i, (x, y, z) in enumerate(S["schirm"]): n_ = "bus" if i == 4 else "schirm"; setze(n_, x, y, z, .085 if n_ == "bus" else .30, 1.35 if n_ == "bus" else i * .7)
STADT = [o for o in S.collection.objects if o not in eigen and o not in augen_]
def flaeche(n, P, farbe, rau=.6, leucht=0):
    m = bpy.data.meshes.new(n); m.from_pydata(P, [], [[0, 1, 2, 3]]); o = bpy.data.objects.new(n, m); S.collection.objects.link(o); q = bpy.data.materials.new(n); q.use_nodes = True; b = next(x for x in q.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*lin(farbe), 1); b.inputs["Roughness"].default_value = rau
    if leucht: b.inputs["Emission Color"].default_value = (*lin(farbe), 1); b.inputs["Emission Strength"].default_value = leucht
    m.materials.append(q); return o
# studio streamera: ściana, podłoga, neon marki, paski LED, zielone auto w tle rozmyte
flaeche("boden", [(-60, -60, -11.62), (60, -60, -11.62), (60, 14, -11.62), (-60, 14, -11.62)], "#5a4a8a", .25); flaeche("wand", [(-60, 14, -12), (60, 14, -12), (60, 14, 40), (-60, 14, 40)], "#3a2a78", .8)
for x_, f_ in ((-9.2, "#ff3ea5"), (9.2, "#28d7ff"), (-12.2, "#7a5cff"), (12.2, "#ff8a2a")): flaeche("led", [(x_ - .18, 13.7, -11), (x_ + .18, 13.7, -11), (x_ + .18, 13.7, 15), (x_ - .18, 13.7, 15)], f_, .5, 9)
ne = aufdruck("neon", MK, lambda u, v: Vector(((u - .5) * .30, .545, .33 + v * .30 * vh * .8)), 4, 4); qn = ne.data.materials[0].node_tree; bn = next(x for x in qn.nodes if x.type == "BSDF_PRINCIPLED"); bn.inputs["Emission Color"].default_value = (*lin("#ff2f7d"), 1); bn.inputs["Emission Strength"].default_value = 3.2; bn.inputs["Base Color"].default_value = (*lin("#ff2f7d"), 1); [qn.links.remove(l_) for l_ in list(qn.links) if l_.to_socket == bn.inputs["Base Color"]]
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.60, .66, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55; S.world = w
def licht(ort, ziel, gr, watt, farbe): l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.size = gr; l.data.energy = watt; l.data.color = farbe; l.location = ort; l.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(l)
licht((-9, -16, 8), (0, 0, 0), 7, 4000, (1, .95, .89)); licht((10, -13, 2), (0, 0, -.5), 9, 1500, (.93, .92, 1)); licht((0, -15, -6), (0, 0, .5), 8, 900, (1, .9, .84)); licht((-10, 9, 7), (0, 0, 1), 4, 1300, (1, .45, .80)); licht((10, 9, 6), (0, 0, 1), 4, 1500, (.45, .80, 1))
S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.engine = "CYCLES"; S.cycles.samples = 64; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 1080, 1920
MIM = [k.name for k in nm["haut"].data.shape_keys.key_blocks][1:]; print("MIMIKA", MIM)
# kadry jak we wzorze: 1 = ujęcie 1 (GIG), 2 = ujęcie 42 (zbliżenie), 3 = ujęcie 49 (cała postać), 4 = miasto na czapce
for i, (loc, ziel, win, ke, bl, st_) in enumerate((((0, -24, -.6), (0, 0, -2.5), 36, {"grins": .85}, -.22, 0), ((-2.6, -13.5, .8), (0, 0, .15), 36, {"siu": .28, "froh": .25, "zu": .20}, -.17, 0), ((3.5, -31, .6), (0, 0, -3.9), 36, {"froh": .6}, -.17, 0), ((3.0, -17, 4.6), (0, 0, 1.6), 42, {}, .02, 1))):
    for o in STADT: o.hide_render = not st_
    for t in ("haut", "zahn", "schlund"):
        for k in MIM: nm[t].data.shape_keys.key_blocks[k].value = ke.get(k, 0)
    for q in augen_: q.rotation_euler = (-bl, 0, 0)
    k = bpy.data.objects.new("c", bpy.data.cameras.new("c")); k.data.angle = math.radians(win); S.collection.objects.link(k); k.location = loc; k.rotation_euler = (Vector(ziel) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); S.camera = k; S.render.filepath = os.path.abspath(os.path.join(OB, f"monte{i}.png")); bpy.ops.render.render(write_still=True, scene=S.name); print("BILD", i, flush=True)
