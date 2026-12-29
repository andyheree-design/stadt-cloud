# klatki próbne (wewnątrz monte14.py): Monte z miastem na czapce, Cycles
import glob; OB = os.path.join(os.path.dirname(HIER), "..", "out", "monte"); os.makedirs(OB, exist_ok=True); [S.collection.objects.unlink(o) for o in list(S.collection.objects) if o.type in ("LIGHT", "CAMERA") or o.name.startswith("auge.")]; eigen = [o for o in S.collection.objects if o.type == "MESH"]
for o in eigen: o.hide_render = False
for o in eigen:
    if o.name.split(".")[0] in DRUCK: continue
    mt = o.data.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; LN.new(a.outputs[0], b.inputs["Base Color"]) if not o.name.startswith("haut") else None; t_ = o.name.split(".")[0]; b.inputs["Roughness"].default_value = {"haut": .48, "auge": .08, "zahn": .2, "emblem": .7, "kette": .22, "ring": .15, "haende": .5, "schuhe": .5}.get(t_, .85)
    if t_ in ("kette",): b.inputs["Metallic"].default_value = .9
    if t_ in ("haut", "haende"): b.inputs["Subsurface Weight"].default_value = .08; b.inputs["Subsurface Radius"].default_value = (.12, .04, .02)
for o in eigen:
    if o.name.split(".")[0] not in ("haut", "haende", "hoodie", "aermel", "hosen", "kappe", "tasche"): continue
    N, LN = o.data.materials[0].node_tree.nodes, o.data.materials[0].node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); st = o.name.startswith(("haut", "haende")); g = N.new("ShaderNodeTexCoord"); t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 16 if st else 22; t.inputs["Detail"].default_value = 8; t.inputs["Roughness"].default_value = .72; u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .75 if st else .38; u.inputs["Distance"].default_value = .035; LN.new(g.outputs["Object"], t.inputs["Vector"]); LN.new(t.outputs[0], u.inputs["Height"]); LN.new(u.outputs[0], b.inputs["Normal"])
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
# scena jak ujęcie „GIG” ze wzoru: kurtyna, promienie, złoty krąg z żarówkami; ciepłe tło = kontrast do czarnego ubrania
flaeche("boden", [(-60, -60, -11.62), (60, -60, -11.62), (60, 17, -11.62), (-60, 17, -11.62)], "#8e2436", .35)
for i in range(48): x_ = -36 + i * 1.5; flaeche("vorhang", [(x_, 14.6 + .9 * (i % 2), -12), (x_ + 1.5, 14.6 + .9 * ((i + 1) % 2), -12), (x_ + 1.5, 14.6 + .9 * ((i + 1) % 2), 40), (x_, 14.6 + .9 * (i % 2), 40)], "#e0452c", .7)
CZ, CR = .9, 8.2
for i in range(40): a0, a1 = 2 * PI * i / 40, 2 * PI * (i + 1) / 40; flaeche("strahl", [(0, 13.4, CZ), (CR * math.cos(a0), 13.4, CZ + CR * math.sin(a0)), (CR * math.cos((a0 + a1) / 2) , 13.4, CZ + CR * math.sin((a0 + a1) / 2)), (CR * math.cos(a1), 13.4, CZ + CR * math.sin(a1))], "#ffb52e" if i % 2 else "#ff7a1f", .7, .35)
def koerper(o, farbe, rau, met=0, leucht=0):
    q = bpy.data.materials.new("k"); q.use_nodes = True; b = next(x for x in q.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*lin(farbe), 1); b.inputs["Roughness"].default_value = rau; b.inputs["Metallic"].default_value = met
    if leucht: b.inputs["Emission Color"].default_value = (*lin(farbe), 1); b.inputs["Emission Strength"].default_value = leucht
    o.data.materials.append(q); [c.objects.unlink(o) for c in list(o.users_collection)]; S.collection.objects.link(o)
bpy.ops.mesh.primitive_torus_add(major_radius=CR, minor_radius=.55, major_segments=96, location=(0, 13.2, CZ), rotation=(PI / 2, 0, 0)); koerper(bpy.context.object, "#e0a21c", .3, .6)
for i in range(30): a = 2 * PI * i / 30; bpy.ops.mesh.primitive_uv_sphere_add(radius=.33, segments=16, ring_count=8, location=(CR * math.cos(a), 12.6, CZ + CR * math.sin(a))); koerper(bpy.context.object, "#fff0c8", .3, 0, 5)
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.85, .88, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .42; S.world = w
def licht(ort, ziel, gr, watt, farbe): l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.size = gr; l.data.energy = watt; l.data.color = farbe; l.location = ort; l.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(l)
licht((-9, -16, 8), (0, 0, 0), 5, 3700, (1, .94, .86)); licht((10, -13, 2), (0, 0, -.5), 9, 900, (.93, .92, 1)); licht((0, -15, -6), (0, 0, .5), 8, 680, (1, .94, .90)); licht((-10, 9, 7), (0, 0, 1), 4, 1500, (1, .80, .55)); licht((10, 9, 6), (0, 0, 1), 4, 1500, (1, .85, .65))
S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.engine = "CYCLES"; S.cycles.samples = 64 if "voll" in ARG else 32; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = (1080, 1920) if "voll" in ARG else (720, 1280)
MIM = [k.name for k in nm["haut"].data.shape_keys.key_blocks][1:]; print("MIMIKA", MIM)
# kadry jak we wzorze: 1 = ujęcie 1 (GIG), 2 = ujęcie 42 (zbliżenie), 3 = ujęcie 49 (cała postać), 4 = miasto na czapce
for i, (loc, ziel, win, ke, bl, st_) in enumerate((((0, -22.5, -.4), (0, 0, -2.2), 36, {"grins": .85}, -.22, 0), ((-2.6, -13.5, .8), (0, 0, .15), 36, {"siu": .28, "froh": .25, "zu": .20}, -.17, 0), ((3.2, -25, .8), (0, 0, -3.2), 36, {"grins": .5}, -.17, 0), ((3.0, -17, 4.6), (0, 0, 1.6), 42, {}, .02, 1))):
    if any(x.isdigit() for x in ARG) and str(i) not in ARG: continue   # równolegle: jeden kadr na maszynę
    for o in STADT: o.hide_render = not st_
    for t in ("haut", "zahn", "schlund"):
        for k in MIM: nm[t].data.shape_keys.key_blocks[k].value = ke.get(k, 0)
    for q in augen_: q.rotation_euler = (-bl, 0, 0)
    k = bpy.data.objects.new("c", bpy.data.cameras.new("c")); k.data.angle = math.radians(win); S.collection.objects.link(k); k.location = loc; k.rotation_euler = (Vector(ziel) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); S.camera = k; S.render.filepath = os.path.abspath(os.path.join(OB, f"monte{i}.png")); bpy.ops.render.render(write_still=True, scene=S.name); print("BILD", i, flush=True)
