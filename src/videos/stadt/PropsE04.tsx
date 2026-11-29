// E04 „Sterne” — rekwizyty: gwiazdki poszukiwania nad głową, radiowóz, helikopter z reflektorem, monitor ratusza,
// budka z Dönerem, skuter inwalidzki, sygnalizator, szafa z teczką, tablica z paskiem postępu, konfetti.
import React, { useMemo } from "react";
import * as THREE from "three";
import { RoundedBox } from "@react-three/drei";
import { ctex } from "./Tex";

type V3 = [number, number, number];
const FONT = "'Poppins Local', 'Nunito', 'Arial Black', Arial, sans-serif";
const M: React.FC<{ c?: string; map?: THREE.Texture; e?: string; ei?: number; rough?: number; metal?: number }> = ({ c = "#fff", map, e, ei = 0, rough = 0.7, metal = 0 }) =>
  <meshStandardMaterial color={c} map={map} emissive={e ?? "#000"} emissiveIntensity={ei} roughness={rough} metalness={metal} toneMapped={!e} />;
export const Bx: React.FC<{ p: V3; s: V3; c?: string; r?: number; ry?: number; rx?: number; e?: string; ei?: number; map?: THREE.Texture }> = ({ p, s, c, r = 0, ry = 0, rx = 0, e, ei, map }) => r > 0
  ? <RoundedBox args={s} radius={Math.min(r, Math.min(...s) / 2 - 0.001)} smoothness={3} position={p} rotation={[rx, ry, 0]} castShadow receiveShadow><M c={c} e={e} ei={ei} map={map} /></RoundedBox>
  : <mesh position={p} rotation={[rx, ry, 0]} castShadow receiveShadow><boxGeometry args={s} /><M c={c} e={e} ei={ei} map={map} /></mesh>;
const Cy: React.FC<{ p: V3; r: number; h: number; c: string; rz?: number; rx?: number; seg?: number; e?: string; ei?: number }> = ({ p, r, h, c, rz = 0, rx = 0, seg = 24, e, ei }) =>
  <mesh position={p} rotation={[rx, 0, rz]} castShadow><cylinderGeometry args={[r, r, h, seg]} /><M c={c} e={e} ei={ei} /></mesh>;

/** napis na płaskiej teksturze (cache po treści) */
export const label = (text: string, bg: string, fg: string, w = 1024, h = 256, px = 150, stroke = 0) => ctex(`e04|${text}|${bg}|${fg}|${w}|${h}|${px}|${stroke}`, w, h, (g) => {
  if (bg !== "none") { g.fillStyle = bg; g.fillRect(0, 0, w, h); } else g.clearRect(0, 0, w, h);
  g.textAlign = "center"; g.textBaseline = "middle"; const lines = text.split("\n");
  let size = px; g.font = `800 ${size}px ${FONT}`;
  while (size > 20 && Math.max(...lines.map((l) => g.measureText(l).width)) > w * 0.92) { size -= 4; g.font = `800 ${size}px ${FONT}`; }
  lines.forEach((l, i) => { const y = h / 2 + (i - (lines.length - 1) / 2) * size * 1.12;
    if (stroke) { g.lineWidth = stroke; g.strokeStyle = "#000"; g.lineJoin = "round"; g.strokeText(l, w / 2, y); }
    g.fillStyle = fg; g.fillText(l, w / 2, y); });
});
export const Sign: React.FC<{ p: V3; w: number; h: number; text: string; bg?: string; fg?: string; ry?: number; glow?: number; px?: number }> = ({ p, w, h, text, bg = "#ffffff", fg = "#111", ry = 0, glow = 0.35, px = 150 }) => {
  const t = label(text, bg, fg, 1024, Math.round(1024 * h / w), px);
  return <mesh position={p} rotation={[0, ry, 0]}><planeGeometry args={[w, h]} /><meshStandardMaterial map={t} emissive="#ffffff" emissiveMap={t} emissiveIntensity={glow} roughness={0.6} /></mesh>;
};

// ---------- gwiazdki poszukiwania ----------
let starGeo: THREE.ExtrudeGeometry | null = null;
const getStar = () => {
  if (!starGeo) { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 0.42 : 1; i ? s.lineTo(Math.cos(a) * r, Math.sin(a) * r) : s.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
    starGeo = new THREE.ExtrudeGeometry(s, { depth: 0.28, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.07, bevelSegments: 2 }); starGeo.center(); }
  return starGeo;
};
/** n gwiazdek w rzędzie nad głową; pops[i] = klatka (absolutna) wyskoczenia i-tej (brak = od zawsze). blink = miganie w rytm. */
export const Stars: React.FC<{ n: number; f: number; p: V3; pops?: number[]; size?: number; blink?: boolean; fps?: number }> = ({ n, f, p, pops = [], size = 0.13, blink = false, fps = 60 }) => {
  const geo = getStar(), gap = size * 2.3;
  return <group position={p}>{Array.from({ length: n }, (_, i) => {
    const at = pops[i] ?? -1e9, d = f - at; if (d < 0) return null;
    // pop: nadmiar 1.45 → sprężyna do 1
    const k = d >= 18 ? 1 : d < 5 ? (d / 5) * 1.45 : 1 + 0.45 * Math.exp(-(d - 5) / 4) * Math.cos((d - 5) / 2.2);
    const b = blink ? (Math.floor((f / fps) * 4.8 + i * 0.5) % 2 ? 1 : 0.55) : 1;
    const x = (i - (n - 1) / 2) * gap;
    return <group key={i} position={[x, Math.sin(f / fps * 3 + i) * size * 0.12, 0]} rotation={[0, Math.sin(f / fps * 2.2 + i * 0.7) * 0.5, 0]} scale={size * k}>
      <mesh geometry={geo}><meshStandardMaterial color="#ffd400" emissive="#ffb800" emissiveIntensity={0.9 * b} roughness={0.35} metalness={0.15} toneMapped={false} /></mesh>
      <mesh geometry={geo} scale={1.18} position={[0, 0, -0.06]}><meshBasicMaterial color="#1a1100" side={THREE.BackSide} /></mesh>
    </group>; })}</group>;
};

// ---------- radiowóz ----------
export const PoliceCar: React.FC<{ p: V3; ry?: number; f: number; text?: string; fps?: number }> = ({ p, ry = 0, f, text = "POLIZEI", fps = 60 }) => {
  const on = Math.floor((f / fps) * 6) % 2 === 0, side = label(text, "#ffffff", "#1f3fbf", 1024, 192, 120);
  return <group position={p} rotation={[0, ry, 0]}>
    <Bx p={[0, 0.55, 0]} s={[1.75, 0.6, 3.9]} c="#f6f6f6" r={0.18} />
    <Bx p={[0, 1.05, -0.15]} s={[1.55, 0.5, 2.0]} c="#f6f6f6" r={0.16} />
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.79, 1.07, -0.15]} rotation={[0, s * Math.PI / 2, 0]}><planeGeometry args={[1.8, 0.36]} /><M c="#6fa8d8" rough={0.15} metal={0.3} /></mesh>)}
    <mesh position={[0, 1.07, 0.86]} rotation={[-0.35, 0, 0]}><planeGeometry args={[1.4, 0.42]} /><M c="#6fa8d8" rough={0.15} metal={0.3} /></mesh>
    <Bx p={[0, 0.5, 0]} s={[1.78, 0.22, 3.92]} c="#1f3fbf" />
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.895, 0.62, 0]} rotation={[0, s * Math.PI / 2, 0]}><planeGeometry args={[3.4, 0.64]} /><meshStandardMaterial map={side} transparent roughness={0.5} /></mesh>)}
    {[[-0.8, 1.25], [0.8, 1.25], [-0.8, -1.25], [0.8, -1.25]].map(([x, z], i) => <Cy key={i} p={[x, 0.32, z]} r={0.32} h={0.25} c="#1b1b1b" rz={Math.PI / 2} />)}
    <Bx p={[-0.3, 1.38, -0.15]} s={[0.5, 0.16, 0.3]} c="#ff2a2a" e="#ff2a2a" ei={on ? 3 : 0.3} />
    <Bx p={[0.3, 1.38, -0.15]} s={[0.5, 0.16, 0.3]} c="#2a5cff" e="#2a5cff" ei={on ? 0.3 : 3} />
    <pointLight position={[-0.5, 1.8, -0.15]} color="#ff2a2a" intensity={on ? 6 : 0.3} distance={7} decay={1.4} />
    <pointLight position={[0.5, 1.8, -0.15]} color="#2a5cff" intensity={on ? 0.3 : 6} distance={7} decay={1.4} />
    {[-0.6, 0.6].map((x) => <Bx key={x} p={[x, 0.6, 1.96]} s={[0.4, 0.16, 0.04]} c="#fffbe0" e="#fff3b0" ei={1.2} />)}
  </group>;
};

// ---------- helikopter z reflektorem ----------
export const Heli: React.FC<{ p: V3; f: number; ry?: number; beam?: number; fps?: number }> = ({ p, f, ry = 0, beam = 9, fps = 60 }) => {
  const a = (f / fps) * 40;
  return <group position={p} rotation={[0, ry, 0.06 * Math.sin(f / fps * 1.3)]}>
    <Bx p={[0, 0, 0]} s={[1.5, 1.3, 2.6]} c="#1f2f5c" r={0.5} />
    <Bx p={[0, 0.1, 1.05]} s={[1.3, 0.9, 0.7]} c="#9fd3ff" r={0.3} />
    <Bx p={[0, 0.25, -2.4]} s={[0.35, 0.35, 2.6]} c="#1f2f5c" r={0.12} />
    <Bx p={[0.2, 0.55, -3.6]} s={[0.06, 0.9, 0.5]} c="#f2c230" />
    <Cy p={[0, 0.78, 0]} r={0.08} h={0.3} c="#222" />
    <group position={[0, 0.95, 0]} rotation={[0, a, 0]}>{[0, Math.PI / 2].map((r) => <mesh key={r} rotation={[0, r, 0]}><boxGeometry args={[6.5, 0.04, 0.22]} /><M c="#2a2a2a" /></mesh>)}</group>
    {[-0.55, 0.55].map((x) => <Bx key={x} p={[x, -0.85, 0]} s={[0.08, 0.08, 2.4]} c="#333" />)}
    <Bx p={[0, -0.25, 0.2]} s={[1.52, 0.22, 1.2]} c="#f2c230" />
    {/* snop światła w dół */}
    <mesh position={[0, -beam / 2 - 0.6, 0.6]}><coneGeometry args={[beam * 0.28, beam, 32, 1, true]} /><meshBasicMaterial color="#fff6c8" transparent opacity={0.22} depthWrite={false} side={THREE.DoubleSide} /></mesh>
    <spotLight position={[0, -0.6, 0.6]} target-position={[0, -beam, 0.6]} angle={0.45} penumbra={0.6} intensity={60} distance={beam * 2} color="#fff3c0" />
  </group>;
};

// ---------- sygnalizator ----------
export const TrafficLight: React.FC<{ p: V3; ry?: number; red?: boolean }> = ({ p, ry = 0, red = true }) => <group position={p} rotation={[0, ry, 0]}>
  <Cy p={[0, 1.4, 0]} r={0.07} h={2.8} c="#3a3f4a" />
  <Bx p={[0, 2.95, 0.05]} s={[0.42, 1.1, 0.3]} c="#22262e" r={0.06} />
  <mesh position={[0, 3.2, 0.21]}><circleGeometry args={[0.13, 24]} /><M c={red ? "#ff2a2a" : "#4a1010"} e="#ff2a2a" ei={red ? 2.5 : 0} /></mesh>
  <mesh position={[0, 2.7, 0.21]}><circleGeometry args={[0.13, 24]} /><M c={red ? "#103a14" : "#2ce04a"} e="#2ce04a" ei={red ? 0 : 2.5} /></mesh>
</group>;

// ---------- budka z Dönerem ----------
export const DoenerStand: React.FC<{ p: V3; f: number; ry?: number; fps?: number }> = ({ p, f, ry = 0, fps = 60 }) => <group position={p} rotation={[0, ry, 0]}>
  <Bx p={[0, 0.55, 0]} s={[3.2, 1.1, 1.0]} c="#c0392b" r={0.05} />
  <Bx p={[0, 1.13, 0.05]} s={[3.3, 0.08, 1.15]} c="#f2f2f2" />
  <Bx p={[0, 1.6, -0.55]} s={[3.2, 1.9, 0.1]} c="#f7e3b5" />
  <Bx p={[0, 2.75, 0.1]} s={[3.6, 0.55, 1.4]} c="#ffd23a" r={0.05} />
  <Sign p={[0, 2.75, 0.81]} w={3.4} h={0.5} text="DÖNER 4,50 €" bg="#ffd23a" fg="#b3261e" glow={0.4} />
  {/* obracający się szpikulec */}
  <group position={[0.9, 1.75, -0.2]} rotation={[0, (f / fps) * 1.5, 0]}>
    <mesh castShadow><cylinderGeometry args={[0.22, 0.14, 0.95, 20]} /><M c="#b8743a" rough={0.9} /></mesh>
    <Cy p={[0, 0, 0]} r={0.02} h={1.3} c="#ccc" />
  </group>
  <Bx p={[0.9, 1.75, -0.48]} s={[0.6, 1.1, 0.05]} c="#ff7a2a" e="#ff5a00" ei={0.8} />
</group>;
/** Döner w dłoni (jako dziecko ręki R6) */
export const DoenerHand: React.FC = () => <group position={[0, -0.42, 0.12]} rotation={[0.3, 0, 0]}>
  <mesh><coneGeometry args={[0.1, 0.32, 14]} /><M c="#f3d9a4" rough={0.9} /></mesh>
  <mesh position={[0, 0.1, 0]}><sphereGeometry args={[0.085, 12, 10]} /><M c="#7aa63a" rough={0.9} /></mesh>
</group>;

// ---------- skuter inwalidzki ----------
export const Scooter: React.FC<{ p: V3; ry?: number }> = ({ p, ry = 0 }) => <group position={p} rotation={[0, ry, 0]}>
  <Bx p={[0, 0.3, 0]} s={[0.8, 0.22, 1.5]} c="#e03a3a" r={0.08} />
  <Bx p={[0, 0.62, -0.35]} s={[0.62, 0.12, 0.6]} c="#222" r={0.05} />
  <Bx p={[0, 0.95, -0.65]} s={[0.62, 0.6, 0.1]} c="#222" r={0.04} />
  <Cy p={[0, 0.75, 0.55]} r={0.04} h={0.9} c="#888" rx={-0.3} />
  <Bx p={[0, 1.18, 0.68]} s={[0.6, 0.06, 0.06]} c="#333" />
  <Bx p={[0, 0.5, 0.65]} s={[0.5, 0.3, 0.3]} c="#c9a24a" r={0.05} />
  {[[-0.38, 0.5], [0.38, 0.5], [-0.38, -0.5], [0.38, -0.5]].map(([x, z], i) => <Cy key={i} p={[x, 0.15, z]} r={0.15} h={0.1} c="#1b1b1b" rz={Math.PI / 2} />)}
</group>;

// ---------- szafa z teczką „STRENG GEHEIM” ----------
export const SecretCabinet: React.FC<{ p: V3; ry?: number; open?: number }> = ({ p, ry = 0, open = 0 }) => <group position={p} rotation={[0, ry, 0]}>
  <Bx p={[0, 1.0, 0]} s={[1.2, 2.0, 0.7]} c="#8a94a6" r={0.04} />
  {[0.5, 1.15, 1.75].map((y) => <Bx key={y} p={[0, y, 0.36 + open * 0.45 * (y === 1.15 ? 1 : 0)]} s={[1.1, 0.55, 0.06]} c="#a3adbf" />)}
  <group position={[0, 1.38, 0.5 + open * 0.45]} rotation={[-0.25, 0, 0]}>
    <Bx p={[0, 0, 0]} s={[0.7, 0.5, 0.05]} c="#e8b84a" />
    <Sign p={[0, 0, 0.03]} w={0.66} h={0.2} text="STRENG GEHEIM" bg="#d1342b" fg="#ffffff" glow={0.5} />
  </group>
</group>;

// ---------- monitor ratusza ----------
const screenTex = (lines: string[], bg: string, fg: string, accent: string) => ctex(`e04scr|${lines.join("/")}|${bg}|${fg}|${accent}`, 1280, 800, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, 1280, 800);
  g.fillStyle = "#2a2f3a"; g.fillRect(0, 0, 1280, 64); g.fillStyle = "#ff5f57"; g.beginPath(); g.arc(40, 32, 12, 0, 7); g.fill();
  g.fillStyle = "#febc2e"; g.beginPath(); g.arc(76, 32, 12, 0, 7); g.fill(); g.fillStyle = "#28c840"; g.beginPath(); g.arc(112, 32, 12, 0, 7); g.fill();
  g.fillStyle = "#cfd6e4"; g.font = `700 30px ${FONT}`; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText("rathaus_intern.pdf", 150, 33);
  g.textAlign = "center"; let y = 200;
  lines.forEach((l, i) => { const big = i === 0; let s = big ? 120 : 92; g.font = `800 ${s}px ${FONT}`;
    while (g.measureText(l).width > 1180 && s > 30) { s -= 4; g.font = `800 ${s}px ${FONT}`; }
    g.fillStyle = i === lines.length - 1 && lines.length > 1 ? accent : fg; g.fillText(l, 640, y); y += s * 1.35; });
});
export const Monitor: React.FC<{ p: V3; ry?: number; lines: string[]; bg?: string; fg?: string; accent?: string; flash?: number }> = ({ p, ry = 0, lines, bg = "#0f1a2e", fg = "#ffffff", accent = "#ffd400", flash = 0 }) => {
  const t = screenTex(lines, bg, fg, accent);
  return <group position={p} rotation={[0, ry, 0]}>
    <Bx p={[0, 0, -0.05]} s={[1.72, 1.1, 0.08]} c="#1b1d22" r={0.04} />
    <mesh position={[0, 0, 0.0]}><planeGeometry args={[1.6, 1.0]} /><meshStandardMaterial map={t} emissive="#ffffff" emissiveMap={t} emissiveIntensity={0.85 + flash} toneMapped={false} /></mesh>
    <Bx p={[0, -0.7, -0.1]} s={[0.12, 0.35, 0.08]} c="#1b1d22" />
    <Bx p={[0, -0.88, -0.05]} s={[0.6, 0.04, 0.35]} c="#1b1d22" />
  </group>;
};

// ---------- tablica z paskiem postępu ----------
const progressTex = (pct: number) => ctex(`e04prog|${pct.toFixed(1)}`, 1280, 900, (g) => {
  g.fillStyle = "#101827"; g.fillRect(0, 0, 1280, 900);
  g.fillStyle = "#ffffff"; g.font = `800 84px ${FONT}`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("RELEASE-FORTSCHRITT", 640, 120);
  g.fillStyle = "#2a3550"; g.fillRect(90, 260, 1100, 130); const w = 1100 * Math.min(1, pct / 100);
  const gr = g.createLinearGradient(90, 0, 1190, 0); gr.addColorStop(0, "#ffd400"); gr.addColorStop(1, "#ff8a00"); g.fillStyle = gr; g.fillRect(90, 260, w, 130);
  g.lineWidth = 8; g.strokeStyle = "#ffffff"; g.strokeRect(90, 260, 1100, 130);
  g.fillStyle = "#ffffff"; g.font = `800 120px ${FONT}`; g.fillText(`${pct.toFixed(1).replace(".", ",")} %`, 640, 520);
  g.fillStyle = "#ff4d4d"; g.font = `800 80px ${FONT}`; g.fillText("FEHLT: 1 PERSON", 640, 680);
  // „zdjęcie” Ich: blokowa głowa w niebieskiej bluzie
  g.fillStyle = "#2f6fe0"; g.fillRect(1010, 720, 170, 150); g.fillStyle = "#f3cba4"; g.fillRect(1040, 600, 110, 110); g.fillStyle = "#6b4226"; g.fillRect(1040, 600, 110, 28);
  g.fillStyle = "#111"; g.fillRect(1065, 645, 14, 18); g.fillRect(1110, 645, 14, 18); g.fillRect(1075, 680, 40, 8);
  g.strokeStyle = "#ff4d4d"; g.lineWidth = 10; g.strokeRect(1000, 590, 190, 290);
});
export const ProgressBoard: React.FC<{ p: V3; pct: number; ry?: number; s?: number }> = ({ p, pct, ry = 0, s = 1 }) => {
  const t = progressTex(Math.round(pct * 10) / 10);
  return <group position={p} rotation={[0, ry, 0]} scale={s}>
    <Bx p={[0, 0, -0.08]} s={[4.4, 3.2, 0.12]} c="#e8e8ec" r={0.06} />
    <mesh><planeGeometry args={[4.2, 2.95]} /><meshStandardMaterial map={t} emissive="#ffffff" emissiveMap={t} emissiveIntensity={0.8} toneMapped={false} /></mesh>
    <Bx p={[-1.6, -2.4, -0.1]} s={[0.12, 1.8, 0.12]} c="#8a8f9c" /><Bx p={[1.6, -2.4, -0.1]} s={[0.12, 1.8, 0.12]} c="#8a8f9c" />
  </group>;
};

// ---------- lustro (odbicie = druga postać za ramą) ----------
export const MirrorFrame: React.FC<{ p: V3; ry?: number; w?: number; h?: number }> = ({ p, ry = 0, w = 1.3, h = 2.0 }) => <group position={p} rotation={[0, ry, 0]}>
  {[[0, h / 2, w + 0.16, 0.1], [0, -h / 2, w + 0.16, 0.1]].map(([x, y, sw, sh], i) => <Bx key={i} p={[x, y, 0]} s={[sw, sh, 0.1]} c="#e8c240" />)}
  {[-1, 1].map((s) => <Bx key={s} p={[s * w / 2, 0, 0]} s={[0.1, h, 0.1]} c="#e8c240" />)}
  <mesh position={[0, 0, -0.02]}><planeGeometry args={[w, h]} /><meshStandardMaterial color="#cfe6ff" transparent opacity={0.18} roughness={0.05} metalness={0.6} depthWrite={false} /></mesh>
</group>;

// ---------- konfetti ----------
const CONF = Array.from({ length: 160 }, (_, i) => { const r = (k: number) => { const x = Math.sin((i + 1) * 91.7 + k * 13.3) * 43758.5453; return x - Math.floor(x); };
  return { x: (r(1) - 0.5) * 12, z: (r(2) - 0.5) * 10, y0: 6 + r(3) * 5, sp: 1.2 + r(4) * 1.4, c: ["#ff4d6d", "#ffd23a", "#2f6fe0", "#3cae4a", "#b06cff", "#21c7d9"][i % 6], ph: r(5) * 6 }; });
export const Confetti: React.FC<{ p: V3; t: number; t0: number }> = ({ p, t, t0 }) => {
  const d = t - t0; if (d < 0) return null;
  return <group position={p}>{CONF.map((c, i) => { const y = c.y0 - d * c.sp * 2.2; if (y < -0.2) return null;
    return <mesh key={i} position={[c.x + Math.sin(d * 3 + c.ph) * 0.3, y, c.z]} rotation={[d * 5 + c.ph, d * 4, 0]}><planeGeometry args={[0.14, 0.08]} />
      <meshStandardMaterial color={c.c} side={THREE.DoubleSide} emissive={c.c} emissiveIntensity={0.3} /></mesh>; })}</group>;
};

/** okulary przeciwsłoneczne na głowie BLOCK (pozycja względem postaci, skala postaci 1) */
export const Shades: React.FC<{ p: V3; ry?: number }> = ({ p, ry = 0 }) => <group position={p} rotation={[0, ry, 0]}>
  {[-1, 1].map((s) => <Bx key={s} p={[s * 0.07, 0, 0]} s={[0.12, 0.07, 0.02]} c="#0a0a0a" r={0.01} />)}
  <Bx p={[0, 0.02, 0]} s={[0.3, 0.02, 0.02]} c="#0a0a0a" />
</group>;
export const useNoop = () => useMemo(() => 0, []);
