"""Agregado después de la lectura: la pregunta 2 con el ruido de los dos grupos (remuestreo de fechas). No cambia la regla ni la decisión."""
import json
from pathlib import Path

import numpy as np

import regla

out = {}
for b in ("DESC", "HOLDOUT"):
    y = regla.operaciones(b); f, i = np.unique(y.fecha, return_inverse=True); e = (y.clase == "EVENTO").to_numpy(); r = y.R.to_numpy(); g = np.random.default_rng(1); D = []
    for _ in range(5000): c = np.bincount(g.integers(0, len(f), len(f)), minlength=len(f))[i]; D.append((c * r)[e].sum() / c[e].sum() - (c * r)[~e].sum() / c[~e].sum())
    m = y[e].groupby(y.fecha // 100).R.sum(); D = np.array(D); s = np.sort(r[e])[::-1]
    out[b] = dict(con=round(float(r[e].mean()), 4), sin=round(float(r[~e].mean()), 4), n_con=int(e.sum()), n_sin=int((~e).sum()), diferencia=round(float(r[e].mean() - r[~e].mean()), 4), ic95=np.percentile(D, [2.5, 97.5]).round(3).tolist(), p_una_cola=round(float((1 + (D <= 0).sum()) / 5001), 4),
                  meses_positivos=round(float((m > 0).mean()), 2), ganancia_10_mejores=round(float(s[:10].sum()), 2), mensual={str(k): round(float(v), 2) for k, v in m.items()})
(Path(__file__).parent / "CONTRASTE.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(out["HOLDOUT"]), {k: v for k, v in out["DESC"].items() if k != "mensual"})
