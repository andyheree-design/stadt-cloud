// Profil v5 (29.11.2026) — przebudowa od zera po „to w ogóle nie wygląda dobrze”.
// Styl profesjonalnego banera kanału gamingowego: złota godzina (fiolet→róż→pomarańcz), promienie słońca,
// wektorowa panorama miasta w 2 planach z zapalonymi oknami, bokeh, ziarno; postacie w planie amerykańskim
// z kolorowym światłem konturowym (magenta/cyjan) zamiast białych obwódek; duże logo w środku strefy mobilnej.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { R6, BLOCK_CAST, R6Look, R6Pose } from "./R6";
import { V3 } from "./Locations";
import { Shades } from "./PropsE04";
import { fontsReady, luckiest, lilita } from "./fonts";

const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const Cam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.1; gl.setClearColor(0x000000, 0);
  cam.position.set(...p); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(...l); cam.updateMatrixWorld();
  return null;
};
const useFonts = () => {
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender("fonty profilu v5"));
  useEffect(() => { fontsReady().then(() => document.fonts?.ready).then(() => setReady(true)); }, []);
  useEffect(() => { if (ready) continueRender(h); }, [ready, h]);
  return ready;
};
type Who = { c: string; p: V3; r?: number; face?: string; pose?: R6Pose; shades?: boolean; t?: number };
const Person: React.FC<{ w: Who }> = ({ w }) => {
  const look: R6Look = { ...BLOCK_CAST[w.c], ...(w.face ? { face: w.face as any } : {}) };
  return <group position={w.p} rotation={[0, w.r ?? 0, 0]}>
    <R6 look={look} t={w.t ?? 0} pose={w.pose ?? {}} position={[0, 0, 0]} rotY={0} />
    {w.shades && <Shades p={[0, 0.955, 0.13]} />}
  </group>;
};
// światło „miniaturowe”: ciepły klucz z przodu, mocne kontry magenta (prawo-tył) i cyjan (lewo-tył)
const Lights: React.FC = () => <>
  <hemisphereLight args={["#ffe9d0", "#3a1850", 0.9]} />
  <directionalLight position={[-1.2, 1.8, 3]} intensity={2.4} color="#fff0dc" />
  <directionalLight position={[3, 1.6, -2]} intensity={5.5} color="#ff4fb0" />
  <directionalLight position={[-3, 1.4, -2]} intensity={4.5} color="#3fd6ff" />
  <directionalLight position={[0, -1, 2]} intensity={0.35} color="#ffb070" />
</>;
const GL = { antialias: true, alpha: true, premultipliedAlpha: false };
const SHADOW = "drop-shadow(0 18px 28px rgba(20,4,40,.55))";
const Shot: React.FC<{ x: number; y: number; w: number; h: number; cam: { p: V3; l: V3; fov: number }; who: Who[]; f?: string }> = ({ x, y, w, h, cam, who, f }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, filter: f ?? SHADOW }}>
    <ThreeCanvas width={w} height={h} gl={GL} camera={{ fov: cam.fov, near: 0.02, far: 50 }} style={{ position: "absolute", inset: 0 }}>
      <Cam {...cam} /><Lights />
      {who.map((p, k) => <Person key={k} w={p} />)}
    </ThreeCanvas>
  </div>
);

/** tło: niebo złotej godziny + promienie + słońce + panorama + bokeh + ziarno */
const Sky: React.FC<{ w: number; h: number; sx: number; sy: number; horizon: number; seed?: number }> = ({ w, h, sx, sy, horizon, seed = 0 }) => {
  const layer = (n: number, y0: number, hMin: number, hMax: number, col: string, win: number, s: number) => {
    const out: React.ReactNode[] = []; let x = -20, k = 0;
    while (x < w + 20 && k < n) {
      const bw = 70 + rnd(s + k * 3) * 150, bh = hMin + rnd(s + k * 3 + 1) * (hMax - hMin), top = y0 - bh;
      out.push(<rect key={`b${k}`} x={x} y={top} width={bw} height={h - top} fill={col} />);
      if (rnd(s + k * 7) > 0.6) out.push(<rect key={`a${k}`} x={x + bw * 0.45} y={top - 40} width={4} height={40} fill={col} />);
      for (let wy = top + 22; wy < y0 + 200; wy += 34) for (let wx = x + 14; wx < x + bw - 18; wx += 26)
        if (rnd(s + wx * 0.37 + wy * 0.11) > 1 - win) out.push(<rect key={`w${k}-${wx}-${wy}`} x={wx} y={wy} width={12} height={16} rx={2} fill="#ffd36a" opacity={0.55 + rnd(wx + wy) * 0.45} />);
      x += bw + 6 + rnd(s + k) * 24; k++;
    }
    return out;
  };
  return <AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg,#140838 0%,#3b1475 26%,#9a2a8c 50%,#ee4f78 66%,#ff9a45 82%,#ffcf6a 100%)" }} />
    {/* promienie słońca */}
    <AbsoluteFill style={{ background: `repeating-conic-gradient(from 0deg at ${sx}px ${sy}px, rgba(255,236,190,.16) 0deg 5deg, rgba(255,236,190,0) 5deg 13deg)`,
      WebkitMaskImage: `radial-gradient(circle at ${sx}px ${sy}px, #000 0%, rgba(0,0,0,.6) 30%, transparent 65%)`, maskImage: `radial-gradient(circle at ${sx}px ${sy}px, #000 0%, rgba(0,0,0,.6) 30%, transparent 65%)` }} />
    <AbsoluteFill style={{ background: `radial-gradient(circle at ${sx}px ${sy}px, rgba(255,246,200,1) 0%, rgba(255,210,110,.85) ${h * 0.06}px, rgba(255,140,80,.35) ${h * 0.22}px, rgba(255,120,80,0) ${h * 0.5}px)` }} />
    <svg width={w} height={h} style={{ position: "absolute", inset: 0, filter: "blur(3px)" }}>{layer(60, horizon, h * 0.18, h * 0.42, "#7a2470", 0.18, 11 + seed)}</svg>
    <svg width={w} height={h} style={{ position: "absolute", inset: 0, filter: "blur(1px)" }}>{layer(60, horizon + h * 0.08, h * 0.1, h * 0.3, "#2a0f4e", 0.32, 47 + seed)}</svg>
    {/* mgiełka przy horyzoncie */}
    <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(255,150,120,0) ${((horizon - h * 0.25) / h) * 100}%, rgba(255,140,120,.28) ${(horizon / h) * 100}%, rgba(30,8,60,.0) 100%)` }} />
    {/* bokeh */}
    <AbsoluteFill style={{ filter: "blur(7px)" }}>{Array.from({ length: 34 }, (_, k) => {
      const r = 14 + rnd(k + 5 + seed) * 60;
      return <div key={k} style={{ position: "absolute", left: rnd(k + 1 + seed) * w, top: h * 0.08 + rnd(k + 2 + seed) * h * 0.8, width: r * 2, height: r * 2, borderRadius: "50%",
        background: ["#ffd36a", "#ff7ab8", "#7fe3ff", "#fff1c4"][k % 4], opacity: 0.18 + rnd(k + 3) * 0.3, mixBlendMode: "screen" }} />;
    })}</AbsoluteFill>
    {/* ziarno + winieta */}
    <svg width={w} height={h} style={{ position: "absolute", inset: 0, opacity: 0.09, mixBlendMode: "overlay" }}>
      <filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} stitchTiles="stitch" /></filter>
      <rect width="100%" height="100%" filter="url(#gr)" /></svg>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 80% at 50% 50%, rgba(0,0,0,0) 55%, rgba(14,4,36,.6) 100%)" }} />
  </AbsoluteFill>;
};

const outline = (r: number, c: string) => Array.from({ length: 32 }, (_, i) => {
  const a = (i / 32) * Math.PI * 2; return `${(Math.cos(a) * r).toFixed(1)}px ${(Math.sin(a) * r).toFixed(1)}px 0 ${c}`;
}).join(",");
const Word3D: React.FC<{ text: string; font: string; size: number; fill: string; edge: string; depth: number; ls?: number; glow?: string }> = ({ text, font, size, fill, edge, depth, ls = 0, glow }) => {
  const st = size * 0.07;
  const ext = Array.from({ length: depth }, (_, i) => `0 ${st + i + 1}px 0 ${edge}`).join(",");
  const base: React.CSSProperties = { fontFamily: font, fontSize: size, lineHeight: 1, letterSpacing: ls, whiteSpace: "nowrap", paddingTop: size * 0.08 };
  return <div style={{ position: "relative" }}>
    <div style={{ ...base, color: edge, textShadow: `${outline(st, edge)},${ext},0 ${st + depth + 16}px 36px rgba(10,2,30,.6)${glow ? `,0 0 ${size * 0.5}px ${glow}` : ""}` }}>{text}</div>
    <div style={{ ...base, position: "absolute", inset: 0, background: fill, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{text}</div>
    <div style={{ ...base, position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(255,255,255,.6) 0%, rgba(255,255,255,0) 42%)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{text}</div>
  </div>;
};
const NAVY = "#22093f";
const Logo: React.FC<{ s: number; tag?: boolean }> = ({ s, tag }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", transform: "rotate(-4deg)" }}>
    <Word3D text="IN DIESER" font={lilita} size={s * 0.4} ls={s * 0.04} fill="linear-gradient(180deg,#ffffff 30%,#ffd9f0 100%)" edge={NAVY} depth={Math.round(s * 0.045)} />
    <div style={{ marginTop: -s * 0.12 }}>
      <Word3D text="STADT" font={luckiest} size={s} ls={s * 0.03} glow="rgba(255,170,60,.55)"
        fill="linear-gradient(180deg,#fff6a0 0%,#ffd21a 38%,#ff9f0a 70%,#ff5a1f 100%)" edge={NAVY} depth={Math.round(s * 0.08)} />
    </div>
    {tag && <div style={{ marginTop: s * 0.02, fontFamily: lilita, fontSize: s * 0.19, color: "#fff", letterSpacing: 1,
      textShadow: `${outline(s * 0.022, NAVY)},0 ${s * 0.04}px 0 ${NAVY},0 10px 20px rgba(10,2,30,.6)` }}>
      Jeden Tag eine neue <span style={{ color: "#7fe9ff" }}>Geschichte</span></div>}
  </div>
);

export const StadtAvatarV3: React.FC = () => {
  const ready = useFonts();
  return (
    <AbsoluteFill style={{ background: "#3b1475", overflow: "hidden" }}>
      <Sky w={1080} h={1080} sx={540} sy={560} horizon={900} seed={3} />
      {ready && <Shot x={0} y={0} w={1080} h={1080} cam={{ p: [0.1, 0.95, 1.12], l: [-0.035, 0.9, 0], fov: 30 }}
        who={[{ c: "schueler", p: [0, 0, 0], r: -0.22, face: "grin", shades: true, t: 0.4 }]} />}
    </AbsoluteFill>
  );
};

// strefa mobilna: x 507–2053, y 508–931 — twarze i logo w niej
export const StadtBannerV3: React.FC = () => {
  const ready = useFonts();
  return (
    <AbsoluteFill style={{ background: "#3b1475", overflow: "hidden" }}>
      <Sky w={2560} h={1440} sx={1280} sy={780} horizon={1120} />
      {ready && <>
        {/* ekipa z prawej (drugi plan, lekko mniejsza) */}
        <Shot x={1690} y={330} w={1060} h={1110} cam={{ p: [0.3, 0.85, 4.1], l: [0.55, 0.62, 0], fov: 30 }} who={[
          { c: "lehrer", p: [1.6, 0, -0.9], r: -0.4, face: "smug", pose: { headScratch: 1 }, t: 1.5 },
          { c: "polizist", p: [0.32, 0, -0.65], r: 0.0, face: "shock", pose: { armsUp: 1 }, t: 0.7 },
          { c: "babcia", p: [-0.4, 0, 0.15], r: 0.05, face: "happy", pose: { wave: 1 }, t: 0.3 },
          { c: "kumpel", p: [1.0, 0, 0.05], r: -0.4, face: "grin", pose: { armsUp: 1 }, t: 1.1 },
        ]} />
        {/* bohater z lewej, duży */}
        <Shot x={330} y={360} w={900} h={1080} cam={{ p: [0.35, 0.82, 2.75], l: [0.05, 0.66, 0], fov: 30 }} who={[
          { c: "schueler", p: [0, 0, 0], r: 0.32, face: "grin", pose: { wave: 1 }, shades: true, t: 0.45 },
        ]} />
      </>}
      {/* pierwszy plan: stopy postaci giną w ciemnym planie (zamiast lewitować nad miastem) */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(20,6,45,0) 66%, rgba(20,6,45,.8) 84%, rgba(14,4,32,.95) 100%)" }} />
      {ready && <div style={{ position: "absolute", left: 800, top: 490, width: 900, height: 450, display: "flex", justifyContent: "center", alignItems: "center" }}>
        <Logo s={225} tag />
      </div>}
    </AbsoluteFill>
  );
};
