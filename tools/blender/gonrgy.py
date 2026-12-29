"""Świat Montego: puszka GÖNRGY (rysowana od nowa według jego filmów) + szyldy. Bez Blendera: python tools/blender/gonrgy.py → out/gonrgy.jpg. W Blenderze: import gonrgy; gonrgy.dose("raspberry", h=…) → obiekt (przód −y, dno z=0)."""
import math, os, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SD = os.environ.get("SCHRIFT") or os.path.join(os.path.expanduser("~"), ".cache", "stadt_fonts"); os.makedirs(SD, exist_ok=True); U = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
def schrift(n, g):
    p = os.path.join(SD, os.path.basename(n))
    if not os.path.exists(p): urllib.request.urlretrieve(U + n, p)
    return ImageFont.truetype(p, g)
RUND, MONO, FETT = "lilitaone/LilitaOne-Regular.ttf", "vt323/VT323-Regular.ttf", "anton/Anton-Regular.ttf"
# smak: (kolor góry, kolor dołu, napis, owoc, kolor owocu, wzór)
SORTEN = {"raspberry": ("#c01f2a", "#8e1220", "RASPBERRY CHEESECAKE", "himbeere", "#e5566a", "blasen"), "tropical": ("#e0a516", "#c07f0c", "TROPICAL EXOTIC", "palme", "#2f9d55", "blasen"), "blaubeere": ("#2f9fd6", "#17629f", "BLAUBEERE KOKOSNUSS", "beere", "#2b3f94", "blasen"),
          "pflaume": ("#5a2f9e", "#3c1c74", "PFLAUME ZIMT", "pflaume", "#7c46c8", "punkte"), "cherry": ("#2a1216", "#7d1420", "COLA CHERRY", "kirsche", "#d3202f", "punkte"), "acai": ("#1d1526", "#4b1f63", "BLACK AÇAÍ", "beere", "#6b2a86", "blasen")}
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def text(t, f, farbe, sp=0):
    b = f.getbbox(t, stroke_width=sp); L = Image.new("RGBA", (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0)); ImageDraw.Draw(L).text((4 - b[0], 4 - b[1]), t, fill=farbe, font=f, stroke_width=sp, stroke_fill=farbe); return L
def frucht(art, farbe, g=300):
    L = Image.new("RGBA", (g, g), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = g / 2; F = rgb(farbe); hell = tuple(min(255, int(x * 1.25 + 30)) for x in F); gr = (58, 160, 82)
    if art == "himbeere":
        for j in range(5):
            for i in range(5 - (j > 2) * (j - 2)): x, y = c + (i - (4 - (j > 2) * (j - 2)) / 2) * 44, g * .34 + j * 36; d.ellipse([x - 25, y - 25, x + 25, y + 25], fill=F, outline=(150, 30, 50), width=4); d.ellipse([x - 12, y - 14, x - 2, y - 4], fill=hell)
    elif art == "palme":
        d.polygon([(c - 14, g * .95), (c + 14, g * .95), (c + 6, g * .4), (c - 8, g * .4)], fill=(150, 96, 48))
        for a in range(7): w = math.pi * (1.02 + a / 6 * .96); x, y = c + math.cos(w) * g * .42, g * .4 + math.sin(w) * g * .30 + 24; d.polygon([(c, g * .36), ((c + x) / 2 + 12, (g * .36 + y) / 2 - 34), (x, y), ((c + x) / 2 - 8, (g * .36 + y) / 2 + 4)], fill=F if a % 2 else gr)
    elif art == "kirsche":
        for x in (-46, 46): d.line([(c + x, g * .62), (c + 26, g * .12)], fill=gr, width=9); d.ellipse([c + x - 50, g * .5, c + x + 50, g * .5 + 100], fill=F); d.ellipse([c + x - 26, g * .55, c + x - 6, g * .62], fill=hell)
    else:
        d.ellipse([c - 105, g * .2, c + 105, g * .2 + 210], fill=F); d.ellipse([c - 60, g * .28, c - 22, g * .28 + 44], fill=hell)
        if art == "pflaume": d.ellipse([c + 10, g * .42, c + 118, g * .42 + 116], fill=(240, 160, 50)); d.ellipse([c + 42, g * .53, c + 86, g * .53 + 46], fill=(150, 80, 40))
        else: d.polygon([(c, g * .2 - 14), (c + 26, g * .2 + 26), (c - 26, g * .2 + 26)], fill=tuple(int(x * .6) for x in F))
    return L
def etikett(s, W=1024, H=1024):  # tekstura owijana wokół puszki; dwa przody (0° i 180°)
    o, u, name, art, fc, muster = SORTEN[s]; A = Image.new("RGB", (W, H)); d = ImageDraw.Draw(A); a, b = rgb(o), rgb(u)
    for y in range(H): k = (y / H) ** 1.4; d.line([(0, y), (W, y)], fill=tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3)))
    import random; r = random.Random(s); B = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(B)
    if muster == "punkte":
        for y in range(0, H, 22):
            for x in range(0, W, 22):
                q = .5 + .5 * math.sin(math.hypot(x % (W // 2) - W / 4, y - H * .72) / 34); z = 1 + 7 * q; e.ellipse([x + (y // 22 % 2) * 11 - z, y - z, x + (y // 22 % 2) * 11 + z, y + z], fill=(226, 150, 40, 150))
    else:
        for _ in range(260): y = H * (1 - .30 * r.random() ** 1.5); x, z = r.random() * W, r.uniform(2, 11); e.ellipse([x - z, y - z, x + z, y + z], outline=(255, 235, 245, 170), width=2)
    A.paste(B, (0, 0), B); G = text("GÖNRGY", schrift(RUND, 210), (246, 244, 236, 255), 5).rotate(90, expand=True); G = G.resize((150, int(H * .60)), Image.LANCZOS); X = frucht(art, fc).resize((150, 150), Image.LANCZOS); S = text("G steht für Gönnen", schrift(MONO, 50), (246, 244, 236, 255)).rotate(90, expand=True); N = schrift(MONO, 46)
    for cx in (W // 4, W * 3 // 4):
        A.paste(G, (cx - 95, int(H * .13)), G); A.paste(X, (cx - 84, int(H * .13 + H * .60 * .655)), X); A.paste(S, (cx + 78, int(H * .16)), S); w = text(name, N, (246, 244, 236, 255)); w = w.resize((min(w.width, 330), w.height), Image.LANCZOS); A.paste(w, (cx - w.width // 2, int(H * .775)), w); w = text("GESCHMACK", schrift(MONO, 38), (246, 244, 236, 255)); A.paste(w, (cx - w.width // 2, int(H * .825)), w); w = text("Eiskalt genießen", schrift(MONO, 32), (246, 244, 236, 255)); A.paste(w, (cx - w.width // 2, int(H * .06)), w)
    return A
def schriftzug(t="GÖNRGY", farbe="#f6f4ec", g=400): return text(t, schrift(RUND, g), rgb(farbe) + (255,), g // 50)
def dose(s, h=1.0, name=None, out="out/monte"):
    import bpy, numpy as np; os.makedirs(out, exist_ok=True); r = h * .197; n = 48; P = [(.84, 0), (.90, .012), (1, .045), (1, .905), (.93, .945), (.80, .972), (.83, .985), (.83, 1), (.76, .992), (.74, .97), (0, .97)]; V, F, uv, mi = [], [], [], []
    for q, z in P: V += [(r * q * math.sin(2 * math.pi * i / n), -r * q * math.cos(2 * math.pi * i / n), z * h) for i in range(n)]
    for k in range(len(P) - 1):
        for i in range(n): F.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)); z0, z1 = [(P[j][1] - .012) / (.945 - .012) for j in (k, k + 1)]; u0, u1 = i / n + .25, (i + 1) / n + .25; uv += [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]; mi.append(0 if 1 <= k <= 3 else 1)
    b0 = len(V); V += [(r * (.16 + .30 * a) * math.cos(w) if False else r * .30 * math.cos(w), r * .30 * math.sin(w) * 1.5 - r * .1, h * (.985 + .006 * a)) for a in (0, 1) for w in [2 * math.pi * i / 16 for i in range(16)]]; F.append(tuple(b0 + 16 + i for i in range(16))); uv += [(0, 0)] * 16; mi.append(1)
    m = bpy.data.meshes.new(name or "dose_" + s); m.from_pydata(V, [], F); u = m.uv_layers.new(name="UV"); u.data.foreach_set("uv", [c for q in uv for c in q]); p = os.path.abspath(os.path.join(out, f"etikett_{s}.png")); etikett(s).save(p)
    for i in (0, 1):
        q = bpy.data.materials.get(("dose_" + s, "alu")[i]) or bpy.data.materials.new(("dose_" + s, "alu")[i]); q.use_nodes = True; t = q.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Metallic"].default_value = (.35, .95)[i]; b.inputs["Roughness"].default_value = (.30, .28)[i]
        if i: b.inputs["Base Color"].default_value = (.78, .80, .83, 1)
        elif not any(x.type == "TEX_IMAGE" for x in t.nodes): im = t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(p); im.image.pack(); t.links.new(im.outputs[0], b.inputs["Base Color"])
        m.materials.append(q)
    m.polygons.foreach_set("material_index", mi); m.polygons.foreach_set("use_smooth", [True] * len(F)); m.update(); o = bpy.data.objects.new(m.name, m); bpy.context.collection.objects.link(o); return o
if __name__ == "__main__" and "bpy" not in sys.modules:
    A = Image.new("RGB", (6 * 300, 640), "#ffffff"); [A.paste(etikett(s).crop((40, 0, 472, 1024)).resize((270, 640)), (300 * i + 15, 0)) for i, s in enumerate(SORTEN)]; os.makedirs("out", exist_ok=True); A.save("out/gonrgy.jpg", quality=88)
