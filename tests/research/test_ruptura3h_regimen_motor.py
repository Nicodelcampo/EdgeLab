import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ruptura3h_regimen_motor as M  # noqa: E402


def test_filtro_es_causal_y_apaga_lo_que_venia_perdiendo():
    S = np.array([1, 1, 1, -5, -5, -5, 1, 1, 1, 1.0])
    on = M.filtro_propio(S, 3)
    assert not on[:3].any()
    assert on[3] and not on[6] and not on[7]          # en 6 la suma de 3..5 es −15
    S2 = S.copy(); S2[5] = 100                         # cambiar el mes 5 no cambia la decisión de los meses ≤ 5
    assert (M.filtro_propio(S2, 3)[:6] == on[:6]).all()


def test_p_filtro_detecta_regimen_y_no_ruido():
    rng = np.random.default_rng(1)
    S = np.r_[np.full(60, -3.0), np.full(60, 3.0)] + rng.normal(0, 1, 120)
    on = M.filtro_propio(S, 12)
    obs, p = M.p_filtro(S, on, rng, 500, K=12)
    assert obs > 0 and p < 0.05
    S0 = rng.normal(0, 1, 120); on0 = M.filtro_propio(S0, 12)
    assert M.p_filtro(S0, on0, rng, 500, K=12)[1] > 0.05


def test_estado_usa_solo_el_pasado():
    idx = pd.Index(range(400)); c = pd.Series(100 + np.cumsum(np.random.default_rng(2).normal(0, 1, 400)), index=idx)
    E = M.estado_diario(c, 60, 100)
    c2 = c.copy(); c2.iloc[300] += 50
    E2 = M.estado_diario(c2, 60, 100)
    assert np.allclose(E.ef.iloc[:301].fillna(-1), E2.ef.iloc[:301].fillna(-1))   # el día 300 no entra en su propio estado
    assert not np.allclose(E.ef.iloc[302:].fillna(-1), E2.ef.iloc[302:].fillna(-1))


def test_p_estado_detecta_y_no_inventa():
    rng = np.random.default_rng(3)
    alto = np.repeat(rng.random(50) > 0.5, 20)
    r = np.where(alto, 1.0, -1.0) + rng.normal(0, 2, 1000)
    assert M.p_estado(r, alto, rng, 500)[1] < 0.05
    assert M.p_estado(rng.normal(0, 2, 1000), alto, rng, 500)[1] > 0.05


def test_por_anio_pesos_suman_uno():
    dias = np.array([20160105, 20160210, 20170105, 20180105]); R = np.array([1.0, 1.0, -1.0, 3.0])
    out = M.por_anio(dias, R, [201601, 201602, 201701, 201801])
    assert abs(sum(v["peso"] for v in out.values()) - 1) < 1e-9 and out["2016"]["ops"] == 2
