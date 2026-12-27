// STRAŻNIK TAŃCA (B-71, E12+): w każdym oknie mema ≥ 80 % aktorów ujęcia naprawdę tańczy (ręce i nogi zmieniają kąt), kroki są różne, na „egal” wszyscy skaczą, a pozy nie skaczą między klatkami.
// Liczy TO SAMO co renderer (takt12.pose12 + rig). Użycie: bash tools/tanz.sh e12
import fs from "node:fs";
import { rig } from "../src/videos/stadt/R6";
import { personen, kopfPunkt } from "./personen";
import * as T12 from "../src/videos/stadt/takt12"; import * as T13 from "../src/videos/stadt/takt13";
const { tanzFenster } = process.argv[2] === "e13" ? T13 : T12, pose12 = process.argv[2] === "e13" ? T13.pose13 : T12.pose12;
const ep = process.argv[2] ?? "e12", TL = JSON.parse(fs.readFileSync(`public/stadt/${ep}/timeline.json`, "utf8")), SH = (globalThis as any).__SHOTS as Record<string, any>, fails: string[] = [];
let okna = 0;
for (const q of TL.shouts) for (const sh of TL.shots) { const a = Math.max(q.s + 4, sh.s), b = Math.min(q.e, sh.e); if (b - a < 24) continue; const S = SH[sh.id]; if (!S) continue; const A = (S.acts ?? []) as any[], PR = [...Array(b - a)].map((_, i) => personen(S, (a + i - sh.s) / (sh.e - sh.s), a + i)), np = Math.min(...PR.map((x) => x.length)); if (!A.length && !np) { fails.push(`${sh.id}: mem bez tancerzy`); continue; } okna++;
  let tanczy = 0; const stile = new Set<number>();
  A.forEach((act, k) => { const R: number[][] = []; let sprung = 0; for (let f = a; f < b; f++) { const { pose, q: z } = pose12(act, k, f, sh), r = rig(pose, z.uhr); R.push([r.rArmX, r.lArmX, r.rArmZ, r.lArmZ, r.bodyPitch, r.tz?.hx ?? 0]); } const span = (i: number) => Math.max(...R.map((x) => x[i])) - Math.min(...R.map((x) => x[i])); for (let i = 1; i < R.length; i++) for (let j = 0; j < 4; j++) sprung = Math.max(sprung, Math.abs(R[i][j] - R[i - 1][j]));
    const ok = act.tanz !== false && Math.max(span(0) + span(2), span(1) + span(3)) > 0.45 && span(5) > 0.03; if (ok) { tanczy++; stile.add(((act.stil ?? k * 3) % 8 + 8) % 8); } if (sprung > 0.75) fails.push(`${sh.id}: ${act.c} ręka przeskakuje o ${sprung.toFixed(2)} rad w 1 klatkę`); });
  // osoby z props(): te same progi ramion; siedząca Oma nie ma bioder, więc zamiast nich liczy się głowa i podskok fotela
  for (let k = 0; k < np; k++) { const R = PR.map((x, i) => { const r = rig(x[k].pose, (a + i) / 60); return [r.rArmX, r.lArmX, r.rArmZ, r.lArmZ, r.tz?.hx ?? 0, kopfPunkt(x[k]).y]; }), span = (i: number) => Math.max(...R.map((x) => x[i])) - Math.min(...R.map((x) => x[i])), sitzt = (PR[0][k].pose.sit ?? 0) > 0.5; if (Math.max(span(0) + span(2), span(1) + span(3)) > 0.45 && (sitzt ? span(5) > 0.03 : span(4) > 0.03)) { tanczy++; if (PR[0][k].pose.stil !== undefined) stile.add(PR[0][k].pose.stil); } }
  const alle = A.length + np; if (tanczy < 0.8 * alle) fails.push(`${sh.id}: tańczy tylko ${tanczy} z ${alle}`); if (A.length > 2 && stile.size < 2) fails.push(`${sh.id}: wszyscy ten sam krok`);
  if (q.egal >= sh.s && q.egal + 11 < sh.e && !(tanzFenster(q.egal + 11).hop > 0.2)) fails.push(`${sh.id}: brak podskoku na „egal”`); }
fails.forEach((x) => console.log("   B-71 " + x)); console.log(fails.length ? `TANIEC ${ep}: BLOKADA (${fails.length})` : `TANIEC ${ep}: OK (${okna} okien)`); process.exit(fails.length ? 1 : 0);
