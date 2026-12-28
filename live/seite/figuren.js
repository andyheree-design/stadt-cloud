// Postacie: części c_*.glb z Blendera, jedna bryła na część (InstancedMesh). S = moduł postaci jak w Crowd.tsx.
import * as THREE from "three";
const S = 0.2, h = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const HAUT = ["#f3c19b", "#e0a477", "#c68350", "#8d5a34", "#ffd3b0"], HEMD = ["#ff3b3b", "#ffb300", "#19b45a", "#1e88ff", "#a63dff", "#ff5fa8", "#00b8c4", "#ff7a1a"], HOSE = ["#24406e", "#33363f", "#5b4636", "#2b6b5a"], HAAR = ["#3a2216", "#17130f", "#a8652a", "#e0b04a", "#7a2f1c"];
const TEILE = { leg: 2, shoe: 2, torso: 1, arm: 2, hand: 2, head: 1, hair: 1, hair2: 1, hut: 1, muetze: 1, brille: 1, schal: 1, kappe: 1 };
/** Gesichter als Textur: 0 froh, 1 staunt, 2 redet, 3 ernst, 4 schläft */
function gesicht(art, bart = false) { const c = document.createElement("canvas"); c.width = c.height = 256; const g = c.getContext("2d"); g.lineCap = "round";
  for (const s of [-1, 1]) { const x = 128 + s * 50; if (art === 4) { g.strokeStyle = "#20140e"; g.lineWidth = 9; g.beginPath(); g.arc(x, 92, 24, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); } else { g.fillStyle = "#fff"; g.strokeStyle = "#20140e"; g.lineWidth = 5; g.beginPath(); g.ellipse(x, 98, 29, art === 1 ? 40 : 34, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = "#4a2d1a"; g.beginPath(); g.arc(x - s * 5, 101, 16, 0, 7); g.fill(); g.fillStyle = "#0d0805"; g.beginPath(); g.arc(x - s * 5, 101, 9, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(x - s * 5 + 6, 94, 5.5, 0, 7); g.fill(); }
    g.strokeStyle = bart ? "#d9d9d9" : "#3a2216"; g.lineWidth = 13; g.beginPath(); const y = bart ? 60 : art === 1 ? 36 : 48, k = bart ? -13 : art === 3 ? 12 : -6; g.moveTo(x - s * 24, y + k); g.lineTo(x + s * 24, y - k * 0.4); g.stroke(); }
  if (bart) { g.fillStyle = "#e9e9e9"; g.beginPath(); g.ellipse(100, 160, 42, 17, -0.18, 0, 7); g.ellipse(156, 160, 42, 17, 0.18, 0, 7); g.fill(); }
  g.fillStyle = "#6d1418"; g.strokeStyle = "#20140e"; g.lineWidth = 5; g.beginPath(); if (art === 0) { g.moveTo(82, 158); g.quadraticCurveTo(128, 172, 174, 158); g.quadraticCurveTo(164, 222, 128, 222); g.quadraticCurveTo(92, 222, 82, 158); g.fill(); g.stroke(); g.fillStyle = "#fff"; g.fillRect(98, 165, 60, 13); } else if (art === 1 || art === 2) { g.ellipse(128, 194, art === 1 ? 23 : 32, art === 1 ? 31 : 22, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = "#e8626a"; g.beginPath(); g.ellipse(128, 206, 17, 9, 0, 0, 7); g.fill(); } else { g.lineWidth = 9; g.moveTo(100, 194); g.lineTo(156, 194); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
/** ruch: t w s, b = uderzenie (float), i = osoba → {y, rx, ry, rz, la, ra, lz, rz2, sw, hx, hy, s, x} */
export function pose(art, t, b, i) { const p = { x: 0, y: 0, rx: 0, ry: 0, rz: 0, la: 0, ra: 0, lz: 0.08, rz2: 0.08, sw: 0, hx: 0, hy: 0, s: 1, g: 0 }, f = b * Math.PI, a = Math.sin(f), hop = Math.abs(a), d = h(i, 7), tt = t + d * 7;
  switch (art) {
    case "tanz": { const v = (i + Math.floor(b / 8)) % 4; p.y = hop * 0.13; p.rz = a * 0.15; p.sw = a * 0.45; if (v === 0) { p.la = p.ra = -2.7 + a * 0.4; } else if (v === 1) { p.ra = -1.7 - a * 1.2; p.la = -1.7 + a * 1.2; } else if (v === 2) { p.ry = a * 0.7; p.la = -1.3; p.ra = -1.3; p.lz = p.rz2 = 0.9 + a * 0.3; } else { p.ra = -2.9; p.la = -0.4; p.rz2 = a * 0.5; p.hx = hop * 0.25; } break; }
    case "huss": p.y = hop * 0.16; p.ra = p.la = -1.5 - hop * 1.2; p.lz = p.rz2 = 0.35; p.hx = -hop * 0.2; p.sw = a * 0.35; p.g = 2; break;
    case "huepfen": p.y = hop * 0.42; p.la = p.ra = -0.5 - hop * 1.7; p.lz = p.rz2 = 0.5; p.sw = hop * 0.35; break;
    case "drehen": p.ry = tt * 6.5; p.lz = p.rz2 = 1.35; p.y = hop * 0.05; p.g = 1; break;
    case "rennen": { const q = Math.sin(tt * 15); p.x = Math.sin(tt * 1.6) * 0.5; p.ry = Math.cos(tt * 1.6) > 0 ? 1.2 : -1.2; p.sw = q * 0.95; p.la = q * 1.2; p.ra = -q * 1.2; p.y = Math.abs(q) * 0.1; p.rx = 0.18; p.g = 1; break; }
    case "rueckwaerts": { const q = Math.sin(tt * 8); p.ry = Math.PI + Math.sin(tt) * 0.35; p.sw = q * 0.6; p.la = q * 0.7; p.ra = -q * 0.7; p.y = Math.abs(q) * 0.06; break; }
    case "hoch": p.la = p.ra = -2.9 + Math.sin(tt * 9) * 0.16; p.lz = p.rz2 = 0.25; p.g = 1; p.hy = Math.sin(tt * 2) * 0.4; p.y = hop * 0.05; break;
    case "still": { const v = i % 3; p.la = v ? -2.6 : -0.4; p.ra = v === 1 ? -1.5 : -2.2; p.rz = v === 2 ? 0.18 : -0.1; p.sw = v === 2 ? 0.6 : 0.2; p.hy = Math.sin(tt * 0.7) > 0.93 ? 0.5 : 0; p.g = 1; break; }
    case "schlafen": p.rx = 0.12; p.hx = 0.42 + Math.sin(tt * 1.5) * 0.12; p.rz = Math.sin(tt * 1.2) * 0.13; p.y = Math.sin(tt * 1.5) * 0.02; p.g = 4; p.la = -0.15; break;
    case "winken": p.ra = -2.8; p.rz2 = 0.25 + Math.sin(tt * 11) * 0.45; p.hy = Math.sin(tt * 1.4) * 0.45; p.y = hop * 0.05; break;
    case "verbeugen": { const q = Math.max(0, a); p.rx = q * 0.85; p.la = p.ra = -q * 1.3; break; }
    case "klein": p.s = 0.52; p.y = hop * 0.2; p.la = p.ra = -2.7 + a * 0.3; p.g = 1; break;
    case "gross": p.s = 1.45; p.rz = a * 0.09; p.sw = a * 0.35; p.la = a * 0.5; p.ra = -a * 0.5; p.y = hop * 0.04; break;
    case "jubel": p.y = hop * 0.28; p.la = p.ra = -2.8 + Math.sin(tt * 11) * 0.25; p.lz = p.rz2 = 0.3; p.sw = a * 0.3; break;
    case "waage": p.la = -1.45 + a * 0.5; p.ra = -1.45 - a * 0.5; p.lz = p.rz2 = 0.2; p.rz = a * 0.08; p.hy = a * 0.2; p.g = 2; break;
    case "zittern": p.x = Math.sin(tt * 47) * 0.018; p.la = p.ra = -1.25 + Math.sin(tt * 40) * 0.05; p.lz = p.rz2 = -0.35; p.hx = 0.15; p.g = 3; break;
    case "ernst": p.hy = Math.sin(tt * 1.1) * 0.5; p.la = p.ra = -1.1; p.lz = p.rz2 = -0.5; p.g = 3; p.y = Math.sin(tt * 3) * 0.012; break;
    case "suchen": { const q = Math.sin(tt * 3); p.ry = Math.sin(tt * 1.1) * 0.9; p.rx = 0.22; p.hx = 0.25; p.hy = q * 0.5; p.ra = -2.1; p.rz2 = -0.5; p.la = -0.6 + q * 0.4; p.sw = Math.sin(tt * 7) * 0.3; p.g = 1; break; }
    case "reden": p.ra = -1.3 + Math.sin(tt * 6) * 0.5; p.la = -0.5 + Math.sin(tt * 4.3) * 0.4; p.rz = Math.sin(tt * 3) * 0.05; p.hx = Math.sin(tt * 9) * 0.07; p.hy = Math.sin(tt * 2.1) * 0.2; p.g = 2; break;
    default: p.hy = Math.sin(tt * 0.9) * 0.35; p.rz = Math.sin(tt * 2.4) * 0.03; p.la = Math.sin(tt * 1.4) * 0.12; p.ra = -p.la; p.y = hop * 0.025; }
  return p; }
/** Światło liczone na wierzchołkach (te same wartości co licht() w app.js): bez karty graficznej dużo taniej niż na pikselach. bild = tekstura twarzy. */
const lin = (c, k) => { const q = new THREE.Color(c); return new THREE.Vector3(q.r, q.g, q.b).multiplyScalar(k / Math.PI); };
export const matLicht = (bild = null) => new THREE.ShaderMaterial({ vertexColors: !bild, transparent: !!bild, depthWrite: !bild, uniforms: { oben: { value: lin("#dff0ff", 2) }, unten: { value: lin("#b98d62", 2) }, sonne: { value: lin("#fff0cf", 2.5) }, wo: { value: new THREE.Vector3(5, 9, 8).normalize() }, bild: { value: bild } },
  vertexShader: `uniform vec3 oben, unten, sonne, wo; varying vec3 vF; varying vec2 vU; vec3 srgb(vec3 c) { return mix(1.055 * pow(c, vec3(0.41666)) - 0.055, c * 12.92, vec3(lessThanEqual(c, vec3(0.0031308)))); }
    void main() { mat4 m = modelMatrix;
    #ifdef USE_INSTANCING
      m = m * instanceMatrix;
    #endif
    vec3 n = normalize(mat3(m) * normal), l = mix(unten, oben, 0.5 * n.y + 0.5) + sonne * max(dot(n, wo), 0.0); vU = uv;
    #ifdef USE_COLOR
      l *= color.rgb; // .rgb: pełne modele mają kolor RGBA, bez tego shader się nie kompilował i postacie znikały (28.12)
    #endif
    #ifdef USE_INSTANCING_COLOR
      l *= instanceColor;
    #endif
    vF = srgb(clamp(l, 0.0, 1.0)); gl_Position = projectionMatrix * viewMatrix * m * vec4(position, 1.0); }`,
  fragmentShader: bild ? "uniform sampler2D bild; varying vec3 vF; varying vec2 vU; void main() { vec4 t = texture2D(bild, vU); gl_FragColor = vec4(t.rgb * vF, t.a); }" : "varying vec3 vF; void main() { gl_FragColor = vec4(vF, 1.0); }" });
/** lżejsze bryły dla tłumu, policzone wcześniej przez bau_leicht.mjs */
const leicht = async (datei) => Object.fromEntries(Object.entries(await fetch(datei).then((q) => q.json())).map(([n, d]) => { const g = new THREE.BufferGeometry(), f = (k, x) => g.setAttribute(k, new THREE.Float32BufferAttribute(x, 3)); f("position", d.p); f("normal", d.n); f("color", d.c); g.setIndex(d.i); return [n, g]; }));
export async function figuren(lade, N, tief = null, altLicht = false) { const G = tief ? await leicht(tief) : {}; if (!tief) await Promise.all(Object.keys(TEILE).map(async (n) => { G[n] = (await lade("f12/c_" + n))[0].geometry; }));
  const grp = new THREE.Group(), M = {}, mat = altLicht ? new THREE.MeshLambertMaterial({ vertexColors: true }) : matLicht(), matBild = (a, bart) => { const t = gesicht(a, bart); if (altLicht) return new THREE.MeshLambertMaterial({ map: t, transparent: true, depthWrite: false }); t.colorSpace = THREE.NoColorSpace; return matLicht(t); };
  for (const [n, k] of Object.entries(TEILE)) { const m = (M[n] = new THREE.InstancedMesh(G[n], mat, N * k)); m.frustumCulled = false; for (let i = 0; i < N * k; i++) m.setColorAt(i, new THREE.Color("#fff")); grp.add(m); }
  // twarz: łata przed głową, lekko wygięta
  const fg = new THREE.PlaneGeometry(0.235, 0.235, 6, 1); { const p = fg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, 0.147 - p.getX(i) ** 2 * 1.3); fg.computeVertexNormals(); }
  const F = [0, 1, 2, 3, 4].map((a) => { const m = new THREE.InstancedMesh(fg, matBild(a), N); m.frustumCulled = false; m.renderOrder = 2; grp.add(m); return m; });
  const B = [0, 2].map((a) => { const m = new THREE.Mesh(fg, matBild(a, true)); m.matrixAutoUpdate = false; m.renderOrder = 2; m.visible = false; grp.add(m); return m; });
  const sc = document.createElement("canvas"); sc.width = sc.height = 64; { const g = sc.getContext("2d"), v = g.createRadialGradient(32, 32, 4, 32, 32, 31); v.addColorStop(0, "rgba(20,24,50,.5)"); v.addColorStop(1, "rgba(20,24,50,0)"); g.fillStyle = v; g.fillRect(0, 0, 64, 64); }
  const sg = new THREE.PlaneGeometry(0.95, 0.7); sg.rotateX(-Math.PI / 2); const schatten = new THREE.InstancedMesh(sg, new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false }), N); schatten.frustumCulled = false; schatten.renderOrder = 1; grp.add(schatten);
  const R = new THREE.Matrix4(), L = new THREE.Matrix4(), O = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3();
  const loc = (x, y, z, rx = 0, ry = 0, rz = 0) => L.compose(P.set(x, y, z), Q.setFromEuler(E.set(rx, ry, rz)), V.set(1, 1, 1));
  const farbe = (g) => { const k = g.seed; return g.gold ? Object.fromEntries(["haut", "hemd", "hose", "haar", "schuh", "deko"].map((x) => [x, "#ffc21c"])) : { haut: HAUT[Math.floor(h(k, 1) * 5)], hemd: g.hemd ?? HEMD[Math.floor(h(k, 2) * 8)], hose: HOSE[Math.floor(h(k, 3) * 4)], haar: HAAR[Math.floor(h(k, 4) * 5)], schuh: h(k, 6) > 0.5 ? "#ffffff" : "#ff5a4d", deko: HEMD[Math.floor(h(k, 9) * 8)] }; };
  // tylko widoczne części: licznik na część zamiast pustych miejsc (28.12: niewidoczne czapki i włosy to była połowa trójkątów)
  const FC = new Map(), fc = (x) => { let q = FC.get(x); if (!q) FC.set(x, (q = new THREE.Color(x))); return q; }, alle = [...Object.values(M), ...F, schatten];
  /** leute[i] = {x,y,z,r,s,seed,art,hut,chef(Fahrer),gold,t0} albo null */
  return { grp, N, zeichne(leute, t, b, mund) { B[0].visible = B[1].visible = false; for (const m of alle) m.count = 0;
    for (let i = 0; i < N; i++) { const g = leute[i]; if (!g) continue; const f = (g.farben ??= farbe(g)), FT = { torso: f.hemd, arm: f.hemd, leg: f.hose, shoe: f.schuh, head: f.haut, hand: f.haut, hair: f.haar, hair2: f.haar, hut: f.deko, muetze: f.deko, schal: f.deko, brille: g.gold ? "#ffc21c" : "#22222a", kappe: "#fff" };
      const p = pose(g.gold === true ? "still" : g.art, t, b + h(g.seed, 11) * 0.08, g.seed), s = (g.s ?? 1) * p.s; R.compose(P.set(g.x + p.x, (g.y ?? 0) + p.y * (g.s ?? 1), g.z), Q.setFromEuler(E.set(p.rx, (g.r ?? 0) + p.ry, p.rz)), V.set(s, s, s));
      const put = (n, l) => { const m = M[n], k = m.count++; m.setMatrixAt(k, O.multiplyMatrices(R, l)); m.setColorAt(k, fc(FT[n])); };
      [-1, 1].forEach((x, k) => { const l = loc(x * S * 0.5, S * 2, 0, x * p.sw); put("leg", l); put("shoe", l); const a = loc(x * S * 1.5, S * 3.75, 0, k ? p.la : p.ra, 0, x * (k ? p.lz : p.rz2)); put("arm", a); put("hand", a); });
      put("torso", loc(0, S * 3, 0)); if (g.hut === 3) put("schal", L);
      const hm = loc(0, S * 4.62, 0, p.hx, p.hy).clone(), an = { hair: !g.fahrer && g.hut !== 1 && g.hut !== 2 && h(g.seed, 5) <= 0.5, hair2: !g.fahrer && g.hut !== 1 && g.hut !== 2 && h(g.seed, 5) > 0.5, hut: g.hut === 1, muetze: g.hut === 2, brille: g.hut === 4, kappe: !!g.fahrer }; put("head", hm); for (const n in an) if (an[n]) put(n, hm);
      const fa = g.gold === true ? 3 : g.redet && mund ? 2 : p.g; if (!g.fahrer) F[fa].setMatrixAt(F[fa].count++, O.multiplyMatrices(R, hm)); if (g.fahrer) { const m = B[mund ? 1 : 0]; m.visible = true; m.matrix.multiplyMatrices(R, hm); m.matrixWorldNeedsUpdate = true; }
      schatten.setMatrixAt(schatten.count++, O.compose(P.set(g.x + p.x, (g.y ?? 0) + 0.012, g.z), Q.identity(), V.setScalar(s * (1 - Math.min(0.5, p.y))))); }
    for (const m of alle) { m.visible = m.count > 0; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } } }; }
