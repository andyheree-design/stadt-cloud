// E08: tłum instancjonowany (≥200 osób): ta sama bryła i twarz co R6, 9 siatek zamiast 200× kilkadziesiąt. Czysta funkcja czasu.
import { tanz12 } from "./Tanz12";
import React, { useMemo } from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { getHead, Face, STUD as S } from "./R6";
import { face7, fabric } from "./R7";
import { haarG } from "./Haar12";
import { figurDa, form12 } from "./Modell12";

export type Mode = "sit" | "stand" | "dance" | "cheer" | "run" | "swim" | "stare" | "phone" | "wave";
export type Guy = { p: [number, number, number]; r: number; m?: Mode; s?: number; /** Leben9.masse: przechył, obrót głowy, własny zegar */ kipp?: number; kopf?: number; zeit?: number };
const SKIN = ["#f0c39c", "#e0b48a", "#a8744a", "#f5d6b0", "#7d5236", "#d9a066", "#f3cba4"];
// bez czerwieni: czerwony jest tylko Ben
const SHIRT = ["#2f7bff", "#3cba54", "#8b5cf6", "#ff8a3d", "#19b5b0", "#f4f4f4", "#ff5fa8", "#26324f", "#7cc3f5", "#a3d93a", "#6b4a8c", "#ffb52e"];
const PANTS = ["#26324f", "#333a44", "#4a3b2c", "#5b6b85", "#2e5e3a", "#6d6f78"];
const HAIR = ["#1c1410", "#3a2416", "#6b4226", "#c9862e", "#dcdce4", "#111111", "#a0522d"];
const h = (i: number, k: number) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const pick = <T,>(a: T[], i: number, k: number) => a[Math.floor(h(i, k) * a.length) % a.length];
const box = (w: number, hh: number, d: number, dy = 0) => { const g = new RoundedBoxGeometry(w, hh, d, 2, S * 0.08); g.translate(0, dy, 0); return g; };
// E09 v2: dodatki tłumu (kapelusz, czapka, szalik, torba, okulary), własne bryły
const EXTRA = ["hut", "muetze", "schal", "tasche", "brille"] as const;
const flat = (g: THREE.BufferGeometry, x = 0, y = 0, z = 0, rx = 0, rz = 0) => { const q = (g.index ? g.toNonIndexed() : g.clone()); q.rotateX(rx); q.rotateZ(rz); q.translate(x, y, z); const n = q.attributes.position.count; q.setAttribute("color", new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3)); for (const k of Object.keys(q.attributes)) if (!["position", "normal", "uv", "color"].includes(k)) q.deleteAttribute(k); return q; };
const extras = (): Record<string, THREE.BufferGeometry> => { const r = S * 0.62, cy = (a: number, b: number, hh: number, n = 24) => new THREE.CylinderGeometry(a, b, hh, n), to = (R: number, q: number, arc = Math.PI * 2) => new THREE.TorusGeometry(R, q, 8, 24, arc);
  return {
    hut: mergeGeometries([flat(cy(r * 1.75, r * 1.8, S * 0.07), 0, S * 0.5), flat(cy(r * 0.88, r * 1.04, S * 0.52), 0, S * 0.76), flat(to(r * 1.02, S * 0.05), 0, S * 0.57, 0, Math.PI / 2)])!,
    muetze: mergeGeometries([flat(new THREE.SphereGeometry(r * 1.16, 22, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), 0, S * 0.34), flat(to(r * 1.12, S * 0.1), 0, S * 0.36, 0, Math.PI / 2), flat(new THREE.SphereGeometry(S * 0.17, 12, 10), 0, S * 1.12)])!,
    schal: mergeGeometries([flat(to(S * 0.5, S * 0.17), 0, S * 1.05, 0, Math.PI / 2), flat(new RoundedBoxGeometry(S * 0.34, S * 1.05, S * 0.13, 2, S * 0.05), S * 0.32, S * 0.5, S * 0.58, 0, 0.08)])!,
    tasche: mergeGeometries([flat(new RoundedBoxGeometry(S * 0.34, S * 0.8, S * 0.95, 2, S * 0.09), S * 1.16, -S * 0.95, S * 0.1), flat(new THREE.BoxGeometry(S * 0.11, S * 2.55, S * 0.05), 0, 0, S * 0.53, 0, 0.72), flat(new THREE.BoxGeometry(S * 0.11, S * 2.55, S * 0.05), 0, 0, -S * 0.53, 0, 0.72)])!,
    brille: mergeGeometries([-1, 1].map((q) => flat(to(S * 0.19, S * 0.03), q * S * 0.22, S * 0.07, S * 0.66)).concat(flat(new THREE.BoxGeometry(S * 0.1, S * 0.03, S * 0.03), 0, S * 0.08, S * 0.67)))! }; };
/** co nosi osoba i (deterministycznie): kapelusz i czapka się wykluczają */
const traegt = (i: number, k: number) => { const q = h(i, 21); return k === 0 ? q < 0.24 : k === 1 ? q >= 0.24 && q < 0.46 : k === 2 ? h(i, 22) < 0.34 : k === 3 ? h(i, 23) < 0.3 : h(i, 24) < 0.22; };
let G: Record<string, THREE.BufferGeometry> | null = null;
/** E12+: te same części z Blendera (tools/blender/figur12.py, c_*), po jednej bryle na część */
let G12: Record<string, THREE.BufferGeometry> | null = null;
const geos12 = () => (G12 ??= { ...Object.fromEntries(["leg", "shoe", "torso", "arm", "hand", "head", "hair2", "back", ...EXTRA, "kappe", "schild"].map((n) => [n, form12("c_" + n)])), hair: form12("c_hair2"), lock: form12("c_hair"), face: getHead().faceGeo });
const geos = () => { if (figurDa()) return geos12(); if (!G) { const { headGeo, faceGeo } = getHead(), hr = S * 0.62;
  const hair: THREE.BufferGeometry = new THREE.SphereGeometry(hr * 1.09, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.5); hair.scale(1, 0.72, 1); hair.translate(0, S * 0.3, -S * 0.05);
  const back = new RoundedBoxGeometry(hr * 1.9, S * 1.1, S * 0.3, 2, S * 0.1); back.translate(0, -S * 0.05, -hr * 0.85);
  // v2: scalone detale (kolor wierzchołka × kolor osoby): kołnierz, kieszenie, ściągacze, palce, uszy, nos, sznurówki
  const part = (g0: THREE.BufferGeometry, x = 0, y = 0, z = 0, k = 1, rx = 0, sc: [number, number, number] = [1, 1, 1], rz = 0) => { const q = (g0.index ? g0.toNonIndexed() : g0.clone()); for (const a of Object.keys(q.attributes)) if (!["position", "normal", "uv"].includes(a)) q.deleteAttribute(a);
    q.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, 0, rz)), new THREE.Vector3(...sc))); q.setAttribute("color", new THREE.BufferAttribute(new Float32Array(q.attributes.position.count * 3).fill(k), 3)); return q; };
  const R = (w: number, hh: number, d: number, rr = 0.1) => new RoundedBoxGeometry(w * S, hh * S, d * S, 2, Math.min(rr, Math.min(w, hh, d) * 0.48) * S), cap = (rr: number, l: number) => new THREE.CapsuleGeometry(rr * S, l * S, 3, 8), sp = (rr: number) => new THREE.SphereGeometry(rr * S, 14, 10);
  const torso = mergeGeometries([part(R(1.94, 1.96, 0.98, 0.2)), part(new THREE.TorusGeometry(S * 0.44, S * 0.09, 8, 24), 0, S * 0.97, 0, 0.78, Math.PI / 2), part(R(2.0, 0.2, 1.03), 0, -S * 0.9, 0, 0.78), part(R(0.5, 0.46, 0.08), S * 0.5, S * 0.24, S * 0.5, 0.86), part(R(0.52, 0.12, 0.1), S * 0.5, S * 0.44, S * 0.51, 0.74), part(R(0.05, 1.7, 0.03), 0, 0, S * 0.5, 0.7)])!;
  const arm = mergeGeometries([part(sp(0.46), 0, 0, 0), part(R(0.86, 1.4, 0.86, 0.22), 0, -S * 0.5, 0), part(R(0.9, 0.2, 0.9), 0, -S * 1.1, 0, 0.78)])!;
  const hand = mergeGeometries([part(R(0.62, 0.42, 0.38, 0.13), 0, -S * 1.38, 0), ...[-1.5, -0.5, 0.5, 1.5].map((q) => part(cap(0.078, 0.18), q * S * 0.155, -S * 1.68, S * 0.03, 1, -0.3)), part(cap(0.088, 0.16), S * 0.33, -S * 1.42, S * 0.12, 1, -0.4, [1, 1, 1], 0.6)])!;
  const leg = mergeGeometries([part(R(0.92, 1.72, 0.92, 0.16), 0, -S * 0.88, 0), part(R(0.98, 0.16, 0.98), 0, -S * 1.6, 0, 0.8), part(R(0.03, 1.3, 0.95), S * 0.46, -S * 0.8, 0, 0.66)])!;
  const shoe = mergeGeometries([part(R(0.96, 0.1, 1.34), 0, -S * 1.95, S * 0.14, 1.3), part(R(0.9, 0.36, 0.9, 0.14), 0, -S * 1.74, -S * 0.06), part(sp(0.44), 0, -S * 1.88, S * 0.42, 0.95, 0, [1, 0.75, 0.95]), ...[0, 1, 2].map((i) => part(R(0.5, 0.05, 0.05), 0, -S * (1.5 + i * 0.075), S * (0.14 + i * 0.13), 1.5, 0.5))])!;
  const head = mergeGeometries([part(headGeo!), part(cap(0.34, 0.1), 0, -S * 0.66, 0, 0.93), part(sp(0.09), 0, -S * 0.1, S * 0.62, 0.96), ...[-1, 1].map((q) => part(sp(0.17), q * S * 0.64, -S * 0.02, 0, 0.95, 0, [0.42, 1, 0.8]))])!;
  const lock = haarG("combed", "#ffffff", 0.45).clone();
  G = { leg, shoe, torso, arm, hand, head, hair: part(hair), lock, back: part(back), face: faceGeo!, ...extras() }; }
  return G; };
/** policja: czapka z daszkiem i gwiazdą, przezroczysto-niebieska tarcza z białym pasem (kolor w wierzchołkach) */
let UG: { kappe: THREE.BufferGeometry; schild: THREE.BufferGeometry } | null = null;
const uniG = () => (UG ??= (() => { const f = (g: THREE.BufferGeometry, c: string, x = 0, y = 0, z = 0, rx = 0) => { const q = flat(g, x, y, z, rx), k = new THREE.Color(c), a = q.attributes.color as THREE.BufferAttribute; for (let i = 0; i < a.count; i++) a.setXYZ(i, k.r, k.g, k.b); return q; }, r = S * 0.62;
  return { kappe: mergeGeometries([f(new THREE.CylinderGeometry(r * 1.32, r * 1.1, S * 0.36, 24), "#1d2a4c", 0, S * 0.72, 0), f(new THREE.CylinderGeometry(r * 1.12, r * 1.1, S * 0.24, 24), "#10182e", 0, S * 0.48, 0), f(new THREE.CylinderGeometry(r * 0.95, r * 0.95, S * 0.06, 20), "#0d0f16", 0, S * 0.4, r * 0.55, 0.28), f(new THREE.OctahedronGeometry(S * 0.14, 0), "#ffd23f", 0, S * 0.66, r * 1.16)])!,
    schild: mergeGeometries([f(new RoundedBoxGeometry(S * 2.1, S * 3.1, S * 0.12, 2, S * 0.05), "#24344e", 0, -S * 0.3, S * 1.25), f(new RoundedBoxGeometry(S * 1.86, S * 2.86, S * 0.14, 2, S * 0.05), "#8fc4e8", 0, -S * 0.3, S * 1.26), f(new THREE.BoxGeometry(S * 1.86, S * 0.5, S * 0.16), "#ffffff", 0, -S * 0.2, S * 1.26), f(new THREE.BoxGeometry(S * 1.3, S * 0.16, S * 0.18), "#1f5fc4", 0, -S * 0.2, S * 1.26)])! }; })());
const FACES: Record<string, Face[]> = { dance: ["happy", "grin", "smile"], cheer: ["happy", "grin", "happy"], wave: ["happy", "smile", "grin"], sit: ["smug", "smile", "sad"], stand: ["smug", "smile", "sad"], phone: ["smug", "smile", "smug"], run: ["happy", "shock", "grin"], swim: ["happy", "grin", "smile"], stare: ["shock", "shock", "smug"] };

export const Crowd: React.FC<{ guys: Guy[]; mode?: Mode; t: number; beat?: number; faces?: Face[]; mouth?: number; kids?: boolean; /** E11: wszyscy ogoleni na łyso */ glatze?: boolean; /** E11: policja z czapką i tarczą */ uni?: boolean; /** E12: waga tańca 0..1, numer uderzenia, podskok */ tanz?: number; takt?: number; hop?: number }> = ({ tanz = 0, takt = 0, hop = 0, guys, mode = "stand", t, beat, faces, mouth, kids, glatze, uni }) => {
  const n = guys.length, fs = faces ?? FACES[mode], fkey = fs.join() + ":" + (mouth ?? "");
  const M = useMemo(() => {
    const g = geos(), std = () => new THREE.MeshStandardMaterial({ roughness: 0.6, vertexColors: true }), cloth = () => new THREE.MeshStandardMaterial({ roughness: 0.75, vertexColors: true, bumpMap: n <= 60 ? fabric("weave", 7) : null, bumpScale: 0.7 });
    const mk = (geo: THREE.BufferGeometry, k: number, col: (i: number) => string, cast = true) => { const m = new THREE.InstancedMesh(geo, geo === g.torso || geo === g.arm || geo === g.leg ? cloth() : std(), k); m.castShadow = cast; m.receiveShadow = true; m.frustumCulled = false; for (let i = 0; i < k; i++) m.setColorAt(i, new THREE.Color(col(i))); return m; };
    const sk = (i: number) => pick(SKIN, i, 1), sh = (i: number) => (uni ? "#2b4a86" : pick(SHIRT, i, 2)), pa = (i: number) => (uni ? "#1d2a4c" : pick(PANTS, i, 3)), ha = (i: number) => pick(HAIR, i, 4), half = (f: (i: number) => string) => (i: number) => f(i >> 1);
    const face = [0, 1, 2].map(() => { const m = new THREE.InstancedMesh(g.face, new THREE.MeshStandardMaterial({ transparent: true, roughness: 0.5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), n); m.frustumCulled = false; return m; });
    const U = !uni ? null : figurDa() ? { kappe: g.kappe, schild: g.schild } : uniG(), pol = U ? [mk(U.kappe, n, () => "#ffffff"), mk(U.schild, n, () => "#ffffff")] : [];
    return { pol, leg: mk(g.leg, n * 2, half(pa)), shoe: mk(g.shoe, n * 2, half((i) => h(i, 6) > 0.5 ? "#f2f2f2" : "#2b2b2b"), false), torso: mk(g.torso, n, sh), arm: mk(g.arm, n * 2, half(sh)), hand: mk(g.hand, n * 2, half(sk), false), head: mk(g.head, n, sk), hair: mk(n <= 60 ? g.lock : g.hair, n, ha), back: mk(g.back, n, ha), face, extra: EXTRA.map((e, k) => mk(g[e], n, (i) => k === 4 ? "#2a2a30" : k === 3 ? pick(["#7a4a26", "#a8703a", "#3f5a46"], i, 25) : pick(["#e8c987", "#2f6f8f", "#f2efe6", "#4a7a4a", "#d9862e", "#6b4a8c"], i, 26 + k))) };
  }, [n, !!uni]);
  useMemo(() => { M.face.forEach((m, k) => { const mat = m.material as THREE.MeshStandardMaterial; mat.map = face7(fs[k % fs.length], { lvl: mouth, eye: ["#5a3b22", "#3f6fa8", "#3f7a4a"][k] }); mat.needsUpdate = true; }); }, [M, fkey]);
  // macierze liczone w renderze (deterministycznie z t)
  const R = new THREE.Matrix4(), B = new THREE.Matrix4(), L = new THREE.Matrix4(), O = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), E = new THREE.Euler(), Z = new THREE.Matrix4().makeScale(0, 0, 0), one = new THREE.Vector3(1, 1, 1);
  const loc = (x: number, y: number, z: number, rx = 0, ry = 0, rz = 0) => L.compose(P.set(x, y, z), Q.setFromEuler(E.set(rx, ry, rz)), one);
  const cnt = [0, 0, 0];
  const uhr = t;
  guys.forEach((g, i) => {
    const t = g.zeit ?? uhr;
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
    let dreh = 0; if (tanz > 0) { const z = tanz12(takt + (d - 0.5) * 0.12, (i * 5 + 1) % 8), k = tanz, L = (a: number, b: number) => a + (b - a) * k; la = L(la, z.l[0]); ra = L(ra, z.r[0]); lz = L(lz, z.l[1]); rz2 = L(rz2, z.r[1]); rz = L(rz, z.tw[2] * 0.9); y = L(y, 0.05 * (0.5 - 0.5 * Math.cos(2 * Math.PI * takt)) + hop); hx = L(hx, z.kopf[0]); hy = L(hy, z.kopf[1]); sw = L(sw, Math.sin(Math.PI * takt) * 0.16); lean = L(lean, z.tw[0] * 0.7); dreh = z.tw[1] * k * 0.8; }
    lean += g.kipp ?? 0; hy += g.kopf ?? 0;
    R.compose(P.set(g.p[0], g.p[1] + y * s, g.p[2]), Q.setFromEuler(E.set(0, g.r + dreh, rz)), one.setScalar(s)); one.setScalar(1);
    B.copy(R).multiply(loc(0, 0, 0, lean));
    const put = (im: THREE.InstancedMesh, k: number, l: THREE.Matrix4) => { O.multiplyMatrices(B, l); im.setMatrixAt(k, O); };
    [-1, 1].forEach((sx, k) => {
      const lm = loc(sx * S * 0.5, S * 2, 0, leg + sx * sw); put(M.leg, i * 2 + k, lm); if (m === "sit") M.shoe.setMatrixAt(i * 2 + k, Z); else put(M.shoe, i * 2 + k, lm);
      const am = loc(sx * S * 1.5, S * 3.75, 0, k ? la : ra, 0, sx * (k ? lz : rz2)); put(M.arm, i * 2 + k, am); put(M.hand, i * 2 + k, am);
    });
    put(M.torso, i, loc(0, S * 3, 0));
    /* kopia: loc() zwraca wspólną macierz, szalik/torba/tarcza nadpisywały ją i twarz lądowała na brzuchu */ const hm = loc(0, S * 4.62, 0, hx, hy).clone(); put(M.head, i, hm); if (glatze) M.hair.setMatrixAt(i, Z); else put(M.hair, i, hm); if (uni) { put(M.pol[0], i, hm); put(M.pol[1], i, loc(0, S * 3, 0)); }
    if (h(i, 5) > 0.6 && !glatze && !uni) put(M.back, i, hm); else M.back.setMatrixAt(i, Z);
    M.extra.forEach((im, k) => { if (traegt(i, k) && !uni && !(glatze && k < 2)) put(im, i, k === 2 || k === 3 ? loc(0, S * 3, 0) : hm); else im.setMatrixAt(i, Z); });
    const fk = i % 3; put(M.face[fk], cnt[fk]++, hm);
  });
  M.face.forEach((m, k) => { m.count = cnt[k]; });
  [M.leg, M.shoe, M.torso, M.arm, M.hand, M.head, M.hair, M.back, ...M.extra, ...M.pol, ...M.face].forEach((m) => { m.instanceMatrix.needsUpdate = true; });
  return <>{[M.leg, M.shoe, M.torso, M.arm, M.hand, M.head, M.hair, M.back, ...M.extra, ...M.pol, ...M.face].map((m, k) => <primitive key={k} object={m} />)}</>;
};
/** n osób w prostokącie [x0..x1]×[z0..z1], siatka z rozrzutem; r = kierunek patrzenia */
export const block = (n: number, x0: number, x1: number, z0: number, z1: number, r: number | ((x: number, z: number) => number), y = 0, m?: Mode): Guy[] => {
  const w = x1 - x0, d = Math.abs(z1 - z0), cols = Math.max(1, Math.round(Math.sqrt(n * w / d))), rows = Math.ceil(n / cols);
  return [...Array(n)].map((_, i) => { const x = x0 + ((i % cols) + 0.5 + (h(i, 11) - 0.5) * 0.55) * w / cols, z = z0 + (Math.floor(i / cols) + 0.5 + (h(i, 12) - 0.5) * 0.55) * (z1 - z0) / rows; return { p: [x, y, z] as [number, number, number], r: (typeof r === "function" ? r(x, z) : r) + (h(i, 13) - 0.5) * 0.5, m }; });
};
