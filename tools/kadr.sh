#!/bin/bash
# Strażnik kadru (B-18/19/21). Bundluje plik ujęć odcinka i odpala rzut kamer. Użycie: bash tools/kadr.sh e06
EP=${1:-e06}; cd ~/stadt-cloud || exit 9; mkdir -p out
cat > out/kadr_${EP}_entry.ts <<EOT
import { SHOTS_${EP^^} } from "../src/videos/stadt/${EP}Shots";
(globalThis as any).__SHOTS = SHOTS_${EP^^};
await import("../tools/kadr");
EOT
npx esbuild out/kadr_${EP}_entry.ts --bundle --platform=node --format=esm --outfile=out/kadr_${EP}.mjs --log-level=error --jsx=automatic --loader:.png=empty --loader:.jpg=empty --loader:.glb=empty --loader:.ttf=empty --loader:.woff2=empty --external:@remotion/renderer || exit 8
node out/kadr_${EP}.mjs "$EP" "${@:2}"
