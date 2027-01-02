"""Intervalo de la diferencia ya leída (deja − saca), remuestreando meses enteros. No lee precios ni cambia la decisión: usa OPS_LECTURA.csv.gz. K68: excluye, heredado de la lectura."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent; o = pd.read_csv(D / "OPS_LECTURA.csv.gz"); A = np.array([[x.R[x.opera].sum(), x.opera.sum(), x.R[~x.opera].sum(), (~x.opera).sum()] for _, x in o.groupby(o.fecha // 100)]); g = np.random.default_rng(1)
S = A[g.integers(0, len(A), (5000, len(A)))].sum(1); d = S[:, 0] / S[:, 1] - S[:, 2] / S[:, 3]; r = dict(meses=len(A), dias_mes_con=round(float(o.opera.sum() / len(A)), 1), desde=round(float(np.percentile(d, 5)), 3), hasta=round(float(np.percentile(d, 95)), 3)); (D / "INTERVALO.json").write_text(json.dumps(r) + "\n", encoding="utf-8"); print(r)
