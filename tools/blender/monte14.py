# E14: Monte (karykatura, bez prawdziwych logo) na bazie riese2.py: inna głowa, czapka z płaskim denkiem pod miasto, kaptur, tatuaż na szyi → public/stadt/w12/monte*.glb
# blender -b human_base_meshes_bundle.blend -P tools/blender/monte14.py -- export [bild]      bild = klatki próbne z miastem na czapce → out/monte/*.png
import os, sys, math
HIER = os.path.dirname(os.path.abspath(__file__)); Q = open(os.path.join(HIER, "riese2.py"), encoding="utf-8").read(); ARG_ = sys.argv[sys.argv.index("--") + 1:]
def tausch(a, b, n=1):
    global Q
    assert Q.count(a) >= 1, "riese2.py się zmienił, brak: " + a[:60]; Q = Q.replace(a, b) if n == 0 else Q.replace(a, b, n)
tausch("x * (1 + .46 * w)", "x * (1 + .30 * w)"); tausch("(y + .117) * 1.4 * w", "(y + .117) * .15 * w"); tausch("(z - .25) * .42 * w", "(z - .25) * .1 * w")          # nos zwykły
tausch("1 + .085 * k * ss(ax, .02, .05)", "1 + .15 * k * ss(ax, .02, .05)"); tausch("* .0066 * np.exp", "* -.003 * np.exp")                                        # szczęka szersza, policzki pełne
tausch(".262 - (.262 - z) * 1.11", ".262 - (.262 - z) * 1.13"); tausch("alles = lambda p: plattform(form(p))", """FORM_ALT = form; WJ = os.path.join(HIER, "..", "..", "folgen", "personen", "monte_form.json")
if os.path.exists(WJ) and "front" not in ARG:   # kształt z prawdziwych kadrów: gładkie przesunięcie x/z (RBF), kotwice na czaszce i szyi
    import json; w_ = np.array(json.load(open(WJ))["p"]); an = np.array([(x_, z_, 0, 0) for x_ in (-.09, -.045, 0, .045, .09) for z_ in (.10, .335, .37)]); w_ = np.vstack([w_, an]); q_ = lambda a, b: (lambda r2: r2 * np.log(r2 + 1e-9))(((a[:, None, :2] - b[None, :, :2]) ** 2).sum(-1) * 400); T_ = np.c_[np.ones(len(w_)), w_[:, :2]]; A_ = np.block([[q_(w_, w_) + np.eye(len(w_)) * .02, T_], [T_.T, np.zeros((3, 3))]]); C_ = np.linalg.solve(A_, np.vstack([w_[:, 2:], np.zeros((3, 2))]))
    def form(p): p = FORM_ALT(p); d = np.vstack([q_(p[i:i + 4000, [0, 2]], w_) @ C_[:-3] + np.c_[np.ones(len(p[i:i + 4000])), p[i:i + 4000, [0, 2]]] @ C_[-3:] for i in range(0, len(p), 4000)]); k = ss(p[:, 1], .055, .005) * ss(p[:, 2], .10, .135) * ss(p[:, 2], .36, .33); d = np.clip(d, -.02, .02) * k[:, None]; d[:, 0] = np.where(np.abs(p[:, 0]) < 1e-6, 0, d[:, 0]); p = p.copy(); p[:, 0] += d[:, 0]; p[:, 2] += d[:, 1]; return p
alles = lambda p: form(p)""")
tausch(".31 + (z - .31) * 1.1, z)); return p", ".31 + (z - .31) * .66, z)); p[:, 0] *= 1 + .045 * ss(p[:, 2], .12, .17); return p")   # czaszka niższa (kryje ją czapka), twarz szersza
tausch("(ax - EX) * .2 * q", "(ax - EX) * .26 * q"); tausch("(z - EZ) * .2 * q", "(z - EZ) * .26 * q"); tausch("r = .0136;", "r = .0147;")   # większe oczy
tausch('C = np.tile(lin("#d99f78")', 'C = np.tile(lin("#f0b8a2")'); tausch("bart * (.32 + .26", "bart * (.10 + .10"); tausch('"#3c281c", .85', '"#b98d6c", .38'); tausch('("#33231a", "#3f2c20", "#4a3426", "#2a1c14")', '("#c4a07c", "#b8926c", "#cfae8c", "#a98460")'); tausch("x = .0135 + t * .0415", "x = .0150 + t * .0330"); tausch(".34 * wa * (.75", ".55 * wa * (.75"); tausch("for i in range(1500):", "for i in range(520):")
tausch("RUHE = .4 ", "RUHE = .50 "); tausch("ruhe = lambda p: p + lid(p, RUHE)", "ruhe = lambda p: p + lid(p, RUHE) + ecken(p, -.0015, -.0026)"); tausch("p[:, 0] *= 1 + .15 * mu", "p[:, 0] *= 1 + .03 * mu"); tausch('mi("#bd6a5e", li * .9)', 'mi("#c07a6c", li * .85)'); tausch('"#828c74"', '"#8a9a98"')
tausch('T1 = ["#1c130e", "#271a12", "#33231a", "#140d0a", "#3f2c20"]', 'T1 = ["#5a4230", "#6b4f39", "#4a3626", "#7a5c43", "#54402f"]'); tausch("RNG.choice(oben_, 4200)", "RNG.choice(oben_, 0)"); tausch("\nbueschel(460)", "\n")
tausch('lin("#d01f2e")', 'lin("#17181d")', 0); tausch('lin("#0f7a3c" if j % 4 else "#f2c230")', 'lin("#17181d" if j % 4 else "#24262d")'); tausch("aus * (.0046 + .0058 * math.cos(b_))", "aus * (.010 + .0125 * math.cos(b_)) * (1 + 1.1 * max(0, aus[1]))"); tausch("* .0074 * math.sin(b_)", "* .0115 * (1 + 1.3 * max(0, aus[1])) * math.sin(b_)")
tausch('hemd = ss(Z, .118', '''def maske(datei, u, w_):   # u, w_ w 0..1 → jasność obrazu
    b = bpy.data.images.load(datei); W_, H_ = b.size; px = np.empty(W_ * H_ * 4, np.float32); b.pixels.foreach_get(px); px = px.reshape(H_, W_, 4)[:, :, 0]; ok = (u > 0) & (u < 1) & (w_ > 0) & (w_ < 1); return np.where(ok, px[np.clip((w_ * H_).astype(int), 0, H_ - 1), np.clip((u * W_).astype(int), 0, W_ - 1)], 0)
hb = np.arctan2(X, -(Y - .01)); mi("#1d272e", .95 * maske(os.environ["TATTOO"] + "/hals.png", .5 + hb / 2.5, (Z - .0755) / .1125) * (Y < .02) * ss(Z, .176, .168))
mi('#b9745f', .42 * np.exp(-(((AX - EX) / .016) ** 2 + ((Z - .2615) / .0034) ** 2)) * ss(-Y, .08, .1)); mi('#c98670', .30 * np.exp(-((AX - .030 - (.232 - Z) * .35) / .0022) ** 2) * ss(Z, .205, .212) * ss(Z, .238, .230) * ss(-Y, .07, .09))
sx, sz = (X + .047) / .0062, (Z - .2475) / .0078; mi("#3c7f98", .92 * ss(np.abs(sx) ** 1.4 + np.abs(sz) ** 1.4, 1.05, .8) * (Y < -.05)); sch = np.abs(np.sin((Z - .27) * 900 + np.sin(Y * 420) * 1.6)); mi("#5a7484", .55 * ss(sch, .42, .2) * ss(-X, .058, .062) * ss(Z, .268, .272) * ss(Z, .298, .292) * ss(Y, -.074, -.066) * ss(Y, -.036, -.044))
hemd = ss(Z, .118''')
tausch('netz("chrom", form(P), F, K)', "None"); tausch('def ex(name, obs):', '''exec(open(os.path.join(HIER, "monte_kappe.py"), encoding="utf-8").read())
def ex(name, obs):'''); tausch('("haut", "zahn", "schlund", "haar", "locken", "wimpern", "chrom", "stoff")', '("haut", "zahn", "schlund", "haar", "wimpern", "stoff", "hoodie", "band", "aermel", "hosen", "schuhe", "haende", "kette")')
for a, b in (('"riese"', '"monte"'), ('"riese_braue0"', '"monte_braue0"'), ('"riese_braue1"', '"monte_braue1"'), ('"riese_auge"', '"monte_auge"'), ('"riese.blend"', '"monte.blend"'), ('"kragen.npy"', '"kragen_monte.npy"')): tausch(a, b)
Q += '\nif "export" in ARG: ex("monte_kappe", [nm["kappe"], nm["emblem"]])\nif "front" in ARG or "test" in ARG: exec(open(os.path.join(HIER, "monte_front.py"), encoding="utf-8").read())\nif "bild" in ARG: exec(open(os.path.join(HIER, "monte_bild.py"), encoding="utf-8").read())\n'
exec(compile(Q, "riese2+monte14", "exec"), {"__name__": "__main__", "__file__": os.path.join(HIER, "riese2.py"), "HIER": HIER})
