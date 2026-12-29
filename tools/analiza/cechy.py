import json,glob,os,re,math,datetime as D
from collections import defaultdict
def rang(v):
    s=sorted(range(len(v)),key=lambda i:v[i]);r=[0]*len(v);i=0
    while i<len(v):
        j=i
        while j+1<len(v) and v[s[j+1]]==v[s[i]]:j+=1
        for k in range(i,j+1):r[s[k]]=(i+j)/2
        i=j+1
    return r
def kor(a,b):
    a,b=rang(a),rang(b);ma,mb=sum(a)/len(a),sum(b)/len(b)
    n=sum((x-ma)*(y-mb) for x,y in zip(a,b));d=math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b));return n/d if d else 0
TH=dict(schule=r"\bschul|lehrer|\bnoten?\b|hausaufg|klasse",handy=r"handy|zock|akku|wlan|robux|robox|konsole|playstation",geld=r"euro|geld|reich|million|münz",eltern=r"\bmama|\bpapa|eltern|bruder|schwester",polizei=r"polizei|gefängnis|sirene|verhaft")
D0=D.date(2026,12,29);alle=[]
for k in("ProfSkelly","ItsAndi","Drehmoment","VerrueckteWelt"):
    g=[]
    for l in open(k+".txt",encoding="utf-8"):
        v,li,c,d,u,i,t=l.rstrip("\n").split("|",6);f=glob.glob(glob.escape(f"{k}/{i}")+"*.json3")
        if not f or v=="NA":continue
        w=[]
        for e in json.load(open(f[0],encoding="utf-8"))["events"]:
            for s in e.get("segs",[]):
                x=s["utf8"].strip()
                if x and not x.startswith("["):w+= [((e["tStartMs"]+s.get("tOffsetMs",0))/1000,y) for y in x.split()]
        if len(w)<30:continue
        txt=" ".join(y for _,y in w);low=txt.lower();d=int(d);alter=(D0-D.date(int(u[:4]),int(u[4:6]),int(u[6:]))).days
        ich=[a for a,y in w if re.sub(r"\W","",y.lower()) in("ich","mein","meine","mir","mich","meinen","meiner")]
        satz1=re.split(r"(?<=[.!?])\s",txt)[0]
        m=dict(alter_dni=alter,dlugosc_s=d,slowa=len(w),slowa_na_s=len(w)/d,start_mowy_s=w[0][0],slowa_1_zdania=len(satz1.split()),slow_na_zdanie=len(w)/max(1,len(re.findall(r"[.!?]",txt))),pierwsze_ja_s=ich[0] if ich else 99,ja_na_100=100*len(ich)/len(w),ja_w_15s=sum(a<15 for a in ich),aber_dann=100*len(re.findall(r"\baber\b|\bdann\b|plötzlich|bis eines",low))/len(w),pytania=txt.count("?"),liczby=len(re.findall(r"\d+",txt)))
        for n,p in TH.items():m["temat_"+n]=100*len(re.findall(p,low))/len(w)
        g.append(dict(k=k,v=int(v),i=i,t=t,txt=txt,m=m))
    r=rang([x["v"] for x in g])
    for x,y in zip(g,r):x["r"]=y/(len(g)-1)
    alle+=g
json.dump(alle,open("alle.json","w",encoding="utf-8"),ensure_ascii=False)
print("filmów",len(alle));print("cecha | korelacja z miejscem w kanale: razem | osobno PS IA DM VW | mediana górna 1/3 vs dolna 1/3")
import statistics as S,random
out=[]
for f in alle[0]["m"]:
    # rangi cechy liczone WEWNĄTRZ kanału, żeby nie mierzyć różnic między kanałami
    fr=[];rr=[];e=[]
    for k in("ProfSkelly","ItsAndi","Drehmoment","VerrueckteWelt"):
        g=[x for x in alle if x["k"]==k];q=rang([x["m"][f] for x in g]);fr+=[z/(len(g)-1) for z in q];rr+=[x["r"] for x in g];e.append(kor([x["m"][f] for x in g],[x["v"] for x in g]))
    hi=S.median(x["m"][f] for x in alle if x["r"]>.667);lo=S.median(x["m"][f] for x in alle if x["r"]<.333)
    out.append((abs(kor(fr,rr)),f"{f:16} {kor(fr,rr):+.2f} | "+" ".join(f"{z:+.2f}" for z in e)+f" | {hi:.2f} vs {lo:.2f}"))
for _,l in sorted(out,reverse=True):print(l)
print("próg przypadku (95 %, n=%d): ok. ±%.2f; przy %d cechach 1 przekroczy go przypadkiem"%(len(alle),1.96/math.sqrt(len(alle)-1),len(out)))
