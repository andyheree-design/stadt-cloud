import sys,glob,json,subprocess,re,os
import numpy as np
from PIL import Image,ImageDraw
f,sub,out,kol=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]);W,H=72,128
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-threads","1","-i",f,"-an","-vf",f"fps=10,scale={W}:{H},format=rgb24","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,H,W,3)
x=a.astype(np.float32);d=np.abs(x[1:]-x[:-1]).mean((1,2,3))
c=[i for i in range(len(d)) if d[i]>22 and d[i]>2.2*np.median(d[max(0,i-6):i+7])];c=[q for k,q in enumerate(c) if k==0 or q-c[k-1]>2]
g=[0]+[q+1 for q in c]+[len(a)]
w=[]
for e in json.load(open(glob.glob(sub)[0],encoding="utf-8"))["events"]:
    for s in e.get("segs",[]):
        t=(e["tStartMs"]+s.get("tOffsetMs",0))/1000
        if s["utf8"].strip():w.append((t,s["utf8"].strip()))
print("###",os.path.basename(f),"ujęć",len(g)-1)
for n,(p,q) in enumerate(zip(g,g[1:])):
    print(f"{n+1:2} {p/10:5.1f}-{q/10:4.1f} r{d[p:max(p+1,q-1)].mean():4.0f} | "+" ".join(y for t,y in w if p/10<=t<q/10))
b=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-threads","1","-i",f,"-vn","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16).astype(np.float32)/32768
r=np.sqrt((b[:len(b)//1600*1600].reshape(-1,1600)**2).mean(1)+1e-9);db=20*np.log10(r)
print(f"dźwięk: mediana {np.median(db):.0f} dB, 10% najcichsze {np.percentile(db,10):.0f}, 90% {np.percentile(db,90):.0f}, udział ciszy < -40 dB {100*(db<-40).mean():.0f}%")
tw,th=90,160;N=len(g)-1;im=Image.new("RGB",(tw*kol,th*((N+kol-1)//kol)));dr=ImageDraw.Draw(im)
for n,(p,q) in enumerate(zip(g,g[1:])):
    X,Y=(n%kol)*tw,(n//kol)*th;im.paste(Image.fromarray(a[(p+q)//2]).resize((tw,th)),(X,Y));dr.text((X+2,Y+2),str(n+1),fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0))
im.save(out,quality=80)
