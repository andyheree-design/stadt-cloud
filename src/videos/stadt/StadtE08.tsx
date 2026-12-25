// E08 „ICH MUSS RAUS!” — autobus, okrzyk mema z ruchem ust, tłum instancjonowany, tablica FAHRGÄSTE/WAGEN.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { fredoka, luckiest } from "./fonts";
import { R6, CAST, R6Look } from "./R6";
import { Town, TownKit, loadTown } from "./Town";
import { Fx } from "./Fx";
import { Caption, Word } from "./Caption";
import { FX } from "./e01Shots";
import { SHOTS_E08, Act8, Spec8, beatAt } from "./e08Shots";
import { Crowd } from "./Crowd";
import { Abteil } from "./Bus";
import { placeCam, captionY } from "./kadrAuto";
import TL from "../../../public/stadt/e08/timeline.json";

export const STADT_E08_FRAMES = TL.frames;
const WORDS: Word[] = TL.lines.flatMap((l: any) => l.words.map((w: any) => ({ t: w.t, s: w.s, e: w.e })));
const SHOUTS = TL.shouts as { s: number; raus: number; e: number }[];
// ───────── ruch ust ─────────
const jit = (f: number) => (Math.floor(f / 3) % 3 === 1 ? 1 : 0);
/** okrzyk: (Ja) ich 0,1–0,4 · muss 0,4 · raus 0,56–1,44 */
const yellLvl = (f: number) => { const s = SHOUTS.find((x) => f >= x.s - 3 && f < x.e + 6); if (!s) return 1; const t = (f - s.s) / TL.fps; return t < 0.06 ? 1 : t < 0.22 ? 3 : t < 0.27 ? 1 : t < 0.38 ? 2 : t < 0.42 ? 1 : t < 0.52 ? 3 : t < 0.56 ? 2 : t < 1.42 ? 6 - jit(f) : 2; };
const syll = (w: string) => Math.max(1, (w.toLowerCase().match(/[aeiouyäöü]+/g) ?? []).length);
const sayLvl = (f: number) => { const w = WORDS.find((x) => f >= x.s && f < x.e); if (!w) return 0; const k = ((f - w.s) / Math.max(1, w.e - w.s)) * syll(w.t); return Math.round(1 + 3 * Math.sin(Math.PI * (k % 1))); };

const CamRig: React.FC<{ S: Spec8; u: number; t: number }> = ({ S, u, t }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl); gl.toneMappingExposure = S.inside ? 1.32 : 1.7;
  cam.far = S.far ?? 320; const p = placeCam(cam, S.cam as any, u, (S.acts ?? []) as any), sh = S.cam.shake ?? 0;
  if (sh) { cam.position.set(p[0] + Math.sin(t * 61) * sh, p[1] + Math.sin(t * 53 + 1) * sh, p[2]); const l = S.cam.fn ? S.cam.fn(u).l : S.cam.l; cam.lookAt(l[0], l[1], l[2]); cam.updateMatrixWorld(); }
  return null;
};
const Actor: React.FC<{ a: Act8; k: number; t: number; u: number; f: number; indoor: boolean }> = ({ a, k, t, u, f, indoor }) => {
  const mv = a.mv ?? [0, 0], base = CAST[a.c]; if (!base) throw new Error("brak postaci " + a.c);
  const look: R6Look = { ...base, ...(a.look ?? {}), ...(a.face ? { face: a.face } : {}) }; if (a.grow) look.head = (look.head ?? 1) + a.grow * u;
  const mouth = a.yell ? yellLvl(f) : a.say ? sayLvl(f) : a.pose?.mouth, sway = indoor ? Math.sin(t * 2.4 + k) * 0.012 : 0;
  const blink = !a.yell && !["evil", "angry", "shock"].includes(look.face ?? "") && (t + k * 1.37 + a.c.length * 0.41) % 2.7 < 0.11;
  const y = a.p[1] + (a.hop ? a.hop * 4 * u * (1 - u) : 0);
  return <R6 look={look} t={t + (a.dt ?? k * 0.31)} pose={{ ...(a.pose ?? {}), mouth, blink, ...(a.pose?.dance || a.pose?.beat !== undefined ? { beat: beatAt(f) + k * 0.04 } : {}) }} position={[a.p[0] + mv[0] * u + sway, y, a.p[2] + mv[1] * u]} rotY={a.r} scale={a.s ?? 1}>{a.hold}</R6>;
};

export const StadtE08: React.FC = () => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), t = f / fps;
  const [kit, setKit] = useState<TownKit | null>(null);
  const [h] = useState(() => delayRender("town kit"));
  useEffect(() => { loadTown().then(setKit); }, []);
  useEffect(() => { if (kit) continueRender(h); }, [kit, h]);
  const shots = TL.shots as { id: string; s: number; e: number }[];
  const sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = SHOTS_E08[sh.id];
  if (!S) throw new Error("brak ujęcia " + sh.id);
  const u = Math.min(1, (f - sh.s) / (sh.e - sh.s)), fx = { ...FX[S.fx], ...(S.fxo ?? {}) } as any, focus = (S.cam.focus as [number, number, number] | undefined) ?? null, inside = S.inside;
  const capY = React.useMemo(() => { const c = new THREE.PerspectiveCamera(50, 1080 / 1920, 0.05, 320); placeCam(c, S.cam as any, 0.5, (S.acts ?? []) as any); return captionY(c, (S.acts ?? []) as any, 0.5); }, [sh.id]);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {kit && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.25 }} camera={{ fov: 50, near: 0.05, far: 320 }}>
        <CamRig S={S} u={u} t={t} />
        {inside ? <Abteil key={inside.kind ?? "bus"} t={t} {...inside} /> : <group position={[0, 0, -(S.town?.dz ?? 0)]}><Town key={(S.town?.center ?? []).join() + !!S.town?.wide} kit={kit} light={S.light ?? "day"} noCars center={S.town?.center ?? [S.cam.l[0], S.cam.l[2] + (S.town?.dz ?? 0)]} fog={S.town?.fog} wide={S.town?.wide} /></group>}
        <Fx focus={focus} bokeh={focus ? fx.bokeh ?? 2 : 0} aoRadius={inside ? 0.5 : 1.0} ao={inside ? 1.2 : 2.0} bright={fx.bright ?? 0.03} contrast={fx.contrast ?? 0.04} sat={fx.sat ?? 0.22} vignette={0.25} grain={0} ca={0} />
        {(S.crowd ?? []).map((c, k) => <Crowd key={sh.id + k} {...c} t={t} beat={c.mode === "dance" ? beatAt(f) : undefined} />)}
        {(S.acts ?? []).map((a, k) => <Actor key={sh.id + k} a={a} k={k} t={t} u={u} f={f} indoor={!!inside} />)}
        <React.Fragment key={sh.id}>{S.props?.(u, t, f)}</React.Fragment>
      </ThreeCanvas>}
      {S.ui?.(sh.s, sh.e)}
      <Tafel67 f={f} />
      <Caption words={WORDS} y={S.capY ?? capY} size={92} color="#ffe23a" font={fredoka} stroke={14} big={/^huss/i} />
      <Shout f={f} />
      <Audio src={staticFile(TL.audio)} />
    </AbsoluteFill>
  );
};

/** ICH MUSS RAUS!: słowo po słowie dokładnie na dźwięk, nad głową (twarz i usta zostają odsłonięte) */
const Shout: React.FC<{ f: number }> = ({ f }) => {
  const s = SHOUTS.find((x) => f >= x.s && f < x.e + 2); if (!s) return null;
  const a = f - s.s, w = [["ICH", 13], ["MUSS", 23]] as const, r = f - s.raus, sk = r > 0 ? 9 * Math.exp(-r / 40) : 0, dx = Math.sin(f * 2.1) * sk, dy = Math.cos(f * 2.7) * sk;
  const pop = (d: number) => (d < 0 ? 0 : d < 5 ? 0.6 + 0.12 * d : Math.max(1, 1.2 - 0.05 * (d - 5))), st = (px: number): React.CSSProperties => ({ fontFamily: luckiest, WebkitTextStroke: `${px}px #111`, paintOrder: "stroke fill", lineHeight: 1 });
  return <div style={{ position: "absolute", top: 246, left: 0, right: 0, textAlign: "center", transform: `translate(${dx}px,${dy}px)` }}>
    <div style={{ display: "flex", justifyContent: "center", gap: 34, height: 118 }}>{w.map(([x, d]) => <span key={x} style={{ ...st(22), fontSize: 118, color: "#fff", transform: `scale(${pop(a - d)})`, opacity: a >= d ? 1 : 0 }}>{x}</span>)}</div>
    {r >= 0 && <div style={{ ...st(30), fontSize: 236, color: "#ff2d22", transform: `scale(${pop(r) * (1 + 0.0016 * r)}) rotate(-3deg)`, textShadow: "0 12px 0 rgba(0,0,0,.45)" }}>RAUS!</div>}
  </div>;
};

/** tablica busa: WAGEN + FAHRGÄSTE (górna strefa bezpieczna) */
const CK = TL.counter as { f: number; w: number; g: number }[];
const Tafel67: React.FC<{ f: number }> = ({ f }) => {
  const i = CK.map((c) => c.f <= f).lastIndexOf(true), k = CK[i]; if (!k || k.w < 0 || (f - k.f > 82 && k.g !== 2000) || SHOUTS.some((s) => f >= s.s && f < s.e)) return null;
  const p = CK[i - 1], a = Math.min(1, (f - k.f) / 22), g0 = p && p.g > 0 ? p.g : k.g, g = Math.round(g0 + (k.g - g0) * a), pop = f - k.f < 12 ? 1 + 0.16 * (1 - (f - k.f) / 12) : 1;
  const cell = (l: string, v: string, w: number) => <div style={{ width: w }}><div style={{ fontSize: 30, letterSpacing: 3, color: "#ffc21a", opacity: 0.85 }}>{l}</div><div style={{ fontSize: 76, lineHeight: 1, color: "#ffb21a", fontVariantNumeric: "tabular-nums" }}>{v}</div></div>;
  return <div style={{ position: "absolute", top: 244, left: 0, right: 0, display: "flex", justifyContent: "center" }}><div style={{ display: "flex", background: "#101418", border: "7px solid #2b2f38", borderRadius: 24, padding: "14px 26px 10px", fontFamily: fredoka, fontWeight: 700, textAlign: "center", transform: `scale(${pop})`, boxShadow: "0 10px 26px rgba(0,0,0,.4)" }}>{cell("WAGEN", String(k.w), 190)}{cell("FAHRGÄSTE", g.toLocaleString("de-DE"), 300)}</div></div>;
};
