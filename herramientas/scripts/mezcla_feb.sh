#!/usr/bin/env bash
# Mezcla un vídeo de febrero: vídeo mudo + voz + música (entra en el s. 2,4) + efectos.
# Uso: mezcla_feb.sh mudo.mp4 voz.mp3 musica.wav salida.mp4 "cortes" t_campana t_golpe
set -e
M=$1; V=$2; MU=$3; O=$4; CORTES=$5; TC=$6; TG=$7
S=$(dirname "$0")/../../video/public/febrero/sfx
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$M")
IN=""; MIX=""; WS=""; i=0
for t in $CORTES; do ms=$(python3 -c "print(max(0,int(($t-0.35)*1000)))"); IN="$IN -i $S/whoosh.wav"; MIX="$MIX[$((i+6)):a]volume=0.35,adelay=${ms}|${ms}[w$i];"; WS="$WS[w$i]"; i=$((i+1)); done
ms(){ python3 -c "print(int($1*1000))"; }
ffmpeg -v error -y -i "$M" -i "$V" -i "$MU" -i $S/puerta.wav -i $S/campana.wav -i $S/golpe.wav $IN -filter_complex \
"[2:a]volume=0.16,atrim=0:$D,afade=t=in:st=2.4:d=1.2,afade=t=out:st=$(python3 -c "print($D-1.5)"):d=1.5[m];[1:a]apad[v];\
[3:a]volume=0.8,adelay=250|250[p];[4:a]volume=0.35,adelay=$(ms $TC)|$(ms $TC)[c];[5:a]volume=0.6,adelay=$(ms $TG)|$(ms $TG)[g];$MIX\
[v][m][p][c][g]${WS}amix=inputs=$((i+5)):normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t $D -movflags +faststart "$O"
