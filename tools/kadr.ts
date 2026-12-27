// STRAŻNIK KADRU (B-18/B-19/B-21) — rzut głów aktorów przez kamerę KAŻDEGO ujęcia (u=0.1/0.5/0.9),
// tą samą matematyką co renderer (src/videos/stadt/kadrAuto.ts). Exit 1 = BLOKADA (nie renderować).
// Użycie: bash tools/kadr.sh e06   [KDBG=regex ujęć -> wypisuje pomiary]
import * as THREE from "three";
import fs from "fs";
import { placeCam, heads, captionY, TOP_MAX } from "../src/videos/stadt/kadrAuto";
import { personen, groesse, Person } from "./personen";
const HB = new THREE.Vector3();
/** głowa osoby z props(): te same miary co heads(), ale z pełnym przekształceniem (siedzi, leci, obraca się) */
const kopfP = (P: Person) => { const c = HB.set(0, 0.924, 0).applyMatrix4(P.m).clone(), k = groesse(P), y = (q: number) => new THREE.Vector3(c.x, c.y + q * k, c.z).project(cam).y, vorne = c.clone().applyMatrix4(cam.matrixWorldInverse).z < 0, v = c.clone().project(cam); return { c: P.c + "*", x: v.x, y: v.y, top: y(0.236), h: (y(0.236) - y(-0.124)) / 2, front: vorne }; };
const ep = process.argv[2] ?? "e06", legacy = process.argv.includes("--bez-auto"), ep9 = Number(ep.replace(/\D/g, "")) >= 9; // E09+: napis na S.capY ?? 0.65, nie z captionY
// // --bez-auto: stary renderer (E05)
const TL = JSON.parse(fs.readFileSync(`public/stadt/${ep}/timeline.json`, "utf8"));
const SH: Record<string, any> = (globalThis as any).__SHOTS;
const WIDE = /wide|all|crowd|street|fly|town|rathaus|tally|flash|outro/i;
const cam = new THREE.PerspectiveCamera(50, 1080 / 1920, 0.05, 320);
const fails = new Map<string, string>(), warns = new Map<string, string>();
const F = (k: string, m: string) => { if (!fails.has(k)) fails.set(k, m); }, W = (k: string, m: string) => { if (!warns.has(k)) warns.set(k, m); };
const dbg = process.env.KDBG ? new RegExp(process.env.KDBG) : null;
for (const id of [...new Set((TL.shots as { id: string }[]).map((s) => s.id))]) {
  const S = SH[id]; if (!S && Number(process.env.STADT_BIS || 0) && (TL.shots as any[]).find((s) => s.id === id).s >= Number(process.env.STADT_BIS)) continue; if (!S) { F(id, `${id}: brak specyfikacji`); continue; }
  // B-43: kamera ulicy nie może stać w ścianie (budynki |x|>3,2 po obu stronach, dach < 17 m; park po lewej z −33,5…−51 jest otwarty przez bramę −43,6…−40,4)
  if (S.town?.dz !== undefined || S.noCars8) for (const u of [0, 0.5, 1]) { const c = S.cam.fn ? S.cam.fn(u) : S.cam, x = c.p[0], z = c.p[2] + (S.town?.dz ?? 0), y = c.p[1];
    const park = x < 0 && z < -33.5 && z > -51, brama = z < -40.6 && z > -43.4;
    if (Math.abs(x) > 3.2 && y < 17 && z < 21 && z > -117 && !(park && (brama || x > -3.3))) F(id + "b", `B-43 ${id}: kamera w budynku/ogrodzeniu (x ${x.toFixed(1)}, y ${y.toFixed(1)}, z ${z.toFixed(1)})`); }
  const acts = S.acts ?? [], shT = (TL.shots as any[]).find((s) => s.id === id), pf = (u: number) => personen(S, u, Math.round(shT.s + u * (shT.e - shT.s))); if (!acts.length && ![0.1, 0.5, 0.9].some((u) => pf(u).length)) { W(id + "p", `B-19 ${id}: ujęcie bez postaci (tylko rekwizyt) — sprawdź na arkuszu, czy pokazuje to, o czym mowa`); continue; }
  const wide = WIDE.test(id) || S.town?.wide || S.kadr === "plan";
  const capY = ep9 ? (S.capY ?? 0.65) : legacy ? 0.6 : (placeCam(cam, { ...S.cam }, 0.5, acts), captionY(cam, acts, 0.5));
  for (const u of [0.1, 0.5, 0.9]) {
    placeCam(cam, legacy ? { ...S.cam, noAuto: true } : S.cam, u, acts);
    const hs = [...heads(cam, acts, u), ...pf(u).map(kopfP).filter((h) => h.front && Math.abs(h.x) <= 1 && Math.abs(h.y) <= 1)];
    if (dbg?.test(id)) hs.forEach((h) => console.log("dbg", id, u, h.c, "x", h.x.toFixed(2), "y", h.y.toFixed(2), "top", h.top.toFixed(2), "h", h.h.toFixed(3), "fov", cam.fov.toFixed(1), "cap", capY));
    if (!hs.length) { F(id + "0", `B-19 ${id}: żadna postać nie jest w kadrze`); continue; }
    const main = hs.reduce((a, b) => (b.h > a.h ? b : a));
    for (const h of hs) if (!h.c.endsWith("*") && h.h > 0.03 && h.top > TOP_MAX + 0.02) F(id + "t", `B-18 ${id}: ${h.c} — brak zapasu nad głową / ucięta (top ${h.top.toFixed(2)})`);
    if (main.h > 0.32) F(id + "s", `B-18 ${id}: twarz ${main.c} za duża (${(main.h * 100).toFixed(0)}% kadru) — ucięta`);
    if (!wide && Math.abs(main.x) > 0.8 && main.h > 0.03) F(id + "x", `B-19 ${id}: główna postać ${main.c} na krawędzi (x ${main.x.toFixed(2)})`);
    if (main.h < 0.022 && !wide) F(id + "m", `B-19 ${id}: postacie za małe (głowa ${(main.h * 100).toFixed(1)}% kadru)`);
    if (main.h < 0.012) W(id + "m", `B-19 ${id}: postacie mikroskopijne nawet jak na plan ogólny (${(main.h * 100).toFixed(1)}%)`);
    if (hs.some((h) => h.h > 0.05 && Math.abs(h.x) < 0.75 && Math.abs(h.y - (1 - 2 * capY)) < h.h + 0.07)) F(id + "c", `B-21 ${id}: napis (y=${capY}) zasłania twarz`);
  }
}
// B-60 (E10+): tabliczki z napisem (Schild) z props() nie mogą być ucięte krawędzią kadru. Liczone rzutem czterech rogów, u = 0,2 / 0,5 / 0,85.
type Tafel = { text: string; m: THREE.Matrix4; w: number; h: number };
const tafeln = (e: any, M: THREE.Matrix4, out: Tafel[], tief = 0): Tafel[] => { if (!e || typeof e !== "object" || tief > 12) return out; if (Array.isArray(e)) { e.forEach((x) => tafeln(x, M, out, tief)); return out; } const q = e.props ?? {}, lok = (p: any, r: any, k: any = 1) => M.clone().multiply(new THREE.Matrix4().compose(new THREE.Vector3(...((p ?? [0, 0, 0]) as [number, number, number])), new THREE.Quaternion().setFromEuler(new THREE.Euler(...((r ?? [0, 0, 0]) as [number, number, number]))), Array.isArray(k) ? new THREE.Vector3(...(k as [number, number, number])) : new THREE.Vector3(k, k, k)));
  if (typeof e.type === "function") { if (/^Schild\d*$/.test(e.type.name)) { if (q.text) out.push({ text: q.text, m: lok(q.p, [q.rx ?? 0, q.r ?? 0, q.rz ?? 0]), w: q.w, h: q.h }); return out; } const err = console.error; console.error = () => {}; try { tafeln(e.type(q), M, out, tief + 1); } catch { /* komponent z hookami: bez tabliczek */ } finally { console.error = err; } return out; }
  return tafeln(q.children, e.type === "group" ? lok(q.position, q.rotation, q.scale ?? 1) : M, out, tief + 1); };
let nTafeln = 0;
// B-72 (E12+): imię nad głową mieszkańca (Tag12, 0,86 × 0,27 × tagS) ma być całe w kadrze i nie może leżeć na innym imieniu
if (Number(ep.replace(/\D/g, "")) >= 12) for (const s of TL.shots as { id: string; s: number; e: number }[]) { const S = SH[s.id]; if (!S) continue; for (const u of [0.1, 0.5, 0.9]) { const A = (typeof S.acts === "function" ? S.acts(u) : S.acts ?? []) as any[]; placeCam(cam, S.cam, u, A); cam.updateMatrixWorld(); const K: { n: string; x0: number; x1: number; y0: number; y1: number }[] = [];
  for (const a of A) { if (!a.tag) continue; const k = a.tagS ?? 0.8, y = a.p[1] + 1.42 * (typeof a.s === "number" ? a.s : 1), P = [[-1, -1], [1, 1]].map(([i, j]) => new THREE.Vector3(a.p[0] + i * 0.34 * k, y + j * 0.12 * k, a.p[2] + 0.05).project(cam)); if (P[0].z > 1) continue; const q = { n: a.tag[0], x0: P[0].x, x1: P[1].x, y0: P[0].y, y1: P[1].y }; if (q.x1 < -1 || q.x0 > 1) continue; if (q.x0 < -1.02 || q.x1 > 1.02) F(s.id + "n" + q.n, `B-72 ${s.id}: imię ${q.n} ucięte krawędzią (x ${q.x0.toFixed(2)}…${q.x1.toFixed(2)}, u=${u})`);
    for (const o of K) if (Math.min(q.x1, o.x1) - Math.max(q.x0, o.x0) > 0.06 && Math.min(q.y1, o.y1) - Math.max(q.y0, o.y0) > 0.012) F(s.id + "o" + q.n + o.n, `B-72 ${s.id}: imiona ${q.n} i ${o.n} nachodzą na siebie (u=${u})`); K.push(q); } } }
if (Number(ep.replace(/\D/g, "")) >= 10) for (const s of TL.shots as { id: string; s: number; e: number }[]) { const S = SH[s.id]; if (!S?.props) continue;
  for (const u of [0.2, 0.5, 0.85]) { const f = Math.round(s.s + u * (s.e - s.s)); placeCam(cam, S.cam, u, typeof S.acts === "function" ? S.acts(u) : S.acts ?? []); cam.updateMatrixWorld();
    for (const t of tafeln(S.props(u, f / 60, f, f / 60), new THREE.Matrix4().makeTranslation(0, 300, 0), [])) { nTafeln++; const R = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => new THREE.Vector3((a * t.w) / 2, (b * t.h) / 2, 0.03).applyMatrix4(t.m)), vorne = R.every((v) => v.clone().applyMatrix4(cam.matrixWorldInverse).z < 0); if (!vorne) continue;
      const P = R.map((v) => v.clone().project(cam)), innen = P.filter((v) => Math.abs(v.x) <= 1 && Math.abs(v.y) <= 1).length; if (dbg?.test(s.id)) console.log("dbg tabliczka", s.id, u, t.text, P.map((v) => v.x.toFixed(2)).join(" "));
      if (innen > 0 && innen < 4) F(s.id + "b" + t.text, `B-60 ${s.id}: napis „${t.text}” ucięty krawędzią (u=${u})`); } } }
// B-64 (E11+): w ujęciu bez planu ogólnego największa postać (aktor albo pszczoła z props()) ma mieć ≥ 45 % wysokości kadru.
const bienen = (e: any, M: THREE.Matrix4, out: { m: THREE.Matrix4; s: number }[]): typeof out => { if (!e || typeof e !== "object") return out; if (Array.isArray(e)) { e.forEach((x) => bienen(x, M, out)); return out; } const q = e.props ?? {}, v = (p: any) => new THREE.Vector3(...((p ?? [0, 0, 0]) as [number, number, number]));
  if (typeof e.type === "function" && /^Biene\d*$/.test(e.type.name)) { out.push({ m: M.clone().multiply(new THREE.Matrix4().makeTranslation(v(q.p))), s: q.s ?? 1 }); return out; }
  return bienen(q.children, e.type === "group" ? M.clone().multiply(new THREE.Matrix4().makeTranslation(v(q.position))) : M, out); };
if (Number(ep.replace(/\D/g, "")) >= 11) { const alle: string[] = []; for (const s of TL.shots as { id: string; s: number; e: number }[]) { const S = SH[s.id]; if (!S || S.kadr === "plan" || WIDE.test(s.id)) continue; const f = Math.round((s.s + s.e) / 2), acts = typeof S.acts === "function" ? S.acts(0.5) : S.acts ?? []; placeCam(cam, S.cam, 0.5, acts); cam.updateMatrixWorld();
  const h = (p: THREE.Vector3, H: number) => { const d = -p.clone().applyMatrix4(cam.matrixWorldInverse).z; return d > 0 ? H / (2 * d * Math.tan((cam.fov * Math.PI) / 360)) : 0; };
  const B = (S.props ? bienen(S.props(0.5, f / 60, f, f / 60), new THREE.Matrix4().makeTranslation(0, 300, 0), []) : []).map((b) => h(new THREE.Vector3().setFromMatrixPosition(b.m), 1.65 * b.s)), A = [...acts.map((a: any) => h(new THREE.Vector3(...(a.p as [number, number, number])), 1.16)), ...personen(S, 0.5, f).map((P) => h(new THREE.Vector3().setFromMatrixPosition(P.m), 1.16 * groesse(P)))];
  if (S.props) for (const u of [0.35, 0.7]) { const fu = Math.round(s.s + u * (s.e - s.s)); placeCam(cam, S.cam, u, acts); cam.updateMatrixWorld(); for (const b of bienen(S.props(u, fu / 60, fu, fu / 60), new THREE.Matrix4().makeTranslation(0, 300, 0), [])) { const c = new THREE.Vector3().setFromMatrixPosition(b.m), d = -c.clone().applyMatrix4(cam.matrixWorldInverse).z, x = c.project(cam).x, halb = (0.32 * b.s) / (d * Math.tan((cam.fov * Math.PI) / 360) * cam.aspect); if (d > 0 && Math.abs(x) + halb > 1) F(s.id + "65", `B-19 ${s.id}: pszczoła ucięta krawędzią (x ${x.toFixed(2)}, u=${u})`); } }
  const g = Math.max(0, ...B, ...A); alle.push(`${s.id} ${(g * 100).toFixed(0)}`); if (g < 0.45) F(s.id + "64", `B-64 ${s.id}: postacie za małe (największa ${(g * 100).toFixed(0)} % kadru, ma być ≥ 45 %)`); }
  if (process.env.KDBG) console.log("B-64 wielkość:", alle.join(", ")); }
// B-60b: stała tabliczka świata (np. ptak na ratuszu) rysowana w rendererze, nie w props()
const FEST = (globalThis as any).__TAFEL_FEST; if (FEST) for (const s of TL.shots as { id: string; s: number; e: number }[]) { const S = SH[s.id]; if (!S || S.raum || S.ohneVogel || S.rat) continue; for (const u of [0, 0.2, 0.5, 0.85, 1]) { placeCam(cam, S.cam, u, S.acts ?? []); cam.updateMatrixWorld();
  const P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => new THREE.Vector3(FEST.p[0] + (a * FEST.w) / 2, 300 + FEST.p[1] + (b * FEST.h) / 2, FEST.p[2])); if (P.some((v) => v.clone().applyMatrix4(cam.matrixWorldInverse).z > 0)) continue;
  const Q = P.map((v) => v.clone().project(cam)), innen = Q.filter((v) => Math.abs(v.x) <= 1 && Math.abs(v.y) <= 1).length; if (innen > 0 && innen < 4) F(s.id + "b" + FEST.text, `B-60 ${s.id}: stała tabliczka „${FEST.text}” ucięta krawędzią (u=${u}, x ${Q.map((v) => v.x.toFixed(2)).join(" ")}, y ${Q[0].y.toFixed(2)}..${Q[2].y.toFixed(2)})`); } }
if (Number(ep.replace(/\D/g, "")) >= 10 && !nTafeln) F("b60leer", "B-60: strażnik nie znalazł żadnej tabliczki — sprawdź nazwę komponentu (esbuild zmienia nazwy)");
for (const w of warns.values()) console.log("uwaga:", w);
for (const f of fails.values()) console.log("  ", f);
const n = new Set([...fails.keys()].map((k) => k.replace(/[0tsxmcb]$/, ""))).size;
console.log(fails.size ? `KADR ${ep}: BLOKADA (${n} ujęć z wadą)` : `KADR ${ep}: OK`);
process.exit(fails.size ? 1 : 0);
