// E12+: osoby z komentarzy mieszkają w mieście (B-67). Spis: public/stadt/einwohner.json (tylko imię/ksywka + numer, zero treści komentarzy).
// Wygląd losowany z numeru, zawsze ten sam w każdym odcinku. Imię wisi nad głową jak w grze (Tag12 rysuje renderer).
import { CAST, R6Look } from "./R6";
import { rnd, V3 } from "./Hase9";
import SPIS from "../../../public/stadt/einwohner.json";
export type Einwohner = { nr: number; name: string; beruf: string; stufe: number };
export const EINWOHNER = SPIS as Einwohner[], ZAHL = EINWOHNER.reduce((m, e) => Math.max(m, e.nr), 0) && EINWOHNER.length;
const HAUT = ["#f6cfa8", "#e3a77c", "#c98a5a", "#a8744a", "#f2d2b0", "#8a5a3a", "#f0c39c"], HAAR = ["#6b3d1a", "#24170f", "#c0622e", "#d9a441", "#1c1410", "#8a4a22", "#ff5f9a", "#2f7bff"], STOFF = ["#ff4d3d", "#2f8bff", "#ffc021", "#3fae4a", "#a05cf6", "#ff7a2d", "#ff5f9a", "#17a5a0", "#f4f4f4"], HOSE = ["#2c4f8f", "#2d3150", "#3b3b46", "#5a3f7a", "#1f6a58"], AUGE = ["#3f8fe0", "#5a3b22", "#3f7a4a", "#4a2c18"];
const FRISUR = ["spiky", "sidepart", "ponytail", "hair", "curly", "cap", "beanie", "bun", "fade"] as const, KLEID = ["hoodie", "tee", "cardigan", "hoodie", "stripes"] as const;
const w = <T,>(a: readonly T[], nr: number, k: number) => a[Math.floor(rnd(nr, k) * a.length)];
export const einwohnerLook = (nr: number): string => { const id = "ew" + nr; if (CAST[id]) return id; const e = EINWOHNER.find((x) => x.nr === nr); if (!e) throw new Error("brak mieszkańca " + nr); const hat = w(FRISUR, nr, 901), haar = w(HAAR, nr, 902), stoff = w(STOFF, nr, 903), kappe = hat === "cap" || hat === "beanie";
  const L: R6Look = { hd: true, skin: w(HAUT, nr, 904), hat, hatColor: kappe ? w(STOFF, nr, 905) : haar, hatAccent: "#ffffff", ...(kappe ? { hair: haar } : {}), shirt: stoff, accent: stoff === "#f4f4f4" ? "#ff4d3d" : "#ffffff", pants: w(HOSE, nr, 906), shoes: rnd(nr, 907) > 0.5 ? "#ffffff" : "#26283a", sole: stoff, face: "smile", cloth: w(KLEID, nr, 908), eye: w(AUGE, nr, 909), freckles: rnd(nr, 910) > 0.7, acc: rnd(nr, 911) > 0.72 ? ["glasses"] : rnd(nr, 911) < 0.2 ? ["chain"] : [], ...(e.beruf === "mathe" ? { print: "67" } : e.beruf === "chor" ? { print: "CHOR" } : {}) };
  if (e.beruf === "polizei") Object.assign(L, { cloth: "uniform", hat: "police", hatColor: "#1d2a4c", hatAccent: "#ffd23f", shirt: "#2b6fe0", accent: "#1d2a4c", print: "POLIZEI", hair: haar }); CAST[id] = L; return id; };
export const nameVon = (nr: number) => EINWOHNER.find((x) => x.nr === nr)!.name;
export type EwPos = { p: V3 };
