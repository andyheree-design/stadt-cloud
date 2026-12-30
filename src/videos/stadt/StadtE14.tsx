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
import { FALL_DAUER, Finale14, ladeFall14 } from "./Fall14";
import { ladeTiere } from "./Tiere14";
import { Auftakt14, ladeAuftakt14 } from "./Auftakt14";
import { BEN_ERSATZ } from "./R6";
import { RIESE, Riese14 } from "./Riese14";
import { Agatha14, Dose14, Loch14, TaubeStrasse } from "./Strasse14";
import { ladeTaube } from "./Taube14";
import { Mensch14 } from "./Mensch14";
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
/** 16 ryb pływa po własnych, łagodnych pętlach (zawsze przodem w stronę ruchu: obrót idzie za prędkością) */
const FISCHE = (t: number) => Object.fromEntries([...Array(16)].map((_, i) => { const w = 0.5 + 0.09 * (i % 5), a = i * 1.7, x = (q: number) => 0.13 * (Math.sin(w * q + a) - Math.sin(a)), v = Math.cos(w * t + a);
  return [`fisch${String(i).padStart(2, "0")}`, { p: [x(t), 0.03 * Math.sin(1.3 * w * t + a), 0] as [number, number, number], r: [0, 0.3 * v + 0.1 * Math.sin(9 * t + a), 0.08 * Math.sin(1.3 * w * t + a)] as [number, number, number] }]; }));
const Studio: React.FC = () => <Ort14 n="studio14" bewege={FISCHE(useCurrentFrame() / 60)}/>;

/** główna postać serii to zawsze Ben (B-102), także gdy wzór ma własnego chłopaka */
const BEN = () => { if (!CAST.ben?.eigen || !figurDa() || BEN_ERSATZ.k) throw new Error("B-102/B-114: Ben ma być klockowy (ladeModelle, bez BenNeu14)"); return CAST.ben; };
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
const push = (p: V3, l: V3, fov: number, dist=.08, dx=0): Szene["k"] =>
  (_,u) => ({p: mix(p,[p[0]+dx,p[1]+(l[1]-p[1])*dist,p[2]+(l[2]-p[2])*dist],u),l,fov});
const voice = (id: string, clip=id, opts: Partial<React.ComponentProps<typeof Held14>>={}): Szene["extra"] =>
  (_,K,f) => {
    const t=(f-zeile(id).s)/60;
    return <Held14 t={t} mund={lippenBei(K["v3_"+clip],t)} blick={MONTE_BLICK} {...opts}/>;
  };
const kauf = voice("braucht","braucht",{pose:[[0,"ruhe"],[.1,"breit"],[1.4,"offen"],[2.95,"zeig"],[3.7,"breit"],[4.7,"gefaltet"]],
  mimik:[[0,"skepsis"],[1.4,"wach"],[2.95,"lacht"],[3.7,"skepsis"],[4.75,"grins"]],blick:[[0,[0,.02]],[.4,[.32,.02]],[.8,[-.32,.02]],[1.3,[0,.02]],[3.4,[.2,.1]],[3.8,[0,.02]]]});
const lauwarm = voice("lauwarm","lauwarm",{pose:[[0,"ruhe"],[.35,"offen"],[1.5,"breit"],[2.75,"hoch"],[3.45,"zeig"]],mimik:[[0,"skepsis"],[1.4,"boese"],[2.75,"schock"],[3.45,"boese"],[4.5,"muede"]],blick:[[0,[0,.03]],[1.2,[.25,0]],[1.7,[0,.03]],[3,[-.2,0]],[3.4,[0,.03]]]});
const suche = voice("wo_agatha","wo_agatha",{pose:[[0,"ruhe"],[.3,"breit"],[1.35,"offen"],[2.5,"gefaltet"]],mimik:[[0,"schock"],[.45,"skepsis"],[1.5,"wach"],[2.5,"muede"]],blick:[[0,[.42,.02]],[.4,[-.42,.02]],[.8,[.42,-.2]],[1.2,[-.3,.2]],[1.5,[0,.03]]]});
const schlaf = voice("camper","camper",{pose:"gefaltet",sitz:1,s:.62,p:[0,.62,-.05],mimik:[[-3,"grins"],[-.3,"muede"],[1.23,"neutral"],[2.23,"muede"],[3,"zu"]]});
/** kula i lampy żyją przez całą imprezę */
const PARTY_ORT = (t: number): Record<string, { p?: V3; r?: V3 }> => ({ kugel: { r: [0, 1.6 * t, 0] }, ...Object.fromEntries([0, 1, 2, 3, 4, 5].map((i) => ["licht" + i, { r: [0.4 * Math.sin(3.1 * t + i), 0, 0.5 * Math.sin(2.3 * t + i * 1.7)] as V3 }])) });
/** impreza mieszkańców na dwóch piętrach */
const Party14: React.FC<{ t: number }> = ({ t }) => { const W = ["oma", "baecker", "post", "frau", "junge"] as const;
  return <>{[...Array(9)].map((_, i) => { const oben = i < 4, x = oben ? [-2.1, -1.05, 1.05, 2.1][i] : [-2.2, -1.25, 0.05, 1.3, 2.25][i - 4], h = Math.abs(Math.sin(4.2 * t + i * 0.9)) * 0.16; return <Mensch14 key={i} wer={W[(i * 2) % 5]} t={t + i * 0.7} strecke={0} lauf={0} p={[x + 0.14 * Math.sin(2.1 * t + i), (oben ? 3.2 : 0.1) + h, -5.75 - 0.35 * (i % 3)]} yaw={0.7 * Math.sin(2.1 * t + i * 1.3)} s={0.86} geste={i % 3 ? "jubel" : "winken"} />; })}
    <R6 look={{ ...BEN(), face: "happy" }} t={t} position={[0.0, 3.2 + 0.2 * Math.abs(Math.sin(4.2 * t)), -5.55]} scale={0.95} rotY={0.5 * Math.sin(4.2 * t)} pose={{ dance: 1, armsUp: 0.75 + 0.25 * Math.sin(8.4 * t), kopf: [-0.1, 0.3 * Math.sin(4.2 * t)] }} />
    {["#ff3d8b", "#35d0ff", "#ffd23d", "#8b5cff"].map((c, i) => <pointLight key={c} color={c} intensity={9 + 5 * Math.sin(8.4 * t + i * 1.6)} distance={7} decay={1.6} position={[2.4 * Math.sin(1.7 * t + i * 1.57), i % 2 ? 2.3 : 5.0, -5.0]} />)}</>; };
const LichtVilla: React.FC = () => <><hemisphereLight args={["#5f7fd8", "#2a2140", 0.75]} /><directionalLight color="#9db9ff" intensity={1.1} position={[-3, 6, 5]} />
  <pointLight color="#ffc47a" intensity={5} distance={4} decay={1.7} position={[-0.5, 1.75, 0.75]} /><pointLight color="#ffd9a6" intensity={2.4} distance={3} decay={1.7} position={[0.6, 1.3, 1.0]} />
  <pointLight color="#ffd08a" intensity={22} distance={9} decay={1.5} position={[0, 2.5, -4.9]} /><pointLight color="#ffd08a" intensity={22} distance={9} decay={1.5} position={[0, 5.2, -4.9]} /></>;
const TAUBE_BEN = (t:number):Junge => ({p:[-.62-.5*weich((t-.6)/.4),jump(t,.6,.34,.32),1.55+.35*weich((t-.55)/.5)],s:1.42,rotY:.25+Math.PI*.8*weich((t-.95)/.25),face:t<.35?"smile":"shock",
  pose:{kopf:[-.35*weich((t-.3)/.2),.3*beat(t,.2,.5)],armsUp:.85*weich((t-.55)/.15),lean:-.16*weich((t-.6)/.2)}});
const gates = (t:number) => Object.fromEntries([0,1,2,3].flatMap(i=>{
  const u=t-.09*i;
  return [["tor"+i,{p:[0,2.25*weich((u-.14)/.74),0] as V3}],
    ["auto"+i,{p:[0,0,-2.2+(i<2?2.36:1.75)*weich((u-.86)/1.9)] as V3}]] as const;
}));
const garage = (at:number,k:Szene["k"],show=false):Szene => ({
  ort:"garage14",k,bewege:t=>gates(t+at),
  extra:show?kauf:undefined
});
/** ujęcia z własnym płótnem: miejsce tylko wczytane z góry, nierysowane */
const LEER: Szene = { ort: "kappe14", k: () => ({ p: [0, 1, 4], l: [0, 1, 0], fov: 40 }) };
const SZENEN: Record<string, Szene> = {
  loch:{ort:"kappe14",k:push([-.3,2.3,5.3],[0,.95,.4],46,.1,.4),
    junge:t=>({p:[-.38-.2*weich((t-.12)/.3),jump(t,.08,.36,.3),.85],s:1.32,rotY:.7-.25*weich(t/.4),face:t<.5?"shock":"sad",
      pose:{armsUp:.9*beat(t,.02,.55),lean:-.22*beat(t,.05,.6)+.28*weich((t-.7)/.3),kopf:[.4*weich((t-.4)/.3),.1],point:.8*weich((t-.72)/.2)}}),
    extra:t=><Loch14 t={t} p={[.42,0,-.55]}/>},
  limo:{ort:"kappe14",k:push([-.25,1.5,5.9],[0,1.42,.4],46,.1,.35),
    junge:t=>({p:[-.52,jump(t,.3,.3,.2),1.1],s:1.32,rotY:.35-.5*weich((t-.9)/.3),face:t<.95?"happy":"sad",
      pose:{armsUp:.7*beat(t,.28,.9),lean:.16*beat(t,.95,1.6)-.12*weich((t-1.6)/.2),kopf:[.25*beat(t,1.1,1.6),.35*Math.sin(16*t)*beat(t,1.5,2.1)],facepalm:.0}}),
    extra:t=><><Dose14 t={t} p={[.5,0,.1]}/><Dust t={t-.3} p={[.5,0,.7]}/></>},
  lau:{ort:"studio14",k:push([.05,1.36,3.75],[0,1.31,0],33,.13),extra:lauwarm},
  lau_nah:{ort:"studio14",k:push([-.12,1.32,2.65],[0,1.33,0],31,.12,.14),extra:lauwarm},
  agatha:{ort:"kappe14",k:push([-.7,1.55,5.1],[.05,1.55,-.6],46,.13,.6),
    junge:t=>({p:[-.55-.1*weich((t-.8)/.3),0,.35],s:1.42,rotY:Math.PI-.55-1.95*weich((t-1.15)/.35),face:t<1.2?"smile":"sad",
      pose:{point:.85*beat(t,.05,.75,.12)*(.75+.25*Math.sin(26*t)),kopf:[-.1+.25*weich((t-1.4)/.2),.2*Math.sin(5*t)],seit:1.1*weich((t-1.45)/.2)}}),
    extra:t=><Agatha14 t={t} p={[.08,0,-.75]}/>},
  suche:{ort:"studio14",k:push([.3,1.4,3.5],[0,1.31,0],33,.1,-.55),extra:suche},
  suche_nah:{ort:"studio14",k:push([0,1.32,2.55],[0,1.33,0],31,.1),extra:suche},
  taube:{ort:"kappe14",R:14,c:[0,2,-3],k:(t)=>({p:[-.2+.03*Math.sin(60*t)*beat(t,.6,.85,.05),1.15+.04*Math.sin(71*t)*beat(t,.6,.85,.05),5.2],l:[.1,2.1,-2],fov:52}),junge:t=>TAUBE_BEN(t),extra:t=><TaubeStrasse t={t}/>},
  druck:{ort:"kappe14",R:14,c:[0,2,-3],k:push([-.5,1.5,2.5],[.5,1.95,-3],48,.12),extra:t=><TaubeStrasse t={t+1.07}/>},
  tore:garage(0,push([0,1.35,8.2],[0,2.05,0],41,.17),true),
  garage:garage(1.4,push([0,1.42,5.6],[0,1.5,0],38,.16,-.2),true),
  lack:garage(2.78,push([-2.6,.5,4.3],[-1.86,1.15,-1],42,.12,1.0)),
  wow1:garage(4.3,push([2.35,.48,4.2],[1.86,1.12,-1],42,.1,-.5)),
  noe:garage(5.1,push([0,1.35,3.5],[0,1.33,0],30,.2),true),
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
        <Mensch14 wer={["post","baecker","frau"][i]} t={a} strecke={2.6*v} lauf={1-v} s={1.32} p={[(i-1)*(1.02+1.62*(1-v)),jump(a,.03,.43,.35)+jump(a,.82,.39,.19),1.23+(i===1?2.45:0)*(1-v)]} yaw={(1-i)*(.17+.52*(1-v))} geste={i===0?"winken":"jubel"}/>
         <Dust t={a-.46} p={[(i-1)*1.02,0,1.23]}/></group>;
    })}{Array.from({length:44},(_,i)=><mesh key={i} position={[1.73*Math.sin(i*3.1+t*.9),4+(i%13)*.22-2.95*t,1.42]} rotation={[i+t*5,i*.33,t*6+i]}>
      <boxGeometry args={[.067,.11,.015]}/><meshBasicMaterial color={["#ff4e46","#fbde43","#30c4f4"][i%3]}/></mesh>)}</>},
  villa:{ort:"villa14",weg:["camper","bett","decke","luefter"],k:push([-.5,1.7,.6],[0,2.75,-6],62,.16,.6),bewege:t=>PARTY_ORT(t),extra:(t)=><Party14 t={t}/>},
  camper:{ort:"villa14",k:push([0,1.6,3.4],[0,2.3,-3],58,-.12),bewege:t=>PARTY_ORT(t+1.55),extra:(t,K,f)=><><Party14 t={t+1.55}/>{schlaf(t,K,f)}</>},
  decke:{ort:"villa14",k:(_,u)=>fahrt({p:[.12,1.62,4.3],l:[0,1.75,-1],fov:46},{p:[0,1.4,2.75],l:[0,1.36,-.2],fov:40},.55*weich(u*1.15)+.45*u),bewege:t=>({...PARTY_ORT(t+2.1),decke:{p:[0,.1*weich((t-1.65)/.4),0]}}),extra:(t,K,f)=><><Party14 t={t+2.1}/>{schlaf(t,K,f)}</>},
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
const GRUPPEN = gruppen(TL.lines as any), KLIPS = ["schlingel","braucht","brot","lauwarm","wo_agatha","kacke","wassoll","camper"].map((k) => "v3_" + k);

export const StadtE14: React.FC = () => { const f = useCurrentFrame(), [K, setK] = useState<Record<string, Lippen14> | null>(null), [h] = useState(() => delayRender("Monte i miejsca", { timeoutInMilliseconds: 240000 })), [orte, setOrte] = useState<ReadonlySet<string>>(() => new Set());
  const shots = TL.shots, sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SZENEN[sh.id] ?? (RIESE[sh.id] || ["wiese","kappe","fall"].includes(sh.id) ? LEER : undefined); if (!S) throw new Error("ujęcie niegotowe: " + sh.id);
  useEffect(() => { Promise.all([ladeHeld(), Promise.all([fontsReady(), ladeModelle(), ladeLeute14(), ladeFall14(), ladeTiere(), ladeAuftakt14(), ladeTaube()]), ...HAEUSER.map(ladeGlb), ...KLIPS.map((n) => fetch(staticFile(`stadt/w14/lippen/${n}.json`)).then((r) => r.json()))]).then((x) => setK(Object.fromEntries(KLIPS.map((n, i) => [n, x[2 + HAEUSER.length + i] as Lippen14])))); }, []);
  // miejsca następnych 4 s z góry i wstrzymanie w layoutEffect: inaczej przy każdej zmianie miejsca 4 puste klatki (29.12)
  useLayoutEffect(() => { const n = [...new Set(shots.filter((s) => s.e > f - 5 && s.s < f + 240).flatMap((s):Ort14Name[]=>[(SZENEN[s.id] ?? LEER).ort]))].filter((o) => !orte.has(o)); if (!n.length) return; const q = delayRender("miejsca " + n.join(), { timeoutInMilliseconds: 240000 }); Promise.all(n.map(ladeOrt)).then(() => { setOrte((a) => new Set([...a, ...n])); requestAnimationFrame(() => continueRender(q)); }); }, [S.ort]); useEffect(() => { if (K) continueRender(h); }, [K, h]);
  const t = (f - sh.s) / 60, u = (f - sh.s) / (sh.e - sh.s), next = shots[shots.indexOf(sh)+1]?.id ?? "", k = glide(S.k(t,u),sh.id,next,f-sh.s,sh.e-f), aussen = AUSSEN14.has(S.ort), j = S.junge?.(t, u), da = K && orte.has(S.ort);
  const kolos = sh.id === "wiese" || sh.id === "kappe", riese = !!RIESE[sh.id], sturz = sh.id === "fall", film = !kolos && !riese && !sturz;   // otwarcie ma własne światło, kamerę i niebo; cięcie części renderu zawsze na jego końcu
  return <AbsoluteFill style={{ background: "#8cc6f2" }}>
    {K && kolos && <ThreeCanvas key="auftakt" width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 42, near: 0.3, far: 9000 }}><Auftakt14 t={f / 60} mund={lippenBei(K.v3_schlingel, (f - zeile("schlingel").s) / 60)} /></ThreeCanvas>}
    {K && riese && <ThreeCanvas key="riese" width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 42, near: 0.3, far: 9000 }}><Riese14 key={sh.id} id={sh.id} t={t} u={u} r={RIESE[sh.id].clip ? (f - zeile(RIESE[sh.id].clip!).s) / 60 : t} film={f / 60} K={K} /></ThreeCanvas>}
    {K && sturz && <ThreeCanvas key="sturz" width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 46, near: 0.6, far: 9000 }}><Finale14 t={Math.min(FALL_DAUER - .001, t * FALL_DAUER / ((sh.e - sh.s) / 60))} mund={lippenBei(K.v3_wassoll, (f - zeile("wassoll").s) / 60)} /></ThreeCanvas>}
    {da && film && <ThreeCanvas key="film" width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 30, near: 0.05, far: 260 }}><color attach="background" args={["#cfe8fb"]} /><Kam {...k} /><Umgebung k={S.ort === "villa14" ? 0.12 : aussen ? 0.25 : 0.3} />
      {aussen ? <><Himmel14 /><Sonne14 c={S.c} R={S.R} /></> : S.ort === "villa14" ? <LichtVilla /> : <Licht14 c={[0, 1.2, 0]} R={2.6} />}
      <Ort14 key={S.ort} n={S.ort} weg={S.weg} bewege={S.ort === "kappe14" ? { kuppel: { p: [0, -4, 0] } } : S.bewege?.(t, u)} />
      {j && <R6 look={{ ...BEN(), face: j.face ?? "happy" }} t={t} position={j.p} rotY={j.rotY ?? 0} scale={j.s ?? 1} pose={{ talk: spricht(f)?.85:0, ...j.pose, ...gang((x)=>S.junge!(x, x*60/(sh.e-sh.s)), t),
        zug:[.16*Math.sin(10*t),-.14*Math.sin(10*t),.05*Math.cos(8*t)],
        mouth: mundLektor(f), blink: (f / 60 + .7) % 2.31 < .092 }} />}
      {S.ort === "kappe14" && <LeuteStrasse t={f / 60} />}
      <React.Fragment key={sh.id}>{S.extra?.(t, K, f)}</React.Fragment>
      <Fx focus={null} {...FX14} aoRadius={FX14.aoRadius * klemm(Math.hypot(k.p[0] - k.l[0], k.p[1] - k.l[1], k.p[2] - k.l[2]) / 2)} /></ThreeCanvas>}
    <BuxBadge id={sh.id} t={t} u={u}/>
    <CaptionVorbild g={GRUPPEN} y={0.78} />
    {(TL as any).audio ? <Audio src={staticFile((TL as any).audio)} /> : null}
  </AbsoluteFill>; };
