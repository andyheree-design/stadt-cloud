// E14, finał: cały świat na czapce przechyla się i spada z Benem pod buty Montego. Wszystko jest czystą funkcją t (sekundy).
// Fall14 = Monte + czapka (pęka szwami) + całe miasto, które zsuwa się, leci wokół kamery i spada pod buty + odłamki, chmury, smugi. Scenę (Ort14 "buehne14"), światło i Fx daje wywołujący; kamera = fallKamera(t).
// Przed pierwszą klatką: ladeHeld(), ladeModelle(), ladeFall14().
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { fontsReady } from "./fonts";
import { CAST, R6, R6Pose } from "./R6";
import { ladeMenschen, Mensch14 } from "./Mensch14";
import { ladeTiere, Tier14 } from "./Tiere14";
import { figurDa, ladeModelle } from "./Modell12";
import { Fx } from "./Fx";
import { Umgebung } from "./Pbr11";
import { FX14, Held14, heldInfo, ladeHeld, Licht14 } from "./Held14";
import { ladeGlb, ladeOrt, Ort14 } from "./Ort14";
import { Autos, Heli, Himmel, ladeAuftakt14, Licht, Unten, Voegel, Wolken as StadtWolken } from "./Auftakt14";
import { ladeBenNeu } from "./BenNeu14";
import * as B from "./finaleBahn";
import "./StadtE08"; // B-49

type V3 = [number, number, number];
export const FALL_DAUER = 6.0;
/** dokładne domy, drzewa, auta i latarnie z miasta na czapce */
const STADT = "stadt/w14/kappe14.glb";
let VORRAT: THREE.Group | null = null;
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
export const ladeFall14 = () => Promise.all([ladeDach(), ladeBenNeu(), ladeMenschen(), ladeTiere(), ladeGlb(STADT).then((g) => { VORRAT = g; })]);

const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), weich = (x: number) => { const k = klemm(x); return k * k * (3 - 2 * k); }, lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), quat = (x = 0, y = 0, z = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, "YXZ"));
const zufall = (i: number, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

// ── czapka ────────────────────────────────────────────────────────────────────
/** macierz czapki w układzie Montego: ruch głowy przy chwycie, drżenie, przechył ok. 50° wokół daszka trzymanego ręką */
const kappeMatrix = (t: number, zitter = 1, weg?: number) => { const I = heldInfo(), kopf = v3(0.2, 0.06, 0.05).multiplyScalar(weich(t / 0.4)), H = v3(...(I.hals as V3));
  const um = (c: THREE.Vector3, q: THREE.Quaternion) => new THREE.Matrix4().makeTranslation(c.x, c.y, c.z).multiply(new THREE.Matrix4().makeRotationFromQuaternion(q)).multiply(new THREE.Matrix4().makeTranslation(-c.x, -c.y, -c.z));
  const HM = um(H, new THREE.Quaternion().setFromAxisAngle(kopf.clone().normalize(), kopf.length() || 1e-6));
  const pivot = v3(...(I.schirmrand as V3)).applyMatrix4(HM), beben = zitter * weich((t - 0.02) / 0.1) * (1 - weich((t - 1.6) / 0.6));
  const kipp = 0.87 * (weg ?? weich((t - 0.8) / 1.4)) + 0.035 * beben * Math.sin(47 * t), roll = 0.04 * beben * Math.sin(31 * t + 1);
  return new THREE.Matrix4().makeTranslation(0.004 * beben * Math.sin(61 * t), 0.0035 * beben * Math.sin(53 * t + 2), 0).multiply(um(pivot, quat(kipp, 0, roll))).multiply(HM); };
const zelle = (i: number, k: number) => HOCH![klemm(i, 0, NX - 1) * NZ + klemm(k, 0, NZ - 1)];
/** przedni brzeg daszka przy danym x */
const kante = (x: number) => { if (!HOCH) throw new Error("Fall14: najpierw ladeFall14()"); const i = Math.round((x - X0) / R0); let k = NZ - 1; while (k > 0 && zelle(i, k) < 0) k--; return Z0 + k * R0; };
/** wysokość wierzchu czapki (układ figurki) w punkcie (x, z); poza siatką: najbliższy punkt w stronę środka */
const dach = (x: number, z: number) => { let cx = x, cz = Math.min(z, kante(x));
  for (let n = 0; n < 60; n++) { const fx = (cx - X0) / R0, fz = (cz - Z0) / R0, i = Math.floor(fx), k = Math.floor(fz), h = [zelle(i, k), zelle(i + 1, k), zelle(i, k + 1), zelle(i + 1, k + 1)];
    if (h.every((v) => v > 0)) return lerp(lerp(h[0], h[1], fx - i), lerp(h[2], h[3], fx - i), fz - k); const m = Math.max(...h); if (m > 0) return m; cx *= 0.96; cz = cz * 0.96; }
  return 1.6; };

// ── Ben ───────────────────────────────────────────────────────────────────────
const BEN_S = 0.0205, BEN_H = 1.22 * BEN_S;
/** wierzch okrągłej sceny w buehne14 (zyl r 1,62 w kulisse_b.py) */
const BODEN = 0.0148;
const LOS = 2.0, LAND = 4.55, ZIEL = v3(-0.02, 0, 0.36), RX0 = -1.3;
const liegeH = (rx: number) => Math.abs(Math.cos(rx)) * BEN_H / 2 + Math.abs(Math.sin(rx)) * 0.24 * BEN_S;
const benKappe = (t: number) => { const I = heldInfo(), M = kappeMatrix(t), q4 = (I.schirm as V3[])[4], k = klemm((t - 0.95) / 1.05), z = lerp(q4[2], kante(0) - 0.004, k * k * (2 - k));
  const x = 0.008 * Math.sin(5 * t) * weich((t - 0.8) / 0.3) * (1 - weich((t - 1.6) / 0.4));
  return v3(x, dach(0, z) - 0.001, z).applyMatrix4(M).add(v3(0, BEN_H / 2, 0)); };
/** tor lotu: [t, x, y, z] – przez punkty idzie gładka krzywa (Hermite), więc prędkość nigdzie nie skacze */
let BAHN: { t: number; p: THREE.Vector3; m: THREE.Vector3 }[] | null = null;
const bahn = () => { if (BAHN) return BAHN; const A = benKappe(LOS), V = A.clone().sub(benKappe(LOS - 0.02)).divideScalar(0.02).clampLength(0, 0.4);
  const K: [number, THREE.Vector3][] = [[LOS, A], [2.3, v3(0.004, A.y + 0.012, A.z + 0.14)], [2.8, v3(-0.004, A.y - 0.015, A.z + 0.24)], [3.3, v3(0.035, 1.24, 1.03)], [3.8, v3(-0.03, 0.78, 1.02)], [4.2, v3(-0.035, 0.33, 0.73)], [LAND, v3(ZIEL.x, BODEN + liegeH(RX0), ZIEL.z)]];
  return (BAHN = K.map(([t, p], i) => ({ t, p, m: i === 0 ? V : i === K.length - 1 ? v3(0, -0.45, -0.25) : K[i + 1][1].clone().sub(K[i - 1][1]).divideScalar(K[i + 1][0] - K[i - 1][0]) }))); };
const hermite = (t: number) => { const B = bahn(); let i = 0; while (i < B.length - 2 && t > B[i + 1].t) i++; const a = B[i], b = B[i + 1], h = b.t - a.t, k = klemm((t - a.t) / h), k2 = k * k, k3 = k2 * k;
  return a.p.clone().multiplyScalar(2 * k3 - 3 * k2 + 1).addScaledVector(a.m, (k3 - 2 * k2 + k) * h).addScaledVector(b.p, -2 * k3 + 3 * k2).addScaledVector(b.m, (k3 - k2) * h); };
/** środek Bena i jego pozycja ciała */
export const benStand = (t: number): { c: THREE.Vector3; r: V3; flug: number; auf: number } => {
  const dreh = Math.PI * 0.9 * weich((t - 0.95) / 0.35) * (1 - weich((t - 1.9) / 0.4));
  if (t <= LOS) return { c: benKappe(t), r: [-0.2 * weich((t - 1.2) / 0.5), dreh, 0.07 * Math.sin(17 * t) * weich((t - 0.05) / 0.2)], flug: 0, auf: -1 };
  if (t < LAND) { const f = weich((t - LOS) / 0.4) * (1 - weich((t - 4.1) / 0.45)), u = zeit(t), ende = weich((t - 4.05) / 0.5);
    return { c: hermite(t), r: [lerp(-0.2, RX0, ende) + f * (0.45 * Math.sin(4.2 * u) - 0.15), 0.55 * f * Math.sin(2.9 * u + 1) + 0.3 * f, 0.55 * f * Math.sin(3.7 * u)], flug: weich((t - LOS) / 0.25), auf: -1 }; }
  const nach = t - LAND, steht = weich((nach - 0.2) / 0.38), rx = RX0 * (1 - steht), hopp = 0.014 * Math.max(0, Math.sin(Math.PI * klemm(nach / 0.24))) + 0.004 * Math.sin(Math.PI * klemm((nach - 0.24) / 0.14));
  return { c: v3(ZIEL.x, BODEN + liegeH(rx) + hopp, ZIEL.z), r: [rx, -0.35 * weich((nach - 0.95) / 0.45), 0], flug: 0, auf: nach };
};
/** czas „zwolniony”: między 2,2 a 2,8 s obroty idą w jednej czwartej tempa */
const zeit = (t: number) => { const I = (x: number, a: number) => { const k = klemm((x - a) / 0.3); return 0.3 * (k * k * k - k * k * k * k / 2) + Math.max(0, x - a - 0.3); };
  return t - 0.75 * (I(t, 2.0) - I(t, 2.7)); };

// ── kamera: jedna ciągła jazda za Benem, bez cięć ─────────────────────────────
/** [t, odległość, obrót wokół Bena, wysokość kamery, punkt patrzenia nad Benem (obie w odległościach), fov] */
const FAHRT: number[][] = [[0, 0.098, 0.35, 0.17, 0.19, 42], [0.8, 0.15, 0.6, 0.3, 0.13, 48], [1.5, 0.175, 0.95, 0.22, 0.08, 56], [2.2, 0.145, 0.72, 0.08, 0.03, 52], [2.8, 0.108, 0.2, 0.0, 0.02, 52],
  [3.4, 0.098, -0.22, 0.22, 0.02, 52], [4.05, 0.098, -0.1, 0.38, 0.02, 50], [4.55, 0.11, 0.1, 0.3, 0.06, 46], [5.2, 0.088, 0.14, 0.2, 0.12, 44], [6, 0.078, 0.06, -0.06, 0.2, 48]];
/** Catmull-Rom po kluczach: kamera nie staje na każdym kluczu */
const spline = (j: number, t: number) => { let i = 0; while (i < FAHRT.length - 2 && t > FAHRT[i + 1][0]) i++;
  const a = FAHRT[i], b = FAHRT[i + 1], h = b[0] - a[0], k = klemm((t - a[0]) / h), k2 = k * k, k3 = k2 * k, steig = (n: number) => n <= 0 || n >= FAHRT.length - 1 ? 0 : (FAHRT[n + 1][j] - FAHRT[n - 1][j]) / (FAHRT[n + 1][0] - FAHRT[n - 1][0]);
  return (2 * k3 - 3 * k2 + 1) * a[j] + (k3 - 2 * k2 + k) * h * steig(i) + (-2 * k3 + 3 * k2) * b[j] + (k3 - k2) * h * steig(i + 1); };
const KAMS = new Map<number, { p: V3; l: V3; fov: number }>();
export const fallKamera = (t: number): { p: V3; l: V3; fov: number } => {
  const da = KAMS.get(t); if (da) return da;
  const [d, yaw, hoch, ly, fov] = [1, 2, 3, 4, 5].map((j) => spline(j, t));
  const z = v3(); let G = 0; for (let j = -6; j <= 6; j++) { const g = Math.exp(-j * j / 14); G += g; z.addScaledVector(benStand(klemm(t + j * 0.04, 0, FALL_DAUER)).c, g); } z.divideScalar(G);
  // wstrząs ręki operatora: mocny przy pękaniu i uderzeniu Bena
  const stoss = 0.018 * d * (weich(t / 0.1) * (1 - weich((t - 0.6) / 0.6)) + (t > LAND ? Math.exp(-(t - LAND) * 7) * weich((t - LAND) / 0.05) : 0));
  const l = z.clone().add(v3(stoss * Math.sin(37 * t), ly * d + stoss * Math.sin(43 * t + 1), 0)), p = v3(Math.sin(yaw) * d, hoch * d, Math.cos(yaw) * d).add(z); p.y = Math.max(BODEN + 0.008, p.y);
  const k = { p: p.toArray() as V3, l: l.toArray() as V3, fov }; KAMS.set(t, k); return k;
};

// ── rzeczy i postacie, które spadają ──────────────────────────────────────────
type Art = "haus" | "auto" | "baum" | "laterne" | "bank" | "schild" | "r6" | "mensch" | "tier";
type Ding = { art: Art; i: number; wer: string; H: number; h: V3; x: number; z: number; rotY: number; d: number; te: number; L: number; platz: V3; ziel: [number, number]; lage: THREE.Quaternion; phi: number; drall: V3; bricht: boolean };
/** połówki wymiarów jako część wysokości */
const MASS: Record<Art, V3> = { haus: [0.33, 0.5, 0.3], auto: [0.75, 0.5, 1.55], baum: [0.36, 0.5, 0.36], laterne: [0.15, 0.5, 0.05], bank: [1.3, 0.5, 0.5], schild: [0.3, 0.5, 0.05], r6: [0.25, 0.5, 0.18], mensch: [0.24, 0.5, 0.2], tier: [0.24, 0.5, 0.22] };
const HOEHE_M: Record<string, number> = { baecker: 1.32, oma: 1.2, junge: 1.17, frau: 1.3, post: 1.3, hase: 1.3, igel: 0.85 };
const wesen = (a: Art) => a === "r6" || a === "mensch" || a === "tier";
/** miejsca w locie: [x, y na ekranie −1..1, głębia w odległościach kamera–Ben] */
const P_HAUS: V3[] = [[-0.9, 0.62, 2.4], [0.92, 0.36, 2.7], [-0.93, -0.36, 2.1], [0.9, -0.58, 2.3], [-0.48, 0.86, 3.1], [0.45, 0.8, 3.3], [-0.95, 0.1, 3.2], [0.95, -0.08, 3.0], [-0.55, -0.82, 2.8], [0.45, -0.85, 3.2],
  [0.02, 0.93, 3.6], [-1.0, 0.95, 2.0], [1.02, 0.9, 2.3], [-1.02, -0.9, 2.0], [0.05, -0.93, 3.4], [-0.8, -0.64, 3.4], [0.82, 0.64, 1.8], [0.6, 0.55, 3.8], [-0.62, 0.45, 3.9], [0.7, -0.38, 3.9], [-0.68, -0.18, 4.1], [0.25, -0.68, 4.0], [-0.25, 0.7, 4.0], [1.0, -0.82, 2.6]];
const P_WESEN: V3[] = [[-0.62, 0.34, 1.3], [0.64, 0.5, 1.4], [0.66, -0.26, 1.05], [-0.66, -0.3, 1.15], [-0.28, 0.62, 1.6], [0.32, -0.6, 1.3], [-0.38, -0.58, 1.8], [0.6, 0.16, 1.9], [-0.76, 0.68, 1.8], [0.16, 0.76, 2.0], [-0.6, 0.04, 2.2], [0.78, 0.02, 1.6], [-0.06, -0.72, 1.7]];
/** w locie rzeczy kurczą się płynnie (perspektywa katastrofy: twarz i Ben muszą być widać) */
const SKAL: Record<Art, number> = { haus: 0.47, auto: 0.6, baum: 0.42, laterne: 0.6, bank: 0.6, schild: 0.55, r6: 1, mensch: 1, tier: 1 };
const skala = (o: Ding, t: number) => lerp(1, SKAL[o.art], weich((t - o.te) / 0.8));
let DINGE: Ding[] | null = null;
const dinge = () => { if (DINGE) return DINGE; const L: Ding[] = []; let nh = 0, nw = 0;
  const neu = (art: Art, wer: string, H: number, x: number, z: number, rotY: number) => { const i = L.length, r = (k: number) => zufall(i, k), lebt = wesen(art);
    const platz: V3 = art === "haus" ? P_HAUS[nh++ % P_HAUS.length] : lebt ? P_WESEN[nw++ % P_WESEN.length] : [(i % 2 ? 1 : -1) * (0.85 + 0.3 * r(8)), (r(9) - 0.5) * 2, 2.8 + 1.8 * r(10)];
    // lądowanie: w polu widzenia kamery za Benem i po bokach, nigdy w butach (|x| 0,07–0,29 przy z < 0,21)
    const tiefe = lebt ? 0.015 + 0.15 * r(11) : art === "haus" ? 0.16 + 0.3 * r(11) : 0.06 + 0.3 * r(11), quer = (i % 2 ? 1 : -1) * (lebt ? 0.022 + 0.45 * (0.03 + 0.42 * tiefe) * r(12) * 2 : art === "haus" ? 0.025 + 0.085 * r(12) : 0.04 + 0.15 * r(12));
    const zx = ZIEL.x - 0.43 * tiefe + 0.9 * quer, zz0 = ZIEL.z - 0.9 * tiefe - 0.43 * quer, zz = Math.abs(zx) > 0.07 && Math.abs(zx) < 0.3 ? Math.max(zz0, 0.21 + 0.05 * r(13)) : zz0;
    const liegt = art === "haus" ? r(14) < 0.45 : !lebt && art !== "auto" && art !== "bank";
    L.push({ art, i, wer, H, h: MASS[art].map((v) => v * H) as V3, x, z, rotY, d: klemm(0.95 + 0.85 * (0.56 - z) + 0.12 * r(1), 0.9, 1.7), te: klemm(1.85 + 0.9 * (0.56 - z) + 0.3 * r(2), 1.85, 2.45), L: 4.38 + 0.95 * r(3), platz, ziel: [zx, zz],
      lage: liegt ? quat(0, (r(7) - 0.5) * 2, (i % 2 ? 1 : -1) * Math.PI / 2 * (art === "haus" ? 0.93 : 1)) : lebt ? quat(0, (r(7) - 0.5) * 1.2, 0) : quat(0, rotY + (r(7) - 0.5) * 1.4, (r(15) - 0.5) * 0.12),
      phi: r(4) * 6.28, drall: [(r(4) - 0.5) * 2.4, (r(5) - 0.5) * 2, (r(6) - 0.5) * 2.4], bricht: art === "haus" && i % 3 === 0 }); };
  const haus = (x: number, z: number, rotY: number, H: number) => neu("haus", "haus0" + (L.length % 8), H, x, z, rotY);
  ([[-0.056, 0.485], [-0.108, 0.47], [0.06, 0.44], [0.112, 0.48], [-0.072, 0.395], [-0.128, 0.385], [0.078, 0.37], [0.128, 0.39], [-0.076, 0.31], [-0.012, 0.335], [0.042, 0.27], [-0.142, 0.285], [0.14, 0.285]] as const)
    .forEach(([x, z], i) => haus(x, z, x < 0 ? 0.8 : -0.8, 0.046 + 0.005 * (i % 4)));
  [...Array(9)].forEach((_, i) => { const a = 0.95 + (i / 8) * (2 * Math.PI - 1.9); haus(0.215 * Math.sin(a), -0.02 + 0.215 * Math.cos(a), a, 0.07 + 0.006 * ((i * 7) % 3)); });
  [0.6, -2.2].forEach((a) => haus(0.09 * Math.sin(a), -0.02 + 0.09 * Math.cos(a), a, 0.08));
  // najpierw postacie przy Benie (pierwsze miejsca w locie = blisko kamery)
  neu("tier", "hase", 0.019 * 1.3, 0.036, 0.53, -0.3); neu("mensch", "baecker", 0.019 * 1.32, -0.036, 0.522, 0.25); neu("r6", "oma", 0.0235, -0.012, 0.49, 0.1); neu("tier", "igel", 0.021 * 0.85, -0.03, 0.56, 0.5);
  neu("mensch", "junge", 0.019 * 1.17, 0.034, 0.485, -0.2); neu("r6", "murat", 0.0235, 0.064, 0.535, -0.4); neu("mensch", "frau", 0.019 * 1.3, -0.068, 0.548, 0.5); neu("r6", "mayor", 0.0235, 0.012, 0.445, -0.1);
  neu("mensch", "post", 0.019 * 1.3, -0.052, 0.455, 0.35); neu("r6", "kevin", 0.0235, 0.098, 0.565, -0.5); neu("mensch", "oma", 0.019 * 1.2, -0.105, 0.56, 0.6); neu("r6", "lehrerin", 0.0235, 0.066, 0.45, -0.3); neu("mensch", "junge", 0.019 * 1.17, -0.016, 0.41, 0.2);
  ([[-0.042, 0.36], [0.046, 0.42], [-0.036, 0.235]] as const).forEach(([x, z], i) => neu("auto", "auto0" + i, 0.017, x, z, i % 2 ? Math.PI : 0));
  ([[-0.074, 0.5], [0.085, 0.4], [-0.066, 0.29], [0.062, 0.3], [0.135, 0.2], [-0.14, 0.2]] as const).forEach(([x, z], i) => neu("baum", "baum0" + i, 0.036 + 0.004 * (i % 3), x, z, i));
  ([[-0.056, 0.28], [0.056, 0.28], [-0.056, 0.39], [0.056, 0.37], [-0.082, 0.515], [0.082, 0.5]] as const).forEach(([x, z], i) => neu("laterne", "laterne0" + i, 0.046, x, z, i % 2 ? Math.PI / 2 : -Math.PI / 2));
  ([[-0.05, 0.42], [0.052, 0.505], [0.036, 0.34]] as const).forEach(([x, z], i) => neu("bank", "bank", 0.008, x, z, i === 0 ? 1.4 : -1.3));
  ([[-0.045, 0.505], [0.076, 0.47], [-0.074, 0.375]] as const).forEach(([x, z], i) => neu("schild", ["#d8232a", "#1c5fd0", "#f2b705"][i], 0.026, x, z, 0.3 - i * 0.3));
  return (DINGE = L); };

/** chwile zderzeń przy zsuwaniu */
const stossZeit = (o: Ding) => lerp(o.d, o.te, 0.55);
/** środek i obrót, póki rzecz siedzi na czapce */
const aufKappe = (o: Ding, t: number) => { const M = kappeMatrix(t), k = klemm((t - o.d) / (o.te - o.d)), zE = kante(klemm(o.x, -0.13, 0.13)) - 0.006, z = lerp(o.z, zE, k * k), x = lerp(o.x, klemm(o.x, -0.13, 0.13), weich((z - o.z) / Math.max(0.1, 0.45 - o.z)));
  const ruett = weich(t / 0.12), lat = o.art === "laterne" || o.art === "schild" || o.art === "baum", hupf = ruett * (1 - k) * (1 - weich((t - 1) / 0.5)) * Math.max(0, Math.sin(19 * t + o.phi)) * (wesen(o.art) ? 0.004 : 0.0018);
  const st = t > stossZeit(o) ? Math.exp(-(t - stossZeit(o)) * 6) * Math.sin((t - stossZeit(o)) * 24) : 0;
  const wank = ruett * (lat ? 0.28 * (1 - 0.5 * k) : 0.07) * Math.sin((lat ? 11 : 23) * t + o.phi);
  const eigen = quat(k * k * o.drall[0] * 0.35 + st * 0.3 + (wesen(o.art) ? -0.25 * weich((t - 0.25) / 0.3) * (1 - k) : 0), o.rotY + k * k * o.drall[1] * 0.4, k * k * o.drall[2] * 0.35 + wank + st * 0.25);
  const Q = new THREE.Quaternion().setFromRotationMatrix(M).multiply(eigen);
  // obrót wokół podstawy
  const c = v3(x, dach(x, z) + hupf, z).applyMatrix4(M).add(v3(0, o.H / 2, 0).applyQuaternion(Q)); return { c, Q }; };

const stuetz = (h: V3, q: THREE.Quaternion) => { const e = new THREE.Matrix4().makeRotationFromQuaternion(q).elements; return Math.abs(e[1]) * h[0] + Math.abs(e[5]) * h[1] + Math.abs(e[9]) * h[2]; };
const smax = (a: number, b: number, e = 0.006) => (a + b + Math.sqrt((a - b) * (a - b) + e * e)) / 2;
/** miejsce w locie: przyklejone do kadru, z własnym kołysaniem i dryfem */
const formation = (o: Ding, t: number) => { const K = fallKamera(t), p = v3(...K.p), f = v3(...K.l).sub(p), D = f.length(); f.divideScalar(D);
  const r = f.clone().cross(v3(0, 1, 0)).normalize(), u = r.clone().cross(f), tv = Math.tan(K.fov * Math.PI / 360), w = zeit(t), [px, py, m] = o.platz, rund = Math.hypot(px, py), raus = smax(rund, wesen(o.art) ? 0.86 : 1.02, 0.1) / Math.max(rund, 0.2), sx = klemm(px * raus, -1, 1), sy = klemm(py * raus, -0.97, 0.97), tief = m * D;
  const x = sx + 0.07 * Math.sin(1.7 * w + o.phi), y = sy + 0.06 * Math.sin(1.4 * w + 2 * o.phi) + (zufall(o.i, 20) - 0.4) * 0.16 * (w - 2.8);
  return p.addScaledVector(f, tief).addScaledVector(r, x * tv * 0.5625 * tief).addScaledVector(u, y * tv * tief); };
/** wypycha rzecz z linii kamera–Ben i z samej kamery */
const freiraum = (o: Ding, c: THREE.Vector3, t: number, k: number) => { const b = benStand(t).c, p = v3(...fallKamera(t).p), ab = b.clone().sub(p), L = ab.length(); ab.divideScalar(L);
  const R = Math.max(o.h[0], o.h[1], o.h[2] * 0.7) * skala(o, t), rel = c.clone().sub(p), s = klemm(rel.dot(ab), 0, L), quer = rel.clone().addScaledVector(ab, -s), d = quer.length(), frei = R + 0.012;
  if (d >= frei + 0.01) return c; // stała strona dla każdej rzeczy: przejście przez linię nie przerzuca jej skokiem na drugą stronę
  quer.addScaledVector(v3(-ab.z, 0.3, ab.x).normalize(), (o.i % 2 ? 0.6 : -0.6) * frei); return c.clone().addScaledVector(quer.normalize(), (smax(d, frei, 0.012) - d) * k); };

/** stan rzeczy w chwili t: środek, obrót, czas od uderzenia w podłogę (<0 jeszcze nie) */
const STAENDE = new Map<string, { c: THREE.Vector3; Q: THREE.Quaternion; auf: number }>();
export const stand = (o: Ding, t: number) => { const key = o.i + ":" + t, da = STAENDE.get(key); if (da) return da; if (STAENDE.size > 6000) STAENDE.clear(); const s = rechne(o, t); STAENDE.set(key, s); return s; };
const rechne = (o: Ding, t: number) => {
  if (t <= o.te) { const A = aufKappe(o, t); return { c: freiraum(o, A.c, t, weich((t - 0.9) / 0.6)), Q: A.Q, auf: -1 }; }
  if (t >= o.L) { const n = t - o.L, hopp = (wesen(o.art) ? 0.012 : 0.018) * Math.max(0, Math.sin(Math.PI * klemm(n / 0.28))) + 0.004 * Math.sin(Math.PI * klemm((n - 0.28) / 0.16));
    const wipp = Math.sin(Math.PI * klemm(n / 0.4)) * Math.sign(o.drall[0]), auf = wesen(o.art) ? weich((n - 0.14) / 0.34) : 1;
    const liegen = o.lage.clone().multiply(quat(-1.35, 0, 0)), Q = wesen(o.art) ? liegen.slerp(o.lage, auf) : o.lage.clone().multiply(quat(0.16 * wipp, 0, 0.12 * wipp));
    const jubel = wesen(o.art) ? 0.004 * Math.abs(Math.sin(7 * t + o.phi)) * weich((n - 0.55) / 0.3) : 0;
    return { c: v3(o.ziel[0], BODEN + SKAL[o.art] * stuetz(o.h, Q) + hopp + jubel, o.ziel[1]), Q, auf: n }; }
  const E = aufKappe(o, o.te), V = E.c.clone().sub(aufKappe(o, o.te - 0.02).c).divideScalar(0.02).clampLength(0, 0.4), tau = t - o.te;
  const flug = E.c.clone().addScaledVector(V, (1 - Math.exp(-4 * tau)) / 4), c = flug.lerp(formation(o, t), weich(tau / 0.75));
  // obrót: rozpędza się od zera; postacie tylko się kołyszą (nie koziołkują jak kłody)
  const w = zeit(t) - zeit(o.te), s = w * w / (w + 0.35), lebt = wesen(o.art);
  const Q = E.Q.clone().multiply(lebt ? quat(0.5 * Math.sin(2.6 * s + o.phi) - 0.5 * Math.sin(o.phi), o.drall[1] * 0.5 * s, 0.45 * Math.sin(2.1 * s + 2 * o.phi) - 0.45 * Math.sin(2 * o.phi)) : quat(o.drall[0] * s * 0.8, o.drall[1] * s, o.drall[2] * s * 0.8));
  if (lebt) Q.slerp(quat(0.35 * Math.sin(3 * w + o.phi), 0.9 * Math.sin(1.1 * w + o.phi), 0.4 * Math.sin(2.3 * w + o.phi)), weich((tau - 0.1) / 0.8));
  const h = o.h.map((v) => v * skala(o, t)) as V3, dauer = 0.8, k = weich((t - (o.L - dauer)) / dauer), rest = o.L - t;
  if (k > 0) { const liegen = lebt ? o.lage.clone().multiply(quat(-1.35, 0, 0)) : o.lage; Q.slerp(liegen, k);
    c.lerp(v3(o.ziel[0], BODEN + stuetz(h, liegen) + 0.42 * rest + 0.3 * rest * rest, o.ziel[1]), k); }
  // podłoga i twarz olbrzyma (nic przez nie nie przelatuje); freiraum znika przy lądowaniu
  c.z = smax(c.z, lerp(-1, 0.66, weich((c.y - 0.7) / 0.35)), 0.04);
  const f = freiraum(o, c, t, 1 - weich((t - (o.L - 0.25)) / 0.25));
  f.y = lerp(smax(f.y, BODEN + stuetz(h, Q), 0.008), f.y, weich((t - (o.L - 0.12)) / 0.12));
  return { c: f, Q, auf: -1 };
};

// ── tylko do sprawdzianu w node ───────────────────────────────────────────────
export const fallTest = { dach: (h: Float32Array) => { HOCH = h; }, dinge: () => dinge(), stand: (o: Ding, t: number) => stand(o, t), N: [NX, NZ, X0, Z0, R0] };

// ── obrazki miękkie (kurz, chmury, iskry) ─────────────────────────────────────
let WEICH: THREE.Texture | null = null;
/** biały kłąb o rozmytym, nierównym brzegu */
const weichTex = () => { if (WEICH) return WEICH; const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d")!;
  [...Array(22)].forEach((_, i) => { const a = zufall(i, 31) * 6.28, r = i ? 30 * Math.sqrt(zufall(i, 32)) : 0, R = i ? 18 + 14 * zufall(i, 33) : 46, px = 64 + r * Math.cos(a), py = 64 + r * Math.sin(a), g = x.createRadialGradient(px, py, 0, px, py, R);
    g.addColorStop(0, "rgba(255,255,255,0.34)"); g.addColorStop(0.55, "rgba(255,255,255,0.16)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
  WEICH = new THREE.CanvasTexture(c); WEICH.colorSpace = THREE.SRGBColorSpace; return WEICH; };
const Puff: React.FC<{ p: THREE.Vector3 | V3; s: number; o: number; farbe: string; dreh?: number; add?: boolean }> = ({ p, s, o, farbe, dreh = 0, add }) => o <= 0.005 ? null :
  <sprite position={p} scale={[s, s, 1]}><spriteMaterial map={weichTex()} color={farbe} opacity={Math.min(1, o)} rotation={dreh} transparent depthWrite={false} toneMapped={false} blending={add ? THREE.AdditiveBlending : THREE.NormalBlending} /></sprite>;
/** uderzenie: kłęby rozchodzą się kręgiem i rosną, pod nimi fala po podłodze */
const Aufprall: React.FC<{ x: number; z: number; n: number; r: number; i: number }> = ({ x, z, n, r, i }) => { if (n < 0 || n > 0.9) return null; const k = 1 - (1 - n / 0.9) ** 3, o = weich(n / 0.05) * (1 - weich((n - 0.2) / 0.7));
  return <>{[...Array(7)].map((_, j) => { const a = (j / 7) * 6.28 + i, q = r * (0.6 + 1.7 * k) * (0.8 + 0.4 * zufall(i, j)); return <Puff key={j} p={[x + Math.cos(a) * q, BODEN + r * (0.3 + 0.9 * k * zufall(i, j + 9)), z + Math.sin(a) * q]} s={r * (1 + 1.7 * k)} o={0.85 * o} farbe="#e6d8c2" dreh={a + k} />; })}
    <mesh position={[x, BODEN + 0.001, z]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[r * (0.8 + 3 * k), r * (1.05 + 3.1 * k), 40]} /><meshBasicMaterial color="#cfefff" transparent opacity={0.45 * (1 - weich(n / 0.55))} depthWrite={false} toneMapped={false} blending={THREE.AdditiveBlending} /></mesh></>; };

// ── odłamki: dachówki, cegły, szyby, iskry, okruchy (InstancedMesh) ───────────
type Stueck = { tb: number; quelle: () => THREE.Vector3; art: number; v: V3; s: number; dreh: V3; leben: number };
const SORTEN: { g: V3; farbe: string; glas?: number; licht?: boolean }[] = [{ g: [0.0065, 0.0012, 0.0048], farbe: "#b5452f" }, { g: [0.0052, 0.0028, 0.003], farbe: "#c9773f" }, { g: [0.005, 0.0062, 0.0005], farbe: "#bfeaff", glas: 0.65 }, { g: [0.0008, 0.0075, 0.0008], farbe: "#ffd36a", licht: true }, { g: [0.0022, 0.002, 0.0024], farbe: "#8d8478" }];
let STUECKE: Stueck[] | null = null;
const stuecke = () => { if (STUECKE) return STUECKE; const L: Stueck[] = [];
  const wurf = (tb: number, quelle: () => THREE.Vector3, n: number, arten: number[], tempo: number, hoch: number, leben: number) => { for (let j = 0; j < n; j++) { const i = L.length, r = (k: number) => zufall(i, 40 + k) - 0.5; let c: THREE.Vector3 | null = null;
    L.push({ tb: tb + 0.08 * (r(0) + 0.5), quelle: () => (c ??= quelle()), art: arten[j % arten.length], v: [r(1) * tempo * 2, (r(2) + 0.5) * hoch, r(3) * tempo * 2], s: 0.6 + (r(4) + 0.5) * 0.9, dreh: [r(5) * 30, r(6) * 30, r(7) * 30], leben: leben * (0.7 + 0.6 * (r(8) + 0.5)) }); } };
  dinge().forEach((o) => { const bei = (t: number) => () => stand(o, t).c.clone();
    // szwy czapki pękają: okruchy wyskakują spod wszystkiego
    wurf(0.05 + 0.6 * zufall(o.i, 50), () => aufKappe(o, 0.3).c.add(v3(0, -o.H / 2, 0)), 3, [4], 0.04, 0.12, 0.6);
    if (o.art === "haus") { wurf(stossZeit(o), bei(stossZeit(o)), 12, [0, 1, 0, 2], 0.14, 0.14, 0.9); wurf(o.te, bei(o.te), 4, [3], 0.18, 0.1, 0.45); }
    if (o.bricht) { const tb = 2.35 + 0.5 * zufall(o.i, 51); wurf(tb, bei(tb), 14, [0, 1, 2, 0, 1, 4], 0.11, 0.09, 1.5); }
    if (!wesen(o.art)) wurf(o.L, () => v3(o.ziel[0], BODEN + 0.004, o.ziel[1]), o.art === "haus" ? 10 : 4, o.art === "haus" ? [1, 0, 4, 2] : [4, 3], 0.12, 0.2, 0.7); });
  wurf(LAND, () => v3(ZIEL.x, BODEN + 0.002, ZIEL.z), 14, [4, 3], 0.07, 0.12, 0.55);
  return (STUECKE = L); };
const Truemmer: React.FC<{ t: number }> = ({ t }) => { const R = useRef<(THREE.InstancedMesh | null)[]>([]), MAX = 500;
  useLayoutEffect(() => { const n = SORTEN.map(() => 0), M = new THREE.Matrix4(), s = v3();
    for (const q of stuecke()) { const tau = t - q.tb; if (tau < 0 || tau > q.leben) continue; const m = R.current[q.art]!; if (n[q.art] >= MAX) continue;
      const w = zeit(t) - zeit(q.tb), p = q.quelle().clone().add(v3(q.v[0] * w, q.v[1] * w - 0.22 * w * w, q.v[2] * w)); p.y = Math.max(BODEN, p.y);
      const k = q.s * weich(tau / 0.05) * (1 - weich((tau / q.leben - 0.65) / 0.35));
      M.compose(p, quat(q.dreh[0] * w * 0.5, q.dreh[1] * w * 0.5, q.dreh[2] * w * 0.5), s.setScalar(k)); m.setMatrixAt(n[q.art]++, M); }
    R.current.forEach((m, i) => { if (!m) return; m.count = n[i]; m.instanceMatrix.needsUpdate = true; }); });
  return <>{SORTEN.map((s, i) => <instancedMesh key={i} ref={(m) => { R.current[i] = m; }} args={[undefined, undefined, MAX]} frustumCulled={false} castShadow={!s.licht && !s.glas}><boxGeometry args={s.g} />
    {s.licht ? <meshBasicMaterial color={s.farbe} toneMapped={false} blending={THREE.AdditiveBlending} transparent depthWrite={false} /> : <meshStandardMaterial color={s.farbe} roughness={s.glas ? 0.1 : 0.85} transparent={!!s.glas} opacity={s.glas ?? 1} emissive={s.glas ? "#3a86a8" : "#000000"} />}</instancedMesh>)}</>; };
/** smugi pędu: cienkie świetliste kreski mijające kamerę od dołu do góry */
const Smugen: React.FC<{ t: number }> = ({ t }) => { const m = useRef<THREE.InstancedMesh>(null), stark = weich((t - 2.75) / 0.4) * (1 - weich((t - 4.3) / 0.3)), N = 70;
  useLayoutEffect(() => { const K = fallKamera(t), p = v3(...K.p), f = v3(...K.l).sub(p), D = f.length(); f.divideScalar(D); const r = f.clone().cross(v3(0, 1, 0)).normalize(), u = r.clone().cross(f), tv = Math.tan(K.fov * Math.PI / 360), Q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(r, u, f.clone().negate())), M = new THREE.Matrix4();
    for (let i = 0; i < N; i++) { const tief = D * (0.8 + 1.8 * zufall(i, 60)), x = (i % 2 ? 1 : -1) * (0.3 + 0.75 * zufall(i, 61)), y = ((zufall(i, 62) + t * (1.6 + zufall(i, 63))) % 1) * 3 - 1.5;
      M.compose(p.clone().addScaledVector(f, tief).addScaledVector(r, x * tv * 0.5625 * tief).addScaledVector(u, y * tv * tief), Q, v3(tief * 0.0009, tief * tv * (0.05 + 0.12 * zufall(i, 64)) * stark, tief * 0.0009)); m.current!.setMatrixAt(i, M); }
    m.current!.instanceMatrix.needsUpdate = true; });
  return <instancedMesh ref={m} args={[undefined, undefined, N]} frustumCulled={false} visible={stark > 0.01}><sphereGeometry args={[1, 6, 8]} /><meshBasicMaterial color="#e8f6ff" transparent opacity={0.4 * stark} depthWrite={false} toneMapped={false} blending={THREE.AdditiveBlending} /></instancedMesh>; };
/** warstwa chmur, przez którą wszyscy przelatują */
const Wolken: React.FC<{ t: number }> = ({ t }) => { const an = weich((t - 2.5) / 0.5) * (1 - weich((t - 4.25) / 0.4)); if (an <= 0) return null; const p = v3(...fallKamera(t).p);
  return <>{[...Array(30)].map((_, i) => { const vorn = false, q = v3((zufall(i, 70) - 0.5) * 0.85 + 0.01 * Math.sin(t + i), 0.82 + 0.34 * zufall(i, 71), vorn ? 1.04 + 0.1 * zufall(i, 72) : 0.6 + 0.2 * zufall(i, 72)), s = 0.08 + 0.1 * zufall(i, 73);
    return <Puff key={i} p={q} s={vorn ? s * 0.7 : s} o={an * (vorn ? 0.3 : 0.45) * weich((q.distanceTo(p) - 0.05) / 0.12)} farbe={i % 3 ? "#f4f8ff" : "#cddcf4"} dreh={i} />; })}</>; };

// ── czapka pęka szwami i świeci na krawędzi daszka ────────────────────────────
let RISSE: { kern: THREE.TubeGeometry; hof: THREE.TubeGeometry; los: number }[] | null = null;
const risse = () => { if (RISSE) return RISSE;
  const rohr = (pts: [number, number][], los: number) => { const P: THREE.Vector3[] = [];
    for (let n = 0; n < pts.length - 1; n++) for (let j = 0; j < 6; j++) { const k = j / 6, i = n * 6 + j, x = lerp(pts[n][0], pts[n + 1][0], k) + (zufall(i, 80 + pts.length) - 0.5) * 0.018, z = lerp(pts[n][1], pts[n + 1][1], k) + (zufall(i, 81 + pts.length) - 0.5) * 0.018; P.push(v3(x, dach(x, z) + 0.0016, Math.min(z, kante(x) - 0.004))); }
    const c = new THREE.CatmullRomCurve3(P, false, "catmullrom", 0.1); return { kern: new THREE.TubeGeometry(c, P.length * 3, 0.0011, 5), hof: new THREE.TubeGeometry(c, P.length * 3, 0.0042, 6), los }; };
  RISSE = ([[[0.02, 0.5], [-0.03, 0.43], [0.015, 0.36], [-0.02, 0.27], [0.01, 0.16], [0, 0.02]], [[-0.02, 0.45], [-0.07, 0.47], [-0.11, 0.43]], [[0.01, 0.38], [0.06, 0.4], [0.12, 0.36]], [[-0.02, 0.27], [-0.09, 0.25], [-0.17, 0.18], [-0.22, 0.05]],
    [[0.01, 0.16], [0.09, 0.13], [0.2, 0.02], [0.24, -0.1]], [[0.02, 0.5], [0.05, 0.54], [0.1, 0.55]], [[0.02, 0.5], [-0.05, 0.55], [-0.11, 0.56]]] as [number, number][][]).map((p, i) => rohr(p, [0.04, 0.2, 0.3, 0.4, 0.5, 0.1, 0.15][i]));
  [0.75, 1.3, 1.85, 2.45, -0.75, -1.3, -1.85, -2.45, 3.14].forEach((a, i) => RISSE!.push(rohr([0, 0.07, 0.14, 0.2, 0.255].map((R) => [R * Math.sin(a), -0.02 + R * Math.cos(a)] as [number, number]), 0.25 + 0.09 * i)));
  RISSE.push(rohr([...Array(17)].map((_, i) => [0.17 * Math.sin((i / 16) * 6.283), -0.02 + 0.17 * Math.cos((i / 16) * 6.283)] as [number, number]), 0.7));
  const kx = [-0.14, -0.105, -0.07, -0.035, 0, 0.035, 0.07, 0.105, 0.14];
  const c = new THREE.CatmullRomCurve3(kx.map((x) => { const z = kante(x) - 0.004; return v3(x, dach(x, z) + 0.001, z); })); RISSE.push({ kern: new THREE.TubeGeometry(c, 90, 0.0016, 6), hof: new THREE.TubeGeometry(c, 90, 0.0065, 8), los: 1.35 });
  return RISSE; };
const Risse: React.FC<{ t: number; matrix?: (t: number) => THREE.Matrix4 }> = ({ t, matrix = kappeMatrix }) => { const g = useRef<THREE.Group>(null), puls = 0.8 + 0.2 * Math.sin(21 * t);
  useLayoutEffect(() => { g.current!.matrix.copy(matrix(t)); g.current!.matrixWorldNeedsUpdate = true; risse().forEach((r) => [r.kern, r.hof].forEach((q) => q.setDrawRange(0, Math.floor(q.index!.count / 3 * weich((t - r.los) / 0.55)) * 3))); });
  return <group ref={g} matrixAutoUpdate={false}>{risse().map((r, i) => <React.Fragment key={i}>
    <mesh geometry={r.kern} visible={t > r.los}><meshBasicMaterial color="#eaffff" toneMapped={false} /></mesh>
    <mesh geometry={r.hof} visible={t > r.los}><meshBasicMaterial color="#35c8ff" transparent opacity={0.4 * puls} depthWrite={false} toneMapped={false} blending={THREE.AdditiveBlending} /></mesh></React.Fragment>)}</group>; };

// ── modele ────────────────────────────────────────────────────────────────────
/** węzeł z kappe14 wyśrodkowany, o wysokości 1, frontem do +z; teile > 1: pocięty na kawałki (dom się rozłamuje) */
const VORLAGEN = new Map<string, THREE.Group[]>();
const vorlage = (name: string, teile: 1 | 4) => { const key = name + teile; let V = VORLAGEN.get(key); if (V) return V;
  const q = VORRAT?.getObjectByName(name); if (!q) throw new Error("Fall14: brak węzła " + name);
  const n = q.clone(true); n.position.set(0, 0, 0); n.quaternion.identity(); n.updateMatrixWorld(true);
  const B = new THREE.Box3().setFromObject(n), m = B.getCenter(v3()), H = B.max.y - B.min.y;
  V = [...Array(teile)].map((_, k) => { const g = new THREE.Group(), in_ = new THREE.Group(); g.add(in_); g.scale.setScalar(1 / H); in_.position.copy(m).negate();
    n.traverse((o) => { const e = o as THREE.Mesh; if (!e.isMesh) return; let geo = e.geometry;
      if (teile > 1) { const P = geo.attributes.position, I = geo.index!, idx: number[] = [], a = v3(), b = v3(), c = v3();
        for (let f = 0; f < I.count; f += 3) { a.fromBufferAttribute(P as THREE.BufferAttribute, I.getX(f)).applyMatrix4(e.matrixWorld); b.fromBufferAttribute(P as THREE.BufferAttribute, I.getX(f + 1)).applyMatrix4(e.matrixWorld); c.fromBufferAttribute(P as THREE.BufferAttribute, I.getX(f + 2)).applyMatrix4(e.matrixWorld);
          const s = a.add(b).add(c).divideScalar(3), wo = (s.x > m.x + 0.08 * H * Math.sin(s.y * 9 / H) ? 1 : 0) + (s.y > m.y + 0.12 * H * Math.sin(s.x * 11 / H) ? 2 : 0); if (wo === k) idx.push(I.getX(f), I.getX(f + 1), I.getX(f + 2)); }
        if (!idx.length) return; geo = new THREE.BufferGeometry(); Object.entries(e.geometry.attributes).forEach(([an, at]) => geo.setAttribute(an, at)); geo.setIndex(idx); }
      const x = new THREE.Mesh(geo, e.material); x.castShadow = x.receiveShadow = true; e.matrixWorld.decompose(x.position, x.quaternion, x.scale); in_.add(x); });
    return g; });
  VORLAGEN.set(key, V); return V; };
const Modell: React.FC<{ name: string; H: number; auf?: number }> = ({ name, H, auf }) => { const bricht = auf !== undefined, g = useMemo(() => vorlage(name, bricht ? 4 : 1).map((v) => v.clone(true)), [name, bricht]);
  return <group scale={H}>{g.map((o, k) => { const a = auf ?? 0, ex = k % 2 ? 1 : -1, ey = k > 1 ? 1 : -1;
    return <group key={k} position={[ex * 0.2 * a, ey * 0.17 * a, (k === 1 || k === 2 ? 0.1 : -0.1) * a]} rotation={[0.5 * ey * a, 0.35 * ex * a, -0.45 * ex * ey * a]}><primitive object={o} /></group>; })}</group>; };
const Bank: React.FC<{ H: number }> = ({ H }) => <group scale={H}>{([[0, -0.05, 0, 2.6, 0.14, 0.9, "#b7753a"], [0, 0.33, -0.4, 2.6, 0.34, 0.12, "#c98a48"], [-1.1, -0.3, 0, 0.14, 0.4, 0.8, "#2b2d36"], [1.1, -0.3, 0, 0.14, 0.4, 0.8, "#2b2d36"]] as const).map(([x, y, z, a, b, c, f], i) =>
  <mesh key={i} position={[x, y, z]} castShadow><boxGeometry args={[a, b, c]} /><meshStandardMaterial color={f} roughness={0.6} /></mesh>)}</group>;
const Schild: React.FC<{ H: number; farbe: string }> = ({ H, farbe }) => <group scale={H}><mesh position={[0, -0.12, 0]} castShadow><cylinderGeometry args={[0.03, 0.03, 0.76, 10]} /><meshStandardMaterial color="#c9ced6" metalness={0.7} roughness={0.35} /></mesh>
  <group position={[0, 0.3, 0.035]} rotation={[Math.PI / 2, 0, 0]}>{([[0.2, 0.03, farbe, 0], [0.145, 0.036, "#ffffff", 0], [0.09, 0.044, farbe, 0]] as const).map(([r, d, f], i) => <mesh key={i} castShadow><cylinderGeometry args={[r, r, d, 28]} /><meshStandardMaterial color={f} roughness={0.4} /></mesh>)}</group></group>;

/** jedna rzecz albo postać w swoim miejscu; postacie machają rękami i nogami we własnej fazie, głowa się spóźnia */
const Ding14: React.FC<{ o: Ding; t: number }> = ({ o, t }) => { const z = stand(o, t), n = z.auf, luft = t > o.te && n < 0, w = zeit(t), angst = weich((t - 0.2 - 0.02 * (o.i % 7)) / 0.25), ph = o.phi, tempo = 0.85 + 0.35 * zufall(o.i, 25);
  const strampelt = weich((t - o.d) / 0.2) * (1 - weich(n / 0.2)), jubelt = weich((n - 0.55) / 0.3);
  let inhalt: React.ReactNode;
  if (o.art === "haus") inhalt = <Modell name={o.wer} H={o.H} auf={o.bricht ? weich((t - 2.35 - 0.5 * zufall(o.i, 51)) / 0.45) * 0.75 + 0.6 * weich(n / 0.3) : undefined} />;
  else if (o.art === "auto" || o.art === "baum" || o.art === "laterne") inhalt = <Modell name={o.wer} H={o.H} />;
  else if (o.art === "bank") inhalt = <Bank H={o.H} />; else if (o.art === "schild") inhalt = <Schild H={o.H} farbe={o.wer} />;
  else { const fuss: V3 = [0, -o.H / 2, 0];
    if (o.art === "tier") inhalt = <Tier14 art={o.wer as "hase" | "igel"} t={t + ph} s={o.H / HOEHE_M[o.wer]} p={fuss} lauf={Math.max(strampelt, 0.15 * angst)} strecke={(w * 3 * tempo + ph) * (o.wer === "hase" ? 1.15 : 0.46) * o.H / HOEHE_M[o.wer]} jubel={jubelt} />;
    else if (o.art === "mensch") inhalt = <Mensch14 wer={o.wer} klein t={w * tempo + ph} s={o.H / HOEHE_M[o.wer]} p={fuss} lauf={strampelt} strecke={w * 2.2 * tempo + ph} geste={jubelt > 0.5 ? (o.i % 2 ? "jubel" : "winken") : angst > 0.5 ? "panik" : "keine"} />;
    else inhalt = <R6 look={{ ...CAST[o.wer], face: jubelt > 0.5 ? "happy" : t > 0.25 ? "shock" : "happy" }} t={w + ph} position={fuss} scale={o.H / 1.22}
      pose={{ walk: strampelt, strecke: w * 2.4 * tempo + ph, armsUp: luft ? 0.55 + 0.4 * Math.sin(13 * tempo * w + ph) : lerp(angst * (0.45 + 0.4 * Math.sin(12 * t + ph)), 0.7 + 0.3 * Math.sin(9 * t + ph), jubelt), wave: luft ? 0.45 + 0.45 * Math.sin(9 * w * tempo + 2 * ph) : 0,
        seit: luft ? 0.5 * Math.sin(11 * w * tempo + 3 * ph) : 0, kopf: [-0.6 * angst * (1 - weich((t - 0.85) / 0.3)) + (luft ? 0.3 * Math.sin(5 * w + ph) : -0.4 * jubelt), luft ? 0.35 * Math.sin(3.7 * w + 2 * ph) : 0], zug: luft ? [0.3 * Math.sin(13 * w + ph), -0.3 * Math.sin(11 * w + ph), 0.1] : [0, 0, 0], mouth: n > 0.55 ? 2 : t > 0.3 ? 3 : 0 }} />; }
  const R = o.art === "haus" ? o.H * 0.42 : wesen(o.art) ? 0.008 : o.H * 0.3;
  return <><group position={z.c} quaternion={z.Q} scale={skala(o, t)}>{inhalt}</group><Aufprall x={o.ziel[0]} z={o.ziel[1]} n={n} r={R * SKAL[o.art]} i={o.i} /></>; };

/** podmienia macierz czapki w Held14 na naszą (marker siedzi w aufKappe: marker → grupa denka → grupa czapki).
 *  Podmiana w updateMatrixWorld, czyli tuż przed rysowaniem: ustawiona w layoutEffect ginęła (stopy Bena w daszku, czapka bez przechyłu). */
const KappeFest: React.FC<{ t: number; matrix?: (t: number) => THREE.Matrix4 }> = ({ t, matrix = kappeMatrix }) => { const m = useRef<THREE.Group>(null);
  useLayoutEffect(() => { const k = m.current?.parent?.parent; if (!k) throw new Error("Fall14: brak grupy czapki"); const M = matrix(t), alt = k.updateMatrixWorld;
    k.updateMatrixWorld = function (this: THREE.Object3D, force?: boolean) { this.matrix.copy(M); this.matrixWorldNeedsUpdate = true; alt.call(this, force); };
    return () => { k.updateMatrixWorld = alt; }; });
  return <group ref={m} />; };

export const Fall14: React.FC<{ t: number; mund?: { auf: number; breit: number } }> = ({ t, mund }) => {
  if (!CAST.ben?.eigen || !figurDa()) throw new Error("B-102: nowy Ben niewczytany (ladeModelle)");
  const b = benStand(t), auge = v3(0, 1.4, 0.4), blickZu = b.c.clone().sub(auge);
  const blick: [number, number] = [klemm(Math.atan2(blickZu.x, Math.max(0.25, blickZu.z - 0.2)), -0.4, 0.4), klemm(Math.atan2(blickZu.y, 0.6), -0.5, 0.25)];
  const u = zeit(t), flail = b.flug * (1 - weich(b.auf / 0.1)), angst = weich((t - 0.2) / 0.2), lauf = weich((t - 0.95) / 0.15) * (1 - weich((t - 1.9) / 0.2));
  const oben = angst * (1 - weich((t - 0.85) / 0.3)), klopf = weich((b.auf - 0.55) / 0.15) * (1 - weich((b.auf - 1.0) / 0.15)), schaut = weich((b.auf - 1.05) / 0.3), k = Math.sin(17 * t);
  const pose: R6Pose = { walk: Math.max(lauf, flail), strecke: flail ? u * 2.9 : t * 2.6,
    armsUp: flail * (0.55 + 0.4 * Math.sin(13 * u)) + angst * (1 - flail) * (t < LOS ? 0.3 + 0.3 * Math.sin(13 * t) : 0),
    wave: flail * (0.45 + 0.45 * Math.sin(9.5 * u + 2)), seit: flail * 0.5 * Math.sin(11 * u + 1) + klopf * 0.12, lean: 0.22 * lauf + 0.18 * klopf,
    kopf: [-0.6 * oben - 0.8 * schaut + 0.35 * klopf + flail * 0.3 * Math.sin(5 * u - 1), flail * 0.3 * Math.sin(3.7 * u)],
    zug: [0.3 * flail * Math.sin(13 * u) + klopf * (-0.55 + 0.35 * k), -0.3 * flail * Math.sin(11 * u) + klopf * (-0.55 - 0.35 * k), 0.1 * flail], mouth: t < 0.25 ? 0 : b.auf > 1.1 ? 2 : b.auf > 0.3 ? 0 : 3 };
  const staunt = mund ?? { auf: 0.8 * weich((t - 2.7) / 0.6) * (1 - weich((t - 5.1) / 0.4)), breit: -0.45 };
  return <>
    <Held14 pose={[[0, "ruhe"], [0.55, "kappe"]]} mimik={[[0, "neutral"], [0.4, "wach"], [2.6, { wach: 1, rund: 0.6, auf: 0.5 }], [5.0, "grins"]]} blick={blick} blinzel={[0.7, 5.4]} leben={0} t={t} mund={staunt} kappe={t < 1.05 ? true : "hand"} aufKappe={<KappeFest t={t} />} />
    <Risse t={t} />
    {dinge().map((o) => <Ding14 key={o.i} o={o} t={t} />)}
    <group position={b.c} rotation={b.r}><group position={[0, -BEN_H / 2, 0]}><R6 look={{ ...CAST.ben, face: t < 0.25 ? "grin" : b.auf > 0.9 ? "happy" : "shock" }} t={t} position={[0, 0, 0]} scale={BEN_S} pose={pose} /></group></group>
    <Aufprall x={ZIEL.x} z={ZIEL.z} n={b.auf} r={0.011} i={99} />
    <Truemmer t={t} /><Smugen t={t} /><Wolken t={t} />
  </>;
};

// ── finał pod niebem (świat z Auftakt14); tory w finaleBahn.ts ───────────────
const FS = B.FS, BEN_R = B.BEN_H / 1.22;
const bahnKappe = () => B.setKappe({ M: (t) => kappeMatrix(t, 0, B.s5((t - 0.3) / 1.9)), dach, kante });
/** pęknięcia siedzą w układzie czapki: w Held14 jako dziecko czapki, więc odlatują razem z nią */
const RisseAufKappe: React.FC<{ t: number }> = ({ t }) => <group position={[0, -heldInfo().denko, 0]}><Risse t={t} matrix={EINS} /></group>;
const EINS = () => new THREE.Matrix4();

const Figur: React.FC<{ o: B.Ding; t: number }> = ({ o, t }) => { const z = B.stand(o, t), ph = o.phi, tempo = 0.85 + 0.35 * zufall(o.i, 25), n = z.auf;
  const luft = weich((t - o.te) / 0.4) * (1 - weich((t - o.L + 0.3) / 0.5)), jubelt = weich((n - 0.3) / 0.4), w = t * tempo + ph;
  let inhalt: React.ReactNode;
  if (o.art === "haus") inhalt = <Modell name={o.wer} H={z.H} auf={o.i % 4 === 0 && !o.held ? weich((t - 2.6 - zufall(o.i, 51)) / 1.2) * 0.45 + 0.4 * weich(n / 0.5) : undefined} />;
  else if (o.art === "auto" || o.art === "baum" || o.art === "laterne") inhalt = <Modell name={o.wer} H={z.H} />;
  else if (o.art === "bank") inhalt = <Bank H={z.H} />; else if (o.art === "schild") inhalt = <Schild H={z.H} farbe={o.wer} />;
  else { const fuss: V3 = [0, -z.H / 2, 0];
    if (o.art === "tier") inhalt = <Tier14 art={o.wer as "hase" | "igel"} t={w} s={z.H / HOEHE_M[o.wer]} p={fuss} lauf={Math.max(luft, 0.2)} strecke={w * (o.wer === "hase" ? 1.7 : 0.9) * z.H / HOEHE_M[o.wer]} jubel={jubelt} />;
    else if (o.art === "mensch") inhalt = <Mensch14 wer={o.wer} t={w} s={z.H / HOEHE_M[o.wer]} p={fuss} lauf={luft} strecke={w * 1.5} geste={jubelt > 0.5 ? (o.i % 2 ? "jubel" : "winken") : "panik"} />;
    else inhalt = <R6 look={{ ...CAST[o.wer], face: jubelt > 0.5 ? "happy" : "shock" }} t={w} position={fuss} scale={z.H / 1.22}
      pose={{ walk: luft, strecke: w * 1.8, armsUp: lerp(0.55 + 0.4 * Math.sin(8 * w + ph), 0.7 + 0.3 * Math.sin(9 * t + ph), jubelt), wave: 0.45 * luft * (1 + Math.sin(6 * w + 2 * ph)), seit: 0.5 * luft * Math.sin(7 * w + 3 * ph), kopf: [0.3 * luft * Math.sin(4 * w + ph), 0.35 * luft * Math.sin(3 * w + 2 * ph)], mouth: jubelt > 0.5 ? 2 : 3 }} />; }
  return <group position={z.c} quaternion={z.Q}>{inhalt}</group>; };

/** fala uderzenia: świetlne pierścienie po ziemi i krąg kurzu */
const Welle: React.FC<{ p: V3; n: number; R: number; i: number; ringe?: number }> = ({ p, n, R, i, ringe = 1 }) => { if (n < 0 || n > 1.3) return null; const k = 1 - (1 - n / 1.3) ** 3;
  return <>{[...Array(ringe)].map((_, j) => { const q = klemm(k * (1 + 0.35 * j) - 0.18 * j); return <mesh key={j} position={[p[0], 0.25 + 0.05 * j, p[2]]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[R * q, R * q * 1.07 + 0.3, 72]} /><meshBasicMaterial color="#9fe8ff" transparent opacity={0.8 * (1 - weich(n / 1.0))} depthWrite={false} toneMapped={false} side={THREE.DoubleSide} /></mesh>; })}
    {[...Array(ringe > 1 ? 26 : 6)].map((_, j, a) => { const w = (j / a.length) * 6.283 + i, q = R * 0.55 * k * (0.7 + 0.5 * zufall(i, j)) + 1.5; return <Puff key={"p" + j} p={[p[0] + Math.cos(w) * q, 0.8 + 2.4 * k * zufall(i, j + 9), p[2] + Math.sin(w) * q]} s={1.4 + (ringe > 1 ? 4.5 : 2.6) * k} o={weich(n / 0.07) * (1 - weich((n - 0.25) / 0.9))} farbe="#efdcb8" dreh={w + k} />; })}</>; };

/** odłamki w locie: dachówki, cegły, szyby i iskry z pękającej czapki, przy starcie domów i przy uderzeniu */
type Splitter = { tb: number; p: () => THREE.Vector3; art: number; v: V3; s: number; dreh: V3; leben: number };
let SPLITTER: Splitter[] | null = null;
const FARBE_S = ["#c4503a", "#e0924f", "#bfeaff", "#ffd36a"];
const splitter = () => { if (SPLITTER) return SPLITTER; const L: Splitter[] = [];
  const wurf = (tb: number, p: () => THREE.Vector3, n: number, arten: number[], tempo: number, leben: number) => { for (let j = 0; j < n; j++) { const i = L.length, r = (k: number) => zufall(i, 40 + k) - 0.5; let c: THREE.Vector3 | null = null;
    L.push({ tb: tb + 0.15 * r(0), p: () => (c ??= p()), art: arten[j % arten.length], v: [r(1) * tempo * 2, (r(2) + 0.35) * tempo, r(3) * tempo * 2], s: 0.55 + (r(4) + 0.5) * 0.8, dreh: [r(5) * 14, r(6) * 14, r(7) * 14], leben: leben * (0.7 + 0.6 * (r(8) + 0.5)) }); } };
  B.dinge().forEach((o) => { const bei = (t: number) => () => B.stand(o, t).c.clone();
    wurf(0.15 + 0.7 * zufall(o.i, 50), bei(0.2), 3, [3, 1], 6, 0.8);
    if (o.art === "haus") { wurf(o.te, bei(o.te), 8, [0, 1, 0, 2], 9, 1.3); if (o.i % 4 === 0) wurf(3.0 + zufall(o.i, 51), bei(3.3), 10, [0, 1, 2], 7, 1.6); }
    if (!B.wesen(o.art)) wurf(o.L, () => v3(o.ziel[0], 0.5, o.ziel[2]), 6, [0, 1, 3], 11, 0.8); });
  wurf(B.LAND, () => v3(0, 0.3, B.ENDE[2]), 40, [1, 3, 2], 10, 0.9);
  return (SPLITTER = L); };
const Splitterflug: React.FC<{ t: number }> = ({ t }) => { const R = useRef<(THREE.InstancedMesh | null)[]>([]), MAX = 600;
  useLayoutEffect(() => { const n = [0, 0, 0, 0], M = new THREE.Matrix4(), s = v3();
    for (const q of splitter()) { const tau = t - q.tb; if (tau < 0 || tau > q.leben || n[q.art] >= MAX) continue; const p = q.p().clone().add(v3(q.v[0] * tau, q.v[1] * tau - 3 * tau * tau, q.v[2] * tau)); p.y = Math.max(0.2, p.y);
      M.compose(p, quat(q.dreh[0] * tau, q.dreh[1] * tau, q.dreh[2] * tau), s.setScalar(q.s * weich(tau / 0.08) * (1 - weich((tau / q.leben - 0.6) / 0.4)))); R.current[q.art]!.setMatrixAt(n[q.art]++, M); }
    R.current.forEach((m, i) => { m!.count = n[i]; m!.instanceMatrix.needsUpdate = true; }); });
  return <>{FARBE_S.map((f, i) => <instancedMesh key={i} ref={(m) => { R.current[i] = m; }} args={[undefined, undefined, MAX]} frustumCulled={false}><boxGeometry args={i === 3 ? [0.09, 0.8, 0.09] : i === 2 ? [0.55, 0.65, 0.06] : [0.65, 0.18, 0.45]} />
    {i === 3 ? <meshBasicMaterial color={f} toneMapped={false} /> : <meshStandardMaterial color={f} roughness={i === 2 ? 0.1 : 0.8} emissive={i === 2 ? "#3a86a8" : "#000000"} />}</instancedMesh>)}</>; };

/** smugi pędu przy brzegach kadru i obłoki, które mijają grupę (stoją w świecie, więc widać spadanie) */
const Sturzwind: React.FC<{ t: number }> = ({ t }) => { const m = useRef<THREE.InstancedMesh>(null), stark = weich((t - 1.6) / 0.6) * (1 - weich((t - 4.2) / 0.5)), N = 46;
  useLayoutEffect(() => { const K = B.finaleKamera(t), p = v3(...K.p), f = v3(...K.l).sub(p).normalize(), r = f.clone().cross(v3(0, 1, 0)).normalize(), u = r.clone().cross(f), tv = Math.tan(K.fov * Math.PI / 360), Q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(r, u, f.clone().negate())), M = new THREE.Matrix4();
    for (let i = 0; i < N; i++) { const tief = 14 + 40 * zufall(i, 60), x = (i % 2 ? 1 : -1) * (0.55 + 0.5 * zufall(i, 61)), y = ((zufall(i, 62) + t * (0.9 + 0.6 * zufall(i, 63))) % 1) * 3 - 1.5;
      M.compose(p.clone().addScaledVector(f, tief).addScaledVector(r, x * tv * 0.5625 * tief).addScaledVector(u, y * tv * tief), Q, v3(tief * 0.0011, tief * tv * (0.05 + 0.12 * zufall(i, 64)) * stark, tief * 0.0011)); m.current!.setMatrixAt(i, M); }
    m.current!.instanceMatrix.needsUpdate = true; });
  return <><instancedMesh ref={m} args={[undefined, undefined, N]} frustumCulled={false} visible={stark > 0.01}><sphereGeometry args={[1, 6, 8]} /><meshBasicMaterial color="#ffffff" transparent opacity={0.5 * stark} depthWrite={false} toneMapped={false} /></instancedMesh>
    {[...Array(22)].map((_, i) => { const y = 30 + 8 * i, q = B.mitte(1 + 3.6 * (1 - i / 22)), s = i % 2 ? 1 : -1, c = v3(s * (24 + 22 * zufall(i, 70)), y, q.z + (zufall(i, 71) - 0.6) * 50), d = c.distanceTo(v3(...B.finaleKamera(t).p));
      return <group key={i}>{[0, 1, 2, 3].map((j) => <Puff key={j} p={[c.x + (j - 1.5) * 4.5, c.y + 2 * zufall(i, j + 72), c.z + 3 * zufall(i, j + 80)]} s={7 + 5 * zufall(i, j + 90)} o={0.75 * weich((d - 25) / 30)} farbe="#ffffff" dreh={i + j} />)}</group>; })}</>; };

/** auta z Auftakt, ale bez tych, które wjechałyby w kadr lądowania tuż przy kamerze */
const AutosFrei: React.FC<{ t: number }> = ({ t }) => { const g = useRef<THREE.Group>(null);
  useLayoutEffect(() => { const M = new THREE.Matrix4(), p = v3(), leer = new THREE.Matrix4().makeScale(0, 0, 0); g.current!.traverse((o) => { const e = o as THREE.InstancedMesh; if (!e.isInstancedMesh) return;
    for (let i = 0; i < e.count; i++) { e.getMatrixAt(i, M); p.setFromMatrixPosition(M); if (Math.abs(p.x) < 9 && p.z > 60 && p.z < 160) e.setMatrixAt(i, leer); } e.instanceMatrix.needsUpdate = true; }); });
  return <group ref={g}><Autos t={t} /></group>; };
/** domy i auta porwane z czapką, które w pierwszej fazie lotu spadają przez kadr obok Bena: [x, y (ekran w 1,9 s), głębia m, model, wysokość m] */
const BEIWERK: [number, number, number, string, number][] = [[-0.55, 0.55, 24, "haus02", 7], [0.6, -0.45, 19, "auto01", 2.6], [-0.7, -0.35, 34, "haus05", 7], [0.35, 0.78, 42, "haus07", 8], [-0.1, -0.8, 30, "baum02", 5], [0.75, 0.2, 40, "haus04", 7], [-0.85, 0.15, 17, "laterne01", 5], [0.15, 0.55, 60, "auto02", 2.6], [-0.35, 0.9, 55, "haus01", 8]];
const Beiwerk: React.FC<{ t: number }> = ({ t }) => { // wyrastają i kurczą się płynnie (bez pojawiania się skokiem)
  const da = B.s5((t - 0.7) / 0.8) * (1 - B.s5((t - 2.9) / 0.7)); if (da <= 0.001) return null;
  return <>{BEIWERK.map(([x, y, d, name, H], i) => { const off = B.imBild(1.9, x, y, d).sub(B.mitte(1.9)), q = t - 1.9, p = B.mitte(t).add(off); p.y += (6 + 5 * zufall(i, 90)) * q + 5 * q * q * q; p.x += (zufall(i, 91) - 0.5) * 4 * q;
    return <group key={i} position={p} rotation={[0.5 * q * (zufall(i, 92) - 0.5) * 3 + 0.3, i + q * (zufall(i, 93) - 0.5) * 3, q * (zufall(i, 94) - 0.5) * 3]}><Modell name={name} H={H * da} /></group>; })}</>; };

const FinaleKam: React.FC<{ t: number }> = ({ t }) => { const k = B.finaleKamera(t), c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = k.fov; c.aspect = 1080 / 1920; c.near = 0.6; c.far = 9000; c.position.set(...k.p); c.lookAt(...k.l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };

/** cały finał (niebo, światło, kamera, Fx) do własnego ThreeCanvas; t w sekundach 0…FALL_DAUER. Przed: ladeAuftakt14(), ladeModelle(), ladeFall14() */
export const Finale14: React.FC<{ t: number; mund?: { auf: number; breit: number } }> = ({ t, mund }) => {
  if (!CAST.ben?.eigen || !figurDa()) throw new Error("B-102: nowy Ben niewczytany (ladeModelle)");
  bahnKappe();
  const b = B.ben(t), kam = B.finaleKamera(t), dist = Math.hypot(kam.p[0] - kam.l[0], kam.p[1] - kam.l[1], kam.p[2] - kam.l[2]);
  const oben = v3(0, 1.45 * FS, 0.4 * FS + B.GZ), zu = b.c.clone().sub(oben);
  // oczy śledzą Bena, w locie dodatkowo biegają za tym, co lata
  const flieht = weich((t - 2.6) / 0.4) * (1 - weich((t - 4.4) / 0.5));
  const blick: [number, number] = [klemm(Math.atan2(zu.x, zu.z) + 0.32 * flieht * Math.sin(5.2 * t), -0.4, 0.4), klemm(-0.45 + 0.2 * flieht * Math.sin(3.7 * t + 1), -0.55, 0.2)];
  const staunt = mund ?? { auf: 0.85 * weich((t - 2.5) / 0.6) * (1 - weich((t - 4.9) / 0.4)), breit: -0.45 };
  const neigt = 0.03 * weich((t - 3.8) / 1.4), lauf = 1 - b.flug, u = t, f = b.flug, sitzt = weich((t - B.LAND) / 0.3);
  const pose: R6Pose = { walk: Math.max(f, lauf * (1 - weich((t - 0.9) / 0.4)) * weich(t / 0.2) * 0.6), strecke: u * 1.9, armsUp: f * (0.55 + 0.4 * Math.sin(8 * u)), wave: f * (0.45 + 0.45 * Math.sin(6 * u + 2)), seit: f * 0.5 * Math.sin(7 * u + 1),
    lean: 0.18 * Math.sin(Math.PI * klemm(b.auf / 0.7)), kopf: [f * 0.25 * Math.sin(4 * u - 1) - 0.18 * sitzt, f * 0.3 * Math.sin(3 * u)], zug: [0.3 * f * Math.sin(8 * u), -0.3 * f * Math.sin(7 * u), 0.1 * f], mouth: b.auf > 0.4 ? 0 : 3 };
  return <>
    <color attach="background" args={["#cde9fc"]} /><fog attach="fog" args={["#cde9fc", 340, 1700]} />
    <FinaleKam t={t} /><Umgebung k={0.24} /><Licht t={3} /><Himmel />
    <hemisphereLight args={["#e4f1ff", "#d8c49a", 0.35]} />
    <Unten /><AutosFrei t={t - B.LAND + 2.5} /><StadtWolken t={t} /><Heli t={t} /><group position={[-40, -25, -60]}><Voegel t={t} /></group>
    <group position={[0, 0, B.GZ]} rotation={[neigt, 0, 0]} scale={FS}>
      <Held14 t={t} leben={0.4} pose={[[0, "ruhe"], [0.35, "kappe"], [2.0, "ruhe"]]} mimik={[[0, "neutral"], [0.4, "wach"], [2.4, { wach: 1, rund: 0.6, auf: 0.5 }], [4.8, "grins"]]} blick={blick} blinzel={[0.7, 5.5]} mund={staunt} aufKappe={<><KappeFest t={t} matrix={B.capM} /><RisseAufKappe t={t} /></>} />
    </group>
    {B.dinge().map((o) => <Figur key={o.i} o={o} t={t} />)}
    <group position={b.c} quaternion={b.Q}><group position={[0, -B.BEN_H / 2, 0]}><R6 look={{ ...CAST.ben, face: t < 0.25 ? "grin" : b.auf > 0.9 ? "happy" : "shock" }} t={t} position={[0, 0, 0]} scale={BEN_R} pose={pose} /></group></group>
    {B.dinge().map((o) => <Welle key={o.i} p={o.ziel} n={t - o.L} R={B.wesen(o.art) ? 3.5 : 9} i={o.i} />)}
    <Welle p={B.ENDE} n={t - B.LAND} R={34} i={99} ringe={3} />
    <Beiwerk t={t} /><Splitterflug t={t} /><Sturzwind t={t} />
    <Fx focus={null} {...FX14} aoRadius={klemm(dist * 0.03, 0.35, 5)} sat={0.12} />
  </>;
};

export const Fall14Probe: React.FC = () => { const t = useCurrentFrame() / 60, [da, setDa] = useState(false), [h] = useState(() => delayRender("Fall14", { timeoutInMilliseconds: 240000 }));
  useEffect(() => { Promise.all([ladeAuftakt14(), Promise.all([fontsReady(), ladeModelle()]), ladeFall14()]).then(() => setDa(true)); }, []); useEffect(() => { if (da) continueRender(h); }, [da, h]);
  return <AbsoluteFill style={{ background: "#cde9fc" }}>{da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 46, near: 0.6, far: 9000 }}><Finale14 t={t} /></ThreeCanvas>}</AbsoluteFill>; };
