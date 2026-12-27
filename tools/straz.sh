#!/bin/bash
# Wszyscy strażnicy naraz (tsc, kadr, stopy z samotestem). Użycie: bash tools/straz.sh e11
EP=${1:-e11}; cd ~/stadt-cloud || exit 9; mkdir -p out; T0=$(date +%s)
npx tsc --noEmit -p . > out/s_tsc.txt 2>&1 & A=$!; bash tools/kadr.sh "$EP" > out/s_kadr.txt 2>&1 & B=$!; bash tools/stopy.sh "$EP" --test > out/s_stopy.txt 2>&1 & C=$!
wait $A; a=$?; wait $B; b=$?; wait $C; c=$?
head -12 out/s_tsc.txt | cut -c1-260; tail -30 out/s_kadr.txt | cut -c1-240; tail -${2:-14} out/s_stopy.txt | cut -c1-240; echo "tsc $a, kadr $b, stopy $c, $(( $(date +%s)-T0 )) s"; [ $((a+b+c)) = 0 ]
