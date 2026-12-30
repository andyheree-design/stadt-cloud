// E14: miejsca z Blendera (public/stadt/w14/<nazwa>.glb) w silniku: wczytanie, materiały jak figurka (Khronos Neutral w materiale), niebo, światło. Kadry próbne = te same co w kulisse_a/b.py.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Umgebung } from "./Pbr11";
import { Fx } from "./Fx";
import { FX14, Held14, ladeHeld, Licht14, NEUTRAL, Pose14 } from "./Held14";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment

type V3 = [number, number, number];
export const ORTE14 = ["strasse14", "wiese14", "live14", "dosen14", "dosen14_oben", "statue14", "bart14", "absturz14", "buehne14", "laden14", "buero14", "garage14", "daszek14", "kueche14", "camper14", "terrasse14", "kappe14", "studio14", "villa14"] as const;
export type Ort14Name = (typeof ORTE14)[number];
export const AUSSEN14 = new Set<Ort14Name>(["kappe14", "strasse14", "wiese14", "live14", "dosen14", "dosen14_oben", "statue14", "bart14", "absturz14", "daszek14"]);
const LAGER = new Map<Ort14Name, Promise<THREE.Group>>(), FERTIG = new Map<Ort14Name, THREE.Group>();
export const ladeOrt = (n: Ort14Name) => { if (!LAGER.has(n)) LAGER.set(n, (async () => { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const g = (await L.loadAsync(staticFile(`stadt/w14/${n}.glb`))).scene, M = new Set<THREE.Material>(); let netze = 0;
  g.traverse((o) => { const e = o as THREE.Mesh; if (!e.isMesh) return; netze++; e.receiveShadow = true; e.castShadow = true; for (const m of Array.isArray(e.material) ? e.material : [e.material]) M.add(m); });
  if (!netze) throw new Error("Miejsce bez siatek: " + n);
  for (const m of M as Set<THREE.MeshStandardMaterial>) { m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <tonemapping_fragment>", NEUTRAL); }; m.customProgramCacheKey = () => "ort14"; if (m.map) m.map.anisotropy = 8; }
  FERTIG.set(n, g); return g; })()); return LAGER.get(n)!; };
/** dowolny model spoza w14 (np. domki z w12), ten sam materiał */
const GLBS = new Map<string, Promise<THREE.Group>>(), GLB_DA = new Map<string, THREE.Group>();
export const ladeGlb = (url: string) => { if (!GLBS.has(url)) GLBS.set(url, (async () => { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const g = (await L.loadAsync(staticFile(url))).scene; g.traverse((o) => { const e = o as THREE.Mesh; if (!e.isMesh) return; e.castShadow = e.receiveShadow = true; for (const m of (Array.isArray(e.material) ? e.material : [e.material]) as THREE.MeshStandardMaterial[]) { m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace("#include <tonemapping_fragment>", NEUTRAL); }; m.customProgramCacheKey = () => "ort14"; } }); GLB_DA.set(url, g); return g; })()); return GLBS.get(url)!; };
export const Glb14: React.FC<{ url: string; p?: V3; r?: V3; s?: number }> = ({ url, p = [0, 0, 0], r = [0, 0, 0], s = 1 }) => { const q = GLB_DA.get(url); if (!q) throw new Error("ladeGlb przed Glb14: " + url); const g = useMemo(() => q.clone(true), [q]); return <group position={p} rotation={r} scale={s}><primitive object={g} /></group>; };
/** najpierw ladeOrt(n); weg = ukryte węzły, bewege = ruch węzłów (przesunięcie od pozycji z Blendera, obrót) */
export const Ort14: React.FC<{ n: Ort14Name; p?: V3; weg?: readonly string[]; bewege?: Record<string, { p?: V3; r?: V3 }> }> = ({ n, p = [0, 0, 0], weg = [], bewege = {} }) => { const q = FERTIG.get(n); if (!q) throw new Error("ladeOrt przed Ort14: " + n);
  const { g, ruhe } = useMemo(() => { const g = q.clone(true), ruhe = new Map<string, THREE.Object3D>(); g.traverse((o) => { if (o.name) ruhe.set(o.name, o); o.userData.p0 = o.position.clone(); o.userData.r0 = o.rotation.clone(); }); return { g, ruhe }; }, [q]);
  for (const k of [...weg, ...Object.keys(bewege)]) if (!ruhe.has(k)) throw new Error(`${n} bez węzła ${k}`);
  ruhe.forEach((o, k) => { o.visible = !weg.includes(k); const b = bewege[k], P0 = o.userData.p0 as THREE.Vector3, R0 = o.userData.r0 as THREE.Euler; o.position.set(P0.x + (b?.p?.[0] ?? 0), P0.y + (b?.p?.[1] ?? 0), P0.z + (b?.p?.[2] ?? 0)); o.rotation.set(R0.x + (b?.r?.[0] ?? 0), R0.y + (b?.r?.[1] ?? 0), R0.z + (b?.r?.[2] ?? 0)); });
  return <primitive object={g} position={p} />; };
/** niebo z kulisse_a.py: głęboki błękit u góry, jasny horyzont */
export const Himmel14: React.FC = () => { const t = useMemo(() => { const c = document.createElement("canvas"); c.width = 4; c.height = 512; const x = c.getContext("2d")!, g = x.createLinearGradient(0, 0, 0, 512); ([[0, "#0f55bd"], [0.32, "#2f83dc"], [0.45, "#8cc6f2"], [0.5, "#cfe8fb"], [1, "#cfe8fb"]] as const).forEach(([k, f]) => g.addColorStop(k, f)); x.fillStyle = g; x.fillRect(0, 0, 4, 512); const q = new THREE.CanvasTexture(c); q.colorSpace = THREE.SRGBColorSpace; return q; }, []); return <mesh><sphereGeometry args={[180, 48, 32]} /><meshBasicMaterial map={t} side={THREE.BackSide} depthWrite={false} toneMapped={false} /></mesh>; };
/** słońce z lewej u góry jak w kulisse_a.py; c = środek cienia, R = zasięg cienia (m) */
export const Sonne14: React.FC<{ c?: V3; R?: number; k?: number }> = ({ c = [0, 3, -5], R = 16, k = 1 }) => { const d = useMemo(() => { const l = new THREE.DirectionalLight("#fff0d6", 3.1 * k), v = new THREE.Vector3(-0.32, 1.05, 0.85).setLength(50); l.position.set(c[0] + v.x, c[1] + v.y, c[2] + v.z); l.target.position.set(...c); l.castShadow = true; l.shadow.mapSize.set(4096, 4096); const o = l.shadow.camera; o.left = o.bottom = -R; o.right = o.top = R; o.near = 1; o.far = 110; l.shadow.bias = -0.0004; l.shadow.normalBias = 0.03; l.shadow.radius = 3; return l; }, [c.join(), R, k]); return <><primitive object={d} /><primitive object={d.target} /><hemisphereLight args={["#cfe4ff", "#b89f86", 1.25 * k]} /></>; };

type Kadr = { o: Ort14Name; p: V3; l: V3; fov: number; weg?: string[]; pose?: Pose14; sitz?: number; dazu?: Ort14Name; tief?: number; bewege?: Record<string, { p?: V3; r?: V3 }> };
export const KADRY14: Kadr[] = [
  { o: "strasse14", p: [0.5, 1.25, 6.2], l: [0.05, 3.3, -8], fov: 58 }, { o: "strasse14", p: [2.2, 6, 4], l: [-0.5, 7.5, -20], fov: 58 }, { o: "wiese14", p: [0, 1.45, 4.9], l: [0, 3.4, -10], fov: 60 }, { o: "live14", p: [-0.35, 1.7, 5], l: [0.2, 3.2, -2.3], fov: 60 },
  { o: "dosen14", p: [0, 2.2, 10.5], l: [0, 6.6, -5], fov: 60 }, { o: "dosen14", p: [33, 2.2, 10.5], l: [33, 6.6, -5], fov: 60 }, { o: "dosen14_oben", p: [0, 27, 23], l: [0, 11, -26], fov: 56 }, { o: "statue14", p: [0.3, 1.9, 11.2], l: [0.3, 3.5, -3], fov: 58, tief: -3 },
  { o: "bart14", p: [0.2, 1.6, 6.2], l: [0.2, 3.4, -4], fov: 62, weg: ["schaum"] }, { o: "bart14", p: [1.6, 5.2, 6.4], l: [-0.1, 1.5, -3.2], fov: 58 }, { o: "absturz14", dazu: "strasse14", p: [0.5, 1.25, 6.2], l: [0.05, 5.3, -8], fov: 62 }, { o: "daszek14", p: [6.5, 7.5, 9.5], l: [-1.6, 0.2, -3.6], fov: 44 },
  { o: "buehne14", p: [0, 1.3, 5], l: [0, 1.32, 0], fov: 27, pose: "zeig" }, { o: "buehne14", p: [0, 1.5, 7], l: [0, 1.8, 0], fov: 34, pose: "breit" }, { o: "laden14", p: [0, 1.35, 5], l: [0, 1.42, 0], fov: 30, pose: "breit" }, { o: "buero14", p: [0, 2.15, 4.9], l: [0, 1.25, 0], fov: 32, pose: "tisch" },
  { o: "garage14", p: [0, 1.7, 13], l: [0, 2.6, 0], fov: 40, pose: "hoch", bewege: { auto0: { p: [0, 0, -2.2] }, auto1: { p: [0, 0, -2.2] }, auto2: { p: [0, 0, -2.2] }, auto3: { p: [0, 0, -2.2] } } }, { o: "garage14", p: [0, 1.5, 6.6], l: [0, 2, 0], fov: 40, weg: ["tor0", "tor1"], pose: "breit" }, { o: "daszek14", p: [0.2, 1.45, 5.4], l: [0.15, 1.32, 0], fov: 32, pose: "offen", sitz: 1 }, { o: "kueche14", p: [0, 1.42, 3.9], l: [0, 1.22, 0], fov: 32, pose: "tisch" },
  { o: "kueche14", p: [0.1, 1.25, 2.6], l: [0.05, 0.86, 0.7], fov: 32 }, { o: "camper14", p: [0, 1.45, 3.7], l: [0, 1.22, 0], fov: 32, pose: "gefaltet", sitz: 1 }, { o: "terrasse14", p: [0, 1.45, 5], l: [0, 1.4, 0], fov: 34, pose: "entspannt", sitz: 1 },
];
const Kam: React.FC<Kadr> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.1; c.far = 260; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Ort14Probe: React.FC = () => { const f = useCurrentFrame(), k = KADRY14[Math.min(f, KADRY14.length - 1)], [da, setDa] = useState(-1), [h] = useState(() => delayRender("miejsce", { timeoutInMilliseconds: 240000 })), aussen = AUSSEN14.has(k.o);
  useEffect(() => { Promise.all([ladeHeld(), ladeOrt(k.o), k.dazu && ladeOrt(k.dazu)]).then(() => setDa(f)); }, [f]); useEffect(() => { if (da === f) continueRender(h); }, [da, f, h]);
  return <AbsoluteFill style={{ background: "#bcd6e6" }}>{da === f && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 30, near: 0.1, far: 260 }}><color attach="background" args={["#cfe8fb"]} /><Kam {...k} /><Umgebung k={aussen ? 0.25 : 0.3} />
    {aussen ? <><Himmel14 /><Sonne14 c={[k.p[0], 3, k.o === "dosen14_oben" ? -22 : -5]} R={k.o === "dosen14_oben" ? 34 : 18} /></> : <Licht14 c={[0, 1.2, 0]} R={5} />}
    <Ort14 n={k.o} weg={k.weg} p={[0, 0, k.tief ?? 0]} bewege={k.bewege} />{k.dazu && <Ort14 n={k.dazu} />}{k.pose && <Held14 pose={k.pose} sitz={k.sitz} t={0.13} />}
    <Fx focus={null} {...FX14} /></ThreeCanvas>}</AbsoluteFill>; };
