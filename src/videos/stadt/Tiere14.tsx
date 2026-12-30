// Zając i jeż do „Hase und Igel” (E14). Modele: tools/blender/tiere14.py → public/stadt/w14/{hase,igel}14.glb (przód +z, stopy y=0).
// Użycie: najpierw `await ladeTiere()` (z delayRender), potem <Tier14 art t strecke lauf … />. Czysta funkcja propsów.
// strecke = przebyta droga w jednostkach świata (z niej fazy kroków: jeden cykl = KROK[art] * s), lauf 0..1 = bieg, jubel 0..1 = radość.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { Umgebung } from "./Pbr11";
import { Fx } from "./Fx";
import { FX14, Licht14 } from "./Held14";
import "./e08Shots";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
type Art = "hase" | "igel"; type V3 = [number, number, number];
export const KROK: Record<Art, number> = { hase: 1.15, igel: 0.46 };
const MODELE: Partial<Record<Art, THREE.Group>> = {}; let LADE: Promise<void> | undefined;
export const ladeTiere = () => (LADE ??= Promise.all((["hase", "igel"] as Art[]).map(async (a) => {
  const g = (await new GLTFLoader().loadAsync(staticFile(`stadt/w14/${a}14.glb`))).scene;
  g.traverse((o) => { const me = o as THREE.Mesh; if (me.isMesh) { o.castShadow = true; o.receiveShadow = true; const mt = me.material as THREE.MeshStandardMaterial; if (mt.name === "oko") mt.envMapIntensity = 5; if (mt.name === "metal") mt.envMapIntensity = 4; } }); MODELE[a] = g;
})).then(() => undefined));

const clamp = (v: number) => Math.max(0, Math.min(1, v)), ease = (v: number) => { const a = clamp(v); return a * a * (3 - 2 * a); };
const mix = (a: number, b: number, u: number) => a + (b - a) * u, frac = (v: number) => ((v % 1) + 1) % 1, TAU = Math.PI * 2;
const STOPA = 0.26; // zając: część cyklu na ziemi
const lot = (u: number) => { const v = clamp((frac(u) - STOPA) / (1 - STOPA)); return 4 * v * (1 - v); };

export const Tier14: React.FC<{ art: Art; t: number; strecke: number; lauf: number; p?: V3; yaw?: number; s?: number; jubel?: number }> =
({ art, t, strecke, lauf, p = [0, 0, 0], yaw = 0, s = 1, jubel = 0 }) => {
  const m = useMemo(() => {
    const src = MODELE[art]; if (!src) throw new Error("Tier14: najpierw ladeTiere()");
    const g = src.clone(true);
    const n: Record<string, { o: THREE.Object3D; p: THREE.Vector3 }> = {};
    for (const k of ["koerper", "kopf", "ohr_l", "ohr_r", "arm_l", "arm_r", "bein_l", "bein_r", "schwanz", "kolce"]) { const o = g.getObjectByName(k); if (o) n[k] = { o, p: o.position.clone() }; }
    return { g, n };
  }, [art]);
  const hase = art === "hase", a = clamp(lauf), j = clamp(jubel), u = frac(strecke / (KROK[art] * s));
  const hop = j * Math.abs(Math.sin(t * 7.5)) * (hase ? 0.16 : 0.1); // podskoki radości
  const oddech = (1 - a) * (1 - j) * Math.sin(t * 3.1) * 0.012;
  const skok = hase ? a * lot(u) * 0.24 : a * Math.abs(Math.sin(u * TAU)) * 0.035;
  const przysiad = hase ? (u < STOPA ? Math.sin(Math.PI * u / STOPA) : 0) : Math.pow(Math.abs(Math.cos(u * TAU)), 6);
  const wyprost = hase ? (u >= STOPA ? Math.max(0, 1 - (u - STOPA) / 0.35) * Math.sin(Math.PI * clamp((u - STOPA) / 0.35)) : 0) : 0;
  const ziemia = j * Math.pow(1 - Math.abs(Math.sin(t * 7.5)), 4);
  const sy = 1 + oddech - a * przysiad * (hase ? 0.15 : 0.08) + a * wyprost * 0.14 - ziemia * 0.1 + j * 0.03;
  const up = skok + hop;
  const set = (k: string, rx: number, ry = 0, rz = 0, dy = 0) => { const q = m.n[k]; if (!q) return; q.o.rotation.set(rx, ry, rz); q.o.position.set(q.p.x, q.p.y + dy, q.p.z); };

  const pochyl = a * (hase ? 0.26 + 0.12 * Math.sin(u * TAU - 0.6) : 0.2);
  set("koerper", pochyl - j * 0.06, hase ? 0 : a * 0.1 * Math.sin(u * TAU), hase ? j * 0.05 * Math.sin(t * 7.5) : a * 0.1 * Math.sin(u * TAU) + j * 0.08 * Math.sin(t * 7.5), up - a * przysiad * (hase ? 0.05 : 0.012) - ziemia * 0.02);
  m.n.koerper.o.scale.set(1 / Math.sqrt(sy), sy, 1 / Math.sqrt(sy));
  set("kopf", -pochyl * 0.75 + a * 0.08 * Math.sin((u - 0.12) * TAU * (hase ? 1 : 2)) - j * 0.18, (1 - a) * (1 - j) * 0.14 * Math.sin(t * 1.7), j * 0.09 * Math.sin(t * 7.5 - 0.7));
  for (const [k, e] of [["l", 1], ["r", -1]] as const) {
    // uszy z opóźnieniem: kładą się w locie, odbijają po lądowaniu
    const faza = u - 0.16 - (e > 0 ? 0 : 0.05);
    set("ohr_" + k, a * (-0.55 - 0.42 * lot(faza + 0.02) + 0.5 * Math.sin(clamp(frac(faza) / STOPA) * Math.PI)) + (1 - a) * 0.06 * Math.sin(t * 2.3 + e) + j * 0.22 * Math.sin(t * 7.5 - 1.3),
      0, -e * (a * 0.1 * lot(faza) + j * 0.18 * Math.abs(Math.sin(t * 7.5 - 0.9)) + (1 - a) * 0.04 * Math.sin(t * 3.7 + e)));
    const phi = hase ? u - (e > 0 ? 0 : 0.04) : u + (e > 0 ? 0 : 0.5);
    // ręce
    const bieg = hase ? -0.25 - 0.95 * Math.sin((frac(phi) - 0.05) * TAU) : 1.0 * Math.sin((frac(phi) + 0.5) * TAU) - 0.2;
    set("arm_" + k, a * bieg * (1 - j) + j * (-0.25 + 0.25 * Math.sin(t * 15 + e)), 0, e * (a * 0.1 + j * (2.35 + 0.3 * Math.sin(t * 15))));
    // nogi: stopa nigdy pod ziemią
    let kat: number, unies: number;
    if (hase) { const q = frac(phi); kat = q < STOPA ? mix(-0.6, 0.85, q / STOPA) : mix(0.85, -0.6, ease((q - STOPA) / (1 - STOPA))); unies = lot(q) * 0.05; }
    else { kat = 0.75 * Math.sin(phi * TAU); unies = Math.max(0, -Math.cos(phi * TAU)) * 0.065; }
    kat *= a;
    const b = m.n["bein_" + k]; const H = b.p.y, zp = hase ? 0.23 : 0.16, zt = hase ? -0.09 : -0.05;
    const nad = Math.max(0, H * Math.cos(kat) - H + Math.max(zp * Math.sin(kat), zt * Math.sin(kat)));
    set("bein_" + k, kat - j * 0.25 * (hop > 0.02 ? 1 : hop / 0.02), 0, e * j * 0.08, nad + a * unies + up);
  }
  set("schwanz", a * 0.35 * Math.sin((u - 0.2) * TAU * (hase ? 1 : 2)), (a + j) * 0.25 * Math.sin(t * 13), 0);
  // kolce: sprężynują pół taktu za tułowiem
  const fala = a * Math.sin((u - 0.17) * TAU * 2) + j * Math.sin(t * 15 - 1.4);
  set("kolce", 0.07 * fala, 0, 0.03 * fala);
  m.n.kolce?.o.scale.set(1 + 0.035 * fala, 1 - 0.045 * fala, 1 + 0.035 * fala);
  return <group position={p} rotation={[0, yaw, 0]} scale={s}><primitive object={m.g} /></group>;
};

// ───────── arkusz próbny: 4 strony, twarze, fazy biegu, radość ─────────
type Z = { art: Art; u?: number; lauf?: number; yaw: number; x?: number; jubel?: number };
type K = { z: Z[]; p: V3; l: V3; fov: number };
const tyl = (art: Art) => [0, Math.PI / 2, Math.PI, -0.7].map((yaw): K => art === "hase" ? { z: [{ art, yaw }], p: [0, 0.95, 4.6], l: [0, 0.66, 0], fov: 27 } : { z: [{ art, yaw }], p: [0, 0.75, 3.4], l: [0, 0.43, 0], fov: 27 });
export const TIERE14: K[] = [...tyl("hase"), ...tyl("igel"),
  { z: [{ art: "hase", yaw: 0.3 }], p: [0, 0.9, 1.9], l: [0, 0.82, 0], fov: 27 }, { z: [{ art: "igel", yaw: 0.45 }], p: [0, 0.7, 1.9], l: [0, 0.52, 0], fov: 27 },
  ...[0, 0.13, 0.3, 0.5, 0.7, 0.9].map((u): K => ({ z: [{ art: "hase", u, lauf: 1, yaw: 1.25 }], p: [0, 0.9, 5], l: [0, 0.7, 0], fov: 27 })),
  ...[0, 0.25, 0.5, 0.75].map((u): K => ({ z: [{ art: "igel", u, lauf: 1, yaw: 1.05 }], p: [0, 0.7, 3.4], l: [0, 0.43, 0], fov: 27 })),
  { z: [{ art: "hase", yaw: 0.2, x: -0.38, jubel: 1 }, { art: "igel", yaw: -0.25, x: 0.42, jubel: 1 }], p: [0, 1.1, 6], l: [0, 0.75, 0], fov: 31 }];
const Kam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.05; c.far = 60; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Tiere14Probe: React.FC = () => {
  const f = useCurrentFrame(), [da, setDa] = useState(false), [h] = useState(() => delayRender("Tiere", { timeoutInMilliseconds: 110000 }));
  useEffect(() => { ladeTiere().then(() => { setDa(true); requestAnimationFrame(() => continueRender(h)); }); }, [h]);
  const k = TIERE14[Math.min(f, TIERE14.length - 1)], bg = "#bcd6e6";
  return <AbsoluteFill style={{ background: bg }}>{da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 30, near: 0.05, far: 60 }}>
    <color attach="background" args={[bg]} /><Kam p={k.p} l={k.l} fov={k.fov} /><Umgebung k={0.12} /><Licht14 />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} /><meshStandardMaterial color="#b9ad9c" roughness={0.9} /></mesh>
    {k.z.map((z, i) => <Tier14 key={z.art + i} art={z.art} t={0.2} strecke={(z.u ?? 0) * KROK[z.art]} lauf={z.lauf ?? 0} jubel={z.jubel} yaw={z.yaw} p={[z.x ?? 0, 0, 0]} />)}
    <Fx focus={null} {...FX14} /></ThreeCanvas>}</AbsoluteFill>;
};
