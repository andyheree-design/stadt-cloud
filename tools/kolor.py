# B-63: strażnik koloru. Użycie: python tools/kolor.py film.mp4  albo  python tools/kolor.py arkusz_kolumny:liczba gross_1.jpg ...
# Wzory larpniverse (pomiar 27.12): nasycenie mediana 155-158, jasność 111-137. E11 opublikowany: 108, skoki 72-153.
import subprocess, sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8"); W, H = 108, 192
def kadry(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-threads","2","-i",p,"-an","-vf",f"fps=2,scale={W}:{H}","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True,check=True).stdout, np.uint8).reshape(-1,H,W,3)
def arkusz(p, kol=7, wie=3):
    b, h = kol*W, wie*H; x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-vf",f"scale={b}:{h}","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True,check=True).stdout, np.uint8).reshape(h,b,3)
    return np.array([k for j in range(wie) for i in range(kol) if (k := x[j*H:(j+1)*H, i*W:(i+1)*W]).mean() > 4])
x = np.concatenate([arkusz(p) if p.endswith(".jpg") else kadry(p) for p in sys.argv[1:]]).astype(np.float32); mx, mn = x.max(3), x.min(3)
s = ((mx-mn)/np.maximum(mx,1)*255).mean((1,2)); y = (x@np.array([.299,.587,.114],np.float32)).mean((1,2))
print("nasycenie p10/mediana/p90", *np.percentile(s,[10,50,90]).round(), "| jasność", *np.percentile(y,[10,50,90]).round(), "| klatek", len(s)); print("po kolei:", *s.round().astype(int))
zle = [m for w, m in [(np.median(s) < 145, f"mediana nasycenia {np.median(s):.0f} < 145"), (np.percentile(s,10) < 115, f"najbledsze ujęcia {np.percentile(s,10):.0f} < 115"), (not 105 <= np.median(y) <= 145, f"jasność {np.median(y):.0f} poza 105-145"), (np.percentile(y,10) < 55, f"najciemniejsze ujęcia {np.percentile(y,10):.0f} < 55")] if w]
print("BLOKADA B-63: " + "; ".join(zle) if zle else "B-63 OK"); sys.exit(bool(zle))
