// E14 V3: kolos nad miastem w ujęciach z rozmową (świat jak Auftakt14). Kamera i miejsca w metrach figurki (stopy y = 0, czapka 1,8 m); świat jest S razy większy.
import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { CAST, R6 } from "./R6";
import { Fx } from "./Fx";
import { Umgebung } from "./Pbr11";
import { FX14, Held14, Lippen14, lippenBei } from "./Held14";
import { Autos, auf, Dach, Heli, Himmel, Unten, Voegel, Wolken } from "./Auftakt14";
import { LeuteKappe } from "./Leute14";
import { Mensch14 } from "./Mensch14";
import { Klecks14, Taube14 } from "./Taube14";
import { beat } from "./Bux14";

type V3 = [number, number, number];
const S = 110, klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), weich = (x: number) => { const k = klemm(x); return k * k * (3 - 2 * k); };
const mix = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
type Held = Partial<React.ComponentProps<typeof Held14>>;
/** t = sekundy ujęcia, r = sekundy klipu Montego, film = sekundy filmu */
type Bild = { clip?: string; k: (t: number, u: number) => { p: V3; l: V3; fov: number }; held?: (t: number, r: number) => Held; oben?: (t: number, film: number) => React.ReactNode; neben?: (t: number, film: number) => React.ReactNode };
const fahrt = (a: [V3, V3, number], b: [V3, V3, number]): Bild["k"] => (_, u) => ({ p: mix(a[0], b[0], u), l: mix(a[1], b[1], u), fov: a[2] + (b[2] - a[2]) * u });
const ben = (face: string) => ({ ...CAST.ben, face: face as any });
const BENS = 0.036;

// ---------- deska przy uchu ----------
const BRETT: V3 = [0.345, 1.352, 0.05];
const Brett: React.FC<{ t: number; ruf: number; face: string; schreck?: number }> = ({ t, ruf, face, schreck = 0 }) => { const w = 0.03 * Math.sin(2.6 * t) + 0.12 * schreck * Math.sin(17 * t), holz = "#b87d45";
  return <group position={[BRETT[0], 1.6, BRETT[2]]} rotation={[0, 0, w]}><group position={[0, BRETT[1] - 1.6, 0]}>
    {[-1, 0, 1].map((i) => <mesh key={i} castShadow receiveShadow position={[0, -0.003, i * 0.0165]}><boxGeometry args={[0.062, 0.005, 0.0155]} /><meshStandardMaterial color={i ? holz : "#a86f3a"} roughness={0.8} /></mesh>)}
    {[-0.027, 0.027].flatMap((x) => [-0.02, 0.02].map((z) => <mesh key={x + "/" + z} castShadow position={[x, 0.122, z]}><cylinderGeometry args={[0.0011, 0.0011, 0.25, 8]} /><meshStandardMaterial color="#e6d3a4" roughness={0.9} /></mesh>))}
    <R6 look={ben(face)} t={t} position={[0.006 + 0.012 * schreck, 0, 0]} scale={BENS} rotY={-1.25 + 0.55 * schreck} pose={{ lean: 0.2 * ruf - 0.35 * schreck, armsUp: 0.5 * ruf + 0.9 * schreck, talk: ruf, mouth: ruf ? Math.round(3 + 2 * Math.sin(t * 40)) : undefined, kopf: [-0.12 * ruf, 0.05 * Math.sin(9 * t)] }} />
    {ruf > 0.02 && <group position={[-0.012, 0.034, 0.004]} rotation={[0, 0, Math.PI / 2 - 0.12]} scale={weich(ruf * 3)}>
      <mesh castShadow><cylinderGeometry args={[0.0105, 0.0032, 0.021, 28, 1, true]} /><meshStandardMaterial color="#ffd12e" roughness={0.35} side={THREE.DoubleSide} /></mesh>
      <mesh position={[0, 0.0106, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.0105, 0.0012, 10, 30]} /><meshStandardMaterial color="#e3202c" roughness={0.35} /></mesh></group>}
    {ruf > 0.02 && [0, 1, 2].map((i) => { const q = (t * 2.6 + i / 3) % 1; return <mesh key={i} position={[-0.026 - 0.055 * q, 0.036 + 0.004 * q, 0.004]} rotation={[0, Math.PI / 2, 0]} scale={0.008 + 0.022 * q}><torusGeometry args={[1, 0.07, 8, 40]} /><meshBasicMaterial color="#ffffff" transparent opacity={0.85 * (1 - q) * ruf} depthWrite={false} /></mesh>; })}
  </group></group>; };

// ---------- gołąb i skutek ----------
const TAUBE = 0.2;
const Vogel: React.FC<{ t: number; yaw?: number }> = ({ t, yaw = 0.5 }) => <Taube14 t={t} p={auf(0.05, 0.03)} yaw={yaw} s={TAUBE} pose="sitzt" />;
/** plama na daszku i sople, które powoli zjeżdżają za krawędź */
const Fleck: React.FC<{ t: number }> = ({ t }) => { const lauf = weich(t / 3); return <><Klecks14 t={9} p={auf(-0.03, 0.47)} s={0.11} />
  {[-0.085, -0.055, -0.028, 0.004, 0.03].map((x, i) => { const L = (0.012 + 0.03 * ((i * 7) % 5) / 5) * (0.35 + 0.65 * lauf), z = 0.545 - 1.9 * x * x; return <group key={i} position={[x, -0.262, z + 0.006]}>
    <mesh position={[0, -L / 2, 0]} castShadow><capsuleGeometry args={[0.0052, L, 8, 16]} /><meshPhysicalMaterial color="#fbfaf2" roughness={0.18} clearcoat={1} /></mesh>
    <mesh position={[0, -L, 0]}><sphereGeometry args={[0.0074, 18, 14]} /><meshPhysicalMaterial color="#fbfaf2" roughness={0.18} clearcoat={1} /></mesh></group>; })}</>; };

const kacke = (t: number, r: number): Held => ({ pose: [[0, "ruhe"], [0.5, "offen"], [5.6, "breit"], [8.4, "hoch"]], mimik: [[0, "skepsis"], [3.2, "boese"], [5.5, "wach"], [8.3, "schock"], [10.2, "boese"]], blick: [[0, [0.05, 0.38]], [2.4, [0, 0.02]], [5.2, [0.08, 0.4]], [7.0, [0, 0.03]], [9.6, [0.05, 0.38]]] });
const VK = (t: number, film: number) => <><Vogel t={film} /><Fleck t={film - 45} /></>;
const RUFT: Held = { pose: "ruhe", mimik: [[0, "neutral"], [0.5, "skepsis"]], blick: [[0, [0, 0]], [0.6, [0.36, 0.02]]] };
const brot = (): Held => ({ pose: [[0, "ruhe"], [0.6, "offen"], [1.75, "ruhe"], [3.2, "zeig"]], mimik: [[0, "skepsis"], [0.7, "boese"], [2.9, "neutral"], [3.25, "grins"]], blick: [[0, [0.36, 0.02]], [3.1, [0.3, 0.0]]] });

export const RIESE: Record<string, Bild> = {
  miete: { k: (t, u) => ({ p: mix([0.3, 1.760, 1.5], [0.18, 1.700, 1.25], weich(u)), l: mix([0, 1.260, 0.1], [0, 1.340, 0.15], weich(u)), fov: 44 }),
    held: () => ({ pose: [[0, "ruhe"], [0.25, "breit"]], mimik: [[0, "neutral"], [0.3, "grins"]], blick: [[0, [0, 0.1]], [0.5, [0, 0.3]]] }),
    oben: (t) => <R6 look={ben("happy")} t={t} position={auf(0.0, 0.5)} scale={0.044} rotY={0.15} pose={{ point: beat(t, 0.1, 0.9, 0.15), talk: 1, kopf: [0.2 * weich(t / 0.4), 0.2 * Math.sin(5 * t)], lean: 0.2 * weich(t / 0.4) }} /> },
  ohr: { k: fahrt([[0.52, 1.43, 0.27], [0.318, 1.385, 0.035], 42], [[0.47, 1.41, 0.23], [0.312, 1.383, 0.035], 41]), held: () => RUFT, neben: (t) => <Brett t={t} ruf={weich((t - 0.12) / 0.2)} face={t < 0.2 ? "angry" : "shock"} /> },
  brot: { clip: "brot", k: fahrt([[0.24, 1.270, 1.9], [0.11, 1.230, 0.15], 44], [[0.2, 1.260, 1.68], [0.11, 1.220, 0.15], 44]), held: brot, neben: (t) => <Brett t={t} ruf={0} schreck={beat(t, 0.1, 0.7, 0.15)} face="shock" /> },
  brot_nah: { clip: "brot", k: fahrt([[0.18, 1.180, 1.62], [0.07, 1.190, 0.2], 40], [[0.12, 1.160, 1.32], [0.05, 1.180, 0.2], 40]), held: brot, neben: (t) => <Brett t={t} ruf={0} schreck={beat(t, 0.05, 0.8, 0.12)} face="sad" /> },
  kacke: { clip: "kacke", k: fahrt([[-0.35, 1.520, 1.95], [0, 1.480, 0.1], 44], [[-0.22, 1.500, 1.7], [0, 1.470, 0.1], 44]), held: kacke, oben: VK },
  kacke_nah: { clip: "kacke", k: fahrt([[0.12, 1.250, 1.75], [0.05, 1.310, 0.2], 42], [[0.06, 1.240, 1.5], [0.05, 1.300, 0.2], 42]), held: kacke, oben: VK },
  // głowa nieruchoma: przy ruchu głowy gołąb wyjeżdżał z kadru (render 30.12, 48 s)
  taube_nah: { k: fahrt([[0.3, 1.97, 0.6], [0.04, 1.868, 0.06], 32], [[0.25, 1.95, 0.55], [0.042, 1.872, 0.06], 30]), held: () => ({ pose: "ruhe", mimik: "neutral", blick: [0, 0], leben: 0 }), oben: (t, film) => <><Vogel t={film} yaw={0.45} /><Fleck t={9} />
      <R6 look={ben("angry")} t={t} position={auf(0.045, 0.2)} scale={0.046} rotY={0.75} pose={{ armsUp: 0.75 * beat(t, 0.1, 2.1) * (0.8 + 0.2 * Math.sin(14 * t)), jump: 0.4, kopf: [-0.3, 0.3] }} />
      <Mensch14 wer="oma" t={t} strecke={0} lauf={0} p={auf(0.155, 0.2)} s={0.036} yaw={0.2} geste="panik" /></> },
  kacke_fern: { clip: "kacke", k: (t, u) => ({ p: mix([0.5, 0.75, 3.3], [0.35, 0.85, 2.9], weich(u)), l: mix([0, 1.08, 0], [0, 1.16, 0], weich(u)), fov: 46 }), held: kacke, oben: VK },
  kacke_gross: { clip: "kacke", k: fahrt([[0.06, 1.220, 1.7], [0.02, 1.300, 0.25], 42], [[0, 1.210, 1.35], [0.01, 1.290, 0.25], 42]), held: kacke, oben: VK },
  griff: { k: fahrt([[0.1, 1.36, 2.1], [0, 1.5, 0.1], 42], [[0, 1.42, 1.6], [0, 1.56, 0.1], 42]), held: () => ({ pose: [[0, "ruhe"], [0.04, "kappe"]], mimik: [[0, "boese"], [0.5, "skepsis"]], blick: [[0, [0, 0.02]], [0.3, [0, 0.36]]] }), oben: (t, film) => <><Vogel t={film} /><Fleck t={9} /></> },
};

const Kam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera, d = Math.hypot(p[0] - l[0], p[1] - l[1], p[2] - l[2]) * S; c.fov = fov; c.aspect = 1080 / 1920; c.near = klemm(d * 0.05, 0.3, 6); c.far = 9000; c.position.set(p[0] * S, p[1] * S, p[2] * S); c.lookAt(l[0] * S, l[1] * S, l[2] * S); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
const Sonne: React.FC<{ l: V3; d: number }> = ({ l, d }) => { const s = useMemo(() => { const q = new THREE.DirectionalLight("#fff0d2", 3.1); q.castShadow = true; q.shadow.mapSize.set(4096, 4096); q.shadow.radius = 2; return q; }, []), R = klemm(d * 1.15, 30, 330);
  s.position.set(l[0] * S - 330, l[1] * S + 640, l[2] * S + 540); s.target.position.set(l[0] * S, l[1] * S, l[2] * S); s.target.updateMatrixWorld(); const o = s.shadow.camera; o.left = o.bottom = -R; o.right = o.top = R; o.near = 300; o.far = 1700; o.updateProjectionMatrix(); s.shadow.bias = -0.0002; s.shadow.normalBias = R * 0.0012;
  return <><primitive object={s} /><primitive object={s.target} /><directionalLight color="#dce8ff" intensity={1.0} position={[0.35, 0.3, 1]} /><directionalLight color="#ffd9a0" intensity={2.6} position={[0.9, 0.55, -0.7]} /><directionalLight color="#bfe0ff" intensity={1.5} position={[-0.6, 0.3, -1]} /><hemisphereLight args={["#bcdcff", "#c9b48a", 0.5]} /></>; };

/** id = ujęcie z RIESE; t, u = czas i udział ujęcia; r = sekunda klipu; film = sekunda filmu */
export const Riese14: React.FC<{ id: string; t: number; u: number; r: number; film: number; K: Record<string, Lippen14> }> = ({ id, t, u, r, film, K }) => { const b = RIESE[id], k = b.k(t, u), d = Math.hypot(k.p[0] - k.l[0], k.p[1] - k.l[1], k.p[2] - k.l[2]) * S;
  return <><color attach="background" args={["#cde9fc"]} /><fog attach="fog" args={["#cde9fc", 340, 1700]} /><Kam {...k} /><Umgebung k={0.26} /><Sonne l={k.l} d={d} /><Himmel /><Unten /><Autos t={film} /><Wolken t={film} /><Heli t={3 + (film % 6)} /><Voegel t={film} />
    <group scale={S}><Held14 t={b.clip ? r : t} mund={b.clip ? lippenBei(K["v3_" + b.clip], r) : undefined} {...b.held?.(t, r)} aufKappe={<><Dach /><LeuteKappe t={film} />{b.oben?.(t, film)}</>} />{b.neben?.(t, film)}</group>
    <Fx focus={null} {...FX14} aoRadius={klemm(d * 0.03, 0.35, 5)} sat={0.12} /></>; };
