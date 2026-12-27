// E12: taniec całym ciałem (kolana, biodra, tułów, łokcie, głowa z opóźnieniem) zamiast kiwania prostymi rękami.
// beat = numer uderzenia (z ułamkiem). Ruch „pop”: w pierwszych 45 % uderzenia skok do pozy z przestrzałem, potem lekkie osiadanie — dlatego widać takt, a nie sinusoidę.
export type Tanz = { r: [number, number, number]; l: [number, number, number]; /** biodra: bok, przysiad */ hx: number; d: number; /** uniesienie stopy prawej/lewej */ lift: [number, number]; tw: [number, number, number]; kopf: [number, number, number] };
const klemm = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), back = (x: number) => { const q = klemm(x) - 1; return 1 + 2.4 * q * q * q + 1.4 * q * q; };
const mod = (n: number, m: number) => ((n % m) + m) % m;
/** przejście między pozami co 1/n uderzenia; lag = opóźnienie części ciała w uderzeniach */
const pop = (b: number, v: number[], lag = 0, n = 1) => { const x = (b - lag) * n, i = Math.floor(x), k = back((x - i) / 0.45), a = v[mod(i - 1, v.length)], c = v[mod(i, v.length)]; return a + (c - a) * k; };
const sin = Math.sin, PI = Math.PI;
export const STILE12 = 8;
export const tanz12 = (b: number, stil: number): Tanz => { const s = mod(Math.round(stil), STILE12), wipp = 0.5 + 0.5 * Math.cos(2 * PI * b), d0 = 0.018 + 0.042 * wipp, L = 0.07, H = 0.13;
  const seite = pop(b, [1, -1], 0), kopf: [number, number, number] = [0.05 + 0.16 * (0.5 + 0.5 * Math.cos(2 * PI * (b - H))), 0.22 * pop(b, [1, -1], H), 0.1 * pop(b, [-1, 1], H)], schritt: [number, number] = [0.07 * Math.max(0, sin(PI * mod(b, 2))) * (mod(b, 2) < 1 ? 1 : 0), 0.07 * Math.max(0, sin(PI * (mod(b, 2) - 1))) * (mod(b, 2) >= 1 ? 1 : 0)];
  switch (s) {
    case 0: return { r: [pop(b, [-1.5, -0.4], L), 0.3, 1.5], l: [pop(b, [-0.4, -1.5], L), 0.3, 1.5], hx: 0.055 * seite, d: d0, lift: schritt, tw: [0.06, 0.32 * seite, -0.1 * seite], kopf }; // two-step z zamachem
    case 1: return { r: [pop(b, [-1.55, -0.75], 0), 0.22, 0.75], l: [pop(b, [-0.75, -1.55], 0), 0.22, 0.75], hx: 0.035 * seite, d: d0, lift: [0, 0], tw: [-0.04, 0, 0.1 * seite], kopf: [kopf[0], 0, 0.16 * pop(b, [1, -1], H)] }; // 67
    case 2: { const q = pop(b, [1, -1], 0, 2); return { r: [q > 0 ? -0.25 : 0.25, 0.2 + 0.62 * q, 0.08], l: [q > 0 ? 0.25 : -0.25, 0.2 - 0.62 * q, 0.08], hx: -0.075 * q, d: d0, lift: [0, 0], tw: [0.05, 0.12 * q, 0.12 * q], kopf: [0.05, 0.05 * q, -0.08 * q] }; } // wahadło rąk, biodra w drugą stronę
    case 3: return { r: [-2.75 + 0.2 * wipp, 0.25 + 0.3 * pop(b, [1, -0.4], L), 0.35 + 0.5 * wipp], l: [-2.75 + 0.2 * wipp, 0.25 + 0.3 * pop(b, [-0.4, 1], L), 0.35 + 0.5 * wipp], hx: 0.05 * seite, d: d0 * 1.25, lift: [0, 0], tw: [-0.08, 0, -0.14 * seite], kopf: [-0.12 + 0.14 * wipp, 0, 0.12 * seite] }; // ręce w górze, fala
    case 4: return { r: [pop(b, [-2.55, -0.55], 0), pop(b, [0.65, -0.55], 0), pop(b, [0.05, 0.75], 0)], l: [-0.35, 0.75, 1.65], hx: 0.065 * pop(b, [1, -1], 0), d: d0, lift: [0, schritt[1]], tw: [0.02, 0.3 * pop(b, [-1, 1], 0.04), 0.14 * seite], kopf: [pop(b, [-0.3, 0.15], H), pop(b, [-0.5, 0.3], H), 0] }; // disco, palec w niebo
    case 5: return { r: [pop(b, [-1.5, -1.5, -0.2, -0.2], 0), 0.12, pop(b, [1.6, 0.1, 1.6, 0.1], 0)], l: [pop(b, [-0.2, -0.2, -1.5, -1.5], 0), 0.12, pop(b, [0.1, 1.6, 0.1, 1.6], 0)], hx: 0.03 * seite, d: 0.012 + 0.03 * wipp, lift: schritt, tw: [0, 0.45 * pop(b, [1, 0, -1, 0], 0), 0], kopf: [0, 0.7 * pop(b, [-1, 0, 1, 0], 0.2), 0] }; // robot
    case 6: return { r: [pop(b, [-2.7, -1.75], 0, 1), 0.32, pop(b, [0.25, 1.75], 0)], l: [pop(b, [-2.7, -1.75], 0), 0.32, pop(b, [0.25, 1.75], 0)], hx: 0.03 * seite, d: 0.075 * pop(b, [0, 1], 0), lift: [0, 0], tw: [pop(b, [-0.1, 0.12], L), 0, 0.05 * seite], kopf: [pop(b, [-0.25, 0.15], H), 0, 0] }; // „dach w górę”
    default: { const q = sin(2 * PI * b * 0.5); return { r: [-1.0 + 0.3 * q, 0.38, 1.55], l: [-1.0 - 0.3 * q, 0.38, 1.55], hx: 0.05 * q, d: 0.05 + 0.045 * sin(PI * b * 0.25) ** 2 + 0.02 * wipp, lift: [0, 0], tw: [0.12, -0.6 * q, 0.06 * q], kopf: [0.02, 0.45 * q, 0] }; } // twist do dołu
  } };
export const BEAT12 = 60 / 119;
