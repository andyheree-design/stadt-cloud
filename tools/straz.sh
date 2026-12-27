#!/bin/bash
# Wszyscy strażnicy naraz (tsc, kadr, stopy z samotestem). Użycie: bash tools/straz.sh e11
EP=${1:-e11}; cd ~/stadt-cloud || exit 9; mkdir -p out; T0=$(date +%s)
npx tsc --noEmit -p . > out/s_tsc.txt 2>&1 & A=$!; bash tools/kadr.sh "$EP" > out/s_kadr.txt 2>&1 & B=$!; bash tools/stopy.sh "$EP" --test > out/s_stopy.txt 2>&1 & C=$!
D=; [ "${EP//[!0-9]/}" -ge 12 ] 2>/dev/null && { bash tools/tanz.sh "$EP" > out/s_tanz.txt 2>&1 & D=$!; }  # B-71 taniec na mem (E12+)
# start modułów w kolejności jak w Remotion (import w kółko = biały ekran w chmurze)
printf 'import "../cloud/Root";' > out/start_entry.ts; (npx esbuild out/start_entry.ts --bundle --platform=node --format=cjs --outfile=out/start.cjs --log-level=error --jsx=automatic --loader:.png=empty --loader:.jpg=empty --loader:.glb=empty --loader:.ttf=empty --loader:.css=empty && node -e 'globalThis.window=globalThis;globalThis.document={createElement:()=>({style:{},getContext:()=>null,setAttribute(){},append(){},appendChild(){}}),head:{appendChild(){},append(){}},body:{appendChild(){}},createElementNS:()=>({style:{}}),addEventListener(){},querySelector:()=>null,fonts:{add(){},load:async()=>[]}};globalThis.addEventListener=()=>{};globalThis.location={href:"http://x",origin:"http://x",search:"",pathname:"/"};require("./out/start.cjs");process.exit(0)') > out/s_start.txt 2>&1 & Z=$!
wait $Z; z=$?; [ $z = 0 ] || { echo "START MODUŁÓW: błąd"; grep -m3 -E "Error" out/s_start.txt | cut -c1-240; }
wait $A; a=$?; wait $B; b=$?; wait $C; c=$?; d=0; [ -n "$D" ] && { wait $D; d=$?; tail -12 out/s_tanz.txt | cut -c1-240; }
n=0; [ "${EP//[!0-9]/}" -ge 12 ] 2>/dev/null && { PYTHONIOENCODING=utf-8 python tools/nurblender.py > out/s_nurb.txt; n=$?; head -8 out/s_nurb.txt | cut -c1-200; }  # B-74
head -12 out/s_tsc.txt | cut -c1-260; tail -30 out/s_kadr.txt | cut -c1-240; tail -${2:-14} out/s_stopy.txt | cut -c1-240; echo "start $z, tsc $a, kadr $b, stopy $c, taniec $d, blender $n, $(( $(date +%s)-T0 )) s"; [ $((a+b+c+d+z+n)) = 0 ]
