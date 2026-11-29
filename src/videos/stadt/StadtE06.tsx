// E02 „Die Bahn” — szablon E01v3 (refren Huss z POV, napisy żółte), plan: dworzec Hinterhausen (PropsE02).
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { fredoka } from "./fonts";
import { R6, CAST, R6Look } from "./R6";
import { Town, TownKit, loadTown } from "./Town";
import { Room } from "./Room";
import { Fx } from "./Fx";
import { Caption, Word } from "./Caption";
import { FX, Cam, Act, COP } from "./e01Shots";
import { ActE03 } from "./e03Shots";
import { SHOTS_E06 } from "./e06Shots";
import { placeCam, captionY } from "./kadrAuto";
import { PovHands, PartyOutside } from "./PropsV3";
import TL from "../../../public/stadt/e06/timeline.json";

const fontFamily = fredoka;
export const STADT_E06_FRAMES = TL.frames;
// v4: napisy od pierwszej klatki (także w locie z góry)
const WORDS: Word[] = TL.lines.flatMap((l: any) => l.words.map((w: any) => ({ t: w.t, s: w.s, e: w.e })));
const ease = (u: number) => u * u * (3 - 2 * u);

const CamRig: React.FC<{ c: Cam; u: number; t: number; acts: ActE03[] }> = ({ c, u, t, acts }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl);
  gl.toneMappingExposure = 1.25;
  // B-18: auto-headroom (kadrAuto) — ta sama matematyka co strażnik tools/kadr.ts; potem drgania
  const p = placeCam(cam, c as any, u, acts as any), sh = c.shake ?? 0;
  if (sh) { cam.position.set(p[0] + Math.sin(t * 37) * sh, p[1] + Math.sin(t * 29 + 1) * sh, p[2]); const l = c.fn ? c.fn(u).l : c.l; cam.lookAt(l[0], l[1], l[2]); cam.updateMatrixWorld(); }
  return null;
};

const Actor: React.FC<{ a: ActE03; t: number; u: number }> = ({ a, t, u }) => {
  const base: R6Look = a.c === "cop" ? COP : CAST[a.c];
  const mv = a.mv ?? [0, 0];
  return <R6 look={{ ...base, ...(a.look ?? {}), ...(a.face ? { face: a.face } : {}) }} t={t + (a.dt ?? 0)} pose={a.pose ?? {}} position={[a.p[0] + mv[0] * u, a.p[1], a.p[2] + mv[1] * u]} rotY={a.r} scale={a.s ?? 1} />;
};

export const StadtE06: React.FC = () => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), t = f / fps;
  const [kit, setKit] = useState<TownKit | null>(null);
  const [h] = useState(() => delayRender("town kit"));
  useEffect(() => { loadTown().then(setKit); }, []);
  useEffect(() => { if (kit) continueRender(h); }, [kit, h]);
  const shots = TL.shots as { id: string; s: number; e: number }[];
  const sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SHOTS_E06[sh.id];
  if (!S) throw new Error("brak ujęcia " + sh.id);
  const u = Math.min(1, (f - sh.s) / (sh.e - sh.s)), fx = { ...FX[S.fx], ...(S.fxo ?? {}) };
  const focus = S.cam.focus ? (typeof S.cam.focus === "function" ? S.cam.focus(u) : S.cam.focus) : null;
  // B-21: napis poza twarzą głównej postaci (liczone raz na ujęcie, u=0.5 — bez skakania)
  const capY = React.useMemo(() => { const c = new THREE.PerspectiveCamera(50, 1080 / 1920, 0.05, 320); placeCam(c, S.cam as any, 0.5, (S.acts ?? []) as any); return captionY(c, (S.acts ?? []) as any, 0.5); }, [sh.id]);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {kit && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false /* SMAA w post */, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.25 }} camera={{ fov: 50, near: 0.05, far: 320 }}>
        <CamRig c={S.cam} u={u} t={t} acts={S.acts ?? []} />
        {S.room ? <>{<Room night open={S.open} />}{S.open && <PartyOutside t={t} />}</> : <><Town kit={kit} light={S.light ?? "day"} center={S.town?.center ?? [S.cam.l[0], S.cam.l[2]]} fog={S.town?.fog?.(u)} wide={S.town?.wide} /></>}
        <Fx focus={focus} bokeh={focus ? fx.bokeh ?? 2 : 0} aoRadius={S.room ? 0.5 : 1.0} ao={(fx as any).ao ?? (S.room ? 1.1 : 2.2)} bright={fx.bright ?? 0.03} contrast={fx.contrast ?? 0.04} sat={fx.sat ?? 0.22} />
        {S.key && <pointLight position={[S.key[0], S.key[1], S.key[2]]} intensity={S.key[3]} distance={S.key[4]} decay={1.5} />}
        {(S.acts ?? []).map((a, k) => <Actor key={k} a={a} t={t} u={u} />)}
        {S.props?.(u, t)}
        {S.pov && <PovHands t={t} mode={S.pov} />}
      </ThreeCanvas>}
      {S.ui?.(sh.s, sh.e)}
      <Caption words={WORDS} y={capY} size={88} color="#ffe23a" font={fontFamily} stroke={9} big={/^huss/i} />
      <Audio src={staticFile(TL.audio)} />
    </AbsoluteFill>
  );
};
