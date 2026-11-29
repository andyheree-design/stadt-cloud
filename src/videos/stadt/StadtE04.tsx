// E04 „Sterne” — pierwszy pełny odcinek w wyglądzie „wzór” (Roblox story): Locations + BLOCK_CAST + CaptionWzor.
// Oś czasu z public/stadt/e04/timeline.json (ujęcia po id, klatki 60 fps). Silnik ujęć ogólny: kolejne odcinki = tylko tabela SHOTS.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { R6, BLOCK_CAST, R6Pose, R6Look } from "./R6";
import { Fx, FX_WZOR } from "./Fx";
import { CaptionWzor, Word } from "./Caption";
import { fontsReady } from "./fonts";
import { LOCATIONS, LocCam, V3 } from "./Locations";
import { Stars, PoliceCar, Heli, TrafficLight, DoenerStand, DoenerHand, Scooter, SecretCabinet, Monitor, ProgressBoard, MirrorFrame, Confetti, Shades, Sign, Bx } from "./PropsE04";
import TL from "../../../public/stadt/e04/timeline.json";

const FPS = 60;
export const STADT_E04_FRAMES: number = TL.frames;
const WORDS: Word[] = TL.lines.flatMap((l: any) => l.words.map((w: any) => ({ t: w.t, s: w.s, e: w.e })));
const HLW = new Set<string>(TL.lines.flatMap((l: any) => l.words.filter((w: any) => w.hl).map((w: any) => w.t.replace(/[.,!?…:]/g, ""))));
const HL = HLW.size ? new RegExp(`^(${[...HLW].map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})[.,!?…:]*$`) : undefined;
const ease = (u: number) => u * u * (3 - 2 * u);
const cl = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// ---------- aktorzy ----------
type Act = { c: string; x: number; z?: number; y?: number; r?: number; pose?: R6Pose; face?: any; look?: Partial<R6Look>;
  stars?: { n: number; pops?: number[]; blink?: boolean; size?: number }; shades?: boolean; hand?: React.ReactNode; s?: number };
const HEAD_TOP = 1.3; // nad fryzurą (głowa: środek 0.92, góra 1.05)
const Actor: React.FC<{ a: Act; L: typeof LOCATIONS[string]; f: number; k: number }> = ({ a, L, f, k }) => {
  const t = f / FPS, s = a.s ?? 1, p: V3 = [L.spot[0] + a.x, L.spot[1] + (a.y ?? 0), a.z ?? L.spot[2]];
  return <group position={p} rotation={[0, a.r ?? 0, 0]} scale={s}>
    <R6 look={{ ...BLOCK_CAST[a.c], ...(a.look ?? {}), ...(a.face ? { face: a.face } : {}) }} t={t + k * 0.37} pose={a.pose ?? {}}>{a.hand}</R6>
    {a.shades && <Shades p={[0, 0.955, 0.13]} />}
    {a.stars && <Stars n={a.stars.n} f={f} p={[0, HEAD_TOP, 0]} pops={a.stars.pops} blink={a.stars.blink} size={a.stars.size ?? (a.stars.n >= 5 ? 0.1 : 0.13)} />}
  </group>;
};

// ---------- tłum alei (z gwiazdkami) ----------
const SHIRTS = ["#ff4d6d", "#ffd23a", "#2f6fe0", "#3cae4a", "#b06cff", "#ff8a3d", "#21c7d9", "#ffffff", "#e05aa8", "#1f2f5c"];
const PANTS = ["#262c3a", "#2b3346", "#4a5a8a", "#6b4226", "#1a2240", "#3d3d3d"];
const HAIRS = ["#24170f", "#6b4226", "#e8c15a", "#3a2416", "#c0392b", "#111111"];
const BASES = ["kumpel", "lehrer", "babcia", "polizist", "extra2", "extra3", "lehrerin", "extra1"];
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const CROWD = Array.from({ length: 24 }, (_, k) => {
  const side = k % 2 ? 1 : -1, dir = rnd(k + 9) > 0.5 ? 1 : -1, base = BLOCK_CAST[BASES[k % BASES.length]];
  const look: R6Look = { ...base, shirt: SHIRTS[Math.floor(rnd(k + 1) * SHIRTS.length)], pants: PANTS[Math.floor(rnd(k + 2) * PANTS.length)],
    hatColor: base.hat === "police" ? base.hatColor : HAIRS[Math.floor(rnd(k + 3) * HAIRS.length)], print: undefined, acc: [] };
  return { look, x: side * (2.2 + rnd(k + 4) * 4.2), z0: -11 - rnd(k + 5) * 36, dir, sp: 1.1 + rnd(k + 6) * 0.6, ph: rnd(k + 7) * 3, n: 1 + Math.floor(rnd(k + 8) * 4) };
});
/** mode: walk = chodzą, huss = skaczą w siatce (od hussFrom s), stare = stoją i patrzą na kamerę/Ich. allFive = wszyscy po 5 gwiazdek. */
const Crowd: React.FC<{ f: number; mode: "walk" | "huss" | "stare"; hussFrom?: number; allFive?: boolean; stars?: boolean; zOff?: number }> = ({ f, mode, hussFrom = 0, allFive, stars = true, zOff = 0 }) => {
  const t = f / FPS;
  return <>{CROWD.map((c, k) => {
    let z = c.z0 + c.dir * c.sp * t; z = -11 - ((((-11 - z) % 36) + 36) % 36);
    let x = c.x, jy = 0, rot = c.dir > 0 ? Math.PI : 0; let pose: R6Pose = { walk: 1, walkSpeed: c.sp * 1.3 };
    if (mode !== "walk") { const row = Math.floor(k / 6), col = k % 6; x = (col - 2.5) * 1.15 + (row % 2) * 0.55; z = -12 - row * 1.6; rot = -x * 0.08; }
    if (mode === "huss") { jy = Math.abs(Math.sin((t - hussFrom) * Math.PI * 2.4 + k * 0.15)) * 0.45; pose = { armsUp: 1 }; }
    if (mode === "stare") pose = { point: k % 3 === 0 ? 1 : 0, cross: k % 3 === 1 ? 1 : 0 };
    return <group key={k} position={[x, jy, z + zOff]} rotation={[0, rot, 0]}>
      <R6 look={{ ...c.look, face: mode === "huss" ? "happy" : mode === "stare" ? "angry" : c.look.face }} t={t + c.ph} pose={pose} />
      {stars && <Stars n={allFive ? 5 : c.n} f={f} p={[0, HEAD_TOP, 0]} size={0.1} blink />}
    </group>;
  })}</>;
};

// ---------- ujęcia ----------
type Ctx = { f: number; t: number; u: number; s: number; e: number };
type Shot = { loc: string; cam: keyof typeof LOCATIONS["avenue"]["cams"] | LocCam; l2?: V3; acts?: (c: Ctx) => Act[]; props?: (c: Ctx) => React.ReactNode;
  crowd?: (c: Ctx) => React.ComponentProps<typeof Crowd> | null; flash?: number[] };
const ICH = "schueler";
const SHOTS: Record<string, Shot> = {
  // 1. HOOK: przelot drona nad aleją — całe miasto skacze z gwiazdkami („Huss” ×10)
  droneAvenue: { loc: "avenue", cam: "wide", crowd: () => ({ f: 0, mode: "huss", hussFrom: 0 }) },
  crowdJump: { loc: "avenue", cam: { p: [0.4, 1.0, -6.0], l: [0, 1.7, -14], fov: 56, mv: [-0.4, 0.2, -1.2] }, crowd: () => ({ f: 0, mode: "huss", hussFrom: 0 }) },
  // 2. „In dieser Stadt kriegst du für alles Sterne.”
  ichClose: { loc: "avenue", cam: { p: [0.35, 1.45, -5.2], l: [0, 1.2, -8], fov: 46 }, crowd: () => ({ f: 0, mode: "walk" }),
    acts: () => [{ c: ICH, x: 0, face: "smile", pose: { wave: 1 } }] },
  // 3. czerwone światło → 1 gwiazdka
  redLight: { loc: "avenue", cam: { p: [3.2, 1.7, -16.5], l: [0, 1.1, -22], fov: 46 }, l2: [0.6, 1.1, -22],
    props: () => <TrafficLight p={[3.7, 0, -20.6]} ry={-0.5} red />, acts: ({ u }) => [{ c: "kumpel", x: -1.2 + u * 1.8, z: -22, r: Math.PI / 2, face: "smug", pose: { walk: 1, walkSpeed: 1.4 } }] },
  popOne: { loc: "avenue", cam: { p: [1.0, 1.55, -19.4], l: [0.6, 1.3, -22], fov: 42 }, props: () => <TrafficLight p={[3.7, 0, -20.6]} ry={-0.5} red />,
    acts: () => [{ c: "kumpel", x: 0.6, z: -22, r: 0.3, face: "shock", pose: { armsUp: 1 }, stars: { n: 1, pops: [441] } },
      { c: "polizist", x: 2.6, z: -21.2, r: -0.9, face: "angry", pose: { point: 1 } }] },
  // 4. Döner za głośno → 2 gwiazdki
  doenerBite: { loc: "avenue", cam: { p: [0.7, 1.5, -7.6], l: [0.3, 1.25, -11.5], fov: 48 }, props: ({ f }) => <DoenerStand p={[0, 0, -12.2]} f={f} />,
    acts: () => [{ c: "extra2", x: 0.75, z: -10.7, r: 0.25, face: "grin", pose: { talk: 1, point: 0.4 }, hand: <DoenerHand /> },
      { c: "murat", x: -0.7, z: -12.2, face: "smile", pose: {} }] },
  doenerPop: { loc: "avenue", cam: { p: [1.2, 1.6, -7.6], l: [0.3, 1.35, -11.2], fov: 48 }, props: ({ f }) => <DoenerStand p={[0, 0, -12.2]} f={f} />,
    acts: () => [{ c: "extra2", x: 0.75, z: -10.7, r: 0.25, face: "shock", pose: { armsUp: 1 }, hand: <DoenerHand />, stars: { n: 2, pops: [571, 578] } },
      { c: "murat", x: -0.7, z: -12.2, face: "angry", pose: { shake: 1, cross: 1 } }] },
  // 5. Oma: emerytura za późno → 3 gwiazdki
  omaRente: { loc: "avenue", cam: { p: [0.8, 1.5, -6.4], l: [-0.1, 1.3, -11], fov: 50 },
    props: () => <><Bx p={[0, 1.7, -13.2]} s={[4.2, 3.4, 0.4]} c="#d9dde6" /><Sign p={[0, 2.95, -12.98]} w={3.6} h={0.7} text="STADTBANK · RENTE" bg="#1f4fbf" fg="#ffffff" glow={0.5} />
      <Sign p={[0, 2.1, -12.98]} w={2.2} h={0.5} text="BIS 12:00 UHR" bg="#ffffff" fg="#d1342b" glow={0.4} /><Bx p={[0, 1.0, -12.96]} s={[1.0, 2.0, 0.05]} c="#6b4a2e" /></>,
    acts: ({ u }) => [{ c: "babcia", x: -0.2, z: -12.2 + u * 1.4, face: "happy", pose: { walk: 1, walkSpeed: 0.8 }, look: { acc: ["glasses", "pearls", "bag"] } }] },
  omaPop: { loc: "avenue", cam: { p: [0.25, 1.5, -7.9], l: [-0.15, 1.4, -10.8], fov: 46 },
    acts: () => [{ c: "babcia", x: -0.2, z: -10.8, face: "shock", pose: { armsUp: 1 }, look: { acc: ["glasses", "pearls", "bag"] }, stars: { n: 3, pops: [757, 764, 771] } }] },
  // 6. „Seitdem trägt sie nur noch Sonnenbrille.” — Oma w okularach na skuterze, za nią radiowóz
  omaScooter: { loc: "avenue", cam: { p: [1.8, 1.2, -8.6], l: [-0.3, 0.9, -12.8], fov: 46 },
    props: ({ f, u }) => <><Scooter p={[-0.3, 0, -15 + u * 3.2]} /><PoliceCar p={[-0.3, 0, -20.5 + u * 3.2]} f={f} /></>,
    acts: ({ u }) => [{ c: "babcia", x: -0.3, z: -15.25 + u * 3.2, y: 0.28, face: "smug", pose: { cross: 1 }, shades: true, look: { acc: ["pearls"] }, stars: { n: 3, blink: true } }] },
  // 7. nauczyciel zapomniał prac domowych → 4 gwiazdki
  teacher: { loc: "classroom", cam: { p: [0.4, 1.75, 0.6], l: [0.1, 1.15, -2.6], fov: 48 },
    acts: () => [{ c: "lehrer", x: 0.1, z: -2.7, face: "shock", pose: { headScratch: 1 } }, { c: ICH, x: -1.1, z: -1.4, r: 0.6, face: "smug", pose: { point: 1 } }, { c: "kumpel", x: 1.2, z: -1.4, r: -0.6, face: "grin", pose: {} }] },
  teacherPop: { loc: "classroom", cam: { p: [0.2, 1.6, 0.4], l: [0.1, 1.4, -2.7], fov: 46 },
    acts: () => [{ c: "lehrer", x: 0.1, z: -2.7, face: "cry", pose: { armsUp: 1 }, stars: { n: 4, pops: [1026, 1033, 1040, 1047] } }] },
  heliSchool: { loc: "academy", cam: { p: [0.5, 1.2, -4.5], l: [0, 2.6, -9], fov: 52 }, props: ({ f, u }) => <Heli p={[-3 + u * 3, 7, -10]} f={f} ry={0.6} beam={7} />,
    acts: () => [{ c: "lehrer", x: 0, face: "shock", pose: { armsUp: 1 }, stars: { n: 4, blink: true } }] },
  // 8. TWIST: „Und ich? Ich hab null Sterne.” — Ich przed lustrem, nad głową pusto
  mirror: { loc: "bedroom", cam: { p: [2.2, 1.5, 2.2], l: [-0.3, 1.1, -1.4], fov: 46 },
    props: () => <MirrorFrame p={[-0.2, 1.15, -1.55]} />,
    acts: () => [{ c: ICH, x: 0.9, z: -0.6, r: Math.PI * 0.85, face: "sad", pose: { headScratch: 1 } }, { c: ICH, x: -0.25, z: -1.95, r: 0.1, face: "sad", pose: { headScratch: 1 } }] },
  // 9. jedyny bez gwiazdek w całym mieście — kamera wznosi się
  onlyMeWide: { loc: "avenue", cam: { p: [0, 2.0, -3.5], l: [0, 1.0, -9], fov: 50, mv: [0, 6.5, 2.5] }, crowd: () => ({ f: 0, mode: "stare", zOff: 0 }),
    acts: () => [{ c: ICH, x: 0, z: -8.6, face: "sad", pose: {} }] },
  // 10. pościg
  ichRuns: { loc: "avenue", cam: { p: [1.2, 1.2, -4.0], l: [0, 1.0, -9], fov: 54 }, crowd: () => ({ f: 0, mode: "walk" }),
    acts: ({ u }) => [{ c: ICH, x: 0, z: -11 + u * 2.6, face: "shock", pose: { walk: 1, walkSpeed: 3.2 } }] },
  copCars: { loc: "avenue", cam: { p: [3.2, 1.6, -3.2], l: [0, 0.9, -12], fov: 52 },
    props: ({ f, u }) => <><PoliceCar p={[-1.3, 0, -16 + u * 4]} f={f} text="VERDÄCHTIG SAUBER" /><PoliceCar p={[1.4, 0, -19 + u * 4]} f={f + 7} text="VERDÄCHTIG SAUBER" /><PoliceCar p={[0, 0, -24 + u * 4]} f={f + 13} /></>,
    acts: ({ u }) => [{ c: ICH, x: 0.1, z: -9.5 + u * 2.2, face: "shock", pose: { walk: 1, walkSpeed: 3.2 } }] },
  // 11. ratusz: tajna teczka
  rathausSneak: { loc: "academy", cam: { p: [1.5, 1.5, -5.4], l: [-0.3, 1.0, -9.6], fov: 48 },
    props: ({ u }) => <SecretCabinet p={[-0.85, 0, -10]} ry={0.35} open={cl(u * 1.6 - 0.3)} />,
    acts: ({ u }) => [{ c: ICH, x: 0.35, z: -8.9, r: -0.6, face: u > 0.5 ? "shock" : "smug", pose: { lean: 0.25, point: u > 0.4 ? 1 : 0 } }] },
  // 12. monitor: „Teststadt für GTA sechs.” / Release / überfällig
  monitorClose: { loc: "academy", cam: { p: [0, 1.3, -6.3], l: [0, 1.3, -9.2], fov: 46 }, props: () => <Monitor p={[0, 1.3, -9.2]} lines={["TESTSTADT", "FÜR GTA 6"]} /> },
  monitorRelease: { loc: "academy", cam: { p: [0.15, 1.3, -6.4], l: [0, 1.3, -9.2], fov: 46 }, props: ({ f }) => <Monitor p={[0, 1.3, -9.2]} flash={f >= 1749 && f < 1772 && f % 6 < 3 ? 0.5 : 0} lines={["RELEASE:", "WENN ALLE", "5 STERNE HABEN"]} /> },
  monitorOverdue: { loc: "academy", cam: { p: [-0.1, 1.3, -6.6], l: [0, 1.3, -9.2], fov: 44, mv: [0.1, 0, 0.5] },
    props: ({ f }) => <Monitor p={[0, 1.3, -9.2]} bg="#3a0d0d" accent="#ff4d4d" flash={f >= 1878 && f < 1890 ? 1.2 : 0} lines={["STATUS:", "ÜBERFÄLLIG", "SEIT 2013"]} /> },
  ichShock: { loc: "academy", cam: { p: [0.1, 1.3, -6.9], l: [0, 1.15, -9], fov: 42, mv: [0, 0, 0.9] },
    acts: () => [{ c: ICH, x: 0, face: "shock", pose: { armsUp: 0.6 } }] },
  // 13. pasek postępu 99,9 % — brakuje 1 osoby (Ich)
  progressBar: { loc: "showroom", cam: { p: [0, 2.0, 4.8], l: [0, 2.1, -2.6], fov: 52 }, props: ({ u }) => <ProgressBoard p={[0, 2.4, -2.6]} pct={94 + ease(cl(u * 1.5)) * 5.9} /> },
  // 14. „Also habe ich das Schlimmste gemacht…” — tłum się gapi, Ich bierze wdech
  marketBreath: { loc: "avenue", cam: { p: [0.2, 1.35, -5.6], l: [0, 1.25, -8.6], fov: 44, mv: [0, 0, 1.0] }, crowd: () => ({ f: 0, mode: "stare" }),
    acts: () => [{ c: ICH, x: 0, z: -8.6, r: 0, face: "evil", pose: { cross: 1 } }] },
  // 15. PUENTA: Ich krzyczy „Huss” → 5 gwiazdek
  ichScream: { loc: "avenue", cam: { p: [0.15, 1.65, -4.9], l: [0, 1.4, -8.6], fov: 46 }, crowd: () => ({ f: 0, mode: "stare" }),
    acts: () => [{ c: ICH, x: 0, z: -8.6, face: "happy", pose: { armsUp: 1, talk: 1 }, stars: { n: 5, pops: [2463, 2470, 2477, 2484, 2491] } }] },
  streetJump: { loc: "avenue", cam: { p: [0.6, 1.2, -4.2], l: [0, 1.5, -12], fov: 56 }, crowd: () => ({ f: 0, mode: "huss", hussFrom: 2548 / FPS, allFive: true }),
    props: ({ t }) => <Confetti p={[0, 0, -11]} t={t} t0={2607 / FPS} />,
    acts: ({ t }) => [{ c: ICH, x: 0, z: -8.6, y: Math.abs(Math.sin((t - 2548 / FPS) * Math.PI * 2.4)) * 0.45, face: "happy", pose: { armsUp: 1 }, stars: { n: 5, blink: true } }] },
  confettiJump: { loc: "avenue", cam: { p: [0, 2.6, -3.0], l: [0, 1.4, -13], fov: 56, mv: [0, 1.5, 0.5] }, crowd: () => ({ f: 0, mode: "huss", hussFrom: 2548 / FPS, allFive: true }),
    props: ({ t }) => <Confetti p={[0, 0, -13]} t={t} t0={2607 / FPS} />,
    acts: ({ t }) => [{ c: ICH, x: 0, z: -8.6, y: Math.abs(Math.sin((t - 2548 / FPS) * Math.PI * 2.4)) * 0.45, face: "happy", pose: { armsUp: 1 }, stars: { n: 5, blink: true } }] },
  // 16. „Fünf Sterne. Die ganze Stadt.” — przelot wysoko
  droneCity: { loc: "avenue", cam: { p: [-9, 16, 4], l: [0, 1, -20], fov: 55, mv: [16, 4, -6] }, crowd: () => ({ f: 0, mode: "huss", hussFrom: 2548 / FPS, allFive: true }),
    props: ({ f }) => <Heli p={[4, 10, -26]} f={f} ry={-0.8} beam={9} /> },
  // 17. „Und jetzt warten wir. Immer noch.” — wszyscy stoją przy krawężniku
  curbWait: { loc: "avenue", cam: { p: [2.6, 1.4, -5.0], l: [-0.8, 1.2, -12], fov: 48 }, crowd: () => ({ f: 0, mode: "stare", allFive: true }),
    props: () => <><Bx p={[-4.2, 3.2, -16]} s={[3.2, 1.4, 0.2]} c="#101827" /><Sign p={[-4.2, 3.2, -15.88]} w={3.0} h={1.2} text={"RELEASE…\nBITTE WARTEN"} bg="#101827" fg="#ffd400" glow={0.6} /></>,
    acts: () => [{ c: ICH, x: 0, z: -9, face: "sad", pose: { cross: 1 }, stars: { n: 5, blink: true } }] },
  // 18. CTA — komentarz (nakładka 2D) + Ich macha
  commentStars: { loc: "avenue", cam: { p: [0.3, 1.45, -5.4], l: [0, 1.25, -8.6], fov: 46 },
    acts: () => [{ c: ICH, x: 0, z: -8.6, face: "grin", pose: { wave: 1 }, stars: { n: 5, blink: true } }] },
  // 19. szew pętli: kamera wznosi się i kończy dokładnie w pozycji startowej droneAvenue
  loopSeam: { loc: "avenue", cam: { p: [0, 9, 4], l: [0, 6, -70], fov: 55, mv: [0, 15, 18] }, crowd: () => ({ f: 0, mode: "huss", hussFrom: 3090 / FPS, allFive: true }) },
};
const CUTS = TL.shots as { id: string; s: number; e: number }[];
for (const c of CUTS) if (!SHOTS[c.id]) throw new Error(`E04: brak ujęcia ${c.id}`);

const CamRig: React.FC<{ c: LocCam; u: number; l2?: V3 }> = ({ c, u, l2 }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera, gl = useThree((s) => s.gl);
  gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.05;
  const e = ease(u), L = l2 ?? c.l;
  const m = c.mv ?? [(c.l[0] - c.p[0]) * 0.18 + 0.12, (c.l[1] - c.p[1]) * 0.18, (c.l[2] - c.p[2]) * 0.18];
  cam.position.set(c.p[0] + m[0] * e, c.p[1] + m[1] * e, c.p[2] + m[2] * e);
  cam.fov = c.fov; cam.updateProjectionMatrix();
  cam.lookAt(c.l[0] + (L[0] - c.l[0]) * e, c.l[1] + (L[1] - c.l[1]) * e, c.l[2] + (L[2] - c.l[2]) * e); cam.updateMatrixWorld();
  return null;
};

// nakładka CTA: komentarz z gwiazdkami
const CommentCard: React.FC<{ f: number; from: number }> = ({ f, from }) => {
  const d = f - from; if (d < 0) return null; const k = Math.min(1, d / 12), sc = 0.6 + 0.4 * (1 - Math.pow(1 - k, 3)) + (d < 18 ? Math.sin(d / 3) * 0.03 : 0);
  return <div style={{ position: "absolute", left: 90, right: 90, top: 330, transform: `scale(${sc})`, opacity: k, background: "#fff", borderRadius: 34, padding: "34px 40px",
    boxShadow: "0 18px 50px rgba(0,0,0,.35)", fontFamily: "'Poppins Local', Nunito, Arial, sans-serif", display: "flex", gap: 28, alignItems: "center" }}>
    <div style={{ width: 96, height: 96, borderRadius: 48, background: "#2f6fe0", flexShrink: 0 }} />
    <div><div style={{ fontSize: 34, fontWeight: 700, color: "#888" }}>@du</div>
      <div style={{ fontSize: 60, fontWeight: 800, color: "#111" }}>Ich hätte <span style={{ color: "#e0a800" }}>★★★</span></div></div>
  </div>;
};

export const StadtE04: React.FC = () => {
  const f = useCurrentFrame(), t = f / useVideoConfig().fps;
  const [ready, setReady] = useState(false);
  const [h] = useState(() => delayRender("fonty E04"));
  useEffect(() => { fontsReady().then(() => document.fonts?.ready).then(() => setReady(true)); }, []);
  useEffect(() => { if (ready) continueRender(h); }, [ready, h]);
  const cut = CUTS.find((c) => f >= c.s && f < c.e) ?? CUTS[CUTS.length - 1];
  const S = SHOTS[cut.id], L = LOCATIONS[S.loc], u = cl((f - cut.s) / (cut.e - cut.s));
  const ctx: Ctx = { f, t, u, s: cut.s, e: cut.e };
  const cam = typeof S.cam === "string" ? L.cams[S.cam] : S.cam;
  const crowd = S.crowd?.(ctx);
  return (
    <AbsoluteFill style={{ background: "#9fd3ff" }}>
      <Audio src={staticFile(TL.audio)} />
      {ready && <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 50, near: 0.05, far: 400 }}>
        <CamRig c={cam} u={u} l2={S.l2} />
        <L.C t={t} />
        {(S.acts?.(ctx) ?? []).map((a, k) => <Actor key={k} a={a} L={L} f={f} k={k} />)}
        {crowd && <Crowd {...crowd} f={f} />}
        {S.props?.(ctx)}
        <Fx focus={null} bokeh={0} {...FX_WZOR} />
      </ThreeCanvas>}
      {cut.id === "commentStars" && <CommentCard f={f} from={3021} />}
      <CaptionWzor words={WORDS} hl={HL} />
    </AbsoluteFill>
  );
};
