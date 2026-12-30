// Arkusz gry aktorskiej (E15): jedna klatka = jedno uczucie, Ben w 4 chwilach od lewej: 0,07 / 0,22 / 0,45 / 1,2 s.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { Umgebung } from "./Pbr11";
import { Fx } from "./Fx";
import { FX14, Licht14 } from "./Held14";
import { ladeModelle } from "./Modell12";
import { Gefuehl, spiele } from "./Spiel15";
import { CAST, R6 } from "./R6";
import "./e08Shots";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment
type V3 = [number, number, number];
export const GEFUEHLE: Gefuehl[] = ["schreck", "freude", "stolz", "angst", "idee", "genervt", "flehen", "sieg", "traurig", "schleichen"]; const ZEIT = [0.07, 0.22, 0.45, 1.2];
const Kam: React.FC<{ p: V3; l: V3; fov: number }> = ({ p, l, fov }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = fov; c.aspect = 1080 / 1920; c.near = 0.05; c.far = 60; c.position.set(...p); c.lookAt(...l); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const Spiel15Probe: React.FC = () => { const f = useCurrentFrame(), [da, setDa] = useState(false), [h] = useState(() => delayRender("Ben", { timeoutInMilliseconds: 110000 }));
  useEffect(() => { ladeModelle().then(() => { setDa(true); requestAnimationFrame(() => continueRender(h)); }); }, [h]); const g = GEFUEHLE[Math.min(f, 9)], bg = "#bcd6e6";
  return <AbsoluteFill style={{ background: bg }}>{da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 30, near: 0.05, far: 60 }}><color attach="background" args={[bg]} /><Kam p={[0, 1.5, 8.6]} l={[0, 1.42, 0]} fov={32} /><Umgebung k={0.12} /><Licht14 />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} /><meshStandardMaterial color="#b9ad9c" roughness={0.9} /></mesh>{ZEIT.map((s, i) => { const q = spiele(g, s); return <group key={i} position={[i % 2 ? 0.72 : -0.72, (i < 2 ? 1.62 : 0) + q.dy, q.dz]} rotation={[0, i % 2 ? -0.35 : 0.35, q.roll]} scale={q.scale}><R6 look={{ ...CAST.ben, face: q.face }} pose={q.pose} t={0.3 + s} /></group>; })}<Fx focus={null} {...FX14} /></ThreeCanvas>}</AbsoluteFill>; };
