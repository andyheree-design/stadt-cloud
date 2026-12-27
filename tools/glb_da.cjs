// B-74: wypisuje modele z list Modell12.tsx, których plików GLB brakuje (jeden brak = scena się nie wczyta)
const fs = require("fs"), q = fs.readFileSync("src/videos/stadt/Modell12.tsx", "utf8");
const def = ["RAHMEN12", "INHALT12", "NAMEN12", "WELT12", "FIGUR12"].map((n) => { const m = q.match(new RegExp("const " + n + "\\b[^=]*= (\\[[\\s\\S]*?\\])( as (const|string\\[\\]))?;\\r?\\n")); return m ? `const ${n} = ${m[1].replace(/ as (const|string\[\])/g, "")};` : ""; }).join("\n");
const [m, w, f] = new Function(def + "\nreturn [NAMEN12, WELT12, FIGUR12];")(); let n = 0;
for (const [d, L] of [["m12", m], ["w12", w], ["f12", f]]) for (const x of L) { n++; if (!fs.existsSync(`public/stadt/${d}/${x}.glb`)) console.log(`${d}/${x}`); }
if (n < 150) console.log(`(tylko ${n} modeli na listach?)`);
