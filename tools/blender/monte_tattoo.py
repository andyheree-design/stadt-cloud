# własny wzór tatuażu szyi i policzka (nie kopia prawdziwego): maski PNG dla monte14.py. python3 monte_tattoo.py <katalog>
import sys, math; from PIL import Image, ImageDraw, ImageFont, ImageFilter
Z = sys.argv[1]; F = next(p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/georgiab.ttf") if __import__("os").path.exists(p))
m = Image.new("L", (1200, 900), 0); d = ImageDraw.Draw(m)      # szyja: x −0,075…0,075, z 0,075…0,1875
d.text((600, 330), "STADT", fill=255, font=ImageFont.truetype(F, 235), anchor="mm", stroke_width=9, stroke_fill=255)
for e in (-1, 1):
    for i in range(11):
        t = i / 10; x, y = 600 + e * (60 + 470 * t), 640 - 330 * t ** 2.1; a = math.atan2(-330 * 2.1 * max(t, .05) ** 1.1, e * 470)
        for s in (-1, 1): b = a + s * .75; p = [(x, y), (x + 34 * math.cos(b - .38), y + 34 * math.sin(b - .38)), (x + 74 * math.cos(b), y + 74 * math.sin(b)), (x + 34 * math.cos(b + .38), y + 34 * math.sin(b + .38))]; d.polygon(p, fill=235)
    d.line([(600 + e * (60 + 470 * t / 20), 640 - 330 * (t / 20) ** 2.1) for t in range(21)], fill=235, width=10)
d.text((600, 760), "✦ XII · XXIX ✦".replace("✦", "·"), fill=220, font=ImageFont.truetype(F, 80), anchor="mm"); m.filter(ImageFilter.GaussianBlur(3)).save(Z + "/hals.png")
