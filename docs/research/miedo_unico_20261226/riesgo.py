"""Stops y recorrido por hora en MIEDO_UNICO: qué se paga y qué se gana en caída. Lee data/miedo_unico_variantes.parquet (lo escribe entrada_salida.py). Uso: riesgo.py"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

if __name__ == "__main__":
    X = pd.read_parquet(Path(__file__).resolve().parents[3] / "data" / "miedo_unico_variantes.parquet"); X = X[X.evento & X.mercado.ne("EMD")]
    for n, D in (("1 aviso o más", X), ("2 o más", X[X.fuerte])):
        print("\n" + n); f = []
        for v in ("base", "stop 1.0", "stop 0.75", "stop 0.5", "stop 0.25", "sale 14:00", "sale 00:00", "sale 03:00", "sale 08:00", "sale 09:30", "sale 10:00", "sale 12:00", "entra 09:30", "entra 03:00"):
            d = D[D.variante == v]; s = d.groupby("ses").neto.mean().sort_index(); c = s.cumsum(); caida = (c.cummax().clip(lower=0) - c).max(); t = lambda x: x.mean() / x.std() * len(x) ** .5; r = s[s.index >= 20200101]
            f.append(dict(variante=v, noches=len(s), neto=s.mean(), t=t(s), neto_2020=r.mean(), t_2020=t(r), gana=(s > 0).mean(), peor_noche=s.min(), peor_operacion=d.neto.min(), p5=s.quantile(.05), caida_max=caida, total_sobre_caida=s.sum() / caida, mae_medio=d.mae.mean(), mae_p95=d.mae.quantile(.95)))
        print(pd.DataFrame(f).round(3).to_string(index=False))
