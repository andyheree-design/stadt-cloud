// Mieszkańcy miasta (E14). Modele: tools/blender/leute14.py → public/stadt/w14/mensch_<wer>[_klein].glb (przód +z, stopy y=0, metry).
// Użycie: najpierw `await ladeWeich()` (z delayRender), potem <MenschWeich14 wer t strecke lauf … />. Czysta funkcja propsów.
// strecke = przebyte pełne cykle chodu (= droga / (SCHRITT * s)), lauf 0..1 = siła ruchu (0 stoi), geste domyślnie "keine" (frau: "tragen" — paczki).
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

import { CAST, R6, R6Look } from "./R6";
import { ladeModelle } from "./Modell12";
export const MENSCHEN = ["baecker", "oma", "junge", "frau", "post"] as const;
export const SCHRITT = 0.52; // metry na pełny cykl przy s = 1
type V3 = [number, number, number]; type Geste = "winken" | "jubel" | "tragen" | "panik" | "keine";
const MODELE: Record<string, THREE.Group> = {}; let LADE: Promise<void> | undefined;
const ladeWeich = () => (LADE ??= Promise.all(MENSCHEN.flatMap((w) => [w, `${w}_klein`]).map(async (name) => {
  const g = (await new GLTFLoader().loadAsync(staticFile(`stadt/w14/mensch_${name}.glb`))).scene;
  g.traverse((o) => { const me = o as THREE.Mesh; if (me.isMesh) { o.castShadow = true; o.receiveShadow = true; const mt = me.material as THREE.MeshStandardMaterial; if (mt.name === "oko") mt.envMapIntensity = 5; if (mt.name === "metal") mt.envMapIntensity = 4; } }); MODELE[name] = g;
})).then(() => undefined));

const TAU = Math.PI * 2, clamp = (v: number) => Math.max(0, Math.min(1, v)), ease = (v: number) => { const a = clamp(v); return a * a * (3 - 2 * a); };
const mix = (a: number, b: number, u: number) => a + (b - a) * u, frac = (v: number) => ((v % 1) + 1) % 1;
const KNOTEN = ["koerper", "kopf", "arm_l", "arm_r", "unterarm_l", "unterarm_r", "bein_l", "bein_r", "schienbein_l", "schienbein_r", "fuss_l", "fuss_r", "paczki"];

/** B-114: mieszkańcy są klockowi jak w Roblox (R6/R7, model z Blendera); strecke = cykle kroku, lauf = 0..1. Miękka wersja niżej tylko w próbie. */
const LOOKS: Record<string, R6Look> = { baecker: { ...CAST.murat, print: "BÄCKER", hd: true }, oma: { ...CAST.oma, hd: true }, junge: { ...CAST.kevin, hd: true }, frau: { ...CAST.lehrerin, hd: true }, post: { ...CAST.post, hd: true } };
export const ladeMenschen = () => ladeModelle();
export const Mensch14: React.FC<{ wer: string; t: number; strecke: number; lauf: number; p?: V3; yaw?: number; s?: number; geste?: Geste; klein?: boolean }> = ({ wer, t, strecke, lauf, p = [0, 0, 0], yaw = 0, s = 1, geste }) => {
  const i = Math.max(0, MENSCHEN.indexOf(wer as (typeof MENSCHEN)[number])), c = t + i * 0.37, a = Math.max(0, Math.min(1, lauf)), los = geste === "panik", jub = geste === "jubel", q = (((c / 0.72) % 1) + 1) % 1, h = jub ? Math.max(0, Math.sin(Math.PI * Math.min(1, q / 0.62))) * 0.2 : 0;
  return <R6 look={{ ...LOOKS[wer], face: los ? "shock" : jub || geste === "winken" ? "happy" : "smile" }} t={c} position={[p[0], p[1] + h * s, p[2]]} rotY={yaw} scale={s}
    pose={{ walk: a, strecke, armsUp: los ? 0.85 + 0.12 * Math.sin(17 * c) : jub ? 0.7 + 0.25 * Math.sin(8.7 * c) : geste === "tragen" ? 0.12 : 0, wave: geste === "winken" ? 1 : 0, lean: 0.1 * a, zug: [0.12 * Math.sin(4 * c), -0.12 * Math.sin(4 * c), 0.05 * Math.cos(3 * c)], kopf: [los ? -0.15 : 0.04 * Math.sin(3 * c), 0.28 * Math.sin((los ? 5 : 1.4) * c)], blink: (c + i) % 2.7 < 0.09, talk: los ? 1 : 0, mouth: los ? 4 : undefined }} />;
};
const MenschWeich14: React.FC<{ wer: string; t: number; strecke: number; lauf: number; p?: V3; yaw?: number; s?: number; geste?: Geste; klein?: boolean }> =
({ wer, t, strecke, lauf, p = [0, 0, 0], yaw = 0, s = 1, geste, klein = false }) => {
  const name = klein ? `${wer}_klein` : wer;
  const m = useMemo(() => {
    const src = MODELE[name]; if (!src) throw new Error(`Mensch14 ${name}: najpierw ladeWeich()`);
    const g = src.clone(true), n: Record<string, { o: THREE.Object3D; p: THREE.Vector3 }> = {};
    for (const k of KNOTEN) { const o = g.getObjectByName(k); if (o) n[k] = { o, p: o.position.clone() }; }
    return { g, n };
  }, [name]);
  const ge: Geste = geste ?? (wer === "frau" ? "tragen" : "keine"), a = clamp(lauf), los = ge === "panik", jub = ge === "jubel", tr = ge === "tragen";
  const i = Math.max(0, MENSCHEN.indexOf(wer as (typeof MENSCHEN)[number])); // każdy rusza się trochę inaczej
  const czas = t + i * 0.37, u = frac(strecke), stoi = 1 - a;
  const set = (k: string, rx: number, ry = 0, rz = 0, dx = 0, dy = 0, dz = 0) => { const q = m.n[k]; if (!q) return; q.o.rotation.set(rx, ry, rz); q.o.position.set(q.p.x + dx, q.p.y + dy, q.p.z + dz); };

  // skok radości: przysiad → wybicie → lot → lądowanie (ciągłe)
  const q = frac(czas / 0.72), v = clamp((q - 0.24) / 0.5), lot = jub ? 4 * v * (1 - v) * 0.2 : 0;
  const kuca = jub ? (q < 0.24 ? 0.07 * Math.sin(Math.PI * q / 0.24) : q > 0.74 ? 0.055 * Math.sin(Math.PI * (q - 0.74) / 0.26) : 0) : 0;
  const na = los ? 0.4 : 0.6; // część cyklu, w której stopa stoi
  const A = (SCHRITT * na) / 2;
  const dipF = (x: number) => a * (los ? 0.035 - 0.028 * Math.sin(frac(x * 2) * Math.PI) : 0.022 + 0.014 * Math.cos(2 * TAU * (x - 0.04)));
  const bujanie = stoi * Math.sin(czas * 1.9), oddech = stoi * Math.sin(czas * 3.1) * 0.012;
  const dip = dipF(u) + kuca + stoi * 0.006 * (1 + Math.sin(czas * 3.8));
  const skokB = los ? a * Math.abs(Math.sin(u * TAU)) * 0.04 : 0, up = lot + skokB;

  // nogi: stopa stoi na ziemi i jedzie równo w tył, w wykroku łuk; kolano z trójkąta
  for (const [k, e, przes] of [["l", 1, 0], ["r", -1, 0.5]] as const) {
    const b = m.n["bein_" + k], sh = m.n["schienbein_" + k], f = m.n["fuss_" + k]; if (!b || !sh || !f) continue;
    const L1 = sh.p.length(), L2 = f.p.length(), kostka = b.p.y - L1 - L2, x = frac(u + przes);
    let z: number, unies = 0, palce = 0;
    if (x < na) { const w = x / na; z = mix(A, -A, w); palce = 0.45 * ease((w - 0.7) / 0.3) - 0.22 * (1 - ease(w / 0.2)); }
    else { const w = (x - na) / (1 - na), w2 = w * w, w3 = w2 * w, st = -2 * A * (1 - na) / na; // Hermite: prędkość zgodna z fazą podparcia
      z = (2 * w3 - 3 * w2 + 1) * -A + (w3 - 2 * w2 + w) * st + (-2 * w3 + 3 * w2) * A + (w3 - w2) * st;
      unies = Math.sin(Math.PI * Math.pow(w, 0.85)) * (los ? 0.13 : 0.07); palce = mix(0.45, -0.22, ease(w)); }
    const hy = b.p.y - dip + up, ay = kostka + up + a * unies + (jub ? 0.06 * Math.sin(Math.PI * v) : 0), dz = a * z, dy = ay - hy;
    const d = Math.min(L1 + L2 - 1e-4, Math.max(Math.abs(L1 - L2) + 1e-3, Math.hypot(dz, dy))), fi = Math.atan2(dz, -dy);
    const al = Math.acos(Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))), be = Math.acos(Math.max(-1, Math.min(1, (L2 * L2 + d * d - L1 * L1) / (2 * L2 * d))));
    const udo = -(fi + al), gol = al + be, roz = e * 0.015 + (jub ? e * 0.07 * Math.sin(Math.PI * v) : 0);
    set("bein_" + k, udo, 0, roz, 0, up - dip);
    set("schienbein_" + k, gol);
    set("fuss_" + k, -(udo + gol) + a * palce + (jub ? 0.4 * Math.sin(Math.PI * v) : 0), 0, -roz);
  }

  // tułów: pochylenie, skręt bioder, kołysanie; wszystko z małym opóźnieniem za nogami
  const pochyl = a * (los ? 0.3 : 0.09 + 0.03 * Math.sin(2 * TAU * (u - 0.1))) - (jub ? 0.08 * Math.sin(Math.PI * v) - kuca * 2 : 0) - (tr ? 0.05 : 0);
  const skret = a * 0.13 * Math.cos(TAU * (u - 0.05)), przechyl = a * 0.055 * Math.sin(TAU * (u - 0.08)) + bujanie * 0.02;
  set("koerper", pochyl, skret + stoi * 0.05 * Math.sin(czas * 1.1), przechyl, bujanie * 0.008, up - dipF(u - 0.04) - kuca - stoi * 0.006 * (1 + Math.sin(czas * 3.8 - 0.3)));
  const sy = 1 + oddech - kuca * 0.9 + (jub ? 0.09 * Math.sin(Math.PI * clamp(v * 2.5)) : 0);
  m.n.koerper?.o.scale.set(1 / Math.sqrt(sy), sy, 1 / Math.sqrt(sy));
  // głowa: dogania tułów
  set("kopf", -pochyl * 0.6 + a * 0.07 * Math.sin(2 * TAU * (u - 0.17)) + (jub ? -0.2 + kuca * 2.5 : 0) + oddech * 2,
    -skret * 0.8 + stoi * 0.22 * Math.sin(czas * 0.9) * Math.sin(czas * 0.37 + 1) + (los ? 0.35 * Math.sin(czas * 8) : 0),
    -przechyl * 0.7 + (jub || ge === "winken" ? 0.09 * Math.sin(czas * 8.7 - 0.8) : bujanie * 0.03),
    0, -(dipF(u - 0.13) - dipF(u - 0.04)) * 0.7);

  for (const [k, e, przes] of [["l", 1, 0], ["r", -1, 0.5]] as const) {
    let rx = a * (los ? 1.1 : 0.62) * Math.cos(TAU * (u + przes - 0.03)) + stoi * 0.04 * Math.sin(czas * 2.2 + e), ry = 0, rz = e * (0.07 + a * 0.05 + oddech * 2);
    let lx = -0.18 - a * (0.2 + 0.45 * Math.max(0, -Math.cos(TAU * (u + przes - 0.14)))), lz = 0;
    if (tr) { rx = -0.3 + a * 0.05 * Math.sin(2 * TAU * (u - 0.15)); lx = -1.25 + a * 0.08 * Math.sin(2 * TAU * (u - 0.22)); rz = e * 0.03; }
    if (los) { rx = -0.35 + 0.55 * Math.sin(czas * 13 + e * 1.6); rz = e * (2.05 + 0.35 * Math.sin(czas * 11 + e)); lz = e * (0.35 + 0.45 * Math.sin(czas * 13 - 1)); lx = -0.35; }
    if (jub) { const g = Math.sin(Math.PI * v); rz = e * (1.2 + 0.95 * ease(q / 0.35) * (1 - ease((q - 0.8) / 0.2)) + 0.1 * g); rx = -0.2; lx = -0.15; lz = e * (0.45 + 0.25 * Math.sin(czas * 17)); }
    if (ge === "winken" && k === "r") { rz = e * (1.85 + 0.08 * Math.sin(czas * 9)); rx = -0.15; lx = -0.1; lz = e * (0.75 + 0.45 * Math.sin(czas * 9 - 0.7)); ry = 0; }
    set("arm_" + k, rx, ry, rz); set("unterarm_" + k, lx, 0, lz);
  }
  const pk = m.n.paczki;
  if (pk) { pk.o.visible = tr; set("paczki", a * 0.05 * Math.sin(2 * TAU * (u - 0.2)), 0, -przechyl * 0.5, 0, (dipF(u - 0.04) - dipF(u - 0.14)) * 0.8 + oddech * 0.3); }
  return <group position={p} rotation={[0, yaw, 0]} scale={s}><primitive object={m.g} /></group>;
};

// ───────── arkusz próbny ─────────
type Z = { wer: string; x: number; y: number; yaw?: number; u?: number; lauf?: number; t?: number; geste?: Geste; klein?: boolean };
type K = { z: Z[]; p: V3; l: V3; fov: number };
const siatka = (f: (i: number) => Omit<Z, "x" | "y">): K => ({ z: [0, 1, 2, 3, 4, 5].map((i) => ({ x: i % 2 ? 0.62 : -0.62, y: (2 - Math.floor(i / 2)) * 1.5, ...f(i) })), p: [0, 2.6, 10], l: [0, 2.15, 0], fov: 27 });
const H: Record<string, number> = { baecker: 1.32, oma: 1.17, junge: 1.17, frau: 1.24, post: 1.29 };
export const MENSCH14: K[] = [
  siatka((i) => ({ wer: MENSCHEN[i % 5], yaw: i === 5 ? -0.5 : 0.15, klein: i === 5 })),
  ...MENSCHEN.map((wer): K => ({ z: [{ wer, x: 0, y: 0, yaw: 0.35 }], p: [0, H[wer] - 0.2, 2.3], l: [0, H[wer] - 0.36, 0], fov: 27 })),
  siatka((i) => ({ wer: "junge", yaw: 1.45, u: i / 6, lauf: 1 })),
  siatka((i) => ({ wer: "post", yaw: 0.8, u: i / 6, lauf: 1 })),
  siatka((i) => ({ wer: MENSCHEN[i % 5], yaw: 1.0, u: i / 6, lauf: 1, geste: "panik", t: i * 0.11 })),
  siatka((i) => ({ wer: "oma", yaw: 0.35, geste: "jubel", t: i * 0.12 - 0.37 })),
  siatka((i) => [{ wer: "baecker", geste: "winken" as const }, { wer: "junge", geste: "winken" as const, t: 0.3 }, { wer: "frau", u: 0.1, lauf: 1, yaw: 1.2 }, { wer: "frau", u: 0.35, lauf: 1, yaw: 0.4 }, { wer: "post", geste: "jubel" as const, t: -0.25 }, { wer: "baecker", u: 0.0, lauf: 1, yaw: 1.45 }][i]),
  siatka((i) => ({ wer: MENSCHEN[i % 5], yaw: i === 5 ? 2.6 : -0.6, klein: true, u: 0.15, lauf: i === 5 ? 1 : 0 })),
];
const Kam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.05; c.far = 60; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Mensch14Probe: React.FC = () => {
  const f = useCurrentFrame(), [da, setDa] = useState(false), [h] = useState(() => delayRender("Menschen", { timeoutInMilliseconds: 110000 }));
  useEffect(() => { ladeWeich().then(() => { setDa(true); requestAnimationFrame(() => continueRender(h)); }); }, [h]);
  const k = MENSCH14[Math.min(f, MENSCH14.length - 1)], bg = "#bcd6e6", blisko = k.z.length === 1;
  return <AbsoluteFill style={{ background: bg }}>{da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 30, near: 0.05, far: 60 }}>
    <color attach="background" args={[bg]} /><Kam p={k.p} l={k.l} fov={k.fov} /><Umgebung k={0.12} /><Licht14 c={[0, blisko ? 0.9 : 2.2, 0]} R={blisko ? 1.4 : 3} />
    {k.z.map((z, i) => <React.Fragment key={z.wer + i + f}>
      <MenschWeich14 wer={z.wer} t={z.t ?? 0.2} strecke={z.u ?? 0} lauf={z.lauf ?? 0} geste={z.geste} klein={z.klein} yaw={z.yaw ?? 0} p={[z.x, z.y, 0]} />
      <mesh position={[z.x, z.y - 0.012, 0]} receiveShadow><cylinderGeometry args={[0.45, 0.45, 0.02, 40]} /><meshStandardMaterial color="#b9ad9c" roughness={0.9} /></mesh>
    </React.Fragment>)}
    <Fx focus={null} {...FX14} /></ThreeCanvas>}</AbsoluteFill>;
};
