#!/bin/bash
# Co kosztuje czas: bench.sh "parametry strony" ... → kl./s strony bez limitu 30, z ENC=1 także z koderem. Zawsze ta sama kamera.
cd "$(dirname "$0")"; export DISPLAY=:98; Xvfb :98 -screen 0 720x1280x24 -nolisten tcp >/dev/null 2>&1 & X=$!; trap 'kill $X 2>/dev/null' EXIT; sleep 1; nproc; grep -m1 "model name" /proc/cpuinfo
for v in "$@"; do LIVE_DATEN=$(mktemp -d) node server.mjs --sim >/dev/null 2>&1 & S=$!; sleep 1; E=; Q=${v#ENC }; GL="--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader"
  case "$Q" in LLVM*) GL="--use-gl=angle --use-angle=gl"; export LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe LP_NUM_THREADS=$(nproc);; LAVA*) GL="--use-gl=angle --use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface";; esac; Q=${Q#LLVM }; Q=${Q#LAVA }
  google-chrome --user-data-dir="$(mktemp -d)" --no-first-run --disable-extensions --autoplay-policy=no-user-gesture-required $GL --ignore-gpu-blocklist --disable-accelerated-2d-canvas --disable-gpu-rasterization ${FLAGS:-} --window-position=0,0 --window-size=720,1280 --kiosk "http://127.0.0.1:8790/?server&frei&festkam&$Q" >/dev/null 2>&1 & C=$!
  for i in $(seq 25); do sleep 1; F=$(curl -fs http://127.0.0.1:8790/status | jq -r .fps); [ "${F:-0}" != 0 ] && [ "$F" != null ] && break; done
  case "$v" in ENC*) ffmpeg -v error -f x11grab -framerate 30 -video_size 720x1280 -i :98 -c:v libx264 -preset veryfast -tune zerolatency -b:v 3500k -f null - & E=$!;; esac
  sleep 8; R=; for i in 1 2 3; do sleep 4; R="$R $(curl -fs http://127.0.0.1:8790/status | jq -r .fps)"; done
  echo "[$v] kl./s:$R | $(curl -fs http://127.0.0.1:8790/status | jq -r '(.fehler // "ok") + " " + (.gpu // "?")') | cpu: $(top -bn2 -d1 -w200 | awk '/PID USER/{n++} n==2 && $9>8{printf "%s %s; ", $12, $9}')"
  kill $E $C $S 2>/dev/null; wait $E $C $S 2>/dev/null; sleep 1; done
