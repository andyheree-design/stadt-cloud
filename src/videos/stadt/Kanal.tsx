// Zestaw kanału (25.12.2026): awatary 1080², baner YouTube 2560×1440, okładka TikTok E08 1080×1920 — nowe modele R7 i zwierzęta.
// Baner: strefa bezpieczna telefonu x 507–2053, y 508–931 (logo + Ben + struś), pas komputera = cała szerokość × 423 px.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { fontsReady, fredoka, luckiest } from "./fonts";
import { R6, CAST, R6Look, R6Pose, Face, canvasTex } from "./R6";
import { Town, TownKit, loadTown } from "./Town";
import { Fx } from "./Fx";
import { Crowd, block } from "./Crowd";
import { Abteil7, Sitz } from "./Bus7";
import { Maus, Haus, Strauss, Schwein } from "./Tiere";
import { Train, line, sitters, V3 } from "./Bus";
import "./e08Shots"; // rejestruje obsadę hd
import "./StadtE08"; // B-49: ochrona przed NaN

const PI = Math.PI;
const Cam: React.FC<{ p: V3; l: V3; fov: number; exp: number }> = ({ p, l, fov, exp }) => { const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl); gl.toneMappingExposure = exp; cam.far = 320; cam.position.set(...p); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(...l); cam.updateMatrixWorld(); return null; };
const Fig: React.FC<{ c: string; p: V3; r?: number; s?: number; face?: Face; pose?: R6Pose; look?: Partial<R6Look>; t?: number }> = ({ c, p, r = 0, s = 1, face, pose, look, t = 0.6 }) => <R6 look={{ ...CAST[c], ...(face ? { face } : {}), ...look }} t={t} pose={{ blink: false, ...pose }} position={p} rotY={r} scale={s} />;
const useReady = (town: boolean) => { const [kit, setKit] = useState<TownKit | null>(null), [ok, setOk] = useState(false), [h] = useState(() => delayRender("kanal")); useEffect(() => { Promise.all([fontsReady(), town ? loadTown().then(setKit) : null]).then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]); return { kit, ok }; };
const Kv: React.FC<{ w: number; h: number; children: React.ReactNode }> = ({ w, h, children }) => <ThreeCanvas width={w} height={h} shadows gl={{ antialias: false, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.4 }} camera={{ fov: 40, near: 0.05, far: 320 }}>{children}</ThreeCanvas>;
/** napis z grubym konturem i twardym cieniem (kontur pod wypełnieniem) */
const T: React.FC<{ children: React.ReactNode; size: number; c?: string; o?: string; w?: number; sh?: number; st?: React.CSSProperties; font?: string }> = ({ children, size, c = "#fff", o = "#14203f", w = 0.17, sh = 0.05, st, font = luckiest }) => <div style={{ fontFamily: font, fontSize: size, lineHeight: 0.92, color: c, WebkitTextStroke: `${size * w}px ${o}`, paintOrder: "stroke fill", textShadow: `0 ${size * sh}px 0 ${o}, 0 ${size * sh * 2}px ${size * 0.08}px rgba(0,0,0,.35)`, whiteSpace: "nowrap", ...st }}>{children}</div>;
const strahlen = (a: string, b: string) => canvasTex("strahl:" + a + b, 1024, 1024, (g) => { g.fillStyle = a; g.fillRect(0, 0, 1024, 1024); g.fillStyle = b; for (let i = 0; i < 14; i++) { const w = (i / 14) * PI * 2; g.beginPath(); g.moveTo(512, 512); g.arc(512, 512, 900, w, w + PI / 14); g.fill(); } const r = g.createRadialGradient(512, 512, 60, 512, 512, 560); r.addColorStop(0, "rgba(255,255,255,.55)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 1024, 1024); });
const Studio: React.FC<{ a: string; b: string; z: number; y: number; rim: string }> = ({ a, b, z, y, rim }) => <><hemisphereLight args={["#fff6e6", "#b98a5a", 1.7]} /><directionalLight position={[-2.2, 3.4, 4.5]} intensity={2.5} color="#fff0d8" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0006} shadow-normalBias={0.02} /><directionalLight position={[3, 2.2, -2.5]} intensity={4} color={rim} /><directionalLight position={[-3, 2, -2.5]} intensity={3} color={rim} /><mesh position={[0, y, z]}><planeGeometry args={[5, 5]} /><meshBasicMaterial map={strahlen(a, b)} toneMapped={false} /></mesh></>;

/** Awatar A: wściekły struś z otwartym dziobem */
export const KanalAvatarStrauss: React.FC = () => { const { ok } = useReady(false); return <AbsoluteFill style={{ background: "#ffc21a" }}>{ok && <Kv w={1080} h={1080}><Cam p={[0.16, 1.4, 2.75]} l={[0, 1.44, 0.9]} fov={30} exp={1.4} /><Studio a="#2f8bff" b="#1b63e0" z={-1.6} y={1.44} rim="#fff0b8" /><Strauss p={[0, 0, 0.9]} t={0.4} mood="wut" mouth={6} look={0} /><Fx bokeh={0} aoRadius={0.4} ao={1.2} bright={0.02} contrast={0.06} sat={0.24} vignette={0.12} grain={0} ca={0} /></Kv>}</AbsoluteFill>; };
/** Awatar B: Ben krzyczy, za nim struś */
export const KanalAvatarBen: React.FC = () => { const { ok } = useReady(false); return <AbsoluteFill style={{ background: "#ffc21a" }}>{ok && <Kv w={1080} h={1080}><Cam p={[-0.1, 0.92, 1.75]} l={[0.0, 0.985, 0]} fov={32} exp={1.4} /><Studio a="#ffd21f" b="#ffb400" z={-2.4} y={1.0} rim="#ffffff" /><Fig c="ben" p={[-0.02, 0, 0]} r={0.02} face="shock" pose={{ mouth: 6, armsUp: 0.3 }} /><Fx bokeh={0} aoRadius={0.4} ao={1.2} bright={0.02} contrast={0.06} sat={0.24} vignette={0.12} grain={0} ca={0} /></Kv>}</AbsoluteFill>; };

export const KanalBanner: React.FC = () => { const { kit, ok } = useReady(true); return <AbsoluteFill style={{ background: "#8fd0ff" }}>
  {ok && kit && <Kv w={2560} h={1440}><Cam p={[0, 1.0, 5.9]} l={[0, 0.95, 0.7]} fov={28} exp={2.05} /><Town kit={kit} light="day" noCars center={[0, -4]} />
    <Train cars={line(3, 0, -4.6)} led="KEIN HALT" /><Crowd guys={block(120, -3.6, 3.6, -20, -2.2, 0, 0.05)} mode="dance" t={1.3} beat={0.5} />
    <Fig c="ben" p={[-1.13, 0, 0.75]} r={0.16} face="shock" pose={{ mouth: 6, armsUp: 0.75 }} /><Strauss p={[1.14, 0, 0.75]} r={-0.14} s={0.8} t={0.4} mood="wut" mouth={6} />
    <Maus p={[-1.62, 0, 0.45]} r={0.3} s={1.12} t={0.5} dance={1} look={0.4} /><Schwein p={[1.72, 0, 0.55]} r={-0.35} s={1.2} t={0.5} dance={1} mouth={4} look={-0.3} />
    <Fig c="fahrer" p={[-2.12, 0, 0.35]} r={0.3} face="happy" pose={{ mouth: 4, wave: 1 }} /><Fig c="bodyb" p={[2.24, 0, 0.3]} r={-0.3} s={1.08} face="grin" pose={{ armsUp: 0.8 }} />
    <Fig c="oma8" p={[-1.42, 0, -0.75]} r={0.2} face="happy" pose={{ dance: 1, beat: 0.4 }} /><Fig c="baby" p={[1.45, 0.42, -0.6]} r={-0.2} s={0.72} face="happy" pose={{ armsUp: 0.9, mouth: 4 }} />
    <Fx bokeh={0} aoRadius={0.8} ao={1.7} bright={0.03} contrast={0.05} sat={0.24} vignette={0.2} grain={0} ca={0} /></Kv>}
  <AbsoluteFill style={{ background: "radial-gradient(ellipse 760px 330px at 50% 50%, rgba(12,26,62,.5), rgba(12,26,62,0) 100%)" }} />
  <div style={{ position: "absolute", left: 507, width: 1546, top: 508, height: 423, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 6 }}>
    <T size={118} st={{ letterSpacing: 4 }}>IN DIESER</T><T size={236} c="#ffd21f" st={{ letterSpacing: 6, marginTop: -4 }}>STADT</T>
    <div style={{ marginTop: 0, background: "#e3191c", border: "7px solid #14203f", borderRadius: 40, padding: "3px 30px 5px", transform: "rotate(-2deg)" }}><span style={{ fontFamily: fredoka, fontWeight: 700, fontSize: 44, color: "#fff", letterSpacing: 1 }}>HUSS! HUSS! HUSS!</span></div></div>
</AbsoluteFill>; };

export const KanalCoverE08: React.FC = () => { const { ok } = useReady(false); return <AbsoluteFill>{ok && <Kv w={1080} h={1920}><Cam p={[0.08, 1.12, 4.15]} l={[0.04, 0.98, 0.9]} fov={41} exp={1.45} /><Abteil7 t={0.4} label="LINIE 67" />
    <Crowd guys={sitters(-1.0)} mode="stare" faces={["shock", "smug", "shock"]} t={0.4} />
    <Sitz p={[0.06, 0, 1.5]} /><Fig c="ben" p={[0.06, 0.02, 1.5]} face="shock" pose={{ sit: 1, mouth: 6, armsUp: 0.8 }} />
    <Sitz p={[-0.74, 0, 1.0]} /><Maus p={[-0.68, 0.2, 1.1]} r={0.25} s={1.0} t={0.4} look={0.6} /><Haus p={[0.86, 0, 0.75]} r={-0.28} s={0.98} t={0.4} /><Strauss p={[-0.18, 0, 0.55]} r={0.05} s={1.05} t={0.4} mood="wut" />
    <Fx bokeh={0} aoRadius={0.5} ao={1.2} bright={0} contrast={0.05} sat={0.2} vignette={0.25} grain={0} ca={0} /></Kv>}
  <div style={{ position: "absolute", top: 268, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center" }}><T size={128}>ICH MUSS</T><T size={290} c="#ff2a2a" o="#fff" w={0.1} st={{ filter: "drop-shadow(0 0 0 #14203f) drop-shadow(0 10px 0 #14203f)", transform: "rotate(-3deg)", marginTop: -8 }}>RAUS!</T></div>
</AbsoluteFill>; };
