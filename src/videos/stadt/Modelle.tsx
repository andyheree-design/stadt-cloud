// B-65: arkusz modeli. Każda postać z bliska z 4 stron (przód, 3/4, bok, tył), żeby złapać krzywe włosy, czapki i dodatki PRZED ujęciami.
// Użycie: stills.json {"comps":["Modelle1","Modelle2","Modelle3","Modelle4"]} → arkusz w pełnej rozdzielczości, każdą kratkę obejrzeć.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { R6, CAST, R6Look, R6Pose } from "./R6";
import { aktor9, tiefpunkt, Akteur9 } from "./Leben9";
import "./e11Shots";
import { ladePbr, Umgebung } from "./Pbr11";
import { Biene } from "./Biene11";
import { Mama11 } from "./Mama11";
import { Hund11 } from "./Orte11";
const W = [0.35, -0.45, -Math.PI / 2, Math.PI], BR = 0.62, HO = (4 * BR * 1920) / 1080 / 4;
const KAHL: Partial<R6Look> = { hat: "none" };
type Z = { n: string; look?: R6Look; el?: (r: number, k: number) => React.ReactNode };
const F = (n: string, c: string, o: Partial<R6Look> = {}): Z => ({ n, look: { ...CAST[c], ...o } });
const SEITEN: Z[][] = [
  [F("ben", "ben"), F("oma", "oma8"), F("mayor", "mayor8"), F("kumpel", "kumpel8")],
  [F("lena", "lena8"), F("bodyb", "bodyb"), F("fahrer", "fahrer"), F("poli11b", "poli11b")],
  [F("doener", "doener11"), F("lehrer", "lehrer11"), F("ben kahl", "ben", KAHL), F("mayor kahl", "mayor8", { hat: "none", mustache: undefined, hair: undefined })],
  [{ n: "biene", el: (r) => <Biene p={[0, 0.94, 0]} r={r} s={0.34} t={0.5} klinge={0} zorn={1} /> }, { n: "biene schreit", el: (r) => <Biene p={[0, 0.94, 0]} r={r} s={0.34} t={0.62} klinge={1} zorn={1} mund={5} wink={1} /> }, { n: "mama", el: (r) => <Mama11 p={[0, 0.98, 0]} r={r} s={0.21} t={0.5} mund={0} /> }, { n: "hund", el: (r) => <Hund11 p={[0, 0.62, 0]} r={r} s={0.85} t={0.5} kahl={false} /> }],
];
// strona 5: ruch w czterech fazach (chód z boku, mowa, wejście w gest)
const ph = (i: number) => 2 + (i * 0.125) / 1.8, akt = (c: string, pose: R6Pose, i: number, sek: number, ry: number, extra: object = {}) => { const q = aktor9({ p: [0, 0, 0], r: ry, pose, boden: 0, dt: 0, ...extra } as Akteur9, (i * 0.12 + 0.01) / sek, sek, 2 + i * 0.12, 0); return <group position={q.p} rotation={[0, q.rotY, q.roll]} scale={q.scale}><R6 look={CAST[c]} pose={q.pose} t={q.uhr} /></group>; };
SEITEN.push([{ n: "Gang, Seite", el: (_r, i) => <group position={[0, -tiefpunkt({ walk: 1 }, ph(i)), 0]}><R6 look={CAST.ben} pose={{ walk: 1 }} t={ph(i)} rotY={-Math.PI / 2} /></group> }, { n: "redet", el: (_r, i) => <R6 look={CAST.mayor8} pose={{ talk: 1, mouth: (i % 3) + 1 }} t={2 + i * 0.23} rotY={0.2} /> }, { n: "zeigt", el: (_r, i) => akt("poli11b", { point: 1 }, i, 1.5, -0.9) }, { n: "ruft", el: (_r, i) => akt("oma8", {}, i, 0.5, 0.2, { aktion: "rufen" }) }]);
// strona 6: całe sylwetki (nogi, spodnie, buty)
SEITEN.push([F("ben ganz", "ben"), F("oma ganz", "oma8"), F("bodyb ganz", "bodyb"), F("mayor ganz", "mayor8")]);
const Cam: React.FC = () => { const { camera, gl } = useThree(); const c = camera as THREE.OrthographicCamera; gl.toneMappingExposure = 1; c.zoom = 1080 / (4 * BR); c.near = 0.1; c.far = 100; c.position.set(0, 0, 40); c.lookAt(0, 0, 0); c.updateProjectionMatrix(); return null; };
const Seite: React.FC<{ i: number }> = ({ i }) => { const [ok, setOk] = useState(false), [h] = useState(() => delayRender("pbr")); useEffect(() => { ladePbr().then(() => setOk(true)); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  return <AbsoluteFill style={{ background: "#7fb8e8" }}>{ok && <ThreeCanvas width={1080} height={1920} orthographic gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ position: [0, 0, 40], zoom: 400 }}><Cam /><Umgebung k={0.38} /><hemisphereLight args={["#d6ebff", "#e0b48a", 1.3]} /><directionalLight color="#fff0d2" intensity={2.4} position={[-6, 9, 12]} />
    {SEITEN[i].map((z, j) => { const y = (1.5 - j) * HO; return <group key={z.n} position={[0, y - 0.9, j * 4]}><group><mesh position={[0, 0.9 - 2, -1.6]}><planeGeometry args={[4 * BR, HO + 4]} /><meshBasicMaterial color={j % 2 ? "#6aa6dc" : "#8cc4ee"} toneMapped={false} /></mesh>{W.map((r, k) => <group key={k} position={[(k - 1.5) * BR, i > 3 ? 0.42 : 0, 0]} scale={i > 3 ? 0.62 : 1}>{z.look ? <R6 look={z.look} t={0.5} pose={{}} rotY={r} /> : z.el!(r, k)}</group>)}</group></group>; })}
  </ThreeCanvas>}{SEITEN[i].map((z, j) => <div key={z.n} style={{ position: "absolute", left: 10, top: j * 480 + 6, font: "700 30px Arial", color: "#fff", background: "#000a", padding: "2px 10px" }}>{z.n}</div>)}</AbsoluteFill>; };
export const MODELLE: React.FC[] = [0, 1, 2, 3, 4, 5].map((i) => () => <Seite i={i} />);
