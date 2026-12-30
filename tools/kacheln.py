#!/usr/bin/env python3
"""Szuka klatek z powielonym obrazem (błąd zrzutu z karty, E15 30.12): obraz zgodny sam ze sobą po przesunięciu o 1/5, 1/4, 1/3 lub 1/2 wysokości.
python -X utf8 tools/kacheln.py film.mp4 → lista klatek; kod 3, gdy są (1 = błąd narzędzia)."""
import subprocess,sys
import numpy as np
W,H=54,240
def suche(p):
    q=subprocess.Popen(["ffmpeg","-v","error","-threads","4","-i",p,"-vf",f"scale={W}:{H}:flags=area,format=gray","-f","rawvideo","-"],stdout=subprocess.PIPE); Z=[];i=0
    while len(b:=q.stdout.read(W*H))==W*H:
        a=np.frombuffer(b,np.uint8).reshape(H,W).astype(np.float32); s=a.std()+1e-3
        d=min(np.abs(a[k:]-a[:-k]).mean()/s for k in (48,60,80,120)); Z.append(d); i+=1
    return np.array(Z)
if __name__=="__main__":
    Z=suche(sys.argv[1])
    if not len(Z): print("brak klatek: pliku nie ma albo jest uszkodzony"); sys.exit(1)
    F=[int(i) for i in np.where(Z<0.3)[0]]; o=np.sort(Z)
    print("klatek",len(Z),"powielonych",len(F),F,"najniższe",[round(float(x),2) for x in o[:len(F)+4]]); sys.exit(3 if F else 0)
