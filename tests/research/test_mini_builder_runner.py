"""Tests end-to-end del loader DESC-only, nulos por sesión, runner Fase 1->2 y empaquetador Kaggle."""
from __future__ import annotations

import json
import py_compile
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from tools.kaggle_mini_builder import empacar_kaggle, loader_datos, run_kaggle_mini_builder


def test_filtrar_solo_desc_excluye_rep_y_holdout():
    fechas = pd.date_range("2020-01-02", "2026-12-15", freq="B")
    n = len(fechas)
    df = pd.DataFrame(
        {
            "timestamp": fechas,
            "open": np.full(n, 100.0),
            "high": np.full(n, 101.0),
            "low": np.full(n, 99.0),
            "close": np.full(n, 100.5),
            "volume": np.full(n, 1000.0),
        }
    )
    out = loader_datos.filtrar_solo_desc(df)
    assert not out.empty
    assert (out["timestamp"] < pd.Timestamp("2026-10-01")).all()
    bloques = {a5_bloque(int(ts.strftime("%Y%m%d"))) for ts in out["timestamp"]}
    assert bloques == {"DESC"}


def test_nulos_signo_por_sesion_preserva_calendario():
    ts = pd.date_range("2021-01-04 09:00", periods=120, freq="h")
    rng = np.random.default_rng(7)
    ret = rng.normal(0.0, 2.0, len(ts)).astype(np.float32)
    nulos = loader_datos.generar_nulos_retornos_barras(ret, ts, n_nulos=5, seed=123)
    assert nulos.shape == (5, len(ts))
    # Magnitudes idénticas barra a barra
    assert np.allclose(np.abs(nulos), np.abs(ret)[None, :])
    # Signo constante dentro de cada día de calendario
    ratios = np.where(np.abs(ret) > 1e-6, nulos[0] / ret, 1.0)
    fechas = ts.normalize()
    for d in fechas.unique():
        m = (fechas == d) & (np.abs(ret) > 1e-6)
        if m.sum() > 1:
            assert np.allclose(ratios[m], ratios[m][0])


def test_nulos_bloque_5_dias_mantiene_signo_en_bloque():
    ts = pd.date_range("2021-01-04 09:00", periods=24 * 10, freq="h")
    rng = np.random.default_rng(19)
    ret = rng.normal(0.0, 2.0, len(ts)).astype(np.float32)
    nulos = loader_datos.generar_nulos_retornos_barras(ret, ts, n_nulos=4, seed=99, bloque_dias=5)
    assert nulos.shape == (4, len(ts))
    ratios = np.where(np.abs(ret) > 1e-6, nulos[0] / ret, 1.0)
    # Primeros 5 días (120 barras) deben compartir el mismo signo
    m0 = np.abs(ret[:120]) > 1e-6
    assert np.allclose(ratios[:120][m0], ratios[:120][m0][0])


def test_nulos_con_tendencia_preserva_drift_y_forma():
    ts = pd.date_range("2020-01-02 00:00", periods=24 * 60, freq="h")
    rng = np.random.default_rng(77)
    ret = rng.normal(0.15, 0.8, len(ts)).astype(np.float32)  # drift positivo fuerte
    nulos = loader_datos.generar_nulos_con_tendencia(ret, ts, n_nulos=6, seed=101, bloque_dias=5)
    assert nulos.shape == (6, len(ts))
    assert np.isfinite(nulos).all()
    for row in nulos:
        assert abs(float(row.mean()) - float(ret.mean())) < 1e-3


def test_cargar_desde_m1nt8_sintetico_con_cross_y_holdout(tmp_path):
    ts_utc = pd.date_range("2020-01-02 14:00", periods=400, freq="30min", tz="UTC")
    # Incluir barras post-holdout para verificar recorte estricto
    ts_hold = pd.date_range("2026-10-05 14:00", periods=10, freq="30min", tz="UTC")
    ts_all = ts_utc.append(ts_hold)
    for sym, base in (("NQ", 9000.0), ("ZB", 160.0), ("ES", 3200.0)):
        df = pd.DataFrame(
            {
                "datetime": ts_all,
                "open": np.full(len(ts_all), base),
                "high": np.full(len(ts_all), base + 2.0),
                "low": np.full(len(ts_all), base - 2.0),
                "close": np.full(len(ts_all), base + 0.5),
                "volume": np.full(len(ts_all), 100.0),
            }
        )
        df.to_parquet(tmp_path / f"{sym}_M1_nonadj_utc.parquet", index=False)

    datos, fric = loader_datos.cargar_desde_m1nt8("NQ", start="2020-01-01", end="2026-12-31", freq="1h", entrada=tmp_path)
    assert datos.n > 0
    assert (datos.timestamps < pd.Timestamp("2026-10-01")).all()
    assert "ZB" in datos.cross_asset and "HERMANO" in datos.cross_asset
    assert fric > 0.0


def test_runner_local_csv_end_to_end(tmp_path):
    # Generar 2 años de barras horarias para garantizar suficientes barras DESC
    ts = pd.date_range("2020-01-02 09:00", periods=2400, freq="h")
    rng = np.random.default_rng(42)
    c = 1000.0 + np.cumsum(rng.normal(0.02, 2.0, len(ts)))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + np.abs(rng.normal(1.0, 0.5, len(ts)))
    l = np.minimum(o, c) - np.abs(rng.normal(1.0, 0.5, len(ts)))
    df = pd.DataFrame({"timestamp": ts, "open": o, "high": h, "low": l, "close": c, "volume": np.full(len(ts), 500.0)})
    csv_path = tmp_path / "mnq_h1.csv"
    df.to_csv(csv_path, index=False)

    out_dir = tmp_path / "out"
    rc = run_kaggle_mini_builder.main(
        [
            "--inst",
            "MNQ",
            "--csv",
            str(csv_path),
            "--freq",
            "1h",
            "--nulos",
            "5",
            "--activos",
            "CTX_SIN_FILTRO_BASE,CTX_COMP_ATR_BAJA,GAT_RUPTURA_RANGO_LONG,GAT_IBS_EXTREMO_LONG,SAL_HORIZONTE_FIJO_N_BARRAS",
            "--top-fase2",
            "5",
            "--sin-gpu",
            "--out-dir",
            str(out_dir),
        ]
    )
    assert rc == 0
    jpath = out_dir / "MINI_BUILDER_RESULTADOS.json"
    mpath = out_dir / "MINI_BUILDER_RESULTADOS.md"
    assert jpath.exists() and mpath.exists()
    res = json.loads(jpath.read_text(encoding="utf-8"))
    assert res["n_barras"] > 500
    assert res["total_fase1"] > 0
    assert len(res["top_mecanismos"]) > 0
    assert res["modo_nulo"] == "circular_con_tendencia"
    assert res["unidad_f2"] == "R"
    assert "q_fdr" in res["top_mecanismos"][0]
    assert "fase2_sltp" in res["top_mecanismos"][0]
    assert res["top_mecanismos"][0]["fase2_sltp"]["unidad"] == "R"
    assert "pnl_R" in res["top_mecanismos"][0]["fase2_sltp"]
    assert "fase2_trail" in res["top_mecanismos"][0]


def test_empacar_kaggle_genera_bundle_compilable(tmp_path):
    dest = tmp_path / "bundle_test.py"
    out = empacar_kaggle.empacar(dest)
    assert out.exists() and out.stat().st_size > 10_000
    py_compile.compile(str(out), doraise=True)


def test_corrida_nula_bloques_dias_y_cli(tmp_path):
    ts = pd.date_range("2020-01-02 09:00", periods=24 * 30, freq="h")
    rng = np.random.default_rng(7)
    c = 1000.0 + np.cumsum(rng.normal(0.05, 1.5, len(ts)))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + 1.0
    l = np.minimum(o, c) - 1.0
    df = pd.DataFrame({"timestamp": ts, "open": o, "high": h, "low": l, "close": c, "volume": np.full(len(ts), 100.0)})
    csv_path = tmp_path / "nq_nula.csv"
    df.to_csv(csv_path, index=False)

    out_dir = tmp_path / "out_nula"
    rc = run_kaggle_mini_builder.main(
        [
            "--inst", "NQ", "--csv", str(csv_path), "--freq", "1h", "--nulos", "3",
            "--activos", "CTX_SIN_FILTRO_BASE,GAT_RUPTURA_RANGO_LONG,SAL_HORIZONTE_FIJO_N_BARRAS",
            "--corrida-nula", "42", "--top-fase2", "3", "--sin-gpu", "--out-dir", str(out_dir),
        ]
    )
    assert rc == 0
    res = json.loads((out_dir / "MINI_BUILDER_RESULTADOS.json").read_text(encoding="utf-8"))
    assert res["corrida_nula_seed"] == 42
    assert res["n_barras"] > 100


def test_motor_mini_builder_end_to_end_sintetico(tmp_path):
    from tools.kaggle_mini_builder import run_motor_mini_builder

    ts_d = pd.date_range("2020-01-02 09:00", periods=400, freq="h")
    ts_r = pd.date_range("2022-01-03 09:00", periods=300, freq="h")
    rng = np.random.default_rng(13)
    d_desc = loader_datos.construir_datos_desde_df(
        pd.DataFrame({"timestamp": ts_d, "open": 1000 + np.cumsum(rng.normal(0, 1, 400)), "high": 1002 + np.cumsum(rng.normal(0, 1, 400)), "low": 998 + np.cumsum(rng.normal(0, 1, 400)), "close": 1001 + np.cumsum(rng.normal(0, 1, 400)), "volume": 100.0}),
        solo_desc=False,
    )
    # Garantizar invariante OHLC high >= open/close >= low
    d_desc = loader_datos.DatosMercado(d_desc.timestamps, d_desc.open, np.maximum(d_desc.open, d_desc.close) + 1.0, np.minimum(d_desc.open, d_desc.close) - 1.0, d_desc.close, d_desc.volume)
    d_rep = loader_datos.DatosMercado(
        ts_r,
        d_desc.open[:300].copy(),
        np.maximum(d_desc.open[:300], d_desc.close[:300]) + 1.0,
        np.minimum(d_desc.open[:300], d_desc.close[:300]) - 1.0,
        d_desc.close[:300].copy(),
        d_desc.volume[:300].copy(),
    )
    res = run_motor_mini_builder.correr_motor(
        "NQ",
        n_motor_nulos=2,
        nulos_internos=2,
        top_k=3,
        ops_mes_min=0.5,
        activos={"CTX_SIN_FILTRO_BASE", "GAT_RUPTURA_RANGO_LONG", "SAL_HORIZONTE_FIJO_N_BARRAS"},
        datos_desc_override=d_desc,
        datos_rep_override=d_rep,
        fric_override=0.5,
        out_dir=tmp_path / "motor_out",
    )
    assert res["n_motor_nulos"] == 2
    assert 0.0 < res["p_motor"] <= 1.0
    assert (tmp_path / "motor_out" / "MOTOR_MINI_BUILDER_NQ.json").exists()


def test_mas_de_30_hipotesis_no_nomina_candidatas():
    """2026-12-03: una grilla masiva sólo da diagnóstico (F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO)."""
    import inspect
    from tools.kaggle_mini_builder import run_kaggle_mini_builder as R
    assert R.MAX_HIPOTESIS == 30
    src = inspect.getsource(R)
    assert "exploracion_masiva = len(todos_f1) > args.max_hipotesis" in src
    assert "EXPLORACION_MASIVA_SOLO_DIAGNOSTICO" in src


def test_motor_no_cruza_huecos_entre_bloques_a5():
    """2026-12-05: las operaciones no pueden quedar abiertas a través del hueco entre meses REP sueltos."""
    from tools.kaggle_mini_builder.run_motor_mini_builder import _mascara_cruce_huecos
    ts = pd.DatetimeIndex(list(pd.date_range("2020-01-06", periods=100, freq="h")) + list(pd.date_range("2020-05-04", periods=100, freq="h")))
    m = _mascara_cruce_huecos(ts, 48)
    assert m[99] and m[51] and not m[50] and not m[100:].any()


def test_cortar_huecos_en_seleccion_anula_entradas_que_cruzan():
    from tools.kaggle_mini_builder import bloques_salida
    from tools.kaggle_mini_builder.bloques_base import DatosMercado
    ts = pd.DatetimeIndex(list(pd.date_range("2020-01-06", periods=30, freq="h")) + list(pd.date_range("2020-05-04", periods=30, freq="h")))
    c = np.r_[np.full(30, 100.0), np.full(30, 200.0)]
    d = DatosMercado(timestamps=ts, open=c, high=c, low=c, close=c, volume=np.ones(60))
    ex = np.minimum(np.arange(60) + 5, 59)
    assert bloques_salida._retornos_desde_indices(d, ex)[27] == 100.0          # motor congelado: hereda el hueco
    bloques_salida.CORTAR_HUECOS = True
    try:
        r = bloques_salida._retornos_desde_indices(d, ex)
    finally:
        bloques_salida.CORTAR_HUECOS = False
    assert np.isnan(r[27]) and r[10] == 0.0 and r[40] == 0.0


def test_partir_desc_alterna_meses():
    from tools.motor_mini_builder_mejoras_20261205 import partir_desc
    from tools.kaggle_mini_builder.bloques_base import DatosMercado
    ts = pd.date_range("2020-01-01", "2020-06-30", freq="D")
    x = np.ones(len(ts))
    A, B = partir_desc(DatosMercado(timestamps=ts, open=x, high=x, low=x, close=x, volume=x))
    assert set(A.timestamps.month) == {1, 3, 5} and set(B.timestamps.month) == {2, 4, 6}
