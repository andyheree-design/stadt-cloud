// E14 finał pod niebem: tory lotu (Ben, rzeczy, czapka, kamera). Czyste funkcje t, metry świata; bez Reacta, żeby tools/finale_ciaglosc.mjs mógł je mierzyć w node.
import * as THREE from "three";

export type V3 = [number, number, number];
export const FS = 110, GZ = -80, LAND = 5.0, DAUER = 6.0;
export const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
/** przejście o ciągłym przyspieszeniu */
export const s5 = (x: number) => { const k = klemm(x); return k * k * k * (k * (k * 6 - 15) + 10); };
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const zufall = (i: number, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), quat = (x = 0, y = 0, z = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, "YXZ"));

/** prawdziwa czapka: macierz w układzie figurki, wysokość wierzchu, przedni brzeg daszka */
export type Kappe = { M: (t: number) => THREE.Matrix4; dach: (x: number, z: number) => number; kante: (x: number) => number };
let K: Kappe | null = null;
export const setKappe = (k: Kappe) => { if (K) return; K = k; };
const cap = () => { if (!K) throw new Error("finaleBahn: najpierw setKappe"); return K; };

/** czas czapki pod rzeczami: łagodnie zwalnia i staje (bez szarpnięcia) */
const halt = (t: number) => t < 1.1 ? t : 1.1 + 0.8 * Math.tanh((t - 1.1) / 0.8);
/** czapka: do 1,5 s przechyla się w ręce, potem zrywa się i odlatuje w niebo (rozpęd, dalej stała prędkość) */
export const flugK = (t: number) => { const a = 0.5, d = 4.4, x = klemm((t - a) / d); return d * (x * x * x - x * x * x * x / 2) + Math.max(0, t - a - d); };
export const capM = (t: number) => { const F = flugK(t), M = cap().M(halt(t)), c = v3(0, 1.75, 0.1).applyMatrix4(M);
  const R = new THREE.Matrix4().makeRotationFromQuaternion(quat(-0.22 * F, 0.35 * F, 0.22 * F)), W = v3(-0.55 * F, 0.27 * F, -0.38 * F);
  return new THREE.Matrix4().makeTranslation(c.x + W.x, c.y + W.y, c.z + W.z).multiply(R).multiply(new THREE.Matrix4().makeTranslation(-c.x, -c.y, -c.z)).multiply(M); };
export const welt = (p: THREE.Vector3) => p.multiplyScalar(FS).add(v3(0, 0, GZ));

// ── spadanie grupy ────────────────────────────────────────────────────────────
export const BEN_H = 4.8;
const benKappe = (t: number) => { const c = cap(), z = lerp(c.kante(0) - 0.13, c.kante(0) - 0.012, s5(t / 1.6)), x = -0.006 * (1 - s5(t / 1.2));
  return welt(v3(x, c.dach(x, z) - 0.001, z).applyMatrix4(c.M(halt(t)))).add(v3(0, BEN_H / 2, 0)); };
export const ENDE: V3 = [0, BEN_H / 2, 105];
const tempo = (t: number) => s5((t - 0.3) / 2.0) * (1 - s5((t - 3.2) / 2.3)) * (1 - 0.3 * s5((t - 1.8) / 0.7) * (1 - s5((t - 2.6) / 0.9)));
let WEG: number[] | null = null;
const weg = (t: number) => { if (!WEG) { let s = 0; WEG = [0]; for (let i = 1; i <= 7200; i++) { s += tempo((i - 0.5) / 1200); WEG.push(s); } WEG = WEG.map((v) => v / s); }
  const x = klemm(t, 0, DAUER) * 1200, i = Math.min(7199, Math.floor(x)); return lerp(WEG[i], WEG[i + 1], x - i); };
let START: THREE.Vector3 | null = null;
/** środek spadającej grupy */
export const mitte = (t: number) => { START ??= benKappe(1.5).add(v3(0, 1.5, 6)); const F = weg(t);
  // w przód szybciej niż w dół: grupa najpierw odlatuje od twarzy i daszka
  const Fz = 1 - (1 - F) * (1 - F);
  return v3(lerp(START.x, ENDE[0], F), lerp(START.y, ENDE[1], F), lerp(START.z, ENDE[2], Fz)); };
export const ben = (t: number): { c: THREE.Vector3; Q: THREE.Quaternion; auf: number; flug: number } => {
  const a = s5((t - 0.4) / 2.3), c = benKappe(t).lerp(mitte(t), a), auf = t - LAND;
  if (auf > 0) c.y += 0.35 * Math.sin(Math.PI * klemm(auf / 0.7)) ** 2;
  const flug = s5((t - 1.0) / 0.8) * (1 - s5((t - 3.9) / 1.0));
  const Q = quat(flug * (-0.12 + 0.28 * Math.sin(2.3 * t)), lerp(0.25, -0.12, s5((t - 3.6) / 1.2)) + flug * 0.3 * Math.sin(1.9 * t + 1), flug * 0.3 * Math.sin(2.1 * t));
  return { c, Q, auf, flug }; };

// ── kamera: jedna jazda, klucze wygładzone ────────────────────────────────────
/** [t, odległość, obrót, wysokość kąta, punkt patrzenia nad Benem x y, fov] */
const FAHRT: number[][] = [[0, 16, 0.55, 0.3, 0, 1, 46], [0.8, 20, 1.0, 0.16, 0, 0.6, 50], [1.6, 15, 1.32, 0.02, 0, 0.2, 52], [2.2, 11.6, 1.25, -0.03, 0, 0.1, 50], [2.6, 11.4, 1.12, -0.08, 0, 0.3, 50],
  [3.45, 14, 0.14, -0.46, 0, 4.2, 58], [4.0, 14.5, -0.08, -0.44, 0, 4.4, 60], [4.6, 15.5, -0.04, -0.32, 0, 5.2, 72], [5.15, 14, 0.02, -0.34, 0, 5.0, 80], [6, 12.6, 0.0, -0.36, 0, 5.2, 80]];
const roh = (j: number, t: number) => { const n = FAHRT.length; if (t <= 0) return FAHRT[0][j]; if (t >= FAHRT[n - 1][0]) return FAHRT[n - 1][j]; let i = 0; while (i < n - 2 && t > FAHRT[i + 1][0]) i++;
  const a = FAHRT[i], b = FAHRT[i + 1], h = b[0] - a[0], k = (t - a[0]) / h, k2 = k * k, k3 = k2 * k, st = (m: number) => m <= 0 || m >= n - 1 ? 0 : (FAHRT[m + 1][j] - FAHRT[m - 1][j]) / (FAHRT[m + 1][0] - FAHRT[m - 1][0]);
  return (2 * k3 - 3 * k2 + 1) * a[j] + (k3 - 2 * k2 + k) * h * st(i) + (-2 * k3 + 3 * k2) * b[j] + (k3 - k2) * h * st(i + 1); };
const KAMS = new Map<number, { p: V3; l: V3; fov: number }>();
export const finaleKamera = (t: number): { p: V3; l: V3; fov: number } => {
  const da = KAMS.get(t); if (da) return da;
  const w = [0, 0, 0, 0, 0, 0, 0]; const c = v3(); let G = 0;
  for (let j = -14; j <= 14; j++) { const g = Math.exp(-j * j / 70), u = t + j * 0.045; G += g; for (let q = 1; q < 7; q++) w[q] += g * roh(q, u); c.addScaledVector(ben(klemm(u, 0, DAUER)).c, g); }
  c.divideScalar(G); const [d, yaw, e, lx, ly, fov] = w.slice(1).map((v) => v / G);
  const l = c.clone().add(v3(lx, ly, 0)), p = l.clone().add(v3(Math.sin(yaw) * Math.cos(e), Math.sin(e), Math.cos(yaw) * Math.cos(e)).multiplyScalar(d)); p.y = (p.y + 3.4 + Math.sqrt((p.y - 3.4) ** 2 + 4)) / 2;
  const k = { p: p.toArray() as V3, l: l.toArray() as V3, fov }; KAMS.set(t, k); return k; };
/** punkt świata widziany przez kamerę z chwili t w miejscu ekranu (x, y ∈ −1..1) i głębi w metrach */
export const imBild = (t: number, x: number, y: number, tief: number) => { const k = finaleKamera(t), p = v3(...k.p), f = v3(...k.l).sub(p).normalize(), r = f.clone().cross(v3(0, 1, 0)).normalize(), u = r.clone().cross(f), tv = Math.tan(k.fov * Math.PI / 360);
  return p.addScaledVector(f, tief).addScaledVector(r, x * tv * 0.5625 * tief).addScaledVector(u, y * tv * tief); };

// ── rzeczy i postacie ─────────────────────────────────────────────────────────
export type Art = "haus" | "auto" | "baum" | "laterne" | "bank" | "schild" | "r6" | "mensch" | "tier";
export const wesen = (a: Art) => a === "r6" || a === "mensch" || a === "tier";
export type Ding = { art: Art; i: number; wer: string; x: number; z: number; rotY: number; te: number; L: number; HK: number; HA: number; HB: number; A: V3; B: V3; ziel: V3; phi: number; drall: V3; held: boolean };
/** miejsca na ekranie: [x, y, głębia m, wysokość m]. A = nieważkość (2,5 s), B = przed twarzą (3,6 s) */
const HELDEN: [Art, string, number, number, number, number, number, number, number, number][] = [
  ["tier", "hase", -0.66, 0.54, 15, 4.2, -0.8, -0.42, 17, 4.4], ["mensch", "baecker", 0.66, 0.58, 16, 4.3, 0.82, 0.02, 19, 4.3], ["mensch", "oma", -0.72, -0.04, 14, 3.8, -0.84, 0.22, 21, 4],
  ["mensch", "post", 0.7, -0.1, 15, 4.2, 0.72, -0.5, 16, 4.2], ["tier", "igel", -0.56, -0.62, 13, 3, -0.5, -0.76, 18, 3.2], ["mensch", "junge", 0.54, -0.6, 14, 3.8, 0.56, -0.8, 21, 3.8]];
/** plan B: 5 dużych blisko przy rogach, 9 średnich na brzegach, reszta daleko; środek zostaje wolny dla Bena i twarzy */
const NAH: [Art, number, number, number, number][] = [["haus", -0.86, 0.66, 17, 7.6], ["auto", 0.82, -0.68, 12, 3], ["haus", 0.9, 0.6, 19, 8], ["baum", -0.86, -0.74, 13, 5.2], ["schild", 0.86, 0.2, 11, 3]];
const MITTEL: [Art, number, number, number, number][] = [["haus", -0.62, 0.9, 34, 6.5], ["haus", 0.5, 0.92, 38, 7], ["auto", -0.98, -0.3, 29, 2.6], ["haus", 0.98, -0.2, 36, 6.5], ["baum", 0.9, 0.06, 30, 5], ["haus", -0.96, 0.44, 40, 6], ["haus", 0.3, -0.92, 33, 5.5], ["laterne", -0.24, -0.9, 27, 5], ["haus", -0.92, -0.58, 42, 6]];
let DINGE: Ding[] | null = null;
export const dinge = () => { if (DINGE) return DINGE; const L: Ding[] = [], C = cap(); let fern = 0, held = 0;
  const nah = [...NAH], mit = [...MITTEL], nimm = (l: typeof NAH, art: Art) => { const i = l.findIndex((q) => q[0] === art); return i < 0 ? null : l.splice(i, 1)[0]; };
  const neu = (art: Art, wer: string, HK: number, x: number, z: number, rotY: number) => { const i = L.length, r = (k: number) => zufall(i, k);
    let a: [number, number, number, number], b: [number, number, number, number]; const h = HELDEN.findIndex((q) => q[0] === art && q[1] === wer), istHeld = h >= 0 && !L.some((o) => o.wer === wer && o.art === art && o.held);
    if (istHeld) { const q = HELDEN[h]; a = [q[2], q[3], q[4], q[5]]; b = [q[6], q[7], q[8], q[9]]; held++; }
    else { const q = nimm(nah, art) ?? nimm(mit, art);
      const n = fern++, w = n * 2.39996, fx = 0.95 * Math.cos(w), fy = 0.92 * Math.sin(w), klein = art === "haus" ? 4.2 : wesen(art) ? 2.8 : art === "auto" ? 1.8 : 2.8;
      b = q ? [q[1], q[2], q[3], q[4]] : [fx, fy, 58 + 40 * r(20), klein];
      // w nieważkości wszystko poza bohaterami zostaje daleko i przy brzegach
      a = [(n % 2 ? 1 : -1) * (0.5 + 0.55 * r(21)), (r(22) - 0.5) * 1.9, 46 + 44 * r(23), b[3] * (q ? 0.9 : 1)]; }
    const A = imBild(2.5, a[0], a[1], a[2]).sub(mitte(2.5)), B = imBild(3.65, b[0], b[1], b[2]).sub(mitte(3.65));
    // lądowanie: postacie na ulicy wokół Bena, rzeczy po bokach między domami
    const s = i % 2 ? 1 : -1, ziel: V3 = wesen(art) ? [s * (3.2 + 5.5 * r(11)), 0, ENDE[2] - 3 - 34 * r(12)] : [s * (art === "haus" ? 17 + 26 * r(11) : 9 + 16 * r(11)), 0, 20 + 78 * r(12)];
    L.push({ art, i, wer, x, z, rotY, te: istHeld ? 0.95 + 0.22 * h / 6 : klemm(0.85 + 1.5 * (C.kante(x) - z) + 0.3 * r(2), 0.85, 1.65), L: LAND - 0.28 + 0.6 * r(3), HK, HA: a[3], HB: b[3], A: A.toArray() as V3, B: B.toArray() as V3, ziel, phi: r(4) * 6.28, drall: [r(5) - 0.5, r(6) - 0.5, r(7) - 0.5], held: istHeld }); };
  const P = (x: number, z: number) => [x, z] as const;
  neu("tier", "hase", 2.6, 0.036, 0.53, -0.3); neu("mensch", "baecker", 2.8, -0.036, 0.52, 0.25); neu("mensch", "oma", 2.6, -0.075, 0.54, 0.5); neu("mensch", "post", 2.8, -0.052, 0.455, 0.35); neu("tier", "igel", 1.9, -0.03, 0.555, 0.5); neu("mensch", "junge", 2.6, 0.034, 0.485, -0.2);
  neu("r6", "oma", 2.6, -0.012, 0.49, 0.1); neu("r6", "murat", 2.6, 0.064, 0.535, -0.4); neu("r6", "mayor", 2.6, 0.012, 0.445, -0.1); neu("r6", "kevin", 2.6, 0.098, 0.51, -0.5); neu("r6", "lehrerin", 2.6, 0.066, 0.45, -0.3); neu("mensch", "frau", 2.8, -0.096, 0.5, 0.6);
  const haus = (x: number, z: number, rotY: number, H: number) => neu("haus", "haus0" + (L.length % 8), H, x, z, rotY);
  [P(-0.108, 0.47), P(0.112, 0.48), P(-0.06, 0.43), P(0.06, 0.41), P(-0.128, 0.385), P(0.128, 0.39), P(-0.072, 0.35), P(0.078, 0.33), P(-0.012, 0.3), P(0.042, 0.23), P(-0.142, 0.285), P(0.14, 0.285)].forEach(([x, z], i) => haus(x, z, x < 0 ? 0.8 : -0.8, 6 + 0.7 * (i % 4)));
  [...Array(9)].forEach((_, i) => { const a = 0.95 + (i / 8) * (2 * Math.PI - 1.9); haus(0.215 * Math.sin(a), -0.02 + 0.215 * Math.cos(a), a, 8 + 0.7 * ((i * 7) % 3)); });
  [0.6, -2.2].forEach((a) => haus(0.09 * Math.sin(a), -0.02 + 0.09 * Math.cos(a), a, 9));
  [P(-0.042, 0.36), P(0.046, 0.42), P(-0.036, 0.22)].forEach(([x, z], i) => neu("auto", "auto0" + i, 1.9, x, z, i % 2 ? Math.PI : 0));
  [P(-0.074, 0.5), P(0.085, 0.4), P(-0.066, 0.29), P(0.062, 0.3), P(0.135, 0.2), P(-0.14, 0.2)].forEach(([x, z], i) => neu("baum", "baum0" + i, 4 + 0.3 * (i % 3), x, z, i));
  [P(-0.056, 0.26), P(0.056, 0.27), P(-0.082, 0.515), P(0.082, 0.5)].forEach(([x, z], i) => neu("laterne", "laterne0" + i, 5, x, z, i % 2 ? Math.PI / 2 : -Math.PI / 2));
  [P(-0.05, 0.42), P(0.036, 0.34)].forEach(([x, z]) => neu("bank", "bank", 0.9, x, z, 1.4));
  [P(-0.045, 0.505), P(0.076, 0.47), P(-0.074, 0.375)].forEach(([x, z], i) => neu("schild", ["#d8232a", "#1c5fd0", "#f2b705"][i], 2.9, x, z, 0.3 - i * 0.3));
  if (held !== 6) throw new Error("finaleBahn: bohaterów " + held);
  return (DINGE = L); };

/** półwysokość nad ziemią po obróceniu (leżące rzeczy nie zapadają się) */
const STUETZ: Partial<Record<Art, number>> = { haus: 0.5, auto: 0.5, baum: 0.4, bank: 0.5 };
const rohStand = (o: Ding, t: number): { c: THREE.Vector3; Q: THREE.Quaternion; H: number; auf: number } => {
  const C = cap(), lebt = wesen(o.art), M = C.M(halt(t)), auf = t - o.L;
  const k = s5((t - 0.3) / 1.2), x = lerp(o.x, klemm(o.x, -0.13, 0.13), k * 0.6), z = lerp(o.z, C.kante(x) - 0.006, k * k * 0.8);
  const ruett = s5(t / 0.3), hupf = ruett * Math.sin(5 * t + o.phi) ** 2 * (lebt ? 0.004 : 0.0016);
  const Q0 = new THREE.Quaternion().setFromRotationMatrix(M).multiply(quat(0.35 * k * o.drall[0], o.rotY, 0.35 * k * o.drall[2] + ruett * 0.07 * Math.sin(9 * t + o.phi)));
  const sitz = welt(v3(x, C.dach(x, z) + hupf, z).applyMatrix4(M)).add(v3(0, o.HK / 2, 0).applyQuaternion(Q0));
  const a = s5((t - (o.held ? o.te - 0.3 : o.te - 0.5)) / (o.held ? 2.2 : 2.7)), w = s5((t - 2.15) / 1.8);
  const drift = v3(1.2 * Math.sin(2.3 * t + o.phi), 1.1 * Math.sin(1.9 * t + 2 * o.phi), 0.9 * Math.sin(1.7 * t + 3 * o.phi));
  const frei = mitte(t).add(v3(...o.A).lerp(v3(...o.B), w)).add(drift);
  // łuk na zewnątrz, gdy zmienia się plan: nikt nie przelatuje przez Bena
  const raus = v3(...o.A).lerp(v3(...o.B), 0.5); if (!o.held) frei.addScaledVector(raus.normalize(), 7 * Math.sin(Math.PI * w) ** 2);
  const c = sitz.lerp(frei, a);
  const s = lerp(1, lerp(o.HA, o.HB, w) / o.HK, a); let H = o.HK * s;
  const zeit = t - o.te;
  const Qf = lebt ? quat(0.45 * Math.sin(2.4 * t + o.phi), lerp(1.25, 0, w) + 0.6 * o.drall[1] + 0.35 * Math.sin(1.5 * t + o.phi), 0.55 * o.drall[2] + 0.3 * Math.sin(1.9 * t + 2 * o.phi))
    : quat(o.drall[0] * 0.9 * zeit + 0.25, o.rotY + o.drall[1] * 1.6 * zeit, o.drall[2] * 0.9 * zeit);
  const Q = Q0.clone().slerp(Qf, a);
  const b = s5((t - (o.L - 1.95)) / 1.95);
  if (b > 0) { const lage = lebt ? quat(0, o.drall[1] * 0.9, 0) : quat(o.drall[0] * 0.3, o.rotY + o.drall[1], o.art === "laterne" || o.art === "schild" ? 1.45 : o.drall[2] * 0.3);
    const boden = o.art === "laterne" || o.art === "schild" ? 0.25 : H * (STUETZ[o.art] ?? 0.5);
    Q.slerp(lage, b); c.lerp(v3(o.ziel[0], boden, o.ziel[2]), b); }
  c.y = (c.y + H * 0.25 + Math.sqrt((c.y - H * 0.25) ** 2 + 1)) / 2;
  if (auf > 0) c.y += (lebt ? 0.4 : 0.5) * Math.sin(Math.PI * klemm(auf / 0.7)) ** 2;
  return { c, Q, H, auf }; };
/** tor wygładzony w czasie: żadnych szarpnięć na złączeniach faz */
export const stand = (o: Ding, t: number) => { const z = rohStand(o, t), c = v3(); let G = 0;
  for (let j = -11; j <= 11; j++) { const g = Math.exp(-j * j / 48); G += g; c.addScaledVector(j ? rohStand(o, klemm(t + j * 0.04, 0, DAUER)).c : z.c, g); }
  return { ...z, c: c.divideScalar(G) }; };
