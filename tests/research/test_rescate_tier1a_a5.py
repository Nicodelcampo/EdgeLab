"""Tests unitarios de `tools/rescate_tier1a_a5.py` (gobernanza A5, _any_lv, paridad Windows int64, geometría y CVGAP2)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from edgelab import holdout
from edgelab.research import cvgap2, grilla_masiva as GM
from tools import rescate_tier1a_a5 as RT


def test_cargar_ctx_rechaza_terminal():
    with pytest.raises(ValueError, match="TERMINAL"):
        RT.cargar_ctx_m1("ES", 0.25, d0=20250102, d1=20261001)


def test_filtrar_disparos_a5_solo_desc_y_rep():
    ses = np.array([20250106, 20250205, 20250305, 20250407, 20250506, 20250605], dtype=np.int64)
    ctx = {"ses": ses}
    D = pd.DataFrame({"k": np.arange(len(ses), dtype=np.int64)})
    vis = RT.filtrar_disparos_a5(D, ctx, "TEST_A5")
    assert len(vis) > 0
    assert set(vis["bloque"]).issubset({"DESC", "REP"})
    for s in vis["ses"]:
        assert holdout.a5_bloque(int(s)) in ("DESC", "REP")


def test_any_lv_y_mascara_todos_los_modos():
    p_grp = GM.Perilla("g", 3, "grupo")
    p_eq = GM.Perilla("e", 3, "eq_any")
    p_ext = GM.Perilla("x", 3, "extremos")
    p_le = GM.Perilla("l", 3, "le")
    p_ge = GM.Perilla("m", 3, "ge")
    idx = [np.array([0, 1, 2]), np.array([0, 1, 2]), np.array([0, 1, 2]), np.array([0, 1, 2]), np.array([0, 1, 2])]
    assert RT._any_lv(p_eq) == 3
    assert RT._any_lv(p_ext) == 2
    assert RT._any_lv(p_le) == 2
    assert RT._any_lv(p_ge) == 0
    m = GM.mascara([p_grp, p_eq, p_ext, p_le, p_ge], idx, (1, RT._any_lv(p_eq), RT._any_lv(p_ext), RT._any_lv(p_le), RT._any_lv(p_ge)))
    assert m.tolist() == [False, True, False]


def test_compuerta_friccion_y_simes():
    ses = np.array([20240103 + i for i in range(10)], dtype=np.int64)
    rb = np.full(10, 0.20)
    rn = np.where(np.arange(10) < 5, 0.15, -0.05)
    ra = rn - 0.03
    fr = np.where(np.arange(10) < 5, 0.04, 0.12)
    st_ok = RT._metricas_subconjunto(ses, rb, rn, ra, fr, fr <= RT.FRIC_MAX_R)
    assert st_ok["n"] == 5
    assert st_ok["neto"] == pytest.approx(0.15)
    q, p_s = RT._bh([0.01, 0.20, 0.50, 0.90])
    assert p_s == pytest.approx(0.04)
    assert q[0] == pytest.approx(0.04)


_SIN_M1 = pytest.mark.skipif(not (RT.DATA_M1 / "GC_M1_nonadj_utc.parquet").exists() or not (RT.DATA_M1 / "ES_M1_nonadj_utc.parquet").exists(), reason="M1 NT8 local ausente (dato gitignorado, no esta en CI)")


@_SIN_M1
def test_bloques_m1nt8_paridad_exacta_parquet_en_windows():
    """Regresión crítica: evita overflow int32 de numpy en `[0,15,30,45] * 1_000_000_000` en Windows."""
    ctx = RT.cargar_ctx_m1("GC", 0.10, d0=20240102, d1=20240104)
    ts_utc = pd.to_datetime(ctx["t"] - 60, unit="s", utc=True).tz_convert(None)
    raw = pd.read_parquet(RT.DATA_M1 / "GC_M1_nonadj_utc.parquet").loc["2024-01-02 14:40:00":"2024-01-02 14:44:00"]
    for dt_ts, row in raw.iterrows():
        i = int(np.flatnonzero(ts_utc == dt_ts)[0])
        assert ctx["o"][i] == pytest.approx(float(row["open"]), abs=1e-6)
        assert ctx["h"][i] == pytest.approx(float(row["high"]), abs=1e-6)
        assert ctx["l"][i] == pytest.approx(float(row["low"]), abs=1e-6)
        assert ctx["c"][i] == pytest.approx(float(row["close"]), abs=1e-6)


def test_guarda_geometria_invertida():
    sim_ctx = {"o": np.array([100.0, 110.0]), "tick": 0.25}
    O = np.array([
        [0, 0, 0, 2, 1.0, 100.0, 95.0, 110.0, 0.0],
        [1, 0, 0, 2, 1.0, 100.0, 112.0, 115.0, 0.0],
    ])
    fb = np.array([0, 1], dtype=np.int64)
    g = RT._geo_valida(O, fb, sim_ctx)
    assert g.tolist() == [True, False]


def test_simular_cierre_linea_rechaza_gap_mas_alla_del_stop():
    from edgelab.research import areas_expansion as AX
    n = 3
    o = np.array([100.0, 112.0, 112.0], dtype=float)
    h = np.array([101.0, 115.0, 113.0], dtype=float)
    l = np.array([99.0, 110.0, 111.0], dtype=float)
    c = np.array([100.0, 114.0, 112.0], dtype=float)
    ses = np.array([20250102, 20250102, 20250102], dtype=np.int64)
    tpx = np.array([], dtype=float)
    tstart = np.zeros(n + 1, dtype=np.int64)
    lin = np.empty((0, n), dtype=float)
    pnl, amb, fb, xb = AX.simular_cierre_linea(
        np.array([0], dtype=np.int64), np.array([1.0]), np.array([2], dtype=np.int8), np.array([100.0]),
        np.array([113.0]), np.array([120.0]), np.array([0.0]),
        o, h, l, c, ses, 0.25, tpx, tstart,
        lin, np.array([-1], dtype=np.int64), np.array([0.0]),
        tope_barras=10, aper=np.zeros(0, dtype=bool),
    )
    assert np.isnan(pnl[0])
    assert int(fb[0]) == -1


@_SIN_M1
def test_cvgap2_q1_2025_evalua_vecindad_no_vacia():
    ctx = RT.cargar_ctx_m1("ES", 0.25, d0=20250102, d1=20250331)
    r = RT.evaluar_familia_a5("SMOKE_CVGAP2", cvgap2, ctx, "ES", RT._construir_celdas_cvgap2, k_top=3)
    assert r["disparos_vecindad"] > 0
    assert r["vecindad_desc_ok_eval"] > 0
    if r["finalistas"]:
        fin = r["finalistas"][0]
        assert "diag_r_pts_desc" in fin and "diag_r_pts_rep" in fin
        assert "buckets_stop_desc" in fin and "buckets_stop_rep" in fin
