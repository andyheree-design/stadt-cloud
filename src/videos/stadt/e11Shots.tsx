// E11 „ICH STECH DICH AB”: pszczoła-gangus. Id ujęć = timeline.json (tools/builder/stadt_e11_build.py).
// STAN 27.12: ujęcia pierwszych 10 s do oceny (gasse … okay) + lehrer. Pozostałe 25 dopiero po akceptacji pszczoły przez użytkownika.
import React from "react";
import { CAST, R6Look, Face } from "./R6";
import type { Mode, Guy } from "./Crowd";
import { block } from "./Crowd";
import type { Akteur9, Menge9 } from "./Leben9";
import { V3 } from "./Hase9";
import "./e08Shots"; // obsada E08 (Ben, Oma, Busfahrer, Bürgermeister …)
import { Y0, Schild, Staub10 } from "./Welt10";
import { Ball } from "./Tiere";
import { Biene, Klinge11 } from "./Biene11";
import { RAUM11, Mauer11, BoeseAugen, Spot11, Streife11, Donut11, DoenerRegen, Hefte11, Schweiss } from "./Welt11";
import { Tauben11, Kasse11, Scheine11 } from "./Dinge11";
import TL from "../../../public/stadt/e11/timeline.json";

const PI = Math.PI, klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), glatt = (x: number) => { const q = klemm(x); return q * q * (3 - 2 * q); }, mix = (a: number, b: number, k: number) => a + (b - a) * k;
type CamF = { p: V3; l: V3; fov: number; fn?: (u: number) => { p: V3; l: V3; fov: number }; shake?: number };
export type Act11 = Akteur9 & { c: string; face?: Face; look?: Partial<R6Look>; yell?: boolean; say?: boolean; hold?: React.ReactNode };
export type Spec11 = { ort: string; art: "push" | "kran" | "seitlich" | "schnapp" | "steht" | "schwenk"; cam: CamF; capY?: number; kadr?: "plan"; raum?: keyof typeof RAUM11; acts?: Act11[]; crowd?: (Menge9 & { mode?: Mode; faces?: Face[]; mouth?: number })[]; props?: (u: number, t: number, f: number) => React.ReactNode; /** 1 = dzień, <0,5 = noc */ L?: number; R?: number; bokeh?: number; fokus?: V3 };
const M = TL.marken as Record<string, number>, SH = TL.shots as { id: string; s: number; e: number }[], shot = (id: string) => SH.find((s) => s.id === id)!;
const ab = (f: number, id: string) => (f - shot(id).s) / 60;
/** usta pszczoły: tylko w jej własnych kwestiach, sylaba po sylabie */
const EIGEN = (TL.lines as any[]).filter((l) => l.art === "okrzyk" || l.art === "original").flatMap((l) => l.words as { t: string; s: number; e: number }[]);
export const mund = (f: number) => { const w = EIGEN.find((x) => f >= x.s && f < x.e); if (!w) return 0; const n = Math.max(1, (w.t.match(/[aeiouyäöü]+/gi) ?? []).length), k = ((f - w.s) / Math.max(1, w.e - w.s)) * n; return 1.2 + 3.8 * Math.sin(PI * (k % 1)); };

CAST.poli11 = { hd: true, skin: "#e8b68c", hair: "#5a3820", shirt: "#2b4a86", pants: "#1d2a4c", shoes: "#17171c", face: "shock", hat: "police", hatColor: "#1d2a4c", hatAccent: "#ffd23f", cloth: "uniform", accent: "#1d2a4c", print: "POLIZEI", eye: "#3f6fa8" };
CAST.poli11b = { ...CAST.poli11, skin: "#a8744a", hair: "#1c1410", mustache: "#1c1410", eye: "#4a2c18" };
CAST.doener11 = { hd: true, skin: "#e3a77c", hair: "#2a1a10", mustache: "#2a1a10", shirt: "#f4f4f4", pants: "#3b3b46", shoes: "#1d1d1d", face: "grin", hat: "chef", cloth: "apron", accent: "#3f8f8c", print: "DÖNER", eye: "#5a3b22" };
CAST.lehrer11 = { hd: true, skin: "#f2d2b0", hair: "#8a8a90", shirt: "#7a8f5a", pants: "#4a4238", shoes: "#3a2114", face: "shock", hat: "sidepart", hatColor: "#8a8a90", cloth: "cardigan", accent: "#e8dcc0", acc: ["glasses"], eye: "#5a3b22", wrinkles: true };

const A = (c: string, x: number, z: number, r = 0, o: Partial<Act11> = {}): Act11 => ({ c, p: [x, Y0, z], r, ...o });
const hoch = (v: V3): V3 => [v[0], v[1] + Y0, v[2]], lerp = (a: V3, b: V3, k: number) => a.map((v, i) => mix(v, b[i], k)) as V3;
const C = (a: V3, b: V3, l0: V3, l1: V3 = l0, fov = 46, o: { e?: (u: number) => number; shake?: number } = {}): CamF => { const e = o.e ?? glatt, fn = (u: number) => ({ p: hoch(lerp(a, b, e(u))), l: hoch(lerp(l0, l1, e(u))), fov }); return { fn, ...fn(0.5), shake: o.shake }; };
const raus = (u: number) => 1 - Math.pow(1 - u, 4);
const leute = (n: number, x0: number, x1: number, z0: number, z1: number, r: number, m: Mode): Guy[] => block(n, x0, x1, z0, z1, r, Y0, m);
const inR = (a: Act11, R: V3): Act11 => ({ ...a, p: [a.p[0] + R[0], a.p[1], a.p[2] + R[2]], ...(a.geh ? { geh: { ...a.geh, nach: [a.geh.nach[0] + R[0], a.geh.nach[1] + R[2]] as [number, number] } } : {}) });
const plus = (v: V3, R: V3): V3 => [v[0] + R[0], v[1], v[2] + R[2]];
const CR = (R: V3, a: V3, b: V3, l0: V3, l1: V3 = l0, fov = 50) => C(plus(a, R), plus(b, R), plus(l0, R), plus(l1, R), fov);

export const SHOTS_E11: Record<string, Spec11> = {
  // 0,0 s: wielki cień z ostrzem na murze, ulica ucieka w stronę widza
  gasse: { ort: "gasse", art: "push", L: 0.3, capY: 0.75, kadr: "plan", cam: C([0.25, 0.95, 7.4], [0, 1.05, 6.5], [0, 1.65, -2], [0, 1.75, -2], 55), acts: [A("oma8", -0.75, 0.6, 0, { face: "shock", pose: { armsUp: 0.9 }, geh: { nach: [-1.05, 3.3], ab: 0, r: 0 } }), A("kumpel8", 0.7, 0.2, 0, { face: "shock", pose: { armsUp: 0.8 }, geh: { nach: [1.0, 3.0], ab: 0, r: 0 } }), A("lena8", 0.05, -0.7, 0, { face: "shock", pose: { armsUp: 0.9 }, geh: { nach: [0.0, 1.9], ab: 0, r: 0 } }), A("mayor8", 1.6, -0.9, 0, { face: "shock", geh: { nach: [1.75, 1.6], ab: 0.05, r: 0 } }), A("bodyb", -1.7, -0.6, 0, { face: "shock", geh: { nach: [-1.8, 1.7], ab: 0.05, r: 0 } })],
    props: (u, t) => <Mauer11 z={-2.2} t={t} k={1.2 + 0.35 * u} hieb={glatt((u - 0.25) / 0.3)} /> },
  // „die Polizei Angst” → „So werde ich dich…”: policjanci kucają za radiowozem, pączek wypada, nad nimi otwierają się oczy (równo z pierwszym słowem mema)
  polizei: { ort: "streifenwagen", art: "seitlich", L: 0.3, capY: 0.8, cam: C([0.75, 1.6, 5.9], [0.3, 1.5, 5.4], [0.15, 0.98, 1.0], [0.12, 1.08, 1.0], 48), acts: [A("poli11", 0.12, 0.95, 0.2, { aktion: { name: "erschrecken", ab: 0.42, weg: 0.05 } }), A("poli11b", 0.68, 0.95, -0.2, { aktion: { name: "umdrehen", ab: 0.3, winkel: PI * 0.75 } })],
    props: (_, t, f) => { const T = ab(f, "polizei") - 0.3, H = (f - M.hook) / 60, y = T < 0 ? 1.02 : Math.max(0.6, 1.02 + 0.9 * T - 5 * T * T); return <><Streife11 p={[-0.5, 0, 1.75]} t={t} /><Donut11 p={[0.38 + klemm(T, 0, 1) * 0.15, y, 1.6]} r={[0, 0, -T * 7]} s={1.2} /><Mauer11 z={-3} t={t} k={1} schatten={false} />{H > -0.05 && <BoeseAugen p={[0.12, 2.0, -0.6]} s={0.95 + 0.25 * klemm(H / 0.7)} auf={H < 0.07 ? glatt((H + 0.05) / 0.12) : 0.85 + mund(f) * 0.05} blick={Math.sin(t * 5) * 0.6} />}<Tauben11 p={[1.15, 0, 3.0]} t={t} T={H - 0.25} n={5} /></>; } },
  // „…abstechen, amk!”: ostrze wyskakuje z prawej tuż przed kamerą, policjant mdleje
  klinge: { ort: "messer", art: "schnapp", L: 0.34, capY: 0.8, cam: C([0, 0.98, 4.9], [0, 0.96, 4.35], [0, 0.74, 1.2], [0, 0.74, 1.2], 44, { e: raus, shake: 0.02 }), acts: [A("ben", -0.4, 1.35, 0.15, { face: "shock", aktion: { name: "erschrecken", weg: 0.3 } }), A("poli11", 0.55, 0.7, -0.15, { aktion: { name: "wegfliegen", ab: 0.3, weg: 0.6 } })],
    props: (u, t, f) => { const T = ab(f, "klinge"); return <><Mauer11 z={-3} t={t} k={1} schatten={false} /><group position={[0.52 - 0.05 * glatt(T / 0.1), 0.665 + Math.sin(t * 47) * 0.004, 2.95]} rotation={[0.12, PI - 0.22, -0.08]}><Klinge11 s={0.66} k={klemm(T / 0.07)} glanz={klemm((T - 0.14) / 0.5, 0, 1.01)} /></group><Spot11 p={[0, 0, 1.2]} k={0.45} /></>; } },
  // „Das ist eine Biene.”: światło, malutka słodka pszczółka, po 0,45 s robi groźną minę
  biene: { ort: "laterne", art: "push", L: 0.42, capY: 0.74, cam: C([0.08, 0.78, 4.55], [0, 0.76, 4.3], [0, 0.66, 2], [0, 0.66, 2], 42), fokus: [0, 0.7, 3], acts: [A("ben", -0.5, 1.35, 0.2, { face: "shock", aktion: { name: "schleichen", weg: 0.35 } }), A("poli11b", 0.55, 1.1, -0.2, { aktion: { name: "schleichen", weg: 0.3 } })],
    props: (_, t, f) => { const T = ab(f, "biene"), z = glatt((T - 0.42) / 0.12); return <><Spot11 p={[0, 0, 2.8]} k={1} r={1.3} /><Biene p={[0, 0.7, 3]} s={0.31} t={t} zorn={z} klinge={z} blick={0} kopf={[0.1 * z, 0]} glanz={(T - 0.55) / 0.35} /></>; } },
  // „Hier ist mein Messer, Bruder!”: nóż większy od niej wyskakuje na „Messer”, przecina pączka policjanta
  messer: { ort: "tatort", art: "schnapp", L: 0.42, capY: 0.74, cam: C([0.0, 0.86, 5.1], [0.05, 0.84, 5.35], [0.05, 0.74, 2], [0.06, 0.74, 2], 43), fokus: [0, 0.72, 3], acts: [A("poli11b", 0.5, 1.5, -0.25, { aktion: { name: "erschrecken", weg: 0.4 } }), A("ben", -0.52, 1.3, 0.25, { face: "shock", aktion: { name: "erschrecken", weg: 0.4 } })],
    props: (_, t, f) => { const T = (f - M.messer) / 60 - 0.46, k = T < 0 ? 0 : 1 + 0.18 * Math.exp(-T * 9) * Math.cos(T * 34), m = mund(f); return <><Spot11 p={[0, 0, 2.8]} k={1} r={1.3} /><Biene p={[-0.2, 0.74 - 0.03 * klemm(k), 3]} r={0.25} s={0.28} t={t} mund={m} klinge={0} zeig={1} kopf={[0.03 * m, 0.25]} roll={-0.1 * klemm(k)} glanz={(T - 0.3) / 0.3} /><group position={[-0.02, 0.73, 3.16]} rotation={[0, -0.12, 0.16 + 0.03 * Math.sin(t * 20)]}><Klinge11 s={0.2 + 0.24 * klemm(k)} k={k} glanz={klemm((T - 0.12) / 0.3, 0, 1.01)} /></group><Donut11 p={[0.3, 1.08, 2.6]} s={0.8} r={[0, 0, 0.2]} schnitt={Math.max(0, T - 0.05)} /></>; } },
  // „Ich weiß nicht, wer ihr seid, amk.”: dzień, tłum rozstępuje się przed pszczołą
  weiss: { ort: "marktstrasse", art: "schwenk", cam: C([-0.45, 0.98, 4.75], [0.15, 0.95, 4.5], [0, 0.82, 2], [0.02, 0.82, 2], 44), capY: 0.74, fokus: [0, 0.86, 3.1], acts: [A("ben", -0.42, 0.7, 0.25, { face: "shock", aktion: { name: "erschrecken", weg: 0.5 } }), A("oma8", 0.6, 0.8, -0.25, { face: "shock", aktion: { name: "erschrecken", weg: 0.5 } }), A("poli11", 0.2, -0.3, 0, { aktion: { name: "wegfliegen", ab: 0.45, weg: 0.9 } })], crowd: [{ guys: leute(26, -2.7, 2.7, -5, 0.2, 0, "stare"), mode: "stare", faces: ["shock"], masse: { art: "teilen", c: [0, 0] } }],
    props: (_, t, f) => { const T = ab(f, "weiss"), m = mund(f); return <><Tauben11 p={[-0.9, 0, 1.6]} t={t} T={T - 0.4} /><Tauben11 p={[1.2, 0, 1.0]} t={t} T={T - 0.5} n={5} /><Biene p={[0, 0.86, 3.1]} s={0.34} t={t} mund={m} zeig={glatt((T - 0.45) / 0.15) * (0.85 + 0.15 * Math.sin(t * 16))} kopf={[0.04 * m - 0.05, 0.4 * Math.sin(T * 3.4)]} roll={0.1 * Math.sin(T * 5)} /></>; } },
  // „Der Dönermann gibt ihr alles umsonst.”: döner za dönerem spada na ladę wokół niej
  doener: { ort: "doenerladen", art: "push", raum: "doener", cam: CR(RAUM11.doener, [0.25, 1.45, 4.5], [0.08, 1.4, 4.05], [0.0, 0.86, 0.6], [0.0, 0.86, 0.6], 47), acts: [A("doener11", -0.4, 0.45, 0.2, { aktion: { name: "giessen", weg: 0.25 } }), A("kumpel8", 0.95, -0.5, -0.3, { face: "shock", aktion: "umdrehen" })].map((a) => inR(a, RAUM11.doener)),
    props: (_, t, f) => { const T = ab(f, "doener"); return <group position={RAUM11.doener}><Schild p={[-0.3, 2.0, -1.9]} w={1.05} h={0.4} text="HEUTE ALLES|UMSONST" bg="#c9352c" fg="#ffffff" rand="#ffd23f" rz={Math.sin(t * 6) * 0.02} /><DoenerRegen p={[0.36, 0.52, 1.1]} T={T + 0.35} /><Biene p={[0.34, 0.84, 1.16]} s={0.36} t={t} sitzt chill={1} klinge={0} zorn={1} kopf={[-0.05, -0.35 + 0.2 * Math.sin(t * 3)]} glanz={(T - 0.7) / 0.35} /><Schweiss p={[-0.4, 0.98, 0.55]} t={t} /></group>; } },
  // „Okay, Bruder?”: na „Bruder” Dönermann oddaje jej całą kasę, banknoty lecą
  okay: { ort: "kasse", art: "seitlich", raum: "doener", cam: CR(RAUM11.doener, [-0.3, 1.45, 4.4], [0.0, 1.4, 4.15], [0.0, 0.84, 0.6], [0.0, 0.84, 0.6], 45), capY: 0.7, acts: [A("doener11", -0.4, 0.45, 0.35, { face: "shock", aktion: { name: "giessen", weg: 0.1 } }), A("kumpel8", 0.95, -0.5, -0.3, { face: "shock", aktion: "erschrecken" })].map((a) => inR(a, RAUM11.doener)),
    props: (_, t, f) => { const T = (f - M.okay) / 60, S0 = glatt((T - 0.3) / 0.2), m = mund(f); return <group position={RAUM11.doener}><Kasse11 p={[mix(-0.6, -0.12, S0), 0.52, 1.2]} r={0.25} s={0.62} auf={glatt((T - 0.42) / 0.12)} /><Scheine11 a={[-0.1, 0.66, 1.35]} b={[0.4, 0.54, 1.38]} T={T - 0.42} /><DoenerRegen p={[0.42, 0.52, 0.92]} T={9} n={10} /><Biene p={[0.36, 0.86, 1.2]} r={-0.35} s={0.34} t={t} klinge={1} mund={m} zeig={glatt(T / 0.15)} kopf={[0.05 * m - 0.12 * glatt((T - 0.38) / 0.1), -0.2]} glanz={(T - 0.6) / 0.3} /><Schweiss p={[-0.42, 0.98, 0.5]} t={t} /></group>; } },
  // „Mein Lehrer macht ihre Hausaufgaben.”: zeszyty lecą na stos, pszczoła leży na książkach
  lehrer: { ort: "klassenzimmer", art: "schwenk", raum: "klasse", cam: CR(RAUM11.klasse, [-0.4, 1.4, 4.4], [0.05, 1.35, 4.1], [0, 0.88, 0.7], [0.0, 0.88, 0.7], 47), acts: [A("lehrer11", -0.34, 0.45, 0.1, { aktion: { name: "giessen", weg: 0.12 } }), A("ben", 0.12, -0.75, 0.2, { face: "shock", aktion: { name: "umdrehen", winkel: 0.6 } })].map((a) => inR(a, RAUM11.klasse)),
    props: (_, t, f) => { const T = ab(f, "lehrer"), w = Math.sin(t * 34); return <group position={RAUM11.klasse}><Hefte11 von={[-0.34, 0.61, 1.1]} nach={[-0.68, 0.605, 1.2]} T={T + 0.3} /><group position={[-0.2 + w * 0.04, 0.68, 1.0]} rotation={[0.5, 0, -0.5 + w * 0.12]}><mesh castShadow><cylinderGeometry args={[0.018, 0.018, 0.26, 8]} /><meshStandardMaterial color="#ffc21a" /></mesh><Ball p={[0, -0.14, 0]} s={[0.014, 0.024, 0.014]} c="#26283a" /></group>
      {[0, 1, 2, 3].map((i) => <mesh key={i} position={[0.36, 0.63 + i * 0.075, 1.08]} rotation={[0, i * 0.22 - 0.3, 0]} castShadow receiveShadow><boxGeometry args={[0.52, 0.07, 0.36]} /><meshStandardMaterial color={["#3f6fb0", "#e8a02a", "#4f9a45", "#8b5cf6"][i]} roughness={0.7} /></mesh>)}
      <Biene p={[0.36, 1.09, 1.08]} s={0.34} t={t} sitzt chill={1} klinge={0} zorn={1} kopf={[-0.05, -0.45]} blick={-1} /><Schweiss p={[-0.34, 0.98, 0.55]} t={t} /><Staub10 p={[-0.3, 0.6, 1.0]} T={0} /></group>; } },
};
