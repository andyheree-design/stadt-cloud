# blender -b --factory-startup -P tools/blender/szene_render.py -- szene.glb cycles|eevee PRÓBKI wynik.png [skala%]
import bpy, sys, time, math
from mathutils import Vector
glb, motor, n, out, *rest = sys.argv[sys.argv.index("--") + 1:]; n = int(n); S = bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; T = time.time(); bpy.ops.import_scene.gltf(filepath=glb); print(f"WYNIK import {time.time() - T:.1f} s, {len(S.objects)} obiektów, {len(bpy.data.materials)} materiałów")
NAME = next(me.color_attributes[0].name for me in bpy.data.meshes if len(me.color_attributes))  # nie zmieniać nazwy: importer sam podłącza warstwę po nazwie (czarny obraz 27.12)
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
v = 0
for m in bpy.data.materials:  # kolor wierzchołków × kolor materiału (tak jak w filmie)
    if "|V" not in m.name or not m.node_tree: continue
    N, L = m.node_tree.nodes, m.node_tree.links
    if any(q.type in ("VERTEX_COLOR", "ATTRIBUTE") for q in N): v += 1; continue
    for q in list(N):
        s = q.inputs.get("Base Color") if q.type == "BSDF_PRINCIPLED" else q.inputs.get("Color") if q.type == "EMISSION" else None
        if s is None: continue
        a = N.new("ShaderNodeAttribute"); a.attribute_name = NAME; x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; A, B, R = x.inputs[6], x.inputs[7], x.outputs[2]
        if s.is_linked: L.new(s.links[0].from_socket, A)
        else: A.default_value = s.default_value
        L.new(a.outputs["Color"], B); L.new(R, s); v += 1
print("WYNIK kolor wierzchołków w", v, "materiałach")
W = bpy.data.worlds.new("W"); S.world = W; W.use_nodes = True; N, L = W.node_tree.nodes, W.node_tree.links; N.clear()
tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); cr = N.new("ShaderNodeValToRGB"); bg = N.new("ShaderNodeBackground"); o = N.new("ShaderNodeOutputWorld"); L.new(tc.outputs["Generated"], sp.inputs[0]); L.new(sp.outputs[2], cr.inputs[0]); L.new(cr.outputs[0], bg.inputs[0]); L.new(bg.outputs[0], o.inputs[0]); bg.inputs[1].default_value = 1.0
e = cr.color_ramp.elements; e[0].position = 0; e[0].color = lin("#fff0cf"); e[1].position = 1; e[1].color = lin("#0550c8"); q = e.new(.08); q.color = lin("#86d0ff"); q = e.new(.42); q.color = lin("#1c7ff0")
sun = bpy.data.lights.new("S", "SUN"); sun.energy = 5.0; sun.angle = math.radians(1.6); sun.color = (1, .87, .66); so = bpy.data.objects.new("S", sun); S.collection.objects.link(so); so.rotation_euler = Vector((-.38, -.85, .8)).to_track_quat("Z", "Y").to_euler()
cd = bpy.data.cameras.new("K"); cd.sensor_fit = "VERTICAL"; cd.angle = math.radians(56); cd.clip_end = 900; cd.clip_start = .05; K = bpy.data.objects.new("K", cd); S.collection.objects.link(K); S.camera = K
def kam(x): K.location = (x, -7.4, 1.75); K.rotation_euler = (Vector((0, 3, 2.0)) - K.location).to_track_quat("-Z", "Y").to_euler()
kam(.25); cd.dof.use_dof = True; cd.dof.focus_distance = 4.8; cd.dof.aperture_fstop = .7
r = S.render; r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(rest[0]) if rest else 100; r.use_persistent_data = True; r.image_settings.file_format = "PNG"
S.view_settings.view_transform = "Khronos PBR Neutral"
if motor == "cycles":
    r.engine = "CYCLES"; c = S.cycles; c.device = "CPU"; c.samples = n; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; c.diffuse_bounces = 3; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False
else: r.engine = "BLENDER_EEVEE"; S.eevee.taa_render_samples = n; S.eevee.use_raytracing = True
for i, x in enumerate((.25, .27)):  # druga klatka = koszt jednej klatki filmu (scena już wczytana)
    kam(x); r.filepath = out if i == 0 else out.replace(".png", "_2.png"); T = time.time(); bpy.ops.render.render(write_still=True); print(f"WYNIK {motor} {n} próbek, klatka {i + 1}: {time.time() - T:.1f} s", flush=True)
im = bpy.data.images.load(out); px = list(im.pixels[::401]); h = sum(px[i] for i in range(0, len(px))) / len(px); print(f"WYNIK jasność {h:.2f}"); assert h > .3, "obraz za ciemny (kolory wierzchołków?)"
