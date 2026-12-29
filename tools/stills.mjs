// Arkusz kontrolny (B-19 zasłonięcia, B-22 test ustawień): środek każdego ujęcia → PNG. node tools/stills.mjs build Comp ep part parts
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
const [serveUrl, id, ep, part, parts] = process.argv.slice(2);
// grafiki kanału: stills.json {"comps":["KanalBanner","StadtE12@120",…]} → klatka 0 (albo @klatka) każdej kompozycji w pełnej rozdzielczości
const J = JSON.parse(fs.readFileSync("stills.json", "utf8"));
if (Array.isArray(J.comps)) {
  fs.mkdirSync("stills", { recursive: true });
  for (const e of J.comps.filter((_, i) => i % Number(parts) === Number(part))) {
    const [c, f = "0"] = e.split("@");
    try { // zła klatka nie kasuje arkusza: przyczyna trafia do <klatka>.txt, a tools/folge.py ją wypisuje
    const composition = await selectComposition({ serveUrl, id: c, chromiumOptions: { gl: "swangle" } });
    await renderStill({ serveUrl, composition, frame: Number(f), output: `stills/${e.replace("@", "_")}.png`, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 300000 }); console.log(c, "OK");
    } catch (x) { if (!J.weiter) throw x; fs.writeFileSync(`stills/${e.replace("@", "_")}.txt`, String(x?.message ?? x).slice(0, 300)); console.log(e, "BŁĄD", x?.message); }
  }
  process.exit(0);
}
const tl = JSON.parse(fs.readFileSync(`public/stadt/${ep}/timeline.json`, "utf8"));
// B-50: hook także na początku i końcu (ruch: pasażerowie zostawali przed szybą, środek tego nie pokazał)
const SH = J.only ? tl.shots.filter((s) => J.only.includes(s.id)) : tl.shots; // only: podgląd części odcinka
const fr = [tl.shots[0].s + 1, ...SH.map((s) => Math.round((s.s + s.e) / 2)), tl.shots[0].e - 2, ...(J.extra ?? [])].filter((_, i) => i % Number(parts) === Number(part));
const composition = await selectComposition({ serveUrl, id, chromiumOptions: { gl: "swangle" } });
fs.mkdirSync("stills", { recursive: true });
for (const f of fr) {
  const t = Date.now();
  await renderStill({ serveUrl, composition, frame: f, output: `stills/f_${String(f).padStart(5, "0")}.png`, scale: 0.5, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 120000 });
  console.log(`klatka ${f}: ${((Date.now() - t) / 1000).toFixed(1)} s`);
}
