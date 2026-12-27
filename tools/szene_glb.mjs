// node tools/szene_glb.mjs build → szene/szene.glb (z kompozycji Vergleich10) + szene/heute.png (Vergleich6, obecny silnik)
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
const serveUrl = process.argv[2], o = { serveUrl, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 300000 }; fs.mkdirSync("szene", { recursive: true });
let t = Date.now(); await renderStill({ ...o, composition: await selectComposition({ ...o, id: "Vergleich6" }), output: "szene/heute.png" }); console.log(`heute.png ${((Date.now() - t) / 1000).toFixed(1)} s`);
let da = 0; t = Date.now();
await renderStill({ ...o, composition: await selectComposition({ ...o, id: "Vergleich10" }), output: "szene/export.png", onBrowserLog: (l) => { if (/GLB|GLTF|rror/.test(l.text)) console.log(l.text.slice(0, 600)); }, onArtifact: (a) => { fs.writeFileSync("szene/" + a.filename, a.content); da = a.content.length; } });
if (!da) throw new Error("brak szene.glb"); console.log(`szene.glb ${(da / 1e6).toFixed(1)} MB, ${((Date.now() - t) / 1000).toFixed(1)} s`);
