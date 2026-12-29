import subprocess,sys,re,statistics as S,os
import numpy as np
f=sys.argv[1];W,H=72,128
r=subprocess.run(["ffmpeg","-v","error","-threads","1","-i",f,"-an","-vf",f"fps=10,scale={W}:{H},format=rgb24","-f","rawvideo","-"],capture_output=True).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.float32);d=np.abs(a[1:]-a[:-1]).mean((1,2,3));n=len(a)
h=np.stack([np.histogram(x.mean(2),32,(0,255))[0] for x in a]).astype(float);hd=np.abs(h[1:]-h[:-1]).sum(1)/(W*H)
cut=[i for i in range(len(d)) if d[i]>22 and d[i]>2.2*np.median(d[max(0,i-6):i+7])]
cut=[c for k,c in enumerate(cut) if k==0 or c-cut[k-1]>2]
L=np.diff([0]+[c+1 for c in cut]+[n])/10;ruch=np.delete(d,cut) if cut else d
mx,mn=a.max(3),a.min(3);sat=((mx-mn)/np.maximum(mx,1)).mean()
print(f"{os.path.basename(f)[:13]:14} dł {n/10:5.1f}s  ujęć {len(L):3}  mediana ujęcia {S.median(L):.1f}s  najdłuższe {max(L):.1f}s  cięcia w 3 s {sum(c<30 for c in cut)}  ruch {np.median(ruch):4.1f}  ruch w 3 s {d[:30].mean():4.1f}  stoi {100*(ruch<1).mean():3.0f}%  jasność {a.mean():.0f} nasycenie {sat:.2f}")
