# E13: szczelność koszulki przy szyi (B-78) i grzbiet nosa pod stokiem. blender -b --factory-startup -P tools/blender/pruef13.py
import bpy, os, sys, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "public", "stadt", "w12")
def lade(n):
    alt = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(W, n + ".glb")); V, F = [], []
    for o in set(bpy.data.objects) - alt:
        if o.type != "MESH": continue
        k = len(V); V += [o.matrix_world @ p.co for p in (o.data.shape_keys.key_blocks[0].data if o.data.shape_keys else o.data.vertices)]; F += [[i + k for i in p.vertices] for p in o.data.polygons]
    return V, F
a, b = lade("riese"), lade("riese_koerper"); n = len(a[0]); T = BVHTree.FromPolygons(a[0] + b[0], a[1] + [[i + n for i in f] for f in b[1]])
# promienie z kamery przed twarzą na pas barków: pudło albo tylna strona ściany otoczone trafieniami = dziura
xs, zs = np.linspace(-2.6, 2.6, 131), np.linspace(-3.9, -1.9, 51); loch = 0; wo = []
for c in (Vector((0, -7, 0)), Vector((1.5, -6, .5)), Vector((-1.5, -6, .5))):
    M = np.zeros((len(zs), len(xs)))
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            d = (Vector((x, .2, z)) - c).normalized(); h = T.ray_cast(c, d); M[i, j] = 1 if h[0] is not None and h[1].dot(d) < 0 else 0
    for i in range(3, len(zs) - 3):
        for j in range(3, len(xs) - 3):
            if not M[i, j] and M[i:, j].any() and M[:i, j].any() and M[i, :j].any() and M[i, j:].any(): loch += 1; wo.append((round(xs[j], 1), round(zs[i], 1)))
print("DZIURY", loch, sorted(set(wo))[:12])
print("GRZBIET", [(round(z, 2), round(max((h[0].z for x in (-.1, 0, .1) for h in [T.ray_cast(Vector((x, -z, 3 if z > .9 else 1.0)), Vector((0, 0, -1)))] if h[0]), default=9), 2)) for z in np.arange(-1.2, 1.6, .15)])
sys.exit(1 if loch else 0)
