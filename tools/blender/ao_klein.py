"""Mapa cieni w GLB: szary JPEG q=78, rozdzielczość bez zmian. python tools/blender/ao_klein.py wejscie.glb wyjscie.glb"""
import io, json, struct, sys
from PIL import Image
b = open(sys.argv[1], "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); D = b[28 + n:]; V = j["bufferViews"]
T = [D[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in V]; k = next(i for i in j["images"] if i.get("name", "").startswith("licht"))
o = io.BytesIO(); Image.open(io.BytesIO(T[k["bufferView"]])).convert("L").save(o, "JPEG", quality=78, optimize=True); alt = len(T[k["bufferView"]]); T[k["bufferView"]] = o.getvalue(); k["mimeType"] = "image/jpeg"; out = b""
for v, t in zip(V, T): v["byteOffset"] = len(out); v["byteLength"] = len(t); out += t + b"\0" * (-len(t) % 4)
j["buffers"] = [{"byteLength": len(out)}]; h = json.dumps(j, separators=(",", ":")).encode(); h += b" " * (-len(h) % 4)
open(sys.argv[2], "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(h) + len(out)) + struct.pack("<I4s", len(h), b"JSON") + h + struct.pack("<I4s", len(out), b"BIN\0") + out); print(f"mapa {alt // 1024} -> {len(o.getvalue()) // 1024} kB")
