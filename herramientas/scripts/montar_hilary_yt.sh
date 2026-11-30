#!/usr/bin/env bash
# Monta un vídeo horizontal de Hilary para YouTube:
#   - portada (INTRO s) y capas de Remotion (HilaryYT-*), renderizadas en VP9
#     con canal alfa;
#   - debajo, el plano limpio de Hilary, retrasado INTRO s;
#   - audio: la voz limpia (sin viento), retrasada también INTRO s.
#
# Uso: montar_hilary_yt.sh limpio.mp4 voz_limpia.wav capas.webm salida.mp4 [INTRO]
#
# La voz limpia sale de herramientas: highpass 100 Hz, RNNoise (modelo
# somnolent-hogwash, sh.rnnn) y un afftdn suave, normalizada a -16 LUFS.
set -euo pipefail
BASE=$1; VOZ=$2; CAPAS=$3; OUT=$4; INTRO=${5:-3}
MS=$(python3 -c "print(int($INTRO*1000))")

ffmpeg -v error -y \
  -i "$BASE" -i "$VOZ" -c:v libvpx-vp9 -i "$CAPAS" \
  -filter_complex "
    [0:v]fps=30,tpad=start_duration=$INTRO:color=white,format=yuv420p[b];
    [b][2:v]overlay=format=auto:shortest=0[v];
    [1:a]adelay=${MS}|${MS},apad[a]" \
  -map "[v]" -map "[a]" -shortest \
  -c:v libx264 -preset medium -crf 20 -maxrate 12M -bufsize 24M -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
