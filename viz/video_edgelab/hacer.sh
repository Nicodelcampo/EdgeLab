#!/usr/bin/env bash
# ./hacer.sh sonido | render | todo   (PY = python con requirements.txt instalado)
set -euo pipefail
cd "$(dirname "$0")"; PY=${PY:-python3}; mkdir -p aud voz salida
sonido() { $PY palabras.py; $PY timeline.py | tail -1; $PY musica.py; $PY efectos.py; $PY mezcla.py; }
render() {
  local ps=() k; for k in 0 1 2 3; do node render.js $k 4 60 & ps+=($!); done
  for k in "${ps[@]}"; do wait "$k"; done
  local T; T=$($PY -c 'import json;print(json.load(open("tl.json"))["E"]["fin"])')
  ffmpeg -y -v error -f concat -i lista.txt -i aud/mezcla.wav -t "$T" -map 0:v -map 1:a -c:v libx264 -preset fast -crf 21 -maxrate 14M -bufsize 28M \
    -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -metadata title=EdgeLab -movflags +faststart -c:a aac -b:a 256k salida/EdgeLab_1080p60.mp4
  ffmpeg -y -v error -i salida/EdgeLab_1080p60.mp4 -vf "hqdn3d=3:2:4:4,scale=1280:720:flags=lanczos,fps=30" -c:v libx264 -preset fast -crf 25 -pix_fmt yuv420p \
    -movflags +faststart -c:a aac -b:a 160k salida/EdgeLab_720p_liviano.mp4
}
case "${1:-todo}" in sonido) sonido;; render) render;; todo) sonido; render;; *) echo "uso: $0 sonido|render|todo"; exit 2;; esac
