// E15 „Mit zehn wirst du ein Meme”. Czasy ujęć liczone z timeline.json (out/e15/ton15.py): kwestie po kluczu, memy po numerze.
import React from "react";
import { Face, R6Look, CAST } from "./R6";
import type { Akteur9 } from "./Leben9";
import type { Gefuehl } from "./Spiel15";
import { V3, rnd } from "./Hase9";
import "./e12Shots"; // obsada i mama
import { Y0, Schild } from "./Welt10";
import { Modell12 } from "./Modell12";
import { Klasse12, Splitter12, Staub12, Noten12 } from "./Regal12";
import { Ballons12, Panorama12, Wolken12 } from "./Stadt12";
import { EINWOHNER, einwohnerLook } from "./Einwohner12";
import { Crowd, block, Mode, Guy } from "./Crowd";
import { Mem, Mem15, TAKT } from "./Memes15";
import { Heizung, Karre, Kohl, Seil, Sofa15, Topf, Truhe, Uhr15, RB } from "./Dinge15";
import TL from "../../../public/stadt/e15/cuts.json";
const PI = Math.PI, kl = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), gl = (x: number) => { const q = kl(x); return q * q * (3 - 2 * q); }, mix = (a: number, b: number, k: number) => a + (b - a) * k;
const ZL = TL.lines as { key: string; s: number; e: number; words: { w: string; s: number; e: number }[] }[], ME = TL.meme as { name: string; s: number; e: number }[];
const v = (k: string) => ZL.find((l) => l.key === k)!, w = (k: string, i: number) => v(k).words[i].s - 4, m = (i: number) => ME[i].s;
type CamF = { p: V3; l: V3; fov: number; fn?: (u: number) => { p: V3; l: V3; fov: number } };
export type Act15 = Akteur9 & { c: string; face?: Face; look?: Partial<R6Look>; hold?: React.ReactNode; spiel?: Gefuehl; /** start gry w sekundach ujęcia */ ab?: number; bisFrame?: number; tag?: [string, number] };
export type Spec15 = { ort: "strasse" | "hof" | "klasse" | "zimmer" | "wald" | "wiese"; L?: 0 | 1; cam: CamF; acts?: Act15[]; tafel?: string; stoss?: number; capY?: number; R?: number; fokus?: V3; bokeh?: number; props?: (T: number, t: number, f: number) => React.ReactNode };
const A = (c: string, x: number, z: number, r = 0, o: Partial<Act15> = {}): Act15 => ({ c, p: [x, Y0, z], r, ...o });
const h = (q: V3): V3 => [q[0], q[1] + Y0, q[2]], lerp = (a: V3, b: V3, k: number) => a.map((q, i) => mix(q, b[i], k)) as V3;
const C = (a: V3, b: V3, l0: V3, l1: V3 = l0, fov = 46): CamF => { const fn = (u: number) => ({ p: h(lerp(a, b, gl(u))), l: h(lerp(l0, l1, gl(u))), fov }); return { fn, ...fn(0.5) }; };
const EW = (i: number, x: number, z: number, r = 0, o: Partial<Act15> = {}): Act15 => ({ c: einwohnerLook(EINWOHNER[i].nr), p: [x, Y0, z], r, tag: [EINWOHNER[i].name, EINWOHNER[i].nr], ...o });
const line = EINWOHNER.find(e => e.nr===140)!;
if(line?.name!=="LINE") throw Error("E15: Line fehlt im Einwohnerverzeichnis");
CAST.line15 = { ...CAST.lena8, shirt: "#ff8ac2", accent: "#ffffff", face: "smile" } as R6Look;
const leute = (n: number, x0: number, x1: number, z0: number, z1: number, mo: Mode): Guy[] => block(n, x0, x1, z0, z1, 0, 0, mo);
/** taniec w takcie oryginalnej piosenki, licznik od początku mema nr i */
const tz = (n: Mem, i: number, f: number) => ({ tanz: f>=ME[i].s && f<ME[i].e ? 1 : .76, b: ((f - ME[i].s) / 60) * TAKT[n], spin: n==="kartoffel" && i===1 && f>=ME[1].s, mund: .32 });
const Riese: React.FC<{ p: V3; f: number; t: number; i?: number; s?: number; yaw?: number; tanz?: boolean; wein?: number }> = ({ p, f, t, i = 3, s = 8, yaw = 0, tanz = true, wein }) => <Mem15 n="tungtung" p={p} s={s} t={t} yaw={yaw} wein={wein} {...(tanz ? tz("tungtung", i, f) : {})} />;
export const Zimmer15: React.FC = () => <><Modell12 n="wz_boden" /><Modell12 n="wz_decke" /><Modell12 n="wz_wand" p={[0, 0, -2.0]} /><Modell12 n="wz_schrank" p={[-1.15, 0, -1.6]} /><Modell12 n="wz_lampe" p={[1.55, 0, -1.3]} /></>;
export const Hof15: React.FC<{ t: number; L: number }> = ({ t, L }) => <><Modell12 n="ort_schulhof" /><Panorama12 t={t} kran={false} />{L > 0.5 && <><Wolken12 t={t} /><Ballons12 t={t} /></>}{[[-4.6, -3.5], [4.7, -3.8]].map(([x, z], i) => <Modell12 key={i} n="baum" p={[x, 0, z]} s={1.5} r={i} />)}</>;
/** las: weg = 0 stoi, > 0 sekundy od wybuchu (drzewa odlatują) */
export const Wald15: React.FC<{ t: number; weg: number }> = ({ t, weg }) => <><mesh rotation={[-PI / 2, 0, 0]} receiveShadow><circleGeometry args={[70, 64]} /><meshStandardMaterial color={weg > 0 ? "#8a7a4a" : "#4aa04a"} roughness={0.95} /></mesh><Panorama12 t={t} kran={false} /><Wolken12 t={t} />{[...Array(34)].map((_, i) => { const a = (i / 34) * PI * 1.5 - PI * 0.75, R = 3.4 + (i % 4) * 1.9, x = Math.sin(a) * R, z = -Math.cos(a) * R - 0.4, T = Math.max(0, weg - 0.04 * (i % 4)), y = 7.5 * T - 3.2 * T * T; return y < -1 ? null : <group key={i} position={[x * (1 + T * 1.1), y, z * (1 + T * 0.8)]} rotation={[T * (2 + (i % 3)), i, T * (1.5 - (i % 4))]}><Modell12 n="baum" s={1.5 + (i % 3) * 0.35} /></group>; })}{weg > 0.7 && [...Array(18)].map((_, i) => <RB key={i} a={[0.24, 0.2, 0.24]} p={[Math.sin(i * 2.1) * (2 + i * 0.3), 0.1, -2 - (i % 6) * 1.2]} c="#a9713e" rough={0.9} />)}</>;
const Blitz: React.FC<{ T: number; p: V3; s?: number }> = ({ T, p, s = 1 }) => <><Staub12 p={p} T={T} r={1.3 * s} n={24} c="#ffffff" /><Splitter12 p={p} T={T} n={26} r={1.6 * s} />{T > 0 && T < 0.1 && <pointLight position={p} color="#ffe28a" intensity={18} distance={9} />}</>;
type Ort = { id: string; ab: number; S: Spec15 }; const O: Ort[] = []; const U = (id: string, ab: number, S: Spec15) => O.push({ id, ab: Math.round(ab), S }), T0 = (f: number, ab: number) => (f - ab) / 60;

// 0,0 s: „Patrick!”: olbrzym tańczy 67 nad ulicą, przed nim cała rodzina memów, Ben w środku nie wierzy
/** autobus wylatuje spod stopy olbrzyma, kręci się i leci obok kamery */
const FlugBus: React.FC<{ T: number }> = ({ T }) => <group position={[1.9 + T * 1.5, 1.1 + 5.2 * T - 4.2 * T * T, -5.2 + 5.5 * T]} rotation={[T * 2.4, 0.5 + T * 1.6, 0.5 + T * 2.8]}><Modell12 n="bus" s={0.8} /></group>;
const flucht = leute(26, -2.7, 2.7, -4.6, -0.6, "run");
const Flucht: React.FC<{ T: number; t: number }> = ({ T, t }) => <group position={[0, 0, T * 2.3]}><Crowd guys={flucht} t={t} faces={["shock", "cry"]} /></group>;
U("hook", 0, { ort: "strasse", R: 13, stoss: 1, cam: C([.1,1.02,5.9],[.02,1.0,5.6],[.02,1.62,0],[.02,1.66,0],60), acts: [A("ben", .42, 1.7, -0.1, { spiel: "schreck", face: "shock", mv: [.06, .75] })], props: (T, t, f) => <><Riese p={[0, 0, -8.6 + T * 1.6]} s={6.2} f={f} t={t} /><FlugBus T={T} /><Flucht T={T} t={t} /><Mem15 n="patrick" p={[-.47, 0, 2.2]} yaw={0.12} s={1.08} t={t} ruhe /><Blitz T={T + .06} p={[1.6, 0.5, -4.5]} s={2.6} /></> });
U("jagd", 41, { ort: "strasse", R: 13, stoss: 56, cam: C([-.5,.62,5.6],[.35,.7,5.15],[0,1.75,0],[0,1.95,0],62), acts: [A("ben", 0, 1.5, 0, { spiel: "schreck", face: "shock", mv: [0, 1.0] })], props: (T, t, f) => <><Riese p={[0, 0, -7.0 + T * 1.7]} s={6.2} f={f} t={t} /><Mem15 n="kartoffel" p={[-1.02, 0, .15 + T]} yaw={0.2} s={1.15} t={t} {...tz("kartoffel", 1, f)} tanz={1} b={T * 2.6} /><Mem15 n="baum" p={[1.08, 0, .05 + T]} yaw={-0.2} s={1.45} t={t} {...tz("baum", 2, f)} tanz={1} b={T * 2.6 + .5} /><group position={[0, 0, -1.6]}><Flucht T={T} t={t} /></group><Blitz T={T - .25} p={[-1.6, .5, -4]} s={2.6} /></> });
// „wirst du mit zehn ein Meme”: kolega przy torcie zmienia się w kartofla
const switchAt=w("regel",7)+4;
const Torte:React.FC<{T:number;t:number}>=({T,t})=>
 <group position={[.03,0,1.9]}>
   <mesh position={[0,.18,0]} castShadow receiveShadow><cylinderGeometry args={[.092,.15,.36,20]}/><meshStandardMaterial color="#9d6043"/></mesh>
   {["#258db9","#ed6985","#ffe4a8","#ef6293","#fff0de"].map((c,i)=><mesh key={i} position={[0,[.354,.436,.49,.524,.574][i],0]} castShadow receiveShadow>
     <cylinderGeometry args={[i?.335:.42,i?.335:.42,[.042,.118,.023,.057,.044][i],36]}/><meshStandardMaterial color={c} roughness={.63}/></mesh>)}
   {Array.from({length:10},(_,i)=>{
     const a=PI*.2*i,fire=1-gl((T+i*.004)/.095);
     return <group key={i} position={[.25*Math.sin(a),.592,.25*Math.cos(a)]}>
       <mesh position={[0,.053,0]}><cylinderGeometry args={[.015,.015,.11,10]}/><meshStandardMaterial color={i%2?"#ffd54c":"#55dcef"}/></mesh>
       {fire>0&&<mesh position={[0,.139,0]} scale={[.016*fire,.035*fire,.016*fire]} rotation={[0,0,.2*Math.sin(i+14*t)]}>
         <sphereGeometry args={[1,9,7]}/><meshBasicMaterial color="#ffae37" toneMapped={false}/></mesh>}</group>})}
 </group>;
U("torte", w("regel", 4), { ort: "hof", cam: C([.12,1.13,5.09],[-.08,1.06,4.84],[0,.97,1.2],[0,.97,1.2],46),
  stoss:switchAt,capY:.815, acts: [
    EW(EINWOHNER.findIndex(e=>e.nr===141),-.69,.76,.53,{spiel:"schreck",ab:.72}),
    EW(EINWOHNER.findIndex(e=>e.nr===139),.69,.76,-.53,{spiel:"schreck",ab:.73}),
    A("kumpel8",0,1.05,0,{spiel:"freude",bisFrame:switchAt})],
  props:(_,t,f)=>{const T=(f-switchAt)/60;return <>
    <Schild p={[0,1.94,.08]} w={1.86} h={.39} text="ALLES GUTE ZUM 10.!" bg="#ffd23a" fg="#17131a"/>
    <Torte T={T} t={t}/>
    {T>=0&&<Mem15 n="kartoffel" p={[0,0,1.05]} s={.81+.22*gl(T*5)+.1*Math.sin(T*21)*Math.exp(-T*5)} t={t} {...tz("kartoffel",1,f)}/>}
    <Blitz T={T} p={[0,1,1.3]}/></>;}
});
// „das Letzte, was du vor Mitternacht hörst”: noc, zegar, coś dudni za rogiem
const nachtAb = w("letzte", 8);
U("nacht", v("letzte").s, { ort: "strasse", L: 0, stoss: nachtAb, cam: C([.3,1.2,5.0],[-.05,1.06,4.05],[0,1.06,1.5],[0,.98,1.5],47), acts: [A("kumpel8", 0, 1.6, 0, { spiel: "angst", bisFrame: nachtAb, look: { acc: ["headphones"] } })], props: (_, t, f) => { const T = T0(f, nachtAb); return <><Uhr15 p={[0, 1.83, 1.1]} s={0.70} text={T < 0 ? "23:59" : "00:00"} /><Riese p={[0, 0, -9.5]} s={6.5} f={f} t={t} />{T < 0 ? <Noten12 p={[0, 1.15, 1.7]} t={t} beat={t * 1.8} n={12} w={1.5} /> : <Mem15 n="tungtung" p={[0, 0, 1.6]} s={.86 + .14 * Math.sin(T * 24) * Math.exp(-T * 6)} t={t} tanz={1} b={T * TAKT.tungtung} />}<Blitz T={T} p={[0, .35, 1.3]} /></>; } });
// Papa
U("papa", v("papa").s, { ort: "zimmer", cam: C([-.2,1.12,4.3],[.02,1.04,4.15],[.02,.8,.7],[.02,.8,.7],47), acts: [A("mama12", -0.62, 0.6, 0.7, { face: "shock", spiel: "schreck", ab: 0.9 })], props: (_, t, f) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.45]} /><Mem15 n="kartoffel" p={[0.3, 0, 0.75]} s={1.12} t={t} {...tz("kartoffel", 1, f)} /><Noten12 p={[0.3, 1.2, 0.5]} t={t} beat={T0(f, ME[1].s) * 1.6} n={10} w={1.8} /></> });
U("abend", w("papa", 9), { ort: "klasse", tafel: "ELTERNABEND", cam: C([.16,1.12,4.55],[-.1,1.03,4.4],[.09,.83,1],[.09,.83,1],47), acts: [A("lehrer11", -1.0, 0.75, 0.6, { face: "shock" }), A("mama12", 0.92, 0.5, -0.6, { spiel: "genervt" }), A("oma8", -0.62, 0.1, 0.4, { face: "happy", spiel: "freude" })], props: (_, t, f) => <><Mem15 n="kartoffel" p={[0.12, 0, 1.1]} s={1.15} t={t} {...tz("kartoffel", 1, f)} /><Noten12 p={[0, 1.3, 0.8]} t={t} beat={T0(f, ME[1].s) * 1.6} n={12} w={2.2} /></> });
// Opa
U("opa", v("opa").s, { ort: "zimmer", stoss: w("opa", 4), cam: C([.23,1.12,4.6],[-.02,1.08,4.45],[.04,.98,.16],[.04,.98,.16],49), acts: [A("ben", -0.6, 1.3, 0.6, { spiel: "schreck", ab: 0.8 }), A("oma8", 0.68, 1.1, -0.6, { spiel: "genervt" })], props: (_, t, f) => <><Zimmer15 /><Mem15 n="baum" p={[0.05, 0, 0.1]} s={1.32} t={t} {...tz("baum", 2, f)} /><Blitz T={T0(f, w("opa", 4))} p={[0, 1.7, 0]} /></> });
U("draussen", w("opa", 5), { ort: "strasse", L: 0, stoss: m(2) + 8, cam: C([-.22,1.27,5.48],[.12,1.16,5.27],[0,1.27,.64],[0,1.27,.64],51), acts: [EW(3, -.86, 1.35, 0.5, { spiel: "schreck", ab: 0.9 }), EW(5, .86, 1.35, -0.5, { spiel: "schreck", ab: 1 })], props: (_, t, f) => <><Mem15 n="baum" p={[0, 0, 0.6]} s={1.9} t={t} {...tz("baum", 2, f)} />{[0, 45, 90].map((d) => <Blitz key={d} T={T0(f, m(2) + 8 + d * 0.75)} p={[d % 2 ? 1 : -1, 0.6, 0.8]} s={1.1} />)}</> });
// Mathelehrer
U("mathe", v("mathe").s, { ort: "hof", R: 14, capY: .6, cam: C([.22,.79,6.4],[-.22,.95,6],[0,2.7,-1],[0,2.7,-1],58), acts: [A("ben", -0.55, 2.6, 0.3, { spiel: "angst" }), A("kumpel8", 0.6, 2.5, -0.3, { spiel: "angst" })], props: (_, t, f) => <Riese p={[0, 0, -5.4]} s={4.9} f={f} t={t} tanz={false} /> });
U("sixseven", w("mathe", 7), { ort: "hof", R: 14, cam: C([-.45,1.6,6],[.17,1.57,5.84],[0,2.93,-2.55],[0,2.93,-2.55],56), props: (_, t, f) => <><Schild p={[0, 1.56, 0.03]} w={1.85} h={0.6} text={f < w("mathe", 10) ? "1 + 1 = ?" : "1 + 1 = 67"} bg="#1f6a48" fg="#f8fff4" /><Riese p={[0, 0, -4.6]} s={4.2} f={f} t={t} /></> });
U("tanz67", m(3), { ort: "hof", R: 14, stoss: m(3) + 33, cam: C([.38,.96,6.72],[-.33,1.07,6.45],[0,3.18,-2],[0,3.18,-2],57), acts: [A("ben", 0, 3.6, 0, { spiel: "genervt" }), EW(7, -1.2, 2.6, 0.2, { spiel: "sieg" }), EW(8, 1.2, 2.6, -0.2, { spiel: "sieg", ab: 0.1 })], props: (_, t, f) => <><Crowd guys={leute(26, -4.2, 4.2, -0.6, 1.8, "dance")} t={t} faces={["happy", "grin"]} />{["6", "7"].map((z, i) => { const an = Math.floor(T0(f, m(3)) * TAKT.tungtung) % 2 === i; return <Schild key={z} p={[i ? 1.62 : -1.62, an ? 3.8 : 3.4, -1.6]} w={an ? 1.05 : .8} h={an ? 1.05 : .8} text={z} bg={an ? "#ffd23a" : "#1f6a48"} fg={an ? "#17131a" : "#f8fff4"} />; })}<Riese p={[0, 0, -5.6]} s={5} f={f} t={t} /></> });
// Patrick
U("bruder", v("bruder").s, { ort: "zimmer", cam: C([.06,1.2,4.25],[.0,1.16,4.08],[-.02,.92,.2],[-.02,.92,.2],45), acts: [A("ben", -.4, .85, .87, { pose: { wave: 0.9 } })], props: (_, t) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={1.07} yaw={0.37} t={t} sitz={1} ruhe kopf={[0, 0.5]} /></> });
U("woche", w("bruder", 8), { ort: "zimmer", cam: C([.06,1.2,4.25],[.0,1.16,4.08],[-.02,.92,.2],[-.02,.92,.2],45), acts: [A("mama12", -0.42, 0.85, 1.0, { spiel: "flehen" })], props: (_, t, f) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={1.07} yaw={0.37} t={t} sitz={1} ruhe kopf={[0, 0.5]} /><Schild p={[-.3, 1.66, -.46]} w={.81} h={0.36} text={`WOCHE ${1 + Math.min(2, Math.floor(T0(f, w("bruder", 8)) / 0.5))}`} bg="#ffd23a" fg="#17131a" /></> });
U("ruf", m(4), { ort: "zimmer", cam: C([.55,1.19,2.94],[.4,1.17,2.78],[.32,1.02,0],[.32,1.02,0],45), props: (_, t) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={1.07} yaw={0.37} t={t} sitz={1} ruhe kopf={[0, 0.5]} /></> });
U("ruf2", m(5), { ort: "zimmer", stoss: m(5) + 6, cam: C([.04,1.24,4.0],[-.03,1.2,4.18],[-.02,.92,.2],[-.02,.92,.2],45), acts: [A("ben", -.4, .76, .9, { pose: { armsUp: 0.6 }, face: "angry" }), A("mama12", 1.25, 0.8, -1.0, { pose: { armsUp: 0.6 } }), A("oma8", -1.2, 1.7, 0.7, { pose: { armsUp: 0.8 } })], props: (_, t) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={1.07} yaw={0.37} t={t} sitz={1} ruhe kopf={[0, 0.5]} /></> });
// Ben
U("ben", v("ben").s, { ort: "strasse", L: 0, cam: C([.1,1.18,4.45],[-.07,1.13,4.31],[0,.95,1.4],[0,.95,1.4],46), acts: [A("ben", 0, 1.6, 0, { spiel: "stolz" })], props: () => <Uhr15 p={[0, 1.79, 0.9]} s={0.7} text="22:15" /> });
U("normal", w("ben", 7), { ort: "strasse", L: 0, cam: C([.1,1.13,4.82],[-.1,1.08,4.67],[0,.88,1.4],[0,.88,1.4],46), acts: [A("ben", 0, 2.0, 0, { spiel: "flehen" })], props: (_, t, f) => <><Mem15 n="kartoffel" p={[-.7, 0, .7]} yaw={0.3} s={1.1} t={t} {...tz("kartoffel", 1, f)} /><Mem15 n="baum" p={[.74, 0, .5]} yaw={-0.3} s={1.35} t={t} {...tz("baum", 2, f)} /><Riese p={[0, 0, -12.8]} s={8} f={f} t={t} /></> });
U("still", v("still").s, { ort: "strasse", L: 0, cam: C([-.07,1.14,4.32],[.09,1.08,4.08],[0,.79,1.45],[0,.79,1.45],45), acts: [A("ben", 0, 1.6, 0, { spiel: "schleichen" })], props: () => null });
U("line", v("line").s, { ort: "strasse", cam: C([-.15,1.1,4.7],[.12,1.08,4.53],[.05,.95,1.2],[.05,.95,1.2],46), acts: [A("line15", .16, 1.6, 0, { spiel: "stolz", tag: [line.name, line.nr] })], props: () => <><group position={[.74, 0, 1.5]}><Modell12 n="koffer" s={1.1} /></group><Schild p={[-.52, 1.05, .9]} w={.6} h={0.5} text="RUHIGE|LAGE!" bg="#ffffff" fg="#1f6a48" stiel={0.95} /></> });
U("line2", m(6), { ort: "strasse", stoss: m(6) + 5, cam: C([.07,1.12,5.37],[-.07,1.1,5.21],[0,1.15,.8],[0,1.15,.8],50), acts: [A("line15", -.46, 1.83, 0.2, { spiel: "schreck", tag: [line.name, line.nr] })], props: (_, t, f) => <><Mem15 n="baum" p={[.4, Math.max(0, 2.4 * (1 - T0(f, m(6)) * 9)), 0.2]} s={1.73} t={t} {...tz("baum", 6, f)} /><Blitz T={T0(f, m(6) + 6)} p={[-0.9, 0.4, 0.9]} s={1.2} /><Blitz T={T0(f, m(6) + 42)} p={[0.9, 0.5, 0.9]} s={1.2} /></> });
// Kohlsuppe
U("suppe", v("suppe").s, { ort: "zimmer", cam: C([.24,1.59,4.4],[-.1,1.52,4.23],[0,.86,.95],[0,.86,.95],45), acts: [A("mama12", -0.42, 0.95, 0.35, { face: "happy", pose: { armsUp: 0.25 } }), A("ben", .43, 1.1, -.5, { face: "smile" })], props: (_, t) => <><Zimmer15 /><RB a={[1.5, 0.08, 0.7]} p={[0, 0.62, 1.55]} c="#b97f4a" /><RB a={[1.3, 0.6, 0.5]} p={[0, 0.3, 1.5]} c="#8a5a33" /><Topf p={[0, 0.66, 1.55]} t={t} s={1.05} /></> });
U("kohl", w("suppe", 5), { ort: "zimmer", cam: C([.06,1.2,4.25],[.0,1.16,4.08],[-.02,.92,.2],[-.02,.92,.2],45), acts: [A("ben", -0.45, .85, 1.0, { pose: { armsUp: 0.5 }, face: "smile" })], props: (_, t) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={1.07} yaw={0.37} t={t} sitz={1} ruhe kopf={[0, 0.5]} /><Kohl p={[-0.12 + 0.05 * Math.sin(t * 9), 1.05, 0.75]} s={1.05} />{[...Array(9)].map((_, i) => <Kohl key={i} p={[0.95 + (i % 3) * 0.25, 0.13 + Math.floor(i / 3) * 0.2, 0.75]} />)}</> });
// próby
U("handy", v("handy").s, { ort: "zimmer", cam: C([.3,1.85,5.1],[.16,1.78,4.95],[-.1,.85,1.16],[-.1,.85,1.16],47), acts: [A("ben", -.6, .95, .47, { face: "evil", pose: { armsUp: 0.3 } })], props: (T, t) => { const u = kl((T - 0.35) / 0.7); return <><Zimmer15 /><Truhe p={[.12, 0, 1.22]} t={t} auf={1.12} /><group position={[.06, 1.46 - .75 * u * u, 1.47]} rotation={[0.3, 0.3 + u * 2, 0.2]}><Modell12 n="handy" s={.62} /></group></>; } });
U("huss", m(8), { ort: "zimmer", cam: C([.15,1.52,5.1],[-.1,1.47,5.2],[-.1,.85,1.1],[-.1,.85,1.1],47), acts: [A("ben", -.6, .95, .53, { spiel: "genervt" })], props: (_, t, f) => { const T = T0(f, m(8)), k = (T * 4.1) % 1; return <><Zimmer15 /><Truhe p={[.12, 0, 1.22]} t={t} auf={0.28 * Math.max(0, Math.sin(k * PI))} wackel={1} />{[0, 1, 2].map((i) => { const u = (T * 1.6 + i / 3) % 1; return <group key={i} scale={0.6 + 0.5 * u}><Schild p={[.02 + i * .3, (0.95 + u * 0.75) / (0.6 + 0.5 * u), 1.4]} w={0.62} h={0.24} text="HUSS!" bg="#e5262d" fg="#ffffff" rz={(i - 1) * -0.2} /></group>; })}</>; } });
U("heizung", v("heizung").s, { ort: "zimmer", cam: C([.12,1.14,4.35],[-.02,1.04,4.2],[-.04,.77,.61],[-.04,.77,.61],46), acts: [A("ben", -0.64, .95, 0.8, { spiel: "stolz" })], props: (_, t, f) => { const an = gl(T0(f, w("heizung", 6)) * 5); return <><Zimmer15 /><Heizung p={[0.15, 0, 0.2]} t={t} tanz={an} b={T0(f, ME[9].s) * 1.6} /><Mem15 n="kartoffel" p={[0.15, 0, 0.72]} s={1.08} t={t} {...tz("kartoffel", 9, f)} tanz={0.25 + 0.75 * an} /><Seil p={[0.15, 0.58, 0.6]} r={0.37} /></>; } });
U("heiztanz", m(9), { ort: "zimmer", cam: C([-.2,1.05,4.35],[.12,.98,4.2],[-.02,.79,.68],[-.02,.79,.68],47), acts: [A("ben", -0.6, 0.75, 0.7, { spiel: "genervt" })], props: (_, t, f) => { const b = T0(f, ME[9].s) * 1.6, x = 0.25 * Math.sin((b * PI) / 2); return <><Zimmer15 /><Heizung p={[0.04 + x, 0, 0.2]} t={t} tanz={1} b={b} /><Mem15 n="kartoffel" p={[0.04 + x, 0, 0.72]} s={1.1} t={t} {...tz("kartoffel", 9, f)} /><Seil p={[0.04 + x, 0.58, 0.6]} r={0.37} /><Noten12 p={[0.2, 1.3, 0.6]} t={t} beat={b} n={14} w={2.4} /></>; } });
U("karre", v("wald").s, { ort: "wald", cam: C([.54,1.27,5.08],[.23,1.21,4.85],[-.05,.92,.92],[-.05,.92,.92],47), acts: [A("ben", 0.95, 1.0, -PI / 2, { pose: { armsUp: 0.35, walk: 0.8 }, face: "grin", geh: { nach: [0.45, 1.0] } })], props: (T, t, f) => { const x = -0.35 - 0.32 * T; return <><Wald15 t={t} weg={0} /><Karre p={[x, 0, 1.0]} r={-PI / 2} weg={T * 0.32} /><Mem15 n="baum" p={[x - 0.05, 0.42, 1.0]} yaw={0.4} s={0.95} t={t} {...tz("baum", 10, f)} tanz={0.35} /></>; } });
U("waldweg", w("wald", 6), { ort: "wald", stoss: w("wald", 6) + 4, cam: C([.16,1.2,4.99],[-.19,1.13,4.79],[.06,1.05,.56],[.06,1.05,.56],49), acts: [A("ben", .58, 1.6, -0.4, { spiel: "schreck" })], props: (_, t, f) => <><Wald15 t={t} weg={T0(f, w("wald", 6) + 4)} /><Mem15 n="baum" p={[-.3, 0, 0.4]} s={1.4} t={t} {...tz("baum", 10, f)} /><Blitz T={T0(f, w("wald", 6) + 4)} p={[0, 0.8, 0.8]} s={2} /></> });
U("aufgabe", v("acht").s, { ort: "hof", L: 0, R: 14, cam: C([.28,1.17,6.09],[0,1.18,5.87],[0,2.52,-1.14],[0,2.52,-1.14],56), acts: [A("ben", -0.55, 2.4, 2.6, { spiel: "idee" })], props: (_, t, f) => <><Schild p={[.2, 1.72, 1.1]} w={1.37} h={0.52} text={f < w("acht", 8) ? "5 + 3 = ?" : "5 + 3 = 8"} bg="#1f6a48" fg="#f8fff4" stiel={1.4} /><Riese p={[0, 0, -5.2]} s={4.7} f={f} t={t} tanz={false} /></> });
U("weint", w("acht", 11), { ort: "hof", L: 0, R: 14, cam: C([.68,2.85,5.1],[-.13,2.98,4.6],[0,3.55,-5.2],[0,3.55,-5.2],54), props: (_, t, f) => <><Riese p={[0, 0, -5.2]} s={4.7} f={f} t={t} tanz={false} wein={gl(T0(f, w("acht", 11)) * 4)} />{[-1, 1].map((q) => [0, 1, 2].map((i) => { const u = (t * 0.7 + i / 3 + (q > 0 ? 0.17 : 0)) % 1; return <group key={q + "" + i} position={[q * .58, 5.0 - u * u * 3.6, -3.75 + 0.5 * u]}><Modell12 n="traene" s={1.25} /></group>; }))}</> });
// odliczanie: noc, cisza, wszyscy memy stoją nieruchomo
U("zehn", v("zehn").s, { ort: "strasse", L: 0, R: 12, cam: C([.1,1.29,5.48],[-.05,1.22,5.29],[0,1.04,1.5],[0,1.04,1.5],46), acts: [A("ben", 0, 2.2, 0, { spiel: "schleichen" })], props: (_, t, f) => <><Uhr15 p={[0, 1.89, .68]} s={.88} text={`23:59:5${Math.min(6, Math.floor(7*(f-v("zehn").s)/(v("drei").s-v("zehn").s)))}`} />{EINWOHNER.slice(3, 7).map((e, i) => null)}</> });
U("boom0", w("zehn", 3), { ort: "strasse", L: 0, cam: C([.19,1.16,4.63],[.03,1.11,4.44],[-.04,.85,1.45],[-.04,.85,1.45],46), acts: [A("ben", .16, 1.7, 0, { spiel: "stolz" }), A("line15", -0.56, 1.0, 0.4, { spiel: "freude", tag: [line.name, line.nr] })], props: () => null });
U("drei", v("drei").s, { ort: "strasse", L: 0, cam: C([.07,1.15,4.46],[-.06,1.12,4.28],[0,.94,1.45],[0,.94,1.45],46), acts: [A("ben", 0, 1.6, 0, { face: "grin", pose: { armsUp: 0.5 } })], props: (_, t, f) => <Uhr15 p={[0, 1.77, .97]} s={.62} text={f < w("drei", 1) ? "3" : "2"} /> });
const Wellen: React.FC<{ T: number; p: V3 }> = ({ T, p }) => <>{[0, 1, 2].map((i) => { const u = (T * 1.5 + i / 3) % 1; return <mesh key={i} position={[p[0], p[1], p[2] + 0.02 * i]} scale={0.15 + u * 0.75}><torusGeometry args={[1, 0.035, 12, 60]} /><meshBasicMaterial color="#b7f25a" transparent opacity={0.85 * (1 - u)} toneMapped={false} depthWrite={false} /></mesh>; })}</>;
U("bauch", v("bauch").s, { ort: "strasse", L: 0, cam: C([-.03,.98,4.15],[.07,.92,3.97],[0,.76,1.55],[0,.76,1.55],46), acts: [A("ben", 0, 1.6, 0, { spiel: "schreck" })], props: () => null });
U("knurr", ME[12].s, { ort: "strasse", L: 0, stoss: ME[12].s + 20, cam: C([.07,.94,3.99],[.02,1.05,4.32],[0,.76,1.53],[0,.76,1.53],46), acts: [A("ben", 0, 1.6, 0, { spiel: "angst", s: 1 })], props: (_, t, f) => <Wellen T={T0(f, ME[12].s)} p={[0, 0.62, 1.95]} /> });
U("eins", v("eins").s, { ort: "strasse", L: 0, stoss: ME[13].s, cam: C([.04,1.12,4.42],[-.05,1.12,4.56],[0,.97,1.55],[0,.97,1.55],46), acts: [A("ben", 0, 1.6, 0, { spiel: "schreck" })], props: (_, t, f) => <><Uhr15 p={[0, 1.8, .91]} s={.75} text="00:00" /><Blitz T={T0(f, ME[13].s)} p={[0, 0.9, 1.2]} s={1.4} /></> });
// sława
U("welt", v("welt").s, { ort: "strasse", R: 12, cam: C([.04,1.03,5.94],[-.15,1.07,5.69],[0,1.29,.75],[0,1.29,.75],51), acts: [A("ben", 0, 2.4, 0, { spiel: "schreck" }), ...[-1.5, -0.8, 0.8, 1.5].map((x, i) => EW(20 + i, x, 1.4 - (i % 2) * 0.4, -x * 0.25, { spiel: "sieg", ab: i * 0.08 }))], props: (_, t, f) => { const u = kl(T0(f, v("welt").s) / 2.6); return <><Uhr15 p={[0, 2.65, -.19]} s={1.75} an="#ffe03a" text={Math.round(900e6 * u ** 3).toLocaleString("de-DE")} /><Crowd guys={leute(40, -4, 4, -3.5, 0.2, "cheer")} t={t} faces={["happy", "grin"]} /></>; } });
U("schule", v("schule").s, { ort: "hof", R: 15, capY: .58, cam: C([.37,.86,6.97],[.05,.94,6.62],[0,3.04,-2],[0,3.04,-2],58), acts: [A("ben", 0, 3.6, 0, { spiel: "schreck" })], props: (_, t, f) => <><Riese p={[0, 0, -5]} s={5} f={f} t={t} i={14} /><Crowd guys={leute(18, -4, 4, -0.4, 1.6, "dance")} t={t} faces={["happy"]} /></> });
U("truemmer", w("schule", 6), { ort: "wiese", R: 15, stoss: w("schule", 6) + 3, cam: C([-.42,.91,7.19],[.28,1.07,6.76],[0,3.06,-2],[0,3.06,-2],58), acts: [A("ben", 0, 3.7, 0, { spiel: "sieg" }), A("lehrer11", -1.35, 2.9, 0.4, { spiel: "schreck" }), EW(24, 1.35, 2.9, -0.4, { spiel: "sieg", ab: 0.1 })], props: (_, t, f) => <><Riese p={[0, 0, -4.6]} s={5} f={f} t={t} i={14} /><Blitz T={T0(f, w("schule", 6) + 3)} p={[0, 0.8, -1.5]} s={3} /><Mem15 n="kartoffel" p={[-2.1, 0, 1.4]} yaw={0.3} s={1.2} t={t} {...tz("kartoffel", 14, f)} b={T0(f, ME[14].s) * 1.8} /><Mem15 n="baum" p={[2.2, 0, 1.0]} yaw={-0.3} s={1.6} t={t} {...tz("baum", 14, f)} b={T0(f, ME[14].s) * 1.8} /></> });
// brat
const Patrick2: React.FC<{ t: number; yaw: number; kopf?: number }> = ({ t, yaw, kopf = 0.5 }) => <><Zimmer15 /><Sofa15 p={[0, 0, -0.35]} /><Mem15 n="patrick" p={[0, 0.42, -0.1]} s={1.05} yaw={yaw} t={t} sitz={1} ruhe kopf={[0, kopf]} /></>;
U("und", v("und").s, { ort: "zimmer", cam: C([.0,1.2,4.2],[-.1,1.16,4.05],[-.18,.92,.2],[-.18,.92,.2],45), acts: [A("ben", -.56, .85, .89, { pose: { wave: 0.9 } })], props: (_, t) => <Patrick2 t={t} yaw={.96} /> });
U("umdreh", v("umdreh").s, { ort: "zimmer", cam: C([.1,1.16,2.98],[-.08,1.11,2.77],[0,.94,0],[0,.94,0],45), props: (_, t, f) => { const k = gl(T0(f, w("umdreh", 3)) / 1.0); return <Patrick2 t={t} yaw={.96 * (1 - k)} kopf={0.5 * (1 - k)} />; } });
U("ptanz", ME[16].s, { ort: "strasse", R: 13, stoss: ME[16].s + 2, cam: C([.23,1,5.89],[-.2,1.03,5.57],[0,1.12,1.62],[0,1.12,1.62],49), acts: [A("ben", -.7, 1.7, 0.3, { spiel: "sieg" }), A("line15", .72, 1.6, -0.3, { spiel: "sieg", ab: 0.1, tag: [line.name, line.nr] })], props: (_, t, f) => { const b = T0(f, ME[16].s) * TAKT.patrick; return <><Mem15 n="patrick" p={[0, 0, 2.2]} s={1.15} t={t} spin tanz={1} b={b} /><Mem15 n="kartoffel" p={[-1.75, 0, 0.6]} yaw={0.2} s={1.2} t={t} tanz={1} b={b} /><Mem15 n="baum" p={[1.8, 0, 0.4]} yaw={-0.2} s={1.6} t={t} tanz={1} b={b} /><Mem15 n="tungtung" p={[0, 0, -9]} s={4.25} t={t} tanz={1} b={b} /><Crowd guys={leute(30, -4, 4, -3.4, -0.6, "dance")} t={t} faces={["happy", "grin"]} /></>; } });
U("du", v("du").s, { ort: "strasse", cam: C([.13,1.13,5.45],[-.04,1.12,5.3],[0,.92,1.35],[0,.92,1.35],46), acts: [A("ben", -0.36, 1.9, 0.1, { face: "smug", pose: { point: 1 } })], props: (_, t) => <><Mem15 n="patrick" p={[.46, 0, 1.6]} s={1.05} yaw={-0.15} t={t} ruhe /><Schild p={[0, 1.65, .68]} w={1.47} h={.38} text="FREI – DU?" bg="#ffd23a" fg="#17131a" /></> });
U("ende", v("ende").s, { ort: "strasse", stoss: ME[17].s, cam: C([.07,1.12,4.03],[-.06,1.07,3.84],[0,.79,1.06],[0,.79,1.06],45), props: (_, t) => <Mem15 n="patrick" p={[0, 0, 1.1]} s={1.05} t={t} ruhe /> });
// Second angles preserve the same global dance beat.
const angle15 = (from:string,id:string,frame:number,cam:CamF,acts?:Act15[]) => {
  const shot=O.find(o=>o.id===from)!;
  U(id,frame,{...shot.S,cam,stoss:frame,...(acts?{acts}:{})});
};
angle15("abend","papaSolo",m(1),C([-.3,.96,4.27],[.32,.91,4.13],[.09,.80,1],[.09,.80,1],47),[A("lehrer11",-1.0,.75,.5,{spiel:"sieg",face:"grin"}),A("mama12",.92,.5,-.5,{spiel:"sieg",ab:.12}),A("oma8",-.62,.1,.4,{spiel:"sieg",ab:.06})]);
angle15("tanz67","haende67",m(3)+Math.round(4*60/TAKT.tungtung),C([1.05,2.4,6.1],[-.7,2.52,5.77],[0,3.83,-4.7],[0,3.83,-4.7],53));
angle15("ptanz","patrickSolo",m(16)+Math.round(4*60/TAKT.patrick),C([-.19,1.04,5.62],[.22,1.01,5.36],[0,.87,2.11],[0,.87,2.11],48));
O.sort((x,y)=>x.ab-y.ab);
export const SHOT15 = O.map((o, i) => ({ id: o.id, s: o.ab, e: O[i + 1]?.ab ?? TL.frames, S: o.S }));
SHOT15.forEach((s, i) => { const d = (s.e - s.s) / 60; if (d < 0.35 || d > 3.7) throw new Error(`ujęcie ${s.id}: ${d.toFixed(2)} s (0,35–3,7)`); });
export { Klasse12 };
const TANZ15: Record<string, Mem> = { papafrita: "kartoffel", tanni: "baum", sixseven_tanz: "tungtung", patrick_tanz: "patrick" };
/** mem w tej klatce: b = numer taktu (tylko piosenki), T = sekundy od początku */
export const memJetzt = (f: number) => { const q = ME.find((x) => f >= x.s && f < x.e); if (!q) return null; const d = TANZ15[q.name], T = (f - q.s) / 60; return { name: q.name, T, b: d ? T * TAKT[d] : -1 }; };
const BUNT = ["#ff3d7f", "#ffd23a", "#2bd4ff", "#7dff4a", "#b45cff"];
/** kolorowe światła w takcie i konfetti wokół punktu patrzenia */
export const Show15: React.FC<{ f: number; c: V3; R: number }> = ({ f, c, R }) => { const q = memJetzt(f); if (!q || q.b < 0) return null; const n = Math.floor(q.b), z = Math.exp(-(q.b - n) * 3.2), B = Math.min(2.6, R / 5);
  return <>{[-1, 1].map((x, i) => <pointLight key={x} position={[c[0] + x * 1.7 * B, 2.3 * B, c[2] + 1.3 * B]} color={BUNT[(n + i * 2) % 5]} intensity={(5 + 13 * z) * B} distance={8 * B} />)}
    {[...Array(54)].map((_, i) => { const y = 2.9 - ((q.T * (0.75 + rnd(i, 1) * 0.5) + rnd(i, 90) * 2.9) % 2.9), a = q.T * (3 + rnd(i, 7) * 5) + i; return <mesh key={i} position={[c[0] + (rnd(i, 31) - 0.5) * 3.6 * B + 0.09 * Math.sin(a), y * B, c[2] - 0.9 + rnd(i, 63) * 1.7]} rotation={[a, a * 0.7, i]}><boxGeometry args={[0.055 * B, 0.09 * B, 0.006]} /><meshStandardMaterial color={BUNT[i % 5]} roughness={0.5} /></mesh>; })}</>; };
