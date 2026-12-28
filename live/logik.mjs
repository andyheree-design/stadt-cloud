// Logika miasta: zdarzenia z LIVE → akcje dla sceny. Czysta (bez sieci i bez zegara systemowego), więc da się ją testować.
import { GESETZE, FALSCH, WAS, EINZUG, LEERLAUF, DANK } from "./gesetze.mjs";
import { nickname, worte } from "./filter.mjs";
export const RUNDE = 300e3, FINALE = 20e3, LIKES_TANZ = 500, TANZ = 12e3;
export const STUFEN = [[1000, "chef"], [150, "gesetz"], [90, "bus"], [30, "haus"], [5, "mode"], [1, "rose"]];
export const stufe = (m) => STUFEN.find(([k]) => m >= k)?.[1];
// suma monet widza liczy się na stałe: drobne prezenty też prowadzą do domu, gwiazdy i złotej postaci
export const HAUS_AB = 30, ZIEL_0 = 100, GOLD = 20e3, TITEL = [[500, 3], [150, 2], [HAUS_AB, 1]];
export const rang = (m) => TITEL.find(([k]) => m >= k)?.[1] ?? 0;
export const bisNaechste = (m) => { const t = [...TITEL].reverse().find(([k]) => m < k); return t ? { fehlt: t[0] - m, rang: t[1] } : null; };
const RANG = { chef: 100, gesetz: 80, bus: 60, haus: 50, mode: 30, rose: 20, einzug: 12, antwort: 8, leer: 1 };

export class Stadt {
  constructor({ jetzt = 0, saat = 1, alt = null } = {}) {
    this.b = new Map(Object.entries(alt?.b ?? {})); this.nr = alt?.nr ?? 137; this.chef = alt?.chef ?? null; this.haeuser = alt?.haeuser ?? []; this.ziel = { n: 0, soll: ZIEL_0 }; this.goldBis = 0; this.heute = new Map();
    this.saat = saat; this.aus = []; this.rede = []; this.redeBis = 0; this.letzte = jetzt; this.likes = 0; this.tanzBis = 0; this.antwortAb = 0; this.einzugAb = 0;
    this.wunsch = new Map(); this.zuletzt = []; this.dabei = new Set(); this.stat = { muenzen: 0, kommentare: 0, likes: 0, zahler: new Set(), runden: 0 }; this.finale = false;
    this.neuesGesetz(GESETZE.find((g) => g.id === "tanz"), jetzt, null);
  }
  z() { this.saat = (this.saat * 16807) % 2147483647; return this.saat / 2147483647; }
  aus1(liste) { const frei = liste.filter((x) => !this.zuletzt.includes(x)), x = (frei.length ? frei : liste)[Math.floor(this.z() * (frei.length || liste.length))]; this.zuletzt.push(x); if (this.zuletzt.length > 40) this.zuletzt.shift(); return x; }
  tu(a, d = {}) { this.aus.push({ a, ...d }); }
  /** kwestia do kolejki; ważniejsze pierwsze, stare przepadają */
  sag(text, art, jetzt, frist = 25e3, nick = null) { this.rede.push({ text, rang: RANG[art] ?? 5, bis: jetzt + frist, art, nick }); }
  neuesGesetz(g, jetzt, von) { this.gesetz = g; this.start = jetzt; this.ende = jetzt + RUNDE; this.finale = false; this.wunsch.clear(); this.tu("gesetz", { id: g.id, text: g.text, art: g.art, von, ende: this.ende }); this.rede = this.rede.filter((r) => r.rang >= 50); this.sag(g.sag, "gesetz", jetzt, 40e3); }
  buerger(e) { let q = this.b.get(e.id); const neu = !q; if (neu) { const nr = ++this.nr; q = { nr, nick: nickname(e.nick, nr), muenzen: 0, haus: false, hut: 0 }; this.b.set(e.id, q); } return [q, neu]; }
  zieh(e, q, jetzt, laut) { if (this.dabei.has(e.id)) return; this.dabei.add(e.id); this.tu("einzug", { ...this.sicht(q), zahl: this.nr }); if (laut && jetzt >= this.einzugAb) { this.einzugAb = jetzt + 14e3; this.sag(this.aus1(EINZUG), "einzug", jetzt, 25e3, q.nick); } }
  sicht(q) { return { nr: q.nr, nick: q.nick, haus: q.haus, hut: q.hut, rang: rang(q.muenzen) }; }

  ereignis(e, jetzt) {
    if (e.typ === "like") { const n = Math.min(Math.max(e.n | 0, 0), 100); this.likes += n; this.stat.likes += n; if (this.likes >= LIKES_TANZ && jetzt >= this.tanzBis) { this.likes = 0; this.tanzBis = jetzt + TANZ; this.tu("tanz", { bis: this.tanzBis }); } return; }
    if (e.typ === "kommentar") {
      this.stat.kommentare++; const w = worte(e.text); if (!w) return; const [q, neu] = this.buerger(e); this.zieh(e, q, jetzt, neu);
      const teile = w.split(" "), da = (l) => l.some((x) => (x.includes(" ") ? w.includes(x) : teile.some((t) => (x.length < 4 ? t === x : t.startsWith(x)))));
      const g = GESETZE.find((x) => da(x.wort)); if (g && g.id !== this.gesetz.id) { let s = this.wunsch.get(g.id); if (!s) this.wunsch.set(g.id, (s = new Map())); s.set(e.id, q.nick); this.tu("wunsch", { text: g.text, n: s.size, nick: q.nick }); }
      if (da(["huss", "tanz", "dance"])) this.tu("geste", { nr: q.nr });
      else if (jetzt >= this.antwortAb && !(teile.length === 1 && w === "ich")) { this.antwortAb = jetzt + 11e3; const f = FALSCH.find(([l]) => da(l)); this.tu("frage", { nr: q.nr }); this.sag(this.aus1(f ? f[1] : WAS), "antwort", jetzt, 9e3, q.nick); }
      return; }
    if (e.typ === "geschenk") {
      const wert = Math.max(0, e.muenzen | 0), n = Math.min(Math.max(1, e.anzahl | 0), 9999), erst = stufe(wert); if (!erst) return; let art = erst; const [q] = this.buerger(e); this.zieh(e, q, jetzt, false);
      const alt = rang(q.muenzen); q.muenzen += wert * n; this.heute.set(q.nr, { nick: q.nick, m: (this.heute.get(q.nr)?.m ?? 0) + wert * n }); if (!q.haus && q.muenzen >= HAUS_AB && ["rose", "mode"].includes(art)) art = "haus"; this.stat.muenzen += wert * n; this.stat.zahler.add(e.id);
      if (erst === "mode") q.hut = 1 + (q.hut % 4);
      if (["haus", "bus", "gesetz", "chef"].includes(art) && !q.haus) { q.haus = true; this.haeuser = [q.nick, ...this.haeuser.filter((x) => x !== q.nick)].slice(0, 200); }
      if (art === "chef") this.chef = { nick: q.nick, nr: q.nr };
      const neuRang = rang(q.muenzen); this.tu("geschenk", { art, n, wert: wert * n, neuRang: neuRang > alt ? neuRang : 0, bis: bisNaechste(q.muenzen), top: this.topHeute(), ...this.sicht(q), haeuser: this.haeuser.slice(0, 4), chef: this.chef?.nick ?? null });
      this.ziel.n += wert * n; if (this.ziel.n >= this.ziel.soll) { this.goldBis = Math.max(jetzt, this.goldBis) + GOLD; this.ziel = { n: 0, soll: Math.min(2000, Math.round(Math.max(this.ziel.soll * 1.5, this.ziel.n) / 50) * 50) }; this.tu("gold", { bis: this.goldBis }); } this.tu("ziel", this.ziel);
      if (art === "gesetz") { const g = this.top()?.[0] ?? this.aus1(GESETZE.filter((x) => x.id !== this.gesetz.id)); this.neuesGesetz(g, jetzt, q.nick); }
      if (art !== "rose" || !this.rede.some((r) => r.art === "rose")) this.sag(this.aus1(DANK[art]), art, jetzt, art === "rose" || art === "mode" ? 45e3 : 180e3, q.nick); }
  }
  topHeute() { return [...this.heute.values()].sort((a, b) => b.m - a.m).slice(0, 3).map((x) => x.nick); }
  top() { const l = [...this.wunsch].map(([id, s]) => [GESETZE.find((g) => g.id === id), s.size, [...s.values()][0]]).sort((a, b) => b[1] - a[1]); return l[0]; }
  tick(jetzt) {
    if (!this.finale && jetzt >= this.ende - FINALE) { this.finale = true; this.tanzBis = this.ende; this.tu("finale", { bis: this.ende }); }
    if (jetzt >= this.ende) { this.stat.runden++; const t = this.top(); this.neuesGesetz(t?.[0] ?? this.aus1(GESETZE.filter((g) => g.id !== this.gesetz.id)), jetzt, t?.[2] ?? null); }
    this.rede = this.rede.filter((r) => r.bis >= jetzt);
    if (jetzt >= this.redeBis) { this.rede.sort((a, b) => b.rang - a.rang || a.bis - b.bis); let r = this.rede.shift(); if (!r && jetzt - this.letzte > 7e3) r = { text: this.aus1(LEERLAUF), art: "leer" }; if (r) { this.letzte = this.redeBis = jetzt + 1200 + (r.nick ? 900 : 0) + r.text.length * 68; this.tu("sag", { text: r.text, art: r.art, nick: r.nick ?? null }); } }
  }
  /** głos skończył się wcześniej/później niż szacunek */
  redeFertig(jetzt) { this.redeBis = Math.min(this.redeBis, jetzt + 350); this.letzte = jetzt; }
  stand() { return { gesetz: { text: this.gesetz.text, art: this.gesetz.art, ende: this.ende }, zahl: this.nr, chef: this.chef?.nick ?? null, haeuser: this.haeuser.slice(0, 4), likes: this.likes, ziel: LIKES_TANZ, stadtziel: this.ziel, goldBis: this.goldBis, top: this.topHeute() }; }
  speichern() { return { nr: this.nr, chef: this.chef, haeuser: this.haeuser, b: Object.fromEntries(this.b) }; }
  hole() { const a = this.aus; this.aus = []; return a; }
}
