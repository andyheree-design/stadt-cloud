// E08: autobus przegubowy. Train = zewnątrz (instancje: 1..60 wagonów), Abteil = wnętrze (bus / schule / doener / pool / disco).
// Układ wagonu: przód = +z, drzwi po stronie −x (prawa strona jazdy), podłoga y=0,34.
import React, { useMemo } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { Guy, Mode, block } from "./Crowd";
import { Sign } from "./PropsE04";

export type V3 = [number, number, number];
export const WL = 4.2, WW = 1.7, WH = 2.12, STEP = 4.72, FLOOR = 0.34;
type Kind = "front" | "mid" | "tail";
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.5, ...o });
const MATS: Record<string, () => THREE.Material> = {
  paint: () => std({ color: "#ffc21a", roughness: 0.35 }), stripe: () => std({ color: "#1f5fd6", roughness: 0.4 }), dark: () => std({ color: "#23262d", roughness: 0.7 }), tire: () => std({ color: "#17181b", roughness: 0.9 }),
  chrome: () => std({ color: "#dfe3e8", metalness: 0.7, roughness: 0.25 }), glass: () => std({ color: "#bfe6ff", transparent: true, opacity: 0.22, roughness: 0.05, depthWrite: false }), roof: () => std({ color: "#ffd452", roughness: 0.5 }),
  light: () => std({ color: "#fffbe0", emissive: "#fff3b0", emissiveIntensity: 1.6 }), tail: () => std({ color: "#ff2a1f", emissive: "#ff1408", emissiveIntensity: 2.2 }), blink: () => std({ color: "#ff9a1f", emissive: "#ff8a00", emissiveIntensity: 1 }), seat: () => std({ color: "#2f6fe0", roughness: 0.8 }), floor: () => std({ color: "#7e8590", roughness: 0.9 }), led: () => std({ color: "#101418", roughness: 0.4 }),
};
const matC: Record<string, THREE.Material> = {}; const mat = (k: string) => (matC[k] ??= MATS[k]());
type Parts = Map<string, THREE.BufferGeometry[]>;
const add = (P: Parts, k: string, g: THREE.BufferGeometry, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const q = g.index ? g.toNonIndexed() : g; q.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(1, 1, 1)));
  for (const a of Object.keys(q.attributes)) if (!["position", "normal", "uv"].includes(a)) q.deleteAttribute(a); (P.get(k) ?? P.set(k, []).get(k)!).push(q); };
const bx = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d), rb = (w: number, h: number, d: number, r = 0.06) => new RoundedBoxGeometry(w, h, d, 3, r);
const cyl = (r: number, h: number, n = 24) => new THREE.CylinderGeometry(r, r, h, n);
const done = (P: Parts) => [...P].map(([k, l]) => ({ k, g: mergeGeometries(l, false)! }));
const cache = new Map<string, { k: string; g: THREE.BufferGeometry }[]>();
const wagon = (kind: Kind, open: boolean, door: boolean) => {
  const key = kind + open + door, hit = cache.get(key); if (hit) return hit;
  const P: Parts = new Map(), hx = WW / 2, hz = WL / 2, y0 = 0.26, y1 = 1.02, y2 = 1.86;
  const wall = (s: number, z0: number, z1: number) => { const L = z1 - z0, c = (z0 + z1) / 2; add(P, "paint", rb(0.08, y1 - y0, L, 0.03), s * (hx - 0.04), (y0 + y1) / 2, c); add(P, "stripe", bx(0.02, 0.13, L), s * hx, 0.78, c); add(P, "glass", bx(0.02, y2 - y1, L), s * (hx - 0.05), (y1 + y2) / 2, c); add(P, "dark", bx(0.05, 0.05, L), s * (hx - 0.03), y1 + 0.01, c); add(P, "paint", bx(0.08, 0.12, L), s * (hx - 0.04), y2 + 0.02, c); };
  wall(1, -hz, hz); wall(-1, -hz, -0.55); wall(-1, 0.55, hz);
  for (const s of [-1, 1]) for (const z of [-hz + 0.05, -1.32, -0.58, 0.58, 1.32, hz - 0.05]) add(P, "dark", bx(0.07, y2 - y1, 0.09), s * (hx - 0.04), (y1 + y2) / 2, z);
  // drzwi: rama + (zamknięte) dwa skrzydła
  add(P, "dark", bx(0.1, 0.1, 1.1), -hx + 0.04, y2 + 0.03, 0); add(P, "dark", bx(0.14, 0.05, 1.1), -hx + 0.05, FLOOR - 0.02, 0);
  if (!door) for (const s of [-1, 1]) { add(P, "paint", bx(0.05, 0.42, 0.5), -hx + 0.02, 0.57, s * 0.265); add(P, "glass", bx(0.03, 1.0, 0.44), -hx + 0.02, 1.3, s * 0.265); for (const q of [-0.23, 0.23]) add(P, "dark", bx(0.06, 1.5, 0.05), -hx + 0.02, 1.08, s * 0.265 + q); }
  add(P, "floor", bx(WW - 0.1, 0.06, WL), 0, FLOOR - 0.03, 0); add(P, "dark", bx(WW - 0.25, 0.16, WL - 0.3), 0, 0.2, 0);
  if (!open) { add(P, "roof", rb(WW, 0.2, WL, 0.09), 0, y2 + 0.16, 0); add(P, "roof", rb(1.0, 0.16, 1.5, 0.06), 0, y2 + 0.3, -0.4); }
  for (const s of [-1, 1]) for (const z of [-1.4, 1.4]) { add(P, "tire", cyl(0.27, 0.2), s * (hx - 0.08), 0.27, z, 0, 0, Math.PI / 2); add(P, "chrome", cyl(0.13, 0.22, 16), s * (hx - 0.07), 0.27, z, 0, 0, Math.PI / 2); }
  for (const s of [-1, 1]) for (const z of [-1.6, -0.95, 0.95, 1.6]) { if (s < 0 && Math.abs(z) < 1) continue; add(P, "seat", rb(0.46, 0.08, 0.44, 0.03), s * 0.5, FLOOR + 0.3, z); add(P, "seat", rb(0.46, 0.5, 0.07, 0.03), s * 0.5, FLOOR + 0.55, z - 0.24); }
  if (kind === "front") {
    add(P, "paint", rb(WW, y1 - y0 + 0.06, 0.12, 0.05), 0, (y0 + y1) / 2, hz); add(P, "stripe", bx(WW - 0.1, 0.13, 0.02), 0, 0.92, hz + 0.065); add(P, "glass", bx(WW - 0.14, y2 - y1 - 0.02, 0.03), 0, (y1 + y2) / 2, hz + 0.01);
    for (const s of [-1, 1]) { add(P, "dark", bx(0.08, y2 - y1, 0.1), s * (hx - 0.05), (y1 + y2) / 2, hz); add(P, "light", cyl(0.13, 0.06), s * 0.58, 0.62, hz + 0.06, Math.PI / 2); add(P, "chrome", cyl(0.16, 0.04), s * 0.58, 0.62, hz + 0.05, Math.PI / 2); add(P, "blink", bx(0.12, 0.08, 0.04), s * 0.75, 0.42, hz + 0.06);
      add(P, "dark", bx(0.05, 0.34, 0.16), s * (hx + 0.16), 1.55, hz + 0.1); add(P, "dark", bx(0.2, 0.04, 0.04), s * (hx + 0.07), 1.74, hz + 0.06); add(P, "dark", bx(0.02, 0.5, 0.02), s * 0.3, 1.2, hz + 0.05, 0, 0, s * 0.7); }
    add(P, "led", rb(WW - 0.1, 0.34, 0.14, 0.05), 0, y2 + 0.18, hz - 0.02); add(P, "dark", rb(WW, 0.14, 0.16, 0.05), 0, 0.3, hz + 0.04); add(P, "chrome", bx(0.5, 0.16, 0.02), 0, 0.64, hz + 0.065); add(P, "dark", bx(0.42, 0.03, 0.03), 0, 0.68, hz + 0.07); add(P, "dark", bx(0.42, 0.03, 0.03), 0, 0.61, hz + 0.07);
  }
  if (kind === "tail") {
    add(P, "paint", rb(WW, y1 - y0 + 0.06, 0.12, 0.05), 0, (y0 + y1) / 2, -hz); add(P, "stripe", bx(WW - 0.1, 0.13, 0.02), 0, 0.92, -hz - 0.065); add(P, "glass", bx(WW - 0.3, y2 - y1 - 0.1, 0.03), 0, (y1 + y2) / 2, -hz);
    for (const s of [-1, 1]) { add(P, "paint", bx(0.16, y2 - y1, 0.1), s * (hx - 0.08), (y1 + y2) / 2, -hz); add(P, "tail", rb(0.2, 0.34, 0.06, 0.03), s * 0.68, 0.62, -hz - 0.07); add(P, "blink", bx(0.18, 0.1, 0.05), s * 0.68, 0.38, -hz - 0.07); add(P, "tail", bx(0.16, 0.07, 0.04), s * 0.6, y2 + 0.14, -hz - 0.02); }
    add(P, "dark", rb(WW, 0.14, 0.16, 0.05), 0, 0.28, -hz - 0.04); add(P, "chrome", bx(0.5, 0.15, 0.02), 0, 0.5, -hz - 0.07);
  } else for (let i = 0; i < 6; i++) add(P, "dark", rb(WW * (i % 2 ? 0.84 : 0.94), 1.6, 0.085, 0.02), 0, 1.12, -hz - 0.05 - i * 0.085);
  const r = done(P); cache.set(key, r); return r;
};
export type Car = { x: number; z: number; ry?: number; y?: number; rz?: number };
const Wagons: React.FC<{ kind: Kind; cars: Car[]; scale: number; open: boolean; door: boolean }> = ({ kind, cars, scale, open, door }) => {
  const ms = useMemo(() => wagon(kind, open, door).map(({ k, g }) => { const m = new THREE.InstancedMesh(g, mat(k), Math.max(1, cars.length)); m.castShadow = k !== "glass"; m.receiveShadow = k !== "glass"; m.frustumCulled = false; return m; }), [kind, open, door, cars.length]);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  cars.forEach((c, i) => { M.compose(new THREE.Vector3(c.x, c.y ?? 0, c.z), Q.setFromEuler(E.set(0, c.ry ?? 0, c.rz ?? 0)), new THREE.Vector3(scale, scale, scale)); ms.forEach((m) => m.setMatrixAt(i, M)); });
  ms.forEach((m) => { m.count = cars.length; m.instanceMatrix.needsUpdate = true; });
  return <>{ms.map((m, i) => <primitive key={i} object={m} />)}</>;
};
/** cars[0] = przód; ostatni = tył (gdy tail). door 0..1 = drzwi przedniego wagonu; led = tekst na czole */
export const Train: React.FC<{ cars: Car[]; scale?: number; open?: boolean; tail?: boolean; head?: boolean; door?: number; led?: string; tailText?: string }> = ({ cars, scale = 1, open = false, tail = true, head = true, door, led = "67 RUNDFAHRT", tailText }) => {
  const c0 = cars[0], cz = cars[cars.length - 1], a = head ? 1 : 0, b = tail && cars.length > a ? cars.length - 1 : cars.length, od = door !== undefined, hx = -WW / 2 - 0.03;
  return <>
    {head && <Wagons kind="front" cars={[c0]} scale={scale} open={open} door={od} />}
    {b > a && <Wagons kind="mid" cars={cars.slice(a, b)} scale={scale} open={open} door={false} />}
    {tail && cars.length > a && <Wagons kind="tail" cars={[cz]} scale={scale} open={open} door={false} />}
    {head && <group position={[c0.x, c0.y ?? 0, c0.z]} rotation={[0, c0.ry ?? 0, c0.rz ?? 0]} scale={scale}>
      <Sign p={[0, 2.04, WL / 2 + 0.056]} w={1.46} h={0.25} text={led} bg="#101418" fg="#ffb21a" glow={1.1} px={fit(led, 1.46, 0.25)} />
      {od && [-1, 1].map((s) => <group key={s} position={[hx, 0, s * (0.265 + 0.47 * door!)]}><mesh position={[0, 0.57, 0]} castShadow><boxGeometry args={[0.05, 0.42, 0.5]} /><primitive object={mat("paint")} attach="material" /></mesh><mesh position={[0, 1.3, 0]}><boxGeometry args={[0.03, 1.0, 0.44]} /><primitive object={mat("glass")} attach="material" /></mesh>{[-0.23, 0.23].map((q) => <mesh key={q} position={[0, 1.08, q]}><boxGeometry args={[0.06, 1.5, 0.05]} /><primitive object={mat("dark")} attach="material" /></mesh>)}</group>)}
    </group>}
    {tail && tailText && <group position={[cz.x, cz.y ?? 0, cz.z]} rotation={[0, cz.ry ?? 0, 0]} scale={scale}><Sign p={[0, 0.76, -WL / 2 - 0.08]} w={0.98} h={0.2} text={tailText} bg="#111" fg="#ffb21a" ry={Math.PI} glow={0.9} px={fit(tailText, 0.98, 0.2)} /></group>}
  </>;
};
export const fit = (s: string, w: number, h: number) => Math.round(Math.min(1024 * h / w * 0.78, 1024 * 0.94 / (0.66 * s.length)));
/** szyld z dopasowanym tekstem */
export const Tafel: React.FC<{ p: V3; w: number; h: number; text: string; bg?: string; fg?: string; ry?: number; glow?: number }> = (q) => <><mesh position={[q.p[0] - Math.sin(q.ry ?? 0) * 0.02, q.p[1], q.p[2] - Math.cos(q.ry ?? 0) * 0.02]} rotation={[0, q.ry ?? 0, 0]} castShadow><boxGeometry args={[q.w + 0.05, q.h + 0.05, 0.03]} /><meshStandardMaterial color="#222" /></mesh><Sign {...q} px={fit(q.text, q.w, q.h)} /></>;
/** prosty skład: n wagonów, czoło w (x,z) patrzy w +z */
export const line = (n: number, x: number, z: number): Car[] => [...Array(n)].map((_, i) => ({ x, z: z - i * STEP }));
/** pasażerowie w oknach prostego składu */
export const riders = (cars: Car[], m: Mode = "sit", per = 6): Guy[] => cars.flatMap((c, i) => [...Array(per)].map((_, k) => { const s = k % 2 ? -1 : 1, z = [-1.55, -0.95, 0.95, 1.6, 0.2, -0.3, 1.25, -1.25][k % 8]; return { p: [c.x + (m === "sit" ? s * 0.45 : s * 0.38), (c.y ?? 0) + FLOOR, c.z + z] as V3, r: (s < 0 ? -1 : 1) * (0.5 + ((i * 7 + k * 3) % 5) * 0.2), m, s: 0.92 }; }));

// ───────── wnętrze ─────────
export const AW = 2.9, AH = 2.35; const Z0 = -9, Z1 = 4.6;
let pano: THREE.CanvasTexture | null = null;
export const panorama = () => { if (pano) return pano; const c = document.createElement("canvas"); c.width = 2048; c.height = 512; const g = c.getContext("2d")!; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const q = g.createLinearGradient(0, 0, 0, 512); q.addColorStop(0, "#5fb4f5"); q.addColorStop(0.7, "#cdeaff"); g.fillStyle = q; g.fillRect(0, 0, 2048, 512); g.fillStyle = "#fff"; for (let i = 0; i < 9; i++) { const x = r() * 2048, y = 40 + r() * 110; for (let k = 0; k < 4; k++) { g.beginPath(); g.ellipse(x + k * 32, y + (k % 2) * 10, 38, 20, 0, 0, 7); g.fill(); } }
  g.fillStyle = "#5cb043"; g.fillRect(0, 400, 2048, 112); g.fillStyle = "#8f959e"; g.fillRect(0, 452, 2048, 60);
  const col = ["#e88a5a", "#f3d9a4", "#c8553d", "#9cc4e4", "#f7efe0", "#d98aa8", "#a6c98a"]; for (let i = 0; i < 12; i++) { const x = i * 171 + 8, w = 128 + r() * 34, h = 170 + r() * 130, y = 440 - h; g.fillStyle = col[i % 7]; g.fillRect(x, y, w, h); g.fillStyle = "#8a4433"; g.beginPath(); g.moveTo(x - 10, y); g.lineTo(x + w / 2, y - 62); g.lineTo(x + w + 10, y); g.fill();
    for (let a = 0; a < 3; a++) for (let b = 0; b < Math.floor(h / 72); b++) { g.fillStyle = "#fff"; g.fillRect(x + 14 + a * (w - 24) / 3, y + 18 + b * 66, 30, 40); g.fillStyle = "#5a86a8"; g.fillRect(x + 18 + a * (w - 24) / 3, y + 22 + b * 66, 22, 32); }
    if (i % 2) { g.fillStyle = "#6b4a2b"; g.fillRect(x + w - 2, 380, 10, 72); g.fillStyle = "#3d9440"; g.beginPath(); g.arc(x + w + 3, 360, 40, 0, 7); g.fill(); } }
  pano = new THREE.CanvasTexture(c); pano.colorSpace = THREE.SRGBColorSpace; pano.wrapS = THREE.RepeatWrapping; return pano; };
export type AKind = "bus" | "schule" | "doener" | "pool" | "disco";
const COL: Record<AKind, { wall: string; floor: string; band: string }> = { bus: { wall: "#f4f1e6", floor: "#6f7d92", band: "#ffc21a" }, schule: { wall: "#ffe7b0", floor: "#c08a52", band: "#3cba54" }, doener: { wall: "#fff0dc", floor: "#b9483a", band: "#d62b2b" }, pool: { wall: "#d9f4ff", floor: "#2fb4ea", band: "#19b5b0" }, disco: { wall: "#e7d6ff", floor: "#5a3a9a", band: "#ff4fa0" } };
export const SEATS: V3[] = [...Array(9)].flatMap((_, j) => [-1, 1].map((s) => [s * 1.0, 0, 0.9 - j * 1.05] as V3));
export const sitters = (zMax = 1): Guy[] => SEATS.filter((s) => s[2] < zMax).map((p) => ({ p, r: 0, m: "sit" as Mode }));
export const standers = (zMax = 0.6, n = 14, m: Mode = "stand"): Guy[] => [...Array(n)].map((_, i) => ({ p: [(i % 2 ? 0.34 : -0.34) + Math.sin(i * 9) * 0.07, 0, zMax - 0.35 - Math.floor(i / 2) * 0.95 - (i % 2) * 0.4] as V3, r: Math.sin(i * 5) * 0.35, m }));
export const Abteil: React.FC<{ kind?: AKind; t: number; speed?: number; label?: string; seats?: boolean }> = ({ kind = "bus", t, speed = 1, label = "WAGEN 1", seats = true }) => {
  const C = COL[kind], L = Z1 - Z0, zc = (Z0 + Z1) / 2;
  const geo = useMemo(() => { const P: Parts = new Map();
    for (const s of [-1, 1]) { add(P, "wall", bx(0.08, 0.86, L), s * AW / 2, 0.43, zc); add(P, "band", bx(0.02, 0.12, L), s * (AW / 2 - 0.05), 0.78, zc); add(P, "wall", bx(0.08, 0.5, L), s * AW / 2, AH - 0.25, zc); add(P, "dark", bx(0.1, 0.04, L), s * (AW / 2 - 0.01), 0.88, zc); add(P, "dark", bx(0.1, 0.04, L), s * (AW / 2 - 0.01), AH - 0.5, zc);
      for (let z = Z0; z <= Z1; z += 2.1) add(P, "wall", bx(0.09, 1.1, 0.16), s * AW / 2, 1.36, z);
      add(P, "strip", bx(0.24, 0.03, L), s * 0.75, AH - 0.02, zc); add(P, "pole", cyl(0.022, L, 10), s * 0.62, AH - 0.32, zc, Math.PI / 2);
      for (let z = Z0 + 0.6; z <= 0.4; z += 2.1) add(P, "pole", cyl(0.024, AH, 10), s * 0.62, AH / 2, z);
      if (seats) for (let z = Z0 + 0.3; z <= 1.2; z += 0.7) { add(P, "dark", bx(0.03, 0.2, 0.02), s * 0.62, AH - 0.44, z); add(P, "band", new THREE.TorusGeometry(0.06, 0.014, 8, 16), s * 0.62, AH - 0.6, z); } }
    add(P, "ceil", bx(AW, 0.06, L), 0, AH + 0.03, zc);
    add(P, "wall", bx(0.95, AH, 0.08), -0.98, AH / 2, Z0); add(P, "wall", bx(0.95, AH, 0.08), 0.98, AH / 2, Z0); add(P, "wall", bx(1.1, 0.55, 0.08), 0, AH - 0.27, Z0); add(P, "dark", bx(1.1, 1.85, 0.05), 0, 0.92, Z0 - 0.4);
    if (seats) for (const [x, , z] of SEATS) { add(P, "seat", rb(0.56, 0.1, 0.5, 0.04), x, 0.15, z + 0.08); add(P, "seat", rb(0.56, 0.72, 0.09, 0.04), x, 0.55, z - 0.2); add(P, "band", rb(0.58, 0.07, 0.11, 0.03), x, 0.93, z - 0.2); add(P, "dark", bx(0.08, 0.2, 0.3), x, 0.06, z); }
    return done(P); }, [seats]);
  const mats = useMemo<Record<string, THREE.Material>>(() => ({ wall: std({ color: C.wall, roughness: 0.6 }), band: std({ color: C.band, roughness: 0.45 }), dark: std({ color: "#2b2f38", roughness: 0.7 }), strip: std({ color: "#fff", emissive: "#fffbe8", emissiveIntensity: 1.1 }), pole: std({ color: "#ffb400", roughness: 0.3, metalness: 0.2 }), ceil: std({ color: "#ffffff", roughness: 0.8 }), seat: std({ color: kind === "disco" ? "#ff4fa0" : "#2f6fe0", roughness: 0.75 }) }), [kind]);
  const tex = useMemo(() => [-1, 1].map((s) => { const q = panorama().clone(); q.repeat.set(s * 1.6, 1); q.needsUpdate = true; return q; }), []);
  tex.forEach((q, i) => { q.offset.x = (i ? 1 : -1) * t * 0.22 * speed; });
  const disco = kind === "disco", hue = (k: number) => new THREE.Color().setHSL((t * 0.9 + k / 3) % 1, 1, 0.55);
  return <>
    <color attach="background" args={["#bfe3fa"]} />
    <hemisphereLight args={["#ffffff", "#a99c8c", disco ? 1.3 : 2.1]} /><directionalLight position={[2.2, 5, 7]} intensity={disco ? 1.2 : 2.1} color="#fff4e0" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={6} shadow-camera-bottom={-8} shadow-bias={-0.0006} shadow-normalBias={0.02} />
    <directionalLight position={[-6, 3, -2]} intensity={0.9} color="#d8ecff" />
    {disco && [0, 1, 2].map((k) => <pointLight key={k} position={[Math.sin(t * 3 + k * 2) * 1.1, 1.9, -0.6 - k * 1.8]} color={hue(k)} intensity={9} distance={5} decay={1.4} />)}
    {geo.map(({ k, g }) => <mesh key={k} geometry={g} material={mats[k]} castShadow={k === "seat"} receiveShadow />)}
    <mesh position={[0, -0.03, zc]} receiveShadow><boxGeometry args={[AW, 0.06, L]} /><meshStandardMaterial color={C.floor} roughness={kind === "pool" ? 0.08 : 0.85} /></mesh>
    {tex.map((q, i) => <mesh key={i} position={[(i ? 1 : -1) * 3.4, 1.5, zc - 2]} rotation={[0, i ? -Math.PI / 2 : Math.PI / 2, 0]}><planeGeometry args={[26, 5]} /><meshBasicMaterial map={q} toneMapped={false} /></mesh>)}
    <Tafel p={[0, AH - 0.26, Z0 + 0.09]} w={1.5} h={0.34} text={label} bg="#101418" fg="#ffb21a" glow={1.1} />
    {disco && <mesh position={[0, AH - 0.38, -1.2]} rotation={[0, t * 2, 0]}><icosahedronGeometry args={[0.24, 2]} /><meshStandardMaterial color="#fff" metalness={0.6} roughness={0.15} flatShading emissive="#c8b8ff" emissiveIntensity={0.35} /></mesh>}
  </>;
};
/** kierowca: kierownica + pulpit, z = pozycja kierowcy (patrzy w +z) */
export const Cockpit: React.FC<{ z?: number; turn?: number; x?: number; seat?: boolean }> = ({ z = 1.4, turn = 0, x = 0, seat = true }) => <group position={[x, 0, z]}>
  {seat && <><mesh position={[0, 0.14, 0.05]} castShadow><boxGeometry args={[0.62, 0.12, 0.56]} /><meshStandardMaterial color="#2f6fe0" roughness={0.75} /></mesh><mesh position={[0, 0.7, -0.27]} castShadow><boxGeometry args={[0.62, 0.95, 0.12]} /><meshStandardMaterial color="#2f6fe0" roughness={0.75} /></mesh></>}
  <group position={[0, 0.56, 0.62]} rotation={[-0.75, 0, 0]}><group rotation={[0, 0, turn]}><mesh castShadow><torusGeometry args={[0.31, 0.035, 14, 40]} /><meshStandardMaterial color="#1b1d22" roughness={0.4} /></mesh>{[0, 2.1, 4.2].map((a) => <mesh key={a} position={[Math.cos(a + 0.52) * 0.15, Math.sin(a + 0.52) * 0.15, 0]} rotation={[0, 0, a + 0.52]}><boxGeometry args={[0.3, 0.05, 0.03]} /><meshStandardMaterial color="#1b1d22" /></mesh>)}<mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.09, 0.09, 0.05, 24]} /><meshStandardMaterial color="#ffc21a" /></mesh></group></group>
  <mesh position={[0, 0.2, 0.95]} castShadow receiveShadow><boxGeometry args={[1.9, 0.42, 0.34]} /><meshStandardMaterial color="#59616f" roughness={0.6} /></mesh>
</group>;
export { block };
