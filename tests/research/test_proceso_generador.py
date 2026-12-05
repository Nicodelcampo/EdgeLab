"""Banco de generadores (`tools/proceso_generador.py`): OPS sintético → validador de procesos."""
from __future__ import annotations

import numpy as np
import pandas as pd

from tools import proceso_generador as PG


def _ops(tmp_path):
    rng = np.random.default_rng(3)
    dias = pd.bdate_range("2008-01-02", "2015-12-31")
    from edgelab.holdout import a5_bloque
    dias = dias[[a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in dias]]
    filas = []
    for j in range(12):
        mu = 0.25 if j == 0 else 0.0                                     # una sola regla con señal de dirección
        d = dias[rng.random(len(dias)) < 0.4]
        lado_real = rng.choice([-1, 1], len(d))
        mov = np.abs(rng.normal(1.0, 0.5, len(d)))
        bruto = np.where(rng.random(len(d)) < 0.5 + mu, 1, -1) * mov
        for s in range(0, 13):
            b = bruto if s == 0 else np.where(rng.random(len(d)) < 0.5, bruto, -bruto)
            filas.append(pd.DataFrame(dict(dia=d, salida=d, estrategia=f"R{j}", instrumento=f"I{j % 6}", arquetipo=f"A{j % 4}",
                                           familia=f"R{j}", bruto=b, neto=b - 0.02, nulo=s > 0, semilla=s, bloque="DESC")))
        del lado_real
    p = tmp_path / "ops.csv.gz"
    pd.concat(filas).to_csv(p, index=False)
    return p


def test_validar_elige_la_regla_con_senal_y_supera_placebo(tmp_path):
    res = PG.validar(_ops(tmp_path), k=3, corr=1.0, edge=None, origenes=tuple(range(2010, 2016)))
    assert res["origenes_activos"] >= 3
    assert "R0" in res["seleccion_ultima"]
    assert res["placebo"]["semillas"] == 12 and res["placebo"]["percentil_real"] >= 0.75
    assert res["universo"]["estrategias"] == 12 and res["universo"]["ops_reales"] > 0
