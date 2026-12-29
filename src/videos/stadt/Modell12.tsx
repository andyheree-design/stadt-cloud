// E12+: modele z Blendera (tools/blender/modelle12.py → public/stadt/m12/*.glb). Nazwa materiału = wykończenie, kolor i cień siedzą w wierzchołkach.
// Ładowane raz przed pierwszą klatką (ladeModelle w StadtE12 i Modelle). W testach node (stopy, kadr) nic się nie ładuje: Modell12 rysuje wtedy nic.
import React from "react";
import * as THREE from "three";
import { staticFile } from "remotion";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { V3 } from "./Hase9";
import { MAT } from "./Welt9";
import { pbr } from "./Pbr11";

export const INHALT12 = ["buecher", "pflanze", "globus", "kiste", "vasen", "akten", "topf", "pokal", "teddy"] as const;
export const RAHMEN12 = ["32", "22", "23", "11", "43"] as const;
export const NAMEN12 = ["mutter", "schrauber", "futter", "glas", "megafon", "auto", "roller", "laterne", "baum", "tisch", "teddy", "pflanze", "haken", "hydrant", "board", "bank", "tonne", "kuebel", "kasten", "boombox", "membran", "disko", ...RAHMEN12.map((n) => "rahmen" + n), ...INHALT12.map((n) => "in_" + n)] as string[];
/** cały świat z Blendera (tools/blender/welt12.py → public/stadt/w12) */
export const WELT12 = ["pizza", "nudeln", "pult", "tor", "rasen", "tribuene", "nasenloch", "strasse13", "piste", "ski", "stock", "cola", "wasser", "koffer", "tropfen", "tuch", "fahne", "nest", "schirm", "nasenplatz", "hand13", "ort_strand", "ort_kirmes", "ort_schulhof", "ort_dach", "ort_garten", "ort_brett", "wz_boden", "wz_decke", "schein", "traene", "scholle", "wz_wand", "wz_schrank", "wz_lampe", "anzeige", "truemmer", "stadion", "hai", "haikiefer", "doener", "handy", "sessel", "strick", "schal", "wolle", "mikro", "alarm", "stueck", "lafette", "kanonenrohr", "geldberg", "katze", "katzekopf", "zunge", "schwanz", "pfote", "taube0", "taube1", "taubenbein", "fluegel", "fluegel_zu", "flasche0", "flasche1", "flasche2", "becher", "spielball", "konfetti0", "konfetti1", "glied", "gurt", "zettel0", "zettel1", "glasmutter", "glascent", "marke", "barbier", "barbierspirale", "zeiger", "turm", "klasse", "werkstatt", "werkbank", "lampe", "uhr", "wolke0", "wolke1", "wolke2", "zeppelin", "schraube", "ballon0", "ballon1", "ballon2", "bus", "riesenrad", "gondel", "panorama", "lampion", "gully", "strasse0", "strasse1", "stand0", "stand1", "stand2", "cafe", "fahrrad", "briefkasten", "saeule", "kegel", "balkon0", "balkon1", "balkon2", "balkon3", ...["spaeti", "baecker", "nagel", "blumen", "handy", "barber", "gym", "fahrschule", "wohn1", "wohn2", "wohn3", "wohn4"].map((n) => "haus_" + n)];
/** części postaci (tools/blender/figur12.py → public/stadt/f12); kolor kanału nadaje film */
export const BEN14 = ["ben_torso", "ben_oberarm", "ben_unterarm", "ben_uhr", "ben_hand0", "ben_hand1", "ben_bein_o", "ben_bein_u", "ben_sitz", "ben_schuh", "ben_haar", "ben_kopf"] as const;
export const FIGUR12 = [...BEN14, "hand0", "hand1", "oberarm", "oberarm_kurz", "oberarm_haut", "unterarm", "unterarm_fein", "unterarm_haut", "bein_o", "bein_u", "bein_sitz", "schuh", "schuh_fein", ...["tee", "stripes", "blouse", "apron", "hoodie", "suit", "uniform", "cardigan", "tank"].map((n) => "t_" + n), "rucksack", "kopf", "hals", ...["messy", "combed", "tail", "bun", "under", "kahl", "buzz"].map((n) => "h_" + n), "m_cap", "m_beanie", "m_dienst", "m_zylinder", "m_koch", "brille", "kette", "perlen", "schnauzer", "armbanduhr", ...["torso", "arm", "hand", "leg", "shoe", "head", "hair", "hair2", "back", "hut", "muetze", "schal", "tasche", "brille", "kappe", "schild"].map((n) => "c_" + n)];
type Teil = { m: string; g: THREE.BufferGeometry };
const M = new Map<string, Teil[]>();
let P: Promise<void> | null = null;
export const ladeModelle = () => (P ??= Promise.all([...NAMEN12, ...WELT12, ...FIGUR12].map(async (n) => { const q = await new GLTFLoader().loadAsync(staticFile(`stadt/${FIGUR12.includes(n) ? "f12" : WELT12.includes(n) ? "w12" : "m12"}/${n}.glb`)), T: Teil[] = []; q.scene.updateMatrixWorld(true); q.scene.traverse((o) => { const e = o as THREE.Mesh; if (!e.isMesh) return; const g = e.geometry.clone().applyMatrix4(e.matrixWorld); if (!g.attributes.color) throw new Error(`${n}: brak kolorów wierzchołków`); T.push({ m: (e.material as THREE.Material).name, g }); }); if (!T.length) throw new Error("pusty model " + n); M.set(n, T); })).then(() => undefined));

const C = new Map<string, THREE.Material>();
const S = THREE.MeshStandardMaterial, F = THREE.MeshPhysicalMaterial, relief = (rep: number, tief: number) => { const { normalMap } = pbr("plastered_wall", rep, rep, { farbe: false }); return { normalMap, normalScale: new THREE.Vector2(tief, tief) }; }, stoffR = (rep: number, tief: number) => { const { normalMap } = pbr("fabric_leather_02", rep, rep, { farbe: false }); return { normalMap, normalScale: new THREE.Vector2(tief, tief) }; };
/** wykończenia; farbe mnoży tylko lakier (biały w Blenderze = kolor nadaje film) */
const MATERIAL: Record<string, (c: string) => THREE.Material> = {
  lack: (c) => new F({ color: c, vertexColors: true, roughness: 0.34, clearcoat: 1, clearcoatRoughness: 0.08 }),
  chrom: () => new S({ vertexColors: true, metalness: 0.92, roughness: 0.16, emissive: "#5a6a86", emissiveIntensity: 0.16 }),
  metall: () => new S({ vertexColors: true, metalness: 0.75, roughness: 0.32 }),
  holz: () => new S({ vertexColors: true, map: (MAT.holz() as THREE.MeshStandardMaterial).map, ...pbr("brown_planks_03", 0.8, 0.8, { farbe: false, tief: 0.8 }) }),
  glas: () => new F({ vertexColors: true, transparent: true, opacity: 0.3, roughness: 0.04, clearcoat: 1, depthWrite: false, side: THREE.DoubleSide }),
  scheibe: () => new F({ vertexColors: true, transparent: true, opacity: 0.62, roughness: 0.05, clearcoat: 1 }),
  wolke: () => new S({ vertexColors: true, roughness: 1, emissive: "#b4dcff", emissiveIntensity: 0.5, fog: false }),
  putz: () => new S({ vertexColors: true, roughness: 0.94, ...relief(0.45, 1.1) }),
  backstein: () => new S({ vertexColors: true, ...pbr("red_brick_03", 0.55, 0.55, { farbe: false, tief: 1.6 }) }),
  ziegel: () => new S({ vertexColors: true, roughness: 0.78, ...relief(1.6, 0.5) }),
  stein: () => new S({ vertexColors: true, roughness: 0.88, ...relief(0.9, 0.9) }),
  lackholz: () => new F({ vertexColors: true, roughness: 0.45, clearcoat: 0.35, clearcoatRoughness: 0.3 }),
  markise: () => new S({ vertexColors: true, roughness: 0.85, side: THREE.DoubleSide, ...stoffR(4, 0.5) }),
  scheibe2: () => new F({ vertexColors: true, transparent: true, opacity: 0.16, roughness: 0.03, clearcoat: 1, depthWrite: false }),
  leucht: () => new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }),
  blatt: () => new S({ vertexColors: true, roughness: 0.62, side: THREE.DoubleSide }),
  stoff: () => new S({ vertexColors: true, roughness: 0.92, ...stoffR(5, 0.8) }),
  fell: () => new F({ vertexColors: true, roughness: 1, sheen: 1, sheenRoughness: 0.5, sheenColor: new THREE.Color("#ffd9a8"), ...stoffR(9, 1.6) }),
  papier: () => new S({ vertexColors: true, roughness: 0.78 }),
  karton: () => new S({ vertexColors: true, roughness: 0.88, ...relief(3, 0.3) }),
  gummi: () => new S({ vertexColors: true, roughness: 0.82 }),
  ton: () => new S({ vertexColors: true, roughness: 0.8, ...relief(2, 0.6) }),
  keramik: () => new F({ vertexColors: true, roughness: 0.25, clearcoat: 0.8, clearcoatRoughness: 0.1 }),
  rinde: () => new S({ vertexColors: true, roughness: 0.95, ...relief(1.2, 2) }),
  plastik: () => new S({ vertexColors: true, roughness: 0.42 }) };
export const material12 = (m: string, farbe = "#ffffff") => { const k = m + (m === "lack" ? farbe : ""); let x = C.get(k); if (!x) { if (!MATERIAL[m]) throw new Error("nieznane wykończenie " + m); C.set(k, (x = MATERIAL[m](farbe))); } return x; };
/** model stoi na y = 0, przód +z (auto i hulajnoga: przód +x) */
export const Modell12: React.FC<{ n: string; p?: V3; r?: V3 | number; s?: number | V3; farbe?: string }> = ({ n, p = [0, 0, 0], r = 0, s = 1, farbe }) => <group position={p} rotation={typeof r === "number" ? [0, r, 0] : r} scale={s}>{(M.get(n) ?? []).map((q, i) => { const durch = q.m === "glas" || q.m.startsWith("scheibe") || q.m === "leucht"; return <mesh key={i} geometry={q.g} material={material12(q.m, farbe)} castShadow={!durch} receiveShadow={!durch} renderOrder={q.m === "glas" ? 2 : 0} />; })}</group>;
/** sama bryła (pierwszy materiał) do Schwarm; w testach node pusta */
const leer = new THREE.BufferGeometry();
export const form12 = (n: string) => M.get(n)?.[0].g ?? leer;

// ───────── postacie: kanał koloru = nazwa materiału ─────────
export type Kanal = "haut" | "stoff1" | "stoff2" | "hose" | "schuh" | "sohle" | "haar" | "hut1" | "hut2" | "guertel" | "fassung";
const FEST: Record<string, () => THREE.Material> = {
  gold: () => new S({ color: "#f0c040", vertexColors: true, metalness: 0.9, roughness: 0.24, emissive: "#6a4a08", emissiveIntensity: 0.25 }),
  weiss: () => new S({ vertexColors: true, roughness: 0.75 }), schwarz: () => new F({ color: "#14161e", vertexColors: true, roughness: 0.35, clearcoat: 0.6 }), perle: () => new F({ color: "#fbf6ea", vertexColors: true, roughness: 0.15, clearcoat: 1 }) };
const figurMat = (m: string, c?: string) => { if (FEST[m]) { let x = C.get("f_" + m); if (!x) C.set("f_" + m, (x = FEST[m]())); return x; } if (MATERIAL[m]) return material12(m); const k = "f_" + m + c; let x = C.get(k); if (!x) { const b = { color: c ?? "#ff00ff", vertexColors: true };
  C.set(k, (x = m === "haut" ? new F({ ...b, roughness: 0.52, sheen: 0.35, sheenRoughness: 0.6, sheenColor: new THREE.Color("#ffb8a0") }) : m === "schuh" ? new F({ ...b, roughness: 0.5, clearcoat: 0.25, ...stoffR(20, 0.4) }) : m === "sohle" ? new S({ ...b, roughness: 0.8 }) : m === "haar" ? new F({ ...b, roughness: 0.5, sheen: 0.6, sheenRoughness: 0.4, sheenColor: new THREE.Color(c).lerp(new THREE.Color("#ffffff"), 0.35), side: THREE.DoubleSide }) : m === "guertel" || m === "fassung" ? new F({ ...b, roughness: 0.35, clearcoat: 0.4 }) : new S({ ...b, roughness: 0.86, side: THREE.DoubleSide, ...stoffR(m === "hose" ? 26 : 20, 0.9) }))); } return x; };
/** czy części postaci są wczytane (E12+); starsze odcinki rysują dawne bryły */
export const figurDa = () => M.has("hand0");
export const Figur12: React.FC<{ n: string; k: Partial<Record<Kanal, string>>; p?: V3; r?: V3; s?: number | V3 }> = ({ n, k, p = [0, 0, 0], r = [0, 0, 0], s = 1 }) => { const T = M.get(n); if (!T) throw new Error("brak części postaci " + n); return <group position={p} rotation={r} scale={s}>{T.map((q, i) => <mesh key={i} geometry={q.g} material={figurMat(q.m, k[q.m as Kanal])} castShadow={q.m !== "glas"} receiveShadow />)}</group>; };
