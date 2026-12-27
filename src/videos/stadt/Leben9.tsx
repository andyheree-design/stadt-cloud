// E09 v2 RUCH: skoki z wybiciem i lądowaniem, chód bez ślizgu, akcje postaci, tłumu i giganta. Wszystko jest czystą funkcją czasu.
// Zasada (B-53): najniższy punkt ciała leży na podłożu, chyba że trwa krótki lot balistyczny. Zasada (B-54): każda akcja ma przygotowanie, akcję i skutek.
// Układ lokalny postaci: +z = przód, dr = obrót, lean > 0 = pochylenie do przodu. „uhr” = zegar, który dostaje R6 (t + dt).
import React from "react";
import * as THREE from "three";
import { rig, R6Pose } from "./R6";
import { M7 } from "./R7";
import type { Guy } from "./Crowd";
import { V3, surf, nasenY, rnd, BODEN } from "./Hase9";

const PI = Math.PI, G = 20; // G: „kreskówkowe” przyciąganie, lot 0,35–0,6 s
const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const glatt = (x: number) => { const q = klemm(x); return q * q * (3 - 2 * q); };
const mix = (a: number, b: number, k: number) => a + (b - a) * k;
type K = [number, number];
/** klatki kluczowe [u, wartość] z łagodnym przejściem */
export const kf = (u: number, ...k: K[]) => { if (u <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (u < k[i][0]) return mix(k[i - 1][1], k[i][1], glatt((u - k[i - 1][0]) / (k[i][0] - k[i - 1][0]))); return k[k.length - 1][1]; };
const bogen = (p: number) => (p <= 0 || p >= 1 ? 0 : 4 * p * (1 - p));
const flugzeit = (h: number) => klemm(2 * Math.sqrt((2 * h) / G), 0.35, 0.6);

// ───────── podłoże ─────────
const topE = (c: V3, r: V3, x: number, z: number) => { const q = 1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2; return q > 0 ? c[1] + r[1] * Math.sqrt(q) : -99; };
/** policzek pod okiem (Ball w Patrick): tam stoi policjant z mandatem */
export const backenY = (x: number, z: number) => topE([Math.sign(x || 1) * 6.2, -7.5, 75], [8, 6.6, 7], x, z);
export type Boden = number | ((x: number, z: number) => number);
/** podłoże najbliższe stopom w p: kuchnia 300, futro, nos, policzek; null = nic w promieniu 0,4 (postać naprawdę wisi) */
export const bodenVon = (p: V3, b?: Boden): ((x: number, z: number) => number) | null => {
  if (b !== undefined) return typeof b === "number" ? () => b : b;
  if (p[1] > 250) { const h = p[1] > 320 ? 340 : 300; return Math.abs(p[1] - h) < 0.4 ? () => h : null; } // kuchnia 300, Ruf-Amt 340
  const f = [surf, (x: number, z: number) => Math.max(nasenY(x, z), surf(x, z)), (x: number, z: number) => Math.max(backenY(x, z), surf(x, z))].map((g) => ({ g, d: Math.abs(g(p[0], p[2]) - p[1]) })).sort((a, b) => a.d - b.d)[0];
  return f.d < 0.4 ? f.g : null; };

/** najniższy punkt postaci R6/R7 względem jej początku (kroki, pochylenie, leżenie, podskok z rig) */
export const tiefpunkt = (pose: R6Pose, uhr: number, roll = 0) => {
  const q = rig(pose, uhr), ro = roll + q.shake, cb = Math.cos(q.bodyPitch), sb = Math.sin(q.bodyPitch); let m = 9;
  const pt = (x: number, y: number, z: number) => { const Y = y * cb - z * sb; for (const s of [-1, 1]) m = Math.min(m, Y * Math.cos(ro) + s * x * Math.sin(ro)); };
  for (const s of [-1, 1]) { const a = s * q.swing + (q.dance ? Math.sin(q.dph + s) * 0.2 * q.dance : 0), dz = q.sit > 0.5 ? 0.19 : 0; for (const z of [-0.106 + dz, 0.15 + dz]) pt(0.19, 0.4 - 0.4 * Math.cos(a) - z * Math.sin(a), -0.4 * Math.sin(a) + z * Math.cos(a)); }
  if (Math.abs(q.bodyPitch) > 0.6) for (const [y, z] of [[0.4, 0.1], [0.8, 0.1], [0.82, 0.13], [1.12, 0.13]]) { pt(0.13, y, z); pt(0.13, y, -z); }
  return m + q.bob; };

// ───────── skok ─────────
export type Sprung9 = { h?: number; n?: number; phase?: number; sek?: number };
/** przykucnięcie → wybicie → lot (parabola 0,35–0,6 s) → lądowanie z gasnącym odbiciem. sek = długość ujęcia; squash/streck 0..1 → skala(); staub 0..1 od lądowania. */
export const sprung = (u: number, { h = 0.45, n = 1, phase = 0, sek = 1 }: Sprung9 = {}) => {
  const T0 = flugzeit(h), A = Math.max(0.05, sek * (1 - phase)); let m = Math.max(1, Math.round(n)); while (m > 1 && A / m < T0 + 0.26) m--;
  const Z = A / m, T = Math.min(T0, Z * 0.62), H = h * (T / T0) ** 2, c = Math.min(Z * 0.18, klemm(Z * 0.15, 0.09, 0.22)), s = u * sek - phase * sek, ruhe = { y: 0, squash: 0, streck: 0, arms: 0, staub: 0, kontakt: true, flug: T, hoehe: H };
  if (s <= 0) return ruhe;
  const i = Math.min(m - 1, Math.floor(s / Z)), q = s - i * Z, seit = q >= c + T ? q - c - T : i > 0 ? q + Z - c - T : -1, staub = seit < 0 ? 0 : klemm(seit / 0.5);
  if (q < c) { const p = q / c; return { ...ruhe, squash: kf(p, [0, 0], [0.5, 1], [1, 0]), streck: kf(p, [0.5, 0], [1, 1]), arms: kf(p, [0, 0], [0.5, -0.22], [1, 0.15]), staub }; }
  if (q < c + T) { const p = (q - c) / T; return { ...ruhe, y: H * bogen(p), streck: kf(p, [0, 1], [0.5, 0.12], [0.85, 0.5], [1, 0.35]), arms: kf(p, [0, 0.15], [0.5, 1], [1, 0.8]), staub, kontakt: p <= 0 }; }
  const L = Math.min(Z - c - T, 0.5), w = Math.exp(-6.5 * seit) * Math.sin(2 * PI * 3.1 * seit) * 1.5 * (1 - glatt(seit / Math.max(0.05, L)));
  return { ...ruhe, squash: klemm(w), streck: klemm(-w) + 0.35 * (1 - glatt(seit / 0.05)), arms: 0.8 * (1 - glatt(seit / Math.min(0.32, L))), staub }; };
/** skala z zachowaniem objętości, oś w stopach */
export const skala = (q: { squash: number; streck?: number }, k = 1): V3 => { const y = 1 - 0.24 * q.squash * k + 0.13 * (q.streck ?? 0) * k, x = 1 / Math.sqrt(y); return [x, y, x]; };

// ───────── chód ─────────
/** kroki dokładnie na drodze D: q 0..1 = faza; d = przebyta droga; noga podporowa stoi (błąd ok. 3 cm) */
const schritte = (q: number, D: number, uhr: number, s = 1) => { const N = Math.max(1, Math.round(D / (0.8 * s * Math.sin(0.62)))), sA = klemm(D / (0.8 * s * N), 0, 0.93), A = Math.asin(sA), ph = PI * N * klemm(q), j = Math.min(N - 1, Math.floor(ph / PI)), r = ph - j * PI, f = Math.sin(A * Math.sin(r)) / (sA || 1), gang = (j + (r < PI / 2 ? f / 2 : 1 - f / 2)) / N;
  return { d: D * mix(klemm(q), gang, 0.55), pose: { walk: A / 0.75, walkSpeed: ph / (2 * PI * Math.max(1e-4, uhr)) } as R6Pose }; };
/** przejście a → b po futrze; t = sekundy od startu, tempo m/s, uhr = zegar R6 tej postaci */
export const laufen = (t: number, a: V3, b: V3, tempo = 1.6, o: { uhr?: number; s?: number; boden?: Boden } = {}) => {
  const dx = b[0] - a[0], dz = b[2] - a[2], D = Math.hypot(dx, dz), uhr = o.uhr ?? t, R = 0.18, dauer = D / tempo + R, s = klemm(t, 0, dauer), r = Math.min(R, dauer / 2);
  const weg = s < r ? (s * s) / (2 * r) : s > dauer - r ? dauer - r - ((dauer - s) ** 2) / (2 * r) : s - r / 2, q = D ? klemm(weg / (dauer - r)) : 1, k = schritte(q, D, uhr, o.s), e = D ? k.d / D : 1, x = a[0] + dx * e, z = a[2] + dz * e, pose = D && q > 0 && q < 1 ? k.pose : {};
  const f = bodenVon(a, o.boden) ?? (() => a[1]), y = f(x, z) - tiefpunkt(pose, uhr) * (o.s ?? 1);
  return { p: [x, y, z] as V3, rotY: D ? Math.atan2(dx, dz) : 0, pose, q, dauer, fertig: t >= dauer }; };

// ───────── życie w tle ─────────
/** drobny ruch: oddech, ciężar z nogi na nogę (przechył wokół stóp), spojrzenia, gest co 1–2 s; każde k inne. kopf = [góra/dół, bok] */
export const leben = (t: number, k: number) => {
  const r = (i: number) => rnd(k + 1, i), P = 1.1 + r(61) * 0.8, z = t / P + r(62) * 7, i = Math.floor(z), f = z - i, ziel = (j: number) => (rnd(j * 3 + k * 17, 63) - 0.5) * 1.1, hoch = (j: number) => (rnd(j * 3 + k * 17, 64) - 0.5) * 0.3, w = glatt((f * P) / 0.24);
  const Q = 1 + r(65), y = t / Q + r(66) * 5, n = Math.floor(y), g = Math.sin(PI * klemm(((y - n) * Q) / 0.75)) ** 2, art = Math.floor(rnd(n * 5 + k * 13, 67) * 5), sw = Math.sin(2 * PI * (0.32 + r(68) * 0.2) * t + r(69) * 6.3), at = Math.sin(2 * PI * (0.34 + r(70) * 0.12) * t + r(71) * 6.3);
  const pose: R6Pose = { lean: at * 0.012 + (art === 0 ? 0.13 : art === 3 ? -0.09 : 0) * g }; if (art === 1) pose.point = 0.55 * g; if (art === 2) pose.headScratch = 0.95 * g; if (art === 4) pose.armsUp = 0.16 * g;
  return { pose, kopf: [mix(hoch(i - 1), hoch(i), w) + (art === 3 ? -0.25 * g : 0), mix(ziel(i - 1), ziel(i), w)] as [number, number], roll: sw * 0.035, dr: sw * 0.04, atem: 1 + at * 0.012 }; };

/** mały Patrick z tła: po każdym okrzyku podnosi rękę, nikt nie patrzy, opuszcza ją; za każdym razem z mniejszą nadzieją. t i rufe w tych samych sekundach */
export const patrickKlein = (t: number, rufe: number[]) => { let hand = 0, trau = 0;
  rufe.forEach((s, i) => { const q = t - s, mut = Math.max(0.5, 1 - i * 0.12); hand = Math.max(hand, mut * kf(q, [0.14, 0], [0.36, 1.04], [0.46, 0.96], [0.95, 0.92], [1.5, 0])); trau = Math.max(trau, kf(q, [0.9, 0], [1.4, 1], [2.1, 0.75], [3, 0.4])); });
  trau *= 1 - klemm(hand); return { pose: { point: 1.9 * hand, lean: 0.2 * trau - 0.05 * hand } as R6Pose, kopf: [0.42 * trau - 0.22 * hand, 0] as [number, number], scale: [1, 1 - 0.035 * trau + 0.02 * hand, 1] as V3, hand, traurig: trau }; };

// ───────── akcje postaci ─────────
export type Aktion9 = "rufen" | "wegfliegen" | "ziehen" | "schleichen" | "rutschen" | "lachen" | "umdrehen" | "hand" | "fangen" | "putzen" | "giessen" | "erschrecken" | "jubeln" | "festhalten";
export type AktOpt = { sek?: number; weg?: number; winkel?: number; s?: number };
export type AktErg = { pose: R6Pose; dp: V3; dr: number; scale: V3; roll: number; kopf: [number, number]; staub: number; rutscht: boolean };
const hand = (h: number) => 1.9 * h; // point > 1 = spokojnie podniesiona prawa ręka (wave drży)
/** u 0..1 = przebieg akcji, t = zegar R6, sek = jej długość. dp: x bok, y skok nad podłoże, z przód. */
export const aktion = (name: Aktion9, u: number, t: number, k = 0, o: AktOpt = {}): AktErg => {
  const sek = o.sek ?? 1.6, e: AktErg = { pose: {}, dp: [0, 0, 0], dr: 0, scale: [1, 1, 1], roll: 0, kopf: [0, 0], staub: 0, rutscht: false }, q = rnd(k + 1, 81) - 0.5, F = (...x: K[]) => kf(u, ...x);
  const schritt = (a: number, b: number, D: number) => { const v = klemm((u - a) / (b - a)), z = schritte(glatt(v), Math.abs(D), t, o.s); if (v > 0 && v < 1) Object.assign(e.pose, z.pose); return Math.sign(D) * z.d; };
  const hopp = (von: number, h: number) => { const j = sprung(klemm((u - von) / Math.max(0.01, 1 - von)), { h, sek: sek * (1 - von) }); e.dp[1] += j.y; e.scale = skala(j); e.staub = Math.max(e.staub, j.staub); return j; };
  switch (name) {
    case "rufen": { // wdech i zamach → krzyk całym ciałem → odrzut o krok
      e.pose.lean = F([0, 0], [0.17, -0.24], [0.32, 0.4], [0.62, 0.32], [0.72, -0.16], [0.86, 0.05], [1, 0]); e.pose.armsUp = F([0, 0], [0.17, -0.25], [0.32, 0.72], [0.62, 0.66], [0.8, 0.1], [1, 0.05]);
      const y = F([0, 1], [0.17, 1.07], [0.32, 0.95], [0.6, 1], [1, 1]); e.scale = [1 / Math.sqrt(y), y, 1 / Math.sqrt(y)]; e.kopf = [F([0, 0], [0.17, -0.3], [0.32, 0.12], [0.62, 0.1], [0.75, -0.1], [1, 0]), q * F([0.7, 0], [1, 0.6])]; e.dp[2] = schritt(0.62, 0.86, -(o.weg ?? 0.34)); break; }
    case "wegfliegen": { // opiera się → podmuch rzuca nim do tyłu → ląduje na plecach, podnosi głowę
      const T = klemm(0.3 * sek, 0.35, 0.6) / sek, a = 0.24, b = a + T, p = (u - a) / T, D = -(o.weg ?? 1.5); e.dp[1] = 0.42 * bogen(p); e.dp[2] = D * (0.78 * klemm(p) + 0.22 * (1 - (1 - klemm((u - b) / 0.2)) ** 2)); e.rutscht = u >= b;
      e.pose.lean = u < a ? F([0, 0], [0.14, 0.42], [a, 0.05]) : F([a, 0.05], [b, -1.5], [b + 0.07, -1.28], [b + 0.14, -1.5], [Math.max(b + 0.2, 0.84), -1.5], [Math.max(b + 0.3, 1), -1.05]); e.pose.armsUp = F([0, 0], [0.14, 0.3], [a + T * 0.5, 1], [b, 0.95], [1.1, 0.45]); e.roll = q * F([a, 0], [b, 0.35], [1.1, 0.25]); e.kopf = [F([b, 0], [1.05, 0.45]), 0]; e.staub = klemm((u - b) * sek / 0.5); break; }
    case "ziehen": { // chwyt → trzy szarpnięcia z krokiem w tył → poślizg → ostatni zryw
      const D = -(o.weg ?? 0.75), z = [0.16, 0.32, 0.48]; e.pose.armsUp = F([0, 0.1], [0.12, 0.52], [1, 0.5]); let l = F([0, 0.05], [0.12, 0.12]), d = 0; z.forEach((a) => { l += kf(u, [a, 0], [a + 0.05, -0.62], [a + 0.12, -0.5], [a + 0.16, a === 0.48 ? -0.5 : -0.1]) * (u < a + 0.16 || a === 0.48 ? 1 : kf(u, [a + 0.16, 1], [a + 0.21, 0])); });
      l += F([0.64, 0], [0.72, -0.42], [0.86, 0.1], [0.92, -0.3], [1, -0.22]); z.forEach((a) => { d += schritt(a + 0.02, a + 0.13, D / 3); }); e.pose.lean = klemm(l, -1.05, 0.3); e.dp[2] = d + F([0.64, 0], [0.74, 0.32]); e.rutscht = u > 0.64 && u < 0.76; e.roll = F([0.64, 0], [0.74, 0.12 * Math.sign(q || 1)], [0.86, 0]); e.kopf = [F([0, 0], [0.2, -0.25], [0.7, 0.3], [1, -0.2]), 0]; e.staub = klemm((u - 0.66) * sek / 0.5); break; }
    case "schleichen": { // spojrzenia na boki → krok, stop, krok, stop, krok → nachyla się i zagląda
      const D = o.weg ?? 0.9, z = [0.14, 0.34, 0.54]; z.forEach((a) => { e.dp[2] += schritt(a, a + 0.15, D / 3); }); e.pose.lean = F([0, 0], [0.12, 0.24], [0.7, 0.2], [0.86, 0.55], [1, 0.5]); e.pose.armsUp = F([0, 0], [0.12, 0.3], [0.7, 0.26], [0.86, 0.1], [1, 0.12]); const y = z.reduce((s, a) => s + 0.05 * Math.sin(PI * klemm((u - a) / 0.15)), 1); e.scale = [1, y, 1]; e.kopf = [F([0.7, 0], [0.86, -0.3]), F([0, 0], [0.07, 0.7], [0.14, -0.6], [0.3, 0], [0.5, 0.45], [0.7, 0], [0.88, -0.35], [1, -0.3])]; break; }
    case "rutschen": { // chwieje się → zjeżdża w dół nosa z wymachem rąk → łapie się wąsa i zostaje w pochyleniu
      e.dp[2] = (o.weg ?? 1) * F([0.2, 0], [0.72, 1.04], [0.8, 1], [1, 1]); e.rutscht = u > 0.2 && u < 0.81; e.pose.lean = F([0, 0], [0.1, 0.26], [0.22, -0.2], [0.45, -0.62], [0.7, -0.5], [0.8, 0.42], [0.9, 0.24], [1, 0.3]); e.pose.armsUp = F([0, 0], [0.1, 0.3], [0.3, 1], [0.66, 0.85], [0.78, 0.56], [1, 0.52]); e.roll = F([0, 0], [0.1, 0.12], [0.22, -0.14], [0.45, 0.16], [0.7, -0.08], [1, 0]); e.scale = skala({ squash: F([0.7, 0], [0.8, 0.8], [0.9, 0], [1, 0.1]) }); e.kopf = [F([0.7, 0], [0.86, 0.5], [1, 0.4]), 0]; e.staub = klemm((u - 0.74) * sek / 0.5); break; }
    case "lachen": { // wstrzymuje śmiech → zgina się i bije dłonią w kolano → przewraca się na plecy
      const b = 0.77, schlag = [0.24, 0.37, 0.5].reduce((s, a) => s + kf(u, [a, 0], [a + 0.06, 1], [a + 0.12, 0]), 0), s = F([0.6, 0], [b, 1]); e.pose.lean = F([0, 0], [0.12, -0.2], [0.24, 0.72], [0.4, 0.55], [0.55, 0.78], [0.6, 0.62], [b, -1.5], [b + 0.05, -1.3], [b + 0.1, -1.5], [0.93, -1.38], [1, -1.5]); e.pose.point = F([0.12, 0], [0.24, 0.55], [0.58, 0.55], [0.7, 0]) + 0.6 * schlag; e.pose.armsUp = 0.5 * s; e.pose.lean += 0.08 * schlag; e.kopf = [F([0, 0], [0.12, -0.35], [0.24, 0.2], [0.6, 0.1], [b, -0.3], [1, 0.1]), q * s]; e.roll = 0.14 * Math.sign(q || 1) * F([b, 0], [0.86, 1], [1, -0.6]); e.staub = klemm((u - b) * sek / 0.5); break; }
    case "umdrehen": { // najpierw głowa → potem ciało z przestrzałem → zastyga odchylony
      const v = o.winkel ?? PI * 0.8, a = 0.12 + 0.12 * (q + 0.5), koerper = F([a + 0.16, 0], [a + 0.42, 1.07], [a + 0.52, 1]); e.dr = v * koerper; e.kopf = [F([a + 0.4, 0], [a + 0.56, -0.12]), klemm(v * F([a, 0], [a + 0.16, 1]) - e.dr, -0.95, 0.95)]; const w = klemm((u - a - 0.16) / 0.3); if (w > 0 && w < 1) { e.pose.walk = 0.42 * Math.sin(PI * w); e.pose.walkSpeed = w / Math.max(1e-4, t); } e.pose.lean = F([a + 0.4, 0], [a + 0.54, -0.17], [1, -0.1]); e.pose.armsUp = F([0, 0], [a + 0.2, -0.06], [a + 0.54, 0.2], [1, 0.12]); break; }
    case "hand": { // zerka w bok → ręka do połowy, cofa → podnosi do góry i wspina się na palce
      const h = F([0.12, 0], [0.3, 0.42], [0.42, 0.2], [0.52, 0.24], [0.7, 1.04], [0.78, 0.98], [1, 1]); e.pose.point = hand(h); e.pose.lean = F([0, 0.1], [0.5, 0.12], [0.72, -0.07], [1, -0.04]); e.kopf = [F([0, 0.3], [0.5, 0.25], [0.72, -0.12], [1, -0.08]), F([0, 0], [0.12, 0.65], [0.3, -0.55], [0.5, 0], [1, 0])]; e.scale = [1, 1 + 0.045 * F([0.55, 0], [0.72, 1]), 1]; break; }
    case "fangen": { // patrzy w górę i mierzy → wyskok, chwyta → ląduje, przyciąga do siebie i kłania się nad zdobyczą
      e.kopf = [F([0, 0], [0.12, -0.55], [0.55, -0.5], [0.72, 0.4], [1, 0.3]), q * F([0, 0], [0.12, 0.6], [0.24, -0.6], [0.34, 0])]; hopp(0.3, 0.42); e.pose.armsUp = F([0, 0], [0.16, 0.5], [0.3, 0.42], [0.35, 0.3], [0.49, 1], [0.6, 0.98], [0.78, 0.48], [1, 0.44]); e.pose.lean = F([0, 0], [0.16, -0.14], [0.6, -0.1], [0.78, 0.24], [0.9, 0.1], [1, 0.12]); break; }
    case "putzen": { // szczotka do ust → trzy serie szorowania → odchyla się i wypluwa pianę
      const serie = [0.16, 0.34, 0.52].reduce((s, a) => { const v = klemm((u - a) / 0.14); return s + Math.sin(PI * v) * Math.sin(2 * PI * 2.5 * v); }, 0); e.pose.phone = F([0, 0.1], [0.12, 1], [0.7, 1], [0.8, 0.25], [1, 0.3]) - 0.14 * Math.abs(serie); e.roll = 0.07 * serie; e.kopf = [F([0.68, 0], [0.76, -0.4], [0.84, 0.5], [1, 0]), 0.25 * serie]; e.pose.lean = F([0, 0], [0.12, 0.08], [0.68, 0.05], [0.76, -0.3], [0.84, 0.72], [0.92, 0.6], [1, 0]); break; }
    case "giessen": { // unosi konewkę → podlewa, przechodząc w bok → konewka pusta, potrząsa i zagląda do środka
      const D = o.weg ?? 0.6, sch = [0.74, 0.8].reduce((s, a) => s + kf(u, [a, 0], [a + 0.03, 1], [a + 0.06, 0]), 0); e.dp[0] = schritt(0.34, 0.6, D); e.pose.point = F([0, 0.2], [0.14, 0.95], [0.3, 0.72], [0.64, 0.7], [0.72, 1.05], [0.88, 1.35], [1, 1.3]) + 0.25 * sch; e.pose.lean = F([0, 0], [0.16, 0.05], [0.28, 0.24], [0.64, 0.24], [0.74, 0], [0.9, -0.12], [1, -0.1]); e.roll = F([0.1, 0], [0.28, 0.09], [0.64, 0.09], [0.74, 0]); e.kopf = [F([0, 0], [0.28, 0.35], [0.64, 0.35], [0.88, -0.45], [1, -0.4]), 0]; break; }
    case "erschrecken": { // nieruchomieje → podskok z rękami → krok w tył i kuli się
      const j = hopp(0.12, 0.2); e.pose.armsUp = F([0.12, 0], [0.34, 0.95], [0.6, 0.8], [0.85, 0.36], [1, 0.4]); e.pose.lean = F([0, 0], [0.12, 0.08], [0.3, -0.34], [0.6, -0.26], [0.84, 0.2], [1, 0.16]); if (0.12 * sek + 0.16 + j.flug < 0.64 * sek) e.dp[2] = schritt(0.66, 0.86, -(o.weg ?? 0.36)); e.kopf = [F([0.12, 0], [0.26, -0.3], [0.8, 0.2], [1, 0.12]), 0]; e.scale[1] *= 1 - 0.07 * F([0.7, 0], [0.88, 1]); break; }
    case "jubeln": { // zamach → wyskok z pięścią → drugi mniejszy → staje z rękami w V i odchyla głowę
      const a = sprung(klemm(u / 0.52), { h: 0.55, sek: sek * 0.52 }), b = sprung(klemm((u - 0.52) / 0.48), { h: 0.28, sek: sek * 0.48 }), j = u < 0.52 ? a : b; e.dp[1] = j.y; e.scale = skala(j); e.staub = j.staub; e.pose.armsUp = F([0, 0], [0.06, -0.2], [0.24, 1], [0.5, 0.55], [0.58, 0.4], [0.7, 1], [1, 0.92]); e.pose.lean = F([0, 0], [0.1, 0.18], [0.26, -0.1], [0.52, 0.1], [0.7, -0.14], [1, -0.18]); e.dr = q * F([0.1, 0], [0.4, 0.9], [0.6, 0.9], [0.9, -0.3], [1, -0.2]); e.kopf = [F([0, 0], [0.3, -0.3], [0.55, 0], [0.8, -0.35], [1, -0.3]), 0]; break; }
    case "festhalten": { // przykuca i łapie futro → ciało odciąga w górę → uderzenie lądowania → prostuje się i rozgląda
      e.pose.lean = F([0, 0], [0.16, 0.62], [0.36, 0.5], [0.5, 0.16], [0.68, 0.3], [0.76, 0.8], [0.88, 0.5], [1, 0.12]); e.pose.armsUp = F([0, 0], [0.16, 0.34], [0.5, 0.72], [0.76, 0.3], [1, 0.1]); e.scale = skala({ squash: F([0, 0], [0.16, 0.85], [0.36, 0.7], [0.5, 0], [0.7, 0], [0.76, 1], [0.88, 0.25], [1, 0]), streck: F([0.36, 0], [0.5, 0.9], [0.68, 0.3], [0.74, 0]) }); e.roll = q * F([0.36, 0], [0.5, 0.5], [0.66, -0.4], [0.78, 0]); e.kopf = [F([0, 0], [0.16, 0.35], [0.5, -0.4], [0.76, 0.4], [1, -0.05]), F([0.86, 0], [0.94, 0.6], [1, -0.3]) * Math.sign(q || 1)]; break; }
  }
  return e; };

// ───────── zsuwanie się ku krawędzi (domy i ludzie na grzbiecie) ─────────
export type RutschOpt = { p?: V3; weg?: number; dir?: [number, number] };
/** u, i = numer domu/osoby: trzyma się → puszcza, zjazd → łapie futro (szarpnięcie) → drugi, dłuższy zjazd → znów trzyma. p leży zawsze na surf; dir = ku krawędzi (domyślnie +z).
 *  kipp = przechył w stronę zjazdu, griff 0..1 = trzyma się futra, d = droga w m */
export const rutsch = (u: number, i: number, o: RutschOpt = {}) => {
  const a = 0.06 + rnd(i + 1, 111) * 0.22, w = (o.weg ?? 1.6) * (0.55 + rnd(i + 1, 112) * 0.75), b = a + 0.2, c = b + 0.1 + rnd(i + 1, 113) * 0.12, e = Math.min(0.97, c + 0.26), d0 = w * kf(u, [a, 0], [b, 0.4], [c, 0.4], [e, 1]), n = Math.hypot(...(o.dir ?? [0, 1])) || 1, dir = (o.dir ?? [0, 1]).map((x) => x / n), P = o.p ?? [0, surf(0, 0), 0];
  let d = 0, y = surf(P[0], P[2]); while (d < d0) { const s = Math.min(0.1, d0 - d), q = surf(P[0] + dir[0] * (d + s), P[2] + dir[1] * (d + s)); if (q < -40 || Math.abs(q - y) > 0.2) break; d += s; y = q; } // kark i skraj futra zatrzymują zjazd
  const griff = Math.max(kf(u, [b - 0.07, 0], [b, 1], [c, 0.8], [c + 0.1, 0]), kf(u, [e - 0.07, 0], [e, 1]), kf(u, [0, 0.7], [a, 0.5], [a + 0.1, 0])), kipp = kf(u, [0, 0], [a, 0.03], [a + 0.09, -0.1], [b + 0.02, 0.13], [c, 0.04], [c + 0.1, -0.12], [e + 0.02, 0.15], [e + 0.1, 0.06]);
  return { p: [P[0] + dir[0] * d, y, P[2] + dir[1] * d] as V3, d, kipp, griff, dir: dir as [number, number], gleitet: (u > a && u < b) || (u > c && u < e), pose: { lean: 0.55 * griff - 0.35 * (1 - griff) * glatt((u - a) / 0.1), armsUp: 0.34 * griff + 0.8 * (1 - griff) * glatt((u - a) / 0.1) } as R6Pose }; };

// ───────── złożenie postaci: jedno źródło pozycji dla renderera i tools/stopy.ts ─────────
export type AktSpec = Aktion9 | ({ name: Aktion9; ab?: number; bis?: number } & Omit<AktOpt, "sek">);
export type Akteur9 = { p: V3; r: number; pose?: R6Pose; mv?: [number, number]; s?: number; dt?: number; luft?: number; sprung?: Sprung9; aktion?: AktSpec; geh?: { nach: [number, number]; tempo?: number; ab?: number; r?: number }; rutsch?: true | Omit<RutschOpt, "p">; rufe?: number[]; boden?: Boden; still?: boolean };
const SUM = ["lean", "armsUp", "point", "wave", "phone", "headScratch", "facepalm", "cross", "walk"];
/** składa pozy: kąty i gesty się dodają, reszta nadpisuje */
export const mischPose = (...ps: (R6Pose | undefined)[]): R6Pose => { const o: any = {}; ps.forEach((p) => { if (p) for (const [k, v] of Object.entries(p)) if (v !== undefined) o[k] = typeof v === "number" && SUM.includes(k) ? (o[k] ?? 0) + v : v; }); for (const k of ["armsUp", "wave", "phone", "headScratch", "facepalm", "cross"]) if (o[k] !== undefined) o[k] = klemm(o[k], -0.3, 1.1); return o; };
/** gest wchodzi w ujęcie z zamachem i przestrzałem ok. 14 % (skill stadt-ruch) */
export const einsatz = (s: number) => kf(s, [0, 0.55], [0.07, 0.42], [0.2, 1.14], [0.31, 0.95], [0.42, 1]);
const drehe = (a: number, b: number, k: number) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;
/** u = postęp ujęcia, sek = jego długość, t = czas filmu, k = numer postaci. Renderer: <group position={q.p} rotation={[0, q.rotY, q.roll]} scale={q.scale}><R6 pose={q.pose} t={q.uhr} …/></group> */
export const aktor9 = (a: Akteur9, u: number, sek: number, t: number, k: number) => {
  const uhr = t + (a.dt ?? k * 0.31), s = a.s ?? 1, f = bodenVon(a.p, a.boden), L = a.still ? 0 : a.sprung || a.luft || a.aktion || a.geh || a.mv || a.rufe || a.rutsch ? 0.3 : 1, l = leben(uhr, k); let [x, , z] = a.p, r = a.r, gehen: R6Pose | undefined;
  const nach: [number, number] | null = a.geh ? a.geh.nach : a.mv && Math.hypot(...a.mv) > 0.01 ? [x + a.mv[0], z + a.mv[1]] : null;
  if (nach) { const ab = (a.geh?.ab ?? 0) * sek, D = Math.hypot(nach[0] - x, nach[1] - z), rest = Math.max(0.3, sek - ab), T = u * sek - ab, w = laufen(T, a.p, [nach[0], 0, nach[1]], a.geh?.tempo ?? (a.geh ? Math.max(1.5, D / Math.max(0.1, rest - 0.2)) : D / (rest - 0.18)), { uhr, s, boden: () => 0 });
    x = w.p[0]; z = w.p[2]; gehen = w.pose; if (a.geh) r = drehe(r, w.rotY, glatt(T / 0.16)); if (a.geh?.r !== undefined) r = drehe(r, a.geh.r, glatt((T - w.dauer) / 0.25)); }
  const ru = a.rutsch ? rutsch(u, k, { ...(a.rutsch === true ? {} : a.rutsch), p: [x, 0, z] }) : null; if (ru) { x = ru.p[0]; z = ru.p[2]; }
  const A = typeof a.aktion === "string" ? { name: a.aktion } : a.aktion, ab = A?.ab ?? 0, bis = A?.bis ?? 1, ua = klemm((u - ab) / Math.max(0.01, bis - ab)), e = A ? aktion(A.name, ua, uhr, k, { ...A, sek: sek * (bis - ab), s }) : null, j = a.sprung || a.luft ? sprung(u, { h: a.luft, ...a.sprung, sek }) : null, pk = a.rufe ? patrickKlein(u * sek, a.rufe) : null;
  const w0 = e || ru ? 1 - glatt((ru ? u : ua) / 0.17) : 1, basis: R6Pose = { ...a.pose }; for (const n of ["lean", "armsUp", "point", "wave", "phone", "headScratch", "facepalm", "cross", "dance"] as const) if (basis[n] !== undefined) basis[n] = basis[n]! * w0 * (n === "lean" || n === "dance" || a.still ? 1 : einsatz(u * sek - (k % 3) * 0.05)); // akcja przejmuje ręce i tułów
  const pose = mischPose(basis, L === 1 && !(["armsUp", "point", "wave", "phone", "headScratch", "facepalm", "cross", "six7", "dance"] as const).some((n) => a.pose?.[n]) /* gest z tła nie dodaje się do gestu ze scenariusza (policjant wskazywał z ręką na czapce) */ ? l.pose : { lean: (l.pose.lean ?? 0) * L }, gehen, e?.pose, ru?.pose, pk?.pose, j ? { armsUp: j.arms * (a.pose?.armsUp ? 0 : 1) } : undefined), rotY = r + l.dr * L + (e?.dr ?? 0), roll = l.roll * L + (e?.roll ?? 0);
  if (e) { const c = Math.cos(r), n = Math.sin(r); x += (e.dp[0] * c + e.dp[2] * n) * s; z += (-e.dp[0] * n + e.dp[2] * c) * s; }
  const sj = j ? skala(j) : [1, 1, 1], sc = [0, 1, 2].map((i) => s * sj[i] * (e?.scale[i] ?? 1) * (pk?.scale[i] ?? 1) * (i === 1 ? mix(1, l.atem, L) : 1)) as V3, auf0 = f ? f(x, z) : a.p[1], auf = auf0 > -60 ? auf0 : a.p[1], hoch = ((e?.dp[1] ?? 0) + (j?.y ?? 0)) * s;
  return { p: [x, auf + hoch - tiefpunkt(pose, uhr, roll) * sc[1], z] as V3, fuss: [x, auf + hoch, z] as V3, rotY, roll, scale: sc, pose, uhr, kopf: [l.kopf[0] * L + (e?.kopf[0] ?? 0) + (pk?.kopf[0] ?? 0), l.kopf[1] * L + (e?.kopf[1] ?? 0)] as [number, number], hoch, auf, staub: Math.max(e?.staub ?? 0, j?.staub ?? 0), rutscht: !!e?.rutscht || !!ru?.gleitet }; };

// ───────── tłum ─────────
/** dodatkowe pola (Crowd musi je czytać): kipp = pochylenie wokół stóp, kopf = obrót głowy, zeit = własny zegar (zamarcie), auf = wysokość podparcia nad futrem (piramida) */
export type Guy9 = Guy & { kipp?: number; kopf?: number; zeit?: number; auf?: number; rutscht?: boolean };
export type Masse9 = "welle" | "teilen" | "pyramide" | "einsturz" | "umfallen" | "frieren" | "rutschen" | "anmarsch" | "flucht";
export type MasseOpt = { sek?: number; c?: [number, number]; r?: number; breit?: number; ab?: number; k?: number; weg?: number; dir?: [number, number]; /** umfallen: rozrzut w czasie między rzędami */ welle?: number };
const STUFE = 0.8;
const liegt = (kipp: number, s = 1) => -tiefpunkt({ lean: kipp }, 0) * s;
const bodenG = (p: V3) => bodenVon(p) ?? (() => p[1]);
/** miejsca piramidy: rząd dolny „breit”, każdy wyżej o jeden mniej */
const plaetze = (n: number, breit: number, c: [number, number]) => { const o: { x: number; L: number }[] = []; for (let L = 0; L < breit; L++) for (let i = 0; i < breit - L; i++) if (o.length < n) o.push({ x: c[0] + (i - (breit - L - 1) / 2) * 0.62, L }); return o; };
/** kto na którym miejscu: najbliżsi środka budują, reszta kibicuje */
const bauer = (guys: Guy[], breit: number, c: [number, number]) => { const P = plaetze(guys.length, breit, c), ord = guys.map((g, i) => ({ i, d: Math.hypot(g.p[0] - c[0], g.p[2] - c[1]) })).sort((a, b) => a.d - b.d || a.i - b.i), m = new Map<number, { x: number; L: number }>(); P.forEach((p, j) => m.set(ord[j].i, p)); return m; };
/** przekształca tłum; każda osoba ma własne opóźnienie. c = środek [x, z], r = kierunek (welle: dokąd patrzą; umfallen: skąd wieje; piramida: dokąd stoją przodem) */
export const masse = (guys: Guy[], u: number, t: number, art: Masse9, o: MasseOpt = {}): Guy9[] => {
  const n = guys.length; if (!n) return []; const sek = o.sek ?? 1.6, c: [number, number] = o.c ?? [guys.reduce((s, g) => s + g.p[0], 0) / n, guys.reduce((s, g) => s + g.p[2], 0) / n], R = o.r ?? 0, breit = o.breit ?? klemm(Math.floor((Math.sqrt(8 * n + 1) - 1) / 2), 1, 4), Z = (i: number, k: number) => rnd(i + 1, k + (o.k ?? 0));
  const xs = guys.map((g) => g.p[0]), x0 = Math.min(...xs), xb = Math.max(0.01, Math.max(...xs) - x0), bau = art === "pyramide" || art === "einsturz" ? bauer(guys, breit, c) : null, entlang = guys.map((q) => q.p[0] * Math.sin(R) + q.p[2] * Math.cos(R)), nah = Math.max(...entlang), tief = Math.max(0.01, nah - Math.min(...entlang));
  return guys.map((g, i): Guy9 => { const f = bodenG(g.p), s = g.s ?? 1;
    if (art === "frieren") { const ab = (o.ab ?? 0.25) + Z(i, 91) * 0.08; return { ...g, zeit: t - Math.max(0, u - ab) * sek }; }
    if (art === "rutschen") { const q = rutsch(u, i + (o.k ?? 0), { p: g.p, weg: o.weg, dir: o.dir }), kipp = q.pose.lean!; return { ...g, p: [q.p[0], q.p[1] + liegt(kipp, s), q.p[2]], r: drehe(g.r, Math.atan2(-q.dir[0], -q.dir[1]), glatt(u / 0.12)), kipp, rutscht: q.gleitet, m: q.griff > 0.5 ? "stare" : "cheer" }; }
    if (art === "anmarsch") { const D = o.weg ?? 3.5, d = o.dir ?? [Math.sign(g.p[0] - c[0]) || 1, 0], ab = (o.ab ?? 0) + Z(i, 141) * 0.14, T = Math.min(0.9 - ab, D / 3.4 / sek), v = klemm((u - ab) / T), q = 1 - (1 - v) ** 1.6, x = g.p[0] + d[0] * D * (1 - q), z = g.p[2] + d[1] * D * (1 - q); return { ...g, p: [x, f(x, z), z], r: drehe(Math.atan2(-d[0], -d[1]), g.r, glatt((u - ab - T * 0.85) / 0.12)), m: v < 1 ? "run" : "stare" }; } // wbiegają z boków i stają w szyku
    if (art === "flucht") { const D = o.weg ?? 5, w = Math.atan2(g.p[0] - c[0], g.p[2] - c[1]), zu = o.dir ? drehe(w, Math.atan2(o.dir[0], o.dir[1]), 0.7) : w, ab = (o.ab ?? 0.12) + Z(i, 142) * 0.16, v = Math.max(0, u - ab) * sek, s0 = Math.min(D, v < 0.25 ? (v * v) / 0.5 * 3.6 : (v - 0.125) * 3.6), x = g.p[0] + Math.sin(zu) * s0, z = g.p[2] + Math.cos(zu) * s0; return { ...g, p: [x, f(x, z), z], r: drehe(g.r, zu, glatt((u - ab + 0.05) / 0.1)), m: v > 0 && s0 < D ? "run" : "stare" }; } // odwracają się i uciekają
    if (art === "welle") { const ab = (o.ab ?? 0.12) + ((g.p[0] - x0) / xb) * 0.45 + Z(i, 92) * 0.05, w = kf(u, [ab + 0.07, 0], [ab + 0.24, 1.05], [ab + 0.32, 1]), r = drehe(g.r, R, w), kipp = kf(u, [ab + 0.12, 0], [ab + 0.24, -0.1], [ab + 0.36, 0.05]); return { ...g, p: [g.p[0], g.p[1] + liegt(kipp, s), g.p[2]], r, kopf: klemm(Math.atan2(Math.sin(R - r), Math.cos(R - r)), -0.95, 0.95) * glatt((u - ab) / 0.09), kipp, m: w > 0.6 ? "stare" : g.m }; }
    if (art === "teilen") { const dx = g.p[0] - c[0], sd = Math.sign(dx || Z(i, 93) - 0.5) || 1, B = 1.5, ziel = sd * (B + Math.abs(dx) * (1 - B / Math.max(B + 1, xb))), weg = ziel - dx, D = Math.abs(weg), ab = (o.ab ?? 0.1) + klemm(Math.abs(g.p[2] - c[1]) / 12) * 0.3 + Z(i, 94) * 0.06, T = Math.min(0.5, D / 2.9 / sek + 0.04), v = klemm((u - ab) / T), x = g.p[0] + weg * glatt(v), z = g.p[2], quer = Math.atan2(weg, 0); return { ...g, p: [x, f(x, z), z], r: v <= 0 ? g.r : v < 1 ? drehe(g.r, quer, glatt(v * 3)) : drehe(quer, Math.atan2(c[0] - x, 0.9), glatt((u - ab - T) / 0.12)), m: v > 0 && v < 1 && D > 0.25 ? "run" : v >= 1 ? "stare" : g.m }; }
    const lege = (a: number): number => kf(u, [a, -1.5], [a + 0.05, -1.25], [a + 0.1, -1.5], [Math.max(a + 0.16, 0.86), -1.5], [Math.max(a + 0.3, 1.02), -1]);
    if (art === "umfallen") { const ab = (o.ab ?? 0.15) + ((nah - entlang[i]) / tief) * (o.welle ?? 0.3) + Z(i, 95) * 0.04, T = 0.36 / sek, v = (u - ab) / T, weg = 0.55 * (1 - (1 - klemm(v / 1.4)) ** 2), x = g.p[0] - Math.sin(R) * weg, z = g.p[2] - Math.cos(R) * weg, kipp = v < 0 ? kf(u, [ab - 0.12, 0], [ab - 0.04, 0.28], [ab, 0]) : v < 1 ? -1.5 * klemm(v) ** 1.5 : lege(ab + T); return { ...g, p: [x, f(x, z) + 0.16 * s * bogen(v) + liegt(kipp, s), z], r: drehe(g.r, R, glatt((u - ab + 0.14) / 0.1)), kipp, rutscht: v > 0, m: v > 0 ? "cheer" : "stare" }; }
    const pl = bau!.get(i), grund = surf(c[0], c[1]);
    if (!pl) return { ...g, r: drehe(g.r, Math.atan2(c[0] - g.p[0], c[1] - g.p[2]), art === "einsturz" ? 1 : glatt(u / 0.2)), m: art === "einsturz" && u > 0.3 ? "stare" : "cheer" };
    const top = breit - 1, oben = grund + pl.L * STUFE, sx = pl.x, sz = c[1];
    if (art === "pyramide") { // dół dobiega i staje → każde piętro wybija się sprzed piramidy i ląduje na barkach niższego → szczyt wiwatuje
      const vx = Math.sin(R), vz = Math.cos(R), wx = pl.L ? sx + vx * 0.9 : sx, wz = pl.L ? sz + vz * 0.9 : sz, D = Math.hypot(wx - g.p[0], wz - g.p[2]), ab0 = pl.L * 0.03, an = ab0 + klemm(D / 2.9 / sek, 0.12, 0.2), TL = (L: number) => (0.36 + 0.06 * L) / sek, l1 = 0.24 + TL(1), an1 = Math.max(l1, 0.92), land = top > 1 ? mix(l1, an1, (pl.L - 1) / (top - 1)) : l1, T = TL(pl.L), v = pl.L ? (u - land + T) / T : 0, lr = D > 0.05 ? Math.atan2(wx - g.p[0], wz - g.p[2]) : R, dr = Math.min(Math.max(0.05, 0.25 / sek), T * 0.8), blick = (k: number) => drehe(drehe(g.r, lr, glatt((u - ab0) / Math.min(k, an - ab0))), pl.L ? R + PI : R, glatt((u - an) / k));
      if (v <= 0) { const w = glatt((u - ab0) / (an - ab0)), x = mix(g.p[0], wx, w), z = mix(g.p[2], wz, w), lauft = u > ab0 && u < an; return { ...g, p: [x, f(x, z), z], r: blick(dr), m: lauft && D > 0.3 ? "run" : "stare" }; }
      const q = klemm(v), y0 = f(wx, wz); return { ...g, p: [mix(wx, sx, q), v < 1 ? mix(y0, oben, q) + 0.4 * bogen(q) : oben, mix(wz, sz, q)], auf: v < 1 ? 0 : pl.L * STUFE, r: u < land ? blick(dr) : drehe(blick(dr), R, glatt((u - land) / dr)), m: v < 1 || pl.L === top ? "cheer" : "stare" }; }
    // einsturz: chwianie rośnie → szczyt leci pierwszy → leżą, podnoszą głowy
    const ab = (o.ab ?? 0.24) + (top - pl.L) * 0.06 + Z(i, 96) * 0.04, a = Z(i, 97) * PI * 2, D = 0.7 + pl.L * 0.55 + Z(i, 98) * 0.5, tx = sx + Math.sin(a) * D, tz = sz + Math.cos(a) * D, fz = surf(tx, tz), yG = pl.L ? oben : f(sx, sz), T = klemm(Math.sqrt((2 * Math.max(0.05, yG - fz + 0.16)) / G), 0.35, 0.6) / sek, v = (u - ab) / T, wank = Math.sin(u * sek * 9 + pl.L * 0.5) * 0.12 * klemm(u / ab) * (1 - glatt((u - ab + 0.05) / 0.05));
    if (v <= 0) return { ...g, p: [sx, yG + liegt(wank, s), sz], auf: pl.L * STUFE, r: R, kipp: wank, m: pl.L === top ? "cheer" : "stare" };
    const q = klemm(v), kipp = v < 1 ? -1.5 * q : lege(ab + T); return { ...g, p: [mix(sx, tx, q), (v < 1 ? mix(yG, fz, q) + ((G * (T * sek) ** 2) / 8) * bogen(q) * 0.55 : fz) + liegt(kipp, s), mix(sz, tz, q)], r: drehe(R, a + PI, glatt(q)), kipp, m: "cheer" };
  }); };
export type Menge9 = { guys: Guy[]; luft?: number; sprung?: Sprung9; masse?: Masse9 | ({ art: Masse9 } & Omit<MasseOpt, "sek">) };
/** tłum ujęcia: masse i/lub skok z innym opóźnieniem i wysokością na osobę */
export const menge9 = (c: Menge9, u: number, sek: number, t: number): Guy9[] => { const M = typeof c.masse === "string" ? { art: c.masse } : c.masse; let g: Guy9[] = M ? masse(c.guys, u, t, M.art, { ...M, sek }) : c.guys;
  const J = c.sprung ?? (c.luft ? { h: c.luft * 0.45 } : null); if (J) g = g.map((q, i) => ({ ...q, p: [q.p[0], q.p[1] + sprung(u, { ...J, h: (J.h ?? 0.45) * (0.6 + rnd(i, 99) * 0.7), phase: klemm((J.phase ?? 0) + rnd(i, 100) * 0.22, 0, 0.6), sek }).y * (q.s ?? 1), q.p[2]] as V3 })); return g; };

// ───────── gigant ─────────
export type Hase9 = { y: number; pitch: number; roll: number; streck: number; zorn: number; ohr: number; blick: number; wach: number; kau: number; kopf: V3; squash: number; dz: number; maul: number; pfote: number; staub: number };
const HNULL: Hase9 = { y: 0, pitch: 0, roll: 0, streck: 0, zorn: 0, ohr: 0, blick: 0, wach: 0, kau: 0, kopf: [0, 0, 0], squash: 0, dz: 0, maul: 0, pfote: 0, staub: 0 };
/** ciężki skok: 36 % zamachu, 34 % lotu, 30 % lądowania; uszy z opóźnieniem. pitch > 0 = nos w dół; streck jak props Patrick */
export const haseSprung = (u: number, o: { h?: number } = {}) => { const h = o.h ?? 26, a = 0.36, b = 0.7, F = (...k: K[]) => kf(u, ...k); return {
  y: u > a && u < b ? h * bogen((u - a) / (b - a)) : 0, pitch: F([0, 0], [0.26, -0.05], [a, -0.26], [0.5, -0.1], [b, 0.2], [0.8, -0.03], [0.9, 0.015], [1, 0]), squash: F([0, 0], [0.27, 1], [a, -0.35], [0.5, 0], [b, -0.1], [0.755, 1.1], [0.85, -0.22], [0.93, 0.1], [1, 0]), streck: F([0, 0], [0.27, -0.3], [a, 0.9], [0.52, 0.75], [b - 0.02, 0.05], [0.76, -0.28], [0.87, 0.06], [1, 0]),
  ohr: F([0.05, 0], [0.32, 0.14], [0.45, -0.6], [0.62, -0.2], [0.74, 0.45], [0.82, 0.7], [0.9, -0.2], [0.96, 0.07], [1, 0]), staub: klemm((u - b) / (1 - b)), kontakt: u <= a || u >= b }; };
/** props <group {...haseGruppe(q)}> dla zająca z miastem: przód w górę = oś na tylnych łapach, nos w dół = oś na przednich, przechył = oś na niższym boku (łapy nie wchodzą w ziemię) */
export const haseGruppe = (q: { y: number; pitch?: number; roll?: number; squash?: number; dz?: number }) => { const p = q.pitch ?? 0, ro = q.roll ?? 0, sy = 1 - 0.12 * (q.squash ?? 0), sx = 1 / Math.sqrt(sy), scale: V3 = [sx, sy, sx], P = new THREE.Vector3((ro > 0 ? -20 : 20) * sx, BODEN * sy, (p > 0 ? 50 : -28) * sx), v = P.clone().applyEuler(new THREE.Euler(p, 0, ro)); return { position: [P.x - v.x, P.y - v.y + BODEN * (1 - sy) + q.y, P.z - v.z + (q.dz ?? 0)] as V3, rotation: [p, 0, ro] as V3, scale }; };
export type HaseAktion9 = "kauen" | "gaehnen" | "niesen" | "ohrSchlag" | "bremsen" | "kopfDrehen" | "pfoteGeben" | "freudensprung" | "pfoteAbgrund";
/** akcja giganta; kopf = obrót głowy wokół NACKEN, maul 0..1, pfote 0..1 (JEDNA przednia łapa: 0 = stoi, 1 = wysoko), ohr dla obu uszu (ohrSchlag: jedno), wach < 0 = oko zamknięte.
 *  ruf (tylko pfoteAbgrund) = u, w którym gigant „słyszy” okrzyk */
export const haseAktion = (name: HaseAktion9, u: number, t: number, o: { winkel?: number; weg?: number; h?: number; ruf?: number } = {}): Hase9 => { const F = (...k: K[]) => kf(u, ...k), H = { ...HNULL, kopf: [0, 0, 0] as V3 }; void t;
  switch (name) {
    case "kauen": return { ...H, kopf: [F([0, 0], [0.14, -0.1], [0.26, 0.24], [0.34, 0.2], [0.42, -0.06], [1, 0]), F([0.42, 0], [0.62, 0.07], [0.82, -0.05], [1, 0]), F([0.26, 0], [0.34, 0.1], [0.42, 0])], maul: F([0.08, 0], [0.2, 1], [0.28, 0]), kau: F([0.34, 0], [0.42, 1.5], [0.86, 1.3], [0.95, 0]), ohr: F([0.26, 0], [0.38, 0.22], [0.5, -0.06], [0.6, 0]), wach: F([0.05, 0], [0.18, 0.5], [0.45, 0]), blick: F([0.4, 0], [0.6, 0.5], [1, 0.3]), pitch: F([0, 0], [0.26, 0.035], [0.42, -0.01], [0.5, 0]) }; // nabiera → odgryza → żuje, połyka
    case "gaehnen": return { ...H, kopf: [F([0, 0], [0.15, 0.06], [0.5, -0.26], [0.68, -0.24], [0.84, 0.08], [1, 0.02]), 0, F([0.2, 0], [0.55, 0.06], [0.85, 0])], maul: F([0.12, 0], [0.5, 1], [0.68, 0.95], [0.8, 0]), wach: F([0.1, 0], [0.4, -0.9], [0.7, -0.9], [0.86, 0.1], [1, 0]), ohr: F([0.15, 0], [0.5, -0.4], [0.7, -0.35], [0.86, 0.2], [1, 0.05]), squash: F([0.1, 0], [0.5, -0.35], [0.7, -0.3], [0.86, 0.25], [1, 0]), kau: F([0.82, 0], [0.88, 0.5], [0.97, 0]) };
    case "niesen": return { ...H, kopf: [F([0, 0], [0.18, -0.08], [0.26, -0.05], [0.46, -0.24], [0.53, 0.3], [0.66, -0.08], [0.8, 0.03], [1, 0]), F([0.6, 0], [0.7, 0.1], [0.78, -0.1], [0.86, 0.05], [0.94, 0]), 0], maul: F([0.2, 0], [0.46, 0.6], [0.53, 1], [0.62, 0]), wach: F([0.1, 0], [0.46, -0.9], [0.58, -0.9], [0.68, 0.8], [1, 0]), ohr: F([0.15, 0], [0.48, -0.4], [0.58, 0.8], [0.7, -0.25], [0.82, 0.1], [0.92, 0]), squash: F([0.2, 0], [0.46, -0.3], [0.53, 0.7], [0.66, -0.15], [0.8, 0]), pitch: F([0.2, 0], [0.46, -0.05], [0.53, 0.07], [0.68, 0]) };
    case "ohrSchlag": return { ...H, ohr: F([0, 0], [0.2, -0.3], [0.3, 1.25], [0.42, 1.1], [0.6, -0.18], [0.72, 0.08], [0.82, 0]), kopf: [0, F([0.1, 0], [0.24, -0.05], [0.34, 0.08], [0.6, 0]), F([0, 0], [0.2, -0.05], [0.32, 0.1], [0.55, 0])], blick: F([0.1, 0], [0.24, 0.6], [0.7, 0.5], [0.9, 0]), wach: F([0.16, 0], [0.26, -0.5], [0.4, 0]), zorn: F([0.05, 0], [0.2, 0.6], [0.6, 0]) };
    case "bremsen": { const D = o.weg ?? 26, v = klemm(u / 0.62); return { ...H, dz: -D * (1 - v) ** 2, pitch: F([0, -0.02], [0.12, -0.15], [0.52, -0.13], [0.68, 0.13], [0.82, -0.03], [0.92, 0.01], [1, 0]), squash: F([0, 0], [0.12, 0.7], [0.55, 0.6], [0.68, -0.2], [0.82, 0.3], [1, 0]), streck: F([0, 0.3], [0.12, -0.35], [0.6, -0.3], [0.82, 0], [1, 0]), kopf: [F([0, 0], [0.12, -0.12], [0.55, -0.1], [0.68, 0.2], [0.84, -0.04], [1, 0.1]), 0, 0], ohr: F([0, -0.3], [0.2, 0.55], [0.55, 0.4], [0.72, 0.95], [0.86, -0.2], [1, 0]), wach: F([0, 0], [0.14, 1], [1, 1]), blick: F([0.8, 0], [0.92, 0.4]), staub: v }; } // dz kończy się na 0 = krawędź
    case "kopfDrehen": { const w = o.winkel ?? 0.55; return { ...H, kopf: [F([0, 0], [0.2, 0.05], [0.5, -0.07], [0.7, 0]), w * F([0.12, 0], [0.24, -0.06], [0.56, 1.06], [0.68, 1]), w * 0.18 * F([0.6, 0], [0.8, 1])], blick: klemm(w * 1.8, -1, 1) * F([0.04, 0], [0.14, 1], [0.4, 1], [0.6, 0]), ohr: F([0.12, 0], [0.4, -0.45], [0.62, 0.25], [0.74, -0.12], [0.84, 0]), wach: F([0.05, 0], [0.16, 0.6], [0.6, 1]) }; } // oko → głowa → uszy
    case "pfoteGeben": return { ...H, pfote: F([0.12, 0], [0.42, 1.08], [0.5, 1], [0.8, 1], [0.92, 0]), roll: F([0.05, 0], [0.24, 0.05], [0.8, 0.045], [0.95, 0]), squash: F([0, 0], [0.24, 0.5], [0.8, 0.45], [1, 0.1]), kopf: [F([0.1, 0], [0.4, 0.12], [0.8, 0.08], [1, 0]), 0, F([0.2, 0], [0.45, -0.12], [0.8, -0.1], [1, 0])], ohr: F([0.2, 0], [0.46, 0.3], [0.6, 0.15], [1, 0]), wach: 0.6, blick: F([0.1, 0], [0.3, 0.3], [0.9, 0.2]) };
    case "freudensprung": { const j = haseSprung(u, { h: o.h ?? 30 }); return { ...H, y: j.y, pitch: j.pitch, squash: j.squash, streck: j.streck, ohr: j.ohr, staub: j.staub, roll: F([0.36, 0], [0.5, 0.1], [0.62, -0.06], [0.7, 0]), kopf: [F([0, 0], [0.26, 0.08], [0.45, -0.2], [0.7, 0.06], [1, 0]), F([0.36, 0], [0.5, 0.12], [0.7, 0]), 0], maul: F([0.3, 0], [0.42, 0.7], [0.66, 0.5], [0.8, 0]), wach: 1 }; }
    case "pfoteAbgrund": { const r = klemm(o.ruf ?? 0.3, 0.05, 0.5), e = r + 0.32, D = o.weg ?? 8; return { ...H, // łapa już wisi → okrzyk: zamiera, uszy w górę (fałszywa nadzieja) → uszy opadają, spokojny krok dalej
      pfote: F([0, 0.7], [r, 0.82], [e, 0.82], [e + 0.12, 1], [0.94, 0.12], [1, 0.1]), pitch: F([0, 0.07], [r, 0.085], [r + 0.05, 0.06], [e, 0.06], [e + 0.12, 0.08], [0.95, 0.17], [1, 0.16]), dz: D * F([e + 0.06, 0], [0.97, 1]), ohr: F([0, 0.12], [r, 0.12], [r + 0.07, -0.42], [e - 0.04, -0.36], [e + 0.08, 0.3], [1, 0.12]), wach: F([0, 0], [r, 0], [r + 0.06, 0.8], [e - 0.04, 0.7], [e + 0.05, -0.15], [1, 0]), blick: F([r, 0], [r + 0.08, 0.7], [e - 0.06, 0.7], [e + 0.05, 0]), kau: F([0, 1], [r - 0.02, 1], [r + 0.03, 0], [e, 0], [e + 0.1, 1.2]), kopf: [F([0, 0.06], [r, 0.06], [r + 0.08, -0.06], [e, -0.04], [e + 0.12, 0.08], [1, 0.12]), F([r, 0], [r + 0.1, 0.07], [e, 0.06], [e + 0.1, 0]), 0], squash: F([e + 0.1, 0], [0.95, 0.35], [1, 0.25]) }; }
  } };

// ───────── kurz ─────────
/** kłęby kurzu wokół stóp w p; k 0..1 (0 i 1 = nic nie widać), s = wielkość (postać 1, gigant ok. 30) */
export const Staub9: React.FC<{ p: V3; k: number; s?: number; farbe?: string; n?: number }> = ({ p, k, s = 1, farbe = "#f4dfbd", n = 12 }) => { if (!(k > 0 && k < 1)) return null; const w = 1 - (1 - k) ** 3, d = Math.min(1, k * 9) * (1 - glatt((k - 0.25) / 0.75));
  return <group position={p} scale={s}>{[...Array(n)].map((_, i) => { const a = ((i + rnd(i, 101) * 0.7) / n) * PI * 2, R = 0.16 + w * (0.34 + rnd(i, 102) * 0.3), g = (0.07 + rnd(i, 103) * 0.07) * d; return <mesh key={i} position={[Math.cos(a) * R, g * 0.7 + w * rnd(i, 104) * 0.16, Math.sin(a) * R]} scale={[g * 1.25, g, g * 1.25]}><sphereGeometry args={[1, 12, 8]} /><M7 c={farbe} r={1} /></mesh>; })}</group>; };
