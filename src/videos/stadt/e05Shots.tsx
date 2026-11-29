// E05 „Six Seven Teil 2 — jetzt PFLICHT”: ujęcia E03 (te same postacie/lokacje) + warianty z nowymi nakładkami.
import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Counter, Comments } from "./Overlays";
import { close, crowd, walkers, PARKCAM, STREET, MURAT, PI, SW } from "./e01Shots";
import { Kasse, SchoolBoard } from "./PropsE02";
import { Cell, Cake, PriceSign, Door67, Ban67, TvLive, CommentJail } from "./PropsE03";
import { SHOTS_E03, SpecE03 } from "./e03Shots";
import { SPOT } from "./Town";
import { fredoka } from "./fonts";

/** duża pieczątka u góry (poza strefą napisów 0,55–0,65) */
export const Stamp: React.FC<{ at: number; text: string; color?: string; top?: number; size?: number; rot?: number }> = ({ at, text, color = "#1fbf3a", top = 250, size = 120, rot = -6 }) => {
  const f = useCurrentFrame() - at, { fps } = useVideoConfig();
  if (f < 0) return null;
  const k = spring({ frame: f, fps, config: { damping: 9, stiffness: 180 } }), s = 1 + Math.sin(f / 7) * 0.025;
  const fs = Math.min(size, Math.floor(860 / (0.62 * [...text].length))), s0 = Math.max(1, Math.min(2.2, 1040 / (0.62 * fs * [...text].length + 84)));  // B-23: start uderzenia nie wychodzi poza ekran
  return <div style={{ position: "absolute", top, left: 0, right: 0, display: "flex", justifyContent: "center", transform: `scale(${(s0 - (s0 - 1) * k) * s}) rotate(${rot}deg)`, opacity: Math.min(1, k * 1.5) }}>
    <div style={{ fontFamily: fredoka, fontWeight: 700, fontSize: fs, color: "#fff", background: color, padding: "6px 34px", borderRadius: 22, border: "8px solid #fff", boxShadow: "0 12px 40px rgba(0,0,0,.55)", whiteSpace: "nowrap" }}>{text}</div></div>;
};
const st = (text: string, color?: string, d = 0, top?: number) => (s: number) => <Stamp at={s + d} text={text} color={color} top={top} />;
const both = (...fs: ((s: number, e: number) => React.ReactNode)[]) => (s: number, e: number) => <>{fs.map((g, i) => <React.Fragment key={i}>{g(s, e)}</React.Fragment>)}</>;
const B = SHOTS_E03, CZ = -8;
const OMA = { x: SPOT.oma.x, z: SPOT.oma.z };
const cake67 = (t: number) => <Cake position={[OMA.x + 0.75, SW, OMA.z + 0.55]} t={t} rotY={0.9} text="67" />;
const MX = -2.35, MZ = -24.4;
const tv = (title: string, sub?: string) => (s: number) => <TvLive at={s} title={title} sub={sub} />;
const SIX = [{ six7: 1, jump: 0.5 }, { six7: 1, talk: 1 }, { six7: 1, dance: 0.4 }, { six7: 1 }, { six7: 1, jump: 0.3, talk: 1 }];
const RED = "#e3191c";
const SCH = { x: SPOT.schule.x, z: SPOT.schule.z };
const board67 = () => <group position={[SCH.x + 0.6, 0.35, SCH.z + 0.2]} scale={0.62}><SchoolBoard position={[0, 1.15, 0]} rotY={-PI / 2} rows={["67, 67,", "67, 67 ✔"]} />
  {[-1, 1].map((s) => <mesh key={s} position={[0.1, 0.55, s * 1.2]}><boxGeometry args={[0.06, 1.6, 0.06]} /><meshStandardMaterial color="#6b4a2b" /></mesh>)}</group>;

export const SHOTS_E05: Record<string, SpecE03> = {
  ...B,
  // 1 — In dieser Stadt war Six Seven verboten. Jetzt ist es Pflicht.
  hook5: { ...B.hookCell, ui: both((s) => <Ban67 at={s} />, st("TEIL 2", RED, 0, 1180)) },
  pflicht: { ...B.kevinSix, ui: st("67 = PFLICHT ✅", "#1fbf3a", 4) },
  // 3 — Wer nicht jede Stunde Six Seven sagt, kommt sofort ins Gefängnis.
  copCheck: { ...B.copArrest, acts: [{ ...B.copArrest.acts![0], pose: { cross: 1, shake: 0.6 } }, ...B.copArrest.acts!.slice(1)], ui: st("0× 67 HEUTE ❌", RED, 10) },
  // 4 — In der Schule gibt es nur noch eine Note. Sechs. Sieben.
  schoolNote: { ...B.schoolBoard, props: board67, ui: st("NOTE: 6-7 ✅", "#1fbf3a", 30) },
  pupilsHappy: { ...B.pupilsShock, acts: B.pupilsShock.acts!.map((a, i) => ({ ...a, face: "grin", pose: SIX[i % SIX.length] })), props: board67 },
  teacher: { ...B.teacher, props: board67 },
  // 5 — Der Döner kostet wieder sechs Euro siebzig. Der Dönermann weint vor Glück.
  price670: { ...B.priceClose, props: () => <PriceSign position={[1.5, 0, -5.0]} rotY={-0.67} k={1} />, ui: st("WIEDER 6,70 €", "#1fbf3a", 20) },
  doenerCry: { ...B.doenerMurat, acts: [MURAT("cry", { six7: 1 })], props: () => <Kasse position={[2.15, 1.05, -5.4]} rotY={-0.6} text="6,70 €" /> },
  // 6 — Meine Oma wird jetzt jedes Jahr siebenundsechzig. Für immer.
  omaCake67: { ...B.omaCake, props: (u, t) => cake67(t) },
  omaForever: { ...B.omaSix, props: (u, t) => cake67(t), ui: st("67 FÜR IMMER ♾️", "#7a3cff", 6) },
  // 7 — Der Postbote liefert nur noch an Hausnummer siebenundsechzig. Alle anderen haben umgebaut.
  postHappy: { ...B.postDoor, acts: [{ ...B.postDoor.acts![0], face: "happy", pose: { six7: 1 } }] },
  door67b: { ...B.door67, ui: st("NUR NR. 67 📦", "#ff8a00", 10) },
  streetAll67: { ...B.calmTown, acts: walkers(-4, 8, { face: "grin", pose: { six7: 1 } }), ui: (s) => <Counter from={12} to={67} at={s} dur={30} icon="🏠" suffix=" = 67" /> },
  // 8 — Und Kevin? Der saß drei Wochen im Gefängnis, nur weil er es gesagt hat.
  flashTally: { ...B.cellTally, fxo: { ...(B.cellTally.fxo ?? {}), sat: -0.75, contrast: 0.1 }, ui: both(B.cellTally.ui!, st("TEIL 1", "#555", 0, 1180)) },
  flashWide: { ...B.cellWide, fxo: { ...(B.cellWide.fxo ?? {}), sat: -0.75, contrast: 0.1 } },
  // 9 — Jetzt sagt er es nie wieder. Aus Prinzip.
  kevinNo: { fx: "close", fxo: { sat: 0.25 }, ...close("kevin", -2.3, -4.3, { r: PI / 2 + 0.2, face: "angry", pose: { cross: 1 }, zoom: 0.85 }), ui: st("NIE WIEDER ❌", RED, 12) },
  kevinAlone: { fx: "street", fxo: { sat: 0.3 }, cam: { ...STREET, shake: 0.004 },
    acts: [{ c: "kevin", face: "angry", pose: { cross: 1 }, p: [-1.0, SW, -6.2], r: 0.2 }, ...walkers(-4, 8, { face: "grin", pose: { six7: 1, jump: 0.3 } })] },
  // 10 — Also sitzt er wieder drin.
  backInCell: { ...B.cellWide, acts: [{ c: "kevin", face: "angry", pose: { cross: 1 }, p: [-0.4, 0.1, CZ - 1.3], r: 0.15 }],
    ui: (s) => <Counter from={21} to={0} at={s + 10} dur={30} icon="📅" suffix=" Tage" /> },
  // refren po celi — tłum za kratą robi 67 do Kevina
  crowdAtCell: { light: "day", fx: "close", fxo: { sat: 0.3, bright: 0.04, bokeh: 1.4 }, cam: { p: [0.2, 1.5, CZ - 3.6], l: [0, 1.1, CZ + 1.5], fov: 50, shake: 0.006, focus: [0, 1.0, CZ + 1.4] },
    acts: [{ c: "extra1", face: "grin", pose: SIX[0], p: [-1.0, SW, CZ + 1.4], r: PI }, { c: "extra2", face: "grin", pose: SIX[1], p: [0.0, SW, CZ + 1.6], r: PI, dt: 0.3 },
      { c: "extra3", face: "grin", pose: SIX[2], p: [1.0, SW, CZ + 1.4], r: PI, dt: 0.6 }],
    props: (u, t) => <Cell position={[0, 0, CZ]} t={t} /> },
  // 11 — Dann kam die große Rede vom Bürgermeister. Live im Fernsehen.
  tvMayor5: { ...B.tvMayor, ui: tv("EILMELDUNG", "Neue Regel vom Bürgermeister") },
  // 12 — Liebe Leute. Ab morgen gilt eine neue Zahl. Sechs... sieben...
  tvTalk5: { ...B.tvMayorTalk, ui: tv("NEUE ZAHL AB MORGEN") },
  tvZoom5: { ...B.tvZoom, ui: tv("NEUE ZAHL AB MORGEN") },
  // 13 — ACHT!
  mayor68: { ...B.mayorSmile, acts: undefined, ...close("mayor", MX, MZ, { r: PI / 2 - 0.7, face: "evil", pose: { armsUp: 1, talk: 1 }, zoom: 0.7, fast: true, shake: 0.008 }),
    props: (B.mayorSmile as any).props, ui: both(tv("AB MORGEN: 68"), st("6 7 8 ?!", RED, 0, 330)) },
  freeze5: { ...B.crowdFreeze },
  // 14 — Die ganze Stadt ist eskaliert...
  crowd67c: { ...B.crowd67, ui: (s) => <Comments texts={["NEIN!! 67 FOREVER", "68?? 💀", "SIX SEVEN!!"]} at={s} every={9} /> },
  oma67b: { ...B.oma67, props: (u, t) => cake67(t) },
  // 15 — Und wenn du jetzt KEIN Six Seven in die Kommentare schreibst... kommst du auch rein.
  commentBox5: { ...B.commentBox, ui: (s) => <CommentJail at={s} text="kein 67 💀" stampAt={45} /> },
  // finał refrenu: wszyscy robią 67, Kevin za kratą też
  kevinCell67: { ...B.kevinSix, ui: undefined },
};
