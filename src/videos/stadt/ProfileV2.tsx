// Profil v4 (29.11.2026): ogólny branding kanału (nie odcinek), wygląd „profesjonalnej miniatury”:
// mocno rozmyte miasto (głębia ostrości) → ekipa w półrozmyciu → ostry bohater z miękkim cieniem → logotyp
// z krojów google/fonts (Luckiest Guy + Lilita One) z gładkim konturem, ekstruzją i szklaną plakietką.
// StadtAvatarV2 1080x1080 (czytelny w kółku 100 px), StadtBannerV2 2560x1440 (twarz + logo w strefie 1546x423).
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { R6, BLOCK_CAST, R6Look, R6Pose } from "./R6";
import { LOCATIONS, V3 } from "./Locations";
import { Shades } from "./PropsE04";
import { fontsReady, luckiest, lilita } from "./fonts";

const Cam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl);
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.05; gl.setClearColor(0x000000, 0);
  cam.position.set(...p); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(...l); cam.updateMatrixWorld();
  return null;
};
const useFonts = () => {
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender("fonty profilu"));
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
// oświetlenie studyjne: klucz ciepły z lewej, kontra (rim) zimna z tyłu-prawej, wypełnienie od dołu
const Lights: React.FC = () => <>
  <hemisphereLight args={["#fff8e6", "#4a3a5a", 1.0]} />
  <directionalLight position={[-2, 2.5, 3]} intensity={2.5} color="#fff1dc" />
  <directionalLight position={[2.8, 2.2, -2.5]} intensity={3.2} color="#bfe0ff" />
  <directionalLight position={[0, -1, 2.5]} intensity={0.5} />
</>;
const GL = { antialias: true, alpha: true, premultipliedAlpha: false, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.05 };
const SOFT = (y: number, b: number, a = 0.5) => `drop-shadow(0 ${y}px ${b}px rgba(10,5,30,${a}))`;

/** rozmyte miasto (głębia ostrości obiektywu) + gradacja kolorów */
const CityBg: React.FC<{ w: number; h: number; p: V3; l: V3; fov: number; blur: number }> = ({ w, h, p, l, fov, blur }) => <>
  <AbsoluteFill style={{ filter: `blur(${blur}px) saturate(1.2) brightness(1.02)`, transform: "scale(1.06)" }}>
    <ThreeCanvas width={w} height={h} gl={GL} camera={{ fov, near: 0.05, far: 400 }} style={{ position: "absolute", inset: 0 }}>
      <Cam p={p} l={l} fov={fov} />
      <LOCATIONS.avenue.C t={0} />
    </ThreeCanvas>
  </AbsoluteFill>
</>;

/** gładki kontur z 24 cieni + ekstruzja + miękki cień; przód = gradient przez background-clip */
const outline = (r: number, c: string) => Array.from({ length: 24 }, (_, i) => {
  const a = (i / 24) * Math.PI * 2; return `${(Math.cos(a) * r).toFixed(1)}px ${(Math.sin(a) * r).toFixed(1)}px 0 ${c}`;
}).join(",");
const Word3D: React.FC<{ text: string; font: string; size: number; fill: string; edge: string; depth: number; ls?: number }> = ({ text, font, size, fill, edge, depth, ls = 0 }) => {
  const st = size * 0.075;
  const ext = Array.from({ length: depth }, (_, i) => `0 ${st + i + 1}px 0 ${edge}`).join(",");
  const base: React.CSSProperties = { fontFamily: font, fontSize: size, lineHeight: 1, letterSpacing: ls, whiteSpace: "nowrap", paddingTop: size * 0.08 };
  return <div style={{ position: "relative" }}>
    <div style={{ ...base, color: edge, textShadow: `${outline(st, edge)},${ext},0 ${st + depth + 14}px 30px rgba(10,5,30,.55)` }}>{text}</div>
    <div style={{ ...base, position: "absolute", inset: 0, background: fill, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{text}</div>
    {/* połysk na górnej połowie liter */}
    <div style={{ ...base, position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(255,255,255,.55) 0%, rgba(255,255,255,0) 45%)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{text}</div>
  </div>;
};
const NAVY = "#1d1440";
const Logo: React.FC<{ s: number }> = ({ s }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", transform: "rotate(-3deg)" }}>
    <Word3D text="IN DIESER" font={lilita} size={s * 0.42} ls={s * 0.035} fill="linear-gradient(180deg,#ffffff,#e6ecff)" edge={NAVY} depth={Math.round(s * 0.04)} />
    <div style={{ marginTop: -s * 0.1 }}>
      <Word3D text="STADT" font={luckiest} size={s} ls={s * 0.02} fill="linear-gradient(180deg,#fff27a 0%,#ffd000 40%,#ff9a00 75%,#ff5e00 100%)" edge={NAVY} depth={Math.round(s * 0.07)} />
    </div>
  </div>
);

export const StadtAvatarV2: React.FC = () => {
  const ready = useFonts();
  return (
    <AbsoluteFill style={{ background: "#ffcf3a" }}>
      {ready && <CityBg w={1080} h={1080} p={[0, 1.2, -2.5]} l={[0, 2.2, -14]} fov={50} blur={16} />}
      {/* ciepła poświata za głową — kontrast twarzy w kółku 100 px */}
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 42%, rgba(255,228,90,.95) 0%, rgba(255,190,40,.75) 32%, rgba(255,120,30,.25) 62%, rgba(40,20,70,.45) 100%)" }} />
      {ready && <AbsoluteFill style={{ filter: SOFT(24, 30, 0.55) }}>
        <ThreeCanvas width={1080} height={1080} gl={GL} camera={{ fov: 30, near: 0.02, far: 50 }} style={{ position: "absolute", inset: 0 }}>
          <Cam p={[-0.2, 0.86, 1.2]} l={[0, 0.93, 0]} fov={34} />
          <Lights />
          <Person w={{ c: "schueler", p: [0, 0, 0], r: -0.3, face: "grin", pose: { point: 1 }, shades: true, t: 0.4 }} />
        </ThreeCanvas>
      </AbsoluteFill>}
    </AbsoluteFill>
  );
};

// strefa bezpieczna mobilna: x 507–2053, y 508–931 (twarz bohatera + logo muszą w niej być)
const HERO: Who = { c: "schueler", p: [0.78, -0.2, 0.3], r: -0.45, face: "grin", pose: { point: 1 }, shades: true, t: 0.175 };
const SIDE: Who[] = [
  { c: "babcia", p: [-1.85, 0, -2.0], r: 0.55, face: "happy", pose: { wave: 1 }, t: 0.3 },
  { c: "polizist", p: [-2.75, 0, -3.4], r: 0.45, face: "angry", pose: { point: 1 }, t: 0.7 },
  { c: "kumpel", p: [2.35, 0, -1.7], r: -0.55, face: "shock", pose: { armsUp: 1 }, t: 1.1 },
  { c: "lehrer", p: [3.05, 0, -2.8], r: -0.5, face: "smug", pose: { headScratch: 1 }, t: 1.5 },
];
const HERO_CAM = { p: [0, 0.7, 4] as V3, l: [0, 0.88, 0] as V3, fov: 30 };
export const StadtBannerV2: React.FC = () => {
  const ready = useFonts();
  return (
    <AbsoluteFill style={{ background: "#8fc8ff" }}>
      {ready && <CityBg w={2560} h={1440} p={[0, 1.0, -2.2]} l={[0, 1.6, -14]} fov={46} blur={22} />}
      {/* gradacja: ciepłe światło za logo, chłodne przyciemnienie brzegów */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 50% 55% at 42% 50%, rgba(255,210,80,.55) 0%, rgba(255,160,60,.18) 55%, rgba(0,0,0,0) 75%), radial-gradient(ellipse 85% 90% at 50% 50%, rgba(0,0,0,0) 55%, rgba(25,12,60,.55) 100%)" }} />
      {/* ekipa w drugim planie — lekko poza ostrością */}
      {ready && <AbsoluteFill style={{ filter: `blur(5px) ${SOFT(20, 24, 0.4)}` }}>
        <ThreeCanvas width={2560} height={1440} gl={GL} camera={{ fov: 30, near: 0.05, far: 50 }} style={{ position: "absolute", inset: 0 }}>
          <Cam {...HERO_CAM} /><Lights />
          {SIDE.map((w, k) => <Person key={k} w={w} />)}
        </ThreeCanvas>
      </AbsoluteFill>}
      {/* bohater — ostry, miękki cień kontaktowy */}
      {ready && <AbsoluteFill style={{ filter: `${SOFT(30, 40, 0.55)}` }}>
        <ThreeCanvas width={2560} height={1440} gl={GL} camera={{ fov: 30, near: 0.05, far: 50 }} style={{ position: "absolute", inset: 0 }}>
          <Cam {...HERO_CAM} /><Lights />
          <Person w={HERO} />
        </ThreeCanvas>
      </AbsoluteFill>}
      <div style={{ position: "absolute", left: 540, top: 528, width: 1060, height: 390, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center" }}>
        <Logo s={200} />
        <div style={{ marginTop: 30, padding: "12px 40px", borderRadius: 999, background: "rgba(20,12,50,.62)", border: "3px solid rgba(255,255,255,.28)", backdropFilter: "blur(14px)", color: "#fff", fontFamily: lilita, fontSize: 52, letterSpacing: 1, boxShadow: "0 14px 30px rgba(10,5,30,.4)", transform: "rotate(-1.5deg)" }}>
          Jeden Tag eine neue Geschichte
        </div>
      </div>
    </AbsoluteFill>
  );
};
