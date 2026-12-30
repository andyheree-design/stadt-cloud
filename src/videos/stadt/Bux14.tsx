import React from "react";
import { AbsoluteFill } from "remotion";
import { KROK, Tier14 } from "./Tiere14";

type P = [number,number,number];
const bound=(v:number)=>Math.max(0,Math.min(1,v));
export const ease=(v:number)=>{const a=bound(v);return a*a*(3-2*a)};
export const beat=(t:number,a:number,b:number,r=.12)=>ease((t-a)/r)-ease((t-b)/r);
export const jump=(t:number,start:number,duration:number,h:number)=>{
  const u=bound((t-start)/duration);
  return 4*h*u*(1-u);
};
export const spring=(x:number)=>x<=0?0:1-Math.exp(-11*x)*(Math.cos(x*16)+.45*Math.sin(x*16));
const Bean:React.FC<{p:P;size:P;c:string;r?:P}>=({p,size,c,r=[0,0,0]})=>
 <mesh castShadow position={p} scale={size} rotation={r}><sphereGeometry args={[1,14,10]}/><meshStandardMaterial color={c} roughness={.71}/></mesh>;
const pair=[-1,1];
// Kurze Bodenkontakte, vorlaufender Kopf, Ohren folgen der Flugbahn.
/** Hase und Igel aus Blender; v = echte Geschwindigkeit (m/s), daraus der Schritt */
export const Racer:React.FC<{t:number;hare?:boolean;p:P;yaw?:number;size?:number;rest?:boolean;v?:number;jubel?:number}>=({t,hare=false,p,yaw=0,size=1,rest=false,v=2.6,jubel=0})=>{
 const art=hare?"hase":"igel";
 return <Tier14 art={art} t={t} p={p} yaw={yaw} s={size} lauf={rest?0:1} strecke={rest?0:v*Math.max(0,t)/(KROK[art]*size)} jubel={jubel}/>;
};
export const Dust:React.FC<{t:number;p:P;color?:string}>=({t,p,color="#ffe6aa"})=>
  t<0||t>.49?null:<group position={p}>{Array.from({length:9},(_,i)=>{
    const a=2.4*i,u=bound(t/.49),s=(.074+.025*(i%3))*Math.sin(Math.PI*u);
    return <Bean key={i} p={[Math.sin(a)*u,.044+u*(.24+i%3*.14),.5*u*Math.cos(a)]} size={[s,s*.73,s]} c={color}/>;
  })}</group>;
export const Track:React.FC<{t:number}>=({t})=><>
  {Array.from({length:16},(_,i)=><mesh key={i} position={[(i%8-3.5)*.49,.014,1.08+Math.floor(i/8)*.22]} receiveShadow>
   <boxGeometry args={[.49,.008,.22]}/><meshStandardMaterial color={(i+Math.floor(i/8))%2?"#fff4d6":"#18182a"}/></mesh>)}
  <Racer t={t+.07} p={[.78,.01,-3.9+5.52*t]} size={1.3} v={5.52}/>
  <Racer t={t} hare p={[-.83,.01,-4.55+5.37*t]} size={1.04} v={5.37}/>
  <Dust t={t-.92} p={[.78,0,1.13]}/><Dust t={t-1.08} p={[-.83,0,1.13]}/>
</>;
export const Winners:React.FC<{t:number}>=({t})=><>
  <Racer t={t} hare p={[-.93,jump(t,.14,.42,.26),1.3]} yaw={.43} size={1.05} rest jubel={ease(t/.2)}/>
  <Racer t={t} p={[.93,jump(t,.01,.33,.2),1.48]} yaw={-.43} size={1.35} rest jubel={ease(t/.2)}/>
</>;
// Kurze Motivwechsel über einem Schnitt, Bild und Untertitel bleiben getrennt.
const gates: Record<string,[string,string,number]>={
 live:["#a9cbe3","#7fb0d2",1],tropical:["#ffcc42","#f68a0c",-1],
 meer:["#43daee","#097ac7",1],altstadt:["#f4c236","#1a2942",-1],
 alles:["#fc3548","#ffd32f",1],camper:["#bd2033","#fff0d4",-1],
 fall:["#111628","#f6f5ea",1]};
export const Cut14:React.FC<{delta:number;id:string}>=({delta,id})=>{
 const g=gates[id]; if(!g||Math.abs(delta)>10)return null;
 const x=delta*.19*g[2];
 return <AbsoluteFill style={{overflow:"hidden",pointerEvents:"none"}}>
   <div style={{position:"absolute",left:(x*100-30)+"%",width:"160%",top:"-18%",height:"136%",
       background:"linear-gradient(90deg,"+g[0]+" 0% 19%,"+g[1]+" 19% 23%,"+g[0]+" 23% 68%,"+g[1]+" 68% 69%,"+g[0]+" 69%)",borderInline:"38px solid "+g[1],transform:"rotate(-13deg)",boxSizing:"border-box"}}>
     {id==="altstadt"&&<div style={{position:"absolute",left:"25%",width:"50%",top:"41%",textAlign:"center",font:"900 114px Arial",color:g[1],paddingBlock:18,border:"14px solid",borderRadius:32}}>Buxtehude</div>}
     {id==="camper"&&<div style={{height:"100%",background:"repeating-linear-gradient(90deg,transparent 0px 115px,#ffd889 116px 122px),repeating-linear-gradient(0deg,transparent 0px 115px,#ffdb8d 117px 123px)"}}/>}
     {id==="live"&&Array.from({length:20},(_,i)=><div key={i} style={{position:"absolute",background:"#d3e6f2",width:280+i%4*70,height:280+i%4*70,borderRadius:"50%",top:i*5+"%",left:i%2?"-8%":"84%"}}/>)}
   </div>
 </AbsoluteFill>;
};
export const BuxBadge:React.FC<{id:string;t:number;u:number}>=({id,t,u})=>{
 const plate=id==="altstadt", third=id==="ziel"||id==="dritter",cta=id==="drei";
 if(!plate&&!third&&!cta)return null;
 const k=plate?spring(t+.05)*(1-ease((u-.75)/.25)):third?(id==="ziel"?spring(t+.045):1-ease((u-.75)/.25)):spring(t+.035);
 return <div style={{position:"absolute",left:0,right:0,display:"flex",justifyContent:"center",top:plate?235:third?264:305,
   transform:"translateY("+((1-k)*-80)+"px) scale("+Math.max(.001,k)+") rotate("+(-3+2*Math.sin(t*5))+"deg)"}}>
  {plate?<div style={{padding:"12px 40px 10px",borderRadius:18,background:"#ffd237",color:"#141523",font:"900 75px Arial",border:"9px solid #141523",boxShadow:"0 0 0 6px #ffe361,0 13px 15px #1c182556",textAlign:"center"}}>
  Buxtehude<div style={{font:"bold 31px Arial"}}>{"Hase & Igel • Altstadt"}</div></div>:
  <div style={{font:"900 80px Arial",background:third?"#f7ac46":"#ffd832",color:"#191c2f",padding:"8px 35px",border:"8px solid #161824",borderRadius:25,boxShadow:"0 12px 0 #181d36"}}>{third?(id==="ziel"?"3. PLATZ":"3. VON 3"):"+"+Math.min(3,1+Math.floor(t/.32))+" EINWOHNER"}</div>}
 </div>;
};
