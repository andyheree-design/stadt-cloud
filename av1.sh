#!/bin/bash
# av1.sh <wejście> <wyjście>: AV1 1080p60 poniżej ok. 9,3 MB razem z dźwiękiem 160k
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); K=$(python3 -c "print(int(min(6000,(9.3*8388.608/$D-172)*0.94)))")
for v in 1 2 3; do
  ffmpeg -v error -y -i "$1" -an -c:v libsvtav1 -preset 7 -b:v ${K}k -g 300 -svtav1-params tune=0 -pix_fmt yuv420p10le -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$2"
  B=$(stat -c%s "$2"); M=$(python3 -c "print(int(9.3*1048576-172*125*$D))"); echo "av1 ${K}k $B z $M"; [ $B -le $M ] && break; K=$(python3 -c "print(int($K*$M/$B*0.97))")
done
