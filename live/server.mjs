// Serwer LIVE: logika + głos + strona sceny (SSE). node server.mjs [--sim] [--port 8790] — nasłuch tylko 127.0.0.1.
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
import { Stadt } from "./logik.mjs"; import { zuschauer } from "./sim.mjs"; import { ANREDE } from "./gesetze.mjs";
const HIER = path.dirname(fileURLToPath(import.meta.url)), REPO = path.dirname(HIER), arg = (n, d) => { const i = process.argv.indexOf("--" + n); return i < 0 ? d : process.argv[i + 1]; };
const PORT = +arg("port", 8790), DATEN = process.env.LIVE_DATEN ?? path.join(process.env.HOME ?? process.env.USERPROFILE, "JARVIS-STUDIO/output/stadt/live"), SIM = process.argv.includes("--sim");
fs.mkdirSync(DATEN, { recursive: true }); const STAND = path.join(DATEN, SIM ? "stadt-sim.json" : "stadt.json");
const lies = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return d; } };
const stadt = new Stadt({ jetzt: Date.now(), saat: (Date.now() % 2147483646) + 1, alt: SIM ? null : lies(STAND, null) });
const kunden = new Set(), schicke = (o) => { const z = `data: ${JSON.stringify(o)}\n\n`; for (const k of kunden) k.write(z); };
// głos: gotowy bank lektora (bau_stimme.py); imię widza = osobny klip, nieznane imię = neutralne zawołanie
const BANK = lies(path.join(HIER, "seite/stimme/index.json"), { z: {}, n: {} }), ansi = (n) => n.normalize("NFKD").replace(/[^A-Z]/g, ""), mess = { herz: 0, fps: 0, hell: 0, warnungen: [], ohneTon: 0 }; let ar = 0;
const klang = (x) => { const l = []; if (x.nick) l.push(BANK.n[ansi(x.nick)] ?? BANK.z[ANREDE[ar++ % ANREDE.length]]); l.push(BANK.z[x.text]); if (l.some((q) => !q)) mess.ohneTon++; return l.filter(Boolean).map(([f]) => "/stimme/" + f); };
const verteile = () => { for (const x of stadt.hole()) schicke(x.a === "sag" ? { ...x, ton: klang(x) } : x); };
const nimm = (e) => { stadt.ereignis(e, Date.now()); verteile(); };
setInterval(() => { stadt.tick(Date.now()); verteile(); }, 250);
setInterval(() => { const t = STAND + ".neu"; fs.writeFileSync(t, JSON.stringify(stadt.speichern())); fs.renameSync(t, STAND); }, 15e3);
// strażnik: scena stoi albo obraz czarny
setInterval(() => { if (!kunden.size) return; const w = Date.now() - mess.herz > 15e3 ? "scena nie odpowiada" : mess.hell < 12 ? "obraz czarny" : mess.fps < 15 ? "poniżej 15 kl./s" : null; if (w) { mess.warnungen.push([new Date().toISOString(), w]); mess.warnungen = mess.warnungen.slice(-50); console.error("STRAŻNIK:", w); } }, 10e3);
const TYP = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".glb": "model/gltf-binary", ".ogg": "audio/ogg", ".ttf": "font/ttf", ".json": "application/json" };
const WURZEL = [["/three/", path.join(REPO, "node_modules/three")], ["/stadt/", path.join(REPO, "public/stadt")], ["/fonts/", path.join(REPO, "public/fonts")], ["/", path.join(HIER, "seite")]];
const koerper = (q, max) => new Promise((ok, nein) => { const t = []; let n = 0; q.on("data", (c) => { n += c.length; if (n > max) { nein(new Error("za duże")); q.destroy(); } else t.push(c); }); q.on("end", () => ok(Buffer.concat(t))); q.on("error", nein); });
http.createServer(async (q, s) => { try {
  const u = decodeURIComponent(q.url.split("?")[0]);
  if (q.method === "POST") { if (q.headers.origin && q.headers.origin !== `http://127.0.0.1:${PORT}`) { s.writeHead(403); return s.end(); }
    if (u === "/aufnahme") { fs.writeFileSync(path.join(DATEN, "probe.webm"), await koerper(q, 400e6)); console.log("AUFNAHME fertig"); }
    else { const d = JSON.parse(await koerper(q, 1e5)); if (u === "/ereignis") nimm(d); else if (u === "/herz") Object.assign(mess, { herz: Date.now(), fps: d.fps, hell: d.hell, ms: d.ms, fehler: d.fehler, gpu: d.gpu }); else if (u === "/fertig") stadt.redeFertig(Date.now()); }
    s.writeHead(204); return s.end(); }
  if (u === "/strom") { s.writeHead(200, { "content-type": "text/event-stream", "cache-control": "no-store" }); kunden.add(s); q.on("close", () => kunden.delete(s)); s.write(`data: ${JSON.stringify({ a: "stand", jetzt: Date.now(), ...stadt.stand() })}\n\n`); return; }
  if (u === "/status") { s.writeHead(200, { "content-type": "application/json" }); return s.end(JSON.stringify({ fps: mess.fps, ms: mess.ms, fehler: mess.fehler ?? null, gpu: mess.gpu ?? null, hell: mess.hell, ohneTon: mess.ohneTon, warnungen: mess.warnungen.slice(-5), ...stadt.stat, zahler: stadt.stat.zahler.size, einwohner: stadt.nr })); }
  if (u === "/bewohner.json") { s.writeHead(200, { "content-type": "application/json" }); return s.end(JSON.stringify(lies(path.join(REPO, "public/stadt/einwohner.json"), []).map((x) => x.name))); }
  const [pre, dir] = WURZEL.find(([p]) => u.startsWith(p)), f = path.resolve(dir, "." + path.sep + (u === "/" ? "index.html" : u.slice(pre.length)));
  if (!f.startsWith(dir + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { s.writeHead(404); return s.end(); }
  s.writeHead(200, { "content-type": TYP[path.extname(f)] ?? "application/octet-stream" }); fs.createReadStream(f).pipe(s);
} catch (e) { if (!s.headersSent) s.writeHead(400); s.end(); } }).listen(PORT, "127.0.0.1", () => console.log("LIVE http://127.0.0.1:" + PORT, SIM ? "(symulowani widzowie)" : ""));
if (SIM) zuschauer(nimm);
