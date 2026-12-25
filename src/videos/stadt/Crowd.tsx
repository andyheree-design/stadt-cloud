// E08: tłum instancjonowany (≥200 osób): ta sama bryła i twarz co R6, 9 siatek zamiast 200× kilkadziesiąt. Czysta funkcja czasu.
import React, { useMemo } from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { getHead, faceTexture, Face, STUD as S } from "./R6";

export type Mode = "sit" | "stand" | "dance" | "cheer" | "run" | "swim" | "stare" | "phone" | "wave";
export type Guy = { p: [number, number, number]; r: number; m?: Mode; s?: number };
const SKIN = ["#f0c39c", "#e0b48a", "#a8744a", "#f5d6b0", "#7d5236", "#d9a066", "#f3cba4"];
// bez czerwieni: czerwony jest tylko Ben
const SHIRT = ["#2f7bff", "#3cba54", "#8b5cf6", "#ff8a3d", "#19b5b0", "#f4f4f4", "#ff5fa8", "#26324f", "#7cc3f5", "#a3d93a", "#6b4a8c", "#ffb52e"];
const PANTS = ["#26324f", "#333a44", "#4a3b2c", "#5b6b85", "#2e5e3a", "#6d6f78"];
const HAIR = ["#1c1410", "#3a2416", "#6b4226", "#c9862e", "#dcdce4", "#111111", "#a0522d"];
const h = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const pick = <T,>(a: T[], i: number, k: number) => a[Math.floor(h(i, k) * a.length) % a.length];
const box = (w: number, hh: number, d: number, dy = 0) => { const g = new RoundedBoxGeometry(w, hh, d, 2, S * 0.08); g.translate(0, dy, 0); return g; };
let G: Record<string, THREE.BufferGeometry> | null = null;
const geos = () => { if (!G) { const { headGeo, faceGeo } = getHead(), hr = S * 0.62;
  const hair = new THREE.SphereGeometry(hr * 1.09, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.5); hair.scale(1, 0.72, 1); hair.translate(0, S * 0.3, -S * 0.05);
  const back = new RoundedBoxGeometry(hr * 1.9, S * 1.1, S * 0.3, 2, S * 0.1); back.translate(0, -S * 0.05, -hr * 0.85);
  G = { leg: box(S * 0.98, S * 1.86, S * 0.98, -S * 0.93), shoe: box(S * 1.04, S * 0.3, S * 1.24, -S * 1.85), torso: box(S * 2, S * 2, S), arm: box(S * 0.98, S * 1.45, S * 0.98, -S * 0.45), hand: box(S * 0.96, S * 0.55, S * 0.96, -S * 1.45), head: headGeo!, hair, back, face: faceGeo! }; }
  return G; };
const FACES: Record<string, Face[]> = { dance: ["happy", "grin", "smile"], cheer: ["happy", "grin", "happy"], wave: ["happy", "smile", "grin"], sit: ["smug", "smile", "sad"], stand: ["smug", "smile", "sad"], phone: ["smug", "smile", "smug"], run: ["happy", "shock", "grin"], swim: ["happy", "grin", "smile"], stare: ["shock", "shock", "smug"] };

export const Crowd: React.FC<{ guys: Guy[]; mode?: Mode; t: number; beat?: number; faces?: Face[]; mouth?: number; kids?: boolean }> = ({ guys, mode = "stand", t, beat, faces, mouth, kids }) => {
  const n = guys.length, fs = faces ?? FACES[mode], fkey = fs.join() + ":" + (mouth ?? "");
  const M = useMemo(() => {
    const g = geos(), std = () => new THREE.MeshStandardMaterial({ roughness: 0.6 });
    const mk = (geo: THREE.BufferGeometry, k: number, col: (i: number) => string, cast = true) => { const m = new THREE.InstancedMesh(geo, std(), k); m.castShadow = cast; m.receiveShadow = true; m.frustumCulled = false; for (let i = 0; i < k; i++) m.setColorAt(i, new THREE.Color(col(i))); return m; };
    const sk = (i: number) => pick(SKIN, i, 1), sh = (i: number) => pick(SHIRT, i, 2), pa = (i: number) => pick(PANTS, i, 3), ha = (i: number) => pick(HAIR, i, 4), half = (f: (i: number) => string) => (i: number) => f(i >> 1);
    const face = [0, 1, 2].map(() => { const m = new THREE.InstancedMesh(g.face, new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), n); m.frustumCulled = false; return m; });
    return { leg: mk(g.leg, n * 2, half(pa)), shoe: mk(g.shoe, n * 2, half((i) => h(i, 6) > 0.5 ? "#f2f2f2" : "#2b2b2b"), false), torso: mk(g.torso, n, sh), arm: mk(g.arm, n * 2, half(sh)), hand: mk(g.hand, n * 2, half(sk), false), head: mk(g.head, n, sk), hair: mk(g.hair, n, ha), back: mk(g.back, n, ha), face };
  }, [n]);
  useMemo(() => { M.face.forEach((m, k) => { const mat = m.material as THREE.MeshStandardMaterial; mat.map = faceTexture(fs[k % fs.length], mouth); mat.needsUpdate = true; }); }, [M, fkey]);
  // macierze liczone w renderze (deterministycznie z t)
  const R = new THREE.Matrix4(), B = new THREE.Matrix4(), L = new THREE.Matrix4(), O = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), E = new THREE.Euler(), Z = new THREE.Matrix4().makeScale(0, 0, 0), one = new THREE.Vector3(1, 1, 1);
  const loc = (x: number, y: number, z: number, rx = 0, ry = 0, rz = 0) => L.compose(P.set(x, y, z), Q.setFromEuler(E.set(rx, ry, rz)), one);
  const cnt = [0, 0, 0];
  guys.forEach((g, i) => {
    const m = g.m ?? mode, d = h(i, 7), ph = beat !== undefined ? beat * Math.PI + (d - 0.5) * 0.45 : (t + d * 0.12) * 13.8, tt = t + d * 7, s = (g.s ?? 1) * (kids ? 0.72 : 0.92 + h(i, 8) * 0.16);
    let y = 0, rz = 0, la = 0, ra = 0, lz = 0, rz2 = 0, leg = 0, sw = 0, hx = 0, hy = 0, lean = 0;
    const st = h(i, 9);
    if (m === "sit") { leg = -1.5; la = ra = -0.75; hx = Math.sin(tt * 1.3) * 0.05; hy = Math.sin(tt * 0.8) * 0.25; }
    else if (m === "stand") { hy = Math.sin(tt * 0.9) * 0.3; rz = Math.sin(t * 2.4 + i) * 0.03; if (st > 0.55) ra = -2.9; }
    else if (m === "phone") { ra = -1.35; la = -1.2; rz2 = 0.3; hx = 0.32; }
    else if (m === "dance") { y = Math.abs(Math.sin(ph)) * 0.09; rz = Math.sin(ph) * 0.13; if (st < 0.4) { la = ra = -2.7 + Math.sin(ph) * 0.35; } else if (st < 0.75) { ra = -1.7 - Math.sin(ph) * 1.1; la = -1.7 + Math.sin(ph) * 1.1; } else { ra = -2.9; rz2 = Math.sin(ph) * 0.4; la = -0.4; } sw = Math.sin(ph) * 0.22; }
    else if (m === "cheer") { y = Math.abs(Math.sin(tt * 8)) * 0.14; la = ra = -2.8 + Math.sin(tt * 11) * 0.2; lz = rz2 = 0.25; }
    else if (m === "wave") { ra = -2.9; rz2 = 0.2 + Math.sin(tt * 11) * 0.35; hy = Math.sin(tt) * 0.15; }
    else if (m === "run") { sw = Math.sin(tt * 15) * 0.85; la = ra = -2.7 + Math.sin(tt * 15) * 0.3; y = Math.abs(Math.sin(tt * 15)) * 0.07; lean = 0.16; }
    else if (m === "swim") { y = Math.sin(tt * 3) * 0.05; la = ra = st < 0.6 ? -2.6 + Math.sin(tt * 9) * 0.4 : -1.5 + Math.sin(tt * 6) * 0.5; lz = rz2 = 0.5; }
    else if (m === "stare") { hx = 0.02; }
    R.compose(P.set(g.p[0], g.p[1] + y * s, g.p[2]), Q.setFromEuler(E.set(0, g.r, rz)), one.setScalar(s)); one.setScalar(1);
    B.copy(R).multiply(loc(0, 0, 0, lean));
    const put = (im: THREE.InstancedMesh, k: number, l: THREE.Matrix4) => { O.multiplyMatrices(B, l); im.setMatrixAt(k, O); };
    [-1, 1].forEach((sx, k) => {
      const lm = loc(sx * S * 0.5, S * 2, 0, leg + sx * sw); put(M.leg, i * 2 + k, lm); if (m === "sit") M.shoe.setMatrixAt(i * 2 + k, Z); else put(M.shoe, i * 2 + k, lm);
      const am = loc(sx * S * 1.5, S * 3.75, 0, k ? la : ra, 0, sx * (k ? lz : rz2)); put(M.arm, i * 2 + k, am); put(M.hand, i * 2 + k, am);
    });
    put(M.torso, i, loc(0, S * 3, 0));
    const hm = loc(0, S * 4.62, 0, hx, hy); put(M.head, i, hm); put(M.hair, i, hm);
    if (h(i, 5) > 0.6) put(M.back, i, hm); else M.back.setMatrixAt(i, Z);
    const fk = i % 3; put(M.face[fk], cnt[fk]++, hm);
  });
  M.face.forEach((m, k) => { m.count = cnt[k]; });
  [M.leg, M.shoe, M.torso, M.arm, M.hand, M.head, M.hair, M.back, ...M.face].forEach((m) => { m.instanceMatrix.needsUpdate = true; });
  return <>{[M.leg, M.shoe, M.torso, M.arm, M.hand, M.head, M.hair, M.back, ...M.face].map((m, k) => <primitive key={k} object={m} />)}</>;
};
/** n osób w prostokącie [x0..x1]×[z0..z1], siatka z rozrzutem; r = kierunek patrzenia */
export const block = (n: number, x0: number, x1: number, z0: number, z1: number, r: number | ((x: number, z: number) => number), y = 0, m?: Mode): Guy[] => {
  const w = x1 - x0, d = Math.abs(z1 - z0), cols = Math.max(1, Math.round(Math.sqrt(n * w / d))), rows = Math.ceil(n / cols);
  return [...Array(n)].map((_, i) => { const x = x0 + ((i % cols) + 0.5 + (h(i, 11) - 0.5) * 0.55) * w / cols, z = z0 + (Math.floor(i / cols) + 0.5 + (h(i, 12) - 0.5) * 0.55) * (z1 - z0) / rows; return { p: [x, y, z] as [number, number, number], r: (typeof r === "function" ? r(x, z) : r) + (h(i, 13) - 0.5) * 0.5, m }; });
};
