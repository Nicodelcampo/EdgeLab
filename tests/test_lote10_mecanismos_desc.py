"""tools/lote10_mecanismos_desc.py: piezas, Franklin con su grupo excluido, curva de V, fricciones y kernel (datos sintéticos)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))


def _m1(dias=25, semilla=3):
    """M1 sintético en hora de NY (índice = comienzo de la vela), de 18:00 del día previo a 16:59, sólo días hábiles."""
    rng = np.random.default_rng(semilla); idx = []
    for d in pd.bdate_range("2021-03-01", periods=dias):
        idx.append(pd.date_range(d - pd.Timedelta(hours=6), d + pd.Timedelta(hours=16, minutes=59), freq="1min"))
    idx = idx[0].append(idx[1:]); c = 13000 + np.cumsum(rng.normal(0, 2.0, len(idx)))
    o = np.r_[c[0], c[:-1]]; h = np.maximum(o, c) + rng.uniform(0, 1, len(c)); l = np.minimum(o, c) - rng.uniform(0, 1, len(c))
    return pd.DataFrame(dict(o=o, h=h, l=l, c=c, v=rng.integers(1, 50, len(c)).astype(float)), index=idx)


def test_franklin_regla_igual_a_estrategias_scrapeadas():
    import lote10_mecanismos_desc as L
    from edgelab.research import estrategias_scrapeadas as E
    D = _m1(); F = L.franklin_todas(D, L.Velas(D)); G = E.franklin(E.ctx_de_m1(D)); G = G[G.celda.map(lambda c: c[0] == "2R")]
    R = F[F.grupo == "regla"]
    assert len(R) == len(G) and len(R) > 0
    assert np.allclose(R.FAB.to_numpy(), (G.bruto / G.riesgo).to_numpy()) and (R.side.to_numpy() == G.lado.to_numpy()).all()


def test_piezas_sinstop_largo_y_cierre():
    import lote10_mecanismos_desc as L
    D = _m1(); V = L.Velas(D); f = int(V.fechas[5]); i = int(V.pos[f * 10000 + 600])
    O = pd.DataFrame(dict(ses=[f], t_in=[D.index[i]], p_in=[D.o.iloc[i]], side=[-1], riesgo=[1e6], FAB=[0.0]))
    P = L.piezas(V, O, set(), np.random.default_rng(0)); u = V.ult[f]
    assert len(P) == 1
    assert np.isclose(P.LARGO.iloc[0], (D.c.iloc[u] - D.o.iloc[i]) / 1e6) and np.isclose(P.SINSTOP.iloc[0], -P.LARGO.iloc[0])
    assert np.isclose(P.CIERRE.iloc[0], P.SINSTOP.iloc[0])          # con un stop inalcanzable, cerrar con stop = sin stop
    assert np.isfinite(P.OTRO_DIA.iloc[0])


def test_media_agrupada_y_curva():
    import lote10_mecanismos_desc as L
    r = L.media_agrupada(np.ones(40), np.repeat([20210105, 20210205, 20210305, 20210405], 10))
    assert r["media"] == 1.0 and r["n"] == 40
    O = pd.DataFrame(dict(ses=[20210105, 20210210, 20220110], R=[1.0, -0.5, 2.0], bruto=[1.1, -0.4, 2.1], costo=[0.1] * 3))
    c = L.curva(O, [202101, 202102, 202201, 202202])
    assert np.isclose(c["R_mes"], 2.5 / 4) and np.isclose(c["dd_R"], 0.5) and c["puerta_costo"]
    assert not L.estable(c, nominada=False)


def test_friccion_v_canonica():
    costos = pytest.importorskip("edgelab.costos")
    import lote10_mecanismos_desc as L
    with costos.estimados_permitidos(L.PREREGISTRO), costos.costos_al("2026-12-12"):     # los costos que regían al pre-registrar
        for inst, (sim, fr, tick, medido) in L.V_MERCADOS.items():
            assert abs(costos.friccion_rt_puntos(sim) - fr) < 1e-6 * max(1.0, fr), inst
            assert abs(costos.tick_size(sim) - tick) < 1e-12, inst


def test_kernel_carga_frontera_y_pasa_puerta():
    import lote10_mecanismos_desc as L
    txt = L.kernel("0" * 40)
    assert "edgelab/holdout.py" in txt and "lote10_mecanismos_desc.py correr" in txt
