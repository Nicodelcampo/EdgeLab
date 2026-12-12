"""Generador por transferencia: reglas congeladas, filtro DESC, eventos, pooling y la corrida completa sobre datos sintéticos."""
from __future__ import annotations

import ast
import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgelab.generador_prior import transferir as T
from edgelab.holdout import a5_bloque

ROOT = Path(__file__).resolve().parents[2]


def _desc(anio_ini=2014, anio_fin=2016):
    out, d = set(), dt.date(anio_ini, 1, 1)
    while d <= dt.date(anio_fin, 12, 31):
        f = int(d.strftime("%Y%m%d"))
        if d.weekday() < 5 and a5_bloque(f) == "DESC": out.add(f)
        d += dt.timedelta(days=1)
    return out


def _m1(anio_ini=2014, anio_fin=2016, seed=0, deriva_fin_mes=0.0, paso="30min", base=100.0):
    """M1 sintético (barras de `paso`) de domingo a viernes, 18:00→17:00 NY, con todos los días hábiles (también fuera de DESC)."""
    rng = np.random.default_rng(seed); idx = []
    d = dt.date(anio_ini, 1, 1) - dt.timedelta(days=1)
    while d <= dt.date(anio_fin, 12, 31):
        if d.weekday() < 5:
            ini = pd.Timestamp(d) - pd.Timedelta(hours=6); idx.append(pd.date_range(ini, ini + pd.Timedelta(hours=22, minutes=59), freq=paso))
        d += dt.timedelta(days=1)
    t = idx[0].append(idx[1:]); n = len(t); r = rng.normal(0, 0.0008, n)
    if deriva_fin_mes:
        td = T.fecha_operativa(t); dd = td % 100; ult = pd.Series(td).groupby(td // 100).transform("max").to_numpy() % 100
        r = r + np.where(ult - dd <= 2, deriva_fin_mes, 0.0) / (23 * 60 / pd.Timedelta(paso).seconds * 60)
    c = base * np.exp(np.cumsum(r))
    return pd.DataFrame(dict(o=c, h=c, l=c, c=c), index=t)


def test_hipotesis_son_los_pares_nunca_mirados():
    h = T.hipotesis()
    assert len(h) == 12 + 8
    assert not any(s in T.POR_ID[m].mirados for m, s in h)
    assert {s for m, s in h if m == "PRE_FOMC"} == {"ZN", "ZB", "6E", "6B", "SI", "HG", "CL", "NG"}


def test_calendario_coincide_con_el_origen():
    src = (ROOT / "tools/pre_fomc_limpio_20261127.py").read_text(encoding="utf-8")
    vals = {}
    for n in ast.parse(src).body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("EXCLUDE_UNSCHED", "PRESS_1230"):
            vals[n.targets[0].id] = ast.literal_eval(n.value)
    assert vals["EXCLUDE_UNSCHED"] == T.EXCLUIR_NO_PROGRAMADOS and vals["PRESS_1230"] == T.CONFERENCIA_1230


def test_filtro_deja_solo_desc():
    desc = _desc(); M = T.filtrar_desc(_m1(), desc)
    f = np.unique(T.fecha_operativa(M.index))
    assert len(f) and all(a5_bloque(int(x)) == "DESC" for x in f)


def test_panel_diario_y_eventos_fin_de_mes():
    desc = _desc(); P = T.panel_diario(_m1(), "ES", desc)
    assert set(P["desde_fin"].unique()) >= {1, 2, 3}
    E = T.eventos_fin_mes(P, fric_pts=0.0)
    ev = E[E["tipo"] == "evento"]
    assert len(ev) > 5 and (E["tipo"] == "placebo").sum() > len(ev)
    # cada evento sale el último día hábil del mes, que es DESC
    for f in ev["fecha"]:
        assert int(P.loc[P["fecha"] == f, "desde_fin"].iat[0]) == 1 and f in desc
    # el costo resta
    E2 = T.eventos_fin_mes(P, fric_pts=0.5)
    assert (E2.loc[E2["tipo"] == "evento", "r_neto"].to_numpy() < ev["r_neto"].to_numpy()).all()


def test_roll_descarta_la_tenencia():
    desc = _desc(); P = T.panel_diario(_m1(), "ES", desc)
    base = (T.eventos_fin_mes(P, 0.0)["tipo"] == "evento").sum()
    P2 = P.copy(); P2.loc[P2["desde_fin"] == 1, "roll"] = True
    assert (T.eventos_fin_mes(P2, 0.0)["tipo"] == "evento").sum() == 0 < base


def test_pre_fomc_entrada_1400_salida_hhmm():
    desc = _desc(); P = T.panel_horario(_m1(), "ZN", desc)
    j = P.index[P["consec"]][30]; f = int(P.at[j, "fecha"])
    E = T.eventos_pre_fomc(P, {f: 1355}, fric_pts=0.0)
    e = E[E["tipo"] == "evento"]
    assert list(e["fecha"]) == [f]
    w = float(T.peso_vol(T.vol20(P).iat[j - 1]))
    assert e["r_bruto"].iat[0] == pytest.approx(w * (P.at[j, "px_1355"] / P.at[j - 1, "px_1400"] - 1))


def test_canasta_y_n_efectivo():
    rng = np.random.default_rng(1); comun = rng.normal(0, 1, 300)
    X_corr = pd.DataFrame({s: comun + rng.normal(0, 0.05, 300) for s in "ABCD"})
    X_ind = pd.DataFrame({s: rng.normal(0, 1, 300) for s in "ABCD"})
    assert T.n_efectivo(X_corr) < 1.2 and T.n_efectivo(X_ind) > 3.5
    assert T.ganancia_n(X_ind)["ganancia"] == pytest.approx(4, rel=0.25)
    assert T.ganancia_n(X_corr)["ganancia"] < 1.2
    c = T.canasta(X_ind + 0.3, B=2000)
    assert c["p"] < 0.01 and c["t"] > 3


def test_contraccion_hacia_la_clase():
    est = pd.DataFrame(dict(media=[0.5, 0.0, 0.1, 0.05], se=[0.4, 0.1, 0.1, 0.1], clase=["X", "X", "Y", "Y"]), index=list("abcd"))
    k = T.contraer(est)
    assert abs(k.at["a", "contraida"]) < 0.5            # la ruidosa se contrae
    assert k.at["a", "peso_propio"] < k.at["b", "peso_propio"]


def test_bh():
    assert T.bh([0.001, 0.2]) == [True, False] and T.bh([0.5, 0.6]) == [False, False]


def test_corrida_completa_sintetica(tmp_path, monkeypatch):
    """La herramienta entera sobre parquets sintéticos (formato NT8: índice UTC de apertura): planta una suba de fin de mes en los de
    equity y verifica que la canasta la encuentra y que no entra ninguna sesión fuera de DESC."""
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import transferencia_generador_20261211 as R
    import registro_global
    monkeypatch.setattr(registro_global, "exigir_contada", lambda p: None)
    monkeypatch.setattr(R, "OUT", tmp_path)
    monkeypatch.setattr(R, "sesiones_desc", lambda: _desc(2014, 2016))
    for i, s in enumerate(T.UNIVERSO):
        M = _m1(2014, 2016, seed=i, deriva_fin_mes=0.004 if T.CLASE[s] == "Equity_US" else 0.0, base=1e6)
        utc = M.index.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").tz_localize(None)
        M = M[~utc.isna()]; utc = utc[~utc.isna()]
        pd.DataFrame(dict(open=M.o.values, high=M.h.values, low=M.l.values, close=M.c.values, volume=1.0), index=utc).to_parquet(
            tmp_path / f"{s}_M1_nonadj_utc.parquet")
    dias = pd.bdate_range("2014-01-01", "2016-12-31")
    fomc = dias[(dias.month.isin([1, 4, 6, 7])) & (dias.day == 15)]
    pd.DataFrame(dict(is_fomc_statement_day=dias.isin(fomc)), index=dias).to_parquet(tmp_path / "us_market_events_calendar_2006_2026.parquet")
    monkeypatch.setitem(R.DESDE, "TESOROS_FIN_MES_LARGO", "2014-01-01"); monkeypatch.setitem(R.DESDE, "PRE_FOMC", "2014-01-01")
    assert R.main(["--datos", str(tmp_path), "--reps", "40"]) == 0
    E = pd.read_csv(tmp_path / "EVENTOS.csv.gz")
    assert all(a5_bloque(int(f)) == "DESC" for f in E["fecha"].unique())
    import json
    res = json.loads((tmp_path / "RESULTADO.json").read_text(encoding="utf-8"))["resultados"]
    eq = [r for r in res["TESOROS_FIN_MES_LARGO"]["por_mercado"] if r["clase"] == "Equity_US"]
    assert all(r["media"] > 0 for r in eq)
    assert res["PRE_FOMC"]["canasta_neta"]["n_fechas"] > 0


def test_misma_clase_es_el_multiplicador_de_n():
    from edgelab.generador_prior import transferir as T
    tes, pre = T.POR_ID["TESOROS_FIN_MES_LARGO"], T.POR_ID["PRE_FOMC"]
    assert T.misma_clase(tes) == ()  # ZN y ZB son toda la clase Rates del universo y ya están mirados
    assert T.misma_clase(pre) == ()  # ES NQ YM EMD RTY: toda la renta variable ya está mirada
    m = T.Mecanismo(id="X", regla="", justificacion_economica="", como_podria_refutarse="", origen=("GC",), mirados=("GC",),
                    fuente="", libro="PISTA")
    assert T.misma_clase(m) == ("SI", "HG")
    assert T.hipotesis(mecanismos=(m,), solo_misma_clase=True) == [("X", "SI"), ("X", "HG")]
    assert len(T.hipotesis(mecanismos=(m,))) == 13


def test_canasta_que_suma_solo_agrega_lo_que_sube_n_efectivo():
    from edgelab.generador_prior import transferir as T
    corr = {"ZN": {"ZB": 0.93, "GC": 0.33}, "ZB": {"ZN": 0.93, "GC": 0.30}, "GC": {"ZN": 0.33, "ZB": 0.30}}
    r = T.canasta_que_suma(["ZN"], ["ZB", "GC", "XX"], corr, minimo=0.2)
    assert r["canasta"] == ["ZN", "GC"] and r["sin_dato"] == ["XX"]
    assert "ZB" in r["descartados"] and r["descartados"]["ZB"] < 0.2
    assert 1.6 < r["n_efectivo"] < 2.0
    # dos mercados independientes suman 1 entero
    assert abs(T.n_efectivo_corr([[1, 0], [0, 1]]) - 2.0) < 1e-9


def test_canasta_que_suma_exige_origen_medido():
    import pytest
    from edgelab.generador_prior import transferir as T
    with pytest.raises(ValueError):
        T.canasta_que_suma(["ZZ"], ["ZN"], {"ZN": {}})
