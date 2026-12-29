// E14 „Wir leben auf Montes Kappe” — 60 fps, dźwięk dołączany lokalnie.
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { createPortal, useFrame, useThree } from "@react-three/fiber";
import { fontsReady } from "./fonts";
import { CAST, R6, R6Look, R6Pose } from "./R6";
import { figurDa, ladeModelle } from "./Modell12";
import { Fx } from "./Fx";
import { CaptionVorbild, gruppen } from "./Caption";
import { Umgebung } from "./Pbr11";
import { FX14, Held14, heldInfo, ladeHeld, Licht14, Lippen14, lippenBei } from "./Held14";
import { AUSSEN14, Himmel14, ladeGlb, ladeOrt, Glb14, Ort14, Ort14Name, Sonne14 } from "./Ort14";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
import TL from "../../../public/stadt/e14film/timeline.json";

type V3 = [number, number, number]; type K14 = { p: V3; l: V3; fov: number };
export const STADT_E14_FRAMES = TL.frames;
const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), weich = (x: number) => { const k = klemm(x); return k * k * (3 - 2 * k); }, aus3 = (x: number) => 1 - (1 - klemm(x)) ** 3, mix = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const fahrt = (a: K14, b: K14, k: number): K14 => ({ p: mix(a.p, b.p, k), l: mix(a.l, b.l, k), fov: a.fov + (b.fov - a.fov) * k });

/** miasto na czapce: domki z Blendera na daszku i na denku; przód zostaje wolny, bo tam jest znak */
const HAEUSER = ["baecker", "barber", "blumen", "nagel", "spaeti", "wohn1"].map((n) => `stadt/w12/haus_${n}.glb`);
export const KappenStadt: React.FC<{ dateien: string[] }> = ({ dateien }) => { const I = heldInfo(), D = I.denko as number, n = dateien.length;
  return <>{(I.schirm as V3[]).filter((q) => Math.abs(q[0]) > 0.05).map((q, i) => <Glb14 key={"s" + i} url={dateien[i % n]} p={[q[0] * 0.92, q[1] - D - 0.003, q[2] - 0.035]} r={[0, q[0] * 1.6, 0]} s={0.0092 + 0.0012 * (i % 3)} />)}
    {[...Array(11)].map((_, i) => { const a = 0.95 + (i / 10) * (2 * Math.PI - 1.9), R = 0.215; return <Glb14 key={"k" + i} url={dateien[(i * 3 + 1) % n]} p={[R * Math.sin(a), -0.078, -0.02 + R * Math.cos(a)]} r={[0, a, 0]} s={0.0125 + 0.0015 * ((i * 7) % 3)} />; })}
    {[...Array(5)].map((_, i) => { const a = (i / 5) * Math.PI * 2 + 0.3, R = 0.09; return <Glb14 key={"o" + i} url={dateien[(i * 2) % n]} p={[R * Math.sin(a), -0.016, -0.02 + R * Math.cos(a)]} r={[0, a, 0]} s={0.0125 + 0.002 * (i % 2)} />; })}</>; };

/** Monte „na żywo”: osobna scena renderowana do tekstury ekranu (liniowo; sRGB robi dopiero Fx) */
const Schirm14: React.FC<{ p: V3; b: number; h: number; children: React.ReactNode }> = ({ p, b, h, children }) => {
  const { sz, cam, rt } = useMemo(() => { const sz = new THREE.Scene(); sz.background = new THREE.Color("#3a2a86"); const cam = new THREE.PerspectiveCamera(33, b / h, 0.1, 30); cam.position.set(0, 1.22, 2.85); cam.lookAt(0, 1.17, 0); const rt = new THREE.WebGLRenderTarget(720, Math.round((720 * h) / b), { type: THREE.HalfFloatType, samples: 4 }); return { sz, cam, rt }; }, [b, h]);
  useFrame(({ gl }) => { const alt = gl.getRenderTarget(); gl.setRenderTarget(rt); gl.clear(); gl.render(sz, cam); gl.setRenderTarget(alt); }, -1); useEffect(() => () => rt.dispose(), [rt]);
  return <>{createPortal(<><Umgebung k={0.12} /><Licht14 />{children}</>, sz)}<mesh position={p}><planeGeometry args={[b, h]} /><meshBasicMaterial map={rt.texture} toneMapped={false} /></mesh></>; };
// Ten sam pokój do streamów w zbliżeniu i na ekranie LIVE.
const Studio: React.FC = () => <Ort14 n="buehne14"/>;

/** główna postać serii to zawsze Ben (B-102), także gdy wzór ma własnego chłopaka */
const BEN = () => { if (!CAST.ben?.eigen || !figurDa()) throw new Error("B-102: nowy Ben niewczytany (ladeModelle)"); return CAST.ben; };
type Junge = { p: V3; rotY?: number; s?: number; pose: R6Pose; face?: R6Look["face"] };
type Szene = { ort: Ort14Name; k: (t: number, u: number) => K14; junge?: (t: number, u: number) => Junge; bewege?: (t: number, u: number) => Record<string, { p?: V3; r?: V3 }>; weg?: string[]; R?: number; c?: V3; extra?: (t: number, K: Record<string, Lippen14>, f: number) => React.ReactNode };
const zeile = (key: string) => { const l = TL.lines.find((x) => x.key === key); if (!l) throw new Error("brak kwestii " + key); return l; };
const spricht = (f: number) => TL.lines.some((l) => l.art === "lektor" && l.words.some((w) => f >= w.s && f < w.e)), mundLektor = (f: number) => (spricht(f) ? Math.round(1.5 + 1.5 * Math.sin(f * 0.75)) : undefined);
const MONTE_BLICK: [number, [number, number]][] = [[0, [0, 0.03]], [1.15, [-0.34, 0]], [1.5, [0, 0.02]], [3.1, [0.3, 0.04]], [3.4, [0, 0.02]]];
const monteLive = (K: Record<string, Lippen14>, f: number) => { const t = (f - zeile("frueher").s) / 60; return <Held14 pose={[[0, "ruhe"], [0.12, "zeig"], [1.3, "offen"]]} mimik={[[0, "neutral"], [0.3, "wach"], [1.4, "neutral"], [3.3, "grins"]]} blick={MONTE_BLICK} mund={lippenBei(K.frueher, t)} t={t} />; };
/** hook: 0,45 s brzeg daszka z domkami i oko pod nim, potem 0,5 s odjazdu z mocnym hamowaniem do całej figurki */
const HOOK = (t: number): K14 => { const u = aus3((t - 0.45) / 0.5), d = Math.exp(Math.log(0.66) + (Math.log(4.15) - Math.log(0.66)) * u) * (1 - 0.03 * Math.max(0, t - 0.95)), l: V3 = [0.09 * (1 - u), 1.525 + (1.02 - 1.525) * u, 0.4 * (1 - u)]; return { l, p: [l[0] + 0.05 * (1 - u), l[1] - 0.02 * (1 - u) + 0.06 * u, l[2] + d], fov: 30 }; };
const SCHIRM: V3 = [0.445, 2.95, -2.165];
const push = (p: V3, l: V3, fov: number, dist=.08, dx=0): Szene["k"] =>
  (_,u) => ({p: mix(p,[p[0]+dx,p[1]+(l[1]-p[1])*dist,p[2]+(l[2]-p[2])*dist],u),l,fov});
const voice = (id: string, clip=id, opts: Partial<React.ComponentProps<typeof Held14>>={}): Szene["extra"] =>
  (_,K,f) => {
    const t=(f-zeile(id).s)/60;
    return <Held14 t={t} mund={lippenBei(K[clip],t)} blick={MONTE_BLICK} {...opts}/>;
  };
const shop = voice("braucht","braucht_man",{pose:[[0,"ruhe"],[.2,"breit"],[1.6,"zeig"],[2.6,"offen"],[3.85,"hoch"],[4.45,"ruhe"]],
  mimik:[[0,"wach"],[1.5,"skepsis"],[2.1,"grins"],[3.4,"wach"],[3.88,"lacht"],[4.6,"skepsis"],[5.24,"grins"]],
  blick:[[0,[0,.02]],[.5,[.35,.08]],[.95,[-.35,.08]],[1.45,[0,.02]],[2.65,[.28,.13]],[3.68,[0,.02]]]});
const canShop = (x:number,d:number):Szene => ({ort:"dosen14",c:[x,4,-4],R:14,
  k:push([x-d,2.2,11.3],[x,6.6,-5],60,.13,d*1.35)});
const gates = (t:number) => Object.fromEntries([0,1,2,3].flatMap(i=>{
  const u=t-.09*i;
  return [["tor"+i,{p:[0,2.25*weich((u-.14)/.74),0] as V3}],
    ["auto"+i,{p:[0,0,-2.2+(i<2?2.36:1.75)*weich((u-.86)/1.9)] as V3}]] as const;
}));
const garage = (at:number,k:Szene["k"],show=false):Szene => ({
  ort:"garage14",k,bewege:t=>gates(t+at),
  extra:show?voice("auto","auto",{pose:[[0,"ruhe"],[.88,"hoch"],[2.21,"offen"],[3.92,"breit"]],mimik:[[0,"wach"],[1.38,"lacht"],[3.82,"schock"]]}):undefined
});
const pool = voice("meer","meerblick",{pose:[[0,"offen"],[1.45,"entspannt"],[2.42,"gefaltet"]],sitz:1,mimik:[[0,"wach"],[1.4,"grins"],[2.35,"skepsis"]]});
const toast = (t:number):ReturnType<NonNullable<Szene["bewege"]>> => {
  const x=Math.max(0,t-2.34), down=weich((t-1.42)/.24)*(1-weich(x/.08));
  const crumbs=Array.from({length:21},(_,i)=>{
    const a=2.4*i,v=2+(i%6)*.57;
    return ["kr"+String(i).padStart(2,"0"),{p:[Math.cos(a)*x,v*x-5*x*x,Math.sin(a)*x] as V3,r:[i*x,8*x,0] as V3}] as const;
  });
  return {hebel:{p:[0,-.06*down,0]}, ...Object.fromEntries(crumbs),
    toast:{p:[-.38*x,.23*(1-weich((t-.3)/.55))-.07*down+4.8*x-5*x*x,.3*x],r:[x,0,6*x]},
    toast2:{p:[.55*x,-.06*down+4*x-5*x*x,-.32*x],r:[-x,x,-5*x]}};
};
const Smoke:React.FC<{t:number}>=({t})=><>{Array.from({length:18},(_,i)=>{
  const age=(t-i*.075)%1.24;
  if(age<0)return null;
  return <mesh key={i} position={[.31-.16*age+.055*Math.sin(i*9+age*6),.83+age*.98,.78+.07*Math.cos(i)]} scale={.035+.13*age}>
    <sphereGeometry args={[1,10,8]}/><meshBasicMaterial transparent depthWrite={false} color="#9695a0" opacity={.21*(1-age/1.24)}/></mesh>;
})}</>;
const cooking = voice("toast","toaster",{pose:"tisch",mimik:[[0,"neutral"],[1.4,"grins"],[2.52,"schock"]],blick:[[0,[.13,.03]],[.95,[.18,-.14]],[2.32,[.18,-.14]],[2.81,[0,.28]],[3.4,[0,-.14]]]});
const burnt = voice("nase","brennt_nase",{pose:"tisch",mimik:[[0,"schock"],[.8,"skepsis"],[1.45,"zu"],[2,"boese"]],blick:[.05,.05]});
const camper = voice("camper","camper",{pose:"gefaltet",sitz:1,mimik:[[0,"muede"],[1.23,"neutral"],[2.23,"muede"],[3,"zu"]]});
const reveal:Szene["extra"] = (_,K,f)=>{
  const t=(f-zeile("ab").s)/60;
  return <Held14 t={t} sitz={1} pose={[[-3,"entspannt"],[-.3,"gefaltet"],[.25,"kappe"],[.82,"kappe_hoch"],[1.46,"kappe_ab"]]}
    kappe={t>=.66?"hand":true} aufKappe={<group position={[0,-2*Math.max(0,t-1.28)**2,0]} rotation={[0,0,-Math.max(0,t-1.2)*2]}><KappenStadt dateien={HAEUSER}/></group>}
    mimik={[[-3,"grins"],[-1.28,"muede"],[.53,"zu"],[1.05,"wach"]]} blick={[[-3,[.11,0]],[.33,[0,.18]],[1.28,[-.31,.1]]]}/>;
};
const rubble = (t:number) => Object.fromEntries(Array.from({length:99},(_,i)=>{
  const x=t-i%7*.06;
  return ["t"+String(i).padStart(2,"0"),{p:[Math.sin(i*5)*x*1.9,6-4*x*x,2.2*x] as V3,r:[x*2,i%4*x,-x*1.3] as V3}];
}));
const finale=voice("ende","oh_nein",{pose:[[0,"gefaltet"],[.5,"offen"],[1.96,"breit"],[2.83,"hoch"]],mimik:[[0,"skepsis"],[.6,"schock"],[1.7,"zu"],[2.07,"schock"]],kappe:false,blick:[[0,[-.28,-.22]],[1,[.19,-.18]],[2,[0,.04]]]});
const SZENEN: Record<string, Szene> = {
  wiese: { ort: "wiese14", R: 13, c: [0, 2, -3], k: (_, u) => fahrt({ p: [0, 1.4, 5.0], l: [0, 2.35, -4], fov: 50 }, { p: [0, 1.4, 4.85], l: [0, 2.35, -4], fov: 50 }, u), junge: (t) => ({ p: [0, 0, 0.9], s: 1.45, pose: { seit: 1.25 + 0.3 * Math.sin(t * 2 * Math.PI * 2 + 1.2), kopf: [0, 0.1 * Math.sin(t * 5)] } }) },
  kappe: { ort: "buehne14", k: (t) => HOOK(t), extra: (t, K, f) => <Held14 pose={[[0, "ruhe"], [0.93, "zeig"]]} mimik={[[0, "neutral"], [0.9, "skepsis"], [1.95, "grins"]]} blinzel={[0.13, 1.4, 2.1]} blick={[[0, [0, 0.05]], [1.25, [-0.38, 0]], [1.55, [0, 0]]]} leben={klemm((t - 0.4) / 0.5)} t={t} mund={lippenBei(K.wer_redet, (f - zeile("wer").s) / 60)} aufKappe={<KappenStadt dateien={HAEUSER} />} /> },
  brief: { ort: "bart14", weg: ["schaum"], R: 9, c: [0, 2, -1], bewege: () => ({ brief: { p: [-1.6, 0.25, 2.3], r: [0, -0.12, 0] } }), k: (_, u) => fahrt({ p: [0.12, 1.45, 5.3], l: [0.1, 1.75, -2], fov: 45 }, { p: [0.12, 1.45, 5.05], l: [0.1, 1.75, -2], fov: 45 }, u), junge: (t) => ({ p: [-0.36, 0, 1.5], s: 1.5, rotY: 0.3, face: "sad", pose: { point: weich((t - 0.25) / 0.2), kopf: [0.05, 0.35] } }) },
  schaum: { ort: "bart14", R: 9, c: [0, 1, 0], bewege: (t) => ({ schaum: { p: [0, -1.3 + 1.45 * aus3(t / 0.75), 0.3 + 2.1 * aus3(t / 0.85)] } }), k: (_, u) => fahrt({ p: [1.5, 4.6, 6.6], l: [0, 1.0, -1.6], fov: 50 }, { p: [1.5, 4.4, 6.9], l: [0, 0.9, -1.2], fov: 50 }, u), junge: (t) => ({ p: [0.35, 0, 0.5 + 2.6 * t], s: 1.5, face: "shock", pose: { walk: 1, walkSpeed: 3, armsUp: 0.8 } }) },
  live: { ort: "live14", weg: ["bildschirm"], R: 10, c: [0, 2.5, -1], k: (_, u) => fahrt({ p: [-0.35, 1.7, 5.6], l: [0.3, 2.62, -2.2], fov: 48 }, { p: [-0.33, 1.72, 5.35], l: [0.32, 2.64, -2.2], fov: 48 }, u), junge: () => ({ p: [-0.78, 0, 1.5], s: 1.5, rotY: 1.0, pose: { kopf: [-0.25, 0.55] } }), extra: (_, K, f) => <Schirm14 p={SCHIRM} b={2.25} h={4}><Studio />{monteLive(K, f)}</Schirm14> },
  live_nah: { ort: "live14", weg: ["bildschirm"], R: 8, c: [0.4, 3, -2], k: (_, u) => fahrt({ p: [0.45, 2.75, 2.75], l: [0.45, 3.0, -2.2], fov: 42 }, { p: [0.45, 2.8, 2.45], l: [0.45, 3.02, -2.2], fov: 42 }, u), extra: (_, K, f) => <Schirm14 p={SCHIRM} b={2.25} h={4}><Studio />{monteLive(K, f)}</Schirm14> },
  warum: { ort: "live14", weg: ["bildschirm"], R: 8, c: [0, 2, 0], k: (_, u) => fahrt({ p: [0.1, 1.5, 4.9], l: [-0.1, 2.0, -2], fov: 42 }, { p: [0.08, 1.5, 4.75], l: [-0.1, 2.0, -2], fov: 42 }, u), junge: (t) => ({ p: [-0.42, 0, 1.7], s: 1.5, rotY: 0.55, pose: { seit: 0.5 + 0.35 * weich(t / 0.2), kopf: [-0.1, 0.2] } }), extra: (_, K, f) => <Schirm14 p={SCHIRM} b={2.25} h={4}><Studio />{monteLive(K, f)}</Schirm14> },
  laden: { ort: "laden14", R: 3, k: (_, u) => fahrt({ p: [0, 1.35, 5.0], l: [0, 1.36, 0], fov: 30 }, { p: [0, 1.36, 4.75], l: [0, 1.38, 0], fov: 30 }, u), bewege: (t) => ({ stufe1: { p: [0, -3 * (1 - aus3((t - 1.4) / 0.25)), 0] } }), weg: ["stufe2", "stufe3"], extra: (_, K, f) => { const t = (f - zeile("braucht").s) / 60; return <Held14 pose={[[0, "ruhe"], [0.2, "breit"], [1.6, "zeig"]]} mimik={[[0, "wach"], [1.5, "skepsis"], [2.1, "grins"]]} blick={[[0, [0, 0.02]], [0.5, [0.35, 0.08]], [0.95, [-0.35, 0.08]], [1.45, [0, 0.02]]]} mund={lippenBei(K.braucht_man, t)} t={t} />; } },
  mehr: {ort:"laden14",k:push([.23,1.56,5.75],[0,1.36,0],32,-.15,-.4),extra:shop,
    bewege:t=>({stufe2:{p:[0,-4*(1-aus3(t/.35)),0]},stufe3:{p:[0,-4*(1-aus3((t-1.42)/.26)),0]}})},
  noe:{ort:"laden14",k:push([0,1.33,2.52],[0,1.34,0],27,.09),extra:shop},
  plan:{ort:"buero14",k:push([.1,1.47,4.81],[0,1.19,0],32,.08,-.14),extra:t=><><ambientLight intensity={.32}/><Held14 pose="tisch" mimik="grins" t={t} blick={[[0,[0,.06]],[.78,[0,-.18]]]}/></>},
  modell:{ort:"buero14",k:push([.42,1.94,3.38],[0,.85,1.08],31,.16,-.48),bewege:t=>({modell:{r:[0,.48*t,0]}}),extra:t=><><ambientLight intensity={.32}/><Held14 pose="tisch" t={t+1.07} blick={[0,-.2]}/></>},
  tropical:canShop(11,2.7), raspberry:canShop(0,-1.7), blau:canShop(22,1.6),
  geil:{ort:"buehne14",k:push([.05,1.32,3.67],[0,1.29,0],32,.12),extra:voice("sorten","sorten",{pose:"offen",mimik:"lacht",blick:[0,.02]})},
  tore:garage(0,push([0,1.7,14],[0,2.6,0],41,.15),true),
  garage:garage(1.1,push([0,1.45,7.3],[0,1.85,0],40,.16,-.26),true),
  lack:garage(2.55,push([-2.7,.67,5.3],[-1.86,.8,-1],42,.12,1.12)),
  wow1:garage(3.93,push([2.41,.63,5.0],[1.86,.7,-1],42,.1,-.52)),
  wow2:garage(4.45,push([-.17,2.41,7.1],[-1.86,3.2,-1],40,.12,-1.28)),
  wow3:garage(5.41,push([0,1.35,4.24],[0,1.33,0],30,.23),true),
  meer:{ort:"daszek14",k:push([.22,1.45,5.45],[.08,1.32,0],32,.06,-.21),extra:pool},
  pool:{ort:"daszek14",R:14,k:push([6.5,7.5,9.5],[-1.6,.2,-3.6],44,-.13,-1),extra:pool,bewege:t=>({ring:{p:[.18*t,.035*Math.sin(t*5),0]},boot:{p:[-.75*t,0,0]}})},
  geht:{ort:"daszek14",k:push([.05,1.39,3.05],[0,1.28,0],31),extra:pool},
  leer:{ort:"strasse14",R:16,c:[0,2,-5],k:push([.5,1.25,6.2],[.05,3.3,-8],58,.14,-.38),junge:(t,u)=>({p:[0,0,-.7+1.8*u],s:1.55,pose:{walk:1,kopf:[0,.65*Math.sin(4*t)]},face:"sad"})},
  ben:{ort:"strasse14",k:push([0,1.63,4.95],[0,1.37,1],39),junge:t=>({p:[0,0,1],s:1.53,pose:{seit:.63+.32*Math.sin(t*4)}})},
  du:{ort:"strasse14",k:push([.08,1.64,4.2],[0,1.62,1],35,.09,-.16),junge:t=>({p:[0,0,1],s:1.53,pose:{point:1-weich((t-1)/.4),armsUp:.85*weich((t-1.15)/.4),kopf:[.055*Math.sin(t*7),0]}})},
  drei:{ort:"strasse14",k:push([0,1.75,7.7],[0,1.48,.2],45,.045),
    junge:t=>({p:[0,0,-1.3],s:1.6,pose:{armsUp:.94,walk:.24,kopf:[0,.32*Math.sin(t*3)]}}),
    extra:t=><>{[0,1,2].map(i=>{
      const a=t-.32*i, v=aus3(a/.25);
      return a<0?null:<R6 key={i} t={a} look={{...CAST["extra"+(1+i)],hd:true,face:"happy",print:undefined}} scale={1.04*v}
        position={[(i-1)*1.03,Math.max(0,Math.sin(a*7))*.15,1.22]} rotY={(1-i)*.19} pose={{armsUp:.7+.23*Math.sin(a*7)}}/>;
    })}{Array.from({length:42},(_,i)=><mesh key={i} position={[1.65*Math.sin(i*3.1+t*.9),4+(i%13)*.22-2.95*t,1.42]} rotation={[i+t*5,i*.33,t*6+i]}>
      <boxGeometry args={[.067,.11,.015]}/><meshBasicMaterial color={["#ff4e46","#fbde43","#30c4f4"][i%3]}/></mesh>)}</>},
  alles:{ort:"dosen14_oben",R:28,k:push([0,27,23],[0,11,-26],56,.07,3)},
  kochen:{ort:"kueche14",k:push([0,1.11,4.22],[0,1.17,0],32),extra:t=><Held14 t={t} pose="tisch" mimik="skepsis" blick={[[0,[.1,.04]],[.67,[.15,-.09]]]}/>},
  toast:{ort:"kueche14",k:push([.08,1.08,3.65],[.11,1.09,.34],32,.07,.07),bewege:toast,extra:cooking},
  hebel:{ort:"kueche14",k:push([.57,1.07,2.06],[.32,.75,.78],35,.095,-.14),bewege:t=>toast(t+1.24),extra:cooking},
  flug:{ort:"kueche14",k:push([.12,1.28,4.02],[.07,1.2,.35],34,-.06),bewege:t=>toast(t+2.29),extra:(t,K,f)=><>{cooking(t,K,f)}<Smoke t={t-.21}/></>},
  qualm:{ort:"kueche14",k:push([.16,1.06,3.9],[.03,1.2,0],33),weg:["toast","toast2"],extra:(t,K,f)=><>{burnt(t,K,f)}<Smoke t={t+1.17}/></>},
  nase:{ort:"kueche14",k:push([.05,1.07,2.94],[0,1.27,0],29,.11,-.1),weg:["toast","toast2"],extra:(t,K,f)=><>{burnt(t,K,f)}<Smoke t={t+2.27}/></>},
  frage:{ort:"live14",weg:["bildschirm"],k:push([-.31,1.67,5.55],[.23,2.52,-2.2],48,.08),
    junge:t=>({p:[-.7,0,1.33],s:1.47,rotY:.83,pose:{point:weich(t/.32),kopf:[-.24,.51]}}),
    extra:t=><Schirm14 p={SCHIRM} b={2.25} h={4}><Studio/><Held14 t={t} pose="gefaltet" mimik="muede"/></Schirm14>},
  camper:{ort:"camper14",k:push([0,1.45,4.17],[0,1.22,0],33,.1,.12),extra:camper},
  decke:{ort:"camper14",k:push([.15,1.39,3.52],[0,1.12,0],32,.06,-.12),bewege:t=>({decke:{p:[0,.22*weich((t-.37)/.58),0]}}),extra:camper},
  pause:{ort:"terrasse14",k:push([.14,1.45,5.55],[0,1.37,0],34,.13,-.27),extra:reveal},
  griff:{ort:"terrasse14",k:push([0,1.46,3.62],[0,1.47,0],31),extra:reveal},
  hoch:{ort:"terrasse14",k:push([.03,1.54,4.46],[0,1.57,0],35,-.11),extra:reveal},
  kippt:{ort:"terrasse14",k:push([-.12,1.63,4.66],[-.17,1.36,0],34,.07),extra:reveal},
  fall:{ort:"absturz14",c:[0,4,-5],R:18,k:push([.5,1.25,6.2],[.05,5.3,-8],62,.18,-.56),bewege:t=>rubble(t+.7),
    extra:()=> <Ort14 n="strasse14"/>,junge:t=>({p:[0,0,-1+2.6*t],s:1.52,face:"shock",pose:{walk:1,walkSpeed:3,armsUp:1,kopf:[-.35,.15]}})},
  sturz:{ort:"absturz14",c:[0,3,-4],R:16,k:push([.1,1.24,5.45],[0,1.62,0],46,-.28,-.12),bewege:t=>rubble(t+1.5),
    extra:()=> <Ort14 n="strasse14"/>,junge:t=>({p:[0,.16*Math.abs(Math.sin(t*8)),1.08+1.54*t],s:1.52,face:"shock",pose:{walk:1,walkSpeed:3,armsUp:.82+.18*Math.sin(t*11)}})},
  oh:{ort:"buehne14",k:push([-.12,1.3,4.9],[0,1.28,0],31,.08,.2),extra:finale},
  nein:{ort:"buehne14",k:push([0,1.35,3.43],[0,1.32,0],30,-.34),extra:finale},
};
const Kam: React.FC<K14> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.05; c.far = 260; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
const GRUPPEN = gruppen(TL.lines as any), KLIPS = ["wer_redet", "frueher", "braucht_man","sorten","auto","meerblick","toaster","brennt_nase","camper","oh_nein"];

export const StadtE14: React.FC = () => { const f = useCurrentFrame(), [K, setK] = useState<Record<string, Lippen14> | null>(null), [h] = useState(() => delayRender("Monte i miejsca", { timeoutInMilliseconds: 240000 })), [orte, setOrte] = useState<ReadonlySet<string>>(() => new Set());
  const shots = TL.shots, sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SZENEN[sh.id]; if (!S) throw new Error("ujęcie niegotowe: " + sh.id);
  useEffect(() => { Promise.all([ladeHeld(), Promise.all([fontsReady(), ladeModelle()]), ...HAEUSER.map(ladeGlb), ...KLIPS.map((n) => fetch(staticFile(`stadt/w14/lippen/${n}.json`)).then((r) => r.json()))]).then((x) => setK(Object.fromEntries(KLIPS.map((n, i) => [n, x[2 + HAEUSER.length + i] as Lippen14])))); }, []);
  // miejsca następnych 4 s z góry i wstrzymanie w layoutEffect: inaczej przy każdej zmianie miejsca 4 puste klatki (29.12)
  useLayoutEffect(() => { const n = [...new Set(shots.filter((s) => s.e > f - 5 && s.s < f + 240).flatMap((s):Ort14Name[]=>SZENEN[s.id].ort==="absturz14"?["absturz14","strasse14"]:SZENEN[s.id].ort==="live14"?["live14","buehne14"]:[SZENEN[s.id].ort]))].filter((o) => !orte.has(o)); if (!n.length) return; const q = delayRender("miejsca " + n.join(), { timeoutInMilliseconds: 240000 }); Promise.all(n.map(ladeOrt)).then(() => { setOrte((a) => new Set([...a, ...n])); requestAnimationFrame(() => continueRender(q)); }); }, [S.ort]); useEffect(() => { if (K) continueRender(h); }, [K, h]);
  const t = (f - sh.s) / 60, u = (f - sh.s) / (sh.e - sh.s), k = S.k(t, u), aussen = AUSSEN14.has(S.ort), j = S.junge?.(t, u), da = K && orte.has(S.ort) && (S.ort!=="live14" || orte.has("buehne14")) && (S.ort!=="absturz14" || orte.has("strasse14")), B = TL.blitz as number[], weiss = 0.3 * /* B-49: pełna biel = mignięcie 232 z 255 */ Math.max(0, ...B.map((b) => (f < b ? klemm(1 - (b - f) / 6) : klemm(1 - (f - b) / 12))));
  return <AbsoluteFill style={{ background: "#8cc6f2" }}>
    {da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 30, near: 0.05, far: 260 }}><color attach="background" args={["#cfe8fb"]} /><Kam {...k} /><Umgebung k={aussen ? 0.25 : 0.3} />
      {aussen ? <><Himmel14 /><Sonne14 c={S.c} R={S.R} /></> : <Licht14 c={[0, 1.2, 0]} R={2.6} />}
      <Ort14 key={S.ort} n={S.ort} weg={S.weg} bewege={S.bewege?.(t, u)} />
      {j && <R6 look={{ ...BEN(), face: j.face ?? "happy" }} t={f / 60} position={j.p} rotY={j.rotY ?? 0} scale={j.s ?? 1} pose={{ ...j.pose, mouth: mundLektor(f), blink: (f / 60) % 2.3 < 0.1 }} />}
      <React.Fragment key={sh.id}>{S.extra?.(t, K, f)}</React.Fragment>
      <Fx focus={null} {...FX14} /></ThreeCanvas>}
    {sh.id==="drei" && <div style={{position:"absolute",top:310,width:"100%",textAlign:"center",font:"900 76px Arial",color:"#ffe438",textShadow:"0 6px 0 #14152d",WebkitTextStroke:"3px #14152d",transform:"scale("+aus3(t/.25)+")"}}>+3 EINWOHNER</div>}
    {weiss > 0 && <AbsoluteFill style={{ background: "#fff", opacity: weiss }} />}
    <CaptionVorbild g={GRUPPEN} y={0.78} />
    {(TL as any).audio ? <Audio src={staticFile((TL as any).audio)} /> : null}
  </AbsoluteFill>; };
