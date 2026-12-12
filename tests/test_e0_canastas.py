"""E0 por canastas de la tanda 2: sentido de cada regla, causalidad por prefijo, operaciones sin superponer y K68 (datos sintéticos)."""
import numpy as np
import pandas as pd
import pytest

from edgelab.discovery import banco_tenencia as B
from edgelab.discovery import e0_canastas as E
from edgelab.holdout import a5_bloque


def _S(c, o=None, h=None, l=None, desde="2010-01-04"):
    c = np.asarray(c, float)
    n = len(c)
    o = c - 0.1 if o is None else np.asarray(o, float)
    h = np.maximum(o, c) + 0.5 if h is None else np.asarray(h, float)
    l = np.minimum(o, c) - 0.5 if l is None else np.asarray(l, float)
    f = [int(d.strftime("%Y%m%d")) for d in pd.bdate_range(desde, periods=n)]
    S = pd.DataFrame(dict(o=o, h=h, l=l, c=c, p930=c, c16=c, noche_h=h, noche_l=l, c_crudo=c, contigua=np.r_[False, [True] * (n - 1)],
                          empalme=False), index=pd.Index(f, name="fecha"))
    return S


def test_extremo_compra_en_maximo_y_racha_va_en_contra():
    S = _S(100 + np.arange(40.0))
    assert (E.senales(S, "EXTREMO10_TEND").iloc[11:] == 1).all()
    assert (E.senales(S, "RACHA_REV").iloc[5:] == -1).all()


def test_shock_va_en_contra_del_dia_de_shock():
    c = 100 + np.zeros(40)
    o = c - 0.1
    h = c + 0.5
    l = c - 0.5
    o[30], c[30], h[30], l[30] = 100.0, 105.0, 105.5, 99.5          # día de rango 6 contra ATR ≈ 1: shock alcista
    s = E.senales(_S(c, o, h, l), "SHOCK_REV")
    assert s.iloc[31] == -1 and (s.drop(s.index[31]) == 0).all()


def test_senales_son_causales_por_prefijo():
    rng = np.random.default_rng(3)
    S = _S(100 + np.cumsum(rng.normal(0, 1, 120)))
    for regla in E.REGLAS:
        full = E.senales(S, regla)
        for corte in (40, 77, 100):
            pre = E.senales(S.iloc[:corte], regla)
            assert (pre.to_numpy() == full.iloc[:corte].to_numpy()).all(), regla


def _panel():
    dias = [d for d in pd.bdate_range("2009-02-02", "2012-12-31") if a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC"]
    rng = np.random.default_rng(0)
    filas, p = [], 100.0
    for d in dias:
        pts = p + np.cumsum(rng.normal(0, [0.5, 0.4, 0.2, 0.3]))
        filas.append(dict(f=int(d.strftime("%Y%m%d")), mercado="GC", p_ini=p, p_0930=pts[0], min_0930=570, p_1400=pts[1], min_1400=840,
                          p_1600=pts[2], min_1600=960, p_fin=pts[3], roll=0))
        p = pts[3]
    return B.armar_panel(pd.DataFrame(filas), {"GC": 0.05}, mercados=("GC",))


@pytest.fixture(scope="module")
def panel():
    return _panel()


def test_operaciones_sin_superponer_y_con_k68(panel):
    sig = pd.Series(1.0, index=panel.fechas)
    o = E.ops_mercado(panel, 0, sig, 5, apertura=False, local=False, roll=set())
    assert len(o) > 20
    assert (np.diff(o.clave) >= 5).all()
    assert ((o.b1 - o.b0) == 4 * 4 + 3).all()                     # del cierre de d-1 a las 16:00 de d+4
    rolls = {int(panel.fechas[o.clave[3] + 2])}
    o2 = E.ops_mercado(panel, 0, sig, 5, apertura=False, local=False, roll=rolls)
    assert o.clave[3] not in set(o2.clave)
    oa = E.ops_mercado(panel, 0, sig, 3, apertura=True, local=False, roll=set())
    assert ((oa.b1 - oa.b0) == 4 * 2 + 2).all() and (oa.b0 % 4 == 0).all()


def test_e0_detecta_una_deriva_grande_y_no_un_signo_al_azar(panel):
    rng = np.random.default_rng(1)
    sig = pd.Series(rng.choice([-1.0, 1.0], panel.n_dias), index=panel.fechas)
    o = E.ops_mercado(panel, 0, sig, 3, apertura=False, local=False, roll=set())
    atr = np.ones((panel.n_dias, 1))
    nulo = E.medir(panel, [o], atr, np.random.default_rng(2), n_placebo=200)
    assert not nulo["gana_e0"]
    # deriva plantada de 1 desvío del horizonte en el sentido de cada operación
    der = B.deriva_plantada(panel, o, np.full(len(o), 1.0))
    P2 = B.Panel(panel.fechas, panel.mes, panel.meses, panel.mercados, panel.tramos + der, panel.var, panel.costo_pts, panel.semana,
                 panel.ultimo_del_mes)
    alto = E.medir(P2, [o], atr, np.random.default_rng(2), n_placebo=200)
    assert alto["gana_e0"] and alto["desv_neto_op"] > 0.5 and alto["n_ops"] == nulo["n_ops"]


def test_las_29_canastas_de_la_enmienda():
    assert len(E.CANASTAS) == 29 and len(set(E.CANASTAS)) == 29
    assert all(r in E.REGLAS and c in E.CLASES for r, _, c in E.CANASTAS)
    assert not any(r in E.DE_APERTURA and c == "EUROPA" for r, _, c in E.CANASTAS)


def test_armador_del_cuaderno_lote_a():
    import ast
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    import kaggle_e0_canastas_t2_20261212 as K

    txt = K.armar()
    ast.parse(txt)
    assert "CLASES_LOTE = ('METALES', 'ENERGIA')" in txt
    assert "edgelab.holdout" not in txt
    assert "'GC'" in txt and "'NG'" in txt
