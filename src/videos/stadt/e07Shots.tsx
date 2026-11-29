// E07 „67 Wörter am Tag”: Kevin (narrator) ma limit słów, Lena czeka przy fontannie w parku, Huss = luka (nie liczy się).
import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Counter, Comments } from "./Overlays";
import { PI, close, crowd, walkers, PARKCAM, STREET } from "./e01Shots";
import { BroetchenBag, Hearts, SchoolBoard } from "./PropsE02";
import { Monitor, Sign } from "./PropsE04";
import { Clock } from "./PropsV3";
import { Paper } from "./Props";
import { SpecE03, ActE03 } from "./e03Shots";
import { SHOTS_E05, Stamp } from "./e05Shots";
import { SPOT } from "./Town";
import { CAST, BLOCK_CAST, R6Look, R6Pose, Face } from "./R6";
import { fredoka } from "./fonts";

type V3 = [number, number, number];
const B = SHOTS_E05, RED = "#e3191c", GREEN = "#1fbf3a", PINK = "#ff4fa0", VIO = "#7a3cff", GOLD = "#e8a21a";
// obsada E07 (styl jak CAST, bez głowy-kostki)
const unblock = (l: R6Look): R6Look => ({ ...l, block: false });
CAST.kumpel ??= unblock(BLOCK_CAST.kumpel);
CAST.lehrer ??= { ...unblock(BLOCK_CAST.lehrer), acc: ["glasses"] };
CAST.opa ??= { skin: "#f2d2b0", hair: "#d8d8d8", beard: "#e4e4e4", shirt: "#c8102e", pants: "#3a3a46", shoes: "#2a1d14", face: "smug", hat: "capBack", hatColor: "#c8102e", hatAccent: "#fff", cloth: "tee", accent: "#fff", print: "FAN", acc: ["glasses"] };
CAST.baeckerin ??= { skin: "#f5d6b8", shirt: "#ffffff", pants: "#6b4a2b", shoes: "#3a2a1a", face: "smug", hat: "chef", hatColor: "#ffffff", cloth: "apron", accent: "#d8902a", print: "BÄCKEREI" };

const st = (text: string, color?: string, d = 0, top?: number) => (s: number) => <Stamp at={s + d} text={text} color={color} top={top} />;
const both = (...fs: ((s: number, e: number) => React.ReactNode)[]) => (s: number, e: number) => <>{fs.map((g, i) => <React.Fragment key={i}>{g(s, e)}</React.Fragment>)}</>;
const TAPE: Partial<R6Look> = { acc: ["tape"] }, KTAPE: Partial<R6Look> = { acc: ["headphones", "tape"] };
const tape = (a: ActE03): ActE03 => ({ ...a, look: { ...(a.look ?? {}), acc: [...(CAST[a.c]?.acc ?? []), "tape"] } });

/** pop-in karta 2D (Zettel / telefon / tłumaczenie) — górna strefa, poza pasem napisów */
const Card: React.FC<{ at: number; top?: number; rot?: number; bg?: string; fg?: string; lines: string[]; size?: number; border?: string }> = ({ at, top = 200, rot = -4, bg = "#fff3a6", fg = "#1e2a6e", lines, size = 76, border = "#e8c84a" }) => {
  const f = useCurrentFrame() - at, { fps } = useVideoConfig();
  if (f < 0) return null;
  const k = spring({ frame: f, fps, config: { damping: 11, stiffness: 170 } });
  return <div style={{ position: "absolute", top, left: 0, right: 0, display: "flex", justifyContent: "center", transform: `scale(${0.55 + 0.45 * k}) rotate(${rot}deg)`, opacity: k }}>
    <div style={{ background: bg, color: fg, border: `6px solid ${border}`, borderRadius: 18, padding: "28px 46px", maxWidth: 860, boxShadow: "0 16px 44px rgba(0,0,0,.5)", fontFamily: fredoka, fontWeight: 700, fontSize: size, lineHeight: 1.12, textAlign: "center" }}>
      {lines.map((l, i) => <div key={i}>{l}</div>)}
    </div></div>;
};
const note = (n = 4) => (s: number) => <Card at={s} lines={["Brunnen, 17 Uhr.", "Heute läuft", "meine Zeit ab.", "– Lena ♥"].slice(0, n)} />;
const clockUI = (text: string, color = "#111") => (s: number) => <Card at={s} top={210} rot={0} bg="#111" fg="#ff3b3b" border={color} size={150} lines={[text]} />;
const call = (s: number) => <Card at={s} top={210} rot={0} bg="#1fbf3a" fg="#fff" border="#fff" size={84} lines={["📞 MAMA ❤️"]} />;
const sub = (text: string) => (s: number) => <Card at={s + 4} top={230} rot={-2} bg="#fff" fg={VIO} border={VIO} size={80} lines={["= " + text]} />;

/** serce narysowane palcem na wodzie fontanny: rośnie (draw) albo odpływa (away) */
const WaterHeart: React.FC<{ u: number; away?: boolean }> = ({ u, away }) => {
  const k = away ? 1 : Math.min(1, u * 1.4), dx = away ? -0.9 * u : 0, dz = away ? -0.5 * u : 0, fade = away ? 1 - 0.6 * u : 1;
  const m = <meshStandardMaterial color="#ff2d55" emissive="#ff2d55" emissiveIntensity={0.9 * fade} transparent opacity={0.95 * fade} />;
  return <group position={[FX + 1.35 + dx, 0.53, FZ - 0.9 + dz]} rotation={[-PI / 2, 0, PI / 2 + (away ? u * 1.2 : 0)]} scale={0.32 * k}>
    <mesh position={[-0.28, 0.2, 0]}><circleGeometry args={[0.36, 24]} />{m}</mesh>
    <mesh position={[0.28, 0.2, 0]}><circleGeometry args={[0.36, 24]} />{m}</mesh>
    <mesh position={[0, -0.12, 0]} rotation={[0, 0, PI / 4]}><planeGeometry args={[0.72, 0.72]} />{m}</mesh>
  </group>;
};

// --- miejsca ---
const KX = SPOT.kevin.x - 0.4, KZ = SPOT.kevin.z + 0.4, KR = -PI / 2;
const SCH = { x: SPOT.schule.x, z: SPOT.schule.z }, OPA = { x: SPOT.oma.x, z: SPOT.oma.z }, BAK = { x: SPOT.post.x, z: SPOT.post.z + 1.0 };
const FX = -18, FZ = -42, PKY = 0.075;                // fontanna w parku = Brunnen
const LX = -15.3, LZ = -41.6, KFZ = -42.5;          // Lena i Kevin przy fontannie (twarzą do +x, fontanna w tle)
const D0 = { light: "day" as const, fx: "close" as const, fxo: { sat: 0.28, bright: 0.04, bokeh: 2.5 } };
const DUSKO = { light: "dusk" as const, fx: "close" as const, fxo: { sat: 0.3, bright: 0.06, bokeh: 2.5 } };
type CO = Parameters<typeof close>[3];
const kc = (o: CO = {}, base: { light?: any; fx: any; fxo?: any } = D0): SpecE03 => ({ ...base, ...close("kevin", KX, KZ, { r: KR, ...o }) });
const kt = (o: CO = {}, base: { light?: any; fx: any; fxo?: any } = D0): SpecE03 => kc({ ...o, look: { ...KTAPE, ...(o?.look ?? {}) } }, base);
// przy fontannie
const lc = (o: CO = {}, base: { light?: any; fx: any; fxo?: any } = D0): SpecE03 => ({ ...base, ...close("lena", LX, LZ, { r: PI / 2 + 0.2, y: PKY, ...o }) });
const kfc = (o: CO = {}, base: { light?: any; fx: any; fxo?: any } = D0): SpecE03 => ({ ...base, ...close("kevin", LX, KFZ, { r: PI / 2 - 0.2, y: PKY, look: KTAPE, ...o }) });
const TWO = { p: [-9.6, 1.4, -42.05] as V3, l: [-15.3, 0.95, -42.05] as V3, fov: 40, focus: [-15.3, 1.0, -42.05] as V3, mv: [-0.3, 0, 0] as V3 };
const two = (kf: Face, kp: R6Pose, lf: Face, lp: R6Pose, o: Partial<SpecE03> = {}, kTape = true): SpecE03 => ({
  ...D0, fx: "park", cam: TWO, ...o,
  acts: [{ c: "kevin", face: kf, pose: kp, look: kTape ? KTAPE : undefined, p: [LX, PKY, KFZ], r: PI / 2 - 0.5 }, { c: "lena", face: lf, pose: lp, p: [LX, PKY, LZ], r: PI / 2 + 0.5 }],
});
// szkoła
const SCHOOLCAM = { p: [SCH.x - 0.5, 1.2, SCH.z + 0.25], l: [SCH.x - 2.2, 0.72, SCH.z], fov: 52, mv: [-0.25, 0, 0], zoom: 0.92, fast: true, shake: 0.004, focus: [SCH.x - 2.1, 0.75, SCH.z] } as any;
const board = (rows: string[]) => () => <group position={[SCH.x + 0.6, 0.35, SCH.z + 0.2]} scale={0.62}><SchoolBoard position={[0, 1.15, 0]} rotY={-PI / 2} rows={rows} /></group>;
const tc = (o: CO, rows: string[]): SpecE03 => ({ ...D0, ...close("lehrer", SCH.x - 0.1, SCH.z + 1.4, { r: -PI / 2 - 0.25, ...o }), props: board(rows) });
// ulica / tłum
const asK = (sp: SpecE03, pose?: R6Pose, look: Partial<R6Look> = KTAPE): SpecE03 => ({ ...sp, acts: sp.acts?.map((a) => a.c === "ich" ? { ...a, c: "kevin", look: { ...(a.look ?? {}), ...look }, ...(pose ? { pose } : {}) } : a) });
const HUSSP: R6Pose[] = [{ armsUp: 1, jump: 0.5 }, { wave: 1, talk: 1 }, { armsUp: 0.8, dance: 0.5 }, { point: 1, jump: 0.3 }, { dance: 1 }];
const tapedCrowd = (face: Face, poses = HUSSP) => crowd(face, poses).map(tape);
const ex = (o: CO): SpecE03 => ({ ...D0, fx: "close", ...close("extra2", -2.3, -3.2, { r: PI / 2, ...o }) });
const opa = (o: CO, lines: string[], flash = 0): SpecE03 => ({ ...D0, ...close("opa", OPA.x, OPA.z, { r: PI / 2, ...o }), props: () => <Monitor p={[OPA.x + 0.45, 1.05, OPA.z - 0.85]} ry={PI / 2 - 0.5} lines={lines} flash={flash} /> });
const bak = (o: CO): SpecE03 => ({ ...D0, ...close("baeckerin", BAK.x, BAK.z, { r: PI / 2, ...o }),
  props: () => <><Sign p={[BAK.x - 0.75, 1.75, BAK.z]} w={1.5} h={0.42} text="BÄCKEREI" bg="#d8902a" fg="#fff" ry={PI / 2} /><BroetchenBag position={[BAK.x + 0.42, 0.62, BAK.z - 0.35]} rotY={PI / 2} /></> });
const kum = (o: CO): SpecE03 => ({ ...D0, ...close("kumpel", KX - 0.2, KZ - 1.6, { r: KR + 0.3, ...o }) });
const PARTY = crowd("happy", HUSSP);
const parkAll = (extra: ActE03[] = []): ActE03[] => [...PARTY, ...extra];
const fountainTwoActs: ActE03[] = [{ c: "kevin", face: "happy", pose: { armsUp: 1, jump: 0.4 }, look: KTAPE, p: [FX + 2.6, PKY, FZ - 0.7], r: PI / 2 }, { c: "lena", face: "happy", pose: { wave: 1, jump: 0.4 }, p: [FX + 2.6, PKY, FZ + 0.7], r: PI / 2 }];
const hearts = (p: V3 = [LX + 0.2, 1.7, -42.05]) => (u: number, t: number) => <Hearts position={p} t={t} />;
const clock = (text: string, p: V3 = [KX - 0.55, 1.45, KZ + 0.75]) => () => <Clock position={p} rotY={-PI / 2} text={text} />;

export const SHOTS_E07: Record<string, SpecE03> = {
  ...B,
  // 1 — In dieser Stadt hat jeder nur siebenundsechzig Wörter am Tag.
  hookFly: { light: "day", fx: "street", fxo: { sat: 0.3 }, cam: { p: [4, 13, 8], l: [0, 1, -10], fov: 56, mv: [-3, -9.5, -11], fast: true }, town: { wide: true }, acts: walkers(-4, 8).map(tape), ui: st("67 WÖRTER / TAG", GOLD, 6, 230) },
  hook67: { ...B.crowd67, acts: crowd("grin", [{ talk: 1 }, { talk: 1, point: 1 }, { shake: 1, talk: 1 }]), ui: (s) => <Counter from={0} to={67} at={s} dur={26} icon="🗣️" suffix=" Wörter" /> },
  hookTape: { ...B.calmTown, acts: walkers(-6, 4, { face: "shock", pose: { cross: 1 } }).map(tape), ui: st("🤐 LEER", RED, 4) },
  // R1 — Huss! Huss! Huss! (z taśmą — Huss przechodzi)
  hussTape: { ...asK(B.hussLow, { armsUp: 1, jump: 0.4 }), ui: st("HUSS!", GOLD, 2) },
  kevinTapeHuss: { ...asK(B.hussGrind, { shake: 1, armsUp: 0.6 }), ui: st("🤐 HUSS!", GOLD, 2) },
  hussCrowd7: { ...B.crowd67, acts: tapedCrowd("happy"), ui: (s) => <Comments texts={["HUSS!", "HUSS HUSS", "🤐 + HUSS?!"]} at={s} every={7} /> },
  hussFast7: { ...asK(B.hussFast, { wave: 1, jump: 0.5 }), ui: st("HUSS HUSS", GOLD, 2) },
  // 3 — Wort achtundsechzig, und dein Mund klebt zu. Bis Mitternacht.
  word68: { ...ex({ face: "grin", pose: { talk: 1, shake: 0.6 }, zoom: 0.85 }), ui: st("WORT 68 ⚠️", RED, 4) },
  tapeSlap: { ...ex({ face: "shock", pose: { armsUp: 0.5 }, look: TAPE, zoom: 0.72, fast: true, shake: 0.01 }), ui: st("KLATSCH! 🤐", RED, 0) },
  midnight: { ...ex({ face: "sad", pose: { cross: 1 }, look: TAPE, zoom: 0.9 }), ui: clockUI("BIS 00:00") },
  // 4 — Nur ein Wort zählt nicht: Huss.
  tapeHuss: { ...ex({ face: "happy", pose: { armsUp: 1, jump: 0.4 }, look: TAPE, zoom: 0.8 }), ui: st("HUSS ✅", GREEN, 2) },
  hussFree: { ...B.crowd67b, acts: walkers(-6, 4, { face: "happy", pose: { armsUp: 1, jump: 0.4 } }).map(tape), ui: st("GRATIS ✅", GREEN, 0) },
  // 5 — Die Bäckerin zeigt nur auf Brötchen.
  baker: { ...bak({ face: "smug", pose: { cross: 1 }, look: TAPE, zoom: 0.9 }), ui: st("🥐 0 WÖRTER", GOLD, 4) },
  bakerPoint: { ...bak({ face: "smug", pose: { point: 1 }, r: PI / 2 + 0.35, zoom: 0.8 }), ui: st("👉 BRÖTCHEN", GOLD, 2) },
  // 6 — Opa spart seine Wörter für Fußball.
  opaTv: { ...opa({ face: "smug", pose: { cross: 1 }, zoom: 0.92 }, ["FUSSBALL", "LIVE ⚽"]), ui: st("SPART 💰", GOLD, 6) },
  opaGoal: { ...opa({ face: "happy", pose: { armsUp: 1, jump: 0.6 }, zoom: 0.78, fast: true, shake: 0.01 }, ["TOOOR!"], 1), ui: st("TOOOR!", RED, 0) },
  // 7 — Mein Lehrer sagt vor der Pause kein Wort.
  teacherMute: { ...tc({ face: "smug", pose: { cross: 1 }, zoom: 0.9 }, ["10:00 PAUSE", "noch 0 Wörter"]), ui: st("🤐", "#555", 6) },
  teacherTape: { ...tc({ face: "sad", pose: { point: 1 }, look: TAPE, zoom: 0.78, fast: true }, ["10:00 PAUSE", "noch 0 Wörter"]), ui: st("VOR DER PAUSE", "#555", 2) },
  // 8 — Ich heiße Kevin und rede zu viel.
  kevinIntro: { ...kc({ face: "grin", pose: { wave: 1 }, zoom: 0.85 }), ui: st("ICH = KEVIN", GREEN, 4) },
  kevinTalk: { ...kc({ face: "happy", pose: { talk: 1, shake: 0.7 }, zoom: 0.75, fast: true }), ui: (s) => <Comments texts={["bla bla bla", "und dann…", "weißt du was?"]} at={s} every={6} /> },
  // 9 — Um neun Uhr bin ich meistens schon stumm.
  kevin9: { ...kc({ face: "smug", pose: { talk: 1 }, zoom: 0.9 }), props: clock("09:00"), ui: clockUI("09:00") },
  kevinTaped: { ...kt({ face: "sad", pose: { cross: 1 }, zoom: 0.75, fast: true }), ui: st("STUMM 🤐", RED, 0) },
  // 10 — Nur Lena aus meiner Klasse nicht.
  lenaIntro: { ...D0, ...close("lena", SCH.x - 0.4, SCH.z - 0.9, { r: -PI / 2, face: "smile", pose: { cross: 1 }, zoom: 0.88 }), props: board(["Klasse 7b", "Lena: 67 ✅"]), ui: st("LENA 💜", VIO, 4) },
  // 11 — Lena redet nie. Sie spart. Für was, weiß keiner.
  lenaQuiet: { ...D0, ...close("lena", SCH.x - 0.4, SCH.z - 0.9, { r: -PI / 2 + 0.2, face: "smile", pose: {}, zoom: 0.8 }), props: board(["Klasse 7b", "Lena: 67 ✅"]), ui: st("0 GESAGT", VIO, 2) },
  lenaSpart: { ...D0, ...close("lena", SCH.x - 0.4, SCH.z - 0.9, { r: -PI / 2 - 0.2, face: "smug", pose: { cross: 1 }, zoom: 0.72 }), props: board(["Klasse 7b", "Lena: 67 ✅"]), ui: (s) => <Counter from={60} to={67} at={s} dur={20} icon="💰" suffix=" gespart" /> },
  lenaMystery: { ...B.pupilsShock, cam: SCHOOLCAM, acts: B.pupilsShock.acts!.map((a, i) => i === 0 ? { ...a, c: "lena", face: "smile" as const, pose: {} } : { ...a, face: "shock" as const, pose: { headScratch: 1 } }), props: board(["Für was???"]), ui: st("FÜR WAS? 🤔", VIO, 4) },
  // 12 — Bis eines Nachmittags ein Zettel von Lena auf meinem Tisch lag.
  classAfternoon: { ...B.pupilsShock, cam: SCHOOLCAM, acts: B.pupilsShock.acts!.map((a, i) => i === 0 ? { ...a, c: "kevin", face: "happy" as const, pose: { talk: 1 } } : { ...a, face: "smile" as const, pose: {} }), props: board(["14:30", "Mathe"]), ui: st("NACHMITTAGS ☀️", GOLD, 4) },
  noteDesk: { ...D0, ...close("kevin", SCH.x - 0.4, SCH.z + 0.5, { r: -PI / 2, face: "shock", pose: { lean: 0.25 }, zoom: 0.85 }), props: () => <Paper position={[SCH.x - 0.95, 0.75, SCH.z + 0.45]} rot={[-PI / 2, 0, 0.3]} />, ui: note(1) },
  // 13 — „Brunnen, siebzehn Uhr. Heute läuft meine Zeit ab.“
  noteRead: { ...D0, ...close("kevin", SCH.x - 0.4, SCH.z + 0.5, { r: -PI / 2 + 0.2, face: "happy", pose: { lean: 0.15 }, zoom: 0.9 }), props: () => <Paper position={[SCH.x - 0.95, 0.75, SCH.z + 0.45]} rot={[-PI / 2, 0, 0.3]} />, ui: note(4) },
  noteClose: { ...D0, ...close("kevin", SCH.x - 0.4, SCH.z + 0.5, { r: -PI / 2, face: "shock", pose: { armsUp: 0.4 }, zoom: 0.68, fast: true, shake: 0.008 }), ui: st("HEUTE?! 😳", PINK, 0) },
  // 14 — Ich hatte noch einundvierzig Wörter.
  kevin41: { ...kc({ face: "smug", pose: { headScratch: 1 }, zoom: 0.85 }), ui: st("41 ÜBRIG ✅", GREEN, 4) },
  // 15 — Genug für eine Antwort, dachte ich.
  kevinConfident: { ...kc({ face: "grin", pose: { cross: 1 }, zoom: 0.78 }), ui: st("EASY 😎", GREEN, 2) },
  // 16 — Dann rief Mama an. „Alles gut, hab dich lieb.“ Sechsunddreißig.
  mamaCall: { ...kc({ face: "shock", pose: { phone: 1 }, zoom: 0.85 }), ui: call },
  mamaTalk: { ...kc({ face: "happy", pose: { phone: 1, talk: 1 }, zoom: 0.78 }), ui: st("HAB DICH LIEB ❤️", PINK, 2) },
  count36: { ...kc({ face: "shock", pose: { phone: 1 }, zoom: 0.65, fast: true, shake: 0.01 }), ui: st("−5 💀", RED, 0) },
  // 17 — Dann kam mein Kumpel. „Kevin, bist du verliebt?“
  kumpelCome: { ...kum({ face: "grin", pose: { walk: 1, wave: 0.6 }, zoom: 0.88 }), ui: st("KUMPEL 😏", GREEN, 2) },
  kumpelTease: { ...kum({ face: "smug", pose: { point: 1, talk: 1 }, zoom: 0.78 }), ui: st("VERLIEBT? 😍", PINK, 2) },
  // 18 — „Nein!“ Fünfunddreißig.
  kevinNein: { ...kc({ face: "angry", pose: { shake: 1, talk: 1 }, zoom: 0.7, fast: true, shake: 0.01 }), ui: st("NEIN!", RED, 0) },
  // 19 — „Gar nicht, Mann, lass mich!“ Dreißig.
  kevinDeny: { ...kc({ face: "angry", pose: { facepalm: 1 }, zoom: 0.8 }), ui: st("−5 💀", RED, 6) },
  // 20 — Er fragte weiter. Ich antwortete weiter.
  kumpelAsk: { ...kum({ face: "grin", pose: { talk: 1, shake: 0.5 }, zoom: 0.82 }), ui: (s) => <Comments texts={["Wer ist es?", "Lena, oder?", "Sag schon!"]} at={s} every={6} /> },
  kevinAnswer: { ...kc({ face: "angry", pose: { talk: 1, shake: 0.8 }, zoom: 0.78, fast: true }), ui: st("BLA BLA BLA", RED, 2) },
  // 21 — Zwanzig. Zwölf. Sieben.
  countDown: { ...kc({ face: "shock", pose: { facepalm: 1 }, zoom: 0.62, fast: true, shake: 0.012 }), ui: st("⚠️ FAST LEER", RED, 0) },
  // 22 — Am Brunnen fragte mich ein Tourist nach der Uhrzeit.
  fountainArrive: { ...D0, fx: "park", cam: { p: [-8.5, 1.6, -42.0], l: [-18, 0.9, -42.3], fov: 48, mv: [-0.8, -0.1, 0], focus: [-13.2, 1.0, -42.4] },
    acts: [{ c: "kevin", face: "happy", pose: { walk: 1, walkSpeed: 1.6 }, p: [-12.4, PKY, -42.4], r: -PI / 2, mv: [-1.6, 0] }], ui: st("16:58 ⛲", GOLD, 4) },
  touristAsk: { ...D0, ...close("tourist", -14.6, -43.7, { r: PI / 2 + 0.3, y: PKY, face: "smile", pose: { point: 1, talk: 1 }, zoom: 0.85 }), props: () => <Clock position={[-13.9, 1.7, -44.3]} rotY={PI / 2} text="16:59" />, ui: st("WIE SPÄT? 🕓", GOLD, 2) },
  // 23 — „Es ist genau sechzehn Uhr neunundfünfzig, tschüss.“
  kevinTime: { ...kfc({ face: "happy", pose: { talk: 1, point: 0.5 }, look: undefined, zoom: 0.82 }), ui: clockUI("16:59") },
  kevinTschuess: { ...kfc({ face: "grin", pose: { wave: 1 }, look: undefined, zoom: 0.78 }), ui: st("TSCHÜSS 👋", GREEN, 0) },
  // 24 — Klick. Mein Mund klebte zu. Null.
  tapeClick: { ...kfc({ face: "shock", pose: { armsUp: 0.5 }, zoom: 0.7, fast: true, shake: 0.012 }), ui: st("KLICK 🤐", RED, 0) },
  tapeClose: { ...kfc({ face: "sad", pose: { facepalm: 0.6 }, zoom: 0.58 }), ui: st("ZU.", RED, 2) },
  count0: { ...kfc({ face: "cry", pose: { cross: 1 }, zoom: 0.8 }), ui: st("0 WÖRTER", RED, 0) },
  // 25 — Lena stand schon am Brunnen. Sie wartete.
  lenaWaits: { ...two("shock", {}, "smile", { cross: 1 }), ui: clockUI("17:00", VIO) },
  lenaWatch: { ...lc({ face: "smile", pose: {}, zoom: 0.85 }), ui: st("👀", VIO, 4) },
  // 26 — Ich zeigte auf mich, auf sie, auf den Brunnen.
  pointMe: { ...kfc({ face: "happy", pose: { point: 1 }, r: PI / 2 + 0.6, zoom: 0.82 }), ui: st("ICH 👈", GREEN, 0) },
  pointHer: { ...two("happy", { point: 1 }, "smile", {}), ui: st("DU 👉", PINK, 0) },
  pointFountain: { ...kfc({ face: "happy", pose: { point: 1 }, r: PI / 2 - 0.9, zoom: 0.85 }), ui: st("⛲ BRUNNEN", "#2f7bff", 0) },
  // 27 — Sie dachte, ich will Brötchen.
  lenaThinks: { ...lc({ face: "happy", pose: { headScratch: 1 }, zoom: 0.82 }), props: () => <BroetchenBag position={[LX + 0.4, 0.62, LZ + 0.4]} rotY={PI / 2} />, ui: st("🥐 BRÖTCHEN?", GOLD, 2) },
  // 28 — Ich wollte schreiben. Kein Stift.
  kevinWrite: { ...kfc({ face: "happy", pose: { headScratch: 1 }, zoom: 0.85 }), props: () => <Paper position={[LX + 0.5, 0.9, KFZ - 0.3]} rot={[-0.6, PI / 2, 0]} />, ui: st("✍️ ?", GREEN, 2) },
  noPen: { ...kfc({ face: "sad", pose: { facepalm: 1 }, zoom: 0.75, fast: true }), ui: st("KEIN STIFT ❌", RED, 0) },
  // 29 — Ich malte ein Herz ins Wasser. Es schwamm weg.
  heartDraw: { ...D0, fx: "park", cam: { p: [-13.3, 1.9, -43.4], l: [-16.3, 0.8, -42.6], fov: 44, mv: [-0.15, -0.1, 0], focus: [-15.6, 1.0, -42.6] },
    acts: [{ c: "kevin", face: "happy", pose: { lean: 0.45, point: 1 }, look: KTAPE, p: [-15.45, PKY, -42.55], r: -PI / 2 + 0.2 }], props: (u) => <WaterHeart u={u} />, ui: st("❤️", PINK, 10) },
  heartAway: { ...D0, fx: "park", cam: { p: [-13.3, 1.9, -43.4], l: [-16.3, 0.8, -42.6], fov: 44, mv: [-0.25, -0.1, 0.1], focus: [-15.8, 0.9, -42.7] },
    acts: [{ c: "kevin", face: "sad", pose: { lean: 0.3 }, look: KTAPE, p: [-15.45, PKY, -42.55], r: -PI / 2 + 0.2 }], props: (u) => <WaterHeart u={u} away />, ui: st("…WEG 💔", "#555", 8) },
  // 30 — Da wurde mir klar: Huss zählt nicht.
  kevinIdea: { ...kfc({ face: "shock", pose: { armsUp: 0.4 }, zoom: 0.72, fast: true }), ui: st("💡 HUSS ZÄHLT NICHT", GREEN, 0) },
  hussIdea: { ...kfc({ face: "happy", pose: { point: 1, jump: 0.3 }, zoom: 0.82 }), ui: st("HUSS = 0 ✅", GREEN, 2) },
  // 31 — Also sagte ich Huss. Leise. Das hieß: Ich bin da.
  hussQuiet: { ...kfc({ face: "smile", pose: { wave: 0.4 }, zoom: 0.85 }), ui: st("huss… (leise)", VIO, 2) },
  lenaHears: { ...lc({ face: "shock", pose: {}, zoom: 0.8 }), ui: st("❗", PINK, 2) },
  subBinDa: { ...two("smile", { wave: 0.5 }, "smile", {}), ui: sub("„Ich bin da.”") },
  // 32 — Ich sagte Huss. Zittrig. Das hieß: Ich mag dich.
  hussShaky: { ...kfc({ face: "smile", pose: { shake: 1 }, zoom: 0.75, shake: 0.01 }), ui: st("h-h-huss…", VIO, 2) },
  kevinShaky: { ...kfc({ face: "sad", pose: { shake: 0.7, cross: 0.5 }, zoom: 0.65, shake: 0.008 }), ui: st("😳", PINK, 2) },
  subMagDich: { ...two("smile", { shake: 0.5 }, "happy", {}), props: hearts(), ui: sub("„Ich mag dich.”") },
  // 33 — Lena lächelte. Und dann redete sie.
  lenaSmile: { ...lc({ face: "happy", pose: {}, zoom: 0.82 }), props: hearts([LX + 0.1, 1.75, LZ]), ui: st("😊", PINK, 6) },
  lenaTalks: { ...lc({ face: "happy", pose: { talk: 1 }, zoom: 0.72, fast: true }), ui: st("SIE REDET! 😱", PINK, 0) },
  // 34 — Siebenundsechzig Wörter, den ganzen Tag gespart. Alle für mich.
  lena67: { ...lc({ face: "happy", pose: { talk: 1, wave: 0.4 }, zoom: 0.8 }), ui: st("67 GESPART 💰", GOLD, 2) },
  lenaSaved: { ...lc({ face: "smile", pose: { talk: 1 }, r: PI / 2 + 0.5, zoom: 0.85 }), ui: st("DEN GANZEN TAG", VIO, 2) },
  allForMe: { ...two("happy", {}, "happy", { talk: 1 }), props: hearts(), ui: st("ALLE FÜR MICH 🥹", PINK, 2) },
  // 35 — „Ich rede nie, damit ich dir zuhören kann.“
  lenaConfess: { ...lc({ face: "smile", pose: { talk: 1 }, zoom: 0.7 }), props: hearts([LX + 0.1, 1.75, LZ]), ui: st("💜", VIO, 30) },
  kevinMelt: { ...kfc({ face: "cry", pose: { facepalm: 0.4 }, zoom: 0.72 }), props: hearts([LX + 0.1, 1.75, KFZ]), ui: st("🥹", PINK, 2) },
  // 36 — Ich sagte Huss. Sie sagte Huss.
  kevinHussLena: { ...kfc({ face: "happy", pose: { armsUp: 0.8, jump: 0.3 }, zoom: 0.78 }), ui: st("HUSS ❤️", GOLD, 0) },
  lenaHuss: { ...lc({ face: "happy", pose: { wave: 1, jump: 0.3 }, zoom: 0.78 }), ui: st("HUSS 💜", PINK, 0) },
  // R5 — Huss! Huss! Huss!
  coupleHuss: { ...two("happy", { armsUp: 1, jump: 0.5 }, "happy", { armsUp: 1, jump: 0.5 }, { cam: { ...TWO, shake: 0.008, zoom: 0.9 } }), props: hearts(), ui: st("HUSS!", GOLD, 0) },
  fountainCrowd: { ...B.crowd67, acts: parkAll(fountainTwoActs), ui: (s) => <Comments texts={["HUSS!", "HUSS HUSS", "❤️❤️❤️"]} at={s} every={6} /> },
  hussCrowd7b: { ...B.crowd67, cam: { ...PARKCAM, mv: [-2.2, -0.3, 0], shake: 0.01, fast: true }, acts: parkAll(fountainTwoActs).map((a, i) => ({ ...a, pose: { armsUp: 1, jump: 0.3 + (i % 3) * 0.2 } })), ui: st("HUSS!", GOLD, 0) },
  coupleHearts: { ...two("happy", { dance: 1 }, "happy", { dance: 1 }, { cam: { ...TWO, mv: [0.4, 0.1, 0], zoom: 0.85 } }), props: hearts(), ui: st("❤️ HUSS ❤️", PINK, 0) },
  // 38 — Die ganze Stadt am Brunnen sagte es mit.
  townFountain: { ...B.crowd67, cam: { ...PARKCAM, mv: [-1.0, 0.4, 0] }, acts: parkAll(fountainTwoActs).map((a) => ({ ...a, pose: { wave: 1, talk: 1 } })), ui: st("GANZE STADT ⛲", "#2f7bff", 2) },
  townHuss: { ...B.crowd67, cam: { ...PARKCAM, mv: [-2.6, -0.3, 0], shake: 0.01, fast: true }, acts: parkAll(fountainTwoActs).map((a) => ({ ...a, pose: { armsUp: 1, jump: 0.5 } })), ui: st("HUSS HUSS HUSS", GOLD, 0) },
  // 39 — Jetzt sagt abends die halbe Stadt nur noch Huss. Und keiner zählt mit.
  eveningTown: { light: "dusk", fx: "street", fxo: { sat: 0.3 }, cam: STREET, acts: walkers(-6, 4, { face: "happy", pose: { walk: 1, wave: 0.5 } }), ui: st("ABENDS 🌆", VIO, 4) },
  eveningHuss: { light: "dusk", fx: "street", fxo: { sat: 0.3 }, cam: { ...STREET, shake: 0.006 }, acts: walkers(-6, 4, { face: "happy", pose: { armsUp: 1, jump: 0.4 } }), ui: (s) => <Comments texts={["Huss.", "Huss!", "Huss? 😂"]} at={s} every={7} /> },
  noCounter: { ...two("happy", { cross: 1 }, "happy", { talk: 1 }, { ...DUSKO, fx: "park", cam: TWO }), ui: st("KEINER ZÄHLT ✌️", GREEN, 2) },
  // 40 — In dieser Stadt hat jeder siebenundsechzig Wörter. Und ein Huss.
  outro67: { ...kc({ face: "wink", pose: { headScratch: 1 }, look: KTAPE, zoom: 0.85 }, DUSKO), ui: st("67 + 1 HUSS", GOLD, 4) },
  outroHuss: { ...two("happy", { armsUp: 1, jump: 0.4 }, "happy", { wave: 1, jump: 0.4 }, { ...DUSKO, fx: "park", cam: { ...TWO, mv: [1.2, 0.5, 0] } }), props: hearts(), ui: st("HUSS!", GOLD, 0) },
};
