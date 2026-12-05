"""Detector de cambio de contrato del M1 continuo de NT8 (edgelab/metasimu/roll_nt8.py) sobre una serie sintética chica."""
import numpy as np
import pandas as pd

from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls, reaperturas


def _serie(roll_dia: str, salto_roll: float, feriado: str, salto_feriado: float) -> pd.DataFrame:
    """Sesiones de 18:00 a 17:00 (hora de NY, velas de 5 min) de lunes a viernes; el día del roll la reapertura es a las 23:00."""
    idx, precio, filas = [], 100.0, []
    for d in pd.date_range("2024-02-25", "2024-03-31", freq="D"):
        if d.dayofweek in (4, 5):                      # sin sesión que abra viernes ni sábado
            continue
        abre = d + pd.Timedelta(hours=23 if str(d.date()) == roll_dia else 18)
        if str(d.date()) == roll_dia:
            precio += salto_roll
        if str(d.date()) == feriado:
            precio += salto_feriado
        for t in pd.date_range(abre, d + pd.Timedelta(hours=41), freq="5min", inclusive="left"):
            idx.append(t)
            filas.append((precio, precio + 0.1, precio - 0.1, precio))
            precio += 0.01
    D = pd.DataFrame(filas, columns=["o", "h", "l", "c"], index=pd.DatetimeIndex(idx))
    D["v"] = 1.0
    return D[~D.index.duplicated()].sort_index()


def test_detecta_roll_por_hora_de_reapertura_y_no_el_feriado():
    D = _serie("2024-03-14", 50.0, "2024-03-05", 8.0)
    r = reaperturas(D)
    assert (r.loc["2024-03-14 23:00", "tipo"] == "anomala")
    R = detectar_rolls(D, "ES")
    assert list(R.index) == [pd.Timestamp("2024-03-14 23:00")]
    assert abs(R["salto"].iloc[0] - 50.0) < 0.2
    A = ajustar(D, R)
    i = int(R["i"].iloc[0])
    assert abs(A["o"].iloc[i] - A["c"].iloc[i - 1]) < 0.2          # el salto del contrato desaparece
    assert np.allclose(A["c"].iloc[i:], D["c"].iloc[i:])           # el tramo vigente no se toca


def test_sin_roll_en_ventana_no_inventa():
    D = _serie("2099-01-01", 0.0, "2024-03-05", 8.0)
    assert detectar_rolls(D, "ES").empty


def test_ajuste_por_razon_conserva_retornos_porcentuales():
    D = _serie("2024-03-14", 50.0, "2024-03-05", 8.0)
    R = detectar_rolls(D, "ES")
    A = ajustar(D, R, modo="razon")
    i = int(R["i"].iloc[0])
    assert abs(A["o"].iloc[i] / A["c"].iloc[i - 1] - 1) < 2e-3
    r_d, r_a = D["c"].pct_change().iloc[1:i], A["c"].pct_change().iloc[1:i]
    assert np.allclose(r_d, r_a)                                    # antes del roll, mismos retornos en %
