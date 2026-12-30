// E14, finał: cały świat na czapce przechyla się i spada z Benem pod buty Montego. Wszystko jest czystą funkcją t (sekundy).
// Fall14 = Monte + czapka + miasto + ludzie + kurz. Scenę (Ort14 "buehne14"), światło i Fx daje wywołujący; kamera = fallKamera(t).
// Przed pierwszą klatką: ladeHeld(), ladeModelle(), ladeFall14().
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { fontsReady } from "./fonts";
import { CAST, R6, R6Pose } from "./R6";
import { figurDa, ladeModelle } from "./Modell12";
import { Fx } from "./Fx";
import { Umgebung } from "./Pbr11";
import { FX14, Held14, heldInfo, ladeHeld, Licht14 } from "./Held14";
import { ladeGlb, ladeOrt, Glb14, Ort14 } from "./Ort14";
import "./StadtE08"; // B-49

type V3 = [number, number, number];
export const FALL_DAUER = 5.0;
const HAEUSER = ["baecker", "barber", "blumen", "nagel", "spaeti", "wohn1"].map((n) => `stadt/w12/haus_${n}.glb`);
/** prawdziwy wierzch czapki z modelu: najwyższy punkt siatki w kratce co 5 mm (układ figurki) */
const R0 = 0.005, X0 = -0.4, Z0 = -0.45, NX = 161, NZ = 251;
let HOCH: Float32Array | null = null;
const ladeDach = async () => { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); const q = await L.loadAsync(staticFile("stadt/w14/monte_kopf.glb")), G = new Float32Array(NX * NZ).fill(-1); let netze = 0;
  q.scene.updateMatrixWorld(true); q.scene.traverse((o) => { const e = o as THREE.Mesh; if (!e.isMesh || !/kappe|knopf/.test(e.name + e.parent!.name)) return; netze++;
    const P = e.geometry.attributes.position, I = e.geometry.index, n = I ? I.count : P.count, v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    for (let t = 0; t < n; t += 3) { v.forEach((w, j) => w.fromBufferAttribute(P as THREE.BufferAttribute, I ? I.getX(t + j) : t + j).applyMatrix4(e.matrixWorld));
      const [a, b, c] = v, det = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z); if (Math.abs(det) < 1e-12) continue;
      const i0 = Math.max(0, Math.ceil((Math.min(a.x, b.x, c.x) - X0) / R0)), i1 = Math.min(NX - 1, Math.floor((Math.max(a.x, b.x, c.x) - X0) / R0)), k0 = Math.max(0, Math.ceil((Math.min(a.z, b.z, c.z) - Z0) / R0)), k1 = Math.min(NZ - 1, Math.floor((Math.max(a.z, b.z, c.z) - Z0) / R0));
      for (let i = i0; i <= i1; i++) for (let k = k0; k <= k1; k++) { const x = X0 + i * R0, z = Z0 + k * R0, u = ((b.z - c.z) * (x - c.x) + (c.x - b.x) * (z - c.z)) / det, w = ((c.z - a.z) * (x - c.x) + (a.x - c.x) * (z - c.z)) / det;
        if (u >= -0.001 && w >= -0.001 && u + w <= 1.001) G[i * NZ + k] = Math.max(G[i * NZ + k], u * a.y + w * b.y + (1 - u - w) * c.y); } } });
  if (!netze) throw new Error("Fall14: brak siatki czapki"); HOCH = G; };
export const ladeFall14 = () => Promise.all([ladeDach(), ...HAEUSER.map(ladeGlb)]);

const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), weich = (x: number) => { const k = klemm(x); return k * k * (3 - 2 * k); }, lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), quat = (x = 0, y = 0, z = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, "YXZ"));
const zufall = (i: number, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

// ── czapka ────────────────────────────────────────────────────────────────────
/** macierz czapki w układzie Montego: ruch głowy przy chwycie, drżenie, przechył ok. 50° wokół daszka trzymanego ręką */
const kappeMatrix = (t: number) => { const I = heldInfo(), kopf = v3(0.2, 0.06, 0.05).multiplyScalar(weich(t / 0.4)), H = v3(...(I.hals as V3));
  const um = (c: THREE.Vector3, q: THREE.Quaternion) => new THREE.Matrix4().makeTranslation(c.x, c.y, c.z).multiply(new THREE.Matrix4().makeRotationFromQuaternion(q)).multiply(new THREE.Matrix4().makeTranslation(-c.x, -c.y, -c.z));
  const HM = um(H, new THREE.Quaternion().setFromAxisAngle(kopf.clone().normalize(), kopf.length() || 1e-6));
  const pivot = v3(...(I.schirmrand as V3)).applyMatrix4(HM), beben = weich((t - 0.3) / 0.15) * (1 - weich((t - 1.6) / 0.6));
  const kipp = 0.87 * weich((t - 1.0) / 1.25) + 0.035 * beben * Math.sin(47 * t), roll = 0.04 * beben * Math.sin(31 * t + 1);
  return new THREE.Matrix4().makeTranslation(0.0025 * beben * Math.sin(61 * t), 0.002 * beben * Math.sin(53 * t + 2), 0).multiply(um(pivot, quat(kipp, 0, roll))).multiply(HM); };
const zelle = (i: number, k: number) => HOCH![klemm(i, 0, NX - 1) * NZ + klemm(k, 0, NZ - 1)];
/** przedni brzeg daszka przy danym x */
const kante = (x: number) => { if (!HOCH) throw new Error("Fall14: najpierw ladeFall14()"); const i = Math.round((x - X0) / R0); let k = NZ - 1; while (k > 0 && zelle(i, k) < 0) k--; return Z0 + k * R0; };
/** wysokość wierzchu czapki (układ figurki) w punkcie (x, z); poza siatką: najbliższy punkt w stronę środka */
const dach = (x: number, z: number) => { let cx = x, cz = Math.min(z, kante(x));
  for (let n = 0; n < 60; n++) { const fx = (cx - X0) / R0, fz = (cz - Z0) / R0, i = Math.floor(fx), k = Math.floor(fz), h = [zelle(i, k), zelle(i + 1, k), zelle(i, k + 1), zelle(i + 1, k + 1)];
    if (h.every((v) => v > 0)) return lerp(lerp(h[0], h[1], fx - i), lerp(h[2], h[3], fx - i), fz - k); const m = Math.max(...h); if (m > 0) return m; cx *= 0.96; cz = cz * 0.96; }
  return 1.6; };

// ── rzeczy, które spadają ─────────────────────────────────────────────────────
type Ding = { art: "haus" | "baum" | "leut"; i: number; s: number; x: number; y: number; z: number; rotY: number; /** połówki wymiarów i środek względem punktu stania (w metrach) */ h: V3; c: V3;
  d: number; te: number; L: number; ziel: [number, number]; lage: THREE.Quaternion; drall: V3 };
/** miejsca lądowania: wokół butów, nigdy w butach (|x| 0,08–0,27 i z −0,1..0,18) ani w miejscu Bena */
const PLATZ: [number, number][] = [[-0.34, 0.16], [0.34, 0.17], [-0.42, 0.02], [0.4, 0.0], [-0.33, -0.14], [0.33, -0.15], [0, -0.02], [0.02, -0.2], [-0.19, -0.24], [0.2, -0.25],
  [-0.52, 0.14], [0.52, 0.12], [-0.55, -0.12], [0.55, -0.14], [-0.44, -0.3], [0.44, -0.31], [-0.14, -0.4], [0.15, -0.42], [-0.34, -0.46], [0.34, -0.48], [-0.64, 0.02], [0.64, 0.0],
  [0.02, -0.56], [-0.25, -0.6], [0.26, -0.62], [-0.55, -0.45]];
let DINGE: Ding[] | null = null;
const dinge = () => { if (DINGE) return DINGE; const I = heldInfo(), D = I.denko as number, L: Ding[] = [];
  const neu = (art: Ding["art"], x: number, y: number, z: number, rotY: number, s: number) => { const i = L.length;
    const h: V3 = art === "haus" ? [2.2 * s, 4.06 * s, 2.2 * s] : art === "baum" ? [0.011, 0.02, 0.011] : [0.3 * s, 0.61 * s, 0.22 * s], c: V3 = art === "haus" ? [0, 4.06 * s, -1.52 * s] : [0, h[1], 0];
    const d = 1.02 + 0.5 * klemm((0.56 - z) / 0.8) + 0.08 * zufall(i, 1), te = klemm(d + 0.75 + 0.3 * zufall(i, 2), 1.85, 2.55);
    L.push({ art, i, s, x, y, z, rotY, h, c, d, te, L: 3.75 + 0.6 * zufall(i, 3), ziel: PLATZ[i % PLATZ.length], drall: [(zufall(i, 4) - 0.5) * 7, (zufall(i, 5) - 0.5) * 5, (zufall(i, 6) - 0.5) * 7],
      lage: art === "leut" ? quat(-Math.PI / 2, zufall(i, 7) * 6, 0) : art === "haus" && i % 3 !== 0 ? quat(0, (zufall(i, 7) - 0.5) * 1.6, 0) : quat(0, zufall(i, 7) * 1.5 - 0.7, Math.PI / 2 * (i % 2 ? 1 : -1)) }); };
  (I.schirm as V3[]).filter((q) => Math.abs(q[0]) > 0.05).forEach((q, i) => neu("haus", q[0] * 0.92, dach(q[0] * 0.92, q[2]) - 0.002, q[2] - (q[0] > 0 ? 0.1 : 0.035), q[0] * 1.6, 0.0092 + 0.0012 * (i % 3)));
  [...Array(11)].forEach((_, i) => { const a = 0.95 + (i / 10) * (2 * Math.PI - 1.9), R = 0.215; neu("haus", R * Math.sin(a), dach(R * Math.sin(a), -0.02 + R * Math.cos(a)) - 0.004, -0.02 + R * Math.cos(a), a, 0.0125 + 0.0015 * ((i * 7) % 3)); });
  [...Array(5)].forEach((_, i) => { const a = (i / 5) * Math.PI * 2 + 0.3, R = 0.09; neu("haus", R * Math.sin(a), dach(R * Math.sin(a), -0.02 + R * Math.cos(a)) - 0.004, -0.02 + R * Math.cos(a), a, 0.0125 + 0.002 * (i % 2)); });
  ([[-0.036, 0.492, 0.0085], [0.034, 0.478, 0.0078]] as const).forEach(([x, z, g]) => neu("haus", x, dach(x, z) - 0.002, z, -x * 4, g));
  ([[-0.075, 0.4], [0.08, 0.36], [-0.1, 0.25], [0.11, 0.24], [0.02, 0.17], [-0.16, 0.1]] as const).forEach(([x, z]) => neu("baum", x, dach(x, z), z, 0, 1));
  ([[-0.034, 0.545], [0.031, 0.535], [-0.07, 0.55], [0.062, 0.55], [-0.002, 0.425], [0.004, 0.505], [0.095, 0.585], [-0.11, 0.585], [-0.085, 0.45]] as const).forEach(([x, z], i) => neu("leut", x, dach(x, z), z, (i % 2 ? 1 : -1) * 0.3, 0.019 + 0.0012 * (i % 3)));
  return (DINGE = L); };

/** zsuwanie po czapce: punkt stania w układzie Montego */
const rutsch = (o: Ding, t: number) => { const k = klemm((t - o.d) / (o.te - o.d)), z = lerp(o.z, kante(klemm(o.x, -0.13, 0.13)) - 0.006, k * k), w = weich((z - o.z) / Math.max(0.1, 0.45 - o.z));
  const x = lerp(o.x, klemm(o.x, -0.13, 0.13), w); return { p: v3(x, o.y + dach(x, z) - dach(o.x, o.z), z), k }; };
/** środek rzeczy i jej obrót, póki siedzi na czapce */
const aufKappe = (o: Ding, t: number) => { const M = kappeMatrix(t), { p, k } = rutsch(o, t), q = new THREE.Quaternion().setFromRotationMatrix(M);
  const eigen = quat(k * k * o.drall[0] * 0.09, o.rotY + (o.art === "leut" ? Math.PI * weich((t - 0.95) / 0.3) : k * k * o.drall[1] * 0.12), k * k * o.drall[2] * 0.09 + 0.09 * weich((t - 0.3) / 0.2) * (1 - k) * Math.sin(29 * t + o.i));
  const Q = q.multiply(eigen), c = p.applyMatrix4(M).add(v3(...o.c).applyQuaternion(Q)); return { c, Q }; };
/** wierzch okrągłej sceny w buehne14 (zyl r 1,62 w kulisse_b.py) */
const BODEN = 0.0148;
const stuetz = (h: V3, q: THREE.Quaternion) => { const e = new THREE.Matrix4().makeRotationFromQuaternion(q).elements; return Math.abs(e[1]) * h[0] + Math.abs(e[5]) * h[1] + Math.abs(e[9]) * h[2]; };
const BEN_S = 0.0205, BEN_H = 1.22 * BEN_S;
/** stan rzeczy w chwili t: środek, obrót, czas od uderzenia w podłogę (<0 jeszcze leci) */
const stand = (o: Ding, t: number) => {
  if (t <= o.te) return { ...aufKappe(o, t), auf: -1 };
  const A = aufKappe(o, o.te), B = aufKappe(o, o.te - 0.03), V = A.c.clone().sub(B.c).divideScalar(0.03).clampLength(0, 0.35), T = o.L - o.te;
  const ende = BODEN + stuetz(o.h, o.lage), g = 2 * (A.c.y + V.y * T - ende) / (T * T), dreh = (tau: number) => A.Q.clone().multiply(quat(o.drall[0] * tau, o.drall[1] * tau, o.drall[2] * tau));
  const tau = t - o.te;
  if (tau < T) { const k = tau / T, q = dreh(tau).slerp(o.lage, weich((k - 0.8) / 0.2));
    const c = v3(A.c.x + V.x * tau + (o.ziel[0] - A.c.x - V.x * T) * k * k, A.c.y + V.y * tau - 0.5 * g * tau * tau, A.c.z + V.z * tau + (o.ziel[1] - A.c.z - V.z * T) * k * k);
    // obok twarzy i tułowia, nie przez nie; i nigdy między kamerą a Benem
    const vorn = weich(tau / 0.3) * (1 - weich((k - 0.72) / 0.28)), bz = benStand(t).c.z - 0.055;
    c.x += Math.sign(o.x || 0.01) * (0.07 + 0.09 * zufall(o.i, 8)) * (o.art === "leut" ? 0.3 : 1) * vorn; c.z = lerp(c.z, Math.min(Math.max(c.z, 0.47), bz), vorn);
    c.y = Math.max(c.y, BODEN + stuetz(o.h, q)); return { c, Q: q, auf: -1 }; }
  const nach = tau - T, dauer = 0.34, k = klemm(nach / dauer), huepf = 0.16 * g * T * dauer / 4 * 4 * k * (1 - k);
  const q = o.lage.clone().multiply(quat(0.25 * Math.sin(Math.PI * k) * Math.sign(o.drall[0]), 0, 0.18 * Math.sin(Math.PI * k) * Math.sign(o.drall[2])));
  return { c: v3(o.ziel[0], BODEN + stuetz(o.h, q) + Math.min(0.06, huepf), o.ziel[1]), Q: q, auf: nach };
};

// ── Ben ───────────────────────────────────────────────────────────────────────
const LOS = 2.32, LAND = 3.95, ZIEL = v3(-0.045, 0, 0.3);
const benKappe = (t: number) => { const I = heldInfo(), M = kappeMatrix(t), q4 = (I.schirm as V3[])[4];
  const z = lerp(q4[2], kante(0) - 0.002, weich((t - 1.05) / 0.65)), steh = v3(0.012 * Math.sin(5 * t) * weich((t - 0.45) / 0.3) * (1 - weich((t - 1.3) / 0.4)), dach(0, z) - 0.001, z).applyMatrix4(M);
  const haeng = weich((t - 1.62) / 0.22), c = steh.clone().add(v3(0, BEN_H / 2, 0)).lerp(steh.clone().add(v3(0.004 * Math.sin(9 * t), -0.6 * BEN_H, 0.012)), haeng);
  c.y += 0.012 * Math.sin(Math.PI * haeng);
  return { c, haeng }; };
/** środek Bena i jego pozycja ciała */
export const benStand = (t: number): { c: THREE.Vector3; r: V3; haeng: number; flug: number; auf: number } => {
  const lauf = weich((t - 1.02) / 0.2) * (1 - weich((t - 1.6) / 0.15));
  if (t <= LOS) { const a = benKappe(t); return { c: a.c, r: [0, 0.25 * (1 - weich(t / 0.8)) + Math.PI * 0.85 * lauf, 0.07 * Math.sin(17 * t) * weich((t - 0.35) / 0.2)], haeng: a.haeng, flug: 0, auf: -1 }; }
  const A = benKappe(LOS).c, T = LAND - LOS, tau = t - LOS;
  if (tau < T) { const k = tau / T, g = 2 * (A.y - BODEN - BEN_H / 2) / (T * T);
    const c = v3(lerp(A.x, ZIEL.x, weich(k)), Math.max(BODEN + BEN_H / 2, A.y - 0.5 * g * tau * tau), lerp(A.z, ZIEL.z, k * k * k));
    const f = weich(tau / 0.25) * (1 - weich((k - 0.8) / 0.2));
    return { c, r: [0.45 * f * Math.sin(4.2 * tau) - 1.3 * weich((k - 0.82) / 0.18), 0.5 * f * Math.sin(2.9 * tau), 0.55 * f * Math.sin(5.1 * tau)], haeng: 0, flug: 1, auf: -1 }; }
  const nach = t - LAND, hopp = 0.026 * 4 * klemm(nach / 0.26) * (1 - klemm(nach / 0.26)), steht = weich((nach - 0.42) / 0.3);
  const rx = -Math.PI / 2 * (1 - steht) * (nach < 0.26 ? lerp(0.83, 1, nach / 0.26) : 1), y = Math.abs(Math.cos(rx)) * BEN_H / 2 + Math.abs(Math.sin(rx)) * 0.24 * BEN_S;
  return { c: v3(ZIEL.x, BODEN + y + hopp, ZIEL.z), r: [rx, 0, 0], haeng: 0, flug: 0, auf: nach };
};

// ── kamera: jedna ciągła jazda za Benem, bez cięć ─────────────────────────────
/** [t, odległość, obrót wokół Bena, wysokość kamery, punkt patrzenia nad Benem, fov] */
const FAHRT: [number, number, number, number, number, number][] = [
  [0, 0.07, 0.22, 0.04, 0.12, 34], [0.3, 0.096, 0.45, 0.08, 0.13, 35], [0.75, 0.118, 1.12, 0.14, 0.14, 36], [1.1, 0.116, 1.2, 0.18, 0.14, 36], [1.55, 0.115, 1.15, 0.26, 0.12, 37], [2.0, 0.105, 0.6, 0.06, 0.1, 40],
  [2.55, 0.085, 0.18, -0.05, 0.08, 44], [3.5, 0.078, -0.22, 0.12, 0.05, 46], [4.05, 0.062, -0.15, 0.3, 0.06, 44], [4.5, 0.068, 0.05, 0.16, 0.1, 44], [5, 0.076, 0.3, 0.0, 0.17, 46]];
export const fallKamera = (t: number): { p: V3; l: V3; fov: number } => {
  let i = 0; while (i < FAHRT.length - 2 && t > FAHRT[i + 1][0]) i++;
  const a = FAHRT[i], b = FAHRT[i + 1], k = weich((t - a[0]) / (b[0] - a[0])), [d, yaw, hoch, ly, fov] = [1, 2, 3, 4, 5].map((j) => lerp(a[j], b[j], k));
  // cel: Ben wygładzony w czasie (miękkie ruszenie i hamowanie operatora)
  const z = v3(); for (let j = -3; j <= 3; j++) z.add(benStand(klemm(t + j * 0.025, 0, FALL_DAUER)).c); z.divideScalar(7).lerp(benStand(t).c, 0.6);
  const l = z.clone().add(v3(0, ly * d, 0)), p = v3(Math.sin(yaw) * d, hoch * d, Math.cos(yaw) * d).add(z); p.y = Math.max(BODEN + 0.008, p.y);
  return { p: p.toArray() as V3, l: l.toArray() as V3, fov };
};

// ── rysowanie ─────────────────────────────────────────────────────────────────
/** podmienia macierz czapki w Held14 na naszą (marker siedzi w aufKappe: marker → grupa denka → grupa czapki).
 *  Podmiana w updateMatrixWorld, czyli tuż przed rysowaniem: ustawiona w layoutEffect ginęła (stopy Bena w daszku, czapka bez przechyłu). */
const KappeFest: React.FC<{ t: number }> = ({ t }) => { const m = useRef<THREE.Group>(null);
  useLayoutEffect(() => { const k = m.current?.parent?.parent; if (!k) throw new Error("Fall14: brak grupy czapki"); const M = kappeMatrix(t), alt = k.updateMatrixWorld;
    k.updateMatrixWorld = function (this: THREE.Object3D, force?: boolean) { this.matrix.copy(M); this.matrixWorldNeedsUpdate = true; alt.call(this, force); };
    return () => { k.updateMatrixWorld = alt; }; });
  return <group ref={m} />; };
const Baum: React.FC = () => <group><mesh position={[0, -0.011, 0]} castShadow><cylinderGeometry args={[0.0022, 0.003, 0.018, 8]} /><meshStandardMaterial color="#6b4428" /></mesh>
  {([[0, 0.006, 0, 0.011], [-0.006, 0.001, 0.002, 0.008], [0.006, 0.002, -0.002, 0.008]] as const).map(([x, y, z, r], i) => <mesh key={i} position={[x, y, z]} castShadow><icosahedronGeometry args={[r, 1]} /><meshStandardMaterial color={i ? "#3f9a42" : "#55b34a"} flatShading /></mesh>)}</group>;
const Staub: React.FC<{ p: THREE.Vector3; n: number; r: number; i: number }> = ({ p, n, r, i }) => { if (n < 0 || n > 0.5) return null; const k = 1 - (1 - n / 0.5) ** 3;
  return <>{[...Array(7)].map((_, j) => { const a = (j / 7) * Math.PI * 2 + i; return <mesh key={j} position={[p.x + Math.cos(a) * r * (0.7 + 1.3 * k), 0.018 + r * 0.45 * k * zufall(i, j), p.z + Math.sin(a) * r * (0.7 + 1.3 * k)]}>
    <icosahedronGeometry args={[r * (0.22 + 0.25 * k), 1]} /><meshStandardMaterial color="#d8cbb8" transparent opacity={0.5 * (1 - n / 0.5)} depthWrite={false} /></mesh>; })}</>; };
const Leute = ["extra1", "extra2", "extra3"];

/** wypycha rzecz z linii kamera–Ben (i z samej kamery), żeby Ben nigdy nie był zasłonięty */
const freiraum = (o: Ding, c: THREE.Vector3, t: number, auf: boolean) => { const b = benStand(t).c, p = v3(...fallKamera(t).p), ab = b.clone().sub(p), L = ab.length(); ab.divideScalar(L);
  const R = (o.art === "haus" ? 3.2 * o.s : o.art === "baum" ? 0.018 : 0.011), rel = c.clone().sub(p), s = klemm(rel.dot(ab), 0, L - 0.01 - R * 0.3), quer = rel.clone().addScaledVector(ab, -s), d = quer.length();
  const frei = R + 0.013; if (d >= frei) return c; if (auf) quer.y = 0; if (quer.lengthSq() < 1e-8) quer.set(-ab.z, 0, ab.x); return c.clone().addScaledVector(quer.normalize(), (frei - d) * weich((t - 0.9) / 0.5)); };

export const Fall14: React.FC<{ t: number; mund?: { auf: number; breit: number } }> = ({ t, mund }) => {
  if (!CAST.ben?.eigen || !figurDa()) throw new Error("B-102: nowy Ben niewczytany (ladeModelle)");
  const b = benStand(t), auge = v3(0, 1.4, 0.4), blickZu = b.c.clone().sub(auge);
  const blick: [number, number] = [klemm(Math.atan2(blickZu.x, Math.max(0.25, blickZu.z)), -0.4, 0.4), klemm(Math.atan2(blickZu.y, 0.6), -0.5, 0.25)];
  const flail = b.flug * weich((t - LOS) / 0.15), angst = weich((t - 0.3) / 0.2), lauf = weich((t - 1.02) / 0.15) * (1 - weich((t - 1.62) / 0.12)), schaut = weich((b.auf - 0.55) / 0.25);
  const pose: R6Pose = { walk: Math.max(lauf, flail * 0.9, b.haeng * 0.5), strecke: t * (flail ? 3.3 : 2.6),
    armsUp: Math.max(b.haeng, flail * (0.55 + 0.45 * Math.sin(19 * t)), angst * (t < 1.02 ? 0.45 + 0.4 * Math.sin(13 * t) : 0)),
    wave: flail * (0.5 + 0.5 * Math.sin(15 * t + 2)), lean: 0.22 * lauf, kopf: [-0.55 * schaut - 0.2 * flail, 0.2 * Math.sin(6 * t) * (1 - schaut)],
    zug: [0.3 * flail * Math.sin(19 * t), -0.3 * flail * Math.sin(17 * t), 0.08 * flail], mouth: t < 0.3 ? 0 : t < LAND ? 3 : b.auf > 0.55 ? 2 : 1 };
  return <>
    <Held14 pose={[[0, "ruhe"], [0.04, "kappe"]]} mimik={[[0, "neutral"], [0.5, "wach"], [4.45, "grins"]]} blick={blick} blinzel={[0.7, 4.7]} leben={0} t={t} mund={mund} kappe={t < 1.05 ? true : "hand"} aufKappe={<KappeFest t={t} />} />
    {dinge().map((o) => { const z = stand(o, t), inner: V3 = [-o.c[0], -o.c[1], -o.c[2]];
      const luft = t > o.te && z.auf < 0;
      const c = freiraum(o, z.c, t, z.auf >= 0);
      return <React.Fragment key={o.i}><group position={c} quaternion={z.Q}><group position={inner}>
        {o.art === "haus" ? <Glb14 url={HAEUSER[o.i % HAEUSER.length]} p={[0, 0, 0]} r={[0, 0, 0]} s={o.s} />
          : o.art === "baum" ? <group position={[0, o.h[1], 0]}><Baum /></group>
          : <R6 look={{ ...CAST[Leute[o.i % 3]], face: t > 0.3 ? "shock" : "happy" }} t={t + o.i} position={[0, 0, 0]} scale={o.s}
              pose={{ walk: z.auf >= 0 ? 0 : 1, strecke: t * 3 + o.i, armsUp: z.auf >= 0 ? 0.35 : luft ? 0.6 + 0.4 * Math.sin(17 * t + o.i) : 0.3 + 0.3 * Math.sin(11 * t + o.i), wave: luft ? 0.5 + 0.5 * Math.sin(14 * t + o.i) : 0 }} />}
      </group></group><Staub p={c} n={z.auf} r={o.art === "haus" ? 1.4 * o.s : 0.007} i={o.i} /></React.Fragment>; })}
    <group position={b.c} rotation={b.r}><group position={[0, -BEN_H / 2, 0]}><R6 look={{ ...CAST.ben, face: t < 0.3 ? "grin" : b.auf > 0.6 ? "happy" : "shock" }} t={t} position={[0, 0, 0]} scale={BEN_S} pose={pose} /></group></group>
    <Staub p={b.c} n={b.auf} r={0.007} i={99} />
  </>;
};

// ── kompozycja próbna ─────────────────────────────────────────────────────────
const Kam: React.FC<{ t: number }> = ({ t }) => { const k = fallKamera(t), c = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  c.fov = k.fov; c.aspect = 1080 / 1920; c.near = Math.min(0.05, 0.12 * Math.hypot(k.p[0] - k.l[0], k.p[1] - k.l[1], k.p[2] - k.l[2])); c.far = 260; c.position.set(...k.p); c.lookAt(...k.l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Fall14Probe: React.FC = () => { const t = useCurrentFrame() / 60, [da, setDa] = useState(false), [h] = useState(() => delayRender("Fall14", { timeoutInMilliseconds: 240000 }));
  useEffect(() => { Promise.all([ladeHeld(), ladeOrt("buehne14"), Promise.all([fontsReady(), ladeModelle()]), ladeFall14()]).then(() => setDa(true)); }, []); useEffect(() => { if (da) continueRender(h); }, [da, h]);
  if (!da) return null;
  const k = fallKamera(t), d = Math.hypot(k.p[0] - k.l[0], k.p[1] - k.l[1], k.p[2] - k.l[2]);
  return <AbsoluteFill style={{ background: "#bcd6e6" }}><ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 30, near: 0.05, far: 260 }}><color attach="background" args={["#cfe8fb"]} /><Kam t={t} /><Umgebung k={0.3} />
    <Licht14 c={[0, 0.9, 0]} R={1.4} /><Ort14 n="buehne14" /><Fall14 t={t} />
    <Fx focus={null} {...FX14} aoRadius={FX14.aoRadius * klemm(d / 2)} /></ThreeCanvas></AbsoluteFill>; };
