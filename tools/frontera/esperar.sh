#!/bin/bash
# uso: esperar.sh cuenta slug carpeta_salida   (sondea cada 30 s y baja mundos.jsonl y manifiesto.json)
cd /e/EdgeLab-rev1206/tools; export EDGELAB_KAGGLE_OWNER=$1
for i in $(seq 1 400); do
  s=$(E:/EdgeLab/.venv/Scripts/python kaggle_kernel.py status --slug $1/$2 2>&1 | grep -o '"status":"[A-Za-z_]*"\|KernelWorkerStatus\.[A-Z_]*\|"status": *"[a-z_]*"' | head -1)
  case "$s" in *COMPLETE*|*complete*) break;; *ERROR*|*error*|*CANCEL*|*cancel*) echo "falla $s"; break;; esac
  sleep 30
done
mkdir -p $3
for f in mundos.jsonl manifiesto.json; do E:/EdgeLab/.venv/Scripts/python kaggle_kernel.py output --slug $1/$2 --file $f --out $3/$f >/dev/null 2>&1; done
echo "fin $2 $s $(date +%H:%M:%S)"; ls -la $3
