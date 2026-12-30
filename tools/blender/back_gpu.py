# Miękkie cienie na karcie: blender -b --factory-startup -P tools/blender/back_gpu.py -- wejscie.glb wyjscie.glb [px=2048] [próbki=512]
# Cycles/OptiX wypala AO całej sceny do jednej mapy na drugim UV; w GLB jako occlusionTexture (three: aoMap, uv1), kolory i materiały bez zmian.
import bpy, sys, time
A = sys.argv[sys.argv.index("--") + 1:]; IN, OUT = A[:2]; PX = int(A[2]) if len(A) > 2 else 2048; N = int(A[3]) if len(A) > 3 else 512; t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=IN)
S.render.engine = "CYCLES"; P = bpy.context.preferences.addons["cycles"].preferences
for typ in ("OPTIX", "CUDA"):
    try: P.compute_device_type = typ
    except TypeError: continue
    P.get_devices(); D = [d for d in P.devices if d.type == typ]
    if D: break
assert D, "brak karty dla Cycles"
for d in P.devices: d.use = d in D
S.cycles.device = "GPU"; S.cycles.samples = N; print("KARTA", typ, [d.name for d in D], flush=True)
W = S.world or bpy.data.worlds.new("w"); S.world = W; W.light_settings.distance = 1.2
O = [o for o in S.objects if o.type == "MESH" and len(o.data.polygons)]; assert O, "pusta scena"
def szklo(m):  # świecące i przezroczyste nie rzucają cienia i nie dostają mapy
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None
    if not b: return True
    e = b.inputs["Emission Strength"]; c = b.inputs["Emission Color"]; return b.inputs["Alpha"].default_value < .95 or (e.default_value > .3 and (c.is_linked or max(c.default_value[:3]) > .3))
for o in O:
    if o.data.users > 1: o.data = o.data.copy()
    o.hide_render = bool(o.data.materials) and all(szklo(m) for m in o.data.materials)
Z = [o for o in O if not o.hide_render]
for o in Z:
    while len(o.data.uv_layers) < 1: o.data.uv_layers.new(name="UVMap")
    u = o.data.uv_layers.get("licht") or o.data.uv_layers.new(name="licht"); o.data.uv_layers.active = u
bpy.ops.object.select_all(action="DESELECT")
for o in Z: o.select_set(True)
bpy.context.view_layer.objects.active = Z[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0015, area_weight=.6); bpy.ops.object.mode_set(mode="OBJECT"); print("UV", f"{time.time() - t0:.0f} s", flush=True)
B = bpy.data.images.new("licht", PX, PX, alpha=False); B.colorspace_settings.name = "Non-Color"; M = {m for o in Z for m in o.data.materials if m and m.use_nodes}
for m in M: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = B; n.name = "licht"; m.node_tree.nodes.active = n
S.render.bake.margin = 6; bpy.ops.object.bake(type="AO", margin=6, use_clear=True); print("AO", f"{time.time() - t0:.0f} s", flush=True)
import numpy as np
q = np.empty(PX * PX * 4, np.float32); B.pixels.foreach_get(q); r = q.reshape(-1, 4)[:, 0]; print("SREDNIA", round(float(r.mean()), 3), "ROZRZUT", round(float(r.std()), 3)); assert r.std() > .03, "mapa pusta"
B.file_format = "JPEG"; B.pack()
G = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); G.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
for m in M:
    T = m.node_tree; g = T.nodes.new("ShaderNodeGroup"); g.node_tree = G; uv = T.nodes.new("ShaderNodeUVMap"); uv.uv_map = "licht"; n = T.nodes["licht"]
    T.links.new(uv.outputs[0], n.inputs[0]); sp = T.nodes.new("ShaderNodeSeparateColor"); T.links.new(n.outputs[0], sp.inputs[0]); T.links.new(sp.outputs[0], g.inputs[0])
for o in O: o.hide_render = False; o.data.uv_layers.active_index = 0
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True, export_materials="EXPORT", export_vertex_color="ACTIVE", export_animations=False, export_image_format="AUTO", export_cameras=False, export_lights=False, use_renderable=False)
import os; print(f"MODELL {OUT}: {os.path.getsize(OUT) // 1024} kB, {len(O)} węzłów, {time.time() - t0:.0f} s", flush=True)
