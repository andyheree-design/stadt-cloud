// E14 nowe otwarcie: jedna jazda od Bena na daszku, przez oko pod daszkiem, po kolosa (ok. 200 m) nad prawdziwym miastem. Wszystko jest czystą funkcją t.
import { Mensch14 } from "./Mensch14";
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { CAST, R6 } from "./R6";
import { figurDa } from "./Modell12";
import { Fx } from "./Fx";
import { Umgebung } from "./Pbr11";
import { FX14, Held14, heldInfo, ladeHeld } from "./Held14";
import { ladeGlb } from "./Ort14";
import { hoeheKappe, ladeLeute14, LeuteKappe } from "./Leute14";

export const AUFTAKT_DAUER = 190 / 60;
/** metry świata na metr figurki: kolos ma ok. 210 m, domki na czapce są tak duże jak domy na dole */
const S = 110;
type V3 = [number, number, number];
const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), weich = (x: number) => { const k = klemm(x); return k * k * (3 - 2 * k); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k, zz = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const HAEUSER = ["baecker", "barber", "blumen", "nagel", "spaeti", "wohn1"].map((n) => `stadt/w12/haus_${n}.glb`);
const UNTEN = ["wohn2", "wohn3", "wohn4", "baecker", "spaeti", "wohn1", "gym", "fahrschule"].map((n) => `stadt/w12/haus_${n}.glb`);
const GLB = new Map<string, THREE.Group>();
export const ladeAuftakt14 = () => Promise.all([ladeHeld(), ladeLeute14(), ...[...new Set([...HAEUSER, ...UNTEN])].map(async (u) => GLB.set(u, await ladeGlb(u)))]);

// ---------- Ben ----------
const Z0 = 0.375, ZE = 0.535, TB = 0.62, TE = 1.4, V0 = (ZE - Z0) / (TB + (TE - TB) / 2);
/** droga Bena po daszku (układ figurki): pełny bieg do TB, potem równe hamowanie do krawędzi */
const benZ = (t: number) => (t < TB ? Z0 + V0 * t : t < TE ? Z0 + V0 * TB + V0 * ((t - TB) - (t - TB) ** 2 / (2 * (TE - TB))) : ZE);
const benX = (t: number) => -0.008 * (1 - weich(t / 1.2));
const BEN_S = 0.036, BEN_H = 0.05;
/** heb = poprawka zmierzona na klatkach próbnych: cała głowa (z czapką) siedzi w pozie trochę wyżej niż sama siatka wysokości */
const benMitte = (t: number, heb: number): V3 => [benX(t), 1.8 + hoeheKappe(benX(t), benZ(t)) + BEN_H * 0.56 + heb, benZ(t)];

// ---------- kamera ----------
/** klucze w układzie figurki: punkt patrzenia, odległość (logarytm), obrót, wysokość kąta, fov; między nimi krzywa Hermite'a bez przestrzeleń */
type K = { t: number; l: V3; d: number; a: number; e: number; fov: number };
const KEYS = (): K[] => [
  { t: 0, l: benMitte(0, 0.012), d: 0.118, a: 0.3, e: 0.09, fov: 42 },
  { t: 0.22, l: benMitte(0.22, 0.01), d: 0.128, a: 0.25, e: 0.17, fov: 43 },
  { t: 0.5, l: benMitte(0.5, 0.006), d: 0.165, a: 0.17, e: 0.15, fov: 44 },
  { t: 0.86, l: [0, 1.555, 0.47], d: 0.5, a: 0.08, e: -0.03, fov: 46 },
  { t: 1.2, l: [0, 1.48, 0.42], d: 0.72, a: 0.02, e: -0.12, fov: 46 },
  { t: 1.8, l: [0, 1.22, 0.14], d: 1.6, a: -0.03, e: -0.33, fov: 52 },
  { t: 2.55, l: [0, 0.95, 0], d: 2.38, a: -0.07, e: -0.27, fov: 52 },
  { t: AUFTAKT_DAUER, l: [0, 0.95, 0], d: 2.45, a: -0.11, e: -0.265, fov: 52 },
];
const spline = (T: number[], Y: number[], t: number) => {
  const n = T.length, s = (i: number) => (Y[i + 1] - Y[i]) / (T[i + 1] - T[i]);
  const m = (i: number) => { if (i === 0) return s(0); if (i === n - 1) return s(n - 2) * 0.5; const a = s(i - 1), b = s(i); return a * b <= 0 ? 0 : (2 * a * b) / (a + b); };
  let i = 0; while (i < n - 2 && t > T[i + 1]) i++; const h = T[i + 1] - T[i], u = klemm((t - T[i]) / h), u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * Y[i] + (u3 - 2 * u2 + u) * h * m(i) + (-2 * u3 + 3 * u2) * Y[i + 1] + (u3 - u2) * h * m(i + 1);
};
const STAMPF = 2.66;
export const auftaktKamera14 = (t: number): { p: V3; l: V3; fov: number; near: number; far: number } => {
  const k = KEYS(), T = k.map((q) => q.t), w = (f: (q: K) => number) => spline(T, k.map(f), t);
  const d = Math.exp(w((q) => Math.log(q.d))), a = w((q) => q.a), e = w((q) => q.e), l: V3 = [w((q) => q.l[0]) * S, w((q) => q.l[1]) * S, w((q) => q.l[2]) * S];
  const x = t - STAMPF, ruck = x > 0 ? Math.exp(-7 * x) * Math.sin(38 * x) * 1.3 : 0, D = d * S;
  return { p: [l[0] + D * Math.sin(a) * Math.cos(e), l[1] + D * Math.sin(e) + ruck, l[2] + D * Math.cos(a) * Math.cos(e)], l: [l[0], l[1] + ruck * 0.6, l[2]], fov: w((q) => q.fov), near: klemm(D * 0.06, 0.3, 6), far: 9000 };
};

// ---------- czapka ----------
export const auf = (x: number, z: number): V3 => { for (let k = 0; k < 24; k++) { const f = 1 - 0.02 * k, X = x * f, Z = -0.02 + (z + 0.02) * f; try { return [X, hoeheKappe(X, Z) - 0.0012, Z]; } catch { /* dalej do środka */ } } throw new Error(`Auftakt14: brak gruntu przy ${x}, ${z}`); };
const GASSE: [number, number, number][] = [[-0.064, 0.25, 1], [0.066, 0.262, 3], [-0.07, 0.318, 4], [0.07, 0.33, 0], [-0.096, 0.392, 2], [0.098, 0.398, 5], [-0.102, 0.446, 0], [0.104, 0.452, 1]];
const JUBEL: [number, number, string][] = [[-0.036, 0.405, "lena"], [0.042, 0.37, "kevin"], [-0.05, 0.338, "oma"], [0.034, 0.285, "murat"], [0.052, 0.47, "extra2"]];
const Haus: React.FC<{ url: string; p: V3; r: number; s: number }> = ({ url, p, r, s }) => { const g = useMemo(() => GLB.get(url)!.clone(true), [url]); return <group position={p} rotation={[0, r, 0]} scale={s}><primitive object={g} /></group>; };
/** układ jak KappenStadt ze StadtE14, ale tylny łuk ma mniejszy promień: przy R = 0,215 trzy domki wypadają poza zmierzoną czapkę i hoeheKappe rzuca błąd */
export const Dach: React.FC = () => { const n = HAEUSER.length;
  return <>{(heldInfo().schirm as V3[]).filter((q) => Math.abs(q[0]) > 0.05).map((q, i) => <Haus key={"s" + i} url={HAEUSER[i % n]} p={auf(q[0] * 0.92, q[2] - 0.035)} r={q[0] * 1.6} s={0.0092 + 0.0012 * (i % 3)} />)}
    {[...Array(11)].map((_, i) => { const a = 0.95 + (i / 10) * (2 * Math.PI - 1.9), R = i >= 3 && i <= 7 ? 0.188 : 0.215; return <Haus key={"k" + i} url={HAEUSER[(i * 3 + 1) % n]} p={auf(R * Math.sin(a), -0.02 + R * Math.cos(a))} r={a} s={0.0125 + 0.0015 * ((i * 7) % 3)} />; })}
    {[...Array(5)].map((_, i) => { const a = (i / 5) * Math.PI * 2 + 0.3, R = 0.09; return <Haus key={"o" + i} url={HAEUSER[(i * 2) % n]} p={auf(R * Math.sin(a), -0.02 + R * Math.cos(a))} r={a} s={0.0125 + 0.002 * (i % 2)} />; })}</>; };
const Kappe: React.FC<{ t: number }> = ({ t }) => {
  if (!CAST.ben?.eigen || !figurDa()) throw new Error("B-102: nowy Ben niewczytany (ladeModelle)");
  const z = benZ(t), x = benX(t), v = (benZ(t + 0.01) - benZ(Math.max(0, t - 0.01))) / (t < 0.01 ? t + 0.01 : 0.02), tempo = klemm(v / V0);
  const boe = t > 1.08 ? Math.exp(-3.2 * (t - 1.08)) * weich((t - 1.08) / 0.09) : 0, schau = weich((t - 1.45) / 0.45);
  return <>
    <Dach />
    {GASSE.map(([gx, gz, n], i) => <Haus key={i} url={HAEUSER[n]} p={auf(gx, gz * 0.93)} r={-Math.sign(gx) * 1.35} s={0.0086} />)}
    <LeuteKappe t={t + 0.6} />
    {JUBEL.map(([jx, jz], i) => <Mensch14 key={i} wer={["oma", "baecker", "junge", "post", "junge"][i]} t={t + i} strecke={0} lauf={0} p={auf(jx, jz * 0.93)} s={0.0205} yaw={-Math.sign(jx) * 0.5} geste={i % 2 ? "jubel" : "winken"} />)}
    <R6 look={{ ...CAST.ben, face: t < 0.7 ? "grin" : "happy" }} t={t} position={[x, hoeheKappe(x, z) - 0.001, z]} scale={BEN_S} rotY={0.05}
      pose={{ walk: Math.sqrt(tempo), strecke: (z - Z0) / BEN_S / 2.05 + 0.18, lean: 0.14 * tempo - 0.22 * boe + 0.2 * schau, armsUp: 0.85 * boe, kopf: [-0.05 + 0.42 * schau, 0.12 * Math.sin(6 * t) * tempo] }} />
    {t > 1.08 && t < 2 && [...Array(14)].map((_, i) => { const q = t - 1.08 - zz(i) * 0.06, qx = -0.11 + 0.22 * zz(i + 20); if (q <= 0) return null;
      return <Puff key={i} p={[qx * (1 + q * 0.6), hoeheKappe(klemm(qx, -0.11, 0.11), 0.53) + 0.012 + q * (0.07 + 0.08 * zz(i + 7)), 0.54 - q * (0.14 + 0.1 * zz(i + 3))]} s={0.02 + 0.07 * q} o={0.75 * Math.max(0, 1 - q / 0.8) * klemm(q * 12)} c="#ffffff" />; })}
  </>;
};

// ---------- niebo, chmury, kurz ----------
let PUFF: THREE.Texture | null = null;
const puff = () => { if (PUFF) return PUFF; const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d")!, g = x.createRadialGradient(64, 64, 4, 64, 64, 63); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.55, "rgba(255,255,255,.75)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); PUFF = new THREE.CanvasTexture(c); PUFF.colorSpace = THREE.SRGBColorSpace; return PUFF; };
export const Puff: React.FC<{ p: V3; s: number; o: number; c: string; h?: number }> = ({ p, s, o, c, h = 1 }) => <sprite position={p} scale={[s, s * h, 1]}><spriteMaterial map={puff()} color={c} opacity={o} transparent depthWrite={false} /></sprite>;
/** [x, y, z, rozmiar, krycie] w metrach: pas chmur na wysokości piersi, środek (twarz i tułów) zostaje czysty */
const WOLKEN: [number, number, number, number, number][] = [[-72, 108, 12, 46, 0.96], [78, 90, -6, 52, 0.96], [-130, 125, -90, 90, 0.95], [145, 106, -120, 105, 0.95], [-270, 190, -450, 150, 0.9], [250, 240, -520, 170, 0.85], [-90, 70, -160, 80, 0.85], [100, 162, -300, 110, 0.8], [-420, 120, -700, 220, 0.8], [430, 140, -760, 240, 0.8]];
export const Wolken: React.FC<{ t: number }> = ({ t }) => <>{WOLKEN.map(([x, y, z, s, o], w) => <group key={w} position={[x + t * (w % 2 ? -1.6 : 1.9), y, z]}>
  {[...Array(14)].map((_, i) => { const a = zz(w * 31 + i) - 0.5, b = zz(w * 17 + i + 5), g = s * (0.45 + 0.5 * zz(w + i * 7)) * (1 - Math.abs(a)); return <Puff key={i} p={[a * s * 1.7, b * g * 0.35, (zz(i + w) - 0.5) * s * 0.3]} s={g} h={0.72} o={o * 0.85} c={b < 0.35 ? "#dbe9fb" : "#ffffff"} />; })}</group>)}</>;
export const Himmel: React.FC = () => { const tex = useMemo(() => { const c = document.createElement("canvas"); c.width = 4; c.height = 512; const x = c.getContext("2d")!, g = x.createLinearGradient(0, 0, 0, 512); ([[0, "#0a4cb8"], [0.3, "#1f78e0"], [0.43, "#72bbf5"], [0.5, "#cde9fc"], [1, "#cde9fc"]] as const).forEach(([k, f]) => g.addColorStop(k, f)); x.fillStyle = g; x.fillRect(0, 0, 4, 512); const q = new THREE.CanvasTexture(c); q.colorSpace = THREE.SRGBColorSpace; return q; }, []);
  return <mesh renderOrder={-1}><sphereGeometry args={[6000, 48, 32]} /><meshBasicMaterial map={tex} side={THREE.BackSide} fog={false} depthWrite={false} toneMapped={false} /></mesh>; };

// ---------- miasto u stóp ----------
const RASTER = 48;
type Ort = { x: number; z: number; r: number; s: number; n: number };
const STADT = (() => { const nah: Ort[] = [], fern: Ort[] = [], baum: [number, number, number][] = [];
  for (let i = -18; i <= 17; i++) for (let j = -22; j <= 5; j++) { const cx = (i + 0.5) * RASTER, cz = (j + 0.5) * RASTER;
    [-12.5, -4.2, 4.2, 12.5].forEach((dx, a) => [-1, 1].forEach((seite) => { const x = cx + dx, z = cz + seite * 13, id = i * 997 + j * 89 + a * 7 + seite; if (Math.hypot(x, z * 0.9) < 36 || z > 175) return;
      const o = { x, z, r: seite > 0 ? 0 : Math.PI, s: 0.82 + 0.2 * zz(id), n: Math.floor(zz(id + 3) * 997) }; (Math.abs(x) < 100 && z > -110 && z < 130 ? nah : fern).push(o); }));
    for (let b = 0; b < 4; b++) { const x = cx + (zz(i * 13 + j * 7 + b) - 0.5) * 30, z = cz + (zz(i * 5 + j * 11 + b + 9) - 0.5) * 8; if (Math.hypot(x, z) > 30 && z < 190) baum.push([x, z, 1.6 + 1.5 * zz(b + i + j * 3)]); } }
  return { nah, fern, baum }; })();
const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), P3 = new THREE.Vector3(), S3 = new THREE.Vector3(), YA = new THREE.Vector3(0, 1, 0);
const setze = (x: number, y: number, z: number, r: number, sx: number, sy = sx, sz = sx) => M4.compose(P3.set(x, y, z), Q.setFromAxisAngle(YA, r), S3.set(sx, sy, sz));
const viele = (g: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], n: number, f: (i: number, e: THREE.InstancedMesh) => void, schatten = true) => { const e = new THREE.InstancedMesh(g, m, n); for (let i = 0; i < n; i++) f(i, e); e.frustumCulled = false; e.castShadow = schatten; e.receiveShadow = true; return e; };
const mat = (color: string, roughness = 0.85) => new THREE.MeshStandardMaterial({ color, roughness });
const FARBEN = ["#ff7a59", "#ffd04a", "#6fc3ff", "#f48fb1", "#8fd46a", "#fff1d6", "#c9a0ff", "#ff9d3c"];
const boden = () => { const c = document.createElement("canvas"); c.width = c.height = 512; const x = c.getContext("2d")!, m = 512 / RASTER, f = (farbe: string, a: number, b: number, w: number, h: number) => { x.fillStyle = farbe; x.fillRect(a * m, b * m, w * m, h * m); };
  f("#515763", 0, 0, 48, 48); f("#d8cfc0", 5, 5, 38, 38); f("#62b843", 7, 17, 34, 14); f("#e9d9ae", 22, 17, 4, 14);
  for (let i = 0; i < 48; i += 4) { f("#f4f4f4", i, -0.2 + 0.0, 2, 0.35); f("#f4f4f4", i, 47.8, 2, 0.2); f("#f4f4f4", 0, i, 0.35, 2); f("#f4f4f4", 47.8, i, 0.2, 2); }
  for (let i = 0; i < 5; i++) { f("#eeeeee", 0.6 + i * 0.9, 5.4, 0.5, 2.6); f("#eeeeee", 5.4, 0.6 + i * 0.9, 2.6, 0.5); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; t.repeat.set(12000 / RASTER, 12000 / RASTER); return t; };

export const Unten: React.FC = () => { const obj = useMemo(() => { const g = new THREE.Group();
  const grund = new THREE.Mesh(new THREE.PlaneGeometry(12000, 12000), new THREE.MeshStandardMaterial({ map: boden(), roughness: 0.95 })); grund.rotation.x = -Math.PI / 2; grund.receiveShadow = true; g.add(grund);
  UNTEN.forEach((u, typ) => { const q = GLB.get(u)!; q.updateMatrixWorld(true); const l = STADT.nah.filter((o) => o.n % UNTEN.length === typ);
    q.traverse((o) => { const e = o as THREE.Mesh; if (!e.isMesh) return; g.add(viele(e.geometry, e.material, l.length, (i, im) => { const h = l[i]; im.setMatrixAt(i, setze(h.x, 0, h.z, h.r, h.s).multiply(e.matrixWorld)); })); }); });
  const F = STADT.fern, wand = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0), dach = new THREE.ConeGeometry(0.75, 1, 4).rotateY(Math.PI / 4).translate(0, 0.5, 0);
  g.add(viele(wand, mat("#ffffff"), F.length, (i, im) => { im.setMatrixAt(i, setze(F[i].x, 0, F[i].z, 0, 6.4, 5 + 2.4 * zz(F[i].n), 5.4)); im.setColorAt(i, new THREE.Color(FARBEN[F[i].n % FARBEN.length])); }, false));
  g.add(viele(dach, mat("#b8472f"), F.length, (i, im) => im.setMatrixAt(i, setze(F[i].x, 5 + 2.4 * zz(F[i].n), F[i].z, 0, 6.6, 2.6, 5.8)), false));
  g.add(viele(new THREE.IcosahedronGeometry(1, 2), mat("#3f9e35"), STADT.baum.length, (i, im) => { const [x, z, s] = STADT.baum[i]; im.setMatrixAt(i, setze(x, s * 1.5, z, i, s, s * 1.15, s)); im.setColorAt(i, new THREE.Color().setHSL(0.25 + 0.08 * zz(i), 0.0, 0.8 + 0.4 * zz(i + 1))); }));
  return g; }, []); return <primitive object={obj} />; };

/** auta jeżdżą ulicami; po tupnięciu fala podrzuca je od stóp na zewnątrz */
const AUTOS = 420;
export const Autos: React.FC<{ t: number }> = ({ t }) => { const [karo, kabine] = useMemo(() => {
    const a = viele(new RoundedBoxGeometry(4.6, 1.1, 2.1, 3, 0.45), mat("#ffffff", 0.35), AUTOS, (i, im) => im.setColorAt(i, new THREE.Color(["#e8232f", "#ffcc00", "#1e88ff", "#ffffff", "#19b35a", "#ff6a00"][i % 6])));
    const b = viele(new RoundedBoxGeometry(2.3, 0.95, 1.9, 3, 0.4), mat("#223044", 0.15), AUTOS, () => {}); return [a, b]; }, []);
  useMemo(() => { for (let i = 0; i < AUTOS; i++) { const quer = i % 3 !== 0, spur = Math.floor(zz(i) * (quer ? 12 : 10)) - (quer ? 8 : 5), seite = i % 2 ? 1 : -1, lauf = ((zz(i + 40) * 560 + (9 + 5 * zz(i + 2)) * t * seite) % 560 + 560) % 560 - 280;
      let x = quer ? lauf : spur * RASTER + seite * 2.4, z = quer ? spur * RASTER + seite * 2.4 : lauf - 40; if (Math.hypot(x, z) < 30) { if (quer) z = z <= 0 ? -48 + seite * 2.4 : 48 + seite * 2.4; else x = 48 * seite + 2.4; }
      const q = t - STAMPF - Math.hypot(x, z) / 420, h = q > 0 ? 7 * Math.exp(-Math.hypot(x, z) / 260) * Math.abs(Math.sin(9 * q)) * Math.exp(-3.5 * q) : 0, r = quer ? 0 : Math.PI / 2;
      karo.setMatrixAt(i, setze(x, 0.9 + h, z, r, 1)); kabine.setMatrixAt(i, setze(x, 1.75 + h, z, r, 1)); }
    karo.instanceMatrix.needsUpdate = kabine.instanceMatrix.needsUpdate = true; }, [t]);
  return <><primitive object={karo} /><primitive object={kabine} /></>; };

export const Heli: React.FC<{ t: number }> = ({ t }) => { const rot = "#e5262b", M = ({ c }: { c: string }) => <meshStandardMaterial color={c} roughness={0.35} />;
  return <group position={[50 - 3 * t, 118 + Math.sin(2.2 * t), 42]} rotation={[0, -0.35, 0.08]}>
    <mesh scale={[5, 2.6, 2.6]}><sphereGeometry args={[1, 24, 16]} /><M c={rot} /></mesh><mesh position={[-2.6, 0.2, 0]} scale={[2.6, 2, 2.3]}><sphereGeometry args={[1, 20, 14]} /><M c="#23374f" /></mesh>
    <mesh position={[7, 0.5, 0]} rotation={[0, 0, -Math.PI / 2 + 0.06]}><cylinderGeometry args={[0.35, 0.9, 7, 10]} /><M c={rot} /></mesh><mesh position={[10.4, 1.6, 0]}><boxGeometry args={[1.2, 2.8, 0.25]} /><M c="#ffffff" /></mesh>
    <group position={[0, 3.1, 0]} rotation={[0, t * 34, 0]}><mesh><boxGeometry args={[15, 0.18, 0.7]} /><M c="#222222" /></mesh><mesh><boxGeometry args={[0.7, 0.18, 15]} /><M c="#222222" /></mesh></group>
    {[-1.8, 1.8].map((z) => <mesh key={z} position={[0, -3.1, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.22, 0.22, 7, 8]} /><M c="#2b2b2b" /></mesh>)}
  </group>; };
export const Voegel: React.FC<{ t: number }> = ({ t }) => <>{[...Array(9)].map((_, i) => { const a = t * 0.55 + i * 0.42, f = Math.sin(t * 13 + i * 1.7) * 0.6, x = -46 + 12 * Math.sin(a) + 3 * zz(i), y = 122 + 9 * zz(i + 4) + Math.sin(a * 2), z = 30 + 9 * Math.cos(a);
  return <group key={i} position={[x, y, z]} rotation={[0, a + Math.PI / 2, 0]}>{[-1, 1].map((e) => <group key={e} rotation={[0, 0, e * f]}><mesh position={[e * 1.1, 0, 0]}><boxGeometry args={[2.2, 0.16, 0.7]} /><meshBasicMaterial color="#1f2533" /></mesh></group>)}<mesh scale={[0.35, 0.35, 0.9]}><sphereGeometry args={[1, 8, 8]} /><meshBasicMaterial color="#1f2533" /></mesh></group>; })}</>;

const Staub: React.FC<{ t: number }> = ({ t }) => { const q = t - STAMPF; if (q <= 0) return null;
  return <>{[...Array(46)].map((_, i) => { const a = (i / 46) * Math.PI * 2 + zz(i), r = 6 + (34 + 30 * zz(i + 1)) * (1 - Math.exp(-3 * q)); return <Puff key={i} p={[12 + r * Math.sin(a), 2 + 9 * q * (1 + zz(i + 2)), r * Math.cos(a) * 0.8 + 4]} s={6 + 30 * q * (0.6 + zz(i + 3))} o={0.85 * klemm(q * 14) * Math.exp(-1.6 * q)} c="#e8d3ad" h={0.75} />; })}</>; };

// ---------- światło ----------
/** blisko Bena słońce z przodu (twarz), przy kolosie nisko z lewej z tyłu: długi cień przez miasto i jasna krawędź sylwetki; zasięg cienia rośnie z kamerą */
export const Licht: React.FC<{ t: number }> = ({ t }) => {
  const sonne = useMemo(() => { const l = new THREE.DirectionalLight("#fff0d2", 3); l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.radius = 2; return l; }, []);
  const u = weich((t - 0.35) / 1.7), R = Math.exp(lerp(Math.log(16), Math.log(330), u)), c: V3 = [lerp(0, 40, u), lerp(1.62 * S, 40, u), lerp(benZ(t) * S, 20, u)];
  const v = new THREE.Vector3(lerp(-0.3, -0.82, u), lerp(0.95, 0.52, u), lerp(0.75, -0.14, u)).setLength(900);
  sonne.position.set(c[0] + v.x, c[1] + v.y, c[2] + v.z); sonne.target.position.set(...c); sonne.target.updateMatrixWorld();
  const o = sonne.shadow.camera; o.left = o.bottom = -R; o.right = o.top = R; o.near = 300; o.far = 1700; o.updateProjectionMatrix(); sonne.shadow.bias = -0.0002; sonne.shadow.normalBias = R * 0.0012;
  return <><primitive object={sonne} /><primitive object={sonne.target} />
    <directionalLight color="#dce8ff" intensity={1.25} position={[0.35, 0.35, 1]} />
    <directionalLight color="#ffd9a0" intensity={3.2} position={[0.9, 0.55, -0.7]} />
    <directionalLight color="#bfe0ff" intensity={1.8} position={[-0.6, 0.3, -1]} />
    <hemisphereLight args={["#bcdcff", "#c9b48a", 0.55]} /></>;
};

const Kam: React.FC<{ t: number }> = ({ t }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera, k = auftaktKamera14(t); c.fov = k.fov; c.aspect = 1080 / 1920; c.near = k.near; c.far = k.far; c.position.set(...k.p); c.lookAt(...k.l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };

export const Auftakt14: React.FC<{ t: number; mund?: { auf: number; breit: number } }> = ({ t, mund }) => {
  const kam = auftaktKamera14(t), dist = Math.hypot(kam.p[0] - kam.l[0], kam.p[1] - kam.l[1], kam.p[2] - kam.l[2]);
  // tupnięcie: ciężar przenosi się na jedną nogę, druga wolno się unosi i spada w chwili STAMPF
  const heb = t < STAMPF ? weich((t - 1.95) / 0.6) * (1 - klemm((t - 2.55) / (STAMPF - 2.55)) ** 2) : 0, nach = t > STAMPF ? Math.exp(-6 * (t - STAMPF)) * Math.sin(17 * (t - STAMPF)) : 0;
  const roll = 0.085 * heb, dreh = -0.1 * weich((t - 2.1) / 1.05), PIVOT = -0.1 * S;
  const offen = weich((t - 0.42) / 0.42), folgt = weich((t - 0.6) / 0.3) * (1 - weich((t - 1.9) / 0.5));
  const bx = benX(t), blick: [number, number] = [folgt * klemm((bx - 0.004) * 12 + 0.12 * Math.sin(2.4 * t), -0.3, 0.3) + 0.42 * weich((t - 2.15) / 0.9), folgt * 0.2 - 0.62 * weich((t - 1.55) / 0.85)];
  return <>
    <color attach="background" args={["#cde9fc"]} /><fog attach="fog" args={["#cde9fc", 340, 1700]} />
    <Kam t={t} /><Umgebung k={0.24} /><Licht t={t} /><Himmel />
    <Unten /><Autos t={t} /><Wolken t={t} /><Heli t={t} /><Voegel t={t} /><Staub t={t} />
    <group position={[PIVOT, -nach * 1.6, 0]} rotation={[0, dreh, roll]}>
      <group position={[-PIVOT, 0, 0]} scale={S}>
        <Held14 t={t * 0.5} leben={weich((t - 1.3) / 0.8)} pose="ruhe" blinzel={[0.55]} mimik={{ zu: 1 - offen, wach: 0.55 * offen * (1 - weich((t - 2) / 0.6)), grins: 0.55 * weich((t - 2) / 0.8) }} blick={blick} mund={mund} aufKappe={<Kappe t={t} />} />
      </group>
    </group>
    <Fx focus={null} {...FX14} aoRadius={klemm(dist * 0.03, 0.35, 5)} sat={0.12} />
  </>;
};

export const Auftakt14Probe: React.FC = () => {
  const f = useCurrentFrame(), [da, setDa] = useState(false), [h] = useState(() => delayRender("auftakt14", { timeoutInMilliseconds: 240000 }));
  useEffect(() => { ladeAuftakt14().then(() => setDa(true)); }, []); useEffect(() => { if (da) continueRender(h); }, [da, h]);
  return <AbsoluteFill style={{ background: "#cde9fc" }}>{da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 42, near: 0.3, far: 9000 }}><Auftakt14 t={f / 60} /></ThreeCanvas>}</AbsoluteFill>;
};
