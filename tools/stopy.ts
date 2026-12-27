// STRAŻNIK STÓP (B-53) I AKCJI (B-54) — każda klatka każdego ujęcia, ta sama matematyka co renderer (Leben9.aktor9 / menge9 albo wzór v1).
// B-53: najniższy punkt postaci leży na podłożu (±0,06); wolno tylko lecieć ≤ 0,65 s z kontaktem przed i po, w tym samym ujęciu; bez jazdy na stojąco.
// B-54: u = 0,1 / 0,5 / 0,9 przy ZAMROŻONYM zegarze (pętle sin(t) się nie liczą): co najmniej jedna postać musi wyraźnie zmienić miejsce lub pozę.
// Użycie: bash tools/stopy.sh e09 [--test]   [SDBG=regex ujęć -> pomiary; STL=inny timeline.json]. Exit 1 = BLOKADA (nie renderować).
// NIE sprawdza: rekwizytów i postaci rysowanych w props() (tylko ostrzega), podskoku trybów Crowd (cheer/dance/run, ≤ 0,16 m, kontakt co ≤ 0,4 s), kolizji.
import fs from "fs";
import * as THREE from "three";
import { rig } from "../src/videos/stadt/R6";
import { Crowd } from "../src/videos/stadt/Crowd";
import { R6 } from "../src/videos/stadt/R6";
import { surf, nasenY, BODEN } from "../src/videos/stadt/Hase9";
import * as L9 from "../src/videos/stadt/Leben9";
const TOL = 0.06, FLUG = 0.65, KROK = 0.1, KAT = 0.35, FPS = 60;
type Modus = { akt: "v1" | "neu"; tlum: "v1" | "neu"; kopf: boolean };
type P = { n: string; tlum: boolean; x: number; y: number; z: number; boden: number; geht: boolean; frei: boolean; kat: number[]; auf: number; s: number };
const top = (x: number, z: number, y: number) => (y > 320 ? 340 : y > 250 ? 300 : Math.max(surf(x, z), nasenY(x, z), L9.backenY(x, z)));
const acts = (S: any, u: number) => (typeof S.acts === "function" ? S.acts(u) : S.acts) ?? [];
const crowd = (S: any, u: number) => (typeof S.crowd === "function" ? S.crowd(u) : S.crowd) ?? [];
/** wszystkie postacie ujęcia w chwili u; y = najniższy punkt ciała */
const stan = (S: any, u: number, sek: number, t: number, M: Modus): P[] => {
  const o: P[] = [];
  acts(S, u).forEach((a: any, k: number) => {
    if (M.akt === "neu") { const q = L9.aktor9(a, u, sek, t, k), g = rig(q.pose, q.uhr), y = q.p[1] + L9.tiefpunkt(q.pose, q.uhr, q.roll) * q.scale[1];
      o.push({ n: a.c ?? "?" + k, tlum: false, x: q.p[0], y, z: q.p[2], boden: a.boden === undefined ? top(q.p[0], q.p[2], y) : typeof a.boden === "number" ? a.boden : a.boden(q.p[0], q.p[2]), geht: Math.abs(g.swing) > 1e-4 || (q.pose.walk ?? 0) > 0.05, frei: q.rutscht || Math.abs(g.bodyPitch) > 1, kat: [g.rArmX, g.rArmZ, g.lArmX, g.lArmZ, g.swing, g.bodyPitch, g.sit, q.rotY, q.roll, ...(M.kopf ? q.kopf : []), (q.scale[1] / (a.s ?? 1)) * 2], auf: 0, s: a.s ?? 1 }); }
    else { const uhr = t + (a.dt ?? k * 0.31), g = rig(a.pose ?? {}, uhr), mv = a.mv ?? [0, 0], x = a.p[0] + mv[0] * u, z = a.p[2] + mv[1] * u, y = a.p[1] + (a.luft ?? 0) * 4 * u * (1 - u) + L9.tiefpunkt(a.pose ?? {}, uhr) * (a.s ?? 1);
      o.push({ n: a.c ?? "?" + k, tlum: false, x, y, z, boden: top(x, z, y), geht: (a.pose?.walk ?? 0) > 0.05, frei: Math.abs(g.bodyPitch) > 1, kat: [g.rArmX, g.rArmZ, g.lArmX, g.lArmZ, g.swing, g.bodyPitch, g.sit, a.r, 0], auf: 0, s: a.s ?? 1 }); } });
  crowd(S, u).forEach((c: any, ci: number) => { const fl = S.fliegt ? 4 * u * (1 - u) : 0;
    const G: any[] = M.tlum === "neu" ? L9.menge9(c, u, sek, t) : c.luft ? c.guys.map((g: any, i: number) => ({ ...g, p: [g.p[0], g.p[1] + c.luft * fl * (0.6 + ((i * 29) % 13) / 14), g.p[2]] })) : c.guys;
    G.forEach((g, i) => { const s = g.s ?? 1, y = g.p[1] + L9.tiefpunkt({ lean: g.kipp ?? 0 }, 0) * s, m = g.m ?? c.mode ?? "stand"; o.push({ n: `tłum${ci}#${i}`, tlum: true, x: g.p[0], y, z: g.p[2], boden: top(g.p[0], g.p[2], y) + (g.auf ?? 0), geht: m === "run", frei: !!g.rutscht || Math.abs(g.kipp ?? 0) > 1, kat: [g.r, g.kipp ?? 0, g.kopf ?? 0, g.zeit !== undefined && g.zeit !== t ? 1 : 0], auf: g.auf ?? 0, s }); }); });
  return o; };
import { personen, kopfPunkt, grossBewegung } from "./personen";
/** osoby z props(): ruch głowy > KROK albo kąt pozy > KAT (te same progi co aktorzy); null = nie ma ich */
const bewegt = (S: any, sh: { s: number; e: number }): boolean | null => { const R = [0.1, 0.5, 0.9].map((u) => personen(S, u, Math.round(sh.s + u * (sh.e - sh.s)))); if (!R[1].length) return null; const w = (P: any) => ["armsUp", "wave", "phone", "point", "lean"].map((k) => Number(P.pose[k] ?? 0) * 2).concat(P.pose.kopf ?? [0, 0]); return R[1].some((B, k) => [R[0][k], R[2][k]].some((A) => A && (kopfPunkt(A).distanceTo(kopfPunkt(B)) > KROK || w(A).some((x, i) => Math.abs(x - w(B)[i]) > KAT)))); };
const propsPostacie = (e: any): number => (Array.isArray(e) ? e.reduce((s, x) => s + propsPostacie(x), 0) : e?.props ? (e.type === Crowd || e.type === R6 ? 1 : 0) + propsPostacie(e.props.children) : 0);
export const pruefe = (SH: Record<string, any>, shots: { id: string; s: number; e: number }[], M: Modus, dbg: RegExp | null = null) => {
  const fails: { id: string; code: string; m: string }[] = [], warns: string[] = [];
  for (const sh of shots) { const S = SH[sh.id], n = sh.e - sh.s, sek = n / FPS; if (!S && Number(process.env.STADT_BIS || 0) && sh.s >= Number(process.env.STADT_BIS)) continue; if (!S) { fails.push({ id: sh.id, code: "B-53", m: "brak specyfikacji ujęcia" }); continue; }
    const B = (code: string, m: string) => fails.push({ id: sh.id, code, m }), kl = [...Array(n)].map((_, i) => stan(S, i / n, sek, (sh.s + i) / FPS, M)), ile = kl[0].length;
    const bled = new Map<string, { n: number; max: number; kto: string }>(), zg = (typ: string, w: number, kto: string) => { const q = bled.get(typ) ?? { n: 0, max: 0, kto }; q.n++; if (Math.abs(w) >= Math.abs(q.max)) { q.max = w; q.kto = kto; } bled.set(typ, q); };
    for (let k = 0; k < ile; k++) { const tor = kl.map((q) => q[k]), kto = tor[0].n, dev = tor.map((q) => q.y - q.boden);
      if (tor.some((q) => ![q.x, q.y, q.z, ...q.kat].every(Number.isFinite))) { zg("NaN", 0, kto); continue; }
      if (tor.some((q) => q.boden < -60)) { zg("poza zającem, brak podłoża pod stopami", 0, kto); continue; }
      const dol = Math.min(...dev); if (dol < -TOL) zg("zapada się w podłoże (m)", dol, kto);
      for (let i = 0; i < n; ) { if (dev[i] <= TOL) { i++; continue; } let j = i, h = 0; while (j < n && dev[j] > TOL) h = Math.max(h, dev[j++]); const d = (j - i) / FPS;
        if (i === 0 && j === n) zg("lewituje całe ujęcie (m)", h, kto); else if (i === 0) zg("zaczyna ujęcie w powietrzu (m)", dev[0], kto); else if (j === n) zg("kończy ujęcie w powietrzu (m)", dev[n - 1], kto);
        if (d > FLUG) zg(`wisi dłużej niż ${FLUG} s (s)`, d, kto); if (d > FLUG || i === 0 || j === n) zg("wysokość wiszenia (m)", h, kto); i = j; }
      let jazda = 0; for (let i = 1; i < n; i++) if (!tor[i].geht && !tor[i - 1].geht && !tor[i].frei && !tor[i - 1].frei && dev[i] <= TOL && dev[i - 1] <= TOL && tor[i].auf === tor[i - 1].auf) { const v = Math.hypot(tor[i].x - tor[i - 1].x, tor[i].z - tor[i - 1].z); if (v * FPS > 0.15) jazda += v; } if (jazda > 0.12) zg("jedzie na stojąco bez kroków (m)", jazda, kto);
      if (dbg?.test(sh.id) && !tor[0].tlum) console.log("dbg", sh.id, kto, "odchyłka od", dol.toFixed(3), "do", Math.max(...dev).toFixed(3), "klatek w powietrzu", dev.filter((x) => x > TOL).length, "/", n); }
    if (M.tlum === "neu") for (const q of kl) for (const a of q) if (a.auf > TOL && !q.some((b) => b !== a && Math.abs(b.y + 0.8 - a.y) < 0.3 && Math.hypot(b.x - a.x, b.z - a.z) < 0.8)) zg("stoi na nikim (piramida)", a.auf, a.n);
    for (const [typ, q] of bled) B("B-53", `${typ}: ${q.n > 1 ? q.n + "×, " : ""}najgorzej ${q.kto}${q.max ? " " + q.max.toFixed(2) : ""}`);
    // B-54: zamrożony zegar w środku ujęcia
    const t0 = (sh.s + n / 2) / FPS, pr = [0.1, 0.5, 0.9].map((u) => stan(S, u, sek, t0, M)), ruch = (k: number) => { let d = 0, w = 0; for (const [a, b] of [[0, 1], [1, 2], [0, 2]]) { const A = pr[a][k], C = pr[b][k]; d = Math.max(d, Math.hypot(A.x - C.x, A.y - C.y, A.z - C.z)); A.kat.forEach((x, i) => { w = Math.max(w, Math.abs(x - C.kat[i])); }); } return { d, w, ok: d > KROK || w > KAT }; };
    const tanzt = Number(ep.replace(/\D/g, "")) >= 12 && ((typeof TL === "undefined" || !TL ? [] : TL.shouts) ?? []).some((q: any) => Math.min(q.e, sh.e) - Math.max(q.s, sh.s) > 0.3 * (sh.e - sh.s)) && (S.acts ?? []).some((a: any) => a.tanz !== false); // E12+: taniec na mem mierzy tools/tanz.ts (B-71)
    const gross = S.buehne && S.riese !== undefined || S.buehne === "feld" ? grossBewegung(S, sh) : 0; if (gross > 0.15 && !(S.acts ?? []).length) warns.push(`B-54 ${sh.id}: gra olbrzym lub rekwizyt (${gross.toFixed(2)})`); else if (tanzt) { /* B-71 */ } else if (ile) { const r = [...Array(ile)].map((_, k) => ruch(k)); if (!r.some((x) => x.ok)) B("B-54", `puste ujęcie: żadna z ${ile} postaci nic nie robi (najwięcej ${Math.max(...r.map((x) => x.d)).toFixed(2)} m, ${Math.max(...r.map((x) => x.w)).toFixed(2)} rad)`); else r.forEach((x, k) => { if (!x.ok && !pr[0][k].tlum) warns.push(`B-54 ${sh.id}: ${pr[0][k].n} stoi jak słup (inni się ruszają)`); }); }
    else if (bewegt(S, sh) !== null) { if (!bewegt(S, sh)) B("B-54", "puste ujęcie: osoby z props() nic nie robią"); }
    else { const h = (u: number) => { const H = (typeof S.hase === "function" ? S.hase(u) : S.hase) ?? {}; return [(S.hop?.(u) ?? 0) / 5, ...["y", "dz"].map((q) => (H[q] ?? 0) / 5), ...["blick", "wach", "knick", "ohr", "streck", "zorn", "pitch", "roll", "maul", "pfote", "squash"].map((q) => Number(H[q] ?? 0)), ...(H.kopf ?? [0, 0, 0]).map((x: number) => x * 3)]; }, H = [0.1, 0.5, 0.9].map(h), w = Math.max(...H[0].map((_, i) => Math.max(...H.map((q) => q[i])) - Math.min(...H.map((q) => q[i])))); if (!(w > 0.15)) B("B-54", "puste ujęcie: brak postaci, a zając nie zmienia pozy"); else warns.push(`B-54 ${sh.id}: gra tylko zając, bez postaci`); }
    try { const q = propsPostacie(S.props?.(0.5, t0, sh.s)); if (q) warns.push(`B-53 ${sh.id}: ${q}× R6/Crowd w props() — tych stóp ten test NIE widzi`); } catch { warns.push(`B-53 ${sh.id}: props() nie dało się przejrzeć`); }
  }
  return { fails, warns }; };

// ───────── test samych funkcji ─────────
const samotest = () => { const zle: string[] = []; let n = 0; const T = (ok: boolean, m: string) => { n++; if (!ok && !zle.includes(m)) zle.push(m); }, fin = (o: any): boolean => (typeof o === "number" ? Number.isFinite(o) : Array.isArray(o) ? o.every(fin) : o && typeof o === "object" ? Object.values(o).every(fin) : true);
  let fMin = 9, fMax = 0; for (const sek of [0.5, 0.75, 1, 1.5, 2.5, 4]) for (const h of [0.15, 0.45, 0.9, 1.9]) for (const k of [1, 2, 4]) for (const phase of [0, 0.3]) { const N = Math.round(sek * 600), q = [...Array(N + 1)].map((_, i) => L9.sprung(i / N, { h, n: k, phase, sek })), eng = Math.max(1, 0.75 / (sek * (1 - phase))) ** 2, id = `sprung(sek ${sek}, h ${h}, n ${k}, phase ${phase})`;
    T(fin(q), id + ": NaN"); T(q[0].y === 0 && q[N].y === 0, id + ": brak kontaktu na początku/końcu"); T(q.every((x) => x.y >= 0 && (!x.kontakt || x.y === 0)), id + ": y ≠ 0 w kontakcie"); T(q.some((x) => x.y > 0.02), id + ": nie leci"); if (sek * (1 - phase) >= 0.7) { fMin = Math.min(fMin, q[0].flug); fMax = Math.max(fMax, q[0].flug); }
    for (let i = 2; i < N - 1; i++) { if ([-2, -1, 0, 1].every((d) => q[i + d].y > 0)) { const a = q[i + 1].y - 2 * q[i].y + q[i - 1].y, b = q[i].y - 2 * q[i - 1].y + q[i - 2].y; T(Math.abs(a - b) < 1e-9 && a < 0, id + ": lot nie jest parabolą"); } T(Math.abs(L9.skala(q[i])[1] - L9.skala(q[i - 1])[1]) < 0.02 * eng, id + ": skok skali"); T(Math.abs(q[i].arms - q[i - 1].arms) < 0.05 * eng, id + ": skok rąk"); } }
  T(fMin >= 0.35 - 1e-9 && fMax <= 0.6 + 1e-9, `czas lotu poza 0,35–0,6 s (${fMin.toFixed(2)}–${fMax.toFixed(2)})`);
  // chód: poślizg nogi podporowej (tej, która w danej klatce rusza się po ziemi najmniej)
  let slizg = 0; for (const D of [0.5, 1.3, 3, 6]) for (const v of [0.8, 1.6, 2.6]) for (const uhr0 of [0, 7.3]) { let s = 0, alt: number[] | null = null; const a: [number, number, number] = [0, surf(0, 0), 0], b: [number, number, number] = [0, surf(0, D), D]; for (let i = 0; i <= (D / v + 0.4) * 240; i++) { const t = i / 240, uhr = uhr0 + t, q = L9.laufen(t, a, b, v, { uhr }), sw = rig(q.pose, uhr).swing, f = [-1, 1].map((sd) => q.p[2] - 0.4 * Math.sin(sd * sw)); T(fin(q.p), "laufen: NaN"); T(Math.abs(q.p[1] + L9.tiefpunkt(q.pose, uhr) - surf(q.p[0], q.p[2])) < 1e-6, "laufen: stopa nie dotyka futra"); if (alt) s += Math.min(...f.map((x, j) => Math.abs(x - alt![j]))); alt = f; } slizg = Math.max(slizg, s / D); const e = L9.laufen(99, a, b, v); T(Math.abs(e.p[2] - D) < 1e-6 && e.fertig, "laufen: nie dochodzi do celu"); }
  T(slizg < 0.25, `laufen: poślizg ${(slizg * 100).toFixed(0)} % drogi`);
  // akcje postaci: przez ten sam strażnik, ciągłość na klatkę 60 fps
  const M: Modus = { akt: "neu", tlum: "neu", kopf: true }, AK: L9.Aktion9[] = ["rufen", "wegfliegen", "ziehen", "schleichen", "rutschen", "lachen", "umdrehen", "hand", "fangen", "putzen", "giessen", "erschrecken", "jubeln", "festhalten"], p0: [number, number, number] = [1, surf(1, 2), 2], nos: [number, number, number] = [0, nasenY(0, 80.87), 80.87];
  const strazn = (id: string, S: any, sek: number, moc = 0.5) => { const e = Math.round(sek * 60), r = pruefe({ x: S }, [{ id: "x", s: 600, e: 600 + e }], M); r.fails.forEach((f) => T(false, `${id} (${sek} s): ${f.code} ${f.m}`)); n++; let alt: P[] | null = null, w = 0, d = 0; for (let i = 0; i <= e; i++) { const q = stan(S, i / e, sek, 10 + i / 60, M); alt?.forEach((a, k) => { d = Math.max(d, Math.hypot(a.x - q[k].x, a.y - q[k].y, a.z - q[k].z)); a.kat.forEach((x, j) => { const D = Math.abs(x - q[k].kat[j]); if (!(a.tlum && j === 3)) w = Math.max(w, j === 7 || (a.tlum && j === 0) ? Math.abs(Math.atan2(Math.sin(D), Math.cos(D))) : D); }); }); alt = q; } T(w < moc, `${id} (${sek} s): szarpnięcie ${w.toFixed(2)} rad/klatkę`); T(d < 0.3, `${id} (${sek} s): przeskok ${d.toFixed(2)} m/klatkę`); };
  for (const a of AK) for (const sek of [1, 1.6, 2.6]) for (const k of [0, 1, 2, 3]) strazn(`aktion ${a} k${k}`, { acts: [...Array(k + 1)].map((_, i) => ({ c: a, p: a === "rutschen" ? nos : p0, r: a === "rutschen" ? 0 : 0.4 + i, aktion: a })) }, sek);
  strazn("aktion ab/bis", { acts: [{ c: "a", p: p0, r: 0, pose: { wave: 1 }, aktion: { name: "jubeln", ab: 0.3, bis: 0.95 } }] }, 2.4); strazn("geh", { acts: [{ c: "a", p: p0, r: 0, geh: { nach: [3.5, 4], ab: 0.1, r: 0 } }] }, 2.2); strazn("rutsch", { acts: [{ c: "a", p: p0, r: 0, rutsch: { weg: 2 } }] }, 2); strazn("sprung", { acts: [{ c: "a", p: p0, r: 0, sprung: { h: 0.6, n: 2 } }] }, 2); strazn("patrickKlein", { acts: [{ c: "a", p: p0, r: 0, rufe: [0.2, 1] }] }, 2.6);
  const guys = [...Array(24)].map((_, i) => { const x = ((i % 6) - 2.5) * 1.3 + 0.2, z = Math.floor(i / 6) * 1.2 - 2; return { p: [x, surf(x, z), z] as [number, number, number], r: i * 0.7 }; });
  for (const art of ["welle", "teilen", "pyramide", "einsturz", "umfallen", "frieren", "rutschen"] as L9.Masse9[]) for (const sek of [1.2, 2.2, 3.4]) strazn("masse " + art, { crowd: [{ guys, masse: art }] }, sek, 0.7); strazn("menge9 luft", { crowd: [{ guys, luft: 1 }] }, 1.4);
  let rueck = 0; for (let i = 0; i < 60; i++) { let d = 0; const x = ((i % 10) - 4.5) * 2, z = Math.floor(i / 10) * 5 - 12, p: [number, number, number] = [x, surf(x, z), z]; for (let j = 0; j <= 120; j++) { const q = L9.rutsch(j / 120, i, { p, weg: 3 }); T(fin(q.p) && Math.abs(q.p[1] - surf(q.p[0], q.p[2])) < 1e-9, "rutsch: odrywa się od futra"); T(q.d >= d - 1e-9, "rutsch: jedzie pod górę"); d = q.d; } if (d > 0.3) rueck++; } T(rueck > 40, `rutsch: zjeżdża tylko ${rueck}/60`);
  // gigant: ciągłość, brak NaN, łapy nie wchodzą w ziemię
  const HA: L9.HaseAktion9[] = ["kauen", "gaehnen", "niesen", "ohrSchlag", "bremsen", "kopfDrehen", "pfoteGeben", "freudensprung", "pfoteAbgrund"], N = 90, lapy = (q: any) => { const g = L9.haseGruppe(q), m = new THREE.Matrix4().compose(new THREE.Vector3(...g.position), new THREE.Quaternion().setFromEuler(new THREE.Euler(...g.rotation)), new THREE.Vector3(...g.scale)); return [[20, 50], [-20, 50], [20, 15], [-20, 15], [20, -28], [-20, -28]].map(([x, z]) => new THREE.Vector3(x, BODEN, z).applyMatrix4(m).y - BODEN); };
  for (const h of ["haseSprung", ...HA]) { let alt: any = null, amp = 0; const f = (u: number): any => (h === "haseSprung" ? { ...L9.haseSprung(u) } : L9.haseAktion(h as L9.HaseAktion9, u, u * 1.5)), st = f(0); for (let i = 0; i <= N; i++) { const q = f(i / N); T(fin(q), h + ": NaN"); const y = lapy(q); T(Math.min(...y) > -0.6, `${h}: łapa pod ziemią ${Math.min(...y).toFixed(1)}`); T(q.y > 0 || Math.min(...y) < 0.6, `${h}: wszystkie łapy w powietrzu bez skoku (${Math.min(...y).toFixed(1)})`);
      const v = (z: any) => ["pitch", "roll", "streck", "ohr", "blick", "wach", "maul", "pfote", "squash"].map((k) => z[k] ?? 0).concat(z.kopf ?? []); if (alt) v(q).forEach((x, j) => T(Math.abs(x - v(alt)[j]) < 0.4, `${h}: szarpnięcie`)); v(q).forEach((x, j) => { amp = Math.max(amp, Math.abs(x - v(st)[j])); }); alt = q; } T(amp > 0.3, h + ": prawie się nie rusza"); }
  { const a = L9.haseSprung(0), b = L9.haseSprung(1); T(a.y === 0 && b.y === 0 && b.pitch === 0 && b.squash === 0 && b.ohr === 0, "haseSprung: nie wraca do spoczynku"); }
  // kontrole ujemne: strażnik MUSI złapać błędy v1
  const V1: Modus = { akt: "v1", tlum: "v1", kopf: false }, zlap = (S: any, code: string, wzor: RegExp, m: string, X = V1) => T(pruefe({ x: S }, [{ id: "x", s: 0, e: 60 }], X).fails.some((f) => f.code === code && wzor.test(f.m)), "strażnik nie łapie: " + m);
  zlap({ acts: [{ c: "a", p: p0, r: 0, luft: 0.9 }] }, "B-53", /wisi/, "łuk przez całe ujęcie"); zlap({ acts: [{ c: "a", p: [1, p0[1] + 0.2, 2], r: 0 }] }, "B-53", /lewituje/, "stałe wiszenie 0,2 m"); zlap({ acts: [{ c: "a", p: p0, r: 0, mv: [1, 0] }] }, "B-53", /stojąco/, "jazda bez kroków"); zlap({ acts: [{ c: "a", p: p0, r: 0, pose: { wave: 1, shake: 1 } }] }, "B-54", /puste/, "samo machanie i drżenie"); zlap({ acts: [{ c: "a", p: p0, r: 0 }] }, "B-54", /puste/, "samo leben()", M); zlap({ hase: { kau: 1 } }, "B-54", /puste/, "zając tylko żuje");
  console.log(`SAMOTEST: ${n} sprawdzeń, błędów ${zle.length}; lot ${fMin.toFixed(2)}–${fMax.toFixed(2)} s; poślizg chodu maks. ${(slizg * 100).toFixed(0)} % drogi`); zle.slice(0, 40).forEach((m) => console.log("  ", m)); return zle.length === 0; };

// ───────── uruchomienie ─────────
const ep = process.argv[2] ?? "e09"; let ok = true;
if (process.argv.includes("--test")) ok = samotest();
const src = fs.readFileSync(`src/videos/stadt/Stadt${ep.toUpperCase()}.tsx`, "utf8"), r6 = fs.readFileSync("src/videos/stadt/R6.tsx", "utf8");
const akt = /\b(aktor9|pose12|pose13)\(/.test(src) ? "neu" : /a\.luft \?\? 0\) \* 4 \* u \* \(1 - u\)/.test(src) ? "v1" : null, tlum = /\bmenge9\(/.test(src) ? "neu" : /c\.luft! \* fl/.test(src) ? "v1" : null;
if (!akt || !tlum) { console.log(`STOPY ${ep}: BLOKADA — nie rozpoznaję wzoru pozycji ${!akt ? "aktorów (aktor9)" : "tłumu (menge9)"} w rendererze; test mierzyłby co innego niż film`); process.exit(1); }
const TL = JSON.parse(fs.readFileSync(process.env.STL ?? `public/stadt/${ep}/timeline.json`, "utf8")), M: Modus = { akt, tlum, kopf: /kopf\?:/.test(r6) }, { fails, warns } = pruefe((globalThis as any).__SHOTS, TL.shots, M, process.env.SDBG ? new RegExp(process.env.SDBG) : null);
console.log(`renderer: aktorzy ${akt}, tłum ${tlum}, obrót głowy ${M.kopf ? "tak" : "nie (R6Pose.kopf)"}`);
if (!M.kopf && akt === "neu") warns.push("R6Pose nie ma „kopf” — obroty głowy z Leben9 nie będą widoczne");
if (tlum === "neu") { const c = fs.readFileSync("src/videos/stadt/Crowd.tsx", "utf8"); for (const k of ["kipp", "kopf", "zeit"]) if (!c.includes(k)) fails.push({ id: "Crowd.tsx", code: "B-53", m: `Crowd nie czyta pola „${k}” z menge9 — padanie/zamarcie/fala głów nie zadziała` }); }
for (const w of [...new Set(warns)]) console.log("uwaga:", w);
for (const f of fails) console.log(`   ${f.code} ${f.id}: ${f.m}`);
const ile = (c: string) => new Set(fails.filter((f) => f.code === c).map((f) => f.id)).size;
console.log(fails.length ? `STOPY ${ep}: BLOKADA (B-53: ${ile("B-53")} ujęć, B-54: ${ile("B-54")} ujęć)` : `STOPY ${ep}: OK`);
process.exit(fails.length || !ok ? 1 : 0);
