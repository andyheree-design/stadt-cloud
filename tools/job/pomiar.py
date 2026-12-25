import sys,json,re,subprocess,numpy as np,cv2,librosa
W,url,out=sys.argv[1:]; vid=re.search(r'(\d{8,})',url).group(1); v=W+'/video.mp4'
c=cv2.VideoCapture(v); fps=c.get(5); D=[]; S=[]; p=None; i=0
while True:
    ok,f=c.read()
    if not ok: break
    s=cv2.resize(f,(90,160)); h=cv2.calcHist([s],[0,1,2],None,[8]*3,[0,256]*3); h=cv2.normalize(h,h).flatten(); g=s.astype(np.float32)
    if p: D.append((cv2.compareHist(p[0],h,cv2.HISTCMP_BHATTACHARYYA),np.abs(p[1]-g).mean()))
    p=(h,g); i+=1
    if i%10==0: S.append((cv2.cvtColor(s,cv2.COLOR_BGR2GRAY).mean(),cv2.cvtColor(s,cv2.COLOR_BGR2HSV)[...,1].mean()))
D=np.array(D); dur=i/fps; cuts=[]
for k,(a,b) in enumerate(D):
    m=np.median(D[max(0,k-8):k+9,1])
    if ((a>.32 and b>18 and b>3*m+4) or (b>45 and b>3*m)) and (not cuts or (k+1)/fps-cuts[-1]>.2): cuts.append((k+1)/fps)
L=np.diff([0]+cuts+[dur]); sr=22050
y,_=librosa.load(W+'/a.wav',sr=sr); vo,_=librosa.load(W+'/htdemucs/a/vocals.wav',sr=sr); mu,_=librosa.load(W+'/htdemucs/a/no_vocals.wav',sr=sr)
n=int(.05*sr); r=lambda x:20*np.log10(np.sqrt(np.mean(x[:len(x)//n*n].reshape(-1,n)**2,1))+1e-7)
V,M=r(vo),r(mu); k=min(len(V),len(M)); V,M=V[:k],M[:k]; talk=V>np.percentile(V,95)-18
tempo,beats=librosa.beat.beat_track(y=mu,sr=sr,units='time'); on=librosa.onset.onset_detect(y=mu,sr=sr,units='time',delta=.2)
near=lambda A,B,t:round(100*np.mean([np.abs(np.asarray(B)-a).min()<t for a in A])) if len(A) and len(B) else None
per=float(np.median(np.diff(beats))) if len(beats)>2 else 0
from faster_whisper import WhisperModel
seg,info=WhisperModel('medium',device='cpu',compute_type='int8').transcribe(librosa.resample(vo,orig_sr=sr,target_sr=16000).astype(np.float32),word_timestamps=True)
w=[(x.word.strip(),round(x.start,2),round(x.end,2)) for s in seg for x in s.words]; gaps=np.array([b[1]-a[2] for a,b in zip(w,w[1:])]) if len(w)>1 else np.array([0])
sp=sum(b-a for _,a,b in w)+gaps[(gaps>0)&(gaps<.3)].sum()
l=subprocess.run(['ffmpeg','-hide_banner','-i',v,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,errors='ignore').stderr[-900:]
q=lambda e:(re.findall(e,l) or ['?'])[-1]; f0,_,_=librosa.pyin(vo,fmin=70,fmax=600,sr=sr,hop_length=1024)
R=dict(id=vid,dur=round(dur,1),fps=round(fps,1),ciecia=len(cuts),mediana_ujecia=round(float(np.median(L)),2),max_ujecie=round(float(L.max()),2),Y=round(float(np.mean([a for a,_ in S]))),SAT=round(float(np.mean([b for _,b in S]))),LUFS=q(r'I:\s+(-?[\d.]+) LUFS'),LRA=q(r'LRA:\s+([\d.]+)'),TP=q(r'Peak:\s+(-?[\d.]+)'),
 glos_minus_muzyka_dB=round(float(np.median(V[talk])-np.median(M[talk])),1),muzyka_bez_glosu_minus_pod_glosem_dB=round(float(np.median(M[~talk])-np.median(M[talk])),1) if (~talk).sum()>5 else None,bpm=round(float(np.atleast_1d(tempo)[0])),
 ciecia_na_beacie_60ms=near(cuts,beats,.06),losowo=round(100*min(1,.12/per)) if per else None,ciecia_z_sfx_80ms=near(cuts,on,.08),onsety_na_10s=round(len(on)/dur*10,1),slow=len(w),wpm_mowy=round(len(w)/sp*60) if sp else None,wpm_calosc=round(len(w)/dur*60),pauza_mediana=round(float(np.median(gaps[gaps>.12])),2) if (gaps>.12).any() else 0,F0=round(float(np.nanmedian(f0))),jezyk=info.language)
print(json.dumps(R,ensure_ascii=False)); json.dump(dict(R,cuts=[round(x,2) for x in cuts],slowa=w,muzyka_3s=[round(float(x),1) for x in [np.median(M[a:a+60]) for a in range(0,k,60)]],glos_3s=[round(float(x),1) for x in [np.percentile(V[a:a+60],80) for a in range(0,k,60)]]),open(f'{out}/{vid}.json','w'),ensure_ascii=False)
