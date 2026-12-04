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

# Color y viento (diciembre 2026): las tomas con sol salían naranjas. Se mide el
# tono de la cara en cada toma y se lleva hacia el de las tomas neutras (R/B 1,50)
# con colorchannelmixer por tramos (color_filtro.txt, corrección al 75 %).
# Voz: paso de graves a 120 Hz, arnndn (cb.rnnn) al 60 %, afftdn y anlmdn suaves.
# M=carpeta con cb.rnnn
# ffmpeg -i $B -filter_complex "[0:v]$(cat herramientas/scripts/hilary/color_filtro.txt),format=yuv420p[v];[0:a]highpass=f=120:poles=2,arnndn=m=$M/cb.rnnn:mix=0.6,afftdn=nr=8:nf=-45:tn=1,anlmdn=s=4:p=0.002:r=0.006,loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000[a]" -map "[v]" -map "[a]" -c:v libx264 -preset fast -crf 17 -c:a aac -b:a 192k -movflags +faststart salida.mp4
