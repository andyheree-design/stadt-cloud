// E14 „Wir leben auf Montes Kappe”: układ ujęć jak w filmie-wzorze (folgen/entwuerfe/e14_wzor.md). Na razie pierwsze 10 s (podgląd); czasy lektora szacowane, dopóki nie ma nagrania.
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { createPortal, useFrame, useThree } from "@react-three/fiber";
import { fontsReady } from "./fonts";
import { CAST, R6, R6Look, R6Pose } from "./R6";
import { figurDa, ladeModelle } from "./Modell12";
import { Fx } from "./Fx";
import { CaptionVorbild, gruppen } from "./Caption";
import { Umgebung } from "./Pbr11";
import { FX14, Held14, heldInfo, ladeHeld, Licht14, Lippen14, lippenBei } from "./Held14";
import { AUSSEN14, Himmel14, ladeGlb, ladeOrt, Glb14, Ort14, Ort14Name, Sonne14 } from "./Ort14";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
import TL from "../../../public/stadt/e14v/timeline.json";

type V3 = [number, number, number]; type K14 = { p: V3; l: V3; fov: number };
export const STADT_E14_FRAMES = TL.frames;
const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), weich = (x: number) => { const k = klemm(x); return k * k * (3 - 2 * k); }, aus3 = (x: number) => 1 - (1 - klemm(x)) ** 3, mix = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const fahrt = (a: K14, b: K14, k: number): K14 => ({ p: mix(a.p, b.p, k), l: mix(a.l, b.l, k), fov: a.fov + (b.fov - a.fov) * k });

/** miasto na czapce: domki z Blendera na daszku i na denku; przód zostaje wolny, bo tam jest znak */
const HAEUSER = ["baecker", "barber", "blumen", "nagel", "spaeti", "wohn1"].map((n) => `stadt/w12/haus_${n}.glb`);
export const KappenStadt: React.FC<{ dateien: string[] }> = ({ dateien }) => { const I = heldInfo(), D = I.denko as number, n = dateien.length;
  return <>{(I.schirm as V3[]).filter((q) => Math.abs(q[0]) > 0.05).map((q, i) => <Glb14 key={"s" + i} url={dateien[i % n]} p={[q[0] * 0.92, q[1] - D - 0.003, q[2] - 0.035]} r={[0, q[0] * 1.6, 0]} s={0.0092 + 0.0012 * (i % 3)} />)}
    {[...Array(11)].map((_, i) => { const a = 0.95 + (i / 10) * (2 * Math.PI - 1.9), R = 0.215; return <Glb14 key={"k" + i} url={dateien[(i * 3 + 1) % n]} p={[R * Math.sin(a), -0.078, -0.02 + R * Math.cos(a)]} r={[0, a, 0]} s={0.0125 + 0.0015 * ((i * 7) % 3)} />; })}
    {[...Array(5)].map((_, i) => { const a = (i / 5) * Math.PI * 2 + 0.3, R = 0.09; return <Glb14 key={"o" + i} url={dateien[(i * 2) % n]} p={[R * Math.sin(a), -0.016, -0.02 + R * Math.cos(a)]} r={[0, a, 0]} s={0.0125 + 0.002 * (i % 2)} />; })}</>; };

/** Monte „na żywo”: osobna scena renderowana do tekstury ekranu (liniowo; sRGB robi dopiero Fx) */
const Schirm14: React.FC<{ p: V3; b: number; h: number; children: React.ReactNode }> = ({ p, b, h, children }) => {
  const { sz, cam, rt } = useMemo(() => { const sz = new THREE.Scene(); sz.background = new THREE.Color("#3a2a86"); const cam = new THREE.PerspectiveCamera(33, b / h, 0.1, 30); cam.position.set(0, 1.22, 2.85); cam.lookAt(0, 1.17, 0); const rt = new THREE.WebGLRenderTarget(720, Math.round((720 * h) / b), { type: THREE.HalfFloatType, samples: 4 }); return { sz, cam, rt }; }, [b, h]);
  useFrame(({ gl }) => { const alt = gl.getRenderTarget(); gl.setRenderTarget(rt); gl.clear(); gl.render(sz, cam); gl.setRenderTarget(alt); }, -1); useEffect(() => () => rt.dispose(), [rt]);
  return <>{createPortal(<><Umgebung k={0.12} /><Licht14 />{children}</>, sz)}<mesh position={p}><planeGeometry args={[b, h]} /><meshBasicMaterial map={rt.texture} toneMapped={false} /></mesh></>; };
/** tło transmisji jak we wzorze: fioletowe studio z neonami */
const Studio: React.FC = () => <><mesh position={[0, 1.4, -1.6]}><planeGeometry args={[7, 6]} /><meshStandardMaterial color="#4a35a8" roughness={0.8} /></mesh>{[-0.72, -0.56, 0.56, 0.72].map((x, i) => <mesh key={x} position={[x, 1.4, -1.5]} rotation={[0, 0, i < 2 ? 0.1 : -0.1]}><boxGeometry args={[0.07, 4.2, 0.04]} /><meshBasicMaterial color={i % 3 ? "#ff3fae" : "#3fd8ff"} toneMapped={false} /></mesh>)}<mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[8, 8]} /><meshStandardMaterial color="#2a1f66" roughness={0.5} /></mesh></>;

/** główna postać serii to zawsze Ben (B-102), także gdy wzór ma własnego chłopaka */
const BEN = () => { if (!CAST.ben?.eigen || !figurDa()) throw new Error("B-102: nowy Ben niewczytany (ladeModelle)"); return CAST.ben; };
type Junge = { p: V3; rotY?: number; s?: number; pose: R6Pose; face?: R6Look["face"] };
type Szene = { ort: Ort14Name; k: (t: number, u: number) => K14; junge?: (t: number, u: number) => Junge; bewege?: (t: number, u: number) => Record<string, { p?: V3; r?: V3 }>; weg?: string[]; R?: number; c?: V3; extra?: (t: number, K: Record<string, Lippen14>, f: number) => React.ReactNode };
const zeile = (key: string) => { const l = TL.lines.find((x) => x.key === key); if (!l) throw new Error("brak kwestii " + key); return l; };
const spricht = (f: number) => TL.lines.some((l) => l.art === "lektor" && l.words.some((w) => f >= w.s && f < w.e)), mundLektor = (f: number) => (spricht(f) ? Math.round(1.5 + 1.5 * Math.sin(f * 0.75)) : undefined);
const MONTE_BLICK: [number, [number, number]][] = [[0, [0, 0.03]], [1.15, [-0.34, 0]], [1.5, [0, 0.02]], [3.1, [0.3, 0.04]], [3.4, [0, 0.02]]];
const monteLive = (K: Record<string, Lippen14>, f: number) => { const t = (f - zeile("frueher").s) / 60; return <Held14 pose={[[0, "ruhe"], [0.12, "zeig"], [1.3, "offen"]]} mimik={[[0, "neutral"], [0.3, "wach"], [1.4, "neutral"], [3.3, "grins"]]} blick={MONTE_BLICK} mund={lippenBei(K.frueher, t)} t={t} />; };
/** hook: 0,45 s brzeg daszka z domkami i oko pod nim, potem 0,5 s odjazdu z mocnym hamowaniem do całej figurki */
const HOOK = (t: number): K14 => { const u = aus3((t - 0.45) / 0.5), d = Math.exp(Math.log(0.66) + (Math.log(4.15) - Math.log(0.66)) * u) * (1 - 0.03 * Math.max(0, t - 0.95)), l: V3 = [0.09 * (1 - u), 1.525 + (1.02 - 1.525) * u, 0.4 * (1 - u)]; return { l, p: [l[0] + 0.05 * (1 - u), l[1] - 0.02 * (1 - u) + 0.06 * u, l[2] + d], fov: 30 }; };
const SCHIRM: V3 = [0.445, 2.95, -2.165];
const SZENEN: Record<string, Szene> = {
  wiese: { ort: "wiese14", R: 13, c: [0, 2, -3], k: (_, u) => fahrt({ p: [0, 1.4, 5.0], l: [0, 2.35, -4], fov: 50 }, { p: [0, 1.4, 4.85], l: [0, 2.35, -4], fov: 50 }, u), junge: (t) => ({ p: [0, 0, 0.9], s: 1.45, pose: { seit: 1.25 + 0.3 * Math.sin(t * 2 * Math.PI * 2 + 1.2), kopf: [0, 0.1 * Math.sin(t * 5)] } }) },
  kappe: { ort: "buehne14", k: (t) => HOOK(t), extra: (t, K, f) => <Held14 pose={[[0, "ruhe"], [0.93, "zeig"]]} mimik={[[0, "neutral"], [0.9, "skepsis"], [1.95, "grins"]]} blinzel={[0.13, 1.4, 2.1]} blick={[[0, [0, 0.05]], [1.25, [-0.38, 0]], [1.55, [0, 0]]]} leben={klemm((t - 0.4) / 0.5)} t={t} mund={lippenBei(K.wer_redet, (f - zeile("wer").s) / 60)} aufKappe={<KappenStadt dateien={HAEUSER} />} /> },
  brief: { ort: "bart14", weg: ["schaum"], R: 9, c: [0, 2, -1], bewege: () => ({ brief: { p: [-1.6, 0.25, 2.3], r: [0, -0.12, 0] } }), k: (_, u) => fahrt({ p: [0.12, 1.45, 5.3], l: [0.1, 1.75, -2], fov: 45 }, { p: [0.12, 1.45, 5.05], l: [0.1, 1.75, -2], fov: 45 }, u), junge: (t) => ({ p: [-0.36, 0, 1.5], s: 1.5, rotY: 0.3, face: "sad", pose: { point: weich((t - 0.25) / 0.2), kopf: [0.05, 0.35] } }) },
  schaum: { ort: "bart14", R: 9, c: [0, 1, 0], bewege: (t) => ({ schaum: { p: [0, -1.3 + 1.45 * aus3(t / 0.75), 0.3 + 2.1 * aus3(t / 0.85)] } }), k: (_, u) => fahrt({ p: [1.5, 4.6, 6.6], l: [0, 1.0, -1.6], fov: 50 }, { p: [1.5, 4.4, 6.9], l: [0, 0.9, -1.2], fov: 50 }, u), junge: (t) => ({ p: [0.35, 0, 0.5 + 2.6 * t], s: 1.5, face: "shock", pose: { walk: 1, walkSpeed: 3, armsUp: 0.8 } }) },
  live: { ort: "live14", weg: ["bildschirm"], R: 10, c: [0, 2.5, -1], k: (_, u) => fahrt({ p: [-0.35, 1.7, 5.6], l: [0.3, 2.62, -2.2], fov: 48 }, { p: [-0.33, 1.72, 5.35], l: [0.32, 2.64, -2.2], fov: 48 }, u), junge: () => ({ p: [-0.78, 0, 1.5], s: 1.5, rotY: 1.0, pose: { kopf: [-0.25, 0.55] } }), extra: (_, K, f) => <Schirm14 p={SCHIRM} b={2.25} h={4}><Studio />{monteLive(K, f)}</Schirm14> },
  live_nah: { ort: "live14", weg: ["bildschirm"], R: 8, c: [0.4, 3, -2], k: (_, u) => fahrt({ p: [0.45, 2.75, 2.75], l: [0.45, 3.0, -2.2], fov: 42 }, { p: [0.45, 2.8, 2.45], l: [0.45, 3.02, -2.2], fov: 42 }, u), extra: (_, K, f) => <Schirm14 p={SCHIRM} b={2.25} h={4}><Studio />{monteLive(K, f)}</Schirm14> },
  warum: { ort: "live14", weg: ["bildschirm"], R: 8, c: [0, 2, 0], k: (_, u) => fahrt({ p: [0.1, 1.5, 4.9], l: [-0.1, 2.0, -2], fov: 42 }, { p: [0.08, 1.5, 4.75], l: [-0.1, 2.0, -2], fov: 42 }, u), junge: (t) => ({ p: [-0.42, 0, 1.7], s: 1.5, rotY: 0.55, pose: { seit: 0.5 + 0.35 * weich(t / 0.2), kopf: [-0.1, 0.2] } }), extra: (_, K, f) => <Schirm14 p={SCHIRM} b={2.25} h={4}><Studio />{monteLive(K, f)}</Schirm14> },
  laden: { ort: "laden14", R: 3, k: (_, u) => fahrt({ p: [0, 1.35, 5.0], l: [0, 1.36, 0], fov: 30 }, { p: [0, 1.36, 4.75], l: [0, 1.38, 0], fov: 30 }, u), bewege: (t) => ({ stufe1: { p: [0, -3 * (1 - aus3((t - 1.4) / 0.25)), 0] } }), weg: ["stufe2", "stufe3"], extra: (_, K, f) => { const t = (f - zeile("braucht").s) / 60; return <Held14 pose={[[0, "ruhe"], [0.2, "breit"], [1.6, "zeig"]]} mimik={[[0, "wach"], [1.5, "skepsis"], [2.1, "grins"]]} blick={[[0, [0, 0.02]], [0.5, [0.35, 0.08]], [0.95, [-0.35, 0.08]], [1.45, [0, 0.02]]]} mund={lippenBei(K.braucht_man, t)} t={t} />; } },
};
const Kam: React.FC<K14> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.05; c.far = 260; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
const GRUPPEN = gruppen(TL.lines as any), KLIPS = ["wer_redet", "frueher", "braucht_man"];

export const StadtE14: React.FC = () => { const f = useCurrentFrame(), [K, setK] = useState<Record<string, Lippen14> | null>(null), [h] = useState(() => delayRender("Monte i miejsca", { timeoutInMilliseconds: 240000 })), [orte, setOrte] = useState<ReadonlySet<string>>(() => new Set());
  const shots = TL.shots, sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SZENEN[sh.id]; if (!S) throw new Error("ujęcie niegotowe: " + sh.id);
  useEffect(() => { Promise.all([ladeHeld(), Promise.all([fontsReady(), ladeModelle()]), ...HAEUSER.map(ladeGlb), ...KLIPS.map((n) => fetch(staticFile(`stadt/w14/lippen/${n}.json`)).then((r) => r.json()))]).then((x) => setK(Object.fromEntries(KLIPS.map((n, i) => [n, x[2 + HAEUSER.length + i] as Lippen14])))); }, []);
  // miejsca następnych 4 s z góry i wstrzymanie w layoutEffect: inaczej przy każdej zmianie miejsca 4 puste klatki (29.12)
  useLayoutEffect(() => { const n = [...new Set(shots.filter((s) => s.e > f - 5 && s.s < f + 240).map((s) => SZENEN[s.id].ort))].filter((o) => !orte.has(o)); if (!n.length) return; const q = delayRender("miejsca " + n.join(), { timeoutInMilliseconds: 240000 }); Promise.all(n.map(ladeOrt)).then(() => { setOrte((a) => new Set([...a, ...n])); requestAnimationFrame(() => continueRender(q)); }); }, [S.ort]); useEffect(() => { if (K) continueRender(h); }, [K, h]);
  const t = (f - sh.s) / 60, u = (f - sh.s) / (sh.e - sh.s), k = S.k(t, u), aussen = AUSSEN14.has(S.ort), j = S.junge?.(t, u), da = K && orte.has(S.ort), B = TL.blitz as number[], weiss = 0.3 * /* B-49: pełna biel = mignięcie 232 z 255 */ Math.max(0, ...B.map((b) => (f < b ? klemm(1 - (b - f) / 6) : klemm(1 - (f - b) / 12))));
  return <AbsoluteFill style={{ background: "#8cc6f2" }}>
    {da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, preserveDrawingBuffer: true }} camera={{ fov: 30, near: 0.05, far: 260 }}><color attach="background" args={["#cfe8fb"]} /><Kam {...k} /><Umgebung k={aussen ? 0.25 : 0.3} />
      {aussen ? <><Himmel14 /><Sonne14 c={S.c} R={S.R} /></> : <Licht14 c={[0, 1.2, 0]} R={2.6} />}
      <Ort14 key={S.ort} n={S.ort} weg={S.weg} bewege={S.bewege?.(t, u)} />
      {j && <R6 look={{ ...BEN(), face: j.face ?? "happy" }} t={f / 60} position={j.p} rotY={j.rotY ?? 0} scale={j.s ?? 1} pose={{ ...j.pose, mouth: mundLektor(f), blink: (f / 60) % 2.3 < 0.1 }} />}
      <React.Fragment key={sh.id}>{S.extra?.(t, K, f)}</React.Fragment>
      <Fx focus={null} {...FX14} /></ThreeCanvas>}
    {weiss > 0 && <AbsoluteFill style={{ background: "#fff", opacity: weiss }} />}
    <CaptionVorbild g={GRUPPEN} y={0.78} />
    {(TL as any).audio ? <Audio src={staticFile((TL as any).audio)} /> : null}
  </AbsoluteFill>; };
