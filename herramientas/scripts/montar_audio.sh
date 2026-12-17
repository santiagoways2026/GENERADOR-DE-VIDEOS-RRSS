#!/bin/bash
# Junta la imagen (render sin audio) con la voz y la música mezcladas por ffmpeg.
# Uso: montar_audio.sh video_mudo.mp4 voz.mp3 musica.wav salida.mp4
set -e
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex \
  "[2:a]volume=0.16[m];[1:a][m]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$4"
