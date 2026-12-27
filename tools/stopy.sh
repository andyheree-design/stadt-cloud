#!/bin/bash
# Strażnik stóp i akcji (B-53/B-54). Bundluje plik ujęć odcinka i liczy pozycje postaci w każdej klatce. Użycie: bash tools/stopy.sh e09 [--test]
EP=${1:-e09}; cd ~/stadt-cloud || exit 9; mkdir -p out
cat > out/stopy_${EP}_entry.ts <<EOT
import { SHOTS_${EP^^} } from "../src/videos/stadt/${EP}Shots";
(globalThis as any).__SHOTS = SHOTS_${EP^^};
await import("../tools/stopy");
EOT
npx esbuild out/stopy_${EP}_entry.ts --bundle --platform=node --format=esm --outfile=out/stopy_${EP}.mjs --log-level=error --jsx=automatic --loader:.png=empty --loader:.jpg=empty --loader:.glb=empty --loader:.ttf=empty --loader:.woff2=empty --external:@remotion/renderer || exit 8
node out/stopy_${EP}.mjs "$EP" "${@:2}"
