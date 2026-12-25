// E09 PATRICK — świat Hase9, słońce dopasowane do ujęcia, kadr i kamera wg WZOR-GOOPIE-2026-12-25.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { fredoka, fontsReady } from "./fonts";
import { R6, CAST, R6Look } from "./R6";
import { Fx } from "./Fx";
import { Caption, Word } from "./Caption";
import { Crowd } from "./Crowd";
import { placeCam } from "./kadrAuto";
import { SHOTS_E09, Spec9, Act9 } from "./e09Shots";
import { Patrick, Stadt9, Land9, Himmel9, Sonne9, Fell } from "./Hase9";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
import TL from "../../../public/stadt/e09/timeline.json";

export const STADT_E09_FRAMES = TL.frames;
const WORDS: Word[] = TL.lines.flatMap((l: any) => l.words.map((w: any) => ({ t: w.t, s: w.s, e: w.e })));
const jit = (f: number) => (Math.floor(f / 4) % 2 ? 6 : 4);
const sayLvl = (f: number) => { const w = WORDS.find((x) => f >= x.s && f < x.e); return w ? Math.round(1 + 3 * Math.abs(Math.sin(((f - w.s) / Math.max(1, w.e - w.s)) * Math.PI * Math.max(1, (w.t.match(/[aeiouyäöü]+/gi) ?? []).length)))) : 0; };
const CamRig: React.FC<{ S: Spec9; u: number }> = ({ S, u }) => { const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl); gl.toneMappingExposure = S.innen ? 1.15 : 1.02; cam.near = S.kadr === "plan" && !S.fell ? 1 : 0.08; cam.far = 2600; placeCam(cam, S.cam as any, u, (S.acts ?? []) as any); return null; };
const Actor: React.FC<{ a: Act9; k: number; t: number; u: number; f: number }> = ({ a, k, t, u, f }) => { const base = CAST[a.c]; if (!base) throw new Error("brak postaci " + a.c); const look: R6Look = { ...base, ...(a.look ?? {}), ...(a.face ? { face: a.face } : {}) }, mv = a.mv ?? [0, 0];
  return <R6 look={look} t={t + (a.dt ?? k * 0.31)} pose={{ ...(a.pose ?? {}), mouth: a.yell ? jit(f) : a.say ? sayLvl(f) : undefined, blink: !a.yell && !["angry", "shock", "evil"].includes(look.face ?? "") && (t + k * 1.37) % 2.7 < 0.11 }} position={[a.p[0] + mv[0] * u, a.p[1] + (a.luft ?? 0) * 4 * u * (1 - u), a.p[2] + mv[1] * u]} rotY={a.r + Math.sin(t * 1.9 + k) * 0.05} scale={a.s ?? 1}>{a.hold}</R6>; };

export const StadtE09: React.FC = () => {
  const f = useCurrentFrame(), t = f / 60, [ok, setOk] = useState(false), [h] = useState(() => delayRender("fonty"));
  useEffect(() => { fontsReady().then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  const shots = TL.shots as { id: string; s: number; e: number }[], sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SHOTS_E09[sh.id]; if (!S) throw new Error("brak ujęcia " + sh.id);
  const u = Math.min(1, (f - sh.s) / (sh.e - sh.s)), hop = S.hop?.(u) ?? 0, fl = S.fliegt ? 4 * u * (1 - u) : 0, C = S.cam.p, F = S.fell, foc = S.kadr !== "plan" && !S.innen ? S.cam.focus ?? null : null;
  const T = S.cam.l, gasse = (x: number, z: number, b = 1.5) => { const dx = C[0] - T[0], dz = C[2] - T[2], L = dx * dx + dz * dz, k = Math.max(0, Math.min(1.25, ((x - T[0]) * dx + (z - T[2]) * dz) / L)); return Math.hypot(x - T[0] - dx * k, z - T[2] - dz * k) < b; };
  return <AbsoluteFill style={{ background: "#7cc0ff" }}>
    {ok && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.02 }} camera={{ fov: 50, near: 0.08, far: 2600 }}>
      <CamRig S={S} u={u} />
      <Sonne9 {...(S.sonne ?? { c: [0, 0, 0], R: 12 })} abend={S.abend} />
      {!S.innen && <><Himmel9 abend={S.abend} /><Land9 klippe={!!S.land} dz={S.land?.dz} />
        <group position={[0, hop, 0]}><Patrick t={t} fern={!!S.fern} {...((typeof S.hase === "function" ? S.hase(u) : S.hase) ?? {})} /><Stadt9 hop={S.fliegt ? (i) => fl * (0.5 + ((i * 37) % 17) / 10) : undefined} ohne={(x, z) => (S.ohneHaus && z > 8 && z < 44 && Math.abs(x) < 11) || (!S.fern && (gasse(x, z, 2.9) || Math.hypot(x - C[0], z - C[2]) < 5))} />{F && <Fell key={sh.id} {...F} gasse={(x, z) => gasse(x, z)} />}</group></>}
      <group key={sh.id} position={[0, hop, 0]}>
        {(S.crowd ?? []).map((c, k) => <Crowd key={k} {...c} guys={c.luft ? c.guys.map((g, i) => ({ ...g, p: [g.p[0], g.p[1] + c.luft! * fl * (0.6 + ((i * 29) % 13) / 14), g.p[2]] as [number, number, number] })) : c.guys} t={t} />)}
        {(S.acts ?? []).map((a, k) => <Actor key={k} a={a} k={k} t={t} u={u} f={f} />)}
        {S.props?.(u, t, f)}
      </group>
      <Fx focus={foc} bokeh={foc ? S.bokeh ?? 1.4 : 0} aoRadius={S.kadr === "plan" && !F ? 5 : 0.8} ao={1.6} bright={0} contrast={0.02} sat={0.05} vignette={0} grain={0} ca={0} bloom={0.25} bloomThr={0.9} />
    </ThreeCanvas>}
    <Caption words={WORDS} y={S.capY ?? 0.65} size={96} color="#f3ff2e" font={fredoka} stroke={14} big={/^(huss|patrick)/i} />
    {(TL as any).audio ? <Audio src={staticFile((TL as any).audio)} /> : null}
  </AbsoluteFill>;
};
