#!/bin/bash
# Strażnik tańca B-71 (okna mema). Użycie: bash tools/tanz.sh e12
EP=${1:-e09}; cd ~/stadt-cloud || exit 9; mkdir -p out
cat > out/tanz_${EP}_entry.ts <<EOT
import { SHOTS_${EP^^} } from "../src/videos/stadt/${EP}Shots";
(globalThis as any).__SHOTS = SHOTS_${EP^^};
await import("../tools/tanz");
EOT
npx esbuild out/tanz_${EP}_entry.ts --bundle --platform=node --format=esm --outfile=out/tanz_${EP}.mjs --log-level=error --jsx=automatic --loader:.png=empty --loader:.jpg=empty --loader:.glb=empty --loader:.ttf=empty --loader:.woff2=empty --external:@remotion/renderer || exit 8
node out/tanz_${EP}.mjs "$EP" "${@:2}"
