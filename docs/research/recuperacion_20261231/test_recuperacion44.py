"""Pruebas de riesgo, ejecución, conteo y procedencia de la tanda DESC."""

from pathlib import Path
import sys
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from riesgo44 import dias, cola, a5_bloque
from minuto44 import replay, indice


def test_calibracion():
    x = pd.read_csv(D / "RIESGO44.csv")
    assert len(x) == 32
    g = dias()
    for modo in ["con_orb", "referencia"]:
        v = g[modo, "historico"]
        a = x.query("modo==@modo and tipo=='igualado' and caso=='historico'")
        assert a.k.between(0, 1).all()
        assert np.allclose(a.k * cola(v.loc[:20221231]), a.calibracion)
        assert np.allclose(a.k * cola(v.loc[20230101:]), a.cola)
    assert x.query("tipo=='igualado'").calibracion.nunique() == 1
    assert (x.positivo <= x.retiro).all()


def test_matriz():
    x = pd.read_csv(D / "MATRIZ44.csv")
    assert x.fila.is_unique
    original = pd.read_csv(D.parent / "PARCIALES.csv").query(
        "unidad=='ATR20/op' and estado in ['SOLO_CONTEXTO','REVISAR_COSTOS']"
    )
    assert set(x.fila) == set(original.fila)
    y = x.query("situacion=='recalculada'")
    assert (y.n44 > 0).all()
    assert np.allclose(y.bruto44 - y.costo44, y.neto44, atol=2e-8)
    m = pd.read_csv(D / "MINUTO44.csv")
    assert m.fila.is_unique and len(m) == 42
    assert (m.n1.to_numpy() == y.set_index("fila").loc[m.fila, "n44"].to_numpy()).all()


def test_yen():
    y = pd.read_csv(D / "YEN_OPS44.csv.gz")
    assert all(a5_bloque(s) == "DESC" for s in y.sesion.unique())
    assert not y.duplicated(["fila", "sesion"]).any()
    for r in pd.read_csv(D / "YEN44.csv").itertuples():
        v = y[y.fila == r.fila][r.caso]
        assert len(v) == r.n and np.isclose(v.mean(), r.media)


def test_replay():
    assert indice("00:00") == 24 and indice("16:00") == 88
    a = np.zeros((4, 3, 4))
    a[:, 0] = [9, 10, 8, 9]
    u = np.full((4, 45, 4), np.nan)
    u[0, 15] = [10, 12, 9, 12]  # Stop de entrada tocado
    u[1, 15] = [10, 12, 7, 9]  # Ambas direcciones
    u[2, 15] = [11, 12, 10, 12]
    u[2, 16] = [6, 8, 5, 7]  # Hueco
    u[3, 15] = [10, 10, 9, 10]  # Sin ruptura
    r = replay(a, u, 1, 1, 3, 1.0, 1.0)
    assert np.allclose(r[:3], [-2, -2, -5]) and np.isnan(r[3])


def test_ventanas_y_sensibilidad():
    from empalmes44 import ventana

    assert ventana(
        "6J", np.array([20230303, 20230304, 20230318, 20230319])
    ).tolist() == [False, True, True, False]
    x = pd.read_csv(D / "CL_OPS44.csv.gz")
    assert (x.fuera == ~ventana("CL", x.sesion)).all()
    assert all(a5_bloque(s) == "DESC" for s in x.sesion.unique())
    m = pd.read_csv(D / "MATRIZ_K68.csv")
    assert set(m.query("doble>0").fila) == set(x.fila)
    for r in pd.read_csv(D / "CL44.csv").itertuples():
        v = x[(x.fila == r.fila) & x.fuera & (x.sesion >= 20230101)].adverso
        assert len(v) == r.n_reciente
        assert np.isclose(v.sum() - v.nlargest(5).sum(), r.adv_reciente_sin5)
