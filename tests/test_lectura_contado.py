import numpy as np
import pandas as pd
import pytest

from edgelab.discovery import banco_tenencia as B
from edgelab.discovery import lectura_contado as L
from edgelab.research import catalogo_condiciones as CC


def test_sqx_utc_servidor_y_utc():
    D = pd.DataFrame(dict(Date=["20240115", "20240715"], Time=["17:00:00", "16:00:00"]))
    # servidor NY+7: 17:00 servidor = 10:00 NY = 15:00 UTC en invierno; 16:00 servidor = 09:00 NY = 13:00 UTC en verano
    t = L.sqx_utc(D, "USDJPY_M1_dukas-M1-.csv")
    assert list(t) == [pd.Timestamp("2024-01-15 15:00"), pd.Timestamp("2024-07-15 13:00")]
    assert list(L.sqx_utc(D, "DEUIDXEUR-M1-.csv")) == [pd.Timestamp("2024-01-15 17:00"), pd.Timestamp("2024-07-15 16:00")]
    with pytest.raises(ValueError):
        L.sqx_utc(D, "OTRO-M1-.csv")


def test_fecha_ny_es_la_de_cme():
    idx = pd.DatetimeIndex(["2024-01-15 17:59", "2024-01-15 18:00"])
    assert list(L.fecha_ny(idx)) == [20240115, 20240116]
    assert list(L.fecha_ny(idx)) == list(CC.fecha_operativa(idx))


def test_solo_desc_corta_y_verifica():
    idx = pd.DatetimeIndex(["2024-01-15 10:00", "2024-01-16 10:00"])
    M = L.velas(idx, [1, 2], [1, 2], [1, 2], [1, 2])
    X = L.solo_desc(M, L.fecha_local(M.index), {20240115})
    assert len(X) == 1 and X.index[0].day == 15


def _dia_local(fecha: str, precio0: float) -> pd.DataFrame:
    idx = pd.date_range(f"{fecha} 08:00", f"{fecha} 21:59", freq="1min")
    p = precio0 + np.arange(len(idx)) * 0.01
    return L.velas(idx, p, p + 0.005, p - 0.005, p)


def test_momentos_local_y_ventana_del_panel():
    M = pd.concat([_dia_local("2024-01-15", 100.0), _dia_local("2024-01-16", 200.0)])
    P = L.momentos_local(M)
    assert list(P.index) == [20240115, 20240116]
    fila = P.loc[20240115]
    # 09:00 local es la vela 60 desde las 08:00
    assert fila["p_0930"] == pytest.approx(100.0 + 60 * 0.01)
    assert fila["p_1600"] == pytest.approx(100.0 + (9 * 60 + 30) * 0.01)
    assert fila["min_0930"] == 570 and fila["min_1400"] == 840 and fila["min_1600"] == 960
    for col, (lo, hi) in B.MOMENTO_MIN.items():
        assert lo <= fila["min_" + col[2:]] <= hi


def test_momentos_local_hueco_cae_fuera_de_ventana():
    M = _dia_local("2024-01-15", 100.0)
    m = M.index.hour * 60 + M.index.minute
    M = M[(m < 8 * 60 + 20) | (m > 9 * 60)]           # sin velas entre 08:20 y 09:00: la previa a las 09:00 está 40 min antes
    fila = L.momentos_local(M).loc[20240115]
    lo, hi = B.MOMENTO_MIN["p_0930"]
    assert not (lo <= fila["min_0930"] <= hi)


def test_resumen_local_agrupa_por_fecha_local_y_solo_contado():
    M = pd.concat([_dia_local("2024-01-15", 100.0), _dia_local("2024-01-16", 200.0)])
    S = CC.resumen_sesiones(L.para_resumen_local(M))
    assert list(S.index) == [20240115, 20240116]
    assert S.loc[20240115, "o"] == pytest.approx(100.0 + 60 * 0.01)                 # primera vela del contado, 09:00
    assert S.loc[20240115, "c"] == pytest.approx(100.0 + (9 * 60 + 30) * 0.01)      # última, 17:30
