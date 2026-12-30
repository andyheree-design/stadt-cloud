# Po tiere14.py: wycina włoski, które przebijają przez opaski na nadgarstkach i różowe wnętrze uszu (w miejscu, indeksy zdegenerowane).
import json, struct, sys, math
def przytnij(q):
    b = bytearray(open(q, "rb").read()); n = struct.unpack_from("<I", b, 12)[0]; g = json.loads(b[20:20 + n]); BIN = 28 + n
    def acc(i):
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; f = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]; k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        o = BIN + v.get("byteOffset", 0) + a.get("byteOffset", 0); st = v.get("byteStride") or struct.calcsize(f) * k
        return [struct.unpack_from(f"<{k}{f}", b, o + j * st) for j in range(a["count"])], o, f, a
    razem = 0
    for nd in g["nodes"]:
        nazwa = nd.get("name", "")
        if "mesh" not in nd or not nazwa.startswith(("arm_", "ohr_")): continue
        P = g["meshes"][nd["mesh"]]["primitives"]; zaslona = []
        for p in P:
            mat = g["materials"][p["material"]]["name"]; pos = acc(p["attributes"]["POSITION"])[0]
            if nazwa.startswith("arm_") and mat == "stoff": zaslona += pos
            if nazwa.startswith("ohr_") and mat == "fell":
                col, _, f, _ = acc(p["attributes"]["COLOR_0"]); s = {"H": 65535, "B": 255, "f": 1}[f]
                zaslona += [x for x, c in zip(pos, col) if c[0] / s > .9 and c[2] / s > .25]
        if not zaslona: continue
        r = .022 if nazwa.startswith("arm_") else .013
        for p in P:
            if g["materials"][p["material"]]["name"] != "fell": continue
            pos = acc(p["attributes"]["POSITION"])[0]; idx, o, f, _ = acc(p["indices"]); idx = [i[0] for i in idx]; par = list(range(len(pos)))
            def root(i):
                while par[i] != i: par[i] = par[par[i]]; i = par[i]
                return i
            for t in range(0, len(idx), 3):
                for j in (1, 2): par[root(idx[t + j])] = root(idx[t])
            K = {}
            for i in range(len(pos)): K.setdefault(root(i), []).append(i)
            zle = set()
            for k, v in K.items():
                if len(v) != 4: continue  # włosek = 4 wierzchołki
                trzy = sorted(v)[:3]; c = [sum(pos[i][a] for i in trzy) / 3 for a in range(3)]
                if any(math.dist(c, z) < r for z in zaslona): zle.add(k)
            for t in range(0, len(idx), 3):
                if root(idx[t]) in zle: struct.pack_into(f"<3{f}", b, o + t * struct.calcsize(f), idx[t], idx[t], idx[t])
            razem += len(zle)
    open(q, "wb").write(b); print(q, "przycięte włoski:", razem)
for q in sys.argv[1:]: przytnij(q)
