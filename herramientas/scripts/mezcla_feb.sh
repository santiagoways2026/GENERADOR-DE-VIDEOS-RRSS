#!/usr/bin/env bash
# Mezcla un vídeo de febrero: vídeo mudo + voz + música + efectos sintetizados.
# Uso: mezcla_feb.sh mudo.mp4 voz.mp3 musica.wav salida.mp4 "cortes" t_campana t_golpe
#   t_campana / t_golpe: segundo del efecto, o «-» para no ponerlo.
# Variables opcionales:
#   MUSICA_ENTRA=2.4  segundo en que entra la música (fundido de 1,2 s)
#   MUSICA_SUBE=      segundo en que la música sube (de 0,16 a 0,26)
#   PUERTA=1          retumbe grave al principio (0 para quitarlo)
set -e
M=$1; V=$2; MU=$3; O=$4; CORTES=$5; TC=$6; TG=$7
ENTRA=${MUSICA_ENTRA:-2.4}; SUBE=${MUSICA_SUBE:-}; PUERTA=${PUERTA:-1}
S=$(dirname "$0")/../../video/public/febrero/sfx
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$M")
ms(){ python3 -c "print(max(0,int($1*1000)))"; }
IN="-i $S/puerta.wav -i $S/campana.wav -i $S/golpe.wav"
VOLP=0.8; [ "$PUERTA" = 0 ] && VOLP=0
VOLC=0.35; [ "$TC" = "-" ] && { VOLC=0; TC=0; }
VOLG=0.6; [ "$TG" = "-" ] && { VOLG=0; TG=0; }
MIX=""; WS=""; i=0
for t in $CORTES; do IN="$IN -i $S/whoosh.wav"; m=$(ms "$t-0.35"); MIX="$MIX[$((i+6)):a]volume=0.35,adelay=${m}|${m}[w$i];"; WS="$WS[w$i]"; i=$((i+1)); done
VM="0.16"; [ -n "$SUBE" ] && VM="'if(lt(t,$SUBE),0.16,0.16+min(1,(t-$SUBE)/1.5)*0.1)':eval=frame"
ffmpeg -v error -y -i "$M" -i "$V" -i "$MU" $IN -filter_complex \
"[2:a]atrim=0:$D,volume=$VM,afade=t=in:st=$ENTRA:d=1.2,afade=t=out:st=$(python3 -c "print($D-1.5)"):d=1.5[m];[1:a]apad[v];\
[3:a]volume=$VOLP,adelay=250|250[p];[4:a]volume=$VOLC,adelay=$(ms $TC)|$(ms $TC)[c];[5:a]volume=$VOLG,adelay=$(ms $TG)|$(ms $TG)[g];$MIX\
[v][m][p][c][g]${WS}amix=inputs=$((i+5)):normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t $D -movflags +faststart "$O"
