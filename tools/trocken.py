"""B-123: suchy test modelu na laptopie, zanim pójdzie do chmury (bez Blendera, kilka sekund).
python -X utf8 tools/trocken.py tools/blender/tungtung15.py tung    wykonuje funkcje budujące siatkę i sprawdza kolory, ściany, wymiary"""
import sys, types, math, pathlib
class V:
    def __init__(s, q=(0, 0, 0)): s.q = tuple(float(x) for x in q)
    x = property(lambda s: s.q[0]); y = property(lambda s: s.q[1]); z = property(lambda s: s.q[2]); length = property(lambda s: math.sqrt(s.dot(s)))
    def __iter__(s): return iter(s.q)
    def __getitem__(s, i): return s.q[i]
    def __add__(s, o): return V(a + b for a, b in zip(s, o))
    def __sub__(s, o): return V(a - b for a, b in zip(s, o))
    def __mul__(s, k): return V(a * k for a in s)
    __rmul__ = __mul__
    def __truediv__(s, k): return s * (1 / k)
    def __neg__(s): return s * -1
    def dot(s, o): return sum(a * b for a, b in zip(s, o))
    def cross(s, o): a, b = s.q, o.q; return V((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))
    def normalized(s): n = s.length; return s * (1 / n) if n else V()
    def orthogonal(s): return s.cross(V((1, 0, 0) if abs(s.x) < .9 * s.length else (0, 1, 0)))
class M:
    def __init__(s, r): s.r = r
    def __matmul__(s, o): return M([[sum(s.r[i][k] * o.r[k][j] for k in range(3)) for j in range(3)] for i in range(3)]) if isinstance(o, M) else V(sum(a * b for a, b in zip(z, o)) for z in s.r)
    @staticmethod
    def Rotation(w, _, ax):
        c, d = math.cos(w), math.sin(w); return M({"X": [[1, 0, 0], [0, c, -d], [0, d, c]], "Y": [[c, 0, d], [0, 1, 0], [-d, 0, c]], "Z": [[c, -d, 0], [d, c, 0], [0, 0, 1]]}[ax])
def main(datei, *fns):
    b = types.ModuleType("bpy"); m = types.ModuleType("mathutils"); m.Vector, m.Matrix = V, M; sys.modules.update(bpy=b, mathutils=m); p = pathlib.Path(datei).resolve(); q = p.read_text(encoding="utf-8")
    i = q.index("\nbpy.ops.wm.read_factory_settings"); g = {"__file__": str(p), "__name__": "trocken"}; exec(compile(q[:i], str(p), "exec"), g)
    for fn in fns:
        g["NODES"].clear(); g[fn](); N = g["NODES"]; A = [v for d in N.values() for v in d["v"]]
        for n, d in N.items():
            assert len(d["c"]) == len(d["v"]) and all(len(c) == 4 and all(0 <= x <= 1 for x in c) for c in d["c"]), f"{fn}/{n}: kolory"; assert len(d["m"]) == len(d["f"]) and all(0 <= k < len(d["v"]) for f in d["f"] for k in f), f"{fn}/{n}: ściany"; assert d["par"] is None or d["par"] in N, f"{fn}/{n}: rodzic"
        print(f"OK {fn}: {len(N)} węzłów, {len(A)} punktów, " + ", ".join(f"{a} {min(v[k] for v in A):.2f}…{max(v[k] for v in A):.2f}" for k, a in enumerate("xyz")))
if __name__ == "__main__": main(*sys.argv[1:])
