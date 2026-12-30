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
export const Mem15: React.FC<{ n: Mem; p?: V3; yaw?: number; s?: number; t: number; tanz?: number; b?: number; wein?: number; sitz?: number; kopf?: [number, number]; ruhe?: boolean; armL?: number; armR?: number; mund?: number; spin?: boolean; roll?: number }> = ({ n, p = [0, 0, 0], yaw = 0, s = 1, t, tanz = 0, b = 0, wein = 0, sitz = 0, kopf = [0, 0], ruhe, armL = 0, armR = 0, mund = 0, spin = false, roll = 0 }) => {
  const m = useMemo(() => { const q = M[n]; if (!q) throw new Error("najpierw ladeMemes()"); const g = q.clone(true), k: Record<string, THREE.Object3D> = {}, y: Record<string, number> = {}; g.traverse((o) => { if (o.name && !k[o.name]) { k[o.name] = o; y[o.name] = o.position.y; } }); return { g, k, y }; }, [n]);
  const { k, y } = m, w = kl(tanz), lw = b * PI, hop = Math.abs(S(lw)), dreh = (a: string, x: number, yy = 0, z = 0) => k[a]?.rotation.set(x, yy, z);
  const atem = 1 + 0.012 * S(t * 2.2), blink = !ruhe && (t + n.length * 0.7) % 3.1 < 0.11 ? 1 : wein > 0.3 ? 0.45 : 0.001;
  for (const l of ["lid_l", "lid_r"]) k[l]?.scale.set(blink < 0.01 ? 0.001 : 1, blink < 0.01 ? 0.001 : blink, blink < 0.01 ? 0.001 : 1);
  // Phase zero is a planted beat. The free leg kicks on the off-beat.
  const papa = n === "kartoffel", tree = n === "baum", giant = n === "tungtung";
  const ease = (u: number) => {const a=kl(u);return a*a*(3-2*a);};
  const u = b - Math.floor(b);
  const side = S(lw), accent = Math.cos(lw*2), half = S(lw*.5), swing = S(lw-.28);
  const air = Math.max(0, 1 - ((u-.5)/.43)**2);
  const burst = ease((b+.2)*4) * w;
  const lean = (papa ? .235:tree ? .205:giant ? .095:.18)*swing*w;
  const stride = (papa ? .12:tree ? .115:giant ? .075:.125)*w;
  const lift = w*air*(papa ? .155:tree ? .19:giant ? .067:.18)*(1+.23*half);
  const turn = spin && b>=0 ? 2*PI*ease((b-1.06)/1.62)*w : 0;
  const twist = (papa ? .48:tree ? .41:giant ? .24:.42)*side*w + .115*burst*S(lw*2-.5);
  const down= w*(1-air)*.035;
  if (k.koerper) {
    k.koerper.position.y = y.koerper - down;
    k.koerper.scale.set(1+down,atem+.025*w*air-down,1+down);
    k.koerper.rotation.set((ruhe?0:.03*S(t*1.7)*(1-w))+.2*wein+.11*w*accent,twist,lean);
  }
  k.mund?.scale.set(1,Math.max(.25,.45+.86*mund+.52*w*hop-.15*wein),1);
  for(const z of [1,-1]){
    const e=z>0?"l":"r", c=z*side, opp=z*S(lw+.22), own=z>0?armL:armR;
    const kick=Math.max(0,c), heel=Math.max(0,-c), free=kick*kick;
    // Alternating palms for 67, sweeping disco arms, star jumps and ear flicks.
    let arm:V3;
    if(giant) arm=[-w*(1.12+.87*opp+.12*accent)-own-1.9*wein,-z*.24*w,z*(.34*w+.055*S(t*2)+.18*heel*w)];
    else if(papa) arm=[-w*(.57+.56*opp+.22*accent)-own,-z*.28*w*half,z*(w*(1.37+.97*opp+.23*S(2*lw-.3))+.05*S(t*2))];
    else if(tree) arm=[-w*(.68+.46*opp)-own,z*.17*w*accent,z*((1.17+.84*opp+.34*air)*w+.06*S(t*2.1))];
    else arm=[-w*(1.43+.97*opp)-own,z*.18*half*w,z*w*(.55+.48*air+.23*c)];
    dreh("arm_"+e,...arm);
    const step = (papa?1.06:tree ? .88:giant ? .49:1.04)*free;
    dreh("bein_"+e,-1.45*sitz+w*(-step+.14*heel),z*.24*w*free,z*w*(.065+.36*free));
    dreh("unter_"+e,1.35*sitz+w*(.92*kick+.15*heel));
    dreh("ohr_"+e,-.32*w*S(lw*2-.9),0,-z*(.05*S(t*1.3)*(ruhe?0:1)+.26*w*S(lw-.6)));
    const brow="braue_"+e;
    if(k[brow]) k[brow].position.y=y[brow]+.016*w*S(lw*2-.5)+.018*wein;
    dreh(brow,0,0,z*(.075*w*side-.18*wein));
  }
  dreh("keule",.22*w*S(lw-.32),.15*w,.13*w*side);
  dreh("kopf",kopf[0]+.21*w*S(lw*2-.32),kopf[1]-.17*w*side,-.23*w*S(lw-.32));
  dreh("rock",.08*w*S(2*lw),-.56*w*S(lw-.47),-.26*w*S(lw-.39));
  dreh("stern",0,2.1*b*w,.19*w*S(lw-.52));
  dreh("schwanz",0,.45*w*S(lw*2));
  const x = stride*(.74*side+.26*half), zShift=.053*w*S(2*lw);
  return <group position={[p[0]+s*x,p[1]+s*(lift-.17*sitz*(n==="patrick"?1:0)),p[2]+s*zShift]} rotation={[0,yaw+turn,roll+.012*wein*S(t*38)]} scale={s}><primitive object={m.g} /></group>;
};

