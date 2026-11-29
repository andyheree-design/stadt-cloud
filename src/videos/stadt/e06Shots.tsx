// E06 „Weihnachten verboten”: ujęcia E03/E05 (te same postacie/lokacje) + świąteczne rekwizyty (choinka, kalendarz adwentowy, śnieg, Kevin-Mikołaj).
import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Counter, Comments } from "./Overlays";
import { MURAT, PI, close } from "./e01Shots";
import { Kasse, SchoolBoard } from "./PropsE02";
import { Cake, CommentJail } from "./PropsE03";
import { SpecE03, ActE03 } from "./e03Shots";
import { SHOTS_E05, Stamp } from "./e05Shots";
import { SPOT } from "./Town";
import { fredoka } from "./fonts";

const B = SHOTS_E05, CZ = -8, RED = "#e3191c", GREEN = "#1fbf3a";
const st = (text: string, color?: string, d = 0, top?: number) => (s: number) => <Stamp at={s + d} text={text} color={color} top={top} />;
const both = (...fs: ((s: number, e: number) => React.ReactNode)[]) => (s: number, e: number) => <>{fs.map((g, i) => <React.Fragment key={i}>{g(s, e)}</React.Fragment>)}</>;
const withProps = (base: SpecE03, extra: (u: number, t: number) => React.ReactNode) => (u: number, t: number) => <>{base.props?.(u, t)}{extra(u, t)}</>;

/** choinka low-poly: 3 stożki, pień, gwiazda, bombki migające */
export const XmasTree: React.FC<{ position: [number, number, number]; t: number; scale?: number; cuffs?: boolean }> = ({ position, t, scale = 1, cuffs }) => {
  const balls: [number, number, number, string][] = [[0.42, 0.75, 0.2, "#e3191c"], [-0.38, 0.85, 0.25, "#ffd23a"], [0.1, 1.25, 0.38, "#2f7bff"], [-0.25, 1.45, -0.2, "#e3191c"], [0.3, 1.6, 0.1, "#ffd23a"], [-0.05, 1.95, 0.22, "#ff5fd2"], [0.2, 0.95, -0.4, "#2f7bff"]];
  return <group position={position} scale={scale}>
    <mesh position={[0, 0.2, 0]} castShadow><cylinderGeometry args={[0.12, 0.15, 0.4, 8]} /><meshStandardMaterial color="#6b4a2b" /></mesh>
    {[[0.85, 0.9, 0.75], [0.65, 0.8, 1.3], [0.42, 0.7, 1.8]].map(([r, h, y], i) => <mesh key={i} position={[0, y, 0]} castShadow><coneGeometry args={[r, h, 9]} /><meshStandardMaterial color={i % 2 ? "#1d8a3c" : "#17733a"} flatShading /></mesh>)}
    <mesh position={[0, 2.25, 0]} rotation={[0, t * 2, 0]}><octahedronGeometry args={[0.16]} /><meshStandardMaterial color="#ffd23a" emissive="#ffb800" emissiveIntensity={1.6} /></mesh>
    {balls.map(([x, y, z, c], i) => <mesh key={i} position={[x, y, z]}><sphereGeometry args={[0.07, 10, 8]} /><meshStandardMaterial color={c} emissive={c} emissiveIntensity={0.4 + 0.6 * (0.5 + 0.5 * Math.sin(t * 6 + i * 1.7))} /></mesh>)}
    {cuffs && <mesh position={[0.45, 0.95, 0.45]} rotation={[PI / 2, 0, 0.4]}><torusGeometry args={[0.12, 0.025, 8, 20]} /><meshStandardMaterial color="#c9ced6" metalness={0.9} roughness={0.25} /></mesh>}
  </group>;
};

/** kalendarz adwentowy 2D (u góry, poza strefą napisów): otwierają się okienka od `from` do `to` */
export const Advent: React.FC<{ at: number; from?: number; to?: number; dur?: number; top?: number; sc?: number }> = ({ at, from = 0, to = 1, dur = 30, top = 200, sc = 1 }) => {
  const f = useCurrentFrame() - at, { fps } = useVideoConfig();
  if (f < 0) return null;
  const k = spring({ frame: f, fps, config: { damping: 12, stiffness: 160 } }), open = Math.round(from + (to - from) * Math.min(1, f / dur));
  return <div style={{ position: "absolute", top, left: 0, right: 0, display: "flex", justifyContent: "center", transform: `scale(${(0.6 + 0.4 * k) * sc})`, opacity: k }}>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(6, 104px)", gap: 10, padding: 18, background: "#8e1018", borderRadius: 24, border: "8px solid #ffd23a", boxShadow: "0 14px 40px rgba(0,0,0,.55)" }}>
      {Array.from({ length: 24 }, (_, i) => { const o = i < open;
        return <div key={i} style={{ height: 96, borderRadius: 12, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fredoka, fontWeight: 700, fontSize: o ? 54 : 44,
          color: o ? "#fff" : "#8e1018", background: o ? "#3a1d0c" : "#ffe9b0", transform: o ? "perspective(300px) rotateY(-28deg)" : undefined }}>{o ? "🍫" : i + 1}</div>; })}
    </div></div>;
};

/** śnieg 2D, deterministyczny (klatka → pozycja) */
export const Snow: React.FC<{ n?: number }> = ({ n = 70 }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ pointerEvents: "none" }}>{Array.from({ length: n }, (_, i) => {
    const r = (k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
    const sz = 8 + r(1) * 16, sp = 2 + r(2) * 4, y = ((r(3) * 2100 + f * sp) % 2100) - 90, x = r(4) * 1080 + Math.sin(f / 30 + i) * 30;
    return <div key={i} style={{ position: "absolute", left: x, top: y, width: sz, height: sz, borderRadius: "50%", background: "#fff", opacity: 0.55 + r(5) * 0.4, filter: "blur(1px)" }} />;
  })}</AbsoluteFill>;
};

const SANTA = { shirt: "#d01f2a", pants: "#d01f2a", hat: "santa" as const, hatColor: "#d01f2a", hatAccent: "#ffffff", beard: "#f4f4f4", jacket: undefined, cloth: "tee" as const, accent: "#ffffff", acc: [], belt: "#1a1a1a" };
const santa = (acts?: ActE03[], face?: ActE03["face"], pose?: ActE03["pose"]) => acts?.map((a) => a.c === "kevin" ? { ...a, look: { ...(a.look ?? {}), ...SANTA }, ...(face ? { face } : {}), ...(pose ? { pose } : {}) } : a);
const snowy = (ui?: (s: number, e: number) => React.ReactNode) => (s: number, e: number) => <><Snow />{ui?.(s, e)}</>;
const OMA = { x: SPOT.oma.x, z: SPOT.oma.z }, KX = SPOT.kevin.x - 0.4, KZ = SPOT.kevin.z + 0.4;
const SCH = { x: SPOT.schule.x, z: SPOT.schule.z };
const boardXmas = () => <group position={[SCH.x + 0.6, 0.35, SCH.z + 0.2]} scale={0.62}><SchoolBoard position={[0, 1.15, 0]} rotY={-PI / 2} rows={["Stille Nacht", "aber STILL!"]} /></group>;
const cellTree = (t: number, cuffs = false) => <XmasTree position={[0.55, 0.1, CZ - 1.4]} t={t} scale={0.8} cuffs={cuffs} />;
const SCHOOLCAM = { p: [SCH.x - 0.5, 1.2, SCH.z + 0.25], l: [SCH.x - 2.2, 0.72, SCH.z], fov: 52, mv: [-0.25, 0, 0], zoom: 0.92, fast: true, shake: 0.004, focus: [SCH.x - 2.1, 0.75, SCH.z] } as any;
const PARTY = [{ dance: 1 }, { armsUp: 1, jump: 0.4 }, { dance: 0.7, talk: 1 }, { wave: 1, jump: 0.3 }, { armsUp: 0.8, dance: 0.5 }];

export const SHOTS_E06: Record<string, SpecE03> = {
  ...B,
  // 1 — In dieser Stadt ist Weihnachten verboten. Sogar der Weihnachtsbaum wurde verhaftet.
  xmasBan: { ...B.hookCell, acts: santa(B.hookCell.acts, "shock", { cross: 1, shake: 0.5 }), ui: st("🎄 VERBOTEN ❌", RED, 0, 230) },
  treeArrest: { ...B.cellWide, acts: [], props: withProps(B.cellWide, (u, t) => cellTree(t, true)), ui: st("VERHAFTET 🚔", RED, 6) },
  // 3 — Wer ein Türchen vom Adventskalender öffnet, kommt sofort ins Gefängnis.
  advent: { ...B.copCheck, ui: (s) => <Advent at={s} from={0} to={1} dur={40} /> },
  cellWide6: { ...B.cellWide, acts: B.cellWide.acts!.map((a) => ({ ...a, c: "extra2", face: "shock" as const, pose: { facepalm: 1 } })), ui: st("1 TÜRCHEN = KNAST", RED, 8) },
  // 4 — Meine Oma backt trotzdem Plätzchen. Heimlich, im Keller.
  omaBake: { ...B.omaCake, props: (u, t) => <Cake position={[OMA.x + 0.75, 0.35, OMA.z + 0.55]} t={t} rotY={0.9} text="XMAS" />, ui: st("🍪 TROTZDEM", "#ff8a00", 10) },
  omaSecret: { ...B.omaSmug, fxo: { ...(B.omaSmug.fxo ?? {}), bright: -0.12, sat: 0.1 }, ui: st("PSST… KELLER 🤫", "#7a3cff", 6) },
  // 5 — Der Dönermann verkauft jetzt Glühwein unter der Theke.
  doenerGluh: { ...B.doenerMurat, cam: { p: [1.7, 1.3, -4.8], l: [2.95, 1.18, -6.0], fov: 40, zoom: 0.92, fast: true, shake: 0.005, focus: [2.95, 1.3, -6.0] }, props: () => null, acts: [MURAT("smug", { talk: 1 })], ui: st("🍷 GLÜHWEIN", "#b0122a", 12) },
  doenerSecret: { ...B.doenerMurat, cam: { p: [1.7, 1.3, -4.8], l: [2.95, 1.18, -6.0], fov: 40, zoom: 0.92, fast: true, shake: 0.005, focus: [2.95, 1.3, -6.0] }, props: () => null, acts: [MURAT("wink", { point: 1 })], ui: st("UNTER DER THEKE 🤫", "#555", 4) },
  // 6 — In der Schule singen die Kinder Stille Nacht, aber wirklich still.
  // B-19: śpiewające dzieci W KADRZE (było: tablica, dzieci na krawędzi)
  schoolSing: { ...B.pupilsShock, cam: SCHOOLCAM, acts: B.pupilsShock.acts!.map((a, i) => ({ ...a, face: "happy", pose: { talk: 1, dance: i % 2 ? 0.4 : 0 } })), props: boardXmas, ui: st("🎶 STILLE NACHT", GREEN, 20) },
  pupilsSilent: { ...B.pupilsShock, cam: { ...SCHOOLCAM, mv: [0, 0, 0], zoom: 0.85 }, acts: B.pupilsShock.acts!.map((a) => ({ ...a, face: "smug", pose: { cross: 1 } })), props: boardXmas, ui: st("🔇 0 dB", "#555", 6) },
  // 7 — Der Postbote bringt keine Geschenke mehr, nur noch Rechnungen.
  postNo: { ...B.postDoor, ui: st("KEINE GESCHENKE ❌", RED, 8) },
  postBills: { ...B.postEmpty, acts: [], ui: (s) => <Counter from={0} to={24} at={s} dur={30} icon="🧾" suffix=" Rechnungen" /> },
  // 8 — Und Kevin? Kevin hat sich als Weihnachtsmann verkleidet.
  kevinQ: { light: "day", fx: "close", fxo: { sat: 0.28, bright: 0.04, bokeh: 2.5 }, ...close("kevin", KX, KZ, { r: -PI / 2, face: "smug", pose: { headScratch: 1 }, zoom: 0.85 }) },
  kevinSanta: { light: "day", fx: "close", fxo: { sat: 0.3, bright: 0.05, bokeh: 3 }, ...close("kevin", KX, KZ, { r: -PI / 2 + 0.25, face: "happy", pose: { wave: 1, jump: 0.3 }, look: SANTA, zoom: 0.72, fast: true, shake: 0.005 }), ui: snowy(st("🎅 VERKLEIDET", RED, 4)) },
  // 9 — Drei Sekunden später saß er drin. Mit Bart.
  flashArrest: { ...B.copArrest, acts: B.copArrest.acts!.map((a, i) => i === 0 ? { ...a, c: "kevin", face: "shock" as const, look: SANTA } : a), ui: (s) => <Counter from={3} to={0} at={s} dur={36} icon="⏱️" suffix=" s" /> },
  cellBeard: { ...B.cellWide, cam: { ...B.cellWide.cam, p: [0.5, 1.35, CZ + 1.7], l: [-0.4, 1.12, CZ - 1.3], fov: 40, mv: [-0.15, 0, -0.3], focus: [-0.4, 1.0, CZ - 1.3] }, acts: santa(B.cellWide.acts, "sad", { cross: 1 }), ui: st("MIT BART 🧔", "#555", 8) },
  // 10 — Ho, ho, ho, hinter Gittern.
  santaCell: { ...B.kevinWave, acts: santa(B.kevinWave.acts, "sad", { wave: 0.5 }), props: withProps(B.kevinWave, (u, t) => cellTree(t)), ui: snowy() },
  // 11 — Dann, an Heiligabend, stürmt die Polizei das Rathaus.
  rathausWide: { ...B.rathausWide, ui: snowy(st("24.12. 🎄", RED, 10)) },
  copsStorm: { ...B.copDemo, cam: { ...B.copDemo.cam, shake: 0.008 }, ui: st("RAZZIA 🚨", RED, 4) },
  // 12 — Und wer sitzt da? Der Bürgermeister mit Adventskalender. Alle Türchen offen.
  freeze6: { ...B.crowdFreeze, ui: snowy() },
  mayorAdvent: { ...B.mayorSmile, ui: (s) => <Advent at={s} from={20} to={24} dur={30} top={1230} sc={0.78} /> },
  adventOpen: { ...B.mayor68, ui: both((s) => <Advent at={s} from={24} to={24} top={1230} sc={0.78} />, st("24/24 OFFEN 🍫", RED, 6)) },
  // 13 — Jetzt feiert die ganze Stadt Weihnachten. Sogar im Gefängnis.
  crowdXmas: { ...B.crowd67, acts: B.crowd67.acts!.map((a, i) => ({ ...a, face: "happy", pose: PARTY[i % PARTY.length] })),
    ui: snowy((s) => <Comments texts={["FROHE WEIHNACHTEN 🎄", "HO HO HO 🎅", "Kevin 💀"]} at={s} every={9} />) },
  cellParty: { ...B.cellBoth, acts: santa(B.cellBoth.acts, "happy", { dance: 1 })?.map((a, i) => a.c === "kevin" ? a : { ...a, face: "happy", pose: PARTY[i % PARTY.length] }),
    props: withProps(B.cellBoth, (u, t) => cellTree(t)), ui: snowy() },
  // 14 — Und wenn du heute schon ein Türchen aufgemacht hast, kommst du auch rein.
  commentBox6: { ...B.commentBox, ui: (s) => <CommentJail at={s} text="Türchen offen!!" stampAt={45} /> },
};

// Huss/narrator po świątecznemu: czapka Mikołaja zamiast samego 67, śnieg w kadrze (refren ilustruje odcinek)
const xmasIch = (sp: SpecE03): SpecE03 => ({ ...sp, acts: sp.acts?.map((a) => a.c === "ich" ? { ...a, look: { ...(a.look ?? {}), hat: "santa" as const, hatColor: "#d01f2a", hatAccent: "#ffffff" }, pose: a.pose?.six7 ? { ...a.pose, six7: 0, dance: 1, jump: 0.4 } : a.pose } : a), ui: snowy(sp.ui) });
// B-19: w odjeździe (hussOutro) cel kamery uciekał szybciej niż kamera -> twarz na krawędzi. Cel trzymany na Ich do ~85%.
{ const sp: any = SHOTS_E06.hussOutro; if (sp?.cam?.fn) { const fn0 = sp.cam.fn, f0 = fn0(0);
  const fn = (u: number) => { const o = fn0(u), w = u < 0.4 ? 1 : Math.max(0, 1 - (u - 0.4) / 0.45) ** 0.7; return { ...o, l: o.l.map((v: number, i: number) => v * (1 - w) + f0.l[i] * w) }; };
  SHOTS_E06.hussOutro = { ...sp, cam: { ...sp.cam, fn, focus: (u: number) => fn(u).l } }; } }
for (const k of ["kevinQ", "hussLow", "hussGrind", "hussSix", "hussFast", "hussOutro", "ichSmug", "ichPoint"]) if (SHOTS_E06[k]) SHOTS_E06[k] = xmasIch(SHOTS_E06[k]);
