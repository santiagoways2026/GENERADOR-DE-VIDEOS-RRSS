#!/usr/bin/env bash
# Renderiza shorts del webinar y normaliza el audio a -14 LUFS.
#   bash herramientas/scripts/render-webinar.sh carpeta_salida 01 03 ...
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
SALIDA="$(mkdir -p "$1" && cd "$1" && pwd)"; shift
cd "$RAIZ/video"; TMP="$(mktemp -d)"
npx remotion bundle --out-dir="$TMP/b" --log=error >/dev/null
for id in "$@"; do
  nombre=$(ls "$RAIZ/video/public/webinar/" | grep -x "$id.mp4" >/dev/null && echo "$id")
  nom=$(cd "$SALIDA" && ls | grep "^$id-" | head -1); nom=${nom:-$id.mp4}
  echo "== $id $nom"
  npx remotion render "$TMP/b" "Webinar$id" "$TMP/r.mp4" --codec=h264 --crf=18 --pixel-format=yuv420p --color-space=bt709 --audio-codec=aac --log=error
  ffmpeg -v error -y -i "$TMP/r.mp4" -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$SALIDA/$nom"
done
rm -rf "$TMP"
