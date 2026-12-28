"""Whisper na każdym nagraniu banku (w GHA, nie na laptopie): python pruef_stimme.py z|n CZĘŚĆ ILE → wypisuje tylko podejrzane"""
import json,sys,pathlib,subprocess,numpy as np,re,difflib,unicodedata;sys.stdout.reconfigure(encoding="utf-8")
from faster_whisper import WhisperModel
S=pathlib.Path(__file__).parent/"seite/stimme";I=json.loads((S/"index.json").read_text(encoding="utf-8"));T,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
rd=lambda p:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
Z={"sechs":"6","sieben":"7","sechzig":"60","achtzig":"80","zwanzig":"20","neunzehn":"19","drei":"3","neun":"9","dreißig":"30"}
n=lambda t:"".join(Z.get(w,w) for w in re.sub(r"[^\w ]"," ",t.lower()).split())
M=WhisperModel("small",compute_type="int8",cpu_threads=4);L=list(I[T].items())[a::b];G=1 if T=="z" else 4;schlecht=0
for i in range(0,len(L),G):
    g=L[i:i+G];y=np.concatenate([q for _,v in g for q in (rd(S/v[0]),np.zeros(6400,np.float32))]);ist=" ".join(s.text for s in M.transcribe(y,language="de",beam_size=1,condition_on_previous_text=False)[0]);soll=" ".join(k for k,_ in g);r=difflib.SequenceMatcher(None,n(soll),n(ist)).ratio()
    if r<(.86 if T=="z" else .72): schlecht+=1;print(f"{r:.2f}",soll,"|",ist,flush=True)
print("FERTIG",T,a,len(L),"podejrzane",schlecht)
