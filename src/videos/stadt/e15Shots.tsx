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
U("hook", 0, { ort: "strasse", R: 13, capY: 0.8, cam: C([0.25, 0.75, 6.4], [0, 0.95, 5.7], [0, 2.55, 0], [0, 2.45, 0], 62), acts: [A("ben", 0, 3.0, 0, { spiel: "schreck" })], props: (_, t, f) => <><Riese p={[0, 0, -10.6]} s={8} f={f} t={t} /><Mem15 n="patrick" p={[-.92, 0, 1.85]} yaw={0.25} s={1.05} t={t} ruhe /><Mem15 n="kartoffel" p={[.9, 0, 1.9]} yaw={-0.25} s={1.05} t={t} {...tz("kartoffel", 1, f)} /><Mem15 n="baum" p={[1.5, 0, -.3]} yaw={-0.2} s={1.5} t={t} {...tz("baum", 2, f)} /></> });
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
U("torte", w("regel", 4), { ort: "hof", cam: C([.14, 1.15, 5.34], [-.09, 1.02, 4.77], [0, 1.02, 1.16], [0, .93, 1.2], 46),
  stoss:switchAt,capY:.815, acts: [
    EW(12,-.79,.76,.53,{spiel:"schreck",ab:.72}),
    EW(14,.79,.76,-.53,{spiel:"schreck",ab:.73}),
    A("kumpel8",0,1.05,0,{spiel:"freude",bisFrame:switchAt})],
  props:(_,t,f)=>{const T=(f-switchAt)/60;return <>
    <Schild p={[0,1.94,.08]} w={1.86} h={.39} text="ALLES GUTE ZUM 10.!" bg="#ffd23a" fg="#17131a"/>
    <Torte T={T} t={t}/>
    {T>=0&&<Mem15 n="kartoffel" p={[0,0,1.05]} s={.81+.22*gl(T*5)+.1*Math.sin(T*21)*Math.exp(-T*5)} t={t} {...tz("kartoffel",1,f)}/>}
    <Blitz T={T} p={[0,1,1.3]}/></>;}
});
// „das Letzte, was du vor Mitternacht hörst”: noc, zegar, coś dudni za rogiem
U("nacht", v("letzte").s, { ort: "strasse", L: 0, cam: C([0.2, 1.2, 4.7], [0, 1.15, 4.1], [0, 1.25, 1.4], [0, 1.25, 1.4], 46), acts: [A("kumpel8", 0, 1.6, 0, { spiel: "angst" })], props: (_, t, f) => <><Uhr15 p={[0, 2.08, 1.2]} s={0.85} text="23:59" /><Riese p={[0, 0, -12.8]} s={8} f={f} t={t} /></> });
// Papa
U("papa", v("papa").s, { ort: "zimmer", cam: C([-0.3, 1.1, 3.9], [0, 1.0, 3.4], [0.1, 0.78, 0.2], [0.1, 0.75, 0.2], 48), acts: [A("mama12", -0.95, 0.75, 0.7, { face: "shock", spiel: "schreck", ab: 0.9 })], props: (_, t, f) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.45]} /><Mem15 n="kartoffel" p={[0.3, 0, 0.75]} s={1.12} t={t} {...tz("kartoffel", 1, f)} /><Noten12 p={[0.3, 1.2, 0.5]} t={t} beat={T0(f, ME[1].s) * 1.6} n={10} w={1.8} /></> });
U("abend", w("papa", 9), { ort: "klasse", tafel: "ELTERNABEND", cam: C([0.35, 1.2, 4.2], [0, 1.05, 3.4], [0, 0.9, 0.7], [0, 0.85, 0.9], 48), acts: [A("lehrer11", -1.0, 0.5, 0.6, { face: "shock" }), A("mama12", 1.0, 0.7, -0.6, { spiel: "genervt" }), A("oma8", -0.7, 1.7, 0.4, { face: "happy", spiel: "freude" })], props: (_, t, f) => <><Mem15 n="kartoffel" p={[0.12, 0, 1.1]} s={1.15} t={t} {...tz("kartoffel", 1, f)} /><Noten12 p={[0, 1.3, 0.8]} t={t} beat={T0(f, ME[1].s) * 1.6} n={12} w={2.2} /></> });
// Opa
U("opa", v("opa").s, { ort: "zimmer", stoss: w("opa", 4), cam: C([0.3, 1.05, 4.1], [0, 1.15, 3.7], [0, 0.95, 0], [0, 1.0, 0], 50), acts: [A("ben", -0.85, 1.35, 0.6, { spiel: "schreck", ab: 0.8 }), A("oma8", 0.98, 1.2, -0.6, { spiel: "genervt" })], props: (_, t, f) => <><Zimmer15 /><Mem15 n="baum" p={[0.05, 0, 0.1]} s={1.32} t={t} {...tz("baum", 2, f)} /><Blitz T={T0(f, w("opa", 4))} p={[0, 1.7, 0]} /></> });
U("draussen", w("opa", 5), { ort: "strasse", L: 0, stoss: m(2) + 8, cam: C([-0.3, 0.95, 5.6], [0, 1.1, 4.8], [0, 1.35, 0.5], [0, 1.4, 0.5], 52), acts: [EW(3, -1.45, 1.5, 0.5, { spiel: "schreck", ab: 0.9 }), EW(5, 1.5, 1.5, -0.5, { spiel: "schreck", ab: 1 })], props: (_, t, f) => <><Mem15 n="baum" p={[0, 0, 0.6]} s={1.9} t={t} {...tz("baum", 2, f)} />{[0, 45, 90].map((d) => <Blitz key={d} T={T0(f, m(2) + 8 + d * 0.75)} p={[d % 2 ? 1 : -1, 0.6, 0.8]} s={1.1} />)}</> });
// Mathelehrer
U("mathe", v("mathe").s, { ort: "hof", R: 14, cam: C([0.4, 0.55, 5.6], [0, 0.6, 5.0], [0, 2.5, -1], [0, 3.1, -1], 62), acts: [A("ben", -0.55, 2.6, 0.3, { spiel: "angst" }), A("kumpel8", 0.6, 2.5, -0.3, { spiel: "angst" })], props: (_, t, f) => <Riese p={[0, 0, -5.4]} s={4.9} f={f} t={t} tanz={false} /> });
U("sixseven", w("mathe", 7), { ort: "hof", R: 14, cam: C([-0.9, 1.6, 4.4], [-0.3, 1.9, 3.6], [0.1, 3.6, -3], [0, 3.8, -3], 60), props: (_, t, f) => <><Schild p={[0, 1.25, 0.4]} w={2.4} h={0.8} text={f < w("mathe", 10) ? "1 + 1 = ?" : "1 + 1 = 67"} bg="#1f6a48" fg="#f8fff4" /><Riese p={[0, 0, -4.6]} s={4.2} f={f} t={t} /></> });
U("tanz67", m(3), { ort: "hof", R: 14, stoss: m(3) + 33, cam: C([0.6, 0.6, 7.4], [-0.4, 0.8, 6.6], [0, 3.2, -2], [0, 3.1, -2], 60), acts: [A("ben", 0, 3.6, 0, { spiel: "genervt" }), EW(7, -1.2, 2.6, 0.2, { spiel: "sieg" }), EW(8, 1.2, 2.6, -0.2, { spiel: "sieg", ab: 0.1 })], props: (_, t, f) => <><Crowd guys={leute(26, -4.2, 4.2, -0.6, 1.8, "cheer")} t={t} faces={["happy", "grin"]} /><Riese p={[0, 0, -5.6]} s={5} f={f} t={t} /></> });
// Patrick
U("bruder", v("bruder").s, { ort: "zimmer", cam: C([0.35, 1.1, 3.8], [0.1, 1.05, 3.2], [0.15, 0.85, 0], [0.1, 0.85, 0], 46), acts: [A("ben", -0.85, 1.1, 1.0, { pose: { wave: 0.9 } })], props: (_, t) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={0.98} yaw={0.7} t={t} sitz={1} ruhe kopf={[0, 0.5]} /></> });
U("woche", w("bruder", 8), { ort: "zimmer", cam: C([-0.2, 1.2, 3.4], [0, 1.1, 2.9], [0.1, 0.95, 0], [0.1, 0.95, 0], 46), acts: [A("mama12", -0.8, 0.85, 1.0, { spiel: "flehen" })], props: (_, t, f) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={0.98} yaw={0.7} t={t} sitz={1} ruhe kopf={[0, 0.5]} /><Schild p={[-0.55, 1.78, -0.6]} w={0.95} h={0.36} text={`WOCHE ${1 + Math.min(2, Math.floor(T0(f, w("bruder", 8)) / 0.5))}`} bg="#ffd23a" fg="#17131a" /></> });
U("ruf", m(4), { ort: "zimmer", cam: C([0.75, 1.12, 2.2], [0.6, 1.12, 1.75], [0.35, 1.18, 0], [0.35, 1.2, 0], 44), props: (_, t) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={0.98} yaw={0.7} t={t} sitz={1} ruhe kopf={[0, 0.5]} /></> });
U("ruf2", m(5), { ort: "zimmer", stoss: m(5) + 6, cam: C([0, 1.25, 4.3], [0, 1.2, 3.8], [0, 0.95, 0], [0, 0.95, 0], 50), acts: [A("ben", -0.75, 0.9, 1.1, { pose: { armsUp: 0.6 }, face: "angry" }), A("mama12", 1.25, 0.8, -1.0, { pose: { armsUp: 0.6 } }), A("oma8", -1.2, 1.7, 0.7, { pose: { armsUp: 0.8 } })], props: (_, t) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={0.98} yaw={0.7} t={t} sitz={1} ruhe kopf={[0, 0.5]} /></> });
// Ben
U("ben", v("ben").s, { ort: "strasse", L: 0, cam: C([0.12, 1.15, 3.9], [0, 1.12, 3.3], [0, 1.0, 1.4], [0, 1.0, 1.4], 44), acts: [A("ben", 0, 1.6, 0, { spiel: "stolz" })], props: () => <Uhr15 p={[0, 1.98, 0.9]} s={0.8} text="22:15" /> });
U("normal", w("ben", 7), { ort: "strasse", L: 0, cam: C([0.1, 1.0, 5.2], [0, 1.0, 4.6], [0, 1.0, 1.4], [0, 1.0, 1.4], 48), acts: [A("ben", 0, 2.0, 0, { spiel: "flehen" })], props: (_, t, f) => <><Mem15 n="kartoffel" p={[-1.1, 0, 1.0]} yaw={0.3} s={1.1} t={t} {...tz("kartoffel", 1, f)} /><Mem15 n="baum" p={[1.15, 0, 0.8]} yaw={-0.3} s={1.35} t={t} {...tz("baum", 2, f)} /><Riese p={[0, 0, -12.8]} s={8} f={f} t={t} /></> });
U("still", v("still").s, { ort: "strasse", L: 0, cam: C([0, 1.15, 3.4], [0, 1.15, 2.9], [0, 1.0, 1.4], [0, 1.02, 1.4], 42), acts: [A("ben", 0, 1.6, 0, { spiel: "schleichen" })], props: () => null });
U("line", v("line").s, { ort: "strasse", cam: C([-0.2, 1.05, 4.5], [0, 1.05, 3.9], [0, 0.95, 1.2], [0, 0.95, 1.2], 46), acts: [A("line15", 0, 1.6, 0, { spiel: "freude", tag: ["LINE", 139] })], props: () => <><group position={[0.62, 0, 1.55]}><Modell12 n="koffer" s={1.1} /></group><Schild p={[-0.95, 1.2, 0.7]} w={0.85} h={0.5} text="RUHIGE|LAGE!" bg="#ffffff" fg="#1f6a48" stiel={0.95} /></> });
U("line2", m(6), { ort: "strasse", stoss: m(6) + 5, cam: C([0, 0.95, 4.7], [0, 1.05, 4.3], [0, 1.25, 0.8], [0, 1.25, 0.8], 52), acts: [A("line15", 0, 2.1, 0, { spiel: "schreck", tag: ["LINE", 139] })], props: (_, t, f) => <><Mem15 n="baum" p={[0, Math.max(0, 2.4 * (1 - T0(f, m(6)) * 9)), 0.2]} s={2.0} t={t} {...tz("baum", 6, f)} /><Blitz T={T0(f, m(6) + 6)} p={[-0.9, 0.4, 0.9]} s={1.2} /><Blitz T={T0(f, m(6) + 42)} p={[0.9, 0.5, 0.9]} s={1.2} /></> });
// Kohlsuppe
U("suppe", v("suppe").s, { ort: "zimmer", cam: C([0.2, 1.3, 3.5], [0, 1.2, 3.0], [0, 0.95, 0.9], [0, 0.95, 0.9], 46), acts: [A("mama12", -0.42, 0.95, 0.35, { face: "happy", pose: { armsUp: 0.25 } }), A("ben", 0.62, 1.1, -0.5, { face: "smile" })], props: (_, t) => <><Zimmer15 /><RB a={[1.5, 0.08, 0.7]} p={[0, 0.62, 1.55]} c="#b97f4a" /><RB a={[1.3, 0.6, 0.5]} p={[0, 0.3, 1.5]} c="#8a5a33" /><Topf p={[0, 0.66, 1.55]} t={t} s={1.05} /></> });
U("kohl", w("suppe", 5), { ort: "zimmer", cam: C([0.55, 1.15, 2.9], [0.4, 1.12, 2.4], [0.1, 0.98, 0.1], [0.1, 1.0, 0.1], 46), acts: [A("ben", -0.75, 1.0, 1.0, { pose: { armsUp: 0.5 }, face: "smile" })], props: (_, t) => <><Zimmer15 /><Sofa15 p={[0.35, 0, -0.35]} /><Mem15 n="patrick" p={[0.35, 0.42, -0.1]} s={0.98} yaw={0.7} t={t} sitz={1} ruhe kopf={[0, 0.5]} /><Kohl p={[-0.12 + 0.05 * Math.sin(t * 9), 1.05, 0.75]} s={1.3} />{[...Array(9)].map((_, i) => <Kohl key={i} p={[0.95 + (i % 3) * 0.25, 0.13 + Math.floor(i / 3) * 0.2, 0.75]} />)}</> });
// próby
U("handy", v("handy").s, { ort: "zimmer", cam: C([0.2, 1.35, 3.7], [0, 1.25, 3.2], [0, 0.85, 0.9], [0, 0.8, 0.9], 46), acts: [A("ben", -0.15, 0.75, 0.1, { face: "evil", pose: { armsUp: 0.3 } })], props: (T, t) => { const u = kl((T - 0.35) / 0.7); return <><Zimmer15 /><Truhe p={[0, 0, 1.35]} t={t} auf={1.35} /><group position={[0.15, 1.35 - 0.62 * u * u, 1.35]} rotation={[0.3, 0.3 + u * 2, 0.2]}><Modell12 n="handy" s={1.1} /></group></>; } });
U("huss", m(8), { ort: "zimmer", cam: C([-0.15, 1.05, 3.5], [0, 1.0, 3.0], [0, 0.62, 0.9], [0, 0.62, 0.9], 46), acts: [A("ben", 0, 0.72, 0, { spiel: "genervt" })], props: (_, t, f) => { const T = T0(f, m(8)), k = (T * 4.1) % 1; return <><Zimmer15 /><Truhe p={[0, 0, 1.35]} t={t} auf={0.28 * Math.max(0, Math.sin(k * PI))} wackel={1} />{[0, 1, 2].map((i) => { const u = (T * 1.6 + i / 3) % 1; return <group key={i} scale={0.6 + 0.5 * u}><Schild p={[(i - 1) * 0.75, (0.95 + u * 0.75) / (0.6 + 0.5 * u), 1.4]} w={0.62} h={0.24} text="HUSS!" bg="#e5262d" fg="#ffffff" rz={(i - 1) * -0.2} /></group>; })}</>; } });
U("heizung", v("heizung").s, { ort: "zimmer", cam: C([0.25, 1.05, 3.8], [0, 1.0, 3.3], [0, 0.72, 0.5], [0, 0.72, 0.5], 46), acts: [A("ben", -0.98, 1.1, 0.8, { spiel: "stolz" })], props: (_, t, f) => { const an = gl(T0(f, w("heizung", 6)) * 5); return <><Zimmer15 /><Heizung p={[0.15, 0, 0.2]} t={t} tanz={an} b={T0(f, ME[9].s) * 1.6} /><Mem15 n="kartoffel" p={[0.15, 0, 0.72]} s={1.08} t={t} {...tz("kartoffel", 9, f)} tanz={0.25 + 0.75 * an} /><Seil p={[0.15, 0.58, 0.6]} r={0.37} /></>; } });
U("heiztanz", m(9), { ort: "zimmer", cam: C([-0.4, 0.9, 3.6], [0.2, 0.95, 3.2], [0.1, 0.75, 0.5], [0.1, 0.75, 0.5], 50), acts: [A("ben", -0.95, 0.9, 0.7, { spiel: "genervt" })], props: (_, t, f) => { const b = T0(f, ME[9].s) * 1.6, x = 0.25 * Math.sin((b * PI) / 2); return <><Zimmer15 /><Heizung p={[0.2 + x, 0, 0.2]} t={t} tanz={1} b={b} /><Mem15 n="kartoffel" p={[0.2 + x, 0, 0.72]} s={1.1} t={t} {...tz("kartoffel", 9, f)} /><Seil p={[0.2 + x, 0.58, 0.6]} r={0.37} /><Noten12 p={[0.2, 1.3, 0.6]} t={t} beat={b} n={14} w={2.4} /></>; } });
U("karre", v("wald").s, { ort: "wald", cam: C([1.1, 1.1, 4.3], [0.6, 1.05, 4.0], [0, 0.95, 0.9], [-0.2, 0.95, 0.9], 48), acts: [A("ben", 0.95, 1.0, -PI / 2, { pose: { armsUp: 0.35, walk: 0.8 }, face: "grin", geh: { nach: [0.45, 1.0] } })], props: (T, t, f) => { const x = -0.35 - 0.32 * T; return <><Wald15 t={t} weg={0} /><Karre p={[x, 0, 1.0]} r={-PI / 2} weg={T * 0.32} /><Mem15 n="baum" p={[x - 0.05, 0.42, 1.0]} yaw={0.4} s={0.95} t={t} {...tz("baum", 10, f)} tanz={0.35} /></>; } });
U("waldweg", w("wald", 6), { ort: "wald", stoss: w("wald", 6) + 4, cam: C([0, 1.1, 6.0], [0, 1.25, 5.4], [0, 1.4, 0], [0, 1.3, 0], 54), acts: [A("ben", 1.05, 2.0, -0.4, { spiel: "schreck" })], props: (_, t, f) => <><Wald15 t={t} weg={T0(f, w("wald", 6) + 4)} /><Mem15 n="baum" p={[0, 0, 0.6]} s={1.5} t={t} {...tz("baum", 10, f)} /><Blitz T={T0(f, w("wald", 6) + 4)} p={[0, 0.8, 0.8]} s={2} /></> });
U("aufgabe", v("acht").s, { ort: "hof", L: 0, R: 14, cam: C([0.3, 0.9, 5.4], [0, 1.0, 4.8], [0, 2.7, -1], [0, 2.9, -1], 62), acts: [A("ben", -0.75, 2.4, 2.6, { spiel: "idee" })], props: (_, t, f) => <><Schild p={[0.35, 1.0, 1.4]} w={1.7} h={0.62} text={f < w("acht", 8) ? "5 + 3 = ?" : "5 + 3 = 8"} bg="#1f6a48" fg="#f8fff4" stiel={0.7} /><Riese p={[0, 0, -5.2]} s={4.7} f={f} t={t} tanz={false} /></> });
U("weint", w("acht", 11), { ort: "hof", L: 0, R: 14, cam: C([0.5, 3.6, 2.4], [0.2, 3.9, 1.7], [0, 4.3, -4.5], [0, 4.35, -4.5], 48), props: (_, t, f) => <><Riese p={[0, 0, -5.2]} s={4.7} f={f} t={t} tanz={false} wein={gl(T0(f, w("acht", 11)) * 4)} />{[-1, 1].map((q) => [0, 1, 2].map((i) => { const u = (t * 0.7 + i / 3 + (q > 0 ? 0.17 : 0)) % 1; return <group key={q + "" + i} position={[q * 0.36, 4.35 - u * u * 3.6, -3.75 + 0.5 * u]}><Modell12 n="traene" s={2.6} /></group>; }))}</> });
// odliczanie: noc, cisza, wszyscy memy stoją nieruchomo
U("zehn", v("zehn").s, { ort: "strasse", L: 0, R: 12, cam: C([0, 1.5, 6.6], [0, 1.3, 5.6], [0, 1.25, 0.8], [0, 1.2, 0.8], 50), acts: [A("ben", 0, 2.2, 0, { spiel: "schleichen" })], props: (_, t, f) => <><Uhr15 p={[0, 2.5, 0.4]} s={1.15} text={`23:59:5${Math.min(6, Math.floor(7*(f-v("zehn").s)/(v("drei").s-v("zehn").s)))}`} />{EINWOHNER.slice(3, 7).map((e, i) => null)}</> });
U("boom0", w("zehn", 3), { ort: "strasse", L: 0, cam: C([0.6, 1.1, 3.8], [0.3, 1.1, 3.3], [0, 1.0, 1.4], [0, 1.0, 1.4], 44), acts: [A("ben", 0, 1.7, 0, { spiel: "stolz" }), A("line15", -0.95, 1.0, 0.4, { spiel: "freude", tag: ["LINE", 139] })], props: () => null });
U("drei", v("drei").s, { ort: "strasse", L: 0, cam: C([0, 1.2, 3.0], [0, 1.2, 2.5], [0, 1.08, 1.4], [0, 1.08, 1.4], 40), acts: [A("ben", 0, 1.6, 0, { face: "grin", pose: { armsUp: 0.5 } })], props: (_, t, f) => <Uhr15 p={[0, 1.95, 0.9]} s={0.72} text={f < w("drei", 1) ? "3" : "2"} /> });
const Wellen: React.FC<{ T: number; p: V3 }> = ({ T, p }) => <>{[0, 1, 2].map((i) => { const u = (T * 1.5 + i / 3) % 1; return <mesh key={i} position={[p[0], p[1], p[2] + 0.02 * i]} scale={0.15 + u * 0.75}><torusGeometry args={[1, 0.035, 12, 60]} /><meshBasicMaterial color="#b7f25a" transparent opacity={0.85 * (1 - u)} toneMapped={false} depthWrite={false} /></mesh>; })}</>;
U("bauch", v("bauch").s, { ort: "strasse", L: 0, cam: C([0, 0.95, 3.1], [0, 0.8, 2.35], [0, 0.78, 1.4], [0, 0.66, 1.4], 40), acts: [A("ben", 0, 1.6, 0, { spiel: "schreck" })], props: () => null });
U("knurr", ME[12].s, { ort: "strasse", L: 0, stoss: ME[12].s + 20, cam: C([0, 0.85, 3.4], [0, 1.0, 4.2], [0, 0.75, 1.4], [0, 0.95, 1.4], 44), acts: [A("ben", 0, 1.6, 0, { spiel: "angst", s: 1 })], props: (_, t, f) => <Wellen T={T0(f, ME[12].s)} p={[0, 0.62, 1.95]} /> });
U("eins", v("eins").s, { ort: "strasse", L: 0, stoss: ME[13].s, cam: C([0, 1.15, 4.6], [0, 1.1, 3.2], [0, 1.1, 1.4], [0, 1.0, 1.4], 48), acts: [A("ben", 0, 1.6, 0, { spiel: "schreck" })], props: (_, t, f) => <><Uhr15 p={[0, 2.05, 0.9]} s={0.95} text="00:00" /><Blitz T={T0(f, ME[13].s)} p={[0, 0.9, 1.2]} s={1.4} /></> });
// sława
U("welt", v("welt").s, { ort: "strasse", R: 12, cam: C([0, 1.0, 6.2], [0, 1.15, 5.4], [0, 1.6, 0], [0, 1.6, 0], 54), acts: [A("ben", 0, 2.4, 0, { spiel: "schreck" }), ...[-1.5, -0.8, 0.8, 1.5].map((x, i) => EW(20 + i, x, 1.4 - (i % 2) * 0.4, -x * 0.25, { spiel: "sieg", ab: i * 0.08 }))], props: (_, t, f) => { const u = kl(T0(f, v("welt").s) / 2.6); return <><Uhr15 p={[0, 2.95, -0.4]} s={2.0} an="#ffe03a" text={Math.round(900e6 * u ** 3).toLocaleString("de-DE")} /><Crowd guys={leute(40, -4, 4, -3.5, 0.2, "cheer")} t={t} faces={["happy", "grin"]} /></>; } });
U("schule", v("schule").s, { ort: "hof", R: 15, cam: C([0.5, 0.7, 7.2], [0, 0.8, 6.4], [0, 3.0, -2], [0, 3.0, -2], 60), acts: [A("ben", 0, 3.6, 0, { spiel: "schreck" })], props: (_, t, f) => <><Riese p={[0, 0, -5]} s={5} f={f} t={t} i={14} /><Crowd guys={leute(18, -4, 4, -0.4, 1.6, "dance")} t={t} faces={["happy"]} /></> });
U("truemmer", w("schule", 6), { ort: "wiese", R: 15, stoss: w("schule", 6) + 3, cam: C([-0.5, 0.75, 7.6], [0.3, 0.9, 6.6], [0, 3.0, -2], [0, 3.0, -2], 60), acts: [A("ben", 0, 3.7, 0, { spiel: "sieg" }), A("lehrer11", -1.35, 2.9, 0.4, { spiel: "schreck" }), EW(24, 1.35, 2.9, -0.4, { spiel: "sieg", ab: 0.1 })], props: (_, t, f) => <><Riese p={[0, 0, -4.6]} s={5} f={f} t={t} i={14} /><Blitz T={T0(f, w("schule", 6) + 3)} p={[0, 0.8, -1.5]} s={3} /><Mem15 n="kartoffel" p={[-2.1, 0, 1.4]} yaw={0.3} s={1.2} t={t} {...tz("kartoffel", 14, f)} b={T0(f, ME[14].s) * 1.8} /><Mem15 n="baum" p={[2.2, 0, 1.0]} yaw={-0.3} s={1.6} t={t} {...tz("baum", 14, f)} b={T0(f, ME[14].s) * 1.8} /></> });
// brat
const Patrick2: React.FC<{ t: number; yaw: number; kopf?: number }> = ({ t, yaw, kopf = 0.5 }) => <><Zimmer15 /><Sofa15 p={[0, 0, -0.35]} /><Mem15 n="patrick" p={[0, 0.42, -0.1]} s={1.05} yaw={yaw} t={t} sitz={1} ruhe kopf={[0, kopf]} /></>;
U("und", v("und").s, { ort: "zimmer", cam: C([0.2, 1.2, 3.6], [0, 1.18, 3.0], [0, 1.0, 0], [0, 1.02, 0], 44), acts: [A("ben", -0.95, 1.1, 0.9, { pose: { wave: 0.9 } })], props: (_, t) => <Patrick2 t={t} yaw={1.3} /> });
U("umdreh", v("umdreh").s, { ort: "zimmer", cam: C([0.1, 1.25, 2.7], [0, 1.25, 1.9], [0, 1.2, 0], [0, 1.25, 0], 42), props: (_, t, f) => { const k = gl(T0(f, w("umdreh", 3)) / 1.0); return <Patrick2 t={t} yaw={1.3 * (1 - k)} kopf={0.5 * (1 - k)} />; } });
U("ptanz", ME[16].s, { ort: "strasse", R: 13, stoss: ME[16].s + 2, cam: C([0.4, 0.8, 5.6], [-0.2, 0.95, 5.0], [0, 1.45, 0.5], [0, 1.45, 0.5], 56), acts: [A("ben", -1.0, 2.2, 0.3, { spiel: "sieg" }), A("line15", 1.05, 2.1, -0.3, { spiel: "sieg", ab: 0.1, tag: ["LINE", 139] })], props: (_, t, f) => { const b = T0(f, ME[16].s) * TAKT.patrick; return <><Mem15 n="patrick" p={[0, 0, 2.2]} s={1.15} t={t} spin tanz={1} b={b} /><Mem15 n="kartoffel" p={[-1.75, 0, 0.6]} yaw={0.2} s={1.2} t={t} tanz={1} b={b} /><Mem15 n="baum" p={[1.8, 0, 0.4]} yaw={-0.2} s={1.6} t={t} tanz={1} b={b} /><Mem15 n="tungtung" p={[0, 0, -7]} s={5} t={t} tanz={1} b={b} /><Crowd guys={leute(30, -4, 4, -3.4, -0.6, "dance")} t={t} faces={["happy", "grin"]} /></>; } });
U("du", v("du").s, { ort: "strasse", cam: C([0, 1.15, 4.6], [0, 1.12, 3.5], [0, 1.05, 1.2], [0, 1.05, 1.2], 46), acts: [A("ben", -0.42, 1.9, 0.1, { face: "smug", pose: { point: 1 } })], props: (_, t) => <><Mem15 n="patrick" p={[0.55, 0, 1.5]} s={1.05} yaw={-0.15} t={t} ruhe /><Schild p={[0, 2.0, 0.6]} w={1.9} h={0.42} text="FREI – DU?" bg="#ffd23a" fg="#17131a" /></> });
U("ende", v("ende").s, { ort: "strasse", stoss: ME[17].s, cam: C([0, 1.2, 3.2], [0, 1.22, 2.3], [0, 1.15, 1], [0, 1.2, 1], 42), props: (_, t) => <Mem15 n="patrick" p={[0, 0, 1.1]} s={1.05} t={t} ruhe /> });
// Second angles preserve the same global dance beat.
const angle15 = (from:string,id:string,frame:number,cam:CamF) => {
  const shot=O.find(o=>o.id===from)!;
  U(id,frame,{...shot.S,cam,stoss:frame});
};
angle15("abend","papaSolo",m(1),C([-.33,.83,4.52],[.51,.94,4.07],[.1,.81,.97],[.1,.84,1.05],47));
angle15("tanz67","haende67",m(3)+Math.round(4*60/TAKT.tungtung),C([1.7,3.8,4.65],[-.72,3.05,3.8],[0,4.86,-5.45],[0,4.68,-5.45],51));
angle15("ptanz","patrickSolo",m(16)+Math.round(4*60/TAKT.patrick),C([.47,1.06,5.6],[-.38,.9,4.9],[0,.91,2.1],[0,.82,2.16],48));
O.sort((x,y)=>x.ab-y.ab);
export const SHOT15 = O.map((o, i) => ({ id: o.id, s: o.ab, e: O[i + 1]?.ab ?? TL.frames, S: o.S }));
SHOT15.forEach((s, i) => { const d = (s.e - s.s) / 60; if (d < 0.35 || d > 3.7) throw new Error(`ujęcie ${s.id}: ${d.toFixed(2)} s (0,35–3,7)`); });
export { Klasse12 };
