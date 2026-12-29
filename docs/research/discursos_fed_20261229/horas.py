"""K68: ajusta — matrices de base.py. Control del dato: ¿el mercado se mueve cuando el calendario dice que empieza el discurso? Movimiento absoluto de 10 minutos contra las mismas horas de los 20 días previos. Sólo DESC. Uso: horas.py MATRICES"""
import sys
from pathlib import Path
import numpy as np
from medir import B, cargar, eventos
import pandas as pd
K = cargar(Path(sys.argv[1])); E = eventos(480, 900)
for s in ("ZN", "ES", "6E"):
    M = K[s]; k = pd.Series(np.arange(len(M.ses)), M.ses).reindex(E.fecha).to_numpy(float); q = np.isfinite(k); k = k[q].astype(int); e = E[q]; ok = M.ok[k] & (k > 20); k, e = k[ok], e[ok]
    for d in (-60, -30, 0, 10, 30, 60):
        r = []
        for i, m in zip(k, e.minuto): x = np.abs(np.asarray(M.F[i - 20:i + 1, m + d + 10 - B.M0 - 1], float) - np.asarray(M.F[i - 20:i + 1, m + d - B.M0 - 1], float)); r.append(x[-1] / np.nanmean(x[:-1]))
        r = np.array(r); p = e.peso.to_numpy() == 1; print(s, f"{d:+d} min", "con peso", round(np.nanmean(r[p]), 2), "los demás", round(np.nanmean(r[~p]), 2), p.sum())
