/** Gra aktorska Bena i mieszkańców (od E15). Czysta funkcja czasu: s = sekundy od początku gestu. Każda reakcja ma zamach → uderzenie → osiadanie,
 *  a części ciała ruszają się po kolei: głowa, tułów, ręce (liczby: skill stadt-ruch). Wynik dokładać przez mischPose/scale/dy w scenie. */
import type { Face, R6Pose } from "./R6";
export type Gefuehl = "schreck" | "freude" | "stolz" | "angst" | "idee" | "genervt" | "flehen" | "sieg" | "traurig" | "schleichen";
export type Spiel = { pose: R6Pose; face: Face; dy: number; dz: number; roll: number; scale: [number, number, number] };
const kl = (x: number) => Math.min(1, Math.max(0, x)), gl = (x: number) => { const k = kl(x); return k * k * (3 - 2 * k); };
/** sprężyna 0→1 z przestrzałem ok. 16 %, start po v sekundach */
export const feder = (s: number, v = 0, hz = 2.6, d = 0.5) => { const t = s - v; if (t <= 0) return 0; const w = 2 * Math.PI * hz, wd = w * Math.sqrt(1 - d * d); return 1 - Math.exp(-d * w * t) * (Math.cos(wd * t) + (d * w / wd) * Math.sin(wd * t)); };
/** zamach w przeciwną stronę przez pierwsze ~0,12 s */
const ausholen = (s: number) => Math.sin(Math.PI * kl(s / 0.13)) * (s < 0.13 ? 1 : 0);
const V = 0.1, KOPF = V, RUMPF = V + 0.05, ARME = V + 0.09;
/** szybkie, ale płynne spojrzenia na boki */
const blickwechsel = (t: number) => { const z = t * 1.7, i = Math.floor(z), b = (n: number) => 0.5 * Math.sin(n * 2.4); return b(i - 1) + (b(i) - b(i - 1)) * gl((z - i) / 0.3); };
export const spiele = (g: Gefuehl, s: number, k = 0): Spiel => {
  const a = ausholen(s), h = feder(s, KOPF), r = feder(s, RUMPF), m = feder(s, ARME), t = s + k * 0.37, atem = Math.sin(t * 2.1) * 0.012;
  let pose: R6Pose = {}, face: Face = "smile", dy = 0, dz = 0, roll = 0, q = -0.1 * a; // q = rozciągnięcie w pionie (ujemne = przysiad)
  switch (g) {
    case "schreck": { const hop = Math.sin(Math.PI * kl((s - V) / 0.32)); face = s < V ? "smile" : "shock"; dy = 0.22 * hop; dz = -0.28 * r; q += 0.14 * hop - 0.09 * Math.sin(Math.PI * kl((s - 0.42) / 0.16)); pose = { armsUp: 0.42 * m, seit: 0.55 * m, lean: -0.2 * r, kopf: [-0.16 * h, 0], shake: s > 0.55 ? 0.35 * kl((s - 0.55) / 0.12) * Math.exp(-(s - 0.55) * 3) : 0 }; break; }
    case "freude": case "sieg": { const T = g === "sieg" ? 0.5 : 0.62, u = Math.max(0, s - V), n = u / T, f = n - Math.floor(n), hoch = 4 * f * (1 - f) * Math.exp(-n * 0.12); face = "happy"; dy = (g === "sieg" ? 0.36 : 0.24) * hoch; q += 0.08 * hoch - 0.1 * (f < 0.12 || f > 0.88 ? 1 - Math.min(f, 1 - f) / 0.12 : 0) * kl(u / 0.1); pose = { armsUp: (g === "sieg" ? 1 : 0.8) * m, seit: 0.18 * m, kopf: [-0.18 * h, 0.12 * Math.sin(n * Math.PI)] }; roll = 0.05 * Math.sin(n * Math.PI) * r; break; }
    case "stolz": face = "smug"; pose = { cross: m, lean: -0.13 * r, kopf: [-0.2 * h, 0.22 * h] }; q += 0.04 * r; break;
    case "angst": face = "shock"; pose = { armsUp: 0.12 * m, cross: 0.55 * m, lean: 0.12 * r, shake: 0.55 * r, kopf: [0.05 * h, blickwechsel(t) * h] }; q -= 0.07 * r; dz = -0.06 * r; break;
    case "idee": { const z = gl((s - 0.55) / 0.1); face = z > 0.5 ? "grin" : "smile"; const p = feder(s, 0.6, 3); pose = { headScratch: m * (1 - z), armsUp: 0, wave: 0, point: 0, kopf: [0.16 * h * (1 - z) - 0.16 * p, 0.25 * h * (1 - z)], lean: 0.08 * r * (1 - z) - 0.06 * p, phone: 0.85 * p }; dy = 0.12 * Math.sin(Math.PI * kl((s - 0.6) / 0.26)); break; }
    case "genervt": face = "angry"; pose = { facepalm: m, lean: 0.16 * r, kopf: [0.24 * h, 0.09 * Math.sin(kl((s - 0.4) / 0.9) * Math.PI * 4)] }; q -= 0.05 * r; break;
    case "flehen": face = "sad"; pose = { armsUp: 0.5 * m, cross: 0.5 * m, lean: 0.2 * r + 0.04 * Math.sin(t * 9), kopf: [-0.22 * h, 0] }; q -= 0.08 * r; dz = 0.1 * r; break;
    case "traurig": face = "sad"; pose = { lean: 0.2 * r, kopf: [0.36 * h, 0.05 * Math.sin(t * 1.3)] }; q -= 0.1 * gl(s / 0.7); break;
    case "schleichen": face = "smug"; { const w = t * 1.5; pose = { walk: 0.55, strecke: w, lean: 0.26 * r, armsUp: 0.18 * m, kopf: [-0.12 * h, 0.4 * Math.sin(w * Math.PI) * h] }; dy = -0.02; q -= 0.05 + 0.04 * Math.abs(Math.sin(w * Math.PI * 2)); } break;
  }
  const y = 1 + q + atem, x = 1 / Math.sqrt(y); pose.blink = s > 0.5 && (t * 0.41) % 1 < 0.045;
  return { pose, face, dy: Math.max(-0.05, dy), dz, roll, scale: [x, y, x] };
};
