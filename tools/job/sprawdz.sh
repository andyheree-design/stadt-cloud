#!/bin/bash
# tsc + kadr odcinka, np. "e08"
npm ci --no-audit --no-fund --silent; r=0
npx tsc --noEmit -p . || r=1; bash tools/kadr.sh "$1" || r=1; exit $r
