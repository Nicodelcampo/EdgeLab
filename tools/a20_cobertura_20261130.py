"""A20_COBERTURA: correlación mensual de A20 con Carril 2 (DESC+REP) y cartera descriptiva con 20 % del riesgo en A20.

Pre-registro: docs/research/a20_cobertura_20261130/PREREGISTRO.md (1 prueba). Sólo meses enteramente DESC/REP.
Uso: python tools/a20_cobertura_20261130.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import a5_bloque  # noqa: E402

OUT = ROOT / "docs/research/a20_cobertura_20261130"
R = ROOT / "docs/research"


def mes_limpio(p: pd.Period) -> bool:
    return all(a5_bloque(int(d.strftime("%Y%m%d"))) in ("DESC", "REP") for d in pd.bdate_range(p.start_time, p.end_time))


def stats_cartera(m: pd.Series) -> dict:
    eq = m.cumsum()
    return dict(sh=round(float(m.mean() / m.std(ddof=1) * math.sqrt(12)), 3), peor_mes=round(float(m.min()), 3),
                caida_max=round(float((eq - eq.cummax()).min()), 3))


def main():
    from registro_global import exigir_contada
    sys.path.insert(0, str(ROOT / "tools"))
    exigir_contada(OUT / "PREREGISTRO.md")
    a = pd.read_csv(R / "canasta_correlacion_20261120/SERIES_DIARIAS_R.csv.gz", index_col=0, parse_dates=True)["A20"]
    c = pd.read_csv(R / "supercartera_v3_20261127/SERIES_CLEAN63M_06_26_DR.csv.gz", index_col=0, parse_dates=True)["Carril2_Sell16"]
    ma, mc = a.groupby(a.index.to_period("M")).sum(), c.groupby(c.index.to_period("M")).sum()
    j = pd.concat([ma.rename("A20"), mc.rename("C2")], axis=1, join="inner").dropna()
    j = j[[mes_limpio(p) for p in j.index]]
    n = len(j)
    r = float(j.A20.corr(j.C2))
    z = math.atanh(r)
    se = 1 / math.sqrt(n - 3)
    t = z / se
    ver = "NO_CUBRE" if r >= 0 else ("CUBRE" if t <= -1.645 else "NO_CONCLUYENTE")
    za = j.A20 / j.A20.std(ddof=1)
    zc = j.C2 / j.C2.std(ddof=1)
    mix = 0.8 * zc + 0.2 * za                                   # 20 % del riesgo en A20, a volatilidad igual (fijado en el pre-registro)
    q = j.C2 <= j.C2.quantile(0.2)
    res = dict(meses=n, desde=str(j.index.min()), hasta=str(j.index.max()), corr=round(r, 3),
               ic90=[round(math.tanh(z - 1.645 * se), 3), round(math.tanh(z + 1.645 * se), 3)], t_fisher=round(t, 2), veredicto=ver,
               carril2_sola=stats_cartera(zc), carril2_mas_a20=stats_cartera(mix),
               a20_en_peor_quintil_c2=dict(media_z=round(float(za[q].mean()), 3), meses=int(q.sum())),
               a20_sola=dict(sh=round(float(j.A20.mean() / j.A20.std(ddof=1) * math.sqrt(12)), 3)))
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
