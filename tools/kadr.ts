// STRAŻNIK KADRU (B-18/B-19/B-21) — rzut głów aktorów przez kamerę KAŻDEGO ujęcia (u=0.1/0.5/0.9),
// tą samą matematyką co renderer (src/videos/stadt/kadrAuto.ts). Exit 1 = BLOKADA (nie renderować).
// Użycie: bash tools/kadr.sh e06   [KDBG=regex ujęć -> wypisuje pomiary]
import * as THREE from "three";
import fs from "fs";
import { placeCam, heads, captionY, TOP_MAX } from "../src/videos/stadt/kadrAuto";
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
  const S = SH[id]; if (!S) { F(id, `${id}: brak specyfikacji`); continue; }
  // B-43: kamera ulicy nie może stać w ścianie (budynki |x|>3,2 po obu stronach, dach < 17 m; park po lewej z −33,5…−51 jest otwarty przez bramę −43,6…−40,4)
  if (S.town?.dz !== undefined || S.noCars8) for (const u of [0, 0.5, 1]) { const c = S.cam.fn ? S.cam.fn(u) : S.cam, x = c.p[0], z = c.p[2] + (S.town?.dz ?? 0), y = c.p[1];
    const park = x < 0 && z < -33.5 && z > -51, brama = z < -40.6 && z > -43.4;
    if (Math.abs(x) > 3.2 && y < 17 && z < 21 && z > -117 && !(park && (brama || x > -3.3))) F(id + "b", `B-43 ${id}: kamera w budynku/ogrodzeniu (x ${x.toFixed(1)}, y ${y.toFixed(1)}, z ${z.toFixed(1)})`); }
  const acts = S.acts ?? []; if (!acts.length) { W(id + "p", `B-19 ${id}: ujęcie bez postaci (tylko rekwizyt) — sprawdź na arkuszu, czy pokazuje to, o czym mowa`); continue; }
  const wide = WIDE.test(id) || S.town?.wide || S.kadr === "plan";
  const capY = ep9 ? (S.capY ?? 0.65) : legacy ? 0.6 : (placeCam(cam, { ...S.cam }, 0.5, acts), captionY(cam, acts, 0.5));
  for (const u of [0.1, 0.5, 0.9]) {
    placeCam(cam, legacy ? { ...S.cam, noAuto: true } : S.cam, u, acts);
    const hs = heads(cam, acts, u);
    if (dbg?.test(id)) hs.forEach((h) => console.log("dbg", id, u, h.c, "x", h.x.toFixed(2), "y", h.y.toFixed(2), "top", h.top.toFixed(2), "h", h.h.toFixed(3), "fov", cam.fov.toFixed(1), "cap", capY));
    if (!hs.length) { F(id + "0", `B-19 ${id}: żadna postać nie jest w kadrze`); continue; }
    const main = hs.reduce((a, b) => (b.h > a.h ? b : a));
    for (const h of hs) if (h.h > 0.03 && h.top > TOP_MAX + 0.02) F(id + "t", `B-18 ${id}: ${h.c} — brak zapasu nad głową / ucięta (top ${h.top.toFixed(2)})`);
    if (main.h > 0.32) F(id + "s", `B-18 ${id}: twarz ${main.c} za duża (${(main.h * 100).toFixed(0)}% kadru) — ucięta`);
    if (!wide && Math.abs(main.x) > 0.8 && main.h > 0.03) F(id + "x", `B-19 ${id}: główna postać ${main.c} na krawędzi (x ${main.x.toFixed(2)})`);
    if (main.h < 0.022 && !wide) F(id + "m", `B-19 ${id}: postacie za małe (głowa ${(main.h * 100).toFixed(1)}% kadru)`);
    if (main.h < 0.012) W(id + "m", `B-19 ${id}: postacie mikroskopijne nawet jak na plan ogólny (${(main.h * 100).toFixed(1)}%)`);
    if (hs.some((h) => h.h > 0.05 && Math.abs(h.x) < 0.75 && Math.abs(h.y - (1 - 2 * capY)) < h.h + 0.07)) F(id + "c", `B-21 ${id}: napis (y=${capY}) zasłania twarz`);
  }
}
for (const w of warns.values()) console.log("uwaga:", w);
for (const f of fails.values()) console.log("  ", f);
const n = new Set([...fails.keys()].map((k) => k.replace(/[0tsxmcb]$/, ""))).size;
console.log(fails.size ? `KADR ${ep}: BLOKADA (${n} ujęć z wadą)` : `KADR ${ep}: OK`);
process.exit(fails.size ? 1 : 0);
