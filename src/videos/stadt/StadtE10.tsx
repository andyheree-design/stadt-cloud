// E10 HALT STOPP — zimowy rynek (Welt10) na y = 300, własny zegar świata, który staje przy każdym okrzyku.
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
import { VOGEL_ORT, VOGEL_TAFEL, SHOTS_E10, Spec10, Act10, weltzeit } from "./e10Shots";
import { Y0, RAUM, Himmel10, Licht10, Platz, Zimmer, Vogel, Schild, Feuerwerk, Zaehne, Socken } from "./Welt10";
import { aktor9, menge9, Staub9 } from "./Leben9";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
import TL from "../../../public/stadt/e10/timeline.json";

export const STADT_E10_FRAMES = TL.frames;
const WORDS: Word[] = TL.lines.flatMap((l: any) => l.words.map((w: any) => ({ t: w.t, s: w.s, e: w.e, ...(l.art === "okrzyk" ? { c: "#ff4a3d" } : l.art === "chor" ? { c: "#ffffff" } : {}) })));
const jit = (f: number) => (Math.floor(f / 4) % 2 ? 6 : 4);
const sayLvl = (f: number) => { const w = WORDS.find((x) => f >= x.s && f < x.e); return w ? Math.round(1 + 3 * Math.abs(Math.sin(((f - w.s) / Math.max(1, w.e - w.s)) * Math.PI * Math.max(1, (w.t.match(/[aeiouyäöü]+/gi) ?? []).length)))) : 0; };
const CamRig: React.FC<{ S: Spec10; u: number; f: number }> = ({ S, u, f }) => { const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl); gl.toneMappingExposure = S.raum ? 1.12 : 1.08; cam.near = 0.08; cam.far = 900; placeCam(cam, S.cam as any, u, (S.acts ?? []) as any); const k = (S.cam.shake ?? 0) * Math.exp(-u * 4); if (k) { cam.position.x += Math.sin(f * 1.9) * k; cam.position.y += Math.cos(f * 2.3) * k; cam.updateMatrixWorld(); } return null; };
const Actor: React.FC<{ a: Act10; k: number; t: number; W: number; u: number; f: number; sek: number; innen?: boolean }> = ({ a, k, t, W, u, f, sek, innen }) => { const base = CAST[a.c]; if (!base) throw new Error("brak postaci " + a.c); const look: R6Look = { ...base, ...(a.look ?? {}), ...(a.face ? { face: a.face } : {}) }, q = aktor9(a, u, sek, a.frost ? W : t, k);
  return <><group position={q.p} rotation={[0, q.rotY, q.roll]} scale={q.scale}><R6 look={look} t={q.uhr} pose={{ ...q.pose, kopf: q.kopf ?? q.pose.kopf, mouth: a.yell ? jit(f) : a.say ? sayLvl(f) : undefined, blink: !a.yell && !a.frost && !["angry", "shock", "evil"].includes(look.face ?? "") && (t + k * 1.37) % 2.7 < 0.11 }}>{a.hold}</R6></group><Staub9 p={q.fuss} k={q.staub} s={innen ? 0.3 : 0.62} n={16} farbe={innen ? "#e6cfae" : "#f6f4ff"} /></>; };
const HELL = { k: 0 }, STEHT = { dx: 0, kipp: 0 };

/** gagi zostają na rynku: od końca ujęcia, w którym spadły */ const NACH = (id: string) => (TL.shots as { id: string; e: number }[]).find((s) => s.id === id)!.e;

export const StadtE10: React.FC = () => {
  const f = useCurrentFrame(), t = f / 60, [ok, setOk] = useState(false), [h] = useState(() => delayRender("fonty"));
  useEffect(() => { fontsReady().then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  const shots = TL.shots as { id: string; s: number; e: number }[], sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SHOTS_E10[sh.id]; if (!S) throw new Error("brak ujęcia " + sh.id);
  const u = Math.min(1, (f - sh.s) / (sh.e - sh.s)), sek = (sh.e - sh.s) / 60, W = weltzeit(f), L = S.L?.(f) ?? 1, K: { k: number; spin?: number } = S.kal?.(f) ?? HELL, R = S.rat?.(f) ?? STEHT;
  const ap = S.cam.fn ? S.cam.fn(u).p : S.cam.p, auge: [number, number, number] = [ap[0], ap[1] - Y0, ap[2]], l = S.cam.l, mitte: [number, number, number] = S.raum ? [RAUM[S.raum][0], 0.6, 0.3] : [l[0], 0.6, Math.max(-3.4, l[2])], foc = S.acts?.[0] && S.kadr !== "plan" ? ([S.acts[0].p[0], S.acts[0].p[1] + 0.9, S.acts[0].p[2]] as [number, number, number]) : null;
  return <AbsoluteFill style={{ background: "#141c5e" }}>
    {ok && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.08 }} camera={{ fov: 50, near: 0.08, far: 900 }}>
      <CamRig S={S} u={u} f={f} />
      <group position={[0, Y0, 0]}>
        <Licht10 c={mitte} R={S.raum ? 5 : S.R ?? 10} L={L} innen={!!S.raum} /><Himmel10 L={L} />
        {S.raum ? <group position={RAUM[S.raum]}><Zimmer art={S.raum} t={t} /></group> : <><Platz W={W} L={L} k={K.k} spin={K.spin} dx={R.dx} kipp={R.kipp} auge={auge} />
          {!S.ohneVogel && L > 0.3 && <group position={[VOGEL_ORT[0] + R.dx, VOGEL_ORT[1], VOGEL_ORT[2]]}><Vogel p={[0, 0, 0]} t={W} s={0.85} r={-0.15} kopf={[0.1 * Math.sin(W * 1.7), 0.35 * Math.sin(W * 0.9)]} /><Schild p={VOGEL_TAFEL.p} w={VOGEL_TAFEL.w} h={VOGEL_TAFEL.h} text="ERST 2027" bg="#fffaf0" fg="#c22a22" rand="#26283a" hell /></group>}
          {!!S.feuer && L > 0.5 && <Feuerwerk t={W} n={Math.round(6 * S.feuer)} s={0.8 + 0.3 * S.feuer} />}</>}
        {!S.raum && f >= NACH("zaehneFall") && <Zaehne T={9} n={26} r={1.9} c={[0, 4.4]} />}
        {!S.raum && f >= NACH("fuenf") && <Socken T={9} n={60} r={3.1} c={[0, 3.7]} />}
        {S.props?.(u, t, f, W)}
      </group>
      <group key={sh.id}>
        {(S.crowd ?? []).map((c, k) => <Crowd key={k} {...c} guys={menge9(c, u, sek, W)} t={W} />)}
        {(S.acts ?? []).map((a, k) => <Actor key={k} a={a} k={k} t={t} W={W} u={u} f={f} sek={sek} innen={!!S.raum} />)}
      </group>
      <Fx focus={foc} bokeh={foc ? S.bokeh ?? 1.1 : 0} aoRadius={0.8} ao={1.5} bright={0.02} contrast={0.03} sat={0.1} vignette={0} grain={0} ca={0} bloom={0.4} bloomThr={0.88} />
    </ThreeCanvas>}
    <Caption words={WORDS} y={S.capY ?? 0.65} size={96} color="#f3ff2e" font={fredoka} stroke={14} big={/^(halt|stopp)/i} />
    {(TL as any).audio ? <Audio src={staticFile((TL as any).audio)} /> : null}
  </AbsoluteFill>;
};
