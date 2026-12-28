// Symulowani widzowie do prób. NIGDY nie używać podczas prawdziwego LIVE (server.mjs włącza to tylko z --sim).
const N = ["Lena", "Max", "Ali", "Mia", "Jonas", "Emre", "Sofia", "Paul", "Lina", "Tim", "Elif", "Noah", "Marie", "Can", "Lukas", "Nele", "Omar", "Ida", "Felix", "Zoe", "Ben99", "Karim", "Anna", "Leon"];
const T = ["ICH", "ich", "ICH", "hallo", "Huss huss huss", "schlafen", "wo ist der Bus", "handy verbieten", "cool", "alle riesig", "67", "woher kommst du", "Oma ist die Beste", "Döner", "ICH", "huss", "springen"];
export function zuschauer(nimm) { const w = (l) => l[Math.floor(Math.random() * l.length)], wer = () => { const n = w(N); return { id: "sim-" + n, nick: n }; };
  const k = () => { nimm({ typ: "kommentar", ...wer(), text: w(T) }); setTimeout(k, 900 + Math.random() * 2600); }; setTimeout(k, 1500);
  setInterval(() => nimm({ typ: "like", n: 5 + Math.floor(Math.random() * 25) }), 1100);
  const G = [1, 1, 5, 30, 1, 99, 1, 199, 1, 1000]; let i = 0; const g = () => { const m = G[i++ % G.length]; nimm({ typ: "geschenk", ...wer(), muenzen: m, anzahl: m === 1 ? 1 + Math.floor(Math.random() * 6) : 1 }); setTimeout(g, 7000); }; setTimeout(g, 5000); }
