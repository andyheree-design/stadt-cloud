// Próba figurki Montego: 6 póz ze wzoru z przejściami, ujęcie mówienia (krzywa ust z wer_redet), te same kadry co render Blendera, pozostałe pozy.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Umgebung } from "./Pbr11";
import { Fx } from "./Fx";
import { Held14, Held14Props, ladeHeld, Licht14, Lippen14, lippenBei } from "./Held14";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment

type V3 = [number, number, number];
type Bild = { n: number; h: Omit<Held14Props, "t">; k: { p: V3; l: V3; fov: number }; bg?: string; rede?: number; tisch?: boolean };
const GANZ = { p: [0, 1.05, 5.2] as V3, l: [0, 0.93, 0] as V3, fov: 30 }, HALB = { p: [0.1, 1.2, 3.9] as V3, l: [0, 1.12, 0] as V3, fov: 29 };
const Stab = <mesh castShadow position={[0, 0.02, 0]}><cylinderGeometry args={[0.012, 0.012, 0.5, 16]} /><meshStandardMaterial color="#d5dae0" metalness={0.7} roughness={0.25} /></mesh>, Flasche = <group><mesh castShadow position={[0, -0.1, 0]}><cylinderGeometry args={[0.055, 0.055, 0.3, 24]} /><meshStandardMaterial color="#f4f2ec" roughness={0.3} /></mesh><mesh castShadow position={[0, 0.12, 0]}><cylinderGeometry args={[0.02, 0.055, 0.14, 24]} /><meshStandardMaterial color="#f4f2ec" roughness={0.3} /></mesh></group>;
const KOPIE = (p: V3, l: V3): Bild["k"] => ({ p: [p[0] * 0.1251, 1.4535 + p[2] * 0.1251, -p[1] * 0.1251 - 0.519], l: [l[0] * 0.1251, 1.4535 + l[2] * 0.1251, -0.519], fov: 36 }); // monte_bild.py: jednostki Blendera → metry
/** 0–359: sześć póz po 60 klatek (jedna ciągła lista, więc widać przejścia) */
const FOLGE_POSEN: Held14Props["pose"] = [[0, "zeig"], [1, "breit"], [2, "offen"], [3, "tisch"], [4, "kappe"], [5, "hoch"]];
export const BILDER14: Bild[] = [
  { n: 360, h: { pose: FOLGE_POSEN, mimik: [[0, "grins"], [1, "lacht"], [2, "skepsis"], [3, "boese"], [4, "neutral"], [5, "lacht"]] }, k: GANZ },
  { n: 100, h: { pose: [[0, "ruhe"], [0.42, "zeig"]], mimik: "skepsis", blick: [[0, [0, 0]], [0.35, [0.25, 0.02]], [0.95, [0, 0]]] }, k: { p: [0, 1.3, 3.3], l: [0, 1.2, 0], fov: 30 }, rede: 0.05 },
  { n: 1, h: { pose: "zeig", mimik: { grins: 0.85 }, blick: [0, 0.02] }, k: KOPIE([0, -22.5, -0.4], [0, 0, -2.2]), bg: "#f59a35" }, { n: 1, h: { pose: "zeig", mimik: { froh: 0.25, zu: 0.1 }, mund: { auf: 0.8, breit: 0.1 }, blick: [0, -0.03] }, k: KOPIE([-2.6, -13.5, 0.8], [0, 0, 0.15]), bg: "#f59a35" }, { n: 1, h: { pose: "zeig", mimik: { grins: 0.5 }, blick: [0, -0.03] }, k: KOPIE([3.2, -25, 0.8], [0, 0, -3.2]), bg: "#f59a35" }, { n: 1, h: { pose: "zeig" }, k: KOPIE([3, -17, 4.6], [0, 0, 1.6]), bg: "#f59a35" },
  { n: 1, h: { pose: "gabel", mimik: "skepsis", halter: { r: Stab } }, k: HALB, tisch: true }, { n: 1, h: { pose: "flasche", halter: { r: Flasche } }, k: { ...HALB, p: [-3.2, 1.25, 2.2] }, tisch: true }, { n: 1, h: { pose: "kappe_hoch", kappe: "hand", mimik: "wach" }, k: GANZ }, { n: 1, h: { pose: "kappe_ab", kappe: "hand", mimik: "schock" }, k: GANZ }, { n: 1, h: { pose: "entspannt", mimik: "zu" }, k: GANZ }, { n: 1, h: { pose: "ruhe", sitz: 1 }, k: { ...GANZ, p: [2.6, 1.3, 4.3] } }, { n: 1, h: { pose: "ruhe" }, k: { ...GANZ, p: [-4.9, 1.1, 1.4] } }, { n: 1, h: { pose: "tisch", mund: { auf: 1, breit: 0 }, mimik: "boese" }, k: { p: [0, 1.25, 2.1], l: [0, 1.27, 0], fov: 32 }, tisch: true }, { n: 1, h: { kappe: false, mund: { auf: 0.4, breit: -1 } }, k: { p: [0.5, 1.5, 2.2], l: [0, 1.4, 0], fov: 26 } }, { n: 1, h: { mund: { auf: 0.25, breit: 1 } }, k: { p: [0, 1.4, 2.2], l: [0, 1.36, 0], fov: 26 } },
];
export const HELD14_PROBE_FRAMES = BILDER14.reduce((a, b) => a + b.n, 0);
const Kam: React.FC<Bild["k"]> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.1; c.far = 60; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Held14Probe: React.FC = () => { const f = useCurrentFrame(), [K, setK] = useState<Lippen14 | null>(null), [h] = useState(() => delayRender("Monte", { timeoutInMilliseconds: 110000 }));
  useEffect(() => { Promise.all([ladeHeld(), fetch(staticFile("stadt/w14/lippen/wer_redet.json")).then((r) => r.json())]).then(([, k]) => setK(k)); }, []); useEffect(() => { if (K) continueRender(h); }, [K, h]);
  let a = 0, i = 0; while (i < BILDER14.length - 1 && f >= a + BILDER14[i].n) a += BILDER14[i++].n; const b = BILDER14[i], t = (f - a) / 60, einzel = b.n === 1, bg = b.bg ?? "#cfe3ee";
  return <AbsoluteFill style={{ background: bg }}>{K && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 30, near: 0.1, far: 60 }}><color attach="background" args={[bg]} /><Kam {...b.k} /><Umgebung k={0.35} /><Licht14 />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} /><meshStandardMaterial color={b.bg ? "#c33a2c" : "#e4d9c8"} roughness={0.8} /></mesh><mesh position={[0, 5, -4]}><planeGeometry args={[30, 14]} /><meshStandardMaterial color={bg} roughness={1} /></mesh>
    {(b.tisch || (i === 0 && t >= 3 && t < 4)) && <mesh position={[0, 0.27, 0.72]} castShadow receiveShadow><boxGeometry args={[2.4, 0.54, 0.62]} /><meshStandardMaterial color="#8a5a35" roughness={0.6} /></mesh>}
    <Held14 key={i} {...b.h} t={einzel ? 0.13 : t} mund={b.rede !== undefined ? lippenBei(K, t - b.rede) : b.h.mund} />
    <Fx focus={null} bokeh={0} aoRadius={0.25} ao={1.3} bright={-0.02} contrast={0.1} sat={0.2} vignette={0} grain={0} ca={0} bloom={0.25} bloomThr={0.92} /></ThreeCanvas>}</AbsoluteFill>; };
