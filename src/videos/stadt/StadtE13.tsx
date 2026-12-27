// E13 RONALDO: miasto na nosie olbrzyma, y = 300. Mówi tylko lektor i mem; na każde „SIUUU” tańczą wszyscy na siatce 119 BPM, a miasto podskakuje.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { fontsReady } from "./fonts";
import { R6, CAST, R6Look, rig } from "./R6";
import { Fx } from "./Fx";
import { CaptionVorbild, gruppen } from "./Caption";
import { Crowd } from "./Crowd";
import { placeCam } from "./kadrAuto";
import { SHOTS_E13, Spec13, Act12, Buehne13 } from "./e13Shots";
import { Y0 } from "./Welt10";
import { Licht11 } from "./Welt11";
import { Himmel13, Licht13, ladeRiese } from "./Riese13";
import { ladePbr, Umgebung } from "./Pbr11";
import { ladeModelle } from "./Modell12";
import { Tag12 } from "./Stadt12";
import { menge9, Staub9, tiefpunkt } from "./Leben9";
import { tanzFenster, mundMem, pose13 } from "./takt13";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
import TL from "../../../public/stadt/e13/timeline.json";

export const STADT_E13_FRAMES = TL.frames;
const GRUPPEN = gruppen(TL.lines as any);
const CamRig: React.FC<{ S: Spec13; u: number; f: number }> = ({ S, u, f }) => { const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl); gl.toneMappingExposure = S.innen ? 1.0 : 1.05; cam.near = 0.08; cam.far = 1800; placeCam(cam, S.cam as any, u, (S.acts ?? []) as any); const T = S.stoss !== undefined ? (f - S.stoss) / 60 : -1, k = T >= 0 ? 0.075 * Math.exp(-T * 9) : 0, z = tanzFenster(f), p = z.k * 0.006 * Math.cos(2 * Math.PI * z.beat); if (k || p) { cam.position.x += Math.sin(f * 1.9) * k; cam.position.y += Math.cos(f * 2.3) * k + p; cam.updateMatrixWorld(); } return null; };
const Actor: React.FC<{ a: Act12; k: number; f: number; sh: { s: number; e: number } }> = ({ a, k, f, sh }) => { const base = CAST[a.c]; if (!base) throw new Error("brak postaci " + a.c); const T = (f - sh.s) / 60, t = f / 60;
  const { q, z, w, pose } = pose13(a, k, f, sh), vor = pose13(a, k, Math.max(sh.s, f - 4), sh), A = rig(pose, q.uhr), B = rig(vor.pose, vor.q.uhr), zug: [number, number, number] = [A.rArmX - B.rArmX, A.lArmX - B.lArmX, A.bodyPitch - B.bodyPitch];
  const look: R6Look = { ...base, ...(a.look ?? {}), ...(a.face ? { face: a.face } : {}), ...(w > 0.5 && a.tanzFace !== null ? { face: a.tanzFace ?? "happy" } : {}), ...(a.dann && T >= a.dann[0] ? a.dann[1] : {}) }, m = w > 0 && a.singt !== false ? mundMem(f) : 0;
  const y = w > 0 ? q.p[1] + tiefpunkt(q.pose, q.uhr, q.roll) * q.scale[1] - tiefpunkt(pose, q.uhr, q.roll) * q.scale[1] + z.hop : q.p[1];
  return <><group position={[q.p[0], y, q.p[2]]} rotation={[0, q.rotY, q.roll * (1 - w)]} scale={q.scale}><R6 look={look} t={q.uhr} pose={{ ...pose, zug, kopf: w > 0 ? [(q.kopf?.[0] ?? 0) * (1 - w), (q.kopf?.[1] ?? 0) * (1 - w)] : q.kopf ?? q.pose.kopf, mouth: m > 0.4 ? Math.round(m) : undefined, blink: m < 0.4 && !["angry", "shock", "evil"].includes(look.face ?? "") && (t + k * 1.37) % 2.7 < 0.11 }}>{a.hold}</R6></group>
    {a.tag && <Tag12 p={[q.p[0], y + 1.42 * q.scale[1], q.p[2] + 0.05]} name={a.tag[0]} nr={a.tag[1]} t={t} s={a.tagS ?? 0.8} />}<Staub9 p={q.fuss} k={q.staub} s={0.45} n={16} farbe="#e6cfae" />{w > 0 && <Staub9 p={[q.p[0], q.auf, q.p[2]]} k={z.lande} s={0.34} n={12} farbe="#f0dcc0" />}</>; };

export const StadtE13: React.FC = () => {
  const f = useCurrentFrame(), t = f / 60, [ok, setOk] = useState(false), [h] = useState(() => delayRender("fonty i modele"));
  useEffect(() => { Promise.all([fontsReady(), ladePbr(), ladeModelle(), ladeRiese()]).then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  const shots = TL.shots as { id: string; s: number; e: number }[], sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SHOTS_E13[sh.id]; if (!S) throw new Error("ujęcie niegotowe: " + sh.id);
  const u = Math.min(1, (f - sh.s) / (sh.e - sh.s)), sek = (sh.e - sh.s) / 60, innen = !!S.innen, l = S.cam.l, z = tanzFenster(f), mitte: [number, number, number] = [l[0], 0.6, Math.max(-2.5, l[2])], cp = (S.cam.fn?.(u) ?? S.cam).p;
  const a0 = S.acts?.[0], foc: [number, number, number] | null = S.fokus ? [S.fokus[0], S.fokus[1] + Y0, S.fokus[2]] : a0 && S.kadr !== "plan" ? [a0.p[0], a0.p[1] + 0.9, a0.p[2]] : null;
  return <AbsoluteFill style={{ background: "#1c7ff0" }}>
    {ok && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 50, near: 0.08, far: 1800 }}>
      <CamRig S={S} u={u} f={f} /><Umgebung k={innen ? 0.34 : 0.4} />
      <group position={[0, Y0, 0]}>
        {S.R && S.R > 16 ? <Licht13 R={S.R} c={S.lc ?? [0, 0, 0]} /> : <Licht11 c={mitte} R={innen ? 5 : S.R ?? 9} L={1} innen={innen} />}{!innen && <Himmel13 um={[cp[0], cp[1] - Y0, cp[2]]} />}
        <Buehne13 S={S} u={u} f={f} t={t} />
        <React.Fragment key={sh.id}>{S.props?.(u, t, f)}</React.Fragment>
      </group>
      <group key={sh.id}>
        {(S.crowd ?? []).map((c, k) => <Crowd key={k} {...c} guys={menge9(c, u, sek, t)} t={t} tanz={c.starr ? 0 : z.k} takt={z.beat} hop={z.hop} mouth={z.k > 0.5 ? Math.round(mundMem(f)) : c.mouth} faces={z.k > 0.5 ? ["happy", "grin", "happy"] : c.faces} />)}
        {(S.acts ?? []).map((a, k) => <Actor key={k} a={a} k={k} f={f} sh={sh} />)}
      </group>
      <Fx focus={foc} bokeh={foc ? S.bokeh ?? 0.8 : 0} aoRadius={S.R && S.R > 30 ? 5 : 0.8} ao={1.5} bright={-0.02} contrast={0.1} sat={0.22} vignette={0} grain={0} ca={0} bloom={0.4} bloomThr={0.88} />
    </ThreeCanvas>}
    <CaptionVorbild g={GRUPPEN} y={S.capY ?? 0.646} />
    {(TL as any).audio ? <Audio src={staticFile((TL as any).audio)} /> : null}
  </AbsoluteFill>;
};
