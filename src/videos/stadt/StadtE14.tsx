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
import { beat, jump, spring, Racer, Track, Winners, Dust, BuxBadge } from "./Bux14";
import { hoeheKappe, ladeLeute14, LeuteKappe, LeuteStrasse } from "./Leute14";
import { Fall14, fallKamera, FALL_DAUER, ladeFall14 } from "./Fall14";
import { ladeTiere } from "./Tiere14";
import { Auftakt14, ladeAuftakt14 } from "./Auftakt14";
import { benNeuDa } from "./BenNeu14";
import TL from "../../../public/stadt/e14film/timeline.json";

type V3 = [number, number, number]; type K14 = { p: V3; l: V3; fov: number };
export const STADT_E14_FRAMES = TL.frames;
const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), weich = (x: number) => { const k = klemm(x); return k * k * (3 - 2 * k); }, aus3 = (x: number) => 1 - (1 - klemm(x)) ** 3, mix = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const fahrt = (a: K14, b: K14, k: number): K14 => ({ p: mix(a.p, b.p, k), l: mix(a.l, b.l, k), fov: a.fov + (b.fov - a.fov) * k });

/** miasto na czapce: domki z Blendera na daszku i na denku; przód zostaje wolny, bo tam jest znak */
const HAEUSER = ["baecker", "barber", "blumen", "nagel", "spaeti", "wohn1"].map((n) => `stadt/w12/haus_${n}.glb`);
/** punkt na materiale; poza krawędzią czapki przesuwa się do środka, aż ma grunt pod sobą */
const auf = (x: number, z: number): V3 => { for (let k = 0; k < 24; k++) { const f = 1 - .02 * k, X = x * f, Z = -.02 + (z + .02) * f; try { return [X, hoeheKappe(X, Z) - .0015, Z]; } catch { /* dalej do środka */ } } throw new Error(`KappenStadt: brak gruntu przy ${x}, ${z}`); };
export const KappenStadt: React.FC<{ dateien: string[] }> = ({ dateien }) => { const I = heldInfo(), n = dateien.length;
  return <>{(I.schirm as V3[]).filter((q) => Math.abs(q[0]) > 0.05).map((q, i) => <Glb14 key={"s" + i} url={dateien[i % n]} p={auf(q[0] * 0.92, q[2] - 0.035)} r={[0, q[0] * 1.6, 0]} s={0.0092 + 0.0012 * (i % 3)} />)}
    {[...Array(11)].map((_, i) => { const a = 0.95 + (i / 10) * (2 * Math.PI - 1.9), R = 0.215; return <Glb14 key={"k" + i} url={dateien[(i * 3 + 1) % n]} p={auf(R * Math.sin(a), -0.02 + R * Math.cos(a))} r={[0, a, 0]} s={0.0125 + 0.0015 * ((i * 7) % 3)} />; })}
    {[...Array(5)].map((_, i) => { const a = (i / 5) * Math.PI * 2 + 0.3, R = 0.09; return <Glb14 key={"o" + i} url={dateien[(i * 2) % n]} p={auf(R * Math.sin(a), -0.02 + R * Math.cos(a))} r={[0, a, 0]} s={0.0125 + 0.002 * (i % 2)} />; })}</>; };

/** Monte „na żywo”: osobna scena renderowana do tekstury ekranu (liniowo; sRGB robi dopiero Fx) */
const Schirm14: React.FC<{ p: V3; b: number; h: number; children: React.ReactNode }> = ({ p, b, h, children }) => {
  const { sz, cam, rt } = useMemo(() => { const sz = new THREE.Scene(); sz.background = new THREE.Color("#3a2a86"); const cam = new THREE.PerspectiveCamera(33, b / h, 0.1, 30); cam.position.set(0, 1.22, 2.85); cam.lookAt(0, 1.17, 0); const rt = new THREE.WebGLRenderTarget(720, Math.round((720 * h) / b), { type: THREE.HalfFloatType, samples: 4 }); return { sz, cam, rt }; }, [b, h]);
  useFrame(({ gl }) => { const alt = gl.getRenderTarget(); gl.setRenderTarget(rt); gl.clear(); gl.render(sz, cam); gl.setRenderTarget(alt); }, -1); useEffect(() => () => rt.dispose(), [rt]);
  return <>{createPortal(<><Umgebung k={0.12} /><Licht14 />{children}</>, sz)}<mesh position={p}><planeGeometry args={[b, h]} /><meshBasicMaterial map={rt.texture} toneMapped={false} /></mesh></>; };
// Ten sam pokój do streamów w zbliżeniu i na ekranie LIVE.
const Studio: React.FC = () => <Ort14 n="buehne14"/>;

/** główna postać serii to zawsze Ben (B-102), także gdy wzór ma własnego chłopaka */
const BEN = () => { if (!CAST.ben?.eigen || !figurDa() || !benNeuDa()) throw new Error("B-102: nowy Ben niewczytany (ladeModelle)"); return CAST.ben; };
type Junge = { p: V3; rotY?: number; s?: number; pose: R6Pose; face?: R6Look["face"] };
/** Chód z drogi: długość i tempo kroku wynikają z prawdziwej prędkości, więc stopy się nie ślizgają (V3). */
const gang = (g: (t: number) => Junge, t: number) => {
  const dt = 1 / 120, v = (x: number) => { const a = g(Math.max(0, x - .05)), b = g(x + .05); return Math.hypot(b.p[0] - a.p[0], b.p[2] - a.p[2]) / (.05 + Math.min(x, .05)) / (b.s ?? 1); };
  const kraft = (q: number) => klemm(q / 1.5), schritt = (q: number) => .75 + 1.35 * kraft(q); let zyklen = 0;
  for (let x = 0; x < t; x += dt) { const q = v(x); zyklen += q / schritt(q) * Math.min(dt, t - x); }
  let w = 0; for (let i = -4; i <= 4; i++) w += kraft(v(Math.max(0, t + i * .02))) / 9;   // miękki start i hamowanie
  return { walk: Math.sqrt(w) * (w > .02 ? 1 : w / .02), strecke: zyklen };
};
type Szene = { ort: Ort14Name; k: (t: number, u: number) => K14; junge?: (t: number, u: number) => Junge; bewege?: (t: number, u: number) => Record<string, { p?: V3; r?: V3 }>; weg?: string[]; R?: number; c?: V3; extra?: (t: number, K: Record<string, Lippen14>, f: number) => React.ReactNode };
const zeile = (key: string) => { const l = TL.lines.find((x) => x.key === key); if (!l) throw new Error("brak kwestii " + key); return l; };
const spricht = (f: number) => TL.lines.some((l) => l.art === "lektor" && l.words.some((w) => f >= w.s && f < w.e)), mundLektor = (f: number) => (spricht(f) ? Math.round(1.5 + 1.5 * Math.sin(f * 0.75)) : undefined);
const MONTE_BLICK: [number, [number, number]][] = [[0, [0, 0.03]], [1.15, [-0.34, 0]], [1.5, [0, 0.02]], [3.1, [0.3, 0.04]], [3.4, [0, 0.02]]];
const monteLive = (K: Record<string, Lippen14>, f: number) => { const t = (f - zeile("frueher").s) / 60; return <Held14 pose={[[0, "ruhe"], [0.12, "zeig"], [1.3, "offen"]]} mimik={[[0, "neutral"], [0.3, "wach"], [1.4, "neutral"], [3.3, "grins"]]} blick={MONTE_BLICK} mund={lippenBei(K.frueher, t)} t={t} />; };
/** hook: 0,45 s brzeg daszka z domkami i oko pod nim, potem 0,5 s odjazdu z mocnym hamowaniem do całej figurki */
// Auftakt: Ben 2,5 cm groß am Schirmrand, dahinter Stadt und Kappe; eine Fahrt bis zum ganzen Monte.
const START: { k: K14 } = { k: { p: [0, 1.6, .7], l: [0, 1.57, .5], fov: 44 } };
const auftaktKamera = (T: number): K14 => { const u = weich((T - .85) / 1.1), v = klemm(T / .95), d = Math.exp(Math.log(.112) + .16 * v + (Math.log(4.15) - Math.log(.131)) * u), g = klemm((d - .112) / 4.03);
  // Blickpunkt sinkt erst mit dem Abstand, sonst taucht die Kamera unter den Schirm (V3-Probe 1)
  const l: V3 = [0, 1.588 - .568 * g ** .8, .548 * (1 - klemm(d / 1.6)) ]; return { l, p: [d * (.30 - .42 * v) * (1 - klemm(d / 1.2)), l[1] + Math.max(.012, d * .015), l[2] + d], fov: 48 - 18 * g ** .5 }; };
const Auftakt: React.FC<{ K: Record<string, Lippen14>; f: number }> = ({ K, f }) => { const T = f / 60, I = heldInfo(), q = (I.schirm as V3[])[4], D = I.denko as number;
  const ben = (x: number): Junge => ({ p: [-.012 + .012 * weich(x / .5), jump(x, .5, .42, .016), -.044 + .030 * weich(x / .5)], s: .036, pose: {} }), j = ben(T);
  return <Held14 pose={[[0, "ruhe"], [2.2, "zeig"]]} mimik={[[0, "neutral"], [2.0, "skepsis"], [3.1, "grins"]]} blinzel={[1.4, 2.67]} blick={[[0, [0, 0.3]], [1.95, [0, .25]], [2.5, [-0.38, 0]], [2.8, [0, 0]]]} leben={klemm((T - 1.6) / .5)} t={T} mund={lippenBei(K.wer_redet, (f - zeile("wer").s) / 60)}
    aufKappe={<><KappenStadt dateien={HAEUSER} /><LeuteKappe t={T} /><R6 look={{ ...BEN(), face: T < .5 ? "grin" : "happy" }} t={T} position={[j.p[0], q[1] - D - .001 + j.p[1], q[2] + j.p[2]]} scale={j.s} rotY={.35 * (1 - weich(T / .5))}
      pose={{ ...gang(ben, T), talk: spricht(f) ? .85 : 0, mouth: mundLektor(f), wave: weich((T - .12) / .2) * (1 - weich((T - .5) / .1)), armsUp: beat(T, .5, .92), lean: .1 * (1 - weich(T / .45)), kopf: [-.06, .18 * Math.sin(5 * T)] }} /></>} />; };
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
const fallZeit = (f: number) => { const a = TL.shots.find((x) => x.id === "griff")!.s, e = TL.shots.find((x) => x.id === "sturz")!.e; return (f - a) / (e - a) * FALL_DAUER; };
const FALL: { k: K14 } = { k: { p: [0, 1, 4], l: [0, 1, 0], fov: 40 } };
const FINALE: Szene = { ort: "buehne14", k: () => FALL.k, extra: (_, __, f) => <Fall14 t={fallZeit(f)} /> };
const SZENEN: Record<string, Szene> = {
  wiese: { ort: "buehne14", k: () => START.k, extra: (_, K, f) => <Auftakt K={K} f={f} /> },
  kappe: { ort: "buehne14", k: () => START.k, extra: (_, K, f) => <Auftakt K={K} f={f} /> },
  brief:{ort:"bart14",weg:["schaum"],R:9,c:[0,2,-1],
    bewege:t=>({umzug:{p:[-2.6,0,0]},brief:{p:[-1.6+.47*(1-spring(t)),.25+.71*(1-spring(t)),2.3-.52*(1-spring(t))],r:[.06*Math.sin(t*7),-.12,-.33*(1-spring(t))+.04*Math.sin(t*11)]}}),
    k:(_,u)=>fahrt({p:[-.35,1.18,5.37],l:[-.1,1.5,-1],fov:46},{p:[.21,1.42,5.05],l:[.08,1.74,-2],fov:44},weich(u)),
    junge:t=>({p:[-.36+.2*weich(t/.38)-.14*weich((t-.58)/.24),0,1.16+.38*weich(t/.41)],s:1.43,
     rotY:.14+.45*beat(t,.05,.59,.22),face:t<.33?"smile":t<.71?"sad":"shock",pose:{walk:.73*(1-weich(t/.45)),
       lean:.1*beat(t,.13,.51)-.074*weich((t-.59)/.15),point:.68*beat(t,.18,.56),kopf:[.1-.29*weich((t-.52)/.13),.44-.81*weich((t-.53)/.22)],armsUp:.47*weich((t-.67)/.17)}})},
  schaum:{ort:"bart14",R:9,c:[0,1,0],
    bewege:t=>({umzug:{p:[-2.6,0,0]},schaum:{p:[0,-1.05+1.46*aus3(t/.57),.3+2.6*aus3(t/.71)]}}),
    k:(_,u)=>fahrt({p:[1.32,4.1,6.37],l:[0,1.12,-1.2],fov:48},{p:[.36,3.37,7.44],l:[0,1.2,-.54],fov:53},u),
    junge:t=>({p:[-.37+1.08*t,jump(t,.044,.405,.33),.2+4.86*t],s:1.52,rotY:.3-.48*weich(t/.38),face:"shock",
      pose:{walk:1,walkSpeed:2.63,armsUp:.53+.42*beat(t,0,.28),seit:.34,lean:.1,kopf:[-.09,-.78*(1-weich(t/.36))]}}),
    extra:t=><Dust t={t-.39} p={[.13,.08,2.1]} color="#fff"/>},
  live:{ort:"live14",weg:["bildschirm"],R:10,c:[0,2.5,-1],
    k:(_,u)=>fahrt({p:[-.87,1.26,5.46],l:[.02,2.12,-2.2],fov:52},{p:[-.1,1.94,5.17],l:[.25,2.82,-2.2],fov:48},weich(u)),
    junge:t=>({p:[-.1-.39*weich(t/.56),0,1.95-.64*weich(t/.64)],s:1.4,rotY:-.36+1.61*weich(t/.68),face:t<.72?"shock":"grin",
       pose:{walk:1-weich((t-.19)/.5),walkSpeed:1.84,lean:.08*beat(t,.12,.38),kopf:[-.36*weich(t/.34),.6*beat(t,.12,.87,.23)],wave:beat(t,.61,1.18,.21),point:.74*weich((t-1.13)/.16)}}),
    extra:(_,K,f)=><Schirm14 p={SCHIRM} b={2.25} h={4}><Studio/>{monteLive(K,f)}</Schirm14>},
  live_nah: { ort: "live14", weg: ["bildschirm"], R: 8, c: [0.4, 3, -2], k: (_, u) => fahrt({ p: [0.45, 2.75, 2.75], l: [0.45, 3.0, -2.2], fov: 42 }, { p: [0.45, 2.8, 2.45], l: [0.45, 3.02, -2.2], fov: 42 }, u), extra: (_, K, f) => <Schirm14 p={SCHIRM} b={2.25} h={4}><Studio />{monteLive(K, f)}</Schirm14> },
  warum:{ort:"live14",weg:["bildschirm"],R:8,c:[0,2,0],
    k:(_,u)=>fahrt({p:[-.28,1.58,5.17],l:[0,2.3,-2],fov:44},{p:[-.05,1.36,4.6],l:[-.22,1.78,-1],fov:39},weich(u)),
    junge:t=>({p:[-.64+.41*weich(t/.54),0,1.21+.53*weich(t/.6)],s:1.43,rotY:1.14-1.09*weich(t/.41),face:t>.48?"smug":"shock",
      pose:{walk:.72*(1-weich(t/.52)),headScratch:.87*beat(t,.21,.54),seit:.86*weich((t-.49)/.2),kopf:[-.21+.26*weich(t/.27),.41-.56*weich(t/.25)],lean:.081*weich(t/.49)}}),
    extra:(_,K,f)=><Schirm14 p={SCHIRM} b={2.25} h={4}><Studio/>{monteLive(K,f)}</Schirm14>},
  laden: { ort: "laden14", R: 3, k: (_, u) => fahrt({ p: [0, 1.35, 5.0], l: [0, 1.36, 0], fov: 30 }, { p: [0, 1.36, 4.75], l: [0, 1.38, 0], fov: 30 }, u), bewege: (t) => ({ stufe1: { p: [0, -3 * (1 - aus3((t - 1.4) / 0.25)), 0] } }), weg: ["stufe2", "stufe3"], extra: (_, K, f) => { const t = (f - zeile("braucht").s) / 60; return <Held14 pose={[[0, "ruhe"], [0.2, "breit"], [1.6, "zeig"]]} mimik={[[0, "wach"], [1.5, "skepsis"], [2.1, "grins"]]} blick={[[0, [0, 0.02]], [0.5, [0.35, 0.08]], [0.95, [-0.35, 0.08]], [1.45, [0, 0.02]]]} mund={lippenBei(K.braucht_man, t)} t={t} />; } },
  mehr: {ort:"laden14",k:push([.23,1.56,5.75],[0,1.36,0],32,-.15,-.4),extra:shop,
    bewege:t=>({stufe2:{p:[0,-4*(1-aus3(t/.35)),0]},stufe3:{p:[0,-4*(1-aus3((t-1.42)/.26)),0]}})},
  noe:{ort:"laden14",k:push([0,1.33,2.52],[0,1.34,0],27,.09),extra:shop},
  plan:{ort:"buero14",k:push([.1,1.47,4.81],[0,1.19,0],32,.08,-.14),extra:t=><><ambientLight intensity={.32}/><Held14 pose="tisch" mimik="grins" t={t} blick={[[0,[0,.06]],[.78,[0,-.18]]]}/></>},
  modell:{ort:"buero14",k:push([.42,1.94,3.38],[0,.85,1.08],31,.16,-.48),bewege:t=>({modell:{r:[0,.48*t,0]}}),extra:t=><><ambientLight intensity={.32}/><Held14 pose="tisch" t={t+1.07} blick={[0,-.2]}/></>},
  tropical:canShop(11,2.7), raspberry:canShop(0,-1.7), blau:canShop(22,1.6),
  geil:{ort:"buehne14",k:push([.05,1.32,3.67],[0,1.29,0],32,.12),extra:voice("sorten","sorten",{pose:"offen",mimik:"lacht",blick:[0,.02]})},
  tore:garage(0,push([0,1.3,10.2],[0,2.45,0],41,.15),true),
  garage:garage(1.1,push([0,1.45,7.3],[0,1.85,0],40,.16,-.26),true),
  lack:garage(2.55,push([-2.6,.5,4.3],[-1.86,1.15,-1],42,.12,1.0)),
  wow1:garage(3.93,push([2.35,.48,4.2],[1.86,1.12,-1],42,.1,-.5)),
  wow2:garage(4.45,push([-.17,2.41,7.1],[-1.86,3.2,-1],40,.12,-1.28)),
  wow3:garage(5.41,push([0,1.35,4.24],[0,1.33,0],30,.23),true),
  meer:{ort:"daszek14",k:push([.22,1.45,5.45],[.08,1.32,0],32,.06,-.21),extra:pool},
  pool:{ort:"daszek14",R:14,k:push([6.5,7.5,9.5],[-1.6,.2,-3.6],44,-.13,-1),extra:pool,bewege:t=>({ring:{p:[.18*t,.035*Math.sin(t*5),0]},boot:{p:[-.75*t,0,0]}})},
  geht:{ort:"daszek14",k:push([.05,1.39,3.05],[0,1.28,0],31),extra:pool},
  altstadt:{ort:"kappe14",R:17,c:[0,2,-4],
    k:(_,u)=>fahrt({p:[.9,1.1,3.3],l:[.1,3.4,-6],fov:52},{p:[.25,1.05,3.5],l:[0,1.9,-3],fov:50},weich(u)),
    junge:t=>({p:[0,0,-1.2+.75*weich(t/.56)],s:1.55,face:"grin",rotY:-.14+.27*weich(t/.47),
      pose:{walk:.72*(1-weich(t/.56)),lean:.25*weich((t-.53)/.38),kopf:[-.09,.52*Math.sin(6.6*t)],wave:beat(t,.04,.48)}}),
    extra:t=><><Racer t={t} hare size={1.04} p={[-.93,.01,-1.1]} rest/><Racer t={t} size={1.42} p={[.98,.01,-.7]} rest/></>},
  rennen:{ort:"kappe14",R:14,c:[0,2,-4],
    k:(t)=>{const z=-3.06+2.735*t;return {p:[-.75+.5*t,.72+.2*t,z+3.7+.25*Math.sin(2.2*t)],l:[.06,1.25,z-1.2],fov:48};},
    junge:t=>({p:[.11*Math.sin(t*7),0,-3.06+2.735*t],s:1.46,face:t<.92?"grin":"shock",
        pose:{walk:1,walkSpeed:1.88,lean:.18-.11*weich((t-1.08)/.52),kopf:[.06+.16*beat(t,.45,.95),.54*beat(t,.16,.37,.11)-.54*beat(t,.49,.79,.17)],armsUp:.47*weich((t-1.22)/.32)}}),
    extra:t=><Track t={t}/>},
  ziel:{ort:"kappe14",R:11,c:[0,2,-4],k:push([.06,1.1,5.7],[0,1.45,1.4],47,.074,-.12),
    junge:t=>({p:[.04, jump(t,.05,.43,.32),1.72+.2*weich(t/.33)],s:1.48,face:t<.6?"happy":"shock",
      pose:{walk:.4*(1-weich(t/.22)),armsUp:.98*beat(t,-.12,.41,.19),lean:.16*beat(t,.38,.54),kopf:[-.15+.48*weich((t-.39)/.26),.55*weich((t-.51)/.2)]}}),
    extra:t=><><Winners t={t}/><Dust t={t-.47} p={[0,0,1.91]}/></>},
  dritter:{ort:"kappe14",k:push([.19,1.84,4.87],[.03,1.62,1.9],36,.05,-.27),
    junge:t=>({p:[.04,0,1.92],s:1.48,rotY:.19-.32*weich(t/.32),face:t<.32?"shock":"sad",
      pose:{kopf:[.23-.21*beat(t,.16,.46),.36-.61*weich(t/.23)],facepalm:.95*weich((t-.23)/.25),lean:.075*weich((t-.48)/.25),shake:.32*beat(t,.37,.56)}})},
  leer:{ort:"kappe14",R:16,c:[0,2,-5],
    k:(_,u)=>fahrt({p:[.16,1.43,5.3],l:[0,1.39,.4],fov:43},{p:[-.51,1.27,6.28],l:[0,2.38,-5],fov:52},weich(u)),
    junge:t=>({p:[.04-.25*weich(t/.86),0,1.92-.55*weich(t/.78)],s:1.48,rotY:-.05+.72*beat(t,.04,.54,.27)-.43*beat(t,.78,1.08,.22),
      face:t<.77?"sad":"smile",pose:{walk:.49*beat(t,0,.57),facepalm:1-weich(t/.24),seit:1.02*beat(t,.26,.88,.25),
      kopf:[.15-.2*weich(t/.21),.55*beat(t,.02,.4)-.57*beat(t,.57,.97)],headScratch:.7*weich((t-.95)/.22)}}),
    extra:t=><><Racer t={t} hare p={[-.93-t*2.7,.01,1.35]} yaw={-1.42}/><Racer t={t} p={[.93+t*2.5,.01,1.5]} yaw={1.48}/></>},
  ben:{ort:"kappe14",k:push([-.43,1.62,5.17],[0,1.4,1],39,.088,.47),
    junge:t=>({p:[-.21+.21*weich(t/.58),0,1.37+.31*weich(t/.56)],s:1.45,rotY:-.13+.28*beat(t,.07,.45,.24),face:t<.43?"wink":"grin",
      pose:{walk:.54*beat(t,-.11,.38),wave:beat(t,.05,.45,.2),talk:1,lean:.094*weich((t-.36)/.33),kopf:[-.13*beat(t,.21,.37),-.14*beat(t,.29,.64)]}})},
  du:{ort:"kappe14",k:(_,u)=>fahrt({p:[.14,1.61,4.83],l:[0,1.59,1.65],fov:36},{p:[-.09,1.42,5.53],l:[0,1.44,.95],fov:40},weich((u-.35)/.62)),
    junge:t=>({p:[-.08*beat(t,.73,1.25),0,1.68-.96*weich((t-.8)/1.07)],s:1.45,rotY:.11-.45*beat(t,.77,1.34,.32),face:t<.56?"smug":"happy",
      pose:{point:beat(t,-.04,.45,.15),talk:.9,walk:.83*beat(t,.8,1.56,.31),lean:.12*beat(t,-.04,.34),kopf:[.13*Math.sin(10*t),-.47*beat(t,.57,1.18,.26)],wave:beat(t,.65,1.03),armsUp:.82*weich((t-1.2)/.4)}})},
  drei:{ort:"kappe14",k:push([.09,1.25,6.0],[0,1.5,.2],47,.03,-.26),
    junge:t=>({p:[.17*Math.sin(4*t),jump(t,.21,.45,.27)+jump(t,1.18,.43,.34),.72-1.92*weich(t/.89)],s:1.53,face:"grin",
      pose:{walk:.69*beat(t,-.11,.67),armsUp:.54+.34*Math.cos(8*t),seit:.37*beat(t,.68,1.28),kopf:[-.03,.55*Math.sin(t*5)],dance:.74*weich((t-.83)/.18)}}),
    extra:t=><>{[0,1,2].map(i=>{
      const a=t-.32*i, v=weich(a/.29);
      return a<0?null:<group key={i}>
        <R6 t={a} look={{...CAST["extra"+(1+i)],hd:true,face:i===1?"grin":"happy",print:undefined}} scale={1.04}
         position={[(i-1)*(1.02+1.62*(1-v)),jump(a,.03,.43,.35)+jump(a,.82,.39,.19),1.23+(i===1?2.45:0)*(1-v)]}
         rotY={(1-i)*(.17+.52*(1-v))} pose={{walk:1-v,wave:i===0?1:0,armsUp:.63+.29*Math.sin(a*7),dance:.83*weich((a-.34)/.21)}}/>
         <Dust t={a-.46} p={[(i-1)*1.02,0,1.23]}/></group>;
    })}{Array.from({length:44},(_,i)=><mesh key={i} position={[1.73*Math.sin(i*3.1+t*.9),4+(i%13)*.22-2.95*t,1.42]} rotation={[i+t*5,i*.33,t*6+i]}>
      <boxGeometry args={[.067,.11,.015]}/><meshBasicMaterial color={["#ff4e46","#fbde43","#30c4f4"][i%3]}/></mesh>)}</>},
  alles:{ort:"dosen14_oben",R:28,k:push([0,27,23],[0,11,-26],56,.07,3)},
  kochen:{ort:"kueche14",k:push([0,1.11,4.22],[0,1.17,0],32),extra:t=><Held14 t={t} pose="tisch" mimik="skepsis" blick={[[0,[.1,.04]],[.67,[.15,-.09]]]}/>},
  toast:{ort:"kueche14",k:push([.08,1.08,3.65],[.11,1.09,.34],32,.07,.07),bewege:toast,extra:cooking},
  hebel:{ort:"kueche14",k:push([.57,1.07,2.06],[.32,.75,.78],35,.095,-.14),bewege:t=>toast(t+1.24),extra:cooking},
  flug:{ort:"kueche14",k:push([.12,1.28,4.02],[.07,1.2,.35],34,-.06),bewege:t=>toast(t+2.29),extra:(t,K,f)=><>{cooking(t,K,f)}<Smoke t={t-.21}/></>},
  qualm:{ort:"kueche14",k:push([.16,1.06,3.9],[.03,1.2,0],33),weg:["toast","toast2"],extra:(t,K,f)=><>{burnt(t,K,f)}<Smoke t={t+1.17}/></>},
  nase:{ort:"kueche14",k:push([.05,1.07,2.94],[0,1.27,0],29,.11,-.1),weg:["toast","toast2"],extra:(t,K,f)=><>{burnt(t,K,f)}<Smoke t={t+2.27}/></>},
  frage:{ort:"live14",weg:["bildschirm"],k:(_,u)=>fahrt({p:[-.05,1.64,4.41],l:[-.42,1.88,-1.23],fov:42},{p:[-.41,1.68,5.51],l:[.28,2.52,-2.2],fov:48},weich(u)),
    junge:t=>({p:[-.27-.48*weich(t/.83),jump(t,.49,.35,.15),1.58-.52*weich(t/.78)],s:1.42,rotY:.12+1.24*weich((t-.05)/.67),face:t<.74?"grin":"smile",
       pose:{walk:.73*beat(t,.04,.65),kopf:[-.3*weich(t/.37),.58*beat(t,.08,.71,.29)],wave:beat(t,.26,.7,.21),point:.89*weich((t-.86)/.24),lean:.071*beat(t,.22,.59)}}),
    extra:t=><Schirm14 p={SCHIRM} b={2.25} h={4}><Studio/><Held14 t={t} pose="gefaltet" mimik="muede" blick={[[0,[.1,0]],[.4,[-.28,-.15]]]}/></Schirm14>},
  camper:{ort:"camper14",k:push([0,1.45,4.17],[0,1.22,0],33,.1,.12),extra:camper},
  decke:{ort:"camper14",k:push([.15,1.39,3.52],[0,1.12,0],32,.06,-.12),bewege:t=>({decke:{p:[0,.22*weich((t-.37)/.58),0]}}),extra:camper},
  pause:{ort:"terrasse14",k:push([.14,1.45,5.55],[0,1.37,0],34,.13,-.27),extra:reveal},
  griff:FINALE,
  hoch:FINALE,
  kippt:FINALE,
  fall:FINALE,
  sturz:FINALE,
  oh:{ort:"buehne14",k:push([-.12,1.3,4.9],[0,1.28,0],31,.08,.2),extra:finale},
  nein:{ort:"buehne14",k:push([0,1.35,3.43],[0,1.32,0],30,-.34),extra:finale},
};
// Przyspieszenie kamery przed cięciem, hamowanie po nim. Zostaw czytelny środek ujęcia.
const impulse = (id:string) => ["live_nah","mehr","modell","garage","geil","geht","du","flug","nase","hoch","nein","ziel","dritter"].includes(id);
const swipe = (id:string) => ["raspberry","blau","wow1","wow2","wow3","leer","frage","decke"].includes(id);
const glide = (k:K14,start:string,end:string,fi:number,fo:number):K14=>{
 const a=1-weich(fi/11),b=1-weich(fo/10);
 const pushIn=(impulse(start)?a:0)*.05-(impulse(end)?b:0)*.115;
 const x=(swipe(start)?-a:0)+(swipe(end)?b:0);
 const d=Math.min(8,Math.abs(k.p[2]-k.l[2]));
 return {...k,p:[k.p[0]+x*d*.041,k.p[1],k.p[2]],l:[k.l[0]+x*d*.1,k.l[1],k.l[2]],fov:k.fov*(1+pushIn)};
};
const Kam: React.FC<K14> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = Math.min(0.05, .12 * Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2])); c.far = 260; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
const GRUPPEN = gruppen(TL.lines as any), KLIPS = ["wer_redet", "frueher", "braucht_man","sorten","auto","meerblick","toaster","brennt_nase","camper","oh_nein"];

export const StadtE14: React.FC = () => { const f = useCurrentFrame(), [K, setK] = useState<Record<string, Lippen14> | null>(null), [h] = useState(() => delayRender("Monte i miejsca", { timeoutInMilliseconds: 240000 })), [orte, setOrte] = useState<ReadonlySet<string>>(() => new Set());
  const shots = TL.shots, sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SZENEN[sh.id]; if (!S) throw new Error("ujęcie niegotowe: " + sh.id);
  useEffect(() => { Promise.all([ladeHeld(), Promise.all([fontsReady(), ladeModelle(), ladeLeute14(), ladeFall14(), ladeTiere(), ladeAuftakt14()]), ...HAEUSER.map(ladeGlb), ...KLIPS.map((n) => fetch(staticFile(`stadt/w14/lippen/${n}.json`)).then((r) => r.json()))]).then((x) => setK(Object.fromEntries(KLIPS.map((n, i) => [n, x[2 + HAEUSER.length + i] as Lippen14])))); }, []);
  // miejsca następnych 4 s z góry i wstrzymanie w layoutEffect: inaczej przy każdej zmianie miejsca 4 puste klatki (29.12)
  useLayoutEffect(() => { const n = [...new Set(shots.filter((s) => s.e > f - 5 && s.s < f + 240).flatMap((s):Ort14Name[]=>SZENEN[s.id].ort==="absturz14"?["absturz14","strasse14"]:SZENEN[s.id].ort==="live14"?["live14","buehne14"]:[SZENEN[s.id].ort]))].filter((o) => !orte.has(o)); if (!n.length) return; const q = delayRender("miejsca " + n.join(), { timeoutInMilliseconds: 240000 }); Promise.all(n.map(ladeOrt)).then(() => { setOrte((a) => new Set([...a, ...n])); requestAnimationFrame(() => continueRender(q)); }); }, [S.ort]); useEffect(() => { if (K) continueRender(h); }, [K, h]);
  if (K) { START.k = auftaktKamera(f / 60); FALL.k = fallKamera(fallZeit(f)); } const t = (f - sh.s) / 60, u = (f - sh.s) / (sh.e - sh.s), next = shots[shots.indexOf(sh)+1]?.id ?? "", k = f < zeile("bart").s - 3 && (sh.id === "wiese" || sh.id === "kappe") ? START.k : S === FINALE ? FALL.k : glide(S.k(t,u),sh.id,next,f-sh.s,sh.e-f), aussen = AUSSEN14.has(S.ort), j = S.junge?.(t, u), da = K && orte.has(S.ort) && (S.ort!=="live14" || orte.has("buehne14")) && (S.ort!=="absturz14" || orte.has("strasse14"));
  const kolos = sh.id === "wiese" || sh.id === "kappe";   // otwarcie ma własne światło, kamerę i niebo; cięcie części renderu zawsze na jego końcu
  return <AbsoluteFill style={{ background: "#8cc6f2" }}>
    {K && kolos && <ThreeCanvas key="auftakt" width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 42, near: 0.3, far: 9000 }}><Auftakt14 t={f / 60} /></ThreeCanvas>}
    {da && !kolos && <ThreeCanvas key="film" width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 30, near: 0.05, far: 260 }}><color attach="background" args={["#cfe8fb"]} /><Kam {...k} /><Umgebung k={aussen ? 0.25 : 0.3} />
      {aussen ? <><Himmel14 /><Sonne14 c={S.c} R={S.R} /></> : <Licht14 c={[0, 1.2, 0]} R={2.6} />}
      <Ort14 key={S.ort} n={S.ort} weg={S.weg} bewege={S.ort === "kappe14" ? { kuppel: { p: [0, -4, 0] } } : S.bewege?.(t, u)} />
      {j && <R6 look={{ ...BEN(), face: j.face ?? "happy" }} t={t} position={j.p} rotY={j.rotY ?? 0} scale={j.s ?? 1} pose={{ talk: spricht(f)?.85:0, ...j.pose, ...gang((x)=>S.junge!(x, x*60/(sh.e-sh.s)), t),
        zug:[.16*Math.sin(10*t),-.14*Math.sin(10*t),.05*Math.cos(8*t)],
        mouth: mundLektor(f), blink: (f / 60 + .7) % 2.31 < .092 || (sh.id==="brief" && t>.25 && t<.34) }} />}
      {S.ort === "kappe14" && <LeuteStrasse t={f / 60} />}
      <React.Fragment key={S === FINALE ? "finale" : sh.id}>{S.extra?.(t, K, f)}</React.Fragment>
      <Fx focus={null} {...FX14} aoRadius={FX14.aoRadius * klemm(Math.hypot(k.p[0] - k.l[0], k.p[1] - k.l[1], k.p[2] - k.l[2]) / 2)} /></ThreeCanvas>}
    <BuxBadge id={sh.id} t={t} u={u}/>
    <CaptionVorbild g={GRUPPEN} y={0.78} />
    {(TL as any).audio ? <Audio src={staticFile((TL as any).audio)} /> : null}
  </AbsoluteFill>; };
