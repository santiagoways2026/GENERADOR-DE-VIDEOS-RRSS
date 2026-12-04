#!/bin/bash
# Retoques aplicados a video/public/hilary1/base/limpio.mp4 después de resincronizar.
# 5:59 del vídeo (356,76-357,05 s de la base): trozo de palabra ("ev-") cortado
# en una unión de tomas. Se silencia con rampas de 20 ms; el salto de imagen lo
# tapa un recurso en el plan.
set -e
B=video/public/hilary1/base/limpio.mp4
ffmpeg -v error -y -i $B -map 0:v -map 0:a -c:v copy \
  -af "volume='clip((abs(t-356.905)-0.145)/0.02,0,1)':eval=frame" \
  -c:a aac -b:a 192k -movflags +faststart ${B%.mp4}-tmp.mp4
mv ${B%.mp4}-tmp.mp4 $B
