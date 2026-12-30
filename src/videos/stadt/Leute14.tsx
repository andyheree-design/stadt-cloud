// E14: mieszkańcy czapki Montego i ta sama gromada na ulicy. Wszystko to czysta funkcja t.
// Integracja: przed renderem poczekać na ladeLeute14() (auta z Blendera + części figur).
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { CAST, R6, R6Look, R6Pose } from "./R6";
import { ladeModelle } from "./Modell12";
import { Fx } from "./Fx";
import { Umgebung } from "./Pbr11";
import { FX14, Held14, ladeHeld, Licht14 } from "./Held14";
import { Himmel14, ladeGlb, ladeOrt, Glb14, Ort14, Sonne14 } from "./Ort14";
import { KappenStadt } from "./StadtE14";
import HM from "./leute14_hoehe.json";

type V3 = [number, number, number]; type XZ = [number, number];
const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const AUTO = "stadt/m12/auto.glb";
export const ladeLeute14 = () => Promise.all([ladeModelle(), ladeGlb(AUTO)]);

/** wysokość powierzchni czapki (układ aufKappe): siatka zmierzona promieniem na prawdziwym modelu monte_kopf.glb */
const H = HM.H as (number | null)[][];
export const hoeheKappe = (x: number, z: number) => {
  const u = (x - HM.x0) / HM.d, v = (z - HM.z0) / HM.d, i = Math.floor(u), k = Math.floor(v); let s = 0, w = 0;
  for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const h = H[k + b]?.[i + a]; if (h == null) continue; const g = (a ? u - i : 1 - u + i) * (b ? v - k : 1 - v + k) + 1e-6; s += h * g; w += g; }
  if (!w) throw new Error(`Leute14: (${x.toFixed(3)}, ${z.toFixed(3)}) poza czapką`); return s / w;
};
const boden = (x: number, z: number) => Math.max(hoeheKappe(x, z), (hoeheKappe(x - .004, z) + hoeheKappe(x + .004, z)) / 2, (hoeheKappe(x, z - .004) + hoeheKappe(x, z + .004)) / 2);

// ---------- ludzie ----------
type Art = "lauf" | "wink" | "paket" | "waesche" | "gucken" | "kind";
export type Mensch = { at: (t: number) => XZ; s: number; wer: number; art: Art; phi: number; dreh?: number };
const tau = Math.PI * 2;
/** pętla po elipsie z nierównym tempem; w = rad/s (znak = kierunek) */
const oval = (cx: number, cz: number, rx: number, rz: number, w: number, phi: number) => (t: number): XZ => { const a = phi + w * t + 0.3 * Math.sin(0.9 * t + phi * 3); return [cx + rx * Math.sin(a), cz + rz * Math.cos(a)]; };
const steht = (x: number, z: number) => (): XZ => [x, z];

/** kolejność = bliskość kamery: pierwsze cztery dostają modele hd */
export const KAPPE_LEUTE: Mensch[] = [
  { art: "gucken", at: steht(.136, .614), s: .0205, wer: 4, phi: .3, dreh: .1 },
  { art: "wink", at: steht(-.118, .612), s: .0205, wer: 0, phi: 1.7, dreh: -.15 },
  { art: "paket", at: oval(.116, .581, .025, .012, 1.25, .4), s: .0205, wer: 6, phi: 2.2 },
  { art: "lauf", at: oval(-.142, .56, .024, .032, -1.6, 2.4), s: .0205, wer: 1, phi: .9 },
  { art: "kind", at: oval(-.116, .508, .046, .009, 2.3, 0), s: .0150, wer: 2, phi: .2 },
  { art: "kind", at: oval(-.116, .508, .046, .009, 2.3, -1.9), s: .0138, wer: 5, phi: 2.9 },
  { art: "waesche", at: steht(-.098, .243), s: .0205, wer: 7, phi: 1.1, dreh: 0 },
  { art: "lauf", at: oval(.078, .238, .045, .044, 1.15, 1), s: .0205, wer: 3, phi: 4.1 },
  { art: "lauf", at: oval(-.048, .185, .055, .016, -1.35, 4), s: .0200, wer: 9, phi: 5.2 },
  { art: "paket", at: oval(.01, .325, .095, .022, .72, 2.5), s: .0205, wer: 10, phi: 3.3 },
  { art: "wink", at: steht(.135, .178), s: .0195, wer: 8, phi: 4.6, dreh: .45 },
  ...([[.152, .34, .5, 0], [.152, .29, 2.9, 11], [.109, -.62, 4.4, 2], [.109, -.52, 1.4, 5]] as const).map(([r, w, phi, wer], i): Mensch => ({ art: "lauf", at: oval(0, -.02, r, r, w, phi), s: .0195, wer, phi: i * 1.3 })),
];

const KLEIDER = ["#f06aa7", "#7cc3f5", "#f5a623", "#3cba54", "#8b5cf6", "#ff5a3d", "#ffd21f", "#23c4b0", "#e63946", "#f4f4f4", "#2f6fe0", "#b88ad6"];
const BASIS = ["extra1", "extra2", "extra3", "kevin", "lena", "tourist", "post", "oma", "murat", "ich", "lehrerin", "mayor"];
const look = (wer: number, hd: boolean, face: R6Look["face"]): R6Look => ({ ...CAST[BASIS[wer % BASIS.length]], shirt: KLEIDER[wer % KLEIDER.length], jacket: undefined, print: undefined, face, hd });

/** chód z drogi (jak gang() w StadtE14): kierunek, rozmach i faza kroku z prawdziwej prędkości */
const gehen = (at: (t: number) => XZ, s: number, t: number) => {
  const v = (x: number) => { const a = at(x - .02), b = at(x + .02); return [(b[0] - a[0]) / .04, (b[1] - a[1]) / .04]; };
  const tempo = (x: number) => Math.hypot(...(v(x) as XZ)) / s, schritt = (q: number) => .75 + 1.35 * klemm(q / 1.5);
  let z = 0; const dt = 1 / 60; for (let x = 0; x < t; x += dt) { const q = tempo(x); z += q / schritt(q) * Math.min(dt, t - x); }
  const [vx, vz] = v(t), q = tempo(t);
  return { richtung: Math.atan2(vx, vz), walk: klemm(q / 1.2), strecke: z, tempo: q };
};
const Paket: React.FC<{ farbe: string }> = ({ farbe }) => <group position={[0, .6, .33]}><mesh castShadow><boxGeometry args={[.42, .3, .3]} /><meshStandardMaterial color={farbe} roughness={.8} /></mesh><mesh><boxGeometry args={[.07, .305, .305]} /><meshStandardMaterial color="#e9dcc0" roughness={.6} /></mesh></group>;

const Person: React.FC<{ m: Mensch; t: number; y: number; p: XZ; g: ReturnType<typeof gehen>; hd: boolean; panik?: number; steh?: number }> = ({ m, t, y, p, g, hd, panik = 0, steh }) => {
  const T = t + m.phi, k = 1 - panik, rot = g.tempo > .15 ? g.richtung : (steh ?? m.dreh ?? 0);
  let pose: R6Pose = { walk: g.walk, strecke: g.strecke + m.phi / tau }, zeit = T, face: R6Look["face"] = (["happy", "smile", "grin"] as const)[m.wer % 3];
  if (m.art === "wink") pose = { ...pose, wave: k, kopf: [-.08, .2 * Math.sin(1.7 * T)] };
  if (m.art === "gucken") pose = { ...pose, lean: .34 + .07 * Math.sin(1.3 * T), kopf: [.38, .35 * Math.sin(.8 * T)] };
  if (m.art === "waesche") { const a = .5 + .5 * Math.sin(3.1 * T); pose = { ...pose, armsUp: .62 + .3 * a, lean: .05 * a, kopf: [-.15, .15 * Math.sin(1.1 * T)] }; }
  if (m.art === "kind") pose = { ...pose, armsUp: m.wer === 5 ? .28 : 0, lean: .14, point: m.wer === 5 ? .7 : 0 };
  if (m.art === "paket" && !panik) { pose = { ...pose, six7: 1 }; zeit = 0; }
  if (m.art === "lauf") pose = { ...pose, kopf: [0, .25 * Math.sin(1.4 * T)] };
  if (panik > 0) { pose = { ...pose, armsUp: Math.max(pose.armsUp ?? 0, panik * (.92 + .08 * Math.sin(11 * T))), wave: (pose.wave ?? 0) * k, lean: .14 * panik, kopf: [-.1 * panik, .45 * panik * Math.sin(6 * T)] }; if (panik > .4) face = "shock"; }
  return <group position={[p[0], y, p[1]]} rotation={[0, rot, 0]} scale={m.s}>
    <R6 look={look(m.wer, hd, face)} pose={pose} t={zeit} />
    {m.art === "paket" && panik < .4 && <Paket farbe={m.wer % 2 ? "#b9854e" : "#d9534f"} />}
  </group>;
};

// ---------- rzeczy na czapce ----------
const AutoK: React.FC<{ farbe: string; a: number; richtung: number }> = ({ farbe, a, richtung }) => {
  const [g, setG] = useState<THREE.Group | null>(null);
  useEffect(() => { if (!g) return; const F: Record<string, string> = { chrom: "#cfd6dd", gummi: "#141414", lack: farbe, leucht: "#fff2b0", papier: "#eeeeee", plastik: "#26262b", scheibe: "#24344f", stoff: "#33333a" };
    g.traverse((o) => { const e = o as THREE.Mesh; if (e.isMesh) e.material = new THREE.MeshStandardMaterial({ color: F[e.name] ?? farbe, roughness: e.name === "lack" ? .3 : .6 }); }); }, [g, farbe]);
  const R = .135, x = R * Math.sin(a), z = -.02 + R * Math.cos(a), e = .012;
  const n = new THREE.Vector3((hoeheKappe(x - e, z) - hoeheKappe(x + e, z)) / (2 * e), 1, (hoeheKappe(x, z - e) - hoeheKappe(x, z + e)) / (2 * e)).normalize();
  const f = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a)).multiplyScalar(richtung); f.addScaledVector(n, -f.dot(n)).normalize();
  const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(f, n, f.clone().cross(n)));
  return <group position={[x, hoeheKappe(x, z) + .0008, z]} quaternion={q} scale={.022}><group ref={setG}><Glb14 url={AUTO} /></group></group>;
};
const Stab: React.FC<{ a: V3; b: V3; r: number; farbe: string }> = ({ a, b, r, farbe }) => { const A = new THREE.Vector3(...a), d = new THREE.Vector3(...b).sub(A), m = A.clone().addScaledVector(d, .5);
  return <mesh castShadow position={m} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize())}><cylinderGeometry args={[r, r, d.length(), 8]} /><meshStandardMaterial color={farbe} roughness={.7} /></mesh>; };
const Leine: React.FC<{ t: number }> = ({ t }) => { const A: XZ = [-.14, .256], B: XZ = [-.056, .262], ya = boden(...A), yb = boden(...B), hA: V3 = [A[0], ya + .03, A[1]], hB: V3 = [B[0], yb + .03, B[1]];
  return <><Stab a={[A[0], ya - .003, A[1]]} b={hA} r={.0012} farbe="#8a5a32" /><Stab a={[B[0], yb - .003, B[1]]} b={hB} r={.0012} farbe="#8a5a32" /><Stab a={hA} b={hB} r={.00035} farbe="#f4f4f4" />
    {["#ff5a3d", "#f4f4f4", "#2f6fe0", "#ffd21f"].map((c, i) => { const u = .14 + i * .24; return <group key={i} position={[hA[0] + (hB[0] - hA[0]) * u, hA[1] + (hB[1] - hA[1]) * u, hA[2] + (hB[2] - hA[2]) * u]} rotation={[.22 * Math.sin(3.3 * t + i * 1.7), 0, 0]}><mesh castShadow position={[0, -.0065, 0]}><boxGeometry args={[.013, .012 + .002 * (i % 2), .0008]} /><meshStandardMaterial color={c} roughness={.9} /></mesh></group>; })}</>; };
/** komin na piekarni (przedni domek na denku z KappenStadt: a = 0,3, R = 0,09, skala 0,0125) */
const Rauch: React.FC<{ t: number }> = ({ t }) => { const x = .033, z = .048, y = -.016 + 8.12 * .0125;
  return <><Stab a={[x, y - .03, z]} b={[x, y + .008, z]} r={.005} farbe="#9c4a3a" />
    {[...Array(7)].map((_, i) => { const a = (((t * .55 + i / 7) % 1) + 1) % 1; return <mesh key={i} position={[x + .022 * a * a + .003 * Math.sin(i * 4 + a * 5), y + .012 + .06 * a, z + .003 * Math.cos(i * 3)]} scale={(.004 + .009 * a) * klemm((1 - a) * 3)}><sphereGeometry args={[1, 12, 9]} /><meshStandardMaterial color="#e8e6ee" transparent opacity={.75 * (1 - a)} depthWrite={false} /></mesh>; })}</>; };

export const LeuteKappe: React.FC<{ t: number }> = ({ t }) => <group>
  {KAPPE_LEUTE.map((m, i) => { const p = m.at(t); return <Person key={i} m={m} t={t} p={p} y={boden(p[0], p[1])} g={gehen(m.at, m.s, t)} hd={i < 4} />; })}
  {([["#e63946", 0], ["#ffd21f", tau / 3], ["#2f9fe0", 2 * tau / 3]] as const).map(([c, a0]) => <AutoK key={c} farbe={c} a={a0 + .55 * t} richtung={1} />)}
  <Leine t={t} /><Rauch t={t} />
</group>;

// ---------- ulica ----------
const S = 1.4;
type Strasse = Mensch & { flucht: (t: number) => XZ };
const mensch = (art: Art, x: number, z: number, rx: number, rz: number, w: number, wer: number, s = S): Strasse => ({
  art, s, wer, phi: wer * 1.37 + z * .21, dreh: x < 0 ? 1.1 : -1.1, at: w ? oval(x, z, rx, rz, w, wer * 2.1) : steht(x, z),
  flucht: oval(x, z, Math.abs(x) < 2.1 ? .03 : .15, .55, (wer % 2 ? -1 : 1) * (2.3 + .17 * (wer % 5)), wer * 1.9),
});
/** środek pasa wolny; od |x| = 2,5 stoją zaparkowane auta (po prawej za z = −6,5 ciężarówka), więc tam ludzie idą przy |x| ≈ 1,97 */
export const STRASSE_LEUTE: Strasse[] = [
  mensch("wink", -2.6, .6, 0, .5, 0, 0), mensch("paket", 2.4, -.1, .1, .8, 1.25, 6), mensch("lauf", -2.2, -1.2, .12, .8, -1.5, 1), mensch("wink", 3.1, -1.5, 0, .4, 0, 4),
  mensch("lauf", 2.3, -3, .12, .9, -2.2, 3), mensch("kind", 3.3, -3.6, .25, .6, 2.7, 2, 1.0), mensch("lauf", -1.96, -4.2, .03, 1.2, 1.9, 9),
  mensch("paket", -1.98, -7, .03, 1.1, -.95, 10), mensch("lauf", 2.6, -5.3, .2, .7, 1.6, 7), mensch("wink", -2, -9.2, 0, .5, 0, 8),
  mensch("lauf", -1.96, -11.1, .03, .9, 1.7, 11), mensch("kind", 3.2, 1.5, .2, .5, -2.6, 5, 1.05),
];
export const LeuteStrasse: React.FC<{ t: number; panik?: number }> = ({ t, panik = 0 }) => { const k = klemm(panik);
  return <group>{STRASSE_LEUTE.map((m, i) => { const at = k > 0 ? (x: number): XZ => { const a = m.at(x), b = m.flucht(x); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; } : m.at;
    const g = gehen(m.at, m.s, t); let q = g; if (k > 0) { const f = gehen(at, m.s, t); q = { ...f, strecke: g.strecke + k * t * .9 }; }
    return <Person key={i} m={m} t={t} p={at(t)} y={0} g={q} hd={i < 4} panik={k} />; })}</group>; };

// ---------- próba ----------
const HAEUSER = ["baecker", "barber", "blumen", "nagel", "spaeti", "wohn1"].map((n) => `stadt/w12/haus_${n}.glb`);
const Kam: React.FC<{ p: V3; l: V3; fov: number; near: number }> = ({ p, l, fov, near }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = near; c.far = 260; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Leute14Probe: React.FC = () => {
  const f = useCurrentFrame(), kappe = f < 120, t = (kappe ? f : f - 120) / 60, [da, setDa] = useState(-1), [h] = useState(() => delayRender("leute", { timeoutInMilliseconds: 240000 }));
  useEffect(() => { Promise.all([ladeHeld(), ladeLeute14(), ladeOrt("buehne14"), ladeOrt("strasse14"), ...HAEUSER.map(ladeGlb)]).then(() => setDa(f)); }, [f]); useEffect(() => { if (da === f) continueRender(h); }, [da, f, h]);
  const k: { p: V3; l: V3; fov: number } = f < 48 ? { p: [.35, 2.45, 2.05], l: [0, 1.66, .28], fov: 30 } : f < 84 ? { p: [-.2, 1.87, 1.12], l: [-.06, 1.585, .53], fov: 26 } : f < 120 ? { p: [.85, 1.8, 1], l: [.05, 1.62, .4], fov: 30 } : f < 180 ? { p: [.4, 3.4, 8.6], l: [0, .6, -3], fov: 50 } : { p: [-.3, 2.8, 7.6], l: [0, .6, -2.5], fov: 54 };
  const d = Math.hypot(k.p[0] - k.l[0], k.p[1] - k.l[1], k.p[2] - k.l[2]);
  return <AbsoluteFill style={{ background: "#bcd6e6" }}>{da === f && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 30, near: .1, far: 260 }}><color attach="background" args={["#cfe8fb"]} /><Kam {...k} near={kappe ? .12 * d : .1} /><Umgebung k={kappe ? .3 : .25} />
    {kappe ? <><Licht14 c={[0, 1.5, .2]} R={1} /><Ort14 n="buehne14" /><Held14 pose="ruhe" t={t} aufKappe={<><KappenStadt dateien={HAEUSER} /><LeuteKappe t={t} /></>} /></>
      : <><Himmel14 /><Sonne14 c={[0, 3, -5]} R={18} /><Ort14 n="strasse14" /><LeuteStrasse t={t} panik={klemm((f - 180) / 24)} /></>}
    <Fx focus={null} {...FX14} aoRadius={kappe ? .02 : .25} /></ThreeCanvas>}</AbsoluteFill>; };
