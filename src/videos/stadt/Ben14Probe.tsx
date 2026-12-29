// Arkusz próbny Bena (E14+): cztery strony, twarz, bluza, but, chód. Jedna klatka = jeden kadr.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Umgebung } from "./Pbr11";
import { Fx } from "./Fx";
import { FX14, Licht14 } from "./Held14";
import { ladeModelle } from "./Modell12";
import { CAST, R6, R6Pose } from "./R6";
import "./e08Shots";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
type V3 = [number, number, number]; type Kadr = { rot?: number; pose?: R6Pose; p: V3; l: V3; fov: number; t?: number };
const G = { p: [0, 0.75, 4.2] as V3, l: [0, 0.6, 0] as V3, fov: 27 };
export const BEN14: Kadr[] = [
  { ...G, rot: 0.25 }, { ...G, rot: Math.PI / 2 }, { ...G, rot: Math.PI - 0.3 }, { ...G, rot: -0.7, pose: { walk: 1 }, t: 0.21 }, { ...G, rot: 0.1, pose: { seit: 1.5, talk: 1, mouth: 3 } },
  { p: [0.35, 1.0, 1.25], l: [0, 0.98, 0], fov: 27, rot: 0.1 }, { p: [0.25, 0.72, 1.3], l: [0, 0.62, 0], fov: 25, rot: 0.12 }, { p: [0.55, 0.42, 1.1], l: [0.02, 0.1, 0.02], fov: 27, rot: 0.2 }];
const Kam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.05; c.far = 60; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Ben14Probe: React.FC = () => { const f = useCurrentFrame(), [da, setDa] = useState(false), [h] = useState(() => delayRender("Ben", { timeoutInMilliseconds: 110000 }));
  useEffect(() => { ladeModelle().then(() => { setDa(true); requestAnimationFrame(() => continueRender(h)); }); }, [h]); const b = BEN14[Math.min(f, BEN14.length - 1)], bg = "#bcd6e6";
  return <AbsoluteFill style={{ background: bg }}>{da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 30, near: 0.05, far: 60 }}><color attach="background" args={[bg]} /><Kam p={b.p} l={b.l} fov={b.fov} /><Umgebung k={0.12} /><Licht14 />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} /><meshStandardMaterial color="#b9ad9c" roughness={0.9} /></mesh><R6 look={CAST.ben} pose={b.pose ?? {}} t={b.t ?? 0.3} rotY={b.rot ?? 0} /><Fx focus={null} {...FX14} /></ThreeCanvas>}</AbsoluteFill>; };
