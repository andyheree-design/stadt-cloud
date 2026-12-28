// Kolejka pokazów: droższy prezent pierwszy, a płatny pokaz (dom, autobus, prawo, burmistrz) nigdy nie przepada. Czysta logika, testowana w logik.test.mjs.
export class Schlange {
  constructor(max = 8) { this.l = []; this.max = max; this.nr = 0; }
  get length() { return this.l.length; }
  push(x) { this.l.push({ wert: 0, ...x, nr: this.nr++ }); this.l.sort((a, b) => b.wert - a.wert || a.nr - b.nr); while (this.l.length > this.max && this.l.at(-1).wert < 30) this.l.pop(); }
  shift() { return this.l.shift(); }
  /** im dłuższa kolejka, tym krótszy pokaz, ale zawsze czytelny (≥1,8 s) */
  dauer(d) { return this.l.length > 6 ? 1.8 : this.l.length > 1 ? Math.max(1.8, d * 0.5) : d; }
}
