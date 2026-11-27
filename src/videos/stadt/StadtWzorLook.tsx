// Test wyglądu 1:1 ze wzorem „Roblox story / In this town”: przelot nad aleją z wieżowcami (wysoko → w dół),
// potem ujęcia w lokacjach (zbliżenie / z góry / z boku), 3 postacie BLOCK_CAST, rekwizyty dosłowne, napisy wzoru.
// Bez audio. Render tylko w chmurze (lokalnie wyłącznie still --scale=0.5).
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { R6, BLOCK_CAST, R6Pose, R6Look } from "./R6";
import { Fx, FX_WZOR } from "./Fx";
import { CaptionWzor, Word } from "./Caption";
import { fontsReady } from "./fonts";
import { LOCATIONS, LocCam, V3, LavaFloor, Giant, Mammoth, Phone } from "./Locations";

const ease = (u: number) => u * u * (3 - 2 * u);
type Shot = { loc: string; cam: keyof typeof LOCATIONS["avenue"]["cams"] | LocCam; d: number; l2?: V3; acts?: { c: string; x: number; z?: number; r?: number; pose?: R6Pose; face?: any }[];
  props?: (t: number) => React.ReactNode; words: string };
const SHOTS: Shot[] = [
  { loc: "avenue", cam: "wide", d: 150, l2: [0, 3, -34], words: "In dieser Stadt passiert jeden Tag etwas Verrücktes" },
  { loc: "avenue", cam: { p: [0.3, 2.35, -3.4], l: [0, 1.4, -10], fov: 52 }, d: 90, acts: [{ c: "schueler", x: -0.75, r: 0.25, face: "shock", pose: { armsUp: 1 } }, { c: "babcia", x: 0, face: "happy", pose: { wave: 1 } }, { c: "polizist", x: 0.75, r: -0.25, face: "angry", pose: { point: 1 } }],
    props: (t) => <Giant p={[0.3, 0, -24]} t={t} s={1.5} ry={-0.1} />, words: "Heute kam ein RIESE in die Stadt" },
  { loc: "classroom", cam: { p: [0.35, 2.0, 0.7], l: [0.05, 0.85, -2.4], fov: 50 }, d: 90, acts: [{ c: "schueler", x: -0.45, r: 0.5, face: "sad", pose: { headScratch: 1 } }, { c: "lehrer", x: 0.5, z: -2.6, r: -0.5, face: "angry", pose: { point: 1, talk: 1 } }],
    words: "Der Lehrer sagt NEIN" },
  { loc: "bathroom", cam: "close", d: 80, acts: [{ c: "kumpel", x: 0, face: "grin", pose: { dance: 1, talk: 1 } }],
    words: "Kevin singt im BAD" },
  { loc: "kitchen", cam: { p: [-1.1, 1.7, 3.3], l: [-1.45, 0.85, -0.3], fov: 52 }, d: 90, acts: [{ c: "babcia", x: -1.9, z: -0.25, r: 0.5, face: "happy", pose: { phone: 1 } }],
    words: "Beim Frühstück nur am HANDY" },
  { loc: "omaRoom", cam: "wide", d: 80, acts: [{ c: "babcia", x: 0, face: "smug", pose: { dance: 1 } }, { c: "schueler", x: -1.0, r: 0.5, face: "grin", pose: { dance: 1 } }, { c: "kumpel", x: 1.0, r: -0.5, face: "shock", pose: { armsUp: 1 } }],
    words: "Oma tanzt einfach weiter" },
  { loc: "academy", cam: { p: [0.15, 1.35, -5.5], l: [0, 1.05, -9], fov: 42 }, d: 80, acts: [{ c: "polizist", x: -0.45, r: 0.3, face: "angry", pose: { point: 1, talk: 1 } }, { c: "kumpel", x: 0.5, r: -0.3, face: "shock", pose: { armsUp: 1 } }],
    words: "Die POLIZEI ist auch da" },
  { loc: "neonHall", cam: { p: [0, 2.6, 5.5], l: [0, 0.8, 0], fov: 50 }, d: 80, acts: [{ c: "schueler", x: -1, face: "shock", pose: { jump: 1 } }, { c: "lehrer", x: 1, face: "cry", pose: { armsUp: 1 } }],
    props: (t) => <LavaFloor t={t} />, words: "Plötzlich ist der Boden LAVA" },
  { loc: "bedroom", cam: { p: [1.3, 2.5, 3.2], l: [-0.15, 0.15, 0.55], fov: 30, mv: [-0.1, 0, -0.15] }, d: 80, acts: [{ c: "schueler", x: 0, r: -0.4, face: "angry", pose: { pushup: 1 } }],
    words: "Nachts noch LIEGESTÜTZE" },
  { loc: "showroom", cam: { p: [-0.2, 1.8, 3.4], l: [0.5, 1.35, -1.8], fov: 54 }, d: 90, acts: [{ c: "babcia", x: -0.3, z: -0.2, r: 0.4, face: "grin", pose: { point: 1 } }],
    props: (t) => <Mammoth p={[1.6, 0.5, -3]} t={t} s={0.8} ry={-0.5} />, words: "Und Oma kauft ein MAMMUT" },
];

// Tłum przechodniów alei: 24 postaci BLOCK_CAST w różnych kolorach, cykl chodu (R6 walk = wymach rąk/nóg sin), skok na „Huss”.
const SHIRTS = ["#ff4d6d", "#ffd23a", "#2f6fe0", "#3cae4a", "#b06cff", "#ff8a3d", "#21c7d9", "#ffffff", "#e05aa8", "#1f2f5c"];
const PANTS = ["#262c3a", "#2b3346", "#4a5a8a", "#6b4226", "#1a2240", "#3d3d3d"];
const HAIRS = ["#24170f", "#6b4226", "#e8c15a", "#3a2416", "#c0392b", "#111111"];
const BASES = ["schueler", "lehrer", "kumpel", "babcia", "polizist"];
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const CROWD = Array.from({ length: 24 }, (_, k) => {
  const side = k % 2 ? 1 : -1, dir = rnd(k + 9) > 0.5 ? 1 : -1;
  const base = BLOCK_CAST[BASES[k % BASES.length]];
  const look: R6Look = { ...base, shirt: SHIRTS[Math.floor(rnd(k + 1) * SHIRTS.length)], pants: PANTS[Math.floor(rnd(k + 2) * PANTS.length)],
    hatColor: base.hat === "police" ? base.hatColor : HAIRS[Math.floor(rnd(k + 3) * HAIRS.length)], print: undefined, acc: [] };
  return { look, x: side * (2.2 + rnd(k + 4) * 4.2), z0: -11 - rnd(k + 5) * 36, dir, sp: 1.1 + rnd(k + 6) * 0.6, ph: rnd(k + 7) * 3 };
});
/** hussFrom: czas (s) od którego tłum staje i skacze w rytm „Huss Huss Huss” (2,4 Hz). */
const Crowd: React.FC<{ t: number; hussFrom?: number }> = ({ t, hussFrom = 1e9 }) => <>{CROWD.map((c, k) => {
  const huss = t >= hussFrom, tt = huss ? hussFrom : t;
  let z = c.z0 + c.dir * c.sp * tt; z = -11 - ((((-11 - z) % 36) + 36) % 36);
  let x = c.x;
  if (huss) { const row = Math.floor(k / 6), col = k % 6; x = (col - 2.5) * 1.15 + (row % 2) * 0.55; z = -12 - row * 1.6; }
  const jy = huss ? Math.abs(Math.sin((t - hussFrom) * Math.PI * 2.4 + k * 0.15)) * 0.45 : 0;
  return <R6 key={k} look={c.look} t={t + c.ph} pose={huss ? { armsUp: 1 } : { walk: 1, walkSpeed: c.sp * 1.3 }}
    position={[x, jy, z]} rotY={huss ? -x * 0.08 : c.dir > 0 ? Math.PI : 0} />;
})}</>;
const STARTS = SHOTS.reduce<number[]>((a, s, i) => [...a, i ? a[i - 1] + SHOTS[i - 1].d : 0], []);
export const STADT_WZOR_LOOK_FRAMES = STARTS[STARTS.length - 1] + SHOTS[SHOTS.length - 1].d;
// napisy: jedno słowo naraz, równo rozłożone w ujęciu
const WORDS: Word[] = SHOTS.flatMap((s, i) => { const w = s.words.split(" "), step = (s.d - 6) / w.length;
  return w.map((t, k) => ({ t, s: STARTS[i] + 3 + Math.round(k * step), e: STARTS[i] + 3 + Math.round((k + 1) * step) })); });
const HL = /^(RIESE|NEIN|LAVA|MAMMUT|HANDY|BAD|POLIZEI|LIEGESTÜTZE|Verrücktes|tanzt)$/;

const CamRig: React.FC<{ c: LocCam; u: number; l2?: V3 }> = ({ c, u, l2 }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl);
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.05;
  const e = ease(u), L = l2 ?? c.l;
  // bez własnego ruchu: łagodny najazd 18% w stronę celu + lekki dryf w bok (jak szybujaca kamera wzoru)
  const m = c.mv ?? [(c.l[0] - c.p[0]) * 0.18 + 0.12, (c.l[1] - c.p[1]) * 0.18, (c.l[2] - c.p[2]) * 0.18];
  cam.position.set(c.p[0] + m[0] * e, c.p[1] + m[1] * e, c.p[2] + m[2] * e);
  cam.fov = c.fov; cam.updateProjectionMatrix();
  cam.lookAt(c.l[0] + (L[0] - c.l[0]) * e, c.l[1] + (L[1] - c.l[1]) * e, c.l[2] + (L[2] - c.l[2]) * e); cam.updateMatrixWorld();
  return null;
};

export const StadtWzorLook: React.FC = () => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), t = f / fps;
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender("fonty wzoru"));
  useEffect(() => { fontsReady().then(() => document.fonts?.ready).then(() => setReady(true)); }, []);
  useEffect(() => { if (ready) continueRender(h); }, [ready, h]);
  let i = SHOTS.length - 1; while (i > 0 && f < STARTS[i]) i--;
  const S = SHOTS[i], L = LOCATIONS[S.loc], u = Math.min(1, (f - STARTS[i]) / S.d);
  const cam = typeof S.cam === "string" ? L.cams[S.cam] : S.cam;
  return (
    <AbsoluteFill style={{ background: "#9fd3ff" }}>
      {ready && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 50, near: 0.05, far: 400 }}>
        <CamRig c={cam} u={u} l2={S.l2} />
        <L.C t={t} />
        {(S.acts ?? []).map((a, k) => <R6 key={k} look={{ ...BLOCK_CAST[a.c], ...(a.face ? { face: a.face } : {}) }} t={t + k * 0.37} pose={a.pose ?? {}}
          position={[L.spot[0] + a.x, L.spot[1], a.z ?? L.spot[2]]} rotY={a.r ?? 0} />)}
        {S.loc === "avenue" && <Crowd t={t} hussFrom={STARTS[1] / fps} />}
        {S.props?.(t)}
        <Fx focus={null} bokeh={0} {...FX_WZOR} />
      </ThreeCanvas>}
      <CaptionWzor words={WORDS} hl={HL} />
    </AbsoluteFill>
  );
};
