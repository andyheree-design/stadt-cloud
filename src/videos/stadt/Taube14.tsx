// Gołąb do E14. Model: tools/blender/taube14.py → public/stadt/w14/taube14.glb (przód +z, stopy y=0, wysokość 0.8).
// Użycie: `await ladeTaube()` (z delayRender), potem <Taube14 t p yaw s pose u? />. Czysta funkcja propsów.
// u: geht = faza kroków w cyklach (przebyta droga / (KROK_TAUBE * s)); landet = 0..1 (przyziemienie przy 0.65); drueckt = 0..1 (ulga od 0.62).
// p = miejsce na ziemi (w locie: punkt lotu). <Klecks14 t p s/>: t = sekundy od startu kropli, p = punkt na ziemi.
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
type V3 = [number, number, number];
export type PozaTaube = "sitzt" | "geht" | "fliegt" | "landet" | "drueckt";
export const KROK_TAUBE = 0.26;
let MODEL: THREE.Group | undefined, LADE: Promise<void> | undefined;
export const ladeTaube = () => (LADE ??= new GLTFLoader().loadAsync(staticFile("stadt/w14/taube14.glb")).then(({ scene }) => {
  scene.traverse((o) => { const me = o as THREE.Mesh; if (!me.isMesh) return; me.castShadow = true; me.receiveShadow = true;
    const mt = me.material as THREE.MeshStandardMaterial;
    if (mt.name === "oko") mt.envMapIntensity = 5;
    if (mt.name === "tecza") { mt.envMapIntensity = 3.5; mt.metalness = 0.5; mt.roughness = 0.24; } });
  MODEL = scene;
}));

const clamp = (v: number) => Math.max(0, Math.min(1, v)), ease = (v: number) => { const a = clamp(v); return a * a * (3 - 2 * a); };
const mix = (a: number, b: number, u: number) => a + (b - a) * u, frac = (v: number) => ((v % 1) + 1) % 1, TAU = Math.PI * 2;
const los = (i: number, k = 0) => frac(Math.sin(i * 127.1 + k * 311.7) * 43758.5453);
const skoki = (t: number, k: number) => { const i = Math.floor(t * 1.35), a = los(i - 1, k) - 0.5, b = los(i, k) - 0.5; return mix(a, b, ease(frac(t * 1.35) / 0.1)); }; // szybkie skoki głowy
const mrug = (t: number) => { const u = frac((t + 0.6) / 2.3) * 2.3; return u < 0.14 ? Math.sin(Math.PI * u / 0.14) : 0; };
const KOSCI = ["koerper", "hals", "kopf", "schnabel", "lid_l", "lid_r", "oko_l", "oko_r", "falt_l", "falt_r", "fluegel_l", "fluegel_r", "fluegel2_l", "fluegel2_r", "schwanz", "bein_l", "bein_r", "fuss_l", "fuss_r"];

export const Taube14: React.FC<{ t: number; p?: V3; yaw?: number; s?: number; pose?: PozaTaube; u?: number }> =
({ t, p = [0, 0, 0], yaw = 0, s = 1, pose = "sitzt", u }) => {
  const m = useMemo(() => {
    if (!MODEL) throw new Error("Taube14: najpierw ladeTaube()");
    const g = MODEL.clone(true), n: Record<string, { o: THREE.Object3D; p: THREE.Vector3 }> = {};
    for (const k of KOSCI) { const o = g.getObjectByName(k); if (!o) throw new Error("Taube14: brak węzła " + k); n[k] = { o, p: o.position.clone() }; }
    return { g, n };
  }, []);
  const set = (k: string, rx = 0, ry = 0, rz = 0, dx = 0, dy = 0, dz = 0) => { const q = m.n[k]; q.o.rotation.set(rx, ry, rz); q.o.position.set(q.p.x + dx, q.p.y + dy, q.p.z + dz); };

  // stan bazowy: siedzi i się rozgląda
  const oddech = Math.sin(t * 3.2);
  let ky = 0, kp = oddech * 0.006, kr = 0;                     // tułów: y, pochylenie, przechył
  let hx = 0, hy = skoki(t, 1) * 1.0, hz = skoki(t, 2) * 0.45; // głowa: skłon, obrót, przechył
  let szz = 0, szy = 0;                                        // szyja: wysunięcie
  let lid = mrug(t), oczy = 1, dziob = 0, ogon = 0.04 * Math.sin(t * 2.1), ogonS = 0;
  let skrz = 0, flap = 0, flap2 = 0, lot = 0;
  const noga = [0, 0], nogaY = [0, 0], stopa = [0, 0];

  if (pose === "geht") {
    const faza = u ?? t * 1.7, c = frac(faza * 2), A = 0.047; // głowa: stoi w miejscu (cofa się względem tułowia), potem wyskakuje
    szz = c < 0.72 ? mix(A, -A, c / 0.72) : mix(-A, A, ease((c - 0.72) / 0.28));
    szy = c < 0.72 ? 0 : 0.012 * Math.sin(Math.PI * (c - 0.72) / 0.28);
    hy *= 0.3; hz *= 0.3; hx = c < 0.72 ? 0 : -0.12 * Math.sin(Math.PI * (c - 0.72) / 0.28);
    ky = 0.012 * Math.abs(Math.sin(faza * TAU)); kr = 0.085 * Math.sin(faza * TAU); kp = 0.04;
    ogonS = 0.16 * Math.sin(faza * TAU); ogon = 0.06 * Math.sin(faza * TAU * 2);
    for (const i of [0, 1]) { const q = frac(faza + i * 0.5), st = 0.6;
      const kat = q < st ? mix(-0.42, 0.42, q / st) : mix(0.42, -0.42, ease((q - st) / (1 - st)));
      const unies = q < st ? 0 : Math.sin(Math.PI * (q - st) / (1 - st));
      noga[i] = kat; nogaY[i] = -0.19 * (1 - Math.cos(kat)) + unies * 0.06; stopa[i] = -kat + unies * 0.5; }
  } else if (pose === "fliegt") {
    const w = t * TAU * 3.4;
    skrz = 1; lot = 1; flap = 0.85 * Math.sin(w) + 0.12; flap2 = 0.55 * Math.sin(w - 1.1);
    ky = -0.035 * Math.sin(w); kp = 0.02; hx = 0.06 * Math.sin(w); hy *= 0.3; hz *= 0.3; szz = 0.025; ogon = 0.12 + 0.12 * Math.sin(w - 1.6); lid = 0.12;
  } else if (pose === "landet") {
    const q = clamp(u ?? t), z = 0.65, pow = 1 - ease(q / z), po = clamp((q - z) / (1 - z));
    const w = t * TAU * 3.8, ham = ease(q / 0.2) * (1 - ease((q - z + 0.2) / 0.2));
    lot = 1 - ease((q - z + 0.06) / 0.12);
    skrz = 1 - ease((po - 0.45) / 0.5); flap = (0.55 * Math.sin(w) + 0.25) * (1 - po) + 0.75 * po * (1 - po) * 2 + 0.2; flap2 = 0.4 * Math.sin(w - 1.1) * (1 - po);
    const ugiecie = q < z ? 0 : Math.sin(Math.PI * clamp(po / 0.6)) + 0.18 * Math.sin(TAU * clamp((po - 0.6) / 0.4));
    ky = pow * 0.62 - ugiecie * 0.065;
    kp = -0.45 * ham - 0.1 * (1 - po) * lot + 0.22 * ugiecie; hx = -kp * 0.7; hy *= po; hz *= po; ogon = 0.55 * ham + 0.3 * ugiecie; lid = -0.35 * ham;
    for (const i of [0, 1]) { noga[i] = -0.65 * ease(q / 0.4) * lot; nogaY[i] = pow * 0.62 + (q < z ? 0 : 0); stopa[i] = -noga[i] * 0.6; }
  } else if (pose === "drueckt") {
    const q = clamp(u ?? frac(t / 3)), par = ease(q / 0.22) * (1 - ease((q - 0.62) / 0.08)), ulga = ease((q - 0.66) / 0.14);
    const drz = par * Math.sin(t * 46) * (0.5 + 0.5 * ease(q / 0.6));
    ky = -0.055 * par - 0.012 * ulga + drz * 0.004; kp = 0.2 * par - 0.05 * ulga; kr = drz * 0.025;
    ogon = 0.85 * par - 0.18 * ulga; ogonS = drz * 0.05;
    oczy = 1 + 0.28 * par; lid = -0.55 * par + 0.62 * ulga; dziob = 0.05 * par + 0.22 * ulga;
    hx = -0.2 * par - 0.3 * ulga; hy = mix(hy, 0, Math.max(par, ulga)); hz = mix(hz, 0.22 * ulga, Math.max(par, ulga)) + drz * 0.02;
    szy = 0.022 * par; szz = -0.012 * par;
    for (const i of [0, 1]) { noga[i] = 0; nogaY[i] = 0; }
    skrz = 0;
  }

  const lotNogi = pose === "fliegt" ? 1 : 0;
  set("koerper", kp, 0, kr, 0, ky);
  set("hals", -kp * 0.35, 0, -kr * 0.5, 0, szy, szz);
  set("kopf", hx - kp * 0.4, hy, hz - kr * 0.4);
  set("schnabel", dziob);
  set("schwanz", ogon, ogonS, 0);
  for (const [i, k, e] of [[0, "l", 1], [1, "r", -1]] as const) {
    // powieka: obrót wokół lokalnej osi x oka (+ = zamykanie)
    const os = new THREE.Vector3(Math.cos(0.66), 0, -e * Math.sin(0.66));
    m.n["lid_" + k].o.quaternion.setFromAxisAngle(os, lid > 0 ? lid * 1.75 : lid * 0.7);
    m.n["lid_" + k].o.scale.setScalar(oczy); m.n["oko_" + k].o.scale.setScalar(oczy);
    // skrzydła
    const otw = skrz > 0.12;
    m.n["falt_" + k].o.visible = !otw; m.n["fluegel_" + k].o.visible = otw;
    set("falt_" + k, 0, 0, pose === "drueckt" ? e * 0.05 * Math.abs(Math.sin(t * 46)) : 0);
    const zam = 1 - ease((skrz - 0.12) / 0.88);
    m.n["fluegel_" + k].o.scale.setScalar(1.18);
    set("fluegel_" + k, 0, e * zam * 1.3, e * (flap * (1 - zam) - zam * 0.5));
    set("fluegel2_" + k, 0, e * zam * 0.6, e * flap2 * (1 - zam));
    // nogi
    const nx = lotNogi ? 1.15 : noga[i];
    set("bein_" + k, nx - kp * (lotNogi || lot > 0.5 ? 0 : 0), 0, 0, 0, lotNogi ? ky + 0.02 : nogaY[i]);
    set("fuss_" + k, lotNogi ? 0.35 : stopa[i]);
  }
  return <group position={p} rotation={[0, yaw, 0]} scale={s}><primitive object={m.g} /></group>;
};

// ───────── kropla: spada, rozpryskuje się, zostaje ─────────
const BIEL = new THREE.MeshPhysicalMaterial({ color: "#fbfaf4", roughness: 0.14, clearcoat: 1, clearcoatRoughness: 0.08, emissive: "#3a3a36" });
const KULA = new THREE.SphereGeometry(1, 32, 24);
const plamaGeo = (() => { // nieregularna, wypukła plama o promieniu ~1
  const K = 96, J = 10, v: number[] = [], ix: number[] = [];
  for (let j = 0; j <= J; j++) for (let i = 0; i < K; i++) {
    const a = (i / K) * TAU, q = j / J, brzeg = 0.78 + 0.16 * Math.sin(a * 5 + 1) + 0.12 * Math.sin(a * 9 + 2.4) + 0.22 * Math.pow(Math.max(0, Math.sin(a * 7 + 0.5)), 6);
    const r = q * brzeg, wys = Math.sqrt(Math.max(0, 1 - q * q * q * q)) * (0.11 + 0.14 * Math.max(0, 1 - q * 2)) ;
    v.push(Math.cos(a) * r, wys, Math.sin(a) * r);
  }
  for (let j = 0; j < J; j++) for (let i = 0; i < K; i++) { const a = j * K + i, b = j * K + ((i + 1) % K); ix.push(a, b, a + K, b, b + K, a + K); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.computeVertexNormals(); return g;
})();
export const KLECKS_HOEHE = 1.2, KLECKS_FALL = Math.sqrt((2 * KLECKS_HOEHE) / 9); // sekundy do uderzenia (s = 1)
export const Klecks14: React.FC<{ t: number; p?: V3; s?: number }> = ({ t, p = [0, 0, 0], s = 1 }) => {
  if (t < 0) return null;
  const q = t - KLECKS_FALL, kula = (key: string, pos: V3, sk: V3) => <mesh key={key} geometry={KULA} material={BIEL} position={pos} scale={sk} castShadow />;
  if (q < 0) { const y = KLECKS_HOEHE - 4.5 * t * t, roz = 1 + 1.1 * (t / KLECKS_FALL);
    return <group position={p} scale={s}>{kula("k", [0, y + 0.05, 0], [0.05 / Math.sqrt(roz), 0.05 * roz, 0.05 / Math.sqrt(roz)])}
      {kula("o", [0, y + 0.05 + 0.085 * roz, 0], [0.018, 0.028, 0.018])}</group>; }
  const o = ease(q / 0.16), R = 0.2 * (o + 0.12 * Math.sin(Math.PI * clamp(q / 0.3))), gr = 1 + 1.6 * Math.max(0, 1 - q / 0.25);
  return <group position={p} scale={s}>
    <mesh geometry={plamaGeo} material={BIEL} position={[0, 0.004, 0]} scale={[R + 0.03, 0.17 * gr, R + 0.03]} receiveShadow />
    {Array.from({ length: 13 }, (_, i) => { const a = i * 2.4 + los(i), d = 0.2 + 0.17 * los(i, 1), T = 0.2 + 0.14 * los(i, 2), v = clamp(q / T), r = 0.012 + 0.02 * los(i, 3);
      return kula("d" + i, [Math.cos(a) * d * v, 0.006 + 4 * v * (1 - v) * (0.06 + 0.12 * los(i, 4)), Math.sin(a) * d * v], v < 1 ? [r * 0.8, r * 0.8, r * 0.8] : [r * 1.2, r * 0.4, r * 1.2]); })}
  </group>;
};

// ───────── arkusz próbny ─────────
type K = { pose?: PozaTaube; u?: number; t?: number; yaw?: number; p: V3; l: V3; fov?: number; klecks?: number; bez?: boolean };
const cal = (yaw: number, o: Partial<K> = {}): K => ({ yaw, p: [0, 0.75, 3.4], l: [0, 0.4, 0], ...o });
export const TAUBE14: K[] = [
  ...[0, 0.75, Math.PI / 2, Math.PI * 0.8].map((y) => cal(y)),
  { yaw: 0.05, p: [0, 0.75, 1.75], l: [0.01, 0.66, 0.1] }, { yaw: 0.8, p: [0.14, 0.75, 1.75], l: [0.14, 0.66, 0.1] },
  ...[0, 0.14, 0.28, 0.4].map((u) => cal(1.3, { pose: "geht", u, p: [0, 0.6, 3.2] })),
  ...[0.0, 0.075, 0.15, 0.22].map((t, i) => cal([0.1, 0.8, 1.5, 0.8][i], { pose: "fliegt", t: t + 1, p: [0, 1.2, 5.4], l: [0, 0.45, 0] })),
  ...[0.2, 0.5, 0.74, 0.97].map((u) => cal(1.0, { pose: "landet", u, t: u * 1.1, p: [0, 1.1, 5.2], l: [0, 0.65, 0] })),
  ...[0.1, 0.45, 0.85].map((u) => cal(0.6, { pose: "drueckt", u, t: u * 3, p: [0, 0.7, 2.8] })),
  ...[0.4, 0.62, 1.6].map((klecks): K => ({ yaw: 1, p: [0, 1.7, 3.6], l: [0, 0.3, 0.1], klecks, bez: klecks < 0.45 })),
];
const Kam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.05; c.far = 60; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Taube14Probe: React.FC = () => {
  const f = useCurrentFrame(), [da, setDa] = useState(false), [h] = useState(() => delayRender("Taube", { timeoutInMilliseconds: 110000 }));
  useEffect(() => { ladeTaube().then(() => { setDa(true); requestAnimationFrame(() => continueRender(h)); }); }, [h]);
  const k = TAUBE14[Math.min(f, TAUBE14.length - 1)], bg = "#bcd6e6";
  return <AbsoluteFill style={{ background: bg }}>{da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 30, near: 0.05, far: 60 }}>
    <color attach="background" args={[bg]} /><Kam p={k.p} l={k.l} fov={k.fov ?? 27} /><Umgebung k={0.12} /><Licht14 />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} /><meshStandardMaterial color="#b9ad9c" roughness={0.9} /></mesh>
    <Taube14 key={"t" + f} t={k.t ?? 0.2} yaw={k.yaw} pose={k.pose} u={k.u} p={k.klecks !== undefined ? [-0.22, k.bez ? 0.95 : 0, -0.25] : [0, 0, 0]} />
    {k.klecks !== undefined && <Klecks14 t={k.klecks} p={[0.2, 0, 0.2]} />}
    <Fx focus={null} {...FX14} /></ThreeCanvas>}</AbsoluteFill>;
};
