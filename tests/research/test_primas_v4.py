"""Reglas de MOTOR_V4_PRIMAS: calendario programado, sin mirar retornos ni huecos de los datos."""
import numpy as np
import pandas as pd

from edgelab.metasimu import fechas_publicacion as FP
from edgelab.metasimu import primas_v4 as PV


def _df(desde="2024-06-24", hasta="2024-07-12"):
    d = pd.bdate_range(desde, hasta)
    d = d[~d.isin(PV.feriados_nyse())]
    df = pd.DataFrame({"c": np.linspace(100, 101, len(d))}, index=d)
    df["fecha"] = df.index.strftime("%Y%m%d").astype(int)
    df["dow"] = df.index.dayofweek
    return df


def test_vispera_de_feriado():
    fer = PV.feriados_nyse("2024-01-01", "2024-12-31")
    assert pd.Timestamp("2024-07-04") in fer and pd.Timestamp("2024-03-29") in fer      # Independencia y Viernes Santo
    dias = pd.DatetimeIndex(["2024-07-03", "2024-07-05", "2024-03-28", "2024-08-30", "2024-09-03"])
    assert PV.es_vispera(dias, fer).tolist() == [True, False, True, True, False]       # el viernes antes del Día del Trabajo cuenta


def test_reglas_miran_la_proxima_sesion_y_son_simetricas():
    df = _df()
    ctx = dict(feriados=PV.feriados_nyse(), fomc=pd.DatetimeIndex(["2024-06-12", "2024-07-31"]),
               spread=pd.Series(1.0, index=pd.bdate_range("2023-01-01", "2024-12-31")))
    R = {r[0]: r for r in PV.reglas_primas(df, "TLT", ctx)}
    vis = R["PREHOL_L"][6]
    assert list(df.index[vis.to_numpy() > 0].strftime("%Y-%m-%d")) == ["2024-07-02"]  # cobra el 3-jul, víspera del 4
    for base in ("PREHOL", "PREFOMC", "FOMCCYC"):
        assert np.array_equal(R[f"{base}_L"][6].to_numpy(), -R[f"{base}_S"][6].to_numpy())
    assert "TERM_LS" in R and "TERM_LS" not in {r[0] for r in PV.reglas_primas(df, "SPY", ctx)}
    for nombre in R:
        FP.anio_regla(nombre)                                                             # toda regla tiene año de publicación


def test_semana_cero_del_ciclo_fomc():
    fomc = pd.DatetimeIndex(["2024-07-31"])
    dias = pd.DatetimeIndex(["2024-07-30", "2024-08-05", "2024-08-06", "2024-08-13"])
    # semana 0 = día −1 a +3 (30-jul a 5-ago), semana 1 desde el 6-ago, semana 2 desde el 13-ago
    assert PV.semana_par_fomc(dias, fomc, PV.feriados_nyse()).tolist() == [True, True, False, True]
