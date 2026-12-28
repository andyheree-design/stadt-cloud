// Łącznik: prawdziwe zdarzenia TikTok LIVE → POST /ereignis. node tiktok.mjs <nick> [--nur-lesen]. Osobny proces: gdy padnie, scena gra dalej, a łącznik wraca sam.
import { TikTokLiveConnection } from "tiktok-live-connector";
const WER = process.argv[2], NUR = process.argv.includes("--nur-lesen"), ZIEL = process.env.ZIEL_URL ?? "http://127.0.0.1:8790/ereignis";
if (!WER) { console.error("brak nicku"); process.exit(2); }
const serien = new Map(), zahl = { kommentar: 0, like: 0, geschenk: 0, ohneWert: 0 };
const raus = async (e) => { zahl[e.typ]++; if (NUR) return; try { await fetch(ZIEL, { method: "POST", body: JSON.stringify(e) }); } catch (x) { console.error("serwer sceny nie odpowiada", x.message); } };
const wer = (u) => ({ id: String(u?.userId ?? u?.id ?? u?.uniqueId ?? "?"), nick: String(u?.nickname || u?.uniqueId || u?.displayId || "").slice(0, 60) });
/** seria (Rose ×25) przychodzi jako rosnący repeatCount; oddajemy tylko przyrost, więc nic nie liczy się dwa razy */
export function zuwachs(d, jetzt = Date.now()) { const g = d.giftDetails ?? d.gift ?? {}, n = Math.max(1, +(d.repeatCount ?? 1)), id = wer(d.user).id, k = `${id}|${d.giftId ?? g.id}|${d.groupId ?? 0}`, alt = serien.get(k)?.n ?? 0, plus = n - alt; serien.set(k, { n: Math.max(n, alt), t: jetzt }); for (const [q, v] of serien) if (jetzt - v.t > 600e3) serien.delete(q); return { plus: Math.max(0, plus), muenzen: +(g.diamondCount ?? g.diamond_count ?? 0) }; }
if (!process.env.TEST) { let pause = 5, aus = false;
  const verbinde = async () => { const c = new TikTokLiveConnection(WER, { processInitialData: false }); let weg = false; const wieder = (w) => { if (weg || aus) return; weg = true; console.error(`rozłączono (${w}), wracam za ${pause} s`); setTimeout(verbinde, pause * 1000); pause = Math.min(pause * 2, 120); };
    c.on("chat", (d) => raus({ typ: "kommentar", ...wer(d.user), text: String(d.comment ?? d.content ?? "").slice(0, 200) })); c.on("like", (d) => raus({ typ: "like", n: +(d.likeCount ?? d.count ?? 1) }));
    c.on("gift", (d) => { const { plus, muenzen } = zuwachs(d); if (!muenzen) { zahl.ohneWert++; console.error("prezent bez wartości", d.giftId); return; } if (plus) raus({ typ: "geschenk", ...wer(d.user), muenzen, anzahl: plus }); });
    c.on("disconnected", () => wieder("koniec połączenia")); c.on("streamEnd", () => { aus = true; console.log("LIVE zakończony", zahl); process.exit(0); }); c.on("error", (e) => console.error("błąd", String(e?.info ?? e?.message ?? e).slice(0, 200)));
    try { const s = await c.connect(); pause = 5; console.log("połączono, pokój", s.roomId); } catch (e) { wieder(String(e?.message ?? e).slice(0, 160)); } };
  verbinde(); setInterval(() => console.log(new Date().toISOString().slice(11, 19), JSON.stringify(zahl)), NUR ? 10e3 : 60e3); }
