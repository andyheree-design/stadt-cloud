// Pakowanie figurki: kwantyzacja + meshopt + webp. node held_pack.mjs wejście.glb wyjście.glb (kolory 16 bit: czerń bluzy w 8 bitach robi schodki)
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTMeshoptCompression } from "@gltf-transform/extensions";
import { quantize, reorder, textureCompress } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptDecoder } from "meshoptimizer";
import sharp from "sharp";
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder }), [, , a, b] = process.argv, doc = await io.read(a);
await doc.transform(reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: 14, quantizeNormal: 10, quantizeColor: 16, quantizeTexcoord: 14 }), textureCompress({ encoder: sharp, targetFormat: "webp", quality: 96 }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(b, doc);
// bramka: brak części, brak klucza mimiki albo za ciężki plik = błąd zadania
import fs from "node:fs";
const q = await io.read(b), nodes = new Set(q.getRoot().listNodes().map((n) => n.getName().replace(/_$/, ""))), art = b.match(/monte_(\w+)\.glb$/)[1], arm = ["aermel", "bund", "ballen", "f0", "f1", "f2", "f3", "daumen", "nagel0"];
const SOLL = { kopf: ["haut", "zahn", "schlund", "auge", "kappe", "knopf", "druck_kappe"], haar: ["haar", "haar_oben", "wimpern", "braue0", "braue1"], koerper: ["hoodie", "stoff", "band", "tasche", "kette", "druck_brust"], glieder: [...[0, 1].flatMap((i) => [...arm.map((k) => `arm${i}_${k}`), `bein${i}_hose`, `bein${i}_schuh`])] }[art], fehlt = SOLL.filter((k) => !nodes.has(k));
if (art === "glieder") for (const k of [/^arm\d_druck/, /^bein\d_druck/, /^arm\d_ring/]) if (![...nodes].some((n) => k.test(n))) fehlt.push(String(k));
if (art === "kopf") for (const [teil, K] of [["haut", ["grins", "siu", "froh", "zu", "boese", "hatschi", "auf", "rund", "breit", "wach", "lidzu"]], ["zahn", ["grins", "siu", "froh", "hatschi"]], ["schlund", ["siu"]]]) { const m = q.getRoot().listNodes().find((n) => n.getName().replace(/_$/, "") === teil)?.getMesh(), t = m?.getExtras().targetNames ?? []; for (const k of K) if (!t.includes(k)) fehlt.push(`${teil}:${k}`); for (const p of m?.listPrimitives() ?? []) if (p.listTargets().length !== t.length) fehlt.push(`${teil}: niepełne klucze`); }
const mb = fs.statSync(b).size / 1048576; if (mb > 25) fehlt.push(`${mb.toFixed(1)} MB > 25 MB`);
if (fehlt.length) { console.error("BRAMKA EKSPORTU:", art, "brakuje", fehlt.join(", ")); process.exit(1); } console.log("BRAMKA OK", art, nodes.size, "części", mb.toFixed(2), "MB");
