// Eksport całej sceny z jednej klatki do GLB (próba renderu w Blenderze, 27.12). Rozwija instancje, omija shadery i kopuły nieba; Y0 = 300 zdjęte.
import React, { useEffect, useState } from "react";
import * as THREE from "three";
import { Artifact, continueRender, delayRender } from "remotion";
import { useThree } from "@react-three/fiber";
import { GLTFExporter } from "three/examples/jsm/exporters/GLTFExporter.js";

const flach = (szene: THREE.Scene) => {
  const out = new THREE.Scene(), hoch = new THREE.Matrix4().makeTranslation(0, -300, 0), mats = new Map<string, THREE.Material>(), geo = new Map<string, THREE.BufferGeometry>(), weg: Record<string, number> = {};
  const mat = (m: THREE.Material, c?: THREE.Color) => { const k = m.uuid + (c ? c.getHexString() : ""); if (!mats.has(k)) { const q = m.clone() as any; if (c && q.color) q.color.multiply(c); q.name = `${m.name || m.type}_${mats.size}${(m as any).vertexColors ? "|V" : ""}`; q.vertexColors = false; mats.set(k, q); } return mats.get(k)!; };
  const g0 = (g: THREE.BufferGeometry) => { if (!geo.has(g.uuid)) { const q = new THREE.BufferGeometry(); if (g.index) q.setIndex(g.index); for (const n of ["position", "normal", "uv", "color"]) { const a = g.attributes[n] as any; if (a) q.setAttribute(n, a.isInterleavedBufferAttribute ? a.clone() : a); } for (const u of g.groups) q.addGroup(u.start, u.count, u.materialIndex); geo.set(g.uuid, q); } return geo.get(g.uuid)!; };
  szene.updateMatrixWorld(true);
  szene.traverseVisible((o) => { const e = o as THREE.InstancedMesh; if (!(e as any).isMesh) return; const M = Array.isArray(e.material) ? e.material : [e.material];
    if (M.some((m) => (m as any).isShaderMaterial || m.side === THREE.BackSide || !m.visible)) { const k = M[0].type + (M[0].side === THREE.BackSide ? "/Back" : ""); weg[k] = (weg[k] ?? 0) + 1; return; }
    const n = (e as any).isInstancedMesh ? e.count : 1;
    for (let i = 0; i < n; i++) { const w = new THREE.Matrix4(); if ((e as any).isInstancedMesh) { e.getMatrixAt(i, w); w.premultiply(e.matrixWorld); } else w.copy(e.matrixWorld); if (Math.abs(w.determinant()) < 1e-12) continue; let c: THREE.Color | undefined; if ((e as any).isInstancedMesh && e.instanceColor) { c = new THREE.Color(); e.getColorAt(i, c); }
      const q = new THREE.Mesh(g0(e.geometry), Array.isArray(e.material) ? M.map((m) => mat(m, c)) : mat(M[0], c)); q.matrixAutoUpdate = false; q.matrix.copy(w.premultiply(hoch)); out.add(q); } });
  console.log(`GLB: ${out.children.length} obiektów, ${mats.size} materiałów, ${geo.size} brył, pominięte ${JSON.stringify(weg)}`); return out;
};
export const Sammler: React.FC<{ fertig: (b: Uint8Array) => void }> = ({ fertig }) => { const { scene } = useThree(); useEffect(() => { const T = setTimeout(() => { new GLTFExporter().parseAsync(flach(scene), { binary: true, trs: false, onlyVisible: false, maxTextureSize: 1024 }).then((b) => fertig(new Uint8Array(b as ArrayBuffer))); }, 1500); return () => clearTimeout(T); }, [scene]); return null; };
export const SzeneGlb: React.FC<{ szene: (s: React.ReactNode) => React.ReactNode }> = ({ szene }) => { const [b, setB] = useState<Uint8Array | null>(null), [h] = useState(() => delayRender("glb", { timeoutInMilliseconds: 280000 })); useEffect(() => { if (b) continueRender(h); }, [b, h]); return <>{szene(<Sammler fertig={setB} />)}{b && <Artifact filename="szene.glb" content={b} />}</>; };
