// E12+: modele z Blendera (tools/blender/modelle12.py → public/stadt/m12/*.glb). Nazwa materiału = wykończenie, kolor i cień siedzą w wierzchołkach.
// Ładowane raz przed pierwszą klatką (ladeModelle w StadtE12 i Modelle). W testach node (stopy, kadr) nic się nie ładuje: Modell12 rysuje wtedy nic.
import React from "react";
import * as THREE from "three";
import { staticFile } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { V3 } from "./Hase9";
import { MAT } from "./Welt9";
import { pbr } from "./Pbr11";

export const INHALT12 = ["buecher", "pflanze", "globus", "kiste", "vasen", "akten", "topf", "pokal", "teddy"] as const;
export const RAHMEN12 = ["32", "22", "23", "11", "43"] as const;
export const NAMEN12 = ["mutter", "schrauber", "futter", "glas", "megafon", "auto", "roller", "laterne", "baum", "tisch", "teddy", "pflanze", "haken", "hydrant", "board", "bank", "tonne", "kuebel", "kasten", "boombox", "membran", "disko", ...RAHMEN12.map((n) => "rahmen" + n), ...INHALT12.map((n) => "in_" + n)] as string[];
/** cały świat z Blendera (tools/blender/welt12.py → public/stadt/w12) */
export const WELT12 = ["turm", "strasse0", "strasse1", "stand0", "stand1", "stand2", "cafe", "fahrrad", "briefkasten", "saeule", "kegel", "balkon0", "balkon1", "balkon2", "balkon3", ...["spaeti", "baecker", "nagel", "blumen", "handy", "barber", "gym", "fahrschule", "wohn1", "wohn2", "wohn3", "wohn4"].map((n) => "haus_" + n)];
type Teil = { m: string; g: THREE.BufferGeometry };
const M = new Map<string, Teil[]>();
let P: Promise<void> | null = null;
export const ladeModelle = () => (P ??= Promise.all([...NAMEN12, ...WELT12].map(async (n) => { const q = await new GLTFLoader().loadAsync(staticFile(`stadt/${WELT12.includes(n) ? "w12" : "m12"}/${n}.glb`)), T: Teil[] = []; q.scene.updateMatrixWorld(true); q.scene.traverse((o) => { const e = o as THREE.Mesh; if (!e.isMesh) return; const g = e.geometry.clone().applyMatrix4(e.matrixWorld); if (!g.attributes.color) throw new Error(`${n}: brak kolorów wierzchołków`); T.push({ m: (e.material as THREE.Material).name, g }); }); if (!T.length) throw new Error("pusty model " + n); M.set(n, T); })).then(() => undefined));

const C = new Map<string, THREE.Material>();
const S = THREE.MeshStandardMaterial, F = THREE.MeshPhysicalMaterial, relief = (rep: number, tief: number) => { const { normalMap } = pbr("plastered_wall", rep, rep, { farbe: false }); return { normalMap, normalScale: new THREE.Vector2(tief, tief) }; }, stoffR = (rep: number, tief: number) => { const { normalMap } = pbr("fabric_leather_02", rep, rep, { farbe: false }); return { normalMap, normalScale: new THREE.Vector2(tief, tief) }; };
/** wykończenia; farbe mnoży tylko lakier (biały w Blenderze = kolor nadaje film) */
const MATERIAL: Record<string, (c: string) => THREE.Material> = {
  lack: (c) => new F({ color: c, vertexColors: true, roughness: 0.34, clearcoat: 1, clearcoatRoughness: 0.08 }),
  chrom: () => new S({ vertexColors: true, metalness: 0.92, roughness: 0.16, emissive: "#5a6a86", emissiveIntensity: 0.16 }),
  metall: () => new S({ vertexColors: true, metalness: 0.75, roughness: 0.32 }),
  holz: () => new S({ vertexColors: true, map: (MAT.holz() as THREE.MeshStandardMaterial).map, ...pbr("brown_planks_03", 0.8, 0.8, { farbe: false, tief: 0.8 }) }),
  glas: () => new F({ vertexColors: true, transparent: true, opacity: 0.3, roughness: 0.04, clearcoat: 1, depthWrite: false, side: THREE.DoubleSide }),
  scheibe: () => new F({ vertexColors: true, transparent: true, opacity: 0.62, roughness: 0.05, clearcoat: 1 }),
  putz: () => new S({ vertexColors: true, roughness: 0.94, ...relief(0.45, 1.1) }),
  backstein: () => new S({ vertexColors: true, ...pbr("red_brick_03", 0.55, 0.55, { farbe: false, tief: 1.6 }) }),
  ziegel: () => new S({ vertexColors: true, roughness: 0.78, ...relief(1.6, 0.5) }),
  stein: () => new S({ vertexColors: true, roughness: 0.88, ...relief(0.9, 0.9) }),
  lackholz: () => new F({ vertexColors: true, roughness: 0.45, clearcoat: 0.35, clearcoatRoughness: 0.3 }),
  markise: () => new S({ vertexColors: true, roughness: 0.85, side: THREE.DoubleSide, ...stoffR(4, 0.5) }),
  scheibe2: () => new F({ vertexColors: true, transparent: true, opacity: 0.16, roughness: 0.03, clearcoat: 1, depthWrite: false }),
  leucht: () => new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }),
  blatt: () => new S({ vertexColors: true, roughness: 0.62, side: THREE.DoubleSide }),
  stoff: () => new S({ vertexColors: true, roughness: 0.92, ...stoffR(5, 0.8) }),
  fell: () => new F({ vertexColors: true, roughness: 1, sheen: 1, sheenRoughness: 0.5, sheenColor: new THREE.Color("#ffd9a8"), ...stoffR(9, 1.6) }),
  papier: () => new S({ vertexColors: true, roughness: 0.78 }),
  karton: () => new S({ vertexColors: true, roughness: 0.88, ...relief(3, 0.3) }),
  gummi: () => new S({ vertexColors: true, roughness: 0.82 }),
  ton: () => new S({ vertexColors: true, roughness: 0.8, ...relief(2, 0.6) }),
  keramik: () => new F({ vertexColors: true, roughness: 0.25, clearcoat: 0.8, clearcoatRoughness: 0.1 }),
  rinde: () => new S({ vertexColors: true, roughness: 0.95, ...relief(1.2, 2) }),
  plastik: () => new S({ vertexColors: true, roughness: 0.42 }) };
export const material12 = (m: string, farbe = "#ffffff") => { const k = m + (m === "lack" ? farbe : ""); let x = C.get(k); if (!x) { if (!MATERIAL[m]) throw new Error("nieznane wykończenie " + m); C.set(k, (x = MATERIAL[m](farbe))); } return x; };
/** model stoi na y = 0, przód +z (auto i hulajnoga: przód +x) */
export const Modell12: React.FC<{ n: string; p?: V3; r?: V3 | number; s?: number | V3; farbe?: string }> = ({ n, p = [0, 0, 0], r = 0, s = 1, farbe }) => <group position={p} rotation={typeof r === "number" ? [0, r, 0] : r} scale={s}>{(M.get(n) ?? []).map((q, i) => { const durch = q.m === "glas" || q.m.startsWith("scheibe") || q.m === "leucht"; return <mesh key={i} geometry={q.g} material={material12(q.m, farbe)} castShadow={!durch} receiveShadow={!durch} renderOrder={q.m === "glas" ? 2 : 0} />; })}</group>;
