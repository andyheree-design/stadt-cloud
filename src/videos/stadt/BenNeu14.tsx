// Nowy Ben (E14). Model: tools/blender/ben_neu14.py → public/stadt/w14/ben14.glb (przód +z, stopy y=0, wzrost 1,22).
// Te same propsy co R6: najpierw `await ladeBenNeu()`, potem <BenNeu14 look pose t position rotY scale />. Czysta funkcja propsów.
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { BEN_ERSATZ, rig, R6Look, R6Pose, Face } from "./R6";
import { Umgebung } from "./Pbr11";
import { Fx } from "./Fx";
import { FX14, Licht14 } from "./Held14";
import "./e08Shots";
import "./StadtE08"; // B-49: podmiana NaN/Inf w opaque_fragment

type V3 = [number, number, number];
let MODEL: THREE.Group | undefined; let LADE: Promise<void> | undefined;
const laden = () => (LADE ??= new GLTFLoader().loadAsync(staticFile("stadt/w14/ben14.glb")).then(({ scene }) => {
  scene.traverse((o) => { const me = o as THREE.Mesh; if (me.isMesh) { me.castShadow = true; me.receiveShadow = true; const mt = me.material as THREE.MeshStandardMaterial; if (mt.name === "oko") mt.envMapIntensity = 5; if (mt.name === "metal") mt.envMapIntensity = 4; } });
  MODEL = scene;
}));
export const benNeuDa = () => !!MODEL;
/** po wczytaniu zastępuje starego Bena wszędzie, gdzie R6 rysuje look.eigen = "ben"; odcinki, które tego nie wołają, zostają bez zmian */
export const ladeBenNeu = () => laden().then(() => { BEN_ERSATZ.k = BenNeu14; });

const TAU = Math.PI * 2, clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (v: number) => { const a = clamp(v); return a * a * (3 - 2 * a); };
const mix = (a: number, b: number, u: number) => a + (b - a) * u, frac = (v: number) => ((v % 1) + 1) % 1;
const USTA = ["zamk", "usmiech", "szeroki", "otw", "okrzyk", "sad", "m1", "m2", "m3", "m4", "m5", "m6"];
const KNOTEN = ["koerper", "kopf", "grzywka", "oko_l", "oko_r", "powieka_l", "powieka_r", "dolna_l", "dolna_r", "brew_l", "brew_r", "arm_l", "arm_r", "unterarm_l", "unterarm_r", "hand_l", "hand_r",
  "bein_l", "bein_r", "schienbein_l", "schienbein_r", "fuss_l", "fuss_r", ...USTA.map((u) => "usta_" + u)];
// mina: usta, powieka górna, dolna, brew [wysokość, kąt: + = wewnętrzny koniec w górę], źrenica
const MINY: Record<Face, [string, number, number, number, number, number]> = {
  smile: ["usmiech", 0, 0, 0, 0, 1], grin: ["szeroki", 0.06, 0.12, 0.008, 0, 1], happy: ["szeroki", 0, 0.32, 0.014, 0, 1.05], shock: ["okrzyk", 0, 0, 0.028, 0.08, 0.78],
  sad: ["sad", 0.22, 0, 0.004, 0.36, 1.05], cry: ["sad", 0.3, 0, 0.004, 0.4, 1.08], angry: ["sad", 0.28, 0, -0.008, -0.42, 0.9], evil: ["szeroki", 0.3, 0.12, -0.008, -0.36, 0.9],
  smug: ["usmiech", 0.36, 0.2, 0.004, -0.08, 0.95], wink: ["usmiech", 0, 0.2, 0.008, 0, 1],
};

export const BenNeu14: React.FC<{ look: R6Look; pose?: R6Pose; t: number; position?: V3; rotY?: number; scale?: number; children?: React.ReactNode }> =
({ look, pose = {}, t, position = [0, 0, 0], rotY = 0, scale = 1, children }) => {
  const m = useMemo(() => {
    if (!MODEL) throw new Error("BenNeu14: najpierw ladeBenNeu()");
    const g = MODEL.clone(true), n: Record<string, { o: THREE.Object3D; p: THREE.Vector3; morf: THREE.Mesh[] }> = {};
    for (const k of KNOTEN) {
      const o = g.getObjectByName(k); if (!o) throw new Error("BenNeu14: brak węzła " + k);
      const morf: THREE.Mesh[] = [];
      if (/^(powieka|dolna)_/.test(k)) { [o, ...o.children].forEach((c) => { const me = c as THREE.Mesh; if (me.isMesh && me.morphTargetInfluences) morf.push(me); }); if (!morf.length) throw new Error("BenNeu14: brak shape key " + k); }
      n[k] = { o, p: o.position.clone(), morf };
    }
    return { g, n };
  }, []);
  const set = (k: string, rx: number, ry = 0, rz = 0, dx = 0, dy = 0, dz = 0) => { const q = m.n[k]; q.o.rotation.set(rx, ry, rz); q.o.position.set(q.p.x + dx, q.p.y + dy, q.p.z + dz); };

  // gesty z rigu R6 (te same kąty ramion); chód liczymy sami (ręce przeciwnie do nóg)
  const w = clamp(pose.walk ?? 0), a = clamp(w * 4), u = frac(pose.strecke ?? t * (pose.walkSpeed ?? 1.8)), stoi = 1 - a;
  const r = rig({ ...pose, walk: 0, jump: 0 }, t);
  const up = pose.armsUp ?? 0, wave = pose.wave ?? 0, point = pose.point ?? 0, face = pose.facepalm ?? 0, scratch = pose.headScratch ?? 0, six = pose.six7 ?? 0, cross = pose.cross ?? 0;
  const zug = pose.zug ?? [0, 0, 0], talk = clamp(pose.talk ?? 0), jump = pose.jump ?? 0, seit = pose.seit ?? 0;
  const lot = scale > 0.5 && position[1] > 0 && position[1] < 0.9 ? ease(position[1] / (0.24 * scale)) : 0;

  // nogi: stopa stoi i jedzie równo w tył (długość kroku jak w gang(): 0,75 + 1,35·walk⁴… w lokalnych metrach), w biegu krótsze podparcie i faza lotu
  const kraft = w * w, schritt = 0.75 + 1.35 * kraft, na = mix(0.5, 0.2, w), A = (schritt * na) / 2;
  const dip = a * (0.03 + 0.028 * kraft * Math.cos(2 * TAU * (u - na / 2))) + 0.012 * a + stoi * 0.004 * (1 + Math.sin(t * 3.4)) + (jump ? 0.03 * jump * Math.max(0, Math.sin(t * 18)) : 0);
  const skok = jump * Math.abs(Math.sin(t * 9)) * 0.15;
  for (const [k, e, przes] of [["l", 1, 0], ["r", -1, 0.5]] as const) {
    const b = m.n["bein_" + k], sh = m.n["schienbein_" + k], f = m.n["fuss_" + k];
    const L1 = sh.p.length(), L2 = f.p.length(), kostka = b.p.y - L1 - L2, x = frac(u + przes);
    let z: number, unies = 0, palce = 0;
    if (x < na) { const q = x / na; z = mix(A, -A, q); palce = 0.4 * ease((q - 0.7) / 0.3) - 0.25 * (1 - ease(q / 0.25)); }
    else { const q = (x - na) / (1 - na); z = mix(-A, A, ease(q)); unies = Math.sin(Math.PI * Math.pow(q, 0.8)) * (0.055 + 0.08 * kraft); palce = mix(0.45, -0.25, ease(q)); }
    const hy = b.p.y - dip, ay = kostka + a * unies + 0.07 * lot + (skok ? 0.02 : 0), dz = a * z * (1 - lot) - 0.04 * lot * e, dy = ay - hy;
    const d = clamp(Math.hypot(dz, dy), Math.abs(L1 - L2) + 1e-3, L1 + L2 - 1e-4), fi = Math.atan2(dz, -dy);
    const al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)), be = Math.acos(clamp((L2 * L2 + d * d - L1 * L1) / (2 * L2 * d), -1, 1));
    const udo = -(fi + al), gol = al + be, roz = e * (0.012 + 0.05 * lot + (pose.dance ?? 0) * 0.06);
    set("bein_" + k, udo, 0, roz, 0, -dip);
    set("schienbein_" + k, gol);
    set("fuss_" + k, -(udo + gol) + a * palce + 0.35 * lot, 0, -roz);
  }

  // tułów, głowa (z opóźnieniem), włosy
  const oddech = Math.sin(t * 2.7) * 0.011 * stoi, przechyl = a * 0.05 * Math.sin(TAU * (u - 0.08)) + stoi * 0.018 * Math.sin(t * 1.7), skret = a * 0.14 * Math.cos(TAU * (u - 0.05));
  const pochyl = (pose.lean ?? 0) + a * (0.05 + 0.13 * kraft) + r.pu * 1.4 + a * 0.02 * Math.sin(2 * TAU * (u - 0.1));
  set("koerper", pochyl, skret, przechyl + r.shake * 0.8, stoi * 0.006 * Math.sin(t * 1.7), -dip + skok);
  const sy = 1 + oddech + 0.035 * lot;
  m.n.koerper.o.scale.set(1 / Math.sqrt(sy), sy, 1 / Math.sqrt(sy));
  const [kx, ky] = pose.kopf ?? [0, 0];
  const rozgl = stoi * (1 - talk) * Math.sin(t * 0.83) * Math.sin(t * 0.31 + 1);
  const mowaG = talk * (Math.sin(t * 13) * 0.035 + Math.sin(t * 7.3) * 0.028);
  const glowaX = kx - pochyl * 0.55 + a * (0.035 + 0.04 * kraft) * Math.sin(2 * TAU * (u - 0.18)) + mowaG + oddech * 1.5 - 0.08 * lot;
  set("kopf", glowaX, ky - skret * 0.8 + rozgl * 0.2 + talk * Math.sin(t * 3.7) * 0.05, -przechyl * 0.7 + (zug[2] ?? 0) * 0.5 + wave * 0.06 * Math.sin(t * 6));
  set("grzywka", a * (0.045 + 0.05 * kraft) * Math.sin(2 * TAU * (u - 0.3)) + mowaG * 0.6 - 0.14 * lot - jump * 0.08 * Math.sin(t * 18) + oddech, 0, -(zug[2] ?? 0) * 0.8 - przechyl * 0.3);

  // ramiona: rx przód/tył, rz na zewnątrz; łokieć zgina do przodu (lx < 0)
  const wolne = !(pose.seit || up || point || wave || face || scratch || six || cross || pose.dance || pose.phone || r.pu || children);
  const ramiona: Record<string, V3> = {};
  for (const [k, e, przes] of [["l", 1, 0], ["r", -1, 0.5]] as const) {
    let rx = k === "l" ? r.lArmX : r.rArmX, zew = k === "l" ? -r.lArmZ : r.rArmZ; // zew + = na zewnątrz
    const sw = a * (0.55 + 0.35 * kraft) * Math.cos(TAU * (u + przes - 0.03)) * (1 - clamp(up + seit + (k === "r" ? wave + point + face + scratch : 0) + six + cross));
    rx += sw + stoi * 0.035 * Math.sin(t * 2.2 + e);
    zew += 0.07 + oddech * 2 + a * 0.04;
    let lx = -0.16 - a * (0.15 + 0.75 * kraft + 0.35 * Math.max(0, -Math.cos(TAU * (u + przes - 0.14)))), lz = 0, ry = 0;
    if (wolne && talk) { const g1 = 0.5 + 0.5 * Math.sin(t * 6.1 + e), g2 = 0.5 + 0.5 * Math.sin(t * 4.3 + e * 2), moc = talk * (1 - a) * (k === "r" ? 1 : 0.55); rx -= moc * (0.15 + 0.35 * g1 * g1); lx -= moc * (0.55 + 0.6 * g2); zew += moc * 0.12; }
    zew += 0.3 * up * ease(up * 1.3); lx -= up * 0.15; lz += e * up * 0.12 * Math.sin(t * 9 + e);
    lx -= six * 1.05;
    if (k === "r") {
      if (wave) { lz += e * wave * (0.1 + 0.2 * Math.sin(t * 12 - 0.8)); lx -= wave * 0.2; zew += wave * 0.1; }
      lx = mix(lx, -0.06, point);
      // duża głowa: dłoń przed twarzą (facepalm) i z boku głowy (drapanie) zamiast kątów R6, które chowały ją pod brodą
      rx = mix(rx, -1.75, face); zew = mix(zew, -0.45, face); lx = mix(lx, -1.05, face);
      rx = mix(rx, -3.0, scratch); zew = mix(zew, 0.92, scratch); lx = mix(lx, -0.25, scratch); lz = mix(lz, -e * (1.5 + 0.12 * Math.sin(t * 17)), scratch);
    }
    rx = mix(rx, -0.6, cross); zew = mix(zew, 0.05, cross); lx = mix(lx, -1.35, cross); lz = mix(lz, -e * 1.15, cross);
    lx += clamp(-(zug[k === "r" ? 0 : 1] ?? 0) * 0.9, -0.75, 0.25);
    set("arm_" + k, rx, ry, e * zew); set("unterarm_" + k, lx, 0, lz); set("hand_" + k, -0.12 * a * Math.cos(TAU * (u + przes - 0.2)) - (wave && k === "r" ? 0.25 * Math.sin(t * 12 - 1.4) * wave : 0), 0, 0);
    ramiona[k] = [rx, ry, e * zew];
  }

  // twarz
  const fc: Face = look.face ?? "smile", [mUsta, gora, dolna, brewY, brewR, zren] = MINY[fc];
  const faza = frac((t + 0.6) / 3.1), auto = faza < 0.045 ? Math.sin((faza / 0.045) * Math.PI) : 0;
  const mrug = pose.blink === undefined ? auto : pose.blink ? 1 : 0;
  const lvl = pose.mouth === undefined ? undefined : Math.round(clamp(pose.mouth, 0, 6));
  const usta = lvl === undefined ? mUsta : lvl > 0 ? "m" + lvl : fc === "sad" || fc === "cry" || fc === "angry" ? "sad" : fc === "smile" || fc === "wink" || fc === "smug" ? "usmiech" : "zamk";
  for (const x of USTA) m.n["usta_" + x].o.visible = x === usta;
  const gx = stoi * 0.0035 * Math.sin(t * 0.83 + 0.4) * Math.sin(t * 0.31 + 1.3) * 2 - ky * 0.002, gy = stoi * 0.0015 * Math.sin(t * 1.31);
  for (const [k, e] of [["l", 1], ["r", -1]] as const) {
    const zam = Math.max(gora, mrug, fc === "wink" && e > 0 ? 1 : 0);
    for (const me of m.n["powieka_" + k].morf) me.morphTargetInfluences![0] = zam;
    for (const me of m.n["dolna_" + k].morf) me.morphTargetInfluences![0] = dolna;
    const oko = m.n["oko_" + k]; oko.o.position.set(oko.p.x + gx, oko.p.y + gy, oko.p.z - (zam > 0.85 ? 0.012 : 0)); oko.o.scale.set(zren, zren, 1); oko.o.visible = zam < 0.97;
    set("brew_" + k, 0, 0, -e * brewR, 0, brewY + talk * 0.006 * Math.max(0, Math.sin(t * 5.3)), brewY > 0.02 ? 0.006 : 0);
  }

  return (
    <group position={position} rotation={[0, rotY, 0]} scale={scale}>
      <primitive object={m.g} />
      {children && <group position={[-0.17, 0.662, 0]} rotation={ramiona.r}>{children}</group>}
    </group>
  );
};

// ───────── kompozycja próbna: 0 strony, 1–2 miny, 3 chód, 4 bieg, 5 gesty, 6 pozy ─────────
type Z = { face?: Face; pose?: R6Pose; yaw?: number; t?: number; dy?: number };
const ARK: { blisko?: boolean; z: Z[] }[] = [
  { z: [{ yaw: 0 }, { yaw: -Math.PI / 4 }, { yaw: Math.PI / 2 }, { yaw: Math.PI }, { yaw: 0.6 }, { yaw: -2.4 }] },
  { blisko: true, z: (["smile", "grin", "happy", "shock", "sad", "angry"] as Face[]).map((face, i) => ({ face, yaw: i % 2 ? 0.35 : 0 })) },
  { blisko: true, z: [{ face: "wink" }, { pose: { blink: true } }, { pose: { mouth: 0 }, yaw: 1.2 }, { pose: { mouth: 2 } }, { pose: { mouth: 4 }, yaw: -0.4 }, { pose: { mouth: 6 } }] },
  { z: [0, 1, 2, 3, 4, 5].map((i) => ({ yaw: 1.45, pose: { walk: 0.55, strecke: i / 6 } })) },
  { z: [0, 1, 2, 3, 4, 5].map((i) => ({ yaw: i < 3 ? 1.45 : 0.6, pose: { walk: 1, strecke: (i % 3) / 3 } })) },
  { z: [{ pose: { armsUp: 1 } }, { pose: { wave: 1 } }, { pose: { point: 1 }, yaw: 0.7 }, { pose: { six7: 1 }, yaw: 0.4 }, { pose: { facepalm: 1 }, face: "sad" }, { pose: { headScratch: 1 }, face: "smug" }] },
  { z: [{ pose: { seit: 1.3 } }, { pose: { lean: 0.3, kopf: [-0.3, 0.5] }, yaw: 0.8 }, { pose: { armsUp: 0.8, walk: 1, strecke: 0.3 }, dy: 0.3, face: "happy", yaw: 0.5 }, { pose: { talk: 1, mouth: 3 }, t: 1.3 }, { pose: { walk: 0.55, strecke: 0.2 }, yaw: 3.6 }, { pose: { cross: 1 } }] },
];
const Kam: React.FC<{ blisko?: boolean }> = ({ blisko }) => { const c = useThree((s) => s.camera) as THREE.PerspectiveCamera; c.fov = 27; c.aspect = 1080 / 1920; c.near = 0.05; c.far = 60; c.position.set(0, blisko ? 2.6 : 2.6, 10); c.lookAt(0, 2.15, 0); c.updateProjectionMatrix(); c.updateMatrixWorld(); return null; };
export const BEN_NEU_FRAMES = ARK.length;
export const BenNeu14Probe: React.FC = () => {
  const f = useCurrentFrame(), [da, setDa] = useState(false), [h] = useState(() => delayRender("BenNeu", { timeoutInMilliseconds: 110000 }));
  useEffect(() => { ladeBenNeu().then(() => { setDa(true); requestAnimationFrame(() => continueRender(h)); }); }, [h]);
  const k = ARK[Math.min(f, ARK.length - 1)], bg = "#bcd6e6";
  return <AbsoluteFill style={{ background: bg }}>{da && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false }} camera={{ fov: 27, near: 0.05, far: 60 }}>
    <color attach="background" args={[bg]} /><Kam blisko={k.blisko} /><Umgebung k={0.12} /><Licht14 c={[0, 2.2, 0]} R={3} />
    {k.z.map((z, i) => { const x = i % 2 ? 0.62 : -0.62, y = (2 - Math.floor(i / 2)) * 1.5, s = k.blisko ? 2.2 : 1;
      // zbliżenie: głowa (y ≈ 0,95) na środku komórki; reszta przycięta tłem sąsiedniego wiersza
      const yy = k.blisko ? y + 0.62 - 0.95 * s : y + (z.dy ?? 0);
      return <React.Fragment key={f + "-" + i}>
        <BenNeu14 look={{ shirt: "#d8232e", pants: "#2f5590", face: z.face }} pose={z.pose} t={z.t ?? 0.2} position={[x, yy, k.blisko ? Math.floor(i / 2) * 0.7 : 0]} rotY={z.yaw ?? 0} scale={s} />
        {!k.blisko && <mesh position={[x, y - 0.012, 0]} receiveShadow><cylinderGeometry args={[0.45, 0.45, 0.02, 40]} /><meshStandardMaterial color="#b9ad9c" roughness={0.9} /></mesh>}
      </React.Fragment>; })}
    <Fx focus={null} {...FX14} /></ThreeCanvas>}</AbsoluteFill>;
};
