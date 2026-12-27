// E12: jedno źródło taktu. Okna tańca = okrzyki mema z timeline.json, uderzenie = klatka / 60 / BEAT12 („egal” leży na uderzeniu).
import { BEAT12 } from "./Tanz12";
import { aktor9, Akteur9 } from "./Leben9";
import type { R6Pose } from "./R6";
import TL from "../../../public/stadt/e12/timeline.json";
type Ruf = { s: number; e: number; egal: number };
export const RUFE = TL.shouts as unknown as Ruf[];
const klemm = (x: number) => Math.max(0, Math.min(1, x)), glatt = (x: number) => { const q = klemm(x); return q * q * (3 - 2 * q); };
const HOP = 0.36, HOCH = 0.24;
/** k = waga tańca 0..1, beat = numer uderzenia, hop = wysokość podskoku na „egal”, lande = 0..1 od lądowania (kurz) */
export const tanzFenster = (f: number) => { const beat = (f / 60 - (TL as any).phase) / BEAT12; let k = 0, hop = 0, lande = 0; for (const r of RUFE) { if (f < r.s - 8 || f > r.e + 20) continue; k = Math.max(k, glatt((f - (r.s - 6)) / 8) * (1 - glatt((f - r.e - 6) / 12))); const p = (f - r.egal) / 60 / HOP; if (p > 0 && p < 1) hop = HOCH * 4 * p * (1 - p); if (p >= 1) lande = klemm((p - 1) * HOP / 0.4); } return { k, beat, hop, lande }; };
const MEM = (TL.lines as any[]).filter((l) => l.art === "okrzyk").flatMap((l) => l.words as { t: string; s: number; e: number }[]);
/** usta tylko na próbkę mema (B-69), sylaba po sylabie */
export const mundMem = (f: number) => { const w = MEM.find((x) => f >= x.s && f < x.e); if (!w) return 0; const n = Math.max(1, (w.t.match(/[aeiouyäöü]+/gi) ?? []).length), k = ((f - w.s) / Math.max(1, w.e - w.s)) * n; return 1.2 + 3.4 * Math.sin(Math.PI * (k % 1)); };
/** poza aktora w klatce f razem z tańcem i podskokiem na „egal” (tego samego używa strażnik ruchu) */
export const pose12 = (a: Akteur9 & { tanz?: false; stil?: number }, k: number, f: number, sh: { s: number; e: number }) => { const sek = (sh.e - sh.s) / 60, u = Math.min(1, (f - sh.s) / (sh.e - sh.s)), t = f / 60, q = aktor9(a, u, sek, t, k), z = tanzFenster(f), w = a.tanz === false ? 0 : z.k, pose: R6Pose = w > 0 ? { ...q.pose, tanz: w, stil: a.stil ?? k * 3, beat: z.beat } : q.pose; return { q, z, w, pose }; };
