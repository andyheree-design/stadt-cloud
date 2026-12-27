# podgląd olbrzyma: blender -b out/riese.blend -P tools/blender/riese_bild.py -- out/riese.png 0 2   (numery ujęć)
import bpy, sys, math
from mathutils import Vector
import os; bild, *nr = sys.argv[sys.argv.index("--") + 1:]; bild = os.path.abspath(bild); S = bpy.data.scenes["N"]; bpy.context.window.scene = S; nm = {o.name.split(".")[0]: o for o in S.collection.objects}; MIM = [k.name for k in nm["haut"].data.shape_keys.key_blocks][1:]
for o in list(S.collection.objects):
    mt = o.data.materials[0]; mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; L.new(a.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = {"haut": .46, "auge": .06, "zahn": .2, "haar": .38, "locken": .3, "chrom": .05}.get(mt.name, .5)
    if mt.name == "chrom": b.inputs["Metallic"].default_value = .9
    if mt.name == "haut": b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.12, .04, .02)
    if mt.name == "haut": t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 28; t.inputs["Detail"].default_value = 3; u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .16; u.inputs["Distance"].default_value = .02; g = N.new("ShaderNodeTexCoord"); L.new(g.outputs["Object"], t.inputs["Vector"]); L.new(t.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], b.inputs["Normal"])
M = [nm["haut"].matrix_world @ Vector(p) for p in S["auge"]]; a = nm["auge"]; a.location = M[0]; b = a.copy(); S.collection.objects.link(b); b.location = M[1]
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .62, .95, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8; S.world = w
for e_, r_, c_ in ((4.2, (.85, 0, -.6), (1, .9, .75)), (1.2, (1.1, 0, 2.4), (.7, .85, 1))): l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = e_; l.data.color = c_; l.data.angle = .1; l.rotation_euler = r_; S.collection.objects.link(l)
S.view_settings.view_transform = "Khronos PBR Neutral"; S.render.engine = "CYCLES"; S.cycles.samples = 7; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 400, 560; S.render.threads_mode = "FIXED"; S.render.threads = 2
V = (((0, -17, .2), (0, 0, -.35), {"froh": .25}), ((-9.5, -14, 1), (0, 1, -.4), {}), ((0, -14, -3.5), (0, 0, -.7), {"siu": 1}), ((0, -14, 5), (0, 0, -.1), {"zu": 1, "hatschi": .5}))
for i in map(int, nr):
    loc, ziel, ke = V[i]
    for t in ("haut", "zahn", "schlund"):
        for k in MIM: nm[t].data.shape_keys.key_blocks[k].value = ke.get(k, 0)
    k = bpy.data.objects.new("c", bpy.data.cameras.new("c")); k.data.angle = math.radians(33); S.collection.objects.link(k); k.location = loc; k.rotation_euler = (Vector(ziel) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); S.camera = k; S.render.filepath = bild.replace(".png", f"{i}.png"); bpy.ops.render.render(write_still=True); print("BILD", i, flush=True)
