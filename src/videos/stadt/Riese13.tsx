// E13: olbrzym (tools/blender/riese2.py → public/stadt/w12/riese*.glb) i miasteczko na jego nosie. 1 j. modelu = G metrów miasta; (0,0,0) = środek platformy, twarz w +z.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { V3 } from "./Hase9";
import { ladePbr, pbr, Umgebung } from "./Pbr11";
import { ladeModelle, Modell12 } from "./Modell12";
import { Fx } from "./Fx";
import { R6, CAST } from "./R6";
import { Laden12, Lichterkette12 } from "./Stadt12";
import { tiefpunkt } from "./Leben9";
import { BEAT12 } from "./Tanz12";
import { EINWOHNER, einwohnerLook } from "./Einwohner12";
import { Tag12 } from "./Stadt12";

const MIMIK = ["siu", "froh", "zu", "boese", "hatschi"] as const;
export type Mimik13 = Partial<Record<(typeof MIMIK)[number], number>>;
const M = new Map<string, THREE.Mesh>(); let P: Promise<void> | null = null;
export const ladeRiese = () => (P ??= Promise.all(["riese", "riese_braue0", "riese_braue1", "riese_auge"].map(async (n) => { const q = await new GLTFLoader().loadAsync(staticFile(`stadt/w12/${n}.glb`)); q.scene.traverse((o) => { const e = o as THREE.Mesh; if (e.isMesh) M.set((e.material as THREE.Material).name, e); }); })).then(() => { for (const k of ["haut", "zahn", "haar", "locken", "wimpern", "chrom", "stoff", "braue0", "braue1", "auge"]) if (!M.has(k)) throw new Error("olbrzym bez części " + k); const d = M.get("haut")!.morphTargetDictionary ?? {}; MIMIK.forEach((k, i) => { if (d[k] !== i) throw new Error("mimika w innej kolejności: " + JSON.stringify(d)); }); }));
const S = THREE.MeshStandardMaterial, F = THREE.MeshPhysicalMaterial, C = new Map<string, THREE.Material>();
const mat = (k: string) => { let m = C.get(k); if (!m) { const v = { vertexColors: true }; if (k === "haut") { const { normalMap } = pbr("fabric_leather_02", 9, 9, { farbe: false }); m = new F({ ...v, roughness: 0.5, normalMap, normalScale: new THREE.Vector2(0.55, 0.55), sheen: 0.5, sheenRoughness: 0.5, sheenColor: new THREE.Color("#ff8a5a"), clearcoat: 0.12, clearcoatRoughness: 0.45 }); } else m = k === "auge" ? new F({ ...v, roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.03 }) : k === "zahn" ? new F({ ...v, roughness: 0.22, clearcoat: 0.8 }) : k === "chrom" ? new S({ ...v, metalness: 0.6, roughness: 0.05, emissive: "#cfe4ff", emissiveIntensity: 0.5 }) : k === "stoff" ? new S({ ...v, roughness: 0.9 }) : new S({ ...v, roughness: 0.36, side: THREE.DoubleSide }); C.set(k, m); } return m; };
/** blick: [w prawo, w górę] w radianach */
export const Riese13: React.FC<{ G?: number; p?: V3; r?: V3; mimik?: Mimik13; blick?: [number, number]; schielen?: number }> = ({ G = 22, p = [0, 0, 0], r = [0, 0, 0], mimik = {}, blick = [0, 0], schielen = 0 }) => {
  const T = useMemo(() => Object.fromEntries([...M.entries()].map(([k, m]) => { const e = new THREE.Mesh(m.geometry, mat(k)); e.castShadow = e.receiveShadow = true; e.frustumCulled = false; return [k, e]; })) as Record<string, THREE.Mesh>, []), auge2 = useMemo(() => T.auge.clone(), [T]);
  for (const k of ["haut", "zahn"]) MIMIK.forEach((n, i) => { T[k].morphTargetInfluences![i] = mimik[n] ?? 0; });
  const h = 0.16 * (mimik.siu ?? 0) + 0.05 * (mimik.froh ?? 0) + 0.12 * (mimik.hatschi ?? 0), w = 0.16 * (mimik.boese ?? 0);
  return <group position={p} rotation={r} scale={G}>{["haut", "zahn", "haar", "locken", "wimpern", "chrom", "stoff"].map((k) => <primitive key={k} object={T[k]} />)}
    {[T.auge, auge2].map((e, i) => <group key={i} position={[i ? 0.8 : -0.8, 0.1375, -1.4]} rotation={[-blick[1], blick[0] + (i ? -1 : 1) * schielen, 0]}><primitive object={e} /></group>)}
    {[-1, 1].map((q, i) => <group key={q} position={[q * 0.8, 0.45 + h - w * 0.5, -1.2]} rotation={[0, 0, q * w]}><group position={[-q * 0.8, -0.45, 1.2]}><primitive object={T["braue" + i]} /></group></group>)}</group>; };

export const Himmel13: React.FC<{ um?: V3 }> = ({ um = [0, 0, 0] }) => { const tex = useMemo(() => { const c = document.createElement("canvas"); c.width = 4; c.height = 512; const g = c.getContext("2d")!, q = g.createLinearGradient(0, 0, 0, 512); [[0, "#0a55cc"], [0.36, "#2d8ff5"], [0.5, "#a5dcff"], [0.56, "#ffeccb"], [1, "#fff4e0"]].forEach(([a, b]) => q.addColorStop(a as number, b as string)); g.fillStyle = q; g.fillRect(0, 0, 4, 512); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, []); return <mesh position={um}><sphereGeometry args={[850, 24, 32]} /><meshBasicMaterial map={tex} side={THREE.BackSide} toneMapped={false} depthWrite={false} fog={false} /></mesh>; };
export const Licht13: React.FC<{ c?: V3; R: number }> = ({ c = [0, 0, 0], R }) => { const d = useMemo(() => { const l = new THREE.DirectionalLight("#fff0d2", 3), v = new THREE.Vector3(-0.55, 0.62, 0.95).normalize().multiplyScalar(400); l.position.set(c[0] + v.x, c[1] + v.y, c[2] + v.z); l.target.position.set(...c); l.castShadow = true; l.shadow.mapSize.set(4096, 4096); const o = l.shadow.camera as THREE.OrthographicCamera; o.left = o.bottom = -R; o.right = o.top = R; o.near = 100; o.far = 700; l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02 + R * 0.0012; l.shadow.radius = 3; return l; }, [c.join(), R]); return <><primitive object={d} /><primitive object={d.target} /><hemisphereLight args={["#d6ebff", "#e0b48a", 1.15]} /><directionalLight color="#8fc4ff" intensity={0.9} position={[200, 120, -260]} /></>; };
/** morze chmur pod brodą i obłoki przy uszach: olbrzym wystaje ponad chmury */
export const Wolkenmeer13: React.FC<{ t: number }> = ({ t }) => <>{[...Array(16)].map((_, i) => { const vorn = i < 9, x = vorn ? (i - 4) * 27 + Math.sin(i * 7) * 9 : (i % 2 ? -1 : 1) * (78 + (i % 3) * 26), y = vorn ? -118 - (i % 3) * 9 : -40 + (i % 4) * 34, z = vorn ? 12 + (i % 3) * 14 : -70 - (i % 3) * 40; return <Modell12 key={i} n={"wolke" + (i % 3)} p={[x + Math.sin(t * 0.4 + i) * 2, y + Math.sin(t * 0.7 + i * 2) * 1.2, z]} r={[0, i * 0.3, 0]} s={vorn ? 8.5 : 6} />; })}</>;

const HAUS: [string, number, number, number, string?, string?][] = [["spaeti", -4.1, -2.4, 0, "spaeti"], ["wohn1", -8, -1.4, 0.35], ["baecker", 4.1, -2.4, 0, "baecker"], ["wohn2", 8, -1.4, -0.35], ["blumen", -9.6, 3.2, 1.25, "blumen"], ["barber", 9.6, 3.2, -1.25]];
/** miasteczko na nosie: 24 × 26 m, plac z przodu; m = metry miasta */
export const NasenStadt13: React.FC<{ t: number }> = ({ t }) => { const boden = useMemo(() => { const s = new THREE.Shape(); s.absellipse(0, 0, 13, 13.6, 0, Math.PI * 2, false, 0); const g = new THREE.ExtrudeGeometry(s, { depth: 1.5, bevelEnabled: true, bevelSize: 0.35, bevelThickness: 0.3, bevelSegments: 3, curveSegments: 48 }); g.rotateX(-Math.PI / 2); g.translate(0, -1.8, 0); return g; }, []), stein = useMemo(() => { const { normalMap } = pbr("plastered_wall", 0.25, 0.25, { farbe: false }); return new S({ color: "#c9ae8c", roughness: 0.9, normalMap }); }, []);
  return <group position={[0, 0, 3.6]}><mesh geometry={boden} material={stein} receiveShadow castShadow />
    <Modell12 n="turm" p={[0, 0, -7]} s={0.72} />{HAUS.map(([n, x, z, r, art, text], i) => <group key={i} position={[x, 0, z]} rotation={[0, r, 0]}><Modell12 n={"haus_" + n} s={0.96} />{art && <Laden12 nurText p={[0, 0, 0]} art={art as any} t={t} text={text} />}</group>)}
    <Modell12 n="baum" p={[-5.6, 0, 6.6]} s={1.15} r={Math.sin(t * 2) * 0.03} /><Modell12 n="baum" p={[6.4, 0, 6.9]} s={1.25} r={1} />{[[-3, 3], [3, 3], [-7.4, 9], [7.6, 8.6]].map(([x, z], i) => <Modell12 key={i} n="laterne" p={[x, 0, z]} r={i} />)}
    <Modell12 n="stand0" p={[-7.6, 0, 6.2]} r={0.9} /><Modell12 n="cafe" p={[6.6, 0, 3.6]} r={-0.5} /><Modell12 n="bus" p={[1.2 + Math.sin(t * 0.9) * 2, 0, 1.4]} s={1} /><Modell12 n="auto" p={[-4.6, 0, 9.4]} r={0.5} farbe="#ff4d3d" /><Modell12 n="bank" p={[4.4, 0, 9.6]} r={-0.5} /><Modell12 n="konfetti0" p={[0, 0, 6]} />
    <Lichterkette12 a={[-3.6, 4.6, 0.6]} b={[3.6, 4.6, 0.6]} t={t} /><Lichterkette12 a={[-7.6, 4.4, 2]} b={[-2.6, 3.2, 5]} t={t + 1} /></group>; };

const Bereit: React.FC<{ children: React.ReactNode }> = ({ children }) => { const [ok, setOk] = useState(false), [h] = useState(() => delayRender("olbrzym")); useEffect(() => { Promise.all([ladePbr(), ladeModelle(), ladeRiese()]).then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]); return ok ? <>{children}</> : null; };
const Kam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => { const { camera, gl } = useThree(), c = camera as THREE.PerspectiveCamera; gl.toneMappingExposure = 1.05; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.5; c.far = 1800; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); return null; };
type B = { p: V3; l: V3; fov: number; R: number; mimik: Mimik13; blick: [number, number]; schielen?: number; leute?: boolean };
const BILD: B[] = [
  { p: [0, 34, 214], l: [0, 0, 0], fov: 52, R: 120, mimik: { froh: 0.6 }, blick: [0, -0.22], schielen: 0.24 },
  { p: [0, 15, 38], l: [0, 5.2, -8], fov: 56, R: 60, mimik: {}, blick: [0, 0.02], schielen: 0.34, leute: true },
  { p: [26, -26, 196], l: [0, -6, 0], fov: 54, R: 120, mimik: { siu: 1 }, blick: [0, 0.1] },
  { p: [-172, 52, 96], l: [0, 0, -14], fov: 50, R: 120, mimik: { boese: 1 }, blick: [-0.3, 0] },
];
const Leute: React.FC<{ t: number }> = ({ t }) => <>{["ben", "oma8", "doener11", "lehrer11", "mayor8", "lena8"].map((c, k) => { const q = { tanz: 1, stil: k * 3, beat: t / BEAT12 + k * 0.1 } as any, s = 1.7; return <group key={c} position={[(k - 2.5) * 1.75, 0, 12.4 + (k % 2) * 1.3]}><group position={[0, -tiefpunkt(q, t) * s, 0]} scale={s}><R6 look={CAST[c]} pose={q} t={t} rotY={(k - 2.5) * -0.12} /></group></group>; })}{EINWOHNER.slice(3, 7).map((e, k) => { const q = { tanz: 1, stil: k * 4 + 1, beat: t / BEAT12 } as any, s = 1.5, p: V3 = [(k - 1.5) * 3.2, 0, 9.2]; return <group key={e.nr} position={p}><group position={[0, -tiefpunkt(q, t) * s, 0]} scale={s}><R6 look={CAST[einwohnerLook(e.nr)]} pose={q} t={t} /></group><Tag12 p={[0, 2.2, 0]} name={e.name} nr={e.nr} t={t} s={1.3} /></group>; })}</>;
export const RIESE_PROBE: React.FC[] = BILD.map((b) => () => { const t = 1.3; return <AbsoluteFill style={{ background: "#2d8ff5" }}><Bereit><ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 50, near: 0.5, far: 1800 }}><Kam p={b.p} l={b.l} fov={b.fov} /><Umgebung k={0.4} /><Licht13 R={b.R} c={b.leute ? [0, 4, 4] : [0, 0, -10]} /><Himmel13 /><Wolkenmeer13 t={t} /><Riese13 mimik={b.mimik} blick={b.blick} schielen={b.schielen} /><NasenStadt13 t={t} />{b.leute && <Leute t={t} />}<Fx focus={null as any} bokeh={0} aoRadius={b.leute ? 1.5 : 6} ao={1.4} bright={-0.02} contrast={0.1} sat={0.2} vignette={0} grain={0} ca={0} bloom={0.35} bloomThr={0.9} /></ThreeCanvas></Bereit></AbsoluteFill>; });
