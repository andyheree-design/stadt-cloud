// E15: Patrick, kartofel, choinka, Tung Tung Sahur (public/stadt/m15, węzły z tools/blender/{memes15,tungtung15}.py). Czysta funkcja propsów.
import React, { useMemo } from "react";
import * as THREE from "three";
import { staticFile } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
export type Mem = "patrick" | "kartoffel" | "baum" | "tungtung"; type V3 = [number, number, number];
const M: Partial<Record<Mem, THREE.Group>> = {}; let P: Promise<void> | undefined;
export const ladeMemes = () => (P ??= Promise.all((["patrick", "kartoffel", "baum", "tungtung"] as Mem[]).map(async (n) => { const g = (await new GLTFLoader().loadAsync(staticFile(`stadt/m15/${n}15.glb`))).scene;
  g.traverse((o) => { const e = o as THREE.Mesh; if (!e.isMesh) return; e.castShadow = e.receiveShadow = true; const m = e.material as THREE.MeshStandardMaterial; if (m.name === "oko") m.envMapIntensity = 4; if (m.name === "metal") m.envMapIntensity = 3; }); M[n] = g; })).then(() => undefined));
/** uderzenia na sekundę oryginalnych piosenek (out/e15/schnitt.py); Tanni w połowie tempa */
export const TAKT: Record<Mem, number> = { patrick: 117 / 60, kartoffel: 96 / 60, baum: 80.5 / 60, tungtung: 108 / 60 };
const PI = Math.PI, kl = (x: number) => Math.min(1, Math.max(0, x)), S = Math.sin;
/** tanz 0..1, b = numer uderzenia; wein = płacz; sitz = siedzi; kopf = [pochylenie, obrót]; ruhe = zero ruchu poza oddechem (Patrick) */
export const Mem15: React.FC<{ n: Mem; p?: V3; yaw?: number; s?: number; t: number; tanz?: number; b?: number; wein?: number; sitz?: number; kopf?: [number, number]; ruhe?: boolean; armL?: number; armR?: number; mund?: number; roll?: number }> = ({ n, p = [0, 0, 0], yaw = 0, s = 1, t, tanz = 0, b = 0, wein = 0, sitz = 0, kopf = [0, 0], ruhe, armL = 0, armR = 0, mund = 0, roll = 0 }) => {
  const m = useMemo(() => { const q = M[n]; if (!q) throw new Error("najpierw ladeMemes()"); const g = q.clone(true), k: Record<string, THREE.Object3D> = {}, y: Record<string, number> = {}; g.traverse((o) => { if (o.name && !k[o.name]) { k[o.name] = o; y[o.name] = o.position.y; } }); return { g, k, y }; }, [n]);
  const { k, y } = m, w = kl(tanz), lw = b * PI, hop = Math.abs(S(lw)), dreh = (a: string, x: number, yy = 0, z = 0) => k[a]?.rotation.set(x, yy, z);
  const atem = 1 + 0.012 * S(t * 2.2), blink = !ruhe && (t + n.length * 0.7) % 3.1 < 0.11 ? 1 : wein > 0.3 ? 0.45 : 0.001;
  for (const l of ["lid_l", "lid_r"]) k[l]?.scale.set(blink < 0.01 ? 0.001 : 1, blink < 0.01 ? 0.001 : blink, blink < 0.01 ? 0.001 : 1);
  if (k.koerper) { k.koerper.position.y = y.koerper + (n === "patrick" ? -0.03 : -0.02) * w * (1 - hop); k.koerper.scale.set(1 + 0.03 * w * (1 - hop), atem + 0.03 * w * hop, 1 + 0.03 * w * (1 - hop)); k.koerper.rotation.set((ruhe ? 0 : 0.03 * S(t * 1.7) * (1 - w)) + 0.2 * wein, 0.16 * S(lw) * w, 0.11 * S(lw) * w); }
  k.mund?.scale.set(1, Math.max(0.25, 0.45 + 0.9 * mund + 0.55 * w * hop - 0.15 * wein), 1);
  const A = (z: 1 | -1) => { const c = S(lw + (z > 0 ? 0 : PI)), eig = z > 0 ? armL : armR; // „67”: dłonie na zmianę góra–dół
    if (n === "tungtung") return [-(1.05 + .59*c) * w - eig - 1.9 * wein, -z*.13*w, z * (.26 * w + .047 * S(t * 1.9))]; if (n === "patrick") return [-(1.35 + 0.75 * c) * w - eig, 0, z * 0.22 * w]; if (n === "kartoffel") return [-0.5 * w * (1 + c) - eig, 0, z * (1.15 + 0.55 * c) * w + z * 0.05 * S(t * 2)]; return [-0.4 * w - eig, 0, z * (0.9 + 0.6 * c) * w + z * 0.06 * S(t * 2.1)]; };
  dreh("arm_l", ...(A(1) as V3)); dreh("arm_r", ...(A(-1) as V3));
  for (const z of [1, -1]) { const e = z > 0 ? "l" : "r", c = Math.max(0, S(lw + (z > 0 ? 0 : PI))); dreh("bein_" + e, -1.45 * sitz - 0.55 * c * w, 0, z * 0.06 * w); dreh("unter_" + e, 1.35 * sitz + 0.6 * c * w); dreh("ohr_" + e, -0.12 * w * S(lw * 2 - 0.9), 0, -z * (0.05 * S(t * 1.3) * (ruhe ? 0 : 1) + 0.16 * w * S(lw - 0.6))); }
  if(n==="tungtung"){
    dreh("keule",.14*w*S(lw-.32),.12*w,.1*w*S(lw));
    for(const z of [-1,1]){
      const key=z>0?"braue_l":"braue_r";
      if(k[key])k[key].position.y=y[key]+.012*w*S(lw*2-.5)+.018*wein;
      dreh(key,0,0,z*(.046*w*S(lw)-.18*wein));
    }
  }
  dreh("kopf", kopf[0] + 0.12 * w * S(lw * 2), kopf[1], -0.1 * w * S(lw)); dreh("rock", 0, 0.3 * w * S(lw - 0.5), 0.05 * w * S(lw)); dreh("stern", 0, t * 1.2 * w, 0); dreh("schwanz", 0, 0.3 * w * S(lw * 2));
  return <group position={[p[0], p[1] + s * (0.1 * w * hop - 0.17 * sitz * (n === "patrick" ? 1 : 0)), p[2]]} rotation={[0, yaw, roll + 0.012 * wein * S(t * 38)]} scale={s}><primitive object={m.g} /></group>; };
