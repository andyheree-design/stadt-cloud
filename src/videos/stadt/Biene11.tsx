// E11: BIENE = typowy gangster-owad. WŁASNY projekt: twarz owada, bez podobizny jakiejkolwiek prawdziwej osoby (decyzja 27.12).
// Patrzy w +z, środek ciała w (0,0,0), wysokość ok. 1,5 przy s = 1. Ruch = czysta funkcja t.
import React from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { M7 } from "./R7";
import { Ball, Box, Eye } from "./Tiere";
import { rnd, V3 } from "./Hase9";
import { schrift } from "./Welt10";
import { Leder, Gold } from "./Pbr11";
import { Shampoo11 } from "./Dinge11";

const PI = Math.PI, GELB = "#ffbe1c", SCHW = "#1c1716", GOLD = "#f0bd3a", LEDER = "#23222b", STAHL = "#dfe8f2";
const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a: number, b: number, k: number) => a + (b - a) * k;
const cache = new Map<string, THREE.BufferGeometry>();
/** futerko: kosmyki na elipsoidzie, kolor z pasa; ohne = miejsce bez włosów (twarz) */
const flaum = (key: string, n: number, R: V3, len: number, farbe: (y: number) => string, ohne?: (d: THREE.Vector3) => boolean) => { const hit = cache.get(key); if (hit) return hit; const L: THREE.BufferGeometry[] = [], up = new THREE.Vector3(0, 1, 0), Q = new THREE.Quaternion(), M = new THREE.Matrix4();
  for (let i = 0; i < n; i++) { const y = 1 - (2 * (i + 0.5)) / n, a = i * 2.39996, q = Math.sqrt(1 - y * y), d = new THREE.Vector3(Math.cos(a) * q, y, Math.sin(a) * q); if (ohne?.(d)) continue; const l = len * (0.7 + rnd(i, 301) * 0.7), g = new THREE.ConeGeometry(len * 0.2, l, 4, 1).toNonIndexed(); g.translate(0, l * 0.34, 0);
    const dir = d.clone().add(new THREE.Vector3((rnd(i, 302) - 0.5) * 0.5, -0.35, (rnd(i, 303) - 0.5) * 0.5)).normalize(); g.applyMatrix4(M.compose(new THREE.Vector3(d.x * R[0], d.y * R[1], d.z * R[2]), Q.setFromUnitVectors(up, dir), new THREE.Vector3(1, 1, 1)));
    const c = new THREE.Color(farbe(y)).multiplyScalar(0.82 + rnd(i, 304) * 0.4), m = g.attributes.position.count, A = new Float32Array(m * 3); for (let j = 0; j < m; j++) A.set([c.r, c.g, c.b], j * 3); g.setAttribute("color", new THREE.BufferAttribute(A, 3)); L.push(g); }
  const G = mergeGeometries(L, false)!; G.computeVertexNormals(); cache.set(key, G); return G; };
const Fell: React.FC<{ g: THREE.BufferGeometry }> = ({ g }) => <mesh geometry={g} castShadow receiveShadow><meshStandardMaterial vertexColors roughness={0.85} side={2} /></mesh>;
const band = (y: number) => (Math.floor((y + 1) * 2.6) % 2 ? GELB : SCHW);

/** klinga sprężynowca w +x od (0,0,0); k 0 schowana → 1 wysunięta. Używana też jako wielki rekwizyt w hooku */
export const Klinge11: React.FC<{ k: number; s?: number; glanz?: number }> = ({ k, s = 1, glanz = -1 }) => { const g = cache.get("klinge") ?? (() => { const sh = new THREE.Shape(); sh.moveTo(0, -0.07); sh.lineTo(0.62, -0.07); sh.quadraticCurveTo(0.86, -0.05, 0.98, 0.09); sh.lineTo(0.5, 0.075); sh.lineTo(0, 0.075); sh.closePath(); const q = new THREE.ExtrudeGeometry(sh, { depth: 0.018, bevelEnabled: true, bevelSize: 0.018, bevelThickness: 0.014, bevelSegments: 2 }); q.translate(0, 0, -0.009); cache.set("klinge", q); return q; })();
  return <group scale={s}><Box p={[-0.3, 0, 0]} a={[0.66, 0.2, 0.12]} c={SCHW} rad={0.05} f="leather" />{[-0.52, -0.08].map((x) => <Ball key={x} p={[x, 0, 0.062]} s={[0.032, 0.032, 0.014]} c={GOLD} r={0.25} />)}<Box p={[0.03, 0, 0]} a={[0.07, 0.25, 0.14]} c={GOLD} rad={0.02} r={0.25} />
    <group scale={[Math.max(0.001, k), 1, 1]}><mesh geometry={g} castShadow><meshStandardMaterial color={STAHL} metalness={0.9} roughness={0.14} emissive="#9fb6d0" emissiveIntensity={0.2} /></mesh><mesh position={[0.4, 0.035, 0.026]}><boxGeometry args={[0.7, 0.012, 0.004]} /><meshStandardMaterial color="#8d9bb0" metalness={0.5} roughness={0.3} /></mesh></group>
    {glanz >= 0 && glanz <= 1 && k > 0.5 && <Funkel p={[0.08 + glanz * 0.84, 0.03, 0.08]} s={0.34 * Math.sin(glanz * PI)} />}</group>; };
/** czteroramienny błysk */
export const Funkel: React.FC<{ p: V3; s: number; c?: string }> = ({ p, s, c = "#ffffff" }) => s <= 0.002 ? null : <group position={p} scale={s} rotation={[0, 0, 0.3]}>{[0, PI / 2].map((a) => <mesh key={a} rotation={[0, 0, a]} scale={[1, 0.09, 0.09]}><octahedronGeometry args={[1, 0]} /><meshBasicMaterial color={c} toneMapped={false} /></mesh>)}<mesh scale={0.16}><sphereGeometry args={[1, 12, 10]} /><meshBasicMaterial color={c} toneMapped={false} /></mesh></group>;

export type BieneP = { p: V3; r?: number; s?: number; t: number; /** 0..6 usta */ mund?: number; /** 0 = słodka, 1 = wściekła */ zorn?: number; /** wysunięcie klingi */ klinge?: number; /** ręka wskazująca 0..1 */ zeig?: number; /** ręce za głową, nogi w górze */ chill?: number; kopf?: [number, number]; roll?: number; glanz?: number; blick?: number; sitzt?: boolean; /** prawa ręka w górze i macha 0..1 */ wink?: number; /** odcisk stempla na czole */ stempel?: boolean; pflaster?: boolean };
const Arm: React.FC<{ q: number; a: V3; b: V3; lang?: number }> = ({ q, a, b }) => { const A = new THREE.Vector3(...a), D = new THREE.Vector3(...b).sub(A), l = D.length(), Q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), D.clone().normalize());
  return <group position={a} quaternion={Q}><mesh position={[0, l / 2, 0]} castShadow><capsuleGeometry args={[0.068, l, 6, 14]} /><Leder c={LEDER} rep={1.2} /></mesh>{[-0.024, 0.024].map((x) => <mesh key={x} position={[x + q * 0.05, l / 2, 0.052]}><boxGeometry args={[0.016, l * 0.9, 0.02]} /><meshStandardMaterial color="#ffffff" /></mesh>)}<Ball p={[0, l + 0.03, 0]} s={[0.078, 0.06, 0.078]} c={GOLD} r={0.3} /><Ball p={[0, l + 0.12, 0]} s={[0.085, 0.095, 0.075]} c={SCHW} />
    {[-0.045, 0, 0.045].map((x, i) => <group key={i}><mesh position={[x, l + 0.21, 0.02]} rotation={[0.25, 0, -x * 4]} castShadow><capsuleGeometry args={[0.024, 0.06, 5, 10]} /><M7 c={SCHW} /></mesh>{i !== 1 && <mesh position={[x, l + 0.185, 0.02]} rotation={[PI / 2, 0, 0]}><torusGeometry args={[0.028, 0.01, 8, 16]} /><Gold /></mesh>}</group>)}</group>; };

export const Biene: React.FC<BieneP> = ({ p, r = 0, s = 1, t, mund = 0, zorn = 1, klinge = 1, zeig = 0, chill = 0, kopf = [0, 0], roll = 0, glanz = -1, blick = 0, sitzt, wink = 0, stempel, pflaster }) => {
  const m = klemm(mund / 5), hov = sitzt ? 0 : Math.sin(t * 6.3) * 0.035, wip = Math.sin(t * 9) * 0.02, fl = sitzt ? 0.5 : Math.sin(t * 151), blink = zorn < 0.5 && t % 1.9 < 0.09;
  const bauch = flaum("bauch", 900, [0.3, 0.36, 0.3], 0.085, band), haupt = flaum("haupt", 900, [0.41, 0.37, 0.37], 0.075, () => GELB, (d) => (d.z > 0.5 && d.y < 0.5) || d.y > 0.36);
  const hr: V3 = [mix(mix(0.47, 0.2, zeig), 0.34, chill), mix(mix(-0.12, 0.1, zeig), 0.62, chill), mix(mix(0.2, 0.62, zeig), -0.18, chill)], w = Math.sin(t * 15) * 0.1, handR: V3 = [mix(hr[0], 0.66 + w, wink), mix(hr[1], 0.42 - Math.abs(w) * 0.4, wink), mix(hr[2], 0.16, wink)], handL: V3 = [mix(-0.46, -0.34, chill), mix(-0.16 + wip, 0.62, chill), mix(0.2, -0.18, chill)];
  return <group position={[p[0], p[1] + hov * s, p[2]]} rotation={[0, r, roll]} scale={s}>
    {/* skrzydła */}
    {[-1, 1].map((q) => <group key={q} position={[q * 0.12, 0.2, -0.24]}>{[[0.62, 0.34, 0.55], [0.46, 0.26, -0.15]].map(([l, b, a], i) => <group key={i} rotation={[0, q * (0.35 + fl * 0.5), q * (a + fl * 0.16)]}><mesh position={[q * l * 0.95, 0, 0]} scale={[l, b, 0.018]}><sphereGeometry args={[1, 28, 18]} /><meshPhysicalMaterial color="#d6efff" transparent opacity={0.5} roughness={0.1} clearcoat={1} emissive="#a8d8ff" emissiveIntensity={0.18} depthWrite={false} /></mesh>{[-0.35, 0, 0.35].map((v) => <mesh key={v} position={[q * l * 0.85, v * b, 0.018]} rotation={[0, 0, q * v * 0.6]}><boxGeometry args={[l * 1.5, 0.011, 0.006]} /><meshStandardMaterial color="#6f93b0" /></mesh>)}</group>)}</group>)}
    {/* odwłok w paski i sprężynowiec zamiast żądła */}
    <group position={[0, -0.36, -0.08]} rotation={[0.32 - chill * 0.9, 0, 0]}><Ball s={[0.31, 0.37, 0.31]} c={GELB} /><Fell g={bauch} /><group position={[0, -0.3, 0]} rotation={[0, 0, -PI / 2]}><group position={[0.32, 0, 0]}><Klinge11 k={klinge} s={0.62} glanz={glanz} /></group></group></group>
    {/* nogi z białymi butami */}
    {[-1, 1].map((q) => <group key={q} position={[q * 0.15, -0.42, 0.14]} rotation={[mix(-0.35, -1.25, chill) + Math.sin(t * 7 + q) * 0.06, 0, q * 0.16]}><mesh position={[0, -0.12, 0]} castShadow><capsuleGeometry args={[0.045, 0.2, 6, 12]} /><M7 c={SCHW} /></mesh><Box p={[0, -0.29, 0.05]} a={[0.13, 0.1, 0.24]} c="#ffffff" rad={0.045} f="leather" /><Box p={[0, -0.345, 0.05]} a={[0.14, 0.03, 0.25]} c={GOLD} rad={0.012} /></group>)}
    {/* tułów: rozpięta skórzana kurtka na żółtym futrze */}
    <Ball p={[0, -0.02, 0]} s={[0.27, 0.27, 0.22]} c={GELB} f="fur" />{[-1, 1].map((q) => <group key={q}><mesh position={[q * 0.165, -0.03, 0.01]} scale={[0.18, 0.285, 0.25]} castShadow receiveShadow><sphereGeometry args={[1, 36, 24]} /><Leder c={LEDER} rep={2} /></mesh><Box p={[q * 0.115, 0.15, 0.205]} a={[0.13, 0.17, 0.035]} rot={[-0.35, q * 0.25, q * 0.5]} c="#34323f" rad={0.015} f="leather" /><Box p={[q * 0.06, -0.08, 0.235]} a={[0.014, 0.3, 0.02]} rot={[0.05, 0, q * 0.16]} c={GOLD} rad={0.004} /><mesh position={[q * 0.29, 0.09, 0]} scale={[0.12, 0.11, 0.12]} castShadow receiveShadow><sphereGeometry args={[1, 28, 20]} /><Leder c={LEDER} /></mesh>{[0, 1, 2].map((i) => <mesh key={i} position={[q * (0.25 + i * 0.045), 0.195 - i * 0.022, 0.03]} rotation={[0, 0, -q * (0.35 + i * 0.3)]} castShadow><coneGeometry args={[0.017, 0.045, 10]} /><Gold /></mesh>)}</group>)}
    <Arm q={-1} a={[-0.31, 0.07, 0.02]} b={handL} /><Arm q={1} a={[0.31, 0.07, 0.02]} b={handR} />
    {/* pas z klamrą, szampon i złożona brzytwa */}
    <mesh position={[0, -0.235, 0.01]} rotation={[PI / 2, 0, 0]} scale={[0.262, 0.235, 1]} castShadow><torusGeometry args={[1, 0.11, 10, 40]} /><meshStandardMaterial color="#3a2416" roughness={0.6} /></mesh><mesh position={[0, -0.235, 0.255]} castShadow><boxGeometry args={[0.12, 0.09, 0.03]} /><Gold /></mesh><mesh position={[0, -0.235, 0.268]}><boxGeometry args={[0.07, 0.045, 0.02]} /><meshStandardMaterial color="#3a2416" /></mesh><Shampoo11 p={[-0.255, -0.27, 0.13]} r={[0, -0.8, 0.15]} s={0.62} /><Box p={[0.24, -0.27, 0.15]} a={[0.05, 0.19, 0.03]} rot={[0, 0.7, -0.2]} c="#c4242c" rad={0.012} r={0.3} /><Box p={[0.235, -0.245, 0.17]} a={[0.03, 0.2, 0.012]} rot={[0, 0.7, -0.32]} c={STAHL} rad={0.004} r={0.2} />
    {/* gruby złoty łańcuch z literą B */}
    {[...Array(23)].map((_, i) => { const a = ((i - 11) / 11) * 1.75; return <mesh key={i} position={[Math.sin(a) * 0.215, 0.2 - Math.cos(a) * 0.17 - 0.02, 0.17 + Math.cos(a) * 0.12]} rotation={[0.3, i % 2 ? 1.2 : 0.1, a * 0.8]} castShadow><torusGeometry args={[0.03, 0.0125, 8, 16]} /><Gold /></mesh>; })}
    <group position={[wip * 0.6, -0.09, 0.315]} rotation={[-0.05, 0, wip * 3]}><mesh rotation={[PI / 2, 0, 0]} castShadow><cylinderGeometry args={[0.105, 0.105, 0.03, 32]} /><Gold /></mesh><mesh position={[0, 0, 0.018]}><circleGeometry args={[0.088, 32]} /><meshStandardMaterial map={schrift("B", { w: 256, h: 256, bg: "#ffd95e", fg: "#4a2c00", px: 210 })} roughness={0.35} /></mesh></group>
    {/* głowa */}
    <group position={[0, 0.52, 0.06]} rotation={[kopf[0] - m * 0.07, kopf[1], 0]}>
      <Ball s={[0.42, 0.38, 0.38]} c={GELB} r={0.75} /><Fell g={haupt} />
      <Ball p={[0, -0.13, 0.2]} s={[0.29, 0.185, 0.225]} c="#ffd868" />
      {[-1, 1].map((q) => <group key={q}><Eye p={[q * 0.155, 0.045, 0.305]} s={mix(0.128, 0.112, zorn)} side={q} iris="#7a3d12" lid={blink ? "#e8a514" : "#e8a514"} mood={blink ? "still" : zorn > 0.5 ? "wut" : "froh"} look={blick} />
        {blink && <Ball p={[q * 0.155, 0.045, 0.33]} s={[0.13, 0.125, 0.11]} c="#e8a514" />}
        <Ball p={[q * 0.165, -0.055, 0.335]} s={[0.1, 0.022, 0.05]} c="#d18a10" />
        <group position={[q * 0.15, mix(0.235, 0.15, zorn), 0.385]} rotation={[-0.15, q * 0.22, q * mix(-0.12, 0.5, zorn)]}><Box a={[0.235, 0.078, 0.07]} c={SCHW} rad={0.03} f="fur" />{q > 0 && <><Box p={[0.035, 0, 0.012]} a={[0.026, 0.09, 0.066]} rot={[0, 0, 0.3]} c="#ffd0b0" rad={0.008} /></>}</group></group>)}
      {/* blizna przez policzek */}
      <group position={[0.285, -0.1, 0.295]} rotation={[0, 0.7, -0.5]}><Box a={[0.014, 0.17, 0.02]} c="#d9604e" rad={0.006} />{[-0.05, 0, 0.05].map((y) => <Box key={y} p={[0, y, 0.003]} a={[0.055, 0.012, 0.02]} c="#d9604e" rad={0.004} />)}</group>
      {/* pysk: zęby, jeden złoty, dolna szczęka schodzi z dźwiękiem */}
      <group position={[0.012, -0.165, 0.405]} rotation={[0.1, 0, -0.05 * zorn]}><Ball p={[0, -0.035 * m, -0.012]} s={[0.125 + 0.02 * m, 0.022 + 0.085 * m, 0.045]} c="#3a0d10" />{m > 0.18 && <Ball p={[0, -0.07 * m - 0.012, 0.014]} s={[0.075, 0.03 * m + 0.008, 0.026]} c="#e2505c" />}
        {[-2, -1, 0, 1, 2].map((i) => <Box key={i} p={[i * 0.041, 0.006 + 0.03 * m - Math.abs(i) * 0.004, 0.03 - Math.abs(i) * 0.007]} a={[0.037, 0.036 + 0.014 * m, 0.02]} c={i === 1 ? GOLD : "#ffffff"} rad={0.007} r={i === 1 ? 0.2 : 0.35} />)}
        {m < 0.14 && <mesh position={[-0.1, -0.012, 0.075]} rotation={[PI / 2 - 0.25, 0, 0.5]} castShadow><cylinderGeometry args={[0.005, 0.009, 0.17, 8]} /><M7 c="#d9a865" /></mesh>}</group>
      {glanz >= 0 && glanz <= 1 && <Funkel p={[0.06, -0.14, 0.46]} s={0.16 * Math.sin(glanz * PI)} c="#fff3b0" />}
      {/* czapka tyłem do przodu, daszek z tyłu, złota naszywka */}
      <group position={[0, 0.1, -0.02]} rotation={[-0.16, 0, 0.05]}><mesh scale={[0.445, 0.37, 0.415]} castShadow receiveShadow><sphereGeometry args={[1, 36, 18, 0, PI * 2, 0, PI * 0.5]} /><M7 c="#17171d" f="weave" /></mesh><mesh rotation={[PI / 2, 0, 0]} scale={[0.438, 0.408, 1]} castShadow><torusGeometry args={[1, 0.055, 10, 44]} /><M7 c="#c4242c" f="rib" /></mesh><mesh position={[0, 0.0, -0.5]} rotation={[0.16, 0, 0]} scale={[0.33, 0.028, 0.27]} castShadow><sphereGeometry args={[1, 28, 14]} /><M7 c="#c4242c" f="weave" /></mesh><Ball p={[0, 0.37, 0]} s={[0.035, 0.022, 0.035]} c="#c4242c" />
        {[0, 1, 2, 3, 4, 5].map((i) => <group key={i} scale={[0.446, 0.371, 0.416]}><mesh rotation={[0, (i / 6) * PI, 0]}><torusGeometry args={[1, 0.009, 6, 40, PI]} /><meshStandardMaterial color="#3a3a46" /></mesh></group>)}<Box p={[0, 0.15, 0.385]} a={[0.17, 0.11, 0.03]} rot={[-0.38, 0, 0]} c={GOLD} rad={0.02} r={0.25} /><mesh position={[0, 0.156, 0.403]} rotation={[-0.38, 0, 0]}><planeGeometry args={[0.145, 0.085]} /><meshStandardMaterial map={schrift("BOSS", { w: 512, h: 300, bg: "#ffd95e", fg: "#1c1716", px: 170 })} roughness={0.4} /></mesh></group>
      {stempel && <group position={[0.02, 0.235, 0.36]} rotation={[-0.42, 0.04, -0.12]}><mesh position={[0, 0, 0.055]}><planeGeometry args={[0.46, 0.17]} /><meshStandardMaterial map={schrift("ENTWERTET", { w: 512, h: 190, bg: "#ffe9b0", fg: "#c4141c", rand: "#c4141c" })} roughness={0.8} /></mesh></group>}
      {pflaster && [0.55, -0.55].map((a) => <Box key={a} p={[-0.27, -0.09, 0.3]} a={[0.17, 0.055, 0.02]} rot={[0, -0.7, a]} c="#f3c9a0" rad={0.02} />)}
      {/* czułki, na jednym złoty kolczyk */}
      {[-1, 1].map((q) => <group key={q} position={[q * 0.17, 0.36, 0.1]} rotation={[0.35 + Math.sin(t * 8 + q) * 0.06, 0, -q * 0.38]}><mesh position={[0, 0.13, 0]} castShadow><capsuleGeometry args={[0.017, 0.24, 6, 10]} /><M7 c={SCHW} /></mesh><Ball p={[0, 0.29, 0.015]} s={[0.05, 0.05, 0.05]} c={SCHW} />{q > 0 && <mesh position={[0.02, 0.2, 0]} rotation={[0, 0.5, 0.2]}><torusGeometry args={[0.038, 0.01, 8, 20]} /><Gold /></mesh>}</group>)}
    </group></group>;
};
