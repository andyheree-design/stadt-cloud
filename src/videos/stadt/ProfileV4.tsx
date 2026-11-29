// Profil v6 (29.11.2026) — wg skilla banner-design (nextlevelbuilder/ui-ux-pro-max-skill, MIT):
// zamiast dopieszczać jeden styl → 3 RÓŻNE kierunki artystyczne do wyboru, każdy: baner 2560x1440 + awatar 1080².
//  A „Pop/Flat”   — Bold Typography + Flat: płaski żółty, ogromny czarny napis Bungee, ekipa z twardym cieniem
//  B „Neon Night” — Dark Mode/Neon: granatowa noc, neonowy szyld, postacie w kontrach różowo-cyjanowych
//  C „Comic”      — Collage/Illustrated: kadry komiksu z rastrem, każdy z inną postacią, logo w wybuchu
// Strefa bezpieczna YouTube (telefon): x 507–2053, y 508–931 — twarze i logo zawsze w niej.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { R6, BLOCK_CAST, R6Look, R6Pose } from "./R6";
import { V3 } from "./Locations";
import { Shades } from "./PropsE04";
import { fontsReady, luckiest, lilita, bungee, bangers } from "./fonts";

type Style = "pop" | "neon" | "comic";
const useFonts = () => {
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender("fonty profilu v6"));
  useEffect(() => { fontsReady().then(() => document.fonts?.ready).then(() => setReady(true)); }, []);
  useEffect(() => { if (ready) continueRender(h); }, [ready, h]);
  return ready;
};
type Who = { c: string; px: number; z?: number; r?: number; face?: string; pose?: R6Pose; shades?: boolean; t?: number };

const LIGHTS: Record<Style, React.FC> = {
  pop: () => <>
    <hemisphereLight args={["#ffffff", "#c9a24a", 1.5]} />
    <directionalLight position={[-1.5, 2, 3]} intensity={2.2} />
    <directionalLight position={[2, 1, 2]} intensity={0.6} />
  </>,
  neon: () => <>
    <hemisphereLight args={["#6a5cff", "#12081f", 0.55]} />
    <directionalLight position={[0, 1.2, 3]} intensity={1.1} color="#ffe2f4" />
    <directionalLight position={[3, 1.5, -2]} intensity={8} color="#ff3fc8" />
    <directionalLight position={[-3, 1.5, -2]} intensity={7} color="#2fe6ff" />
  </>,
  comic: () => <>
    <hemisphereLight args={["#fff4e0", "#5a4a70", 1.25]} />
    <directionalLight position={[-1.6, 2.2, 3]} intensity={2.6} color="#fff2dc" />
    <directionalLight position={[2.5, 1.5, -1.5]} intensity={2.2} color="#ffffff" />
  </>,
};
const Cam: React.FC<{ p: V3; l: V3; fov: number; tm: THREE.ToneMapping }> = ({ p, l, fov, tm }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl);
  gl.toneMapping = tm; gl.toneMappingExposure = 1.05; gl.setClearColor(0x000000, 0);
  cam.position.set(...p); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(...l); cam.updateMatrixWorld();
  return null;
};
/** Postacie ustawiane w PIKSELACH: px = środek postaci w poziomie (wsp. kontenera), faceY = wysokość twarzy (px),
 *  scale = jednostki świata na piksel. Kamera prostopadła → układ przewidywalny jak w programie graficznym. */
const Fig: React.FC<{ x: number; y: number; w: number; h: number; faceY: number; scale: number; who: Who[]; st: Style; f?: string; clip?: string }> =
  ({ x, y, w, h, faceY, scale, who, st, f, clip }) => {
    const fov = 30, d = (h * scale) / (2 * Math.tan((fov / 2) * Math.PI / 180));
    const ly = 0.9 - (h / 2 - (faceY - y)) * scale;
    const L = LIGHTS[st];
    return <div style={{ position: "absolute", left: x, top: y, width: w, height: h, filter: f, clipPath: clip }}>
      <ThreeCanvas width={w} height={h} gl={{ antialias: true, alpha: true, premultipliedAlpha: false }} camera={{ fov, near: 0.02, far: 60 }} style={{ position: "absolute", inset: 0 }}>
        <Cam p={[0, ly, d]} l={[0, ly, 0]} fov={fov} tm={st === "pop" ? THREE.NeutralToneMapping : THREE.ACESFilmicToneMapping} />
        <L />
        {who.map((p, k) => {
          const look: R6Look = { ...BLOCK_CAST[p.c], ...(p.face ? { face: p.face as any } : {}) };
          return <group key={k} position={[(p.px - x - w / 2) * scale, 0, p.z ?? 0]} rotation={[0, p.r ?? 0, 0]}>
            <R6 look={look} t={p.t ?? 0.3} pose={p.pose ?? {}} position={[0, 0, 0]} rotY={0} />
            {p.shades && <Shades p={[0, 0.955, 0.13]} />}
          </group>;
        })}
      </ThreeCanvas>
    </div>;
  };
const ring = (r: number, c: string, n = 32) => Array.from({ length: n }, (_, i) => {
  const a = (i / n) * Math.PI * 2; return `${(Math.cos(a) * r).toFixed(1)}px ${(Math.sin(a) * r).toFixed(1)}px 0 ${c}`;
}).join(",");

/* ───────────── A: POP / FLAT ───────────── */
const PINK = "#ff3d7f", INK = "#111014", YEL = "#ffd400";
const popBg = (cx: number, cy: number, r: number): React.CSSProperties => ({
  background: `radial-gradient(circle at ${cx}px ${cy}px, ${PINK} ${r}px, rgba(0,0,0,0) ${r + 1}px),
    repeating-linear-gradient(135deg, rgba(0,0,0,.045) 0 18px, rgba(0,0,0,0) 18px 44px), ${YEL}`,
});
const HARD = "drop-shadow(14px 14px 0 #111014)";
export const StadtBannerPop: React.FC = () => {
  const ready = useFonts();
  return <AbsoluteFill style={popBg(1845, 720, 300)}>
    {ready && <>
      <div style={{ position: "absolute", left: 540, top: 520, fontFamily: bungee, color: INK, lineHeight: 0.9 }}>
        <div style={{ fontSize: 96, letterSpacing: 4 }}>IN DIESER</div>
        <div style={{ fontSize: 236, letterSpacing: -4, textShadow: `10px 10px 0 ${PINK}` }}>STADT</div>
        <div style={{ marginTop: 18, display: "inline-block", background: INK, color: YEL, fontFamily: lilita, fontSize: 48, padding: "8px 30px 10px", borderRadius: 999, letterSpacing: 1 }}>
          Jeden Tag eine neue Geschichte</div>
      </div>
      <Fig st="pop" x={1440} y={0} w={1120} h={1440} faceY={680} scale={0.00175} f={HARD} who={[
        { c: "babcia", px: 1600, z: -0.5, r: 0.25, face: "happy", pose: { wave: 1 } },
        { c: "polizist", px: 2090, z: -0.5, r: -0.25, face: "shock", pose: { armsUp: 1 } },
        { c: "lehrer", px: 2330, z: -0.9, r: -0.35, face: "smug", pose: { headScratch: 1 } },
        { c: "schueler", px: 1845, z: 0.2, r: -0.1, face: "grin", pose: { point: 1 }, shades: true },
      ]} />
    </>}
  </AbsoluteFill>;
};
export const StadtAvatarPop: React.FC = () => {
  const ready = useFonts();
  return <AbsoluteFill style={popBg(540, 560, 400)}>
    {ready && <Fig st="pop" x={0} y={0} w={1080} h={1080} faceY={500} scale={0.00056} f={HARD}
      who={[{ c: "schueler", px: 540, r: -0.25, face: "grin", shades: true }]} />}
  </AbsoluteFill>;
};

/* ───────────── B: NEON NIGHT ───────────── */
const neon = (c: string, s: number) => `0 0 ${s * 0.04}px #fff, 0 0 ${s * 0.1}px ${c}, 0 0 ${s * 0.22}px ${c}, 0 0 ${s * 0.45}px ${c}`;
const NeonBg: React.FC<{ w: number; h: number; horizon: number }> = ({ w, h, horizon }) => {
  const rnd = (k: number) => { const x = Math.sin(k * 91.7 + 13.1) * 43758.5453; return x - Math.floor(x); };
  const bld = Array.from({ length: 34 }, (_, k) => ({ x: (k / 34) * w + rnd(k) * 30 - 30, bw: 60 + rnd(k + 3) * 110, bh: 120 + rnd(k + 7) * 360 }));
  return <>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 60% 50% at 50% ${horizon}px, #4a1d7a 0%, #1c0c38 45%, #08051a 100%)` }} />
    <svg width={w} height={h} style={{ position: "absolute", inset: 0 }}>
      {Array.from({ length: 90 }, (_, k) => <circle key={k} cx={rnd(k + 50) * w} cy={rnd(k + 90) * horizon * 0.7} r={rnd(k + 130) * 2 + 0.6} fill="#fff" opacity={0.3 + rnd(k) * 0.5} />)}
      {bld.map((b, k) => <g key={k}>
        <rect x={b.x} y={horizon - b.bh} width={b.bw} height={b.bh} fill="#140a2a" />
        <rect x={b.x} y={horizon - b.bh} width={b.bw} height={3} fill={k % 3 ? "#ff3fc8" : "#2fe6ff"} opacity={0.55} />
        {Array.from({ length: Math.floor(b.bh / 34) * 3 }, (_, j) => rnd(k * 31 + j) > 0.72 &&
          <rect key={j} x={b.x + 10 + (j % 3) * (b.bw - 20) / 3} y={horizon - b.bh + 16 + Math.floor(j / 3) * 34} width={(b.bw - 40) / 3} height={12}
            fill={rnd(j + k) > 0.5 ? "#ffcf6a" : "#8a7cff"} opacity={0.55} />)}
      </g>)}
    </svg>
    {/* podłoga-siatka w perspektywie */}
    <div style={{ position: "absolute", left: -w * 0.5, width: w * 2, top: horizon, height: h, transformOrigin: "50% 0", transform: "perspective(600px) rotateX(62deg)",
      background: "linear-gradient(#ff3fc8 2px, transparent 2px) 0 0/100% 80px, linear-gradient(90deg, #2fe6ff 2px, transparent 2px) 0 0/80px 100%, #0b0620", opacity: 0.55 }} />
    <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(8,5,26,0) ${horizon - 40}px, rgba(255,63,200,.35) ${horizon}px, rgba(8,5,26,0) ${horizon + 140}px)` }} />
  </>;
};
const NEONF = "drop-shadow(0 0 18px rgba(255,63,200,.35))";
export const StadtBannerNeon: React.FC = () => {
  const ready = useFonts();
  return <AbsoluteFill style={{ background: "#08051a" }}>
    <NeonBg w={2560} h={1440} horizon={930} />
    {ready && <>
      <Fig st="neon" x={0} y={0} w={2560} h={1440} faceY={690} scale={0.0016} f={NEONF} who={[
        { c: "schueler", px: 720, z: 0.1, r: -0.2, face: "grin", pose: { point: 1 }, shades: true },
        { c: "lehrer", px: 330, z: -0.6, r: 0.5, face: "smug", pose: { headScratch: 1 } },
        { c: "babcia", px: 1870, z: 0, r: -0.3, face: "happy", pose: { headScratch: 1 } },
        { c: "polizist", px: 2150, z: -0.5, r: -0.4, face: "shock", pose: { armsUp: 1 } },
      ]} />
      <div style={{ position: "absolute", left: 870, top: 515, width: 820, height: 410, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center",
        border: "6px solid #bff8ff", borderRadius: 28, boxShadow: `0 0 10px #fff, 0 0 30px #2fe6ff, 0 0 70px #2fe6ff, inset 0 0 30px rgba(47,230,255,.5)`, background: "rgba(10,4,30,.9)" }}>
        <div style={{ fontFamily: lilita, fontSize: 100, letterSpacing: 12, color: "#eaffff", textShadow: neon("#2fe6ff", 100) }}>IN DIESER</div>
        <div style={{ fontFamily: luckiest, fontSize: 220, lineHeight: 1, marginTop: -8, color: "#fff0fb", textShadow: neon("#ff3fc8", 220) }}>STADT</div>
        <div style={{ fontFamily: lilita, fontSize: 50, letterSpacing: 1, color: "#fff3cc", textShadow: neon("#ff9a2f", 50), marginTop: 6 }}>Jeden Tag eine neue Geschichte</div>
      </div>
    </>}
  </AbsoluteFill>;
};
export const StadtAvatarNeon: React.FC = () => {
  const ready = useFonts();
  return <AbsoluteFill style={{ background: "#08051a" }}>
    <NeonBg w={1080} h={1080} horizon={820} />
    <div style={{ position: "absolute", left: 90, top: 90, width: 900, height: 900, borderRadius: "50%", border: "14px solid #ffd9f4", boxShadow: "0 0 20px #fff, 0 0 60px #ff3fc8, 0 0 120px #ff3fc8, inset 0 0 60px #ff3fc8" }} />
    {ready && <Fig st="neon" x={0} y={0} w={1080} h={1080} faceY={500} scale={0.00056} f={NEONF}
      who={[{ c: "schueler", px: 540, r: -0.25, face: "grin", shades: true }]} />}
  </AbsoluteFill>;
};

/* ───────────── C: COMIC ───────────── */
const dots = (c: string, bg: string) => `radial-gradient(circle, ${c} 26%, rgba(0,0,0,0) 28%) 0 0/22px 22px, ${bg}`;
const poly = (tl: number, tr: number, bl: number, br: number, y0: number, y1: number) => `polygon(${tl}px ${y0}px, ${tr}px ${y0}px, ${br}px ${y1}px, ${bl}px ${y1}px)`;
type Panel = { t: [number, number]; b: [number, number]; bg: string; dot: string };
const G = 14, B = 9, Y0 = 24, Y1 = 1416;
const Panels: React.FC<{ ps: Panel[] }> = ({ ps }) => <>{ps.map((p, k) => <React.Fragment key={k}>
  <div style={{ position: "absolute", inset: 0, background: INK, clipPath: poly(p.t[0] + G, p.t[1] - G, p.b[0] + G, p.b[1] - G, Y0, Y1) }} />
  <div style={{ position: "absolute", inset: 0, background: dots(p.dot, p.bg), clipPath: poly(p.t[0] + G + B, p.t[1] - G - B, p.b[0] + G + B, p.b[1] - G - B, Y0 + B, Y1 - B) }} />
</React.Fragment>)}</>;
const PANELS: Panel[] = [
  { t: [0, 640], b: [0, 580], bg: "#3f7bff", dot: "rgba(255,255,255,.16)" },
  { t: [640, 1090], b: [580, 1030], bg: "#ff4b4b", dot: "rgba(255,255,255,.16)" },
  { t: [1090, 1530], b: [1030, 1470], bg: YEL, dot: "rgba(255,120,0,.28)" },
  { t: [1530, 1990], b: [1470, 1930], bg: "#9b5cff", dot: "rgba(255,255,255,.16)" },
  { t: [1990, 2560], b: [1930, 2560], bg: "#2fcf7a", dot: "rgba(255,255,255,.16)" },
];
const clipOf = (p: Panel) => poly(p.t[0] + G + B, p.t[1] - G - B, p.b[0] + G + B, p.b[1] - G - B, Y0 + B, Y1 - B);
const Burst: React.FC<{ cx: number; cy: number; r: number; n?: number; fill: string }> = ({ cx, cy, r, n = 18, fill }) => {
  const pts = Array.from({ length: n * 2 }, (_, i) => { const a = (i / (n * 2)) * Math.PI * 2, rr = i % 2 ? r * 0.72 : r * (0.95 + ((i * 37) % 10) / 60);
    return `${cx + Math.cos(a) * rr * 1.25},${cy + Math.sin(a) * rr}`; }).join(" ");
  return <polygon points={pts} fill={fill} stroke={INK} strokeWidth={10} strokeLinejoin="round" />;
};
const ComicLogo: React.FC<{ s: number }> = ({ s }) => (
  <div style={{ fontFamily: bangers, color: YEL, textAlign: "center", lineHeight: 0.92, transform: "rotate(-6deg)", letterSpacing: s * 0.02,
    textShadow: `${ring(s * 0.045, INK)}, ${s * 0.06}px ${s * 0.07}px 0 ${INK}` }}>
    <div style={{ fontSize: s * 0.45, color: "#fff" }}>IN DIESER</div>
    <div style={{ fontSize: s }}>STADT!</div>
  </div>
);
const Bubble: React.FC<{ x: number; y: number; w: number; h: number; text: string; size: number; tail: [number, number] }> = ({ x, y, w, h, text, size, tail }) => <>
  <svg style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }} width={1} height={1}>
    <path d={`M ${x + w * 0.4} ${y + h * 0.8} L ${tail[0]} ${tail[1]} L ${x + w * 0.6} ${y + h * 0.85} Z`} fill="#fff" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    <ellipse cx={x + w / 2} cy={y + h / 2} rx={w / 2} ry={h / 2} fill="#fff" stroke={INK} strokeWidth={8} />
    <ellipse cx={x + w / 2} cy={y + h / 2} rx={w / 2 - 6} ry={h / 2 - 6} fill="#fff" />
  </svg>
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: bangers, fontSize: size, color: INK, letterSpacing: 1 }}>{text}</div>
</>;
const COMICF = "drop-shadow(0 10px 0 rgba(17,16,20,.35))";
export const StadtBannerComic: React.FC = () => {
  const ready = useFonts();
  const P = PANELS;
  const fig = (p: Panel, who: Who[], faceY = 730) => <Fig st="comic" x={p.b[0]} y={0} w={p.t[1] - p.b[0]} h={1440} faceY={faceY} scale={0.0016} f={COMICF} clip={undefined} who={who} />;
  return <AbsoluteFill style={{ background: "#fff" }}>
    <Panels ps={P} />
    {/* promienie w kadrze z logo */}
    <div style={{ position: "absolute", inset: 0, clipPath: clipOf(P[2]), background: `repeating-conic-gradient(from 0deg at 1280px 720px, rgba(255,255,255,.55) 0deg 6deg, rgba(255,255,255,0) 6deg 14deg)` }} />
    {ready && <>
      <div style={{ position: "absolute", inset: 0, clipPath: clipOf(P[0]) }}>{fig(P[0], [{ c: "lehrer", px: 400, r: 0.35, face: "angry", pose: { point: 1 } }])}</div>
      <div style={{ position: "absolute", inset: 0, clipPath: clipOf(P[1]) }}>{fig(P[1], [{ c: "schueler", px: 840, r: 0.3, face: "grin", pose: { point: 1 }, shades: true }])}</div>
      <div style={{ position: "absolute", inset: 0, clipPath: clipOf(P[3]) }}>{fig(P[3], [{ c: "babcia", px: 1740, r: -0.3, face: "shock", pose: { armsUp: 1 } }])}</div>
      <div style={{ position: "absolute", inset: 0, clipPath: clipOf(P[4]) }}>{fig(P[4], [
        { c: "kumpel", px: 2420, z: -0.4, r: -0.4, face: "grin", pose: { dance: 1 } },
        { c: "polizist", px: 2160, r: -0.3, face: "angry", pose: { point: 1 } }])}</div>
      <svg width={2560} height={1440} style={{ position: "absolute", inset: 0 }}><Burst cx={1280} cy={700} r={260} fill="#ff4b4b" /></svg>
      <div style={{ position: "absolute", left: 880, top: 500, width: 800, height: 400, display: "flex", alignItems: "center", justifyContent: "center" }}><ComicLogo s={210} /></div>
      <div style={{ position: "absolute", left: 1000, top: 872, width: 560, display: "flex", justifyContent: "center" }}>
        <div style={{ background: "#fff", border: `7px solid ${INK}`, padding: "4px 20px", fontFamily: bangers, fontSize: 40, letterSpacing: 1.5, color: INK, transform: "rotate(-2deg)", boxShadow: `7px 7px 0 ${INK}` }}>
          JEDEN TAG EINE NEUE GESCHICHTE</div>
      </div>
      <Bubble x={640} y={520} w={330} h={105} text="HUSS HUSS!" size={50} tail={[800, 640]} />
    </>}
  </AbsoluteFill>;
};
export const StadtAvatarComic: React.FC = () => {
  const ready = useFonts();
  return <AbsoluteFill style={{ background: dots("rgba(255,255,255,.18)", "#3f7bff") }}>
    <div style={{ position: "absolute", inset: 0, background: `repeating-conic-gradient(from 0deg at 540px 520px, rgba(255,255,255,.22) 0deg 7deg, rgba(255,255,255,0) 7deg 16deg)` }} />
    {ready && <Fig st="comic" x={0} y={0} w={1080} h={1080} faceY={500} scale={0.00056} f="drop-shadow(0 12px 0 rgba(17,16,20,.4))"
      who={[{ c: "schueler", px: 540, r: -0.25, face: "grin", shades: true }]} />}
  </AbsoluteFill>;
};
