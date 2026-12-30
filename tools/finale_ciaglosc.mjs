// Ciągłość finału co klatkę: max/średnia kroku i przyspieszenia (kamera, Ben, rzeczy, czapka) + wysokość Bena w kadrze. Uruchom: node tools/finale_ciaglosc.mjs
import { execSync } from "child_process";
import * as THREE from "three";
execSync("npx esbuild src/videos/stadt/finaleBahn.ts --bundle --format=esm --platform=node --external:three --outfile=out/finaleBahn.mjs --log-level=warning");
const F = await import("../out/finaleBahn.mjs?" + Date.now());
const s = (x) => { const k = Math.max(0, Math.min(1, x)); return k * k * (3 - 2 * k); };
// przybliżona czapka (w filmie z modelu); ciągłość torów od niej nie zależy
F.setKappe({ M: (t) => { const p = new THREE.Vector3(0, 1.68, 0.55); return new THREE.Matrix4().makeTranslation(p.x, p.y, p.z).multiply(new THREE.Matrix4().makeRotationX(0.87 * F.s5((t - 0.3) / 1.9))).multiply(new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z)); },
  dach: (x, z) => 1.82 - 0.35 * (x * x + z * z * 0.4), kante: () => 0.58 });
const N = 360, T = [...Array(N)].map((_, i) => i / 60);
const mass = (P) => { const v = P.slice(1).map((p, i) => p.distanceTo(P[i])), a = v.slice(1).map((_, i) => P[i + 2].clone().sub(P[i + 1]).sub(P[i + 1].clone().sub(P[i])).length()); const r = (l) => { const m = l.reduce((x, y) => x + y, 0) / l.length, M = Math.max(...l); return [M / m, l.indexOf(M) / 60]; }; return [r(v), r(a)]; };
const vec = (a) => new THREE.Vector3(...a);
const alle = { kamera: T.map((t) => vec(F.finaleKamera(t).p)), blick: T.map((t) => vec(F.finaleKamera(t).l).sub(vec(F.finaleKamera(t).p)).normalize()), ben: T.map((t) => F.ben(t).c), czapka: T.map((t) => F.welt(new THREE.Vector3(0, 1.75, 0.1).applyMatrix4(F.capM(t)))) };
for (const o of F.dinge()) alle[`${o.art}${o.i}`] = T.map((t) => F.stand(o, t).c);
const erg = Object.entries(alle).map(([n, P]) => [n, ...mass(P)]);
const zeile = ([n, v, a]) => `${n}: krok ${v[0].toFixed(2)}x (${v[1].toFixed(2)} s), przysp. ${a[0].toFixed(2)}x (${a[1].toFixed(2)} s)`;
erg.slice(0, 4).forEach((e) => console.log(zeile(e)));
for (const [j, name] of [[1, "krok"], [2, "przysp."]]) { const w = erg.slice(4).sort((a, b) => b[j][0] - a[j][0]); console.log(`rzeczy ${erg.length - 4}, najgorsze ${name}: ${zeile(w[0])}; powyżej 3x: ${w.filter((e) => e[j][0] > 3).length}`); }
console.log('ponad 3x:', erg.filter((e) => e[1][0] > 3 || e[2][0] > 3).map((e) => `${e[0]} ${e[1][0].toFixed(1)}/${e[2][0].toFixed(1)}`).join(' '));
for (const t of [0.5, 1.5, 2.2, 2.5, 2.8, 3.2, 3.6, 4.0, 4.6, 5.2, 6]) { const k = F.finaleKamera(t), c = new THREE.PerspectiveCamera(k.fov, 0.5625, 0.3, 9000); c.position.set(...k.p); c.lookAt(...k.l); c.updateMatrixWorld();
  const b = F.ben(t).c, y = (d) => b.clone().add(new THREE.Vector3(0, d, 0)).project(c).y, gesicht = new THREE.Vector3(0, 160, F.GZ + 48).project(c);
  console.log(`t ${t}: Ben ${(50 * (y(2.4) - y(-2.4))).toFixed(0)}% wys., środek y ${y(0).toFixed(2)}; twarz x ${gesicht.x.toFixed(2)} y ${gesicht.y.toFixed(2)}`); }
