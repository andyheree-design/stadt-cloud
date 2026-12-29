// WSPÓLNY SILNIK od E14: odcinek = folgen/<ep>.json (sceny) → tools/folge.py → public/stadt/<ep>/timeline.json. Tu nie ma nic o konkretnym odcinku.
// Kamerę liczy folge.py (ta sama liczba trafia do strażnika i do obrazu). Brakujący model = szary klocek z podpisem: szkic działa przed modelowaniem.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { fontsReady } from "./fonts";
import { R6, CAST, R6Look, rig } from "./R6";
import { Fx } from "./Fx";
import { CaptionVorbild, gruppen } from "./Caption";
import { Crowd, block } from "./Crowd";
import { Y0, Schild } from "./Welt10";
import { Strasse11, Himmel11, Licht11 } from "./Welt11";
import { ladePbr, Umgebung } from "./Pbr11";
import { ladeModelle, Modell12, NAMEN12, WELT12 } from "./Modell12";
import { Stadt12, Tag12 } from "./Stadt12";
import { Regal12 } from "./Regal12";
import { EINWOHNER, einwohnerLook } from "./Einwohner12";
import { Buehne12, Tafel } from "./e12Shots";
import { aktor9, Akteur9, menge9, Staub9 } from "./Leben9";
import { EXTRA } from "./folgeExtra";
import "./besetzung";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment

type V3 = [number, number, number];
export type FigurF = Omit<Akteur9, "p"> & { c: string; p: V3; look?: Partial<R6Look>; dann?: [number, Partial<R6Look>]; ew?: number };
export type DingF = { n: string; p: V3; r?: V3; s?: number; text?: string; w?: number; h?: number; bg?: string; fg?: string; /** ruch: dokąd, od–do (0..1 ujęcia), obroty/s */ zu?: V3; ab?: number; bis?: number; dreh?: V3 };
export type SzeneF = { ort: string; abend?: boolean; tafel?: string; figuren: FigurF[]; dinge: DingF[]; menge?: { n: number; x: [number, number]; z: [number, number]; r?: number; m?: string; masse?: any }[]; kamera: { a: V3; b: V3; l0: V3; l1: V3; fov: number; art: string }; capY: number; plan?: boolean };
type ShotF = { id: string; s: number; e: number; szene: SzeneF };
const MODELLE = new Set<string>([...NAMEN12, ...WELT12]), INNEN = ["klasse", "zimmer", "laden"];
const klemm = (x: number) => Math.max(0, Math.min(1, x)), glatt = (x: number) => { const q = klemm(x); return q * q * (3 - 2 * q); }, mix = (a: V3, b: V3, k: number) => a.map((v, i) => v + (b[i] - v) * k) as V3;

const Kamera: React.FC<{ S: SzeneF; u: number }> = ({ S, u }) => { const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl), K = S.kamera, k = K.art === "schnapp" ? 1 - (1 - u) ** 4 : glatt(u), p = mix(K.a, K.b, k), l = mix(K.l0, K.l1, k);
  gl.toneMappingExposure = INNEN.includes(S.ort) ? 1.0 : 1.05; cam.near = 0.08; cam.far = 900; cam.fov = K.fov; cam.aspect = 1080 / 1920; cam.position.set(p[0], p[1] + Y0, p[2]); cam.updateProjectionMatrix(); cam.lookAt(l[0], l[1] + Y0, l[2]); cam.updateMatrixWorld(); return null; };

const Figur: React.FC<{ a: FigurF; k: number; f: number; sh: ShotF }> = ({ a, k, f, sh }) => { const c = a.ew !== undefined ? einwohnerLook(EINWOHNER[a.ew % EINWOHNER.length].nr) : a.c, base = CAST[c]; if (!base) throw new Error("brak postaci " + c);
  const sek = (sh.e - sh.s) / 60, T = (f - sh.s) / 60, P: Akteur9 = { ...(a as any), p: [a.p[0], a.p[1] + Y0, a.p[2]], ...(a.p[1] ? { boden: a.p[1] + Y0 } : {}) }, bei = (g: number) => aktor9(P, klemm((g - sh.s) / (sh.e - sh.s)), sek, g / 60, k), q = bei(f), v = bei(Math.max(sh.s, f - 4)), A = rig(q.pose, q.uhr), B = rig(v.pose, v.uhr);
  const look: R6Look = { ...base, ...(a.look ?? {}), ...(a.dann && T >= a.dann[0] * sek ? a.dann[1] : {}) }, e = a.ew !== undefined ? EINWOHNER[a.ew % EINWOHNER.length] : null;
  return <><group position={q.p} rotation={[0, q.rotY, q.roll]} scale={q.scale}><R6 look={look} t={q.uhr} pose={{ ...q.pose, zug: [A.rArmX - B.rArmX, A.lArmX - B.lArmX, A.bodyPitch - B.bodyPitch], kopf: q.kopf, blink: !["angry", "shock", "evil"].includes(look.face ?? "") && (f / 60 + k * 1.37) % 2.7 < 0.11 }} /></group>
    {e && <Tag12 p={[q.p[0], q.p[1] + 1.42 * q.scale[1], q.p[2] + 0.05]} name={e.name} nr={e.nr} t={f / 60} s={0.55} />}<Staub9 p={q.fuss} k={q.staub} s={0.45} n={16} farbe="#e6cfae" /></>; };

const Ding: React.FC<{ d: DingF; u: number; t: number; f: number }> = ({ d, u, t, f }) => { const k = glatt((u - (d.ab ?? 0)) / Math.max(0.01, (d.bis ?? 1) - (d.ab ?? 0))), p = d.zu ? mix(d.p, d.zu, k) : d.p, D = d.dreh ?? [0, 0, 0], r = (d.r ?? [0, 0, 0]).map((v, i) => v + D[i] * t) as V3, s = d.s ?? 1;
  if (d.n.startsWith("extra:")) { const X = EXTRA[d.n.slice(6)]; if (!X) throw new Error("brak w folgeExtra: " + d.n); return <group position={p} rotation={r} scale={s}><X u={u} t={t} f={f} text={d.text} /></group>; }
  if (d.n === "schild") return <group position={p} rotation={r} scale={s}><Schild p={[0, 0, 0]} w={d.w ?? 1.2} h={d.h ?? 0.5} text={d.text ?? "?"} bg={d.bg ?? "#ffffff"} fg={d.fg ?? "#14161d"} rand="#14161d" hell /></group>;
  if (d.n === "tafel") return <Tafel text={d.text ?? "?"} p={p} s={s} />;
  if (d.n === "regal") return <Regal12 p={p} r={r} s={s} sp={2} re={3} k={3} marke={false} />;
  if (MODELLE.has(d.n)) return <Modell12 n={d.n} p={p} r={r} s={s} />;
  const w = d.w ?? 0.6, h = d.h ?? 0.5; return <group position={p} rotation={r} scale={s}><mesh position={[0, h / 2, 0]} castShadow receiveShadow><boxGeometry args={[w, h, Math.min(w, 0.6)]} /><meshStandardMaterial color="#b9bec8" roughness={0.9} /></mesh><Schild p={[0, h / 2, Math.min(w, 0.6) / 2 + 0.02]} w={w * 0.9} h={Math.min(h * 0.5, 0.3)} text={d.n.replace(/^\?/, "").toUpperCase()} bg="#ffe03a" fg="#14161d" rand="#14161d" hell /></group>; };

const Zimmer: React.FC<{ laden?: boolean; t: number; tafel?: string }> = ({ laden, t, tafel }) => <><Modell12 n="wz_boden" /><mesh position={[0, -0.03, 4.2]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[7, 3.4]} /><meshStandardMaterial color="#a8683a" roughness={0.8} /></mesh><Modell12 n="wz_decke" />{laden && [-1.75, 0, 1.75].map((x) => <Regal12 key={x} p={[x, 0, -1.72]} s={0.72} sp={2} re={3} k={3 + Math.round(x)} marke={false} />)}<Modell12 n="wz_wand" p={[0, 0, -2.0]} />{!laden && <Modell12 n="wz_schrank" p={[-1.15, 0, -1.6]} />}<Modell12 n="wz_lampe" p={[1.55, 0, -1.3]} r={[0, 0, 0.04 * Math.sin(t * 2)]} />{tafel && <Schild p={[0, 2.25, -1.85]} w={2.1} h={0.55} text={tafel} bg="#d3161f" fg="#ffffff" rand="#ffffff" hell />}</>;
const Ort: React.FC<{ S: SzeneF; t: number; f: number }> = ({ S, t, f }) => S.ort === "strasse" ? <><Strasse11 L={S.abend ? 0.2 : 1} t={t} neu frei /><Stadt12 t={t} /></> : S.ort === "zimmer" || S.ort === "laden" ? <Zimmer laden={S.ort === "laden"} t={t} tafel={S.tafel} />
  : <Buehne12 S={{ ort: S.ort, art: "push", cam: null as any, buehne: S.ort as any, tafel: S.tafel ?? undefined }} f={f - 1e6 /* poza oknami tańca E12 */} t={t} />;

export const Folge: React.FC<{ TL: any }> = ({ TL }) => {
  const f = useCurrentFrame(), t = f / 60, [ok, setOk] = useState(false), [h] = useState(() => delayRender("fonty i modele", { timeoutInMilliseconds: 110000 })), G = useMemo(() => gruppen(TL.lines), [TL]);
  useEffect(() => { Promise.all([fontsReady(), ladePbr(), ladeModelle()]).then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  const shots = TL.shots as ShotF[], sh = shots.find((s) => f >= s.s && f < s.e) ?? shots[shots.length - 1], S = sh.szene, u = klemm((f - sh.s) / (sh.e - sh.s)), sek = (sh.e - sh.s) / 60, innen = INNEN.includes(S.ort), L = S.abend ? 0.2 : 1, l = S.kamera.l0;
  return <AbsoluteFill style={{ background: "#1c7ff0" }}>
    {ok && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 50, near: 0.08, far: 900 }}>
      <Kamera S={S} u={u} /><Umgebung k={innen ? 0.34 : S.abend ? 0.2 : 0.4} />
      <group position={[0, Y0, 0]}><Licht11 c={[l[0], 0.6, Math.max(-2.5, l[2])]} R={innen ? 5 : S.plan ? 14 : 9} L={L} innen={innen} />{!innen && <Himmel11 L={L} t={t} />}<group key={sh.id}><Ort S={S} t={t} f={f} />{S.dinge.map((d, i) => <Ding key={i} d={d} u={u} t={(f - sh.s) / 60} f={f} />)}</group></group>
      <group key={sh.id + "p"}>{(S.menge ?? []).map((m, i) => <Crowd key={i} guys={menge9({ guys: block(m.n, m.x[0], m.x[1], m.z[0], m.z[1], m.r ?? 0, Y0, (m.m ?? "stare") as any), masse: m.masse }, u, sek, t)} t={t} />)}{S.figuren.map((a, k) => <Figur key={k} a={a} k={k} f={f} sh={sh} />)}</group>
      <Fx focus={S.plan ? null : [l[0], l[1] + Y0, l[2]]} bokeh={S.plan ? 0 : 0.8} aoRadius={0.8} ao={1.5} bright={-0.02} contrast={0.1} sat={0.22} vignette={0} grain={0} ca={0} bloom={0.4} bloomThr={0.88} />
    </ThreeCanvas>}
    <CaptionVorbild g={G} y={S.capY} />{TL.audio ? <Audio src={staticFile(TL.audio)} /> : null}
  </AbsoluteFill>;
};
