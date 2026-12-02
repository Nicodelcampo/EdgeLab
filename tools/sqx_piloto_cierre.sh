#!/usr/bin/env bash
# Cierre encadenado del BUILDER-PILOTO (2026-12-01): espera a que terminen los 3 nulos, re-corre la REAL (perdida en el reinicio
# de las 23:4x), compara y commitea/pushea el RESULTADO. Corre sin intervención.
set -u
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
P=/e/EdgeLab/.venv/Scripts/python
D=docs/research/builder_piloto_20261201
until [ -f $D/DATABANK_BUILDER_PILOTO_NULO_b3.json ]; do sleep 300; done
sleep 120
$P tools/sqx_builder_piloto.py correr 90 BUILDER_PILOTO_REAL
$P tools/sqx_builder_piloto.py comparar
git add $D/*.json tools/sqx_builder_piloto.py tools/sqx_piloto_cierre.sh
git commit -qm "BUILDER-PILOTO: databanks de las 4 corridas (REAL re-corrida tras el reinicio) y RESULTADO.json

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
for i in 1 2 3; do git fetch -q origin claude/vibrant-clarke-s9z6e2 && git stash -q -u && git rebase -q FETCH_HEAD; git stash pop -q; git push -q origin HEAD:claude/vibrant-clarke-s9z6e2 && break; sleep 60; done
echo "== cierre piloto FIN $(date +%H:%M)"
