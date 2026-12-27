// Osoby rysowane w props() (Oma w fotelu, pasażer armaty, lecący): te same przekształcenia co w rendererze. Używają: kadr.ts, stopy.ts, tanz.ts.
import * as THREE from "three";
export type Person = { c: string; m: THREE.Matrix4; pose: any };
type V = [number, number, number];
const lauf = (e: any, M: THREE.Matrix4, out: Person[], tief = 0): Person[] => { if (!e || typeof e !== "object" || tief > 16) return out; if (Array.isArray(e)) { e.forEach((x) => lauf(x, M, out, tief)); return out; } const q = e.props ?? {};
  if (typeof e.type === "function") { if (/^Kopf\d*$/.test(e.type.name)) { out.push({ c: typeof q.c === "string" ? q.c : "gast", m: M.clone().multiply(new THREE.Matrix4().makeRotationY(q.rotY ?? 0)), pose: q.pose ?? {} }); return out; } const err = console.error; console.error = () => {}; try { lauf(e.type(q), M, out, tief + 1); } catch { /* komponent z hookami: model, nie osoba */ } finally { console.error = err; } return out; }
  if (e.type !== "group") return lauf(q.children, M, out, tief + 1);
  const p = (q.position ?? [0, 0, 0]) as V, r = (q.rotation ?? [0, 0, 0]) as V, k = q.scale ?? 1; return lauf(q.children, M.clone().multiply(new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), Array.isArray(k) ? new THREE.Vector3(...(k as V)) : new THREE.Vector3(k, k, k))), out, tief + 1); };
export const personen = (S: any, u: number, f: number): Person[] => (S?.props ? lauf(S.props(u, f / 60, f, f / 60), new THREE.Matrix4().makeTranslation(0, 300, 0), []) : []);
export const groesse = (P: Person) => new THREE.Vector3().setFromMatrixScale(P.m).y;
export const kopfPunkt = (P: Person) => new THREE.Vector3(0, 0.98, 0).applyMatrix4(P.m);
