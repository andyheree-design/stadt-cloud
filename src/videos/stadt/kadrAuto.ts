// B-18/B-21: wspólna matematyka kadru — renderer (CamRig, napis) i strażnik tools/kadr.ts liczą TO SAMO.
// Auto-headroom: poszerza fov, aż każda widoczna głowa ma zapas nad sobą i nie wypełnia >30% kadru.
// Napis: wybiera wysokość (0.6 / 0.8 / 0.36 od góry), która nie wchodzi na twarz głównej postaci.
import * as THREE from "three";
export const HEAD_C = 0.924, HEAD_TOP = 1.16, HEAD_BOT = 0.8; // R6: głowa S*4.62, HEAD_H=S*1.22 (+czapka)
export const TOP_MAX = 0.84, SIZE_MAX = 0.3, CAP_YS = [0.6, 0.64, 0.36, 0.3]  // B-30: wszystko w strefie bez UI TikToka (y 240–1260 px);
type C = { p: number[]; l: number[]; fov: number; mv?: number[]; fast?: boolean; zoom?: number; fn?: (u: number) => { p: number[]; l: number[]; fov: number }; noAuto?: boolean };
type A = { p: number[]; s?: number; mv?: number[]; c?: string };
const ease = (u: number) => u * u * (3 - 2 * u);
export type Head = { c: string; x: number; y: number; top: number; h: number; front: boolean };
const V = new THREE.Vector3();
const pr = (cam: THREE.PerspectiveCamera, x: number, y: number, z: number) => { V.set(x, y, z); const d = V.clone().applyMatrix4(cam.matrixWorldInverse).z; V.project(cam); return { x: V.x, y: V.y, front: d < 0 }; };
export function heads(cam: THREE.PerspectiveCamera, acts: A[], u: number): Head[] {
  return acts.map((a) => { const sc = a.s ?? 1, mv = a.mv ?? [0, 0], x = a.p[0] + mv[0] * u, z = a.p[2] + mv[1] * u, y0 = a.p[1];
    const c = pr(cam, x, y0 + HEAD_C * sc, z), t = pr(cam, x, y0 + HEAD_TOP * sc, z), b = pr(cam, x, y0 + HEAD_BOT * sc, z);
    return { c: a.c ?? "?", x: c.x, y: c.y, top: t.y, h: (t.y - b.y) / 2, front: c.front }; })
    .filter((h) => h.front && Math.abs(h.x) <= 1 && Math.abs(h.y) <= 1);
}
/** ustawia kamerę (bez drgań) wg spec + auto-headroom; zwraca bazowe p (do dodania shake) */
export function placeCam(cam: THREE.PerspectiveCamera, c: C, u: number, acts: A[]) {
  let p: number[], l: number[], fov: number;
  if (c.fn) { const k = c.fn(u); p = k.p; l = k.l; fov = k.fov; }
  else { const m = c.mv ?? [0, 0, 0], e = c.fast ? 1 - Math.pow(1 - u, 4) : ease(u);
    p = [c.p[0] + m[0] * e, c.p[1] + m[1] * e, c.p[2] + m[2] * e]; l = c.l; fov = c.fov * (1 + ((c.zoom ?? 1) - 1) * e); }
  cam.aspect = 1080 / 1920; cam.position.set(p[0], p[1], p[2]);
  const apply = (f: number) => { cam.fov = f; cam.updateProjectionMatrix(); cam.lookAt(l[0], l[1], l[2]); cam.updateMatrixWorld(); cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); };
  apply(fov);
  if (!c.noAuto) for (let i = 0; i < 14; i++) {
    const hs = heads(cam, acts, u).filter((h) => h.h > 0.03);
    if (!hs.some((h) => h.top > TOP_MAX || h.h > SIZE_MAX)) break;
    fov *= 1.05; apply(fov);
  }
  return p;
}
export function captionY(cam: THREE.PerspectiveCamera, acts: A[], u: number) {
  const hs = heads(cam, acts, u).filter((h) => h.h > 0.05);
  const hit = (y: number) => hs.some((h) => Math.abs(h.y - (1 - 2 * y)) < h.h + 0.07 && Math.abs(h.x) < 0.75);
  return CAP_YS.find((y) => !hit(y)) ?? CAP_YS[0];
}
