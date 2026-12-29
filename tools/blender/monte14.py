# E14: Monte (karykatura, bez prawdziwych logo) na bazie riese2.py: inna głowa, czapka z płaskim denkiem pod miasto, kaptur, tatuaż na szyi → public/stadt/w12/monte*.glb
# blender -b human_base_meshes_bundle.blend -P tools/blender/monte14.py -- export [bild]      bild = klatki próbne z miastem na czapce → out/monte/*.png
import os, sys, math
HIER = os.path.dirname(os.path.abspath(__file__)); Q = open(os.path.join(HIER, "riese2.py"), encoding="utf-8").read(); ARG_ = sys.argv[sys.argv.index("--") + 1:]
def tausch(a, b, n=1):
    global Q
    assert Q.count(a) >= 1, "riese2.py się zmienił, brak: " + a[:60]; Q = Q.replace(a, b) if n == 0 else Q.replace(a, b, n)
tausch("x * (1 + .46 * w)", "x * (1 + .16 * w)"); tausch("(y + .117) * 1.4 * w", "(y + .117) * .35 * w"); tausch("(z - .25) * .42 * w", "(z - .25) * .1 * w")          # nos zwykły
tausch("1 + .085 * k * ss(ax, .02, .05)", "1 + .15 * k * ss(ax, .02, .05)"); tausch("* .0066 * np.exp", "* -.003 * np.exp")                                        # szczęka szersza, policzki pełne
tausch(".262 - (.262 - z) * 1.11", ".262 - (.262 - z) * 1.03"); tausch("alles = lambda p: plattform(form(p))", "alles = lambda p: form(p)")
tausch(".31 + (z - .31) * 1.1, z)); return p", ".31 + (z - .31) * .72, z)); p[:, 0] *= 1 + .10 * ss(p[:, 2], .12, .17); return p")   # czaszka niższa (kryje ją czapka), twarz szersza
tausch("(ax - EX) * .2 * q", "(ax - EX) * .30 * q"); tausch("(z - EZ) * .2 * q", "(z - EZ) * .34 * q"); tausch("r = .0136;", "r = .0152;")   # większe oczy
tausch('C = np.tile(lin("#d99f78")', 'C = np.tile(lin("#e8b59a")'); tausch("bart * (.32 + .26", "bart * (.10 + .10"); tausch('"#3c281c"', '"#7a5638"'); tausch('"#828c74"', '"#7c94a6"')
tausch('T1 = ["#1c130e", "#271a12", "#33231a", "#140d0a", "#3f2c20"]', 'T1 = ["#5a4230", "#6b4f39", "#4a3626", "#7a5c43", "#54402f"]'); tausch("RNG.choice(oben_, 4200)", "RNG.choice(oben_, 0)"); tausch("\nbueschel(460)", "\n")
tausch('lin("#d01f2e")', 'lin("#17181d")', 0); tausch('lin("#0f7a3c" if j % 4 else "#f2c230")', 'lin("#17181d" if j % 4 else "#24262d")'); tausch("aus * (.0046 + .0058 * math.cos(b_))", "aus * (.010 + .0125 * math.cos(b_)) * (1 + 1.1 * max(0, aus[1]))"); tausch("* .0074 * math.sin(b_)", "* .0115 * (1 + 1.3 * max(0, aus[1])) * math.sin(b_)")
tausch('hemd = ss(Z, .118', '''tn = np.array([noise.noise(Vector((p[0] * 62, p[1] * 40, p[2] * 62 + 9))) for p in O]); t2 = np.array([noise.noise(Vector((p[0] * 34 + 5, p[1] * 34, p[2] * 40))) for p in O]); mi("#33414a", .8 * np.maximum(ss(np.abs(tn), .07, .03), ss(np.abs(t2), .05, .02)) * ss(Z, .163, .154) * ss(Z, .10, .11) * (Y < .05))
hemd = ss(Z, .118''')
tausch('netz("chrom", form(P), F, K)', "None"); tausch('def ex(name, obs):', '''exec(open(os.path.join(HIER, "monte_kappe.py"), encoding="utf-8").read())
def ex(name, obs):'''); tausch('("haut", "zahn", "schlund", "haar", "locken", "wimpern", "chrom", "stoff")', '("haut", "zahn", "schlund", "haar", "wimpern", "stoff", "hoodie", "band")')
for a, b in (('"riese"', '"monte"'), ('"riese_braue0"', '"monte_braue0"'), ('"riese_braue1"', '"monte_braue1"'), ('"riese_auge"', '"monte_auge"'), ('"riese.blend"', '"monte.blend"'), ('"kragen.npy"', '"kragen_monte.npy"')): tausch(a, b)
Q += '\nif "export" in ARG: ex("monte_kappe", [nm["kappe"], nm["emblem"]])\nif "bild" in ARG: exec(open(os.path.join(HIER, "monte_bild.py"), encoding="utf-8").read())\n'
exec(compile(Q, "riese2+monte14", "exec"), {"__name__": "__main__", "__file__": os.path.join(HIER, "riese2.py"), "HIER": HIER})
