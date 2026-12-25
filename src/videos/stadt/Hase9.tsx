// E09: świat = gigantyczny zając Patrick z miastem na grzbiecie (WZOR-GOOPIE-2026-12-25). Zając patrzy w +z, grzbiet w (0,0,0) ma y≈0.
import React, { useMemo } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { ctex } from "./Tex";
import { Ball, Box } from "./Tiere";
import { M7 } from "./R7";

export type V3 = [number, number, number];
const PI = Math.PI;
export const rnd = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
export const FELL = "#cf9155", FELL_D = "#a8683a", BAUCH = "#fff1da", ROSA = "#ff9d9a";
type Ell = { c: V3; r: V3 };
const RUMPF: Ell = { c: [0, -30, 0], r: [31, 30, 50] }, KOPF: Ell = { c: [0, 0, 58], r: [21, 20, 22] };
const topY = (e: Ell, x: number, z: number) => { const q = 1 - ((x - e.c[0]) / e.r[0]) ** 2 - ((z - e.c[2]) / e.r[2]) ** 2; return q > 0 ? e.c[1] + e.r[1] * Math.sqrt(q) : -99; };
/** wysokość futra pod nogami */
export const surf = (x: number, z: number) => Math.max(topY(RUMPF, x, z), topY(KOPF, x, z));
export const on = (x: number, z: number, dy = 0): V3 => [x, surf(x, z) + dy, z];
export const BODEN = -72;
/** okolice: grzbiet (rynek), głowa przy lewym uchu, nos */
export const OHR: V3 = [8, surf(8, 63), 63], NASE: V3 = [0, 1.2, 81.5];

const fellTex = () => ctex("fell9", 512, 512, (g, r) => { g.fillStyle = FELL; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 5200; i++) { const x = r() * 512, y = r() * 512, l = 8 + r() * 20; g.strokeStyle = r() > 0.5 ? `rgba(255,214,150,${0.1 + r() * 0.16})` : `rgba(105,55,22,${0.08 + r() * 0.16})`; g.lineWidth = 1 + r() * 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 7, y + l); g.stroke(); } });
const fellMat = (() => { let m: THREE.MeshStandardMaterial | null = null; return () => { if (m) return m; const t = fellTex().clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(14, 9); t.needsUpdate = true; m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.92 }); return m; }; })();

// ───────── źdźbła futra (instancje) ─────────
const halmGeo = (() => { let g: THREE.BufferGeometry | null = null; return () => { if (g) return g; g = new THREE.ConeGeometry(0.055, 1, 4, 3); g.translate(0, 0.5, 0); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setZ(i, p.getZ(i) - y * y * 0.34); } g.computeVertexNormals(); return g; }; })();
const COL = ["#8a5128", "#a8683a", "#c98a50", "#dca468", "#6f3f1d"].map((c) => new THREE.Color(c));
/** gęste futro wokół punktu: wysokie dalej od postaci, przy nogach krótko przycięte (czytelna sylwetka) */
export const Fell: React.FC<{ c: [number, number]; n?: number; r?: number; frei?: number; len?: number; seed?: number; gasse?: (x: number, z: number) => boolean; w?: number }> = ({ c, n = 5200, r = 17, frei = 2.4, len = 2.6, seed = 1, gasse, w = 1 }) => {
  const m = useMemo(() => {
    const im = new THREE.InstancedMesh(halmGeo(), new THREE.MeshStandardMaterial({ roughness: 0.8 }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(); let k = 0;
    for (let i = 0; i < n * 3 && k < n; i++) { const a = rnd(i, seed) * PI * 2, d = Math.sqrt(rnd(i, seed + 1)) * r, x = c[0] + Math.cos(a) * d, z = c[1] + Math.sin(a) * d, y = surf(x, z); if (y < -40 || gasse?.(x, z)) continue;
      const nah = Math.min(1, Math.max(0, (d - frei) / 2.2)), l = (0.1 + nah * len) * (0.6 + rnd(i, seed + 2) * 0.7);
      M.compose(new THREE.Vector3(x, y - 0.06, z), Q.setFromEuler(E.set((rnd(i, seed + 3) - 0.6) * 0.5, rnd(i, seed + 4) * 1.2 - 0.6, (rnd(i, seed + 5) - 0.5) * 0.5)), new THREE.Vector3(w, l, w)); im.setMatrixAt(k, M); im.setColorAt(k, COL[Math.floor(rnd(i, seed + 6) * COL.length)]); k++; }
    im.count = k; im.castShadow = im.receiveShadow = true; im.frustumCulled = false; return im;
  }, [c[0], c[1], n, r, frei, len, seed, w]);
  return <primitive object={m} />;
};
/** kosmyki na całym zającu (widok z daleka) */
const FellFern: React.FC = () => { const m = useMemo(() => { const n = 9000, im = new THREE.InstancedMesh(halmGeo(), new THREE.MeshStandardMaterial({ roughness: 0.9 }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < n; i++) { const e = i % 4 ? RUMPF : KOPF, y = 1 - 1.75 * rnd(i, 21), a = rnd(i, 22) * PI * 2, q = Math.sqrt(Math.max(0, 1 - y * y)), d = new THREE.Vector3(Math.cos(a) * q, y, Math.sin(a) * q); const vorn = e === KOPF && d.z > 0.35, l = vorn ? 0.01 : 2.2 + rnd(i, 23) * 1.8;
    const N = d.clone().add(new THREE.Vector3(0, -0.25, -0.9)).normalize(); M.compose(new THREE.Vector3(e.c[0] + d.x * e.r[0], e.c[1] + d.y * e.r[1] - 0.2, e.c[2] + d.z * e.r[2]), Q.setFromUnitVectors(up, N), vorn ? new THREE.Vector3(0, 0, 0) : new THREE.Vector3(7, l, 7)); im.setMatrixAt(i, M); im.setColorAt(i, COL[1 + Math.floor(rnd(i, 24) * 3)]); }
  im.castShadow = im.receiveShadow = true; im.frustumCulled = false; return im; }, []); return <primitive object={m} />; };

// ───────── domy na grzbiecie (instancje) ─────────
const fassade = () => ctex("fassade9", 256, 256, (g) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#6b3d20"; for (const y of [0, 120, 240]) g.fillRect(0, y, 256, 16); for (const x of [0, 80, 160, 240]) g.fillRect(x, 0, 16, 256); g.strokeStyle = "#6b3d20"; g.lineWidth = 13; g.beginPath(); g.moveTo(16, 120); g.lineTo(80, 16); g.moveTo(240, 120); g.lineTo(176, 16); g.stroke(); for (const [x, y] of [[104, 40], [28, 160], [186, 160]]) { g.fillStyle = "#ffd98a"; g.fillRect(x, y, 44, 52); g.strokeStyle = "#fff"; g.lineWidth = 6; g.strokeRect(x, y, 44, 52); g.beginPath(); g.moveTo(x + 22, y); g.lineTo(x + 22, y + 52); g.stroke(); } g.fillStyle = "#8a4a22"; g.fillRect(104, 160, 50, 96); });
const HAUS: { x: number; z: number; r: number; s: number }[] = [];
for (let i = 0; i < 900 && HAUS.length < 210; i++) { const kopf = i % 9 === 0, x = (rnd(i, 1) - 0.5) * (kopf ? 26 : 46), z = kopf ? 44 + rnd(i, 2) * 16 : -40 + rnd(i, 2) * 76, y = surf(x, z), s = 0.9 + rnd(i, 3) * 0.55;
  if (y < (kopf ? 10 : -9) || Math.hypot(x, z - 2) < 7.5 || Math.abs(x) < 1.8 || Math.hypot(x - OHR[0], z - OHR[2]) < 8 || Math.hypot(x + 8, z - OHR[2]) < 6 || HAUS.some((h) => Math.hypot(h.x - x, h.z - z) < 2.5)) continue; HAUS.push({ x, z, r: Math.round(rnd(i, 4) * 4) * (PI / 2) + (rnd(i, 5) - 0.5) * 0.3, s }); }
const dachGeo = () => { const s = new THREE.Shape([new THREE.Vector2(-1.15, 0), new THREE.Vector2(1.15, 0), new THREE.Vector2(0, 1.15)]), g = new THREE.ExtrudeGeometry(s, { depth: 1.9, bevelEnabled: false }); g.translate(0, 0, -0.95); return g; };
export const Stadt9: React.FC<{ hop?: (i: number) => number; ohne?: (x: number, z: number) => boolean }> = ({ hop, ohne }) => {
  const M = useMemo(() => { const n = HAUS.length, a = new THREE.InstancedMesh(new THREE.BoxGeometry(1.9, 1.7, 1.6), new THREE.MeshStandardMaterial({ map: fassade(), roughness: 0.85 }), n), b = new THREE.InstancedMesh(dachGeo(), new THREE.MeshStandardMaterial({ roughness: 0.75 }), n), c = new THREE.InstancedMesh(new THREE.BoxGeometry(0.3, 0.9, 0.3), new THREE.MeshStandardMaterial({ color: "#8f4a35", roughness: 0.9 }), n);
    const W = ["#fff4dc", "#ffe0a8", "#ffd0c0", "#dff0ff", "#e6f5d0"], D = ["#d8402c", "#c23322", "#e8622e", "#b52f3a", "#d9512a"]; for (let i = 0; i < n; i++) { a.setColorAt(i, new THREE.Color(W[i % 5])); b.setColorAt(i, new THREE.Color(D[(i * 3) % 5])); } [a, b, c].forEach((m) => { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; }); return { a, b, c }; }, []);
  const O = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
  HAUS.forEach((h, i) => { const y = surf(h.x, h.z) - 0.25 + (hop?.(i) ?? 0), s = ohne?.(h.x, h.z) ? 0.0001 : h.s, S = new THREE.Vector3(s, s, s); Q.setFromEuler(E.set((hop?.(i) ?? 0) * 0.06, h.r, (hop?.(i) ?? 0) * 0.05 * (i % 2 ? 1 : -1)));
    const at = (dx: number, dy: number, dz: number) => { const v = new THREE.Vector3(dx, dy, dz).multiplyScalar(s).applyQuaternion(Q); return v.add(new THREE.Vector3(h.x, y, h.z)); };
    M.a.setMatrixAt(i, O.compose(at(0, 0.85, 0), Q, S)); M.b.setMatrixAt(i, O.compose(at(0, 1.68, 0), Q, S)); M.c.setMatrixAt(i, O.compose(at(0.5, 2.5, 0.3), Q, S)); });
  [M.a, M.b, M.c].forEach((m) => { m.instanceMatrix.needsUpdate = true; }); return <><primitive object={M.a} /><primitive object={M.b} /><primitive object={M.c} /></>;
};

// ───────── ucho ─────────
const ohrGeo = (innen: boolean) => { const g = new THREE.SphereGeometry(1, 48, 40), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 - 0.32 * Math.max(0, y); p.setXYZ(i, x * k * (innen ? 0.74 : 1), y * (innen ? 0.9 : 1), z * k + (z > 0 ? -0.95 * (1 - x * x) * (1 - y * y) * (innen ? 0.92 : 1) : 0)); } g.computeVertexNormals(); return g; };
const Ohr: React.FC<{ side: number; knick?: number }> = ({ side, knick = 0 }) => { const a = useMemo(() => ohrGeo(false), []), b = useMemo(() => ohrGeo(true), []); return <group position={[side * 8.5, 15, 58]} rotation={[-0.16 + knick, 0, side * -0.13]}><group position={[0, 25, 0]} scale={[7.4, 27, 4.2]}><mesh geometry={a} castShadow receiveShadow><meshStandardMaterial map={fellTex()} roughness={0.9} /></mesh><mesh geometry={b} position={[0, 0, 0.1]} receiveShadow><meshStandardMaterial color={ROSA} roughness={0.7} /></mesh></group></group>; };

const irisTex = () => ctex("auge9", 2048, 1024, (g, r) => { g.fillStyle = "#fffdf6"; g.fillRect(0, 0, 2048, 1024); const X = 512, Y = 512, q = g.createRadialGradient(X, Y, 60, X, Y, 232); q.addColorStop(0, "#5a2a0c"); q.addColorStop(0.62, "#b8651f"); q.addColorStop(0.93, "#7a3c12"); q.addColorStop(1, "#3a1a08"); g.fillStyle = q; g.beginPath(); g.arc(X, Y, 232, 0, 7); g.fill(); for (let i = 0; i < 150; i++) { const a = r() * 7, l = 150 + r() * 70; g.strokeStyle = r() > 0.5 ? "rgba(255,190,90,.35)" : "rgba(60,25,5,.3)"; g.lineWidth = 2 + r() * 3; g.beginPath(); g.moveTo(X + Math.cos(a) * 128, Y + Math.sin(a) * 128); g.lineTo(X + Math.cos(a) * l, Y + Math.sin(a) * l); g.stroke(); } g.fillStyle = "#090504"; g.beginPath(); g.arc(X, Y, 136, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(X - 78, Y - 92, 50, 58, 0, 0, 7); g.fill(); g.beginPath(); g.arc(X + 74, Y + 86, 20, 0, 7); g.fill(); });
const Auge: React.FC<{ p: V3; s: number; q: number; look: number; offen: number }> = ({ p, s, q, look, offen }) => <group position={p} rotation={[0, q * 0.42, 0]} scale={s}><mesh rotation={[0.04, look * 0.42 - q * 0.12, 0]} castShadow receiveShadow><sphereGeometry args={[1, 96, 64]} /><meshStandardMaterial map={irisTex()} roughness={0.16} /></mesh><mesh rotation={[-0.2 - offen * 0.62, 0, q * 0.1 * (1 - offen)]} scale={1.06} castShadow receiveShadow><sphereGeometry args={[1, 64, 32, 0, PI * 2, 0, PI * 0.5]} /><meshStandardMaterial color="#b97a42" roughness={0.85} side={2} /></mesh></group>;

/** cały Patrick: mina = obojętna; blick −1..1; lid 0 (zamknięte) … 1 (szeroko); kau = żucie */
export const Patrick: React.FC<{ t: number; blick?: number; wach?: boolean | number; kau?: number; fern?: boolean; knick?: number }> = ({ t, blick = 0, wach = false, kau = 1, fern = true, knick = 0 }) => { const k = Math.sin(t * 9) * kau; return <group>
  <mesh position={RUMPF.c} scale={RUMPF.r} material={fellMat()} castShadow receiveShadow><sphereGeometry args={[1, 96, 64]} /></mesh>
  <mesh position={KOPF.c} scale={KOPF.r} material={fellMat()} castShadow receiveShadow><sphereGeometry args={[1, 96, 64]} /></mesh>
  {fern && <FellFern />}
  <Ball p={[0, -38, 18]} s={[25, 24, 36]} c={BAUCH} r={0.95} /><Ball p={[0, -26, -52]} s={[10, 10, 10]} c={BAUCH} r={0.95} />
  {[-1, 1].map((q) => <group key={q}><Ohr side={q} knick={q > 0 ? knick : 0} /><Ball p={[q * 23, -48, -20]} s={[13, 19, 22]} c={FELL} r={0.95} /><Ball p={[q * 20, -67, -4]} s={[8.5, 6, 21]} c={BAUCH} r={0.95} /><Ball p={[q * 13, -58, 36]} s={[6.5, 14, 7]} c={FELL} r={0.95} /><Ball p={[q * 13, -68, 40]} s={[7, 5, 10]} c={BAUCH} r={0.95} />
    <Ball p={[q * 6.2, -7.5, 75]} s={[8, 6.6, 7]} c={BAUCH} r={0.9} /><Auge p={[q * 13.2, 5, 72]} s={5.6} q={q} look={blick} offen={wach === true ? 1 : Number(wach) || 0} />
    {[0, 1, 2].map((i) => <mesh key={i} position={[q * 18, -6.5 - i * 1.8, 79]} rotation={[0, q * 0.35, q * (PI / 2 - 0.12 + i * 0.13)]}><cylinderGeometry args={[0.06, 0.16, 17, 6]} /><meshStandardMaterial color="#fff8ea" /></mesh>)}</group>)}
  <Ball p={[0, -2, 80.5]} s={[4.6, 3.1, 3]} c={ROSA} r={0.35} /><Ball p={[0, -14.6 + k * 0.5, 74]} s={[4.6, 2.4 + k * 0.5, 4.6]} c="#7a2430" />
  {[-1, 1].map((q) => <Box key={q} a={[2.5, 5, 1.1]} p={[q * 1.32, -13.6, 79]} c="#fffdf4" rad={0.4} r={0.3} />)}
</group>; };

// ───────── ziemia, góry, chmury, niebo, słońce ─────────
const wieseTex = () => ctex("wiese9", 1024, 1024, (g, r) => { g.fillStyle = "#63b52c"; g.fillRect(0, 0, 1024, 1024); for (let i = 0; i < 900; i++) { g.fillStyle = r() > 0.5 ? "rgba(150,220,60,.16)" : "rgba(20,110,30,.14)"; g.beginPath(); g.ellipse(r() * 1024, r() * 1024, 10 + r() * 60, 8 + r() * 40, r() * 3, 0, 7); g.fill(); } });
const meerTex = () => { const t = ctex("meer9", 1024, 1024, (g, r) => { g.fillStyle = "#1c93d6"; g.fillRect(0, 0, 1024, 1024); for (let i = 0; i < 900; i++) { const x = r() * 1024, y = r() * 1024, w = 14 + r() * 46; g.strokeStyle = r() > 0.55 ? "rgba(190,236,255,.5)" : "rgba(10,92,160,.4)"; g.lineWidth = 2 + r() * 3; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + w / 2, y - 5 - r() * 7, x + w, y); g.stroke(); } }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(9, 6); return t; };
export const KLIPPE = 190;
export const Land9: React.FC<{ klippe?: boolean; dz?: number }> = ({ klippe, dz = 0 }) => { const W = useMemo(() => {
  const n = 2600, a = new THREE.InstancedMesh(mergeGeometries([new THREE.ConeGeometry(2.2, 5, 7).translate(0, 4.4, 0), new THREE.ConeGeometry(1.6, 4, 7).translate(0, 7, 0), new THREE.CylinderGeometry(0.4, 0.5, 2.4, 6).translate(0, 1, 0)])!, new THREE.MeshStandardMaterial({ roughness: 0.9 }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(); let k = 0;
  for (let i = 0; i < n * 2 && k < n; i++) { const w = rnd(i, 31) * PI * 2, d = 62 + Math.pow(rnd(i, 32), 0.7) * 330, x = Math.cos(w) * d, z = Math.sin(w) * d; if (Math.abs(x) < 34 && z > -30 && z < 260 || Math.abs(x + 95 + Math.sin(z / 40) * 14) < 14 || (klippe && z > KLIPPE - 10)) continue; const s = 0.7 + rnd(i, 33) * 0.9; M.compose(new THREE.Vector3(x, BODEN, z), Q.identity(), new THREE.Vector3(s, s, s)); a.setMatrixAt(k, M); a.setColorAt(k, new THREE.Color(["#2f8f3a", "#3aa63f", "#257a34", "#55b83c"][k % 4])); k++; } a.count = k; a.castShadow = a.receiveShadow = true; a.frustumCulled = false;
  const b = new THREE.InstancedMesh(new THREE.ConeGeometry(1, 1, 7, 1).translate(0, 0.5, 0), new THREE.MeshStandardMaterial({ color: "#7f9c8e", roughness: 1, flatShading: true }), 46), c = new THREE.InstancedMesh(new THREE.ConeGeometry(1, 1, 7, 1).translate(0, -0.5, 0), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.9, flatShading: true }), 46);
  for (let i = 0; i < 46; i++) { const w = (i / 46) * PI * 2, x = Math.cos(w) * (520 + rnd(i, 41) * 90), z = Math.sin(w) * (520 + rnd(i, 41) * 90), h = klippe && z > 60 ? 0.01 : 80 + rnd(i, 42) * 75, r = klippe && z > 60 ? 0.001 : 58 + rnd(i, 43) * 34; Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), rnd(i, 44) * 6); b.setMatrixAt(i, M.compose(new THREE.Vector3(x, BODEN, z), Q, new THREE.Vector3(r, h, r))); c.setMatrixAt(i, M.compose(new THREE.Vector3(x, BODEN + h * 1.01, z), Q, new THREE.Vector3(r * 0.33, h * 0.32, r * 0.33))); }
  [b, c].forEach((m) => { m.frustumCulled = false; }); return { a, b, c }; }, [klippe, dz]);
  const tex = useMemo(() => { const q = wieseTex().clone(); q.wrapS = q.wrapT = THREE.RepeatWrapping; q.repeat.set(7, 7); q.needsUpdate = true; return q; }, []);
  const fluss = useMemo(() => { const s = new THREE.CatmullRomCurve3([...Array(18)].map((_, i) => { const z = klippe ? -380 + i * ((KLIPPE + 380) / 17) : -380 + i * 45; return new THREE.Vector3(-95 - Math.sin(z / 40) * 14, 0, z); })), g = new THREE.TubeGeometry(s, 160, 9, 6, false); g.scale(1, 0.02, 1); return g; }, [klippe]);
  return <group position={[0, 0, -dz]}>{klippe ? <><mesh position={[0, BODEN - 60, KLIPPE - 350]} receiveShadow><boxGeometry args={[1400, 120, 700]} /><meshStandardMaterial map={tex} roughness={1} /></mesh><mesh position={[0, BODEN - 64, KLIPPE - 349]}><boxGeometry args={[1400, 120, 702]} /><meshStandardMaterial color="#b8763f" roughness={1} /></mesh><mesh position={[0, BODEN - 105, 700]} rotation={[-PI / 2, 0, 0]}><planeGeometry args={[2400, 1500]} /><meshStandardMaterial map={meerTex()} roughness={0.32} /></mesh></> : <mesh position={[0, BODEN, 0]} rotation={[-PI / 2, 0, 0]} receiveShadow><circleGeometry args={[760, 64]} /><meshStandardMaterial map={tex} roughness={1} /></mesh>}
    <primitive object={W.a} /><primitive object={W.b} /><primitive object={W.c} /><mesh geometry={fluss} position={[0, BODEN + 0.3, 0]}><meshStandardMaterial color="#35b4ee" roughness={0.2} /></mesh></group>; };
export const Himmel9: React.FC<{ abend?: boolean }> = ({ abend }) => { const tex = useMemo(() => ctex("himmel9" + !!abend, 16, 1024, (g) => { const q = g.createLinearGradient(0, 0, 0, 1024); (abend ? [[0, "#2b3f9a"], [0.32, "#6a63c4"], [0.44, "#ff9a62"], [0.52, "#ffd28a"], [1, "#ffd28a"]] : [[0, "#0f5fd8"], [0.28, "#2f86ee"], [0.42, "#8cc4f8"], [0.5, "#ffe9c8"], [1, "#ffe9c8"]]).forEach(([a, c]) => q.addColorStop(a as number, c as string)); g.fillStyle = q; g.fillRect(0, 0, 16, 1024); }), [abend]);
  const W = useMemo(() => { const n = 260, m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 18, 12), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 1, emissive: abend ? "#ff9a7a" : "#cfe2ff", emissiveIntensity: 0.32, fog: false }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(); for (let i = 0; i < n; i++) { const g = Math.floor(i / 9), w = (g / 29) * PI * 2 + rnd(g, 51) * 0.12, d = 480 + rnd(g, 52) * 60, y = 45 + rnd(g, 53) * 95, s = 13 + rnd(i, 54) * 19; const a = w + (rnd(i, 55) - 0.5) * 0.17; M.compose(new THREE.Vector3(Math.cos(a) * d, y + rnd(i, 56) * 12, Math.sin(a) * d), Q.identity(), new THREE.Vector3(s, s * 0.62, s)); m.setMatrixAt(i, M); } m.frustumCulled = false; return m; }, [abend]);
  return <><mesh scale={900}><sphereGeometry args={[1, 32, 32]} /><meshBasicMaterial map={tex} side={THREE.BackSide} fog={false} toneMapped={false} depthWrite={false} /></mesh><primitive object={W} /><fog attach="fog" args={[abend ? "#ffc890" : "#d9ecff", 260, 900]} /></>; };
/** słońce z mapą cienia dopasowaną do ujęcia (R = promień sceny): ostry kontakt blisko, pełny cień z daleka; ciepłe odbicie od futra */
export const Sonne9: React.FC<{ c: V3; R?: number; dir?: V3; abend?: boolean; k?: number }> = ({ c, R = 9, dir = [-0.72, 0.62, 0.5], abend, k = 1 }) => { const L = useMemo(() => { const d = new THREE.DirectionalLight(abend ? "#ffd2a6" : "#ffe3b0", (abend ? 2.9 : 3.7) * k), v = new THREE.Vector3(...dir).normalize().multiplyScalar(Math.max(60, R * 2.6)); d.position.set(c[0] + v.x, c[1] + v.y, c[2] + v.z); d.target.position.set(...c); d.castShadow = true; d.shadow.mapSize.set(4096, 4096); const o = d.shadow.camera as THREE.OrthographicCamera; o.left = o.bottom = -R; o.right = o.top = R; o.near = 1; o.far = Math.max(60, R * 2.6) * 2; d.shadow.bias = -0.0003; d.shadow.normalBias = 0.012 + R * 0.0016; d.shadow.radius = 3; return d; }, [c.join(), R, dir.join(), abend, k]);
  return <><hemisphereLight args={abend ? ["#b3b4f4", "#c98f70", 1.25] : ["#a8ccff", "#e0a060", 1.05]} /><primitive object={L} /><primitive object={L.target} /><directionalLight color={abend ? "#d8a0c0" : "#ffa860"} intensity={0.5} position={[-dir[0] * 10, -2, dir[2] * 10 + 6]} /></>; };

// ───────── rekwizyty ─────────
export const Kohl: React.FC<{ p: V3; s?: number }> = ({ p, s = 1 }) => <group position={p} scale={s}><Ball s={[0.15, 0.145, 0.15]} c="#c8ec8a" />{[...Array(9)].map((_, i) => { const a = (i / 9) * PI * 2 * 1.6; return <group key={i} rotation={[0, a, 0]}><mesh position={[0, -0.01 + (i % 3) * 0.02, 0.075 + (i % 2) * 0.03]} rotation={[0.35 - (i % 3) * 0.12, 0, 0]} scale={[0.15, 0.15, 0.09]} castShadow><sphereGeometry args={[1, 20, 14, 0, PI * 2, 0, PI * 0.72]} /><M7 c={i % 2 ? "#6fc23a" : "#8fd650"} r={0.55} /></mesh></group>; })}</group>;
export const Seil: React.FC<{ a: V3; b: V3 }> = ({ a, b }) => { const g = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(...a), new THREE.Vector3((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.12, (a[2] + b[2]) / 2), new THREE.Vector3(...b)]), 20, 0.03, 8), [a.join(), b.join()]); return <mesh geometry={g} castShadow><M7 c="#d9b26a" f="weave" /></mesh>; };
