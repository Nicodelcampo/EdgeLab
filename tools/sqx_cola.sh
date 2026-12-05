#!/usr/bin/env bash
# Cola de corridas de la fábrica SQX (2026-11-30): una sola cosa por vez contra SQX (un escritor), con guarda de memoria en cada lote
# (tools/sqx_reiniciar.py) y VIVO.md regenerado al terminar cada lote. Uso: bash tools/sqx_cola.sh <archivo de tareas>
# Cada línea del archivo es un comando python (sin el intérprete); las líneas que empiezan con # se ignoran.
set -u
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
P=/e/EdgeLab/.venv/Scripts/python
while IFS= read -r linea; do
  [[ -z "$linea" || "$linea" == \#* ]] && continue
  echo "== $(date +%H:%M) $linea"
  $P $linea 2>&1 | grep -E "listo|estrategias en|intento|reinicio|SQX:|Traceback|Error|VIVO" || true
done < "$1"
echo "== $(date +%H:%M) FIN"
