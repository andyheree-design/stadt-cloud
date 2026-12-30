// Pakowanie scenografii bez utraty detalu: tylko meshopt, bez zmiany siatki, kolorów i obrazów. node welt_pack.mjs wejście.glb wyjście.glb
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTMeshoptCompression } from "@gltf-transform/extensions";
import { reorder } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptDecoder } from "meshoptimizer";
import fs from "node:fs";
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder }), [, , a, b] = process.argv;
const stan = (d) => JSON.stringify([d.getRoot().listNodes().map((n) => n.getName()).sort(), d.getRoot().listMeshes().map((m) => m.listPrimitives().reduce((s, p) => s + p.getIndices().getCount(), 0)), d.getRoot().listTextures().length]);
const doc = await io.read(a), vor = stan(doc);
await doc.transform(reorder({ encoder: MeshoptEncoder }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(b, doc);
const mb = fs.statSync(b).size / 1048576, gleich = stan(await io.read(b)) === vor;
console.log(gleich && mb <= 40 ? "BRAMKA OK" : "BRAMKA BŁĄD", b, mb.toFixed(2), "MB, węzły i trójkąty", gleich ? "bez zmian" : "RÓŻNE"); if (!gleich || mb > 40) process.exit(1);
