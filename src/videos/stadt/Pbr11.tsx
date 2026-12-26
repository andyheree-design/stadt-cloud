// E11: skanowane materiały PBR (Poly Haven, CC0; public/stadt/tex/ZRODLA.txt) + odbicia otoczenia dla złota, stali i skóry.
// Ładowane raz przed pierwszą klatką (ladePbr w StadtE11). W testach node nic się nie ładuje: materiały wracają bez map.
import React, { useLayoutEffect } from "react";
import * as THREE from "three";
import { staticFile } from "remotion";
import { useThree } from "@react-three/fiber";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { MAT, Mat, G } from "./Welt9";

export const SKANE = ["red_brick_03", "plastered_wall", "brown_planks_03", "fabric_leather_02", "cobblestone_floor_04"] as const;
export type Skan = (typeof SKANE)[number];
const T = new Map<string, THREE.Texture>();
let P: Promise<void> | null = null;
export const ladePbr = () => (P ??= Promise.all(SKANE.flatMap((n) => ["diff", "nor", "rough"].map(async (k) => { const t = await new THREE.TextureLoader().loadAsync(staticFile(`stadt/tex/${n}_${k}.jpg`)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.colorSpace = k === "diff" ? THREE.SRGBColorSpace : THREE.NoColorSpace; T.set(`${n}_${k}`, t); }))).then(() => undefined));
const C = new Map<string, THREE.Texture>();
const tex = (n: Skan, k: string, rx: number, ry: number) => { const b = T.get(`${n}_${k}`); if (!b) return null; const id = `${n}_${k}_${rx}_${ry}`; let t = C.get(id); if (!t) { t = b.clone(); t.repeat.set(rx, ry); t.needsUpdate = true; C.set(id, t); } return t; };
/** propsy materiału; farbe = false → tylko relief i chropowatość (kolor zostaje nasz) */
export const pbr = (n: Skan, rx = 1, ry = rx, o: { farbe?: boolean; tief?: number } = {}) => ({ ...(o.farbe === false ? {} : { map: tex(n, "diff", rx, ry) }), normalMap: tex(n, "nor", rx, ry), normalScale: new THREE.Vector2(o.tief ?? 1, o.tief ?? 1), roughnessMap: tex(n, "rough", rx, ry), roughness: 1 });
const matC = new Map<string, THREE.Material>();
const mat = (k: string, f: () => THREE.Material) => { let m = matC.get(k); if (!m) matC.set(k, (m = f())); return m; };
/** materiały świata: kolor wierzchołków/instancji jak dotąd, do tego prawdziwy relief */
export const MAT11: Record<Mat, () => THREE.Material> = {
  wand: () => mat("wand", () => new THREE.MeshStandardMaterial({ map: (MAT.wand() as THREE.MeshStandardMaterial).map, vertexColors: true, ...pbr("plastered_wall", 0.7, 0.7, { farbe: false, tief: 1.3 }) })),
  holz: () => mat("holz", () => new THREE.MeshStandardMaterial({ map: (MAT.holz() as THREE.MeshStandardMaterial).map, vertexColors: true, ...pbr("brown_planks_03", 0.8, 0.8, { farbe: false, tief: 1.1 }) })),
  det: () => mat("det", () => new THREE.MeshStandardMaterial({ map: (MAT.det() as THREE.MeshStandardMaterial).map, vertexColors: true, roughness: 0.62, normalMap: tex("plastered_wall", "nor", 1.4, 1.4), normalScale: new THREE.Vector2(0.35, 0.35) })),
  dach: MAT.dach, glas: MAT.glas, stoff: MAT.stoff };
export const steinM = () => mat("stein", () => new THREE.MeshStandardMaterial({ map: (MAT.stein() as THREE.MeshStandardMaterial).map, ...pbr("cobblestone_floor_04", 0.55, 0.55, { farbe: false, tief: 0.8 }) }));
const REIHE: Mat[] = ["wand", "dach", "det", "holz", "glas", "stoff"];
export const Satz11: React.FC<{ g: Partial<Record<Mat, G>> }> = ({ g }) => <>{REIHE.filter((m) => g[m]).map((m) => <mesh key={m} geometry={g[m]} material={MAT11[m]()} castShadow={m !== "glas"} receiveShadow={m !== "glas"} />)}</>;
export const Leder: React.FC<{ c: string; rep?: number }> = ({ c, rep = 1.6 }) => <meshPhysicalMaterial color={c} {...pbr("fabric_leather_02", rep, rep, { farbe: false, tief: 1.4 })} roughness={0.75} clearcoat={0.35} clearcoatRoughness={0.45} />;
export const Gold: React.FC<{ c?: string }> = ({ c = "#ffc93c" }) => <meshStandardMaterial color={c} metalness={0.92} roughness={0.2} emissive="#7a4c00" emissiveIntensity={0.28} />;
/** otoczenie do odbić: bez niego metal jest matowy i ciemny */
export const Umgebung: React.FC<{ k: number }> = ({ k }) => { const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene); useLayoutEffect(() => { const p = new THREE.PMREMGenerator(gl), rt = p.fromScene(new RoomEnvironment(), 0.04); scene.environment = rt.texture; return () => { scene.environment = null; rt.dispose(); p.dispose(); }; }, [gl, scene]); (scene as any).environmentIntensity = k; return null; };
