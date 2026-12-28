// Filtr nicków i słów. Na ekran i na głos trafia tylko to, co przejdzie; wolny tekst komentarza nigdy.
const BOESE = ["hitler", "nazi", "heil", "adolf", "hurens", "hure", "fotze", "fick", "wichs", "arsch", "schlampe", "nutte", "missgeburt", "spast", "behindert", "schwuchtel", "neger", "nigg", "kanake", "jude", "vergas", "vergewalt", "rape", "porn", "sex", "penis", "vagina", "muschi", "titten", "kokain", "drogen", "selbstmord", "suizid", "kill", "isis", "terror", "bitch", "fuck", "cunt", "faggot", "bastard", "hdf", "schwanz", "pimmel", "88", "1488", "18plus", "onlyfans", "telegram", "whatsapp", "discord"];
const LEET = { 0: "o", 1: "i", 3: "e", 4: "a", 5: "s", 7: "t", "@": "a", $: "s", "!": "i" };
const flach = (s) => s.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "");
const kern = (s) => [flach(s).replace(/[^a-z0-9]/g, ""), flach(s).replace(/[013457@$!]/g, (c) => LEET[c]).replace(/[^a-z]/g, "")];
export const sauber = (s) => kern(s).every((k) => { const e = k.replace(/(.)\1+/g, "$1"); return !BOESE.some((b) => k.includes(b) || e.includes(b)); });
export function nickname(roh, nr) {
  const ersatz = "NACHBAR " + nr, s = String(roh ?? "");
  if (/https?:|www\.|\.(com|de|net|org|tv|me|gg)\b/i.test(s) || !sauber(s)) return ersatz;
  const n = s.replace(/[._\-|~]+/g, " ").replace(/[^\p{Script=Latin}\d ]/gu, "").replace(/\d{5,}/g, "").replace(/\s+/g, " ").trim().split(" ")[0].slice(0, 12); // tylko pierwszy człon = bez nazwisk
  return n.length >= 2 && /\p{L}/u.test(n) ? n.toUpperCase() : ersatz;
}
export const worte = (t) => String(t ?? "").toLowerCase().replace(/[^\p{L}\d ]/gu, " ").replace(/\s+/g, " ").trim().slice(0, 150);
