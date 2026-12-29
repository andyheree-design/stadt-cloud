# render wzorcowy do gesicht_form.py: przód, kamera równoległa, bez czapki, spokojna mina
import json; OB = os.path.join(os.path.dirname(HIER), "..", "out", "monte"); os.makedirs(OB, exist_ok=True)
for t in ("haut", "zahn", "schlund"):
    for q in nm[t].data.shape_keys.key_blocks[1:]: q.value = 0
for o in S.collection.objects:
    mt = o.data.materials[0]; mt.use_nodes = True; N, LN = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; LN.new(a.outputs[0], b.inputs["Base Color"]) if not o.name.startswith("haut") else None; b.inputs["Roughness"].default_value = .6; o.hide_render = o.name.split(".")[0] in ("kappe", "emblem")
N, LN = kopf.data.materials[0].node_tree.nodes, kopf.data.materials[0].node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); haut_mix()
a = nm["auge"]; a.location = Vector(((auge[0] - NULL) * 25).tolist()); b = a.copy(); S.collection.objects.link(b); b.location = Vector(((auge[1] - NULL) * 25).tolist())
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.8, .85, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9; S.world = w
l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = 2; l.data.angle = .3; l.rotation_euler = (1.0, 0, -.3); S.collection.objects.link(l)
k = bpy.data.objects.new("c", bpy.data.cameras.new("c")); k.data.type = "ORTHO"; k.data.ortho_scale = .34 * 25; S.collection.objects.link(k); zc = .245; k.location = (0, -30, (zc - NULL[2]) * 25); k.rotation_euler = (PI / 2, 0, 0); S.camera = k
S.view_settings.view_transform = "Standard"; S.render.engine = "CYCLES"; S.cycles.samples = 32; S.cycles.use_denoising = True; S.render.resolution_x = S.render.resolution_y = 900; S.render.filepath = os.path.abspath(os.path.join(OB, "front.png")); bpy.ops.render.render(write_still=True, scene=S.name); json.dump(dict(breite=.34, x=0., z=zc), open(os.path.join(OB, "front.json"), "w")); print("BILD front")

if "test" in ARG:   # szara twarz: przód, 3/4, bok
    for i, (x, y) in enumerate(((0, -30), (-19, -23), (-30, 0))): k.location = (x, y, (zc - NULL[2]) * 25); k.rotation_euler = (Vector((0, 1.5 if i else 0, (zc - NULL[2]) * 25)) - Vector((x, y, (zc - NULL[2]) * 25))).to_track_quat("-Z", "Y").to_euler(); S.render.filepath = os.path.abspath(os.path.join(OB, f"test{i}.png")); bpy.ops.render.render(write_still=True, scene=S.name)
