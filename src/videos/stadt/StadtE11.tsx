// E11 ICH STECH DICH AB — letnia ulica (Welt11) na y = 300, pszczoła-gangus (Biene11) z oryginalnym dźwiękiem mema.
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
import { SHOTS_E11, Spec11, Act11 } from "./e11Shots";
import { Y0 } from "./Welt10";
import { RAUM11, AUSSEN11, Himmel11, Licht11, Strasse11, Doenerladen, Klasse11 } from "./Welt11";
import { Rathaus11, Kueche11, Friedhof11, Markt11, Halt11 } from "./Orte11";
import { ladePbr, Umgebung } from "./Pbr11";
import { aktor9, menge9, Staub9 } from "./Leben9";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
import TL from "../../../public/stadt/e11/timeline.json";

export const STADT_E11_FRAMES = TL.frames;
const WORDS: Word[] = TL.lines.flatMap((l: any) => l.words.map((w: any) => ({ t: w.t, s: w.s, e: w.e, ...(l.art === "okrzyk" ? { c: "#ff4a3d" } : l.art === "original" ? { c: "#ffae1f" } : {}) })));
const jit = (f: number) => (Math.floor(f / 4) % 2 ? 6 : 4);
const sayLvl = (f: number) => { const w = WORDS.find((x) => f >= x.s && f < x.e); return w ? Math.round(1 + 3 * Math.abs(Math.sin(((f - w.s) / Math.max(1, w.e - w.s)) * Math.PI * Math.max(1, (w.t.match(/[aeiouyäöü]+/gi) ?? []).length)))) : 0; };
const CamRig: React.FC<{ S: Spec11; u: number; f: number }> = ({ S, u, f }) => { const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl); gl.toneMappingExposure = S.raum && !AUSSEN11.has(S.raum) ? 1.1 : (S.L ?? 1) < 0.5 ? 1.35 : 1.05; cam.near = 0.08; cam.far = 900; placeCam(cam, S.cam as any, u, (S.acts ?? []) as any); const k = (S.cam.shake ?? 0) * Math.exp(-u * 4); if (k) { cam.position.x += Math.sin(f * 1.9) * k; cam.position.y += Math.cos(f * 2.3) * k; cam.updateMatrixWorld(); } return null; };
const Actor: React.FC<{ a: Act11; k: number; t: number; u: number; f: number; sek: number; innen?: boolean }> = ({ a, k, t, u, f, sek, innen }) => { const base = CAST[a.c]; if (!base) throw new Error("brak postaci " + a.c); const look: R6Look = { ...base, ...(a.look ?? {}), ...(a.face ? { face: a.face } : {}), ...(a.dann && u * sek >= a.dann[0] ? a.dann[1] : {}) }, q = aktor9(a, u, sek, t, k);
  return <><group position={q.p} rotation={[0, q.rotY, q.roll]} scale={q.scale}><R6 look={look} t={q.uhr} pose={{ ...q.pose, kopf: q.kopf ?? q.pose.kopf, mouth: a.yell ? jit(f) : a.say !== undefined && a.say !== false && u * sek >= Number(a.say === true ? 0 : a.say) ? sayLvl(f) : undefined, blink: !a.yell && !["angry", "shock", "evil"].includes(look.face ?? "") && (t + k * 1.37) % 2.7 < 0.11 }}>{a.hold}</R6></group><Staub9 p={q.fuss} k={q.staub} s={innen ? 0.3 : 0.62} n={16} farbe="#e6cfae" /></>; };

export const StadtE11: React.FC = () => {
  const f = useCurrentFrame(), t = f / 60, [ok, setOk] = useState(false), [h] = useState(() => delayRender("fonty"));
  useEffect(() => { Promise.all([fontsReady(), ladePbr()]).then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  const shots = TL.shots as { id: string; s: number; e: number }[], sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SHOTS_E11[sh.id]; if (!S) throw new Error("brak ujęcia " + sh.id);
  const u = Math.min(1, (f - sh.s) / (sh.e - sh.s)), innen = !!S.raum && !AUSSEN11.has(S.raum), sek = (sh.e - sh.s) / 60, L = S.L ?? 1, l = S.cam.l, mitte: [number, number, number] = S.raum ? [RAUM11[S.raum][0], 0.6, innen ? 0.6 : 0] : [l[0], 0.6, Math.max(-2.5, l[2])];
  const a0 = S.acts?.[0], foc: [number, number, number] | null = S.fokus ? [S.fokus[0], S.fokus[1] + Y0, S.fokus[2]] : a0 && S.kadr !== "plan" ? [a0.p[0], a0.p[1] + 0.9, a0.p[2]] : null;
  return <AbsoluteFill style={{ background: "#1b2350" }}>
    {ok && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 50, near: 0.08, far: 900 }}>
      <CamRig S={S} u={u} f={f} /><Umgebung k={innen ? 0.32 : L < 0.5 ? 0.2 : 0.38} />
      <group position={[0, Y0, 0]}>
        <Licht11 c={mitte} R={innen ? 5 : S.R ?? 9} L={L} innen={innen} /><Himmel11 L={L} t={t} />
        {S.raum ? <group position={RAUM11[S.raum]}>{S.raum === "doener" ? <Doenerladen t={t} kasse={sh.id !== "okay"} /> : S.raum === "klasse" ? <Klasse11 t={t} tafel={!/klar|tafel/.test(sh.id)} /> : S.raum === "rathaus" ? <Rathaus11 t={t} /> : S.raum === "kueche" ? <Kueche11 t={t} /> : S.raum === "friedhof" ? <Friedhof11 t={t} /> : S.raum === "markt" ? <Markt11 t={t} L={L} kahl={f - (TL.marken as any).markt >= 0} /> : <Halt11 t={t} />}</group> : <Strasse11 L={L} t={t} frei={S.frei} />}
        <React.Fragment key={sh.id}>{S.props?.(u, t, f)}</React.Fragment>
      </group>
      <group key={sh.id}>
        {(S.crowd ?? []).map((c, k) => <Crowd key={k} {...c} glatze={c.glatzeAb !== undefined && u * sek >= c.glatzeAb} guys={menge9(c, u, sek, t)} t={t} />)}
        {(S.acts ?? []).map((a, k) => <Actor key={k} a={a} k={k} t={t} u={u} f={f} sek={sek} innen={innen} />)}
      </group>
      <Fx focus={foc} bokeh={foc ? S.bokeh ?? 1.1 : 0} aoRadius={0.8} ao={1.5} bright={0.02} contrast={0.03} sat={0.12} vignette={0} grain={0} ca={0} bloom={0.4} bloomThr={0.88} />
    </ThreeCanvas>}
    <Caption words={WORDS} y={S.capY ?? 0.65} size={96} color="#f3ff2e" font={fredoka} stroke={14} big={/^(abstechen|shampoo)/i} />
    {f >= (TL.marken as any).aus && <AbsoluteFill style={{ background: "#07060f" }} />}
    {(TL as any).audio ? <Audio src={staticFile((TL as any).audio)} /> : null}
  </AbsoluteFill>;
};
