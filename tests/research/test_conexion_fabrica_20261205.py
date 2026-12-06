"""Suite de verificación de la conexión transversal de módulos EdgeLab (2026-12-05)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.bloques_registro import bloques_habilitados, bloques_rechazados, cargar_estado_bloques
from edgelab.metasimu.bloques_transferidos import (
    construir_universo_futuros_d1_conectado,
    reglas_d1_transferidas,
    reglas_xsec_algocloud,
)
from edgelab.metasimu.datos_v2 import SerieActivaV2
from edgelab.metasimu.fechas_publicacion import anio_regla
from edgelab.metasimu.validador_proceso import cargar_matriz_desde_ops
from tools import proceso_generador, vias_rentabilidad
from tools.kaggle_mini_builder import bloques_contexto as _ctx  # noqa: F401
from tools.kaggle_mini_builder import bloques_gatillo as _gat  # noqa: F401
from tools.kaggle_mini_builder import bloques_stop, compositor, fase2_cpu_numba
from tools.kaggle_mini_builder.bloques_base import REGISTRO_CONTEXTOS, REGISTRO_GATILLOS, DatosMercado
from tools.kaggle_mini_builder.contratos import validar_catalogo


def _datos_sinteticos(dias: int = 120, seed: int = 7) -> DatosMercado:
    ts = []
    for d in pd.bdate_range("2023-01-02", periods=dias):
        ts += list(pd.date_range(d - pd.Timedelta(hours=6), periods=23, freq="1h"))
    ts = pd.DatetimeIndex(ts)
    rng = np.random.default_rng(seed)
    c = 100.0 + np.cumsum(rng.normal(0.0, 0.8, len(ts)))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0.05, 0.9, len(ts))
    low = np.minimum(o, c) - rng.uniform(0.05, 0.9, len(ts))
    return DatosMercado(timestamps=ts, open=o, high=h, low=low, close=c, volume=np.full(len(ts), 1000.0))


def _df_d1_fut(n: int = 180, seed: int = 10) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    fechas_dt = pd.bdate_range("2023-01-02", periods=n)
    c = 100.0 + np.cumsum(rng.normal(0.02, 1.0, n))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0.1, 1.2, n)
    low = np.minimum(o, c) - rng.uniform(0.1, 1.2, n)
    return pd.DataFrame({
        "fecha": fechas_dt.strftime("%Y%m%d").astype(np.int64),
        "dow": fechas_dt.dayofweek.to_numpy(np.int64),
        "o": o,
        "h": h,
        "l": low,
        "c": c,
        "fric_rt_pct": np.full(n, 0.0002),
    })


def test_registro_unico_bloques_y_filtros():
    reg = cargar_estado_bloques()
    assert reg["GAT_IBS_DIARIO_LONG"]["estado"] == "VALIDADO"
    hab_mb = bloques_habilitados(motor="mini_builder")
    hab_prop = bloques_habilitados(motor="mini_builder", solo_prop=True)
    rech = bloques_rechazados()
    assert "GAT_IBS_DIARIO_LONG" in hab_mb
    assert "STOP_BREAKOUT_HL" in hab_mb and "STOP_BREAKOUT_HL" in hab_prop
    assert "GAT_IBS_DIARIO_LONG" not in hab_prop  # mantiene overnight
    assert {"GAT_IBS_EXTREMO_LONG", "GAT_REBALANCEO_TOM_LONG", "H1_GENERICO_FUTUROS"} <= rech
    assert not (hab_mb & rech)


@pytest.mark.parametrize("sl,tp,trail", [(1.5, 3.0, 0.0), (2.0, 0.0, 2.0)])
def test_paridad_stop_resultado_por_entrada_vs_simulador(sl, tp, trail):
    d = _datos_sinteticos(dias=80, seed=11)
    atr = d.atr(20)
    up, lo = bloques_stop.REGISTRO_NIVELES_STOP["STOP_HIGH_LOW_ATR"](d, {"atr_w": 14, "k_atr": 0.1})
    S = np.zeros((d.n, 1), dtype=np.int8)
    N = np.full((d.n, 1), np.nan, dtype=np.float64)
    idx_l = np.arange(30, d.n - 80, 90)
    idx_s = np.arange(75, d.n - 80, 90)
    S[idx_l, 0] = 1
    N[idx_l, 0] = up[idx_l]
    S[idx_s, 0] = -1
    N[idx_s, 0] = lo[idx_s]
    fric, mb = 0.05, 16

    sim = fase2_cpu_numba.simular_estado_stop_cpu(
        d.open, d.high, d.low, d.close, atr, S, N,
        sl_atr=sl, tp_atr=tp, max_barras=mb, friccion=fric, trail_atr=trail, expiracion_barras=1,
    )
    total = 0.0
    cnt = 0
    for lado, niv, idxs in ((1, up, idx_l), (-1, lo, idx_s)):
        pts, _, act = fase2_cpu_numba.resultado_por_entrada_stop(
            d.open, d.high, d.low, d.close, atr, niv, lado, sl, tp, mb, trail, expiracion_barras=1,
        )
        act_t = idxs[act[idxs] == 1]
        cnt += len(act_t)
        total += float(np.sum((pts[act_t] - fric) / (sl * atr[act_t])))
    assert int(sim["n_trades"][0]) == cnt and cnt > 0
    assert total == pytest.approx(float(sim["pnl_R"][0]), rel=1e-9, abs=1e-9)


def test_stop_brecha_k40_sl_conservador_no_activada_y_eod():
    # 1) Brecha K40 + no activación + SL conservador
    o = np.array([100.0, 105.0, 106.0, 106.0, 106.0], dtype=np.float64)
    h = np.array([101.0, 112.0, 107.0, 107.0, 107.0], dtype=np.float64)
    low = np.array([99.0, 100.0, 105.0, 105.0, 105.0], dtype=np.float64)
    c = np.array([100.0, 106.0, 106.0, 106.0, 106.0], dtype=np.float64)
    atr = np.full(5, 2.0, dtype=np.float64)
    S = np.zeros((5, 1), dtype=np.int8)
    N = np.full((5, 1), np.nan, dtype=np.float64)
    S[0, 0] = 1
    N[0, 0] = 102.0  # open[1]=105 > 102 -> llena a 105; low[1]=100 <= sl(105 - 1.5*2=102) & high[1]=112 >= tp(109) -> gana SL conservador!

    sim = fase2_cpu_numba.simular_estado_stop_cpu(o, h, low, c, atr, S, N, sl_atr=1.5, tp_atr=2.0, max_barras=3, friccion=0.0)
    assert int(sim["n_trades"][0]) == 1
    # Entrada 105, SL = 105 - 3 = 102 -> -1.0 R exacto
    assert float(sim["pnl_R"][0]) == pytest.approx(-1.0, abs=1e-9)

    # 2) Orden no activada: high[1] < nivel -> 0 trades y 0 fricción
    N[0, 0] = 120.0
    sim_no = fase2_cpu_numba.simular_estado_stop_cpu(o, h, low, c, atr, S, N, sl_atr=1.5, tp_atr=2.0, max_barras=3, friccion=0.5)
    assert int(sim_no["n_trades"][0]) == 0
    assert float(sim_no["pnl_R"][0]) == 0.0

    # 3) Modo prop sin_overnight (cierre_eod_mask) cierra en el día
    d = _datos_sinteticos(dias=20, seed=3)
    eod = bloques_stop.mascara_cierre_sesion(d.timestamps, "16:00")
    up, _ = bloques_stop.REGISTRO_NIVELES_STOP["STOP_HIGH_LOW_ATR"](d, {"atr_w": 14, "k_atr": 0.0})
    S2 = np.ones(d.n, dtype=np.int8)
    trades = bloques_stop.simular_detalle_stop_secuencial(
        d.open, d.high, d.low, d.close, d.atr(20), S2, up,
        sl_atr=5.0, tp_atr=10.0, max_barras=48, friccion=0.0, cierre_eod_mask=eod,
    )
    assert len(trades) > 0
    for tr in trades:
        # La fecha de salida no excede la fecha calendario de entrada si hay cierre EOD antes
        assert d.timestamps[int(tr["bar_sal"])].normalize() <= d.timestamps[int(tr["bar_ent"])].normalize() + pd.Timedelta(days=1)
        assert eod[int(tr["bar_sal"])] == 1 or int(tr["bar_sal"]) - int(tr["bar_ent"]) < 23


def test_causalidad_y_monodireccionalidad_bloques_nuevos_y_catalogo_v4():
    ok, errs = validar_catalogo(ROOT / "config/mini_builder/catalogo_bloques_v4_stop.json")
    assert ok, errs

    d1 = _datos_sinteticos(dias=30, seed=5)
    corte = 350
    o2, h2, l2, c2 = d1.open.copy(), d1.high.copy(), d1.low.copy(), d1.close.copy()
    o2[corte + 1:] += 50.0
    h2[corte + 1:] += 55.0
    l2[corte + 1:] += 45.0
    c2[corte + 1:] += 50.0
    d2 = DatosMercado(timestamps=d1.timestamps, open=o2, high=h2, low=l2, close=c2, volume=d1.volume)

    for cid in ("CTX_NR7_COMPRESION", "CTX_ATR_EXPANDING", "CTX_MACD_DIR_LONG", "CTX_MACD_DIR_SHORT", "CTX_ESTACIONAL_NOV_ABR"):
        m1 = REGISTRO_CONTEXTOS[cid](d1, {})
        m2 = REGISTRO_CONTEXTOS[cid](d2, {})
        assert np.array_equal(m1[:corte + 1], m2[:corte + 1]), f"Fuga futura en {cid}"

    for gid, esp in (
        ("GAT_BREAKOUT_BB_LONG", {0, 1}), ("GAT_BREAKOUT_BB_SHORT", {0, -1}),
        ("GAT_BREAKOUT_KC_LONG", {0, 1}), ("GAT_BREAKOUT_KC_SHORT", {0, -1}),
        ("GAT_INSIDE_BAR_BO_LONG", {0, 1}), ("GAT_INSIDE_BAR_BO_SHORT", {0, -1}),
        ("GAT_NR7_BO_LONG", {0, 1}), ("GAT_NR7_BO_SHORT", {0, -1}),
    ):
        g1 = REGISTRO_GATILLOS[gid](d1, {})
        g2 = REGISTRO_GATILLOS[gid](d2, {})
        assert set(np.unique(g1)) <= esp, gid
        assert np.array_equal(g1[:corte + 1], g2[:corte + 1]), f"Fuga futura en {gid}"

    for nid in ("STOP_BREAKOUT_HL", "STOP_HIGH_LOW_ATR", "STOP_BB_BAND", "STOP_KC_CHANNEL"):
        u1, lo1 = bloques_stop.REGISTRO_NIVELES_STOP[nid](d1, {})
        u2, lo2 = bloques_stop.REGISTRO_NIVELES_STOP[nid](d2, {})
        assert np.allclose(u1[:corte + 1], u2[:corte + 1], equal_nan=True), nid
        assert np.allclose(lo1[:corte + 1], lo2[:corte + 1], equal_nan=True), nid

    tags_hab, mat_hab = compositor.construir_matriz_ctx_gat(d1, ROOT / "config/mini_builder/catalogo_bloques_v4_stop.json", solo_habilitados=True)
    assert len(tags_hab) > 0 and mat_hab.shape[0] == d1.n


def test_selector_estabilidad_y_puente_proceso_generador_ops(tmp_path):
    d = _datos_sinteticos(dias=70, seed=19)
    # Simular evaluación de candidatas reales + filtro por fricción y estabilidad
    cands = bloques_stop.evaluar_candidatas_stop(
        d,
        contextos=[{"id": "CTX_SIN_FILTRO_BASE", "parametros": {}}],
        niveles_stop=[{"id": "STOP_HIGH_LOW_ATR", "parametros": {"atr_w": 14, "k_atr": [0.1]}}],
        salidas_stop=[{"id": "SAL_SL_TP_ATR_DIR", "parametros": {"sl_atr": 2.0, "tp_atr": 4.0, "max_barras": 12}}],
        friccion=0.05,
        sin_overnight=True,
        max_friccion_r=0.08,
    )
    assert len(cands) == 2

    # Verificar que seleccionar_por_estabilidad descarta friccion_r > 0.08 o inestables
    falsa_cara = dict(cands[0], firma="CARA", friccion_r_mediana=0.20, frac_subperiodos_pos=1.0, info_mes=5.0, r_op_neto=0.5, ops_mes=20.0)
    falsa_inestable = dict(cands[0], firma="INESTABLE", friccion_r_mediana=0.02, frac_subperiodos_pos=0.25, info_mes=5.0, r_op_neto=0.5, ops_mes=20.0)
    buena = dict(cands[0], firma="BUENA", friccion_r_mediana=0.03, frac_subperiodos_pos=0.75, info_mes=2.0, r_op_neto=0.15, ops_mes=20.0)
    sel = bloques_stop.seleccionar_por_estabilidad([falsa_cara, falsa_inestable, buena], top_k=5, ops_mes_min=5.0)
    assert [x["firma"] for x in sel] == ["BUENA"]

    # Puente OPS hacia validador_proceso.cargar_matriz_desde_ops
    ops_df = proceso_generador.ops_de_mini_builder_stop({"NQ": d}, cands[:1], {"NQ": 0.05}, semillas=5, sin_overnight=True, bloque="DESC")
    assert list(ops_df.columns) == ["dia", "salida", "estrategia", "instrumento", "arquetipo", "familia", "bruto", "neto", "nulo", "semilla", "bloque"]
    p = tmp_path / "ops_stop.csv"
    ops_df.to_csv(p, index=False)
    ret, meta, extras = cargar_matriz_desde_ops(p, solo_bloques=("DESC",), excluir_nulos=False, corregir_6j=False)
    assert ret.shape[1] == 1 and len(extras["placebos_diarios"]) == 5


def test_metasimu_futuros_d1_algocloud_y_sqx_causalidad_y_pesos():
    syms = ("ES", "NQ", "YM", "ZN", "GC", "CL")
    bars = {}
    for idx, s in enumerate(syms):
        df = _df_d1_fut(n=160, seed=30 + idx)
        bars[s] = SerieActivaV2(key=s, symbol=s, timeframe="D1", asset_class="Fut", has_ohlc=True, df=df)
    cal = pd.to_datetime(bars["ES"].df["fecha"].astype(str), format="%Y%m%d")

    u = construir_universo_futuros_d1_conectado(bars, cal, include_nulls=False, solo_habilitados=True)
    cat = u["cat"]
    assert (cat["timeframe"] == "D1").all()
    assert not (cat["timeframe"] == "H1").any()
    for rname in cat["rule_name"].unique():
        assert anio_regla(rname) > 1900

    xsec = reglas_xsec_algocloud(bars, cal, solo_habilitados=True)
    assert len(xsec) == 4
    for meta, C_sub, W_sub, F_sub in xsec:
        assert (W_sub.abs().sum(axis=1) <= 1.0001).all(), meta.rule_name

    # Causalidad por prefijo sobre reglas D1 transferidas y XSEC AlgoCloud
    corte = 90
    bars_fut = {}
    for s, sa in bars.items():
        df2 = sa.df.copy()
        df2.loc[corte + 1:, ["o", "h", "l", "c"]] += 25.0
        bars_fut[s] = SerieActivaV2(key=s, symbol=s, timeframe="D1", asset_class="Fut", has_ohlc=True, df=df2)

    r1 = reglas_d1_transferidas(bars["ES"].df, "ES", solo_habilitados=True)
    r2 = reglas_d1_transferidas(bars_fut["ES"].df, "ES", solo_habilitados=True)
    for (n1, *_, s1), (n2, *_, s2) in zip(r1, r2):
        assert n1 == n2
        assert np.allclose(s1.iloc[:corte + 1], s2.iloc[:corte + 1]), f"Fuga futura en {n1}"

    x1 = reglas_xsec_algocloud(bars, cal, solo_habilitados=True)
    x2 = reglas_xsec_algocloud(bars_fut, cal, solo_habilitados=True)
    for (m1, _, w1, _), (m2, _, w2, _) in zip(x1, x2):
        assert m1.rule_name == m2.rule_name
        assert np.allclose(w1.iloc[:corte + 1], w2.iloc[:corte + 1]), f"Fuga futura en {m1.rule_name}"


def test_vias_rentabilidad_fusionar_resultados_limpios(tmp_path):
    res_dir = tmp_path / "docs/research/exp_prueba"
    res_dir.mkdir(parents=True)
    (res_dir / "RESULTADO.json").write_text(json.dumps({
        "muestras_limpias": [
            {"candidata_id": "CAND_A", "fuente": "EXP_REP_2026", "tipo": "replica", "sharpe": 0.55, "meses": 36, "h": 0.1},
            {"candidata_id": "CAND_A", "fuente": "EXP_SEL_2026", "tipo": "seleccion", "sharpe": 1.20, "meses": 60, "h": 0.0},
        ]
    }), encoding="utf-8")
    libro = {
        "candidatas": [
            {"id": "CAND_A", "prior": {"mu0": 0.0, "tau": 0.4}, "evidencias": [
                {"fuente": "EXISTENTE", "tipo": "holdout", "sharpe": 0.4, "meses": 24, "h": 0.0}
            ]}
        ]
    }
    nuevo = vias_rentabilidad.fusionar_resultados_limpios(libro, root=tmp_path)
    evs = nuevo["candidatas"][0]["evidencias"]
    assert len(evs) == 2
    assert {e["fuente"] for e in evs} == {"EXISTENTE", "EXP_REP_2026"}
    # No duplica en segunda pasada
    nuevo2 = vias_rentabilidad.fusionar_resultados_limpios(nuevo, root=tmp_path)
    assert len(nuevo2["candidatas"][0]["evidencias"]) == 2


@pytest.mark.parametrize("sl,tp,trail", [(2.0, 4.0, 0.0), (2.0, 0.0, 2.0)])
def test_K28_calibracion_stop_vs_caminata_y_simulador_calibrado(sl, tp, trail):
    # (a) Paridad exacta contra simular_estado_cpu (ya calibrado K28) cuando la orden STOP se llena al open[t+1]
    d = _datos_sinteticos(dias=100, seed=42)
    atr = d.atr(20)
    S = np.zeros((d.n, 2), dtype=np.int8)
    S[25:-5:15, 0] = 1
    S[28:-5:15, 1] = -1
    N = np.where(S > 0, -1e9, np.where(S < 0, 1e9, np.nan))
    fric, mb = 0.08, 12

    ref = fase2_cpu_numba.simular_estado_cpu(d.open, d.high, d.low, d.close, atr, S, sl_atr=sl, tp_atr=tp, max_barras=mb, friccion=fric, trail_atr=trail)
    stop = fase2_cpu_numba.simular_estado_stop_cpu(d.open, d.high, d.low, d.close, atr, S, N, sl_atr=sl, tp_atr=tp, max_barras=mb, friccion=fric, trail_atr=trail, expiracion_barras=1)
    assert np.array_equal(stop["n_trades"], ref["n_trades"])
    assert np.allclose(stop["pnl_R"], ref["pnl_R"], rtol=1e-9, atol=1e-9)

    # (b) Paridad exacta simular_detalle_stop_secuencial vs simular_estado_stop_cpu con niveles reales
    up, _ = bloques_stop.REGISTRO_NIVELES_STOP["STOP_HIGH_LOW_ATR"](d, {"atr_w": 14, "k_atr": 0.2})
    S_real = np.zeros(d.n, dtype=np.int8)
    S_real[25:-5:7] = 1
    stop_real = fase2_cpu_numba.simular_estado_stop_cpu(
        d.open, d.high, d.low, d.close, atr, S_real[:, None], up[:, None],
        sl_atr=sl, tp_atr=tp, max_barras=mb, friccion=fric, trail_atr=trail,
    )
    trades = bloques_stop.simular_detalle_stop_secuencial(
        d.open, d.high, d.low, d.close, atr, S_real, up,
        sl_atr=sl, tp_atr=tp, max_barras=mb, friccion=fric, trail_atr=trail,
    )
    assert len(trades) == int(stop_real["n_trades"][0]) and len(trades) > 0
    assert sum(t["r_neto"] for t in trades) == pytest.approx(float(stop_real["pnl_R"][0]), rel=1e-9, abs=1e-9)

    # (c) Caminata aleatoria simétrica sin deriva ni fricción (SL = TP = 2 ATR): esperanza ~ 0
    rng = np.random.default_rng(123)
    T = 4000
    pasos = rng.choice([-1.0, 1.0], size=T)
    c = 100.0 + np.cumsum(pasos)
    o = np.r_[100.0, c[:-1]]
    h = np.maximum(o, c) + 0.5
    low = np.minimum(o, c) - 0.5
    atr_rw = np.full(T, 1.5)
    S_rw = np.zeros((T, 1), dtype=np.int8)
    S_rw[10:T - 20:5, 0] = 1
    N_rw = o[:, None] + 0.25
    rw = fase2_cpu_numba.simular_estado_stop_cpu(o, h, low, c, atr_rw, S_rw, N_rw, sl_atr=2.0, tp_atr=2.0, max_barras=15, friccion=0.0)
    assert int(rw["n_trades"][0]) > 50
    assert abs(float(rw["pnl_R"][0]) / int(rw["n_trades"][0])) < 0.15


def test_mascara_cierre_sesion_cme_no_cierra_domingo():
    # Domingo 18:00..23:00 ET + Lunes 00:00..16:00 ET (sesión CME única del lunes)
    ts = pd.date_range("2024-01-07 18:00", "2024-01-08 16:00", freq="1h")
    mask = bloques_stop.mascara_cierre_sesion(ts, hora_cierre="16:00")
    domingo = ts.dayofweek == 6
    assert mask[domingo].sum() == 0
    assert mask.sum() == 1
    assert ts[mask == 1][0] == pd.Timestamp("2024-01-08 16:00")


def test_placebo_direccion_asim_sl_tp_realmente_simulado():
    # Entrada=100 (barra 1), sl_atr=1, tp_atr=3, atr=2 -> Largo SL=98 TP=106; Corto SL=102 TP=94.
    # Barra 1 hace low=99 high=103 (toca SL del corto=102, pero NO SL del largo=98).
    # Barra 2 hace high=106 low=100 (toca TP del largo=106).
    o = np.array([99.0, 100.0, 101.0, 101.0], dtype=np.float64)
    h = np.array([100.0, 103.0, 106.0, 106.0], dtype=np.float64)
    low = np.array([98.0, 99.0, 100.0, 100.0], dtype=np.float64)
    c = np.array([99.5, 101.0, 105.0, 105.0], dtype=np.float64)
    atr = np.full(4, 2.0, dtype=np.float64)
    S = np.array([1, 0, 0, 0], dtype=np.int8)
    N = np.array([99.5, np.nan, np.nan, np.nan], dtype=np.float64)
    trades = bloques_stop.simular_detalle_stop_secuencial(o, h, low, c, atr, S, N, sl_atr=1.0, tp_atr=3.0, max_barras=3, friccion=0.0)
    assert len(trades) == 1
    assert trades[0]["r_bruto"] == pytest.approx(3.0, abs=1e-9)
    assert trades[0]["r_bruto_opuesto"] == pytest.approx(-1.0, abs=1e-9)


def test_metasimu_futuros_d1_no_duplica_ibs():
    syms = ("ES", "NQ", "YM", "GC")
    bars = {s: SerieActivaV2(key=s, symbol=s, timeframe="D1", asset_class="Fut", has_ohlc=True, df=_df_d1_fut(n=120, seed=50 + i)) for i, s in enumerate(syms)}
    cal = pd.to_datetime(bars["ES"].df["fecha"].astype(str), format="%Y%m%d")
    u = construir_universo_futuros_d1_conectado(bars, cal, include_nulls=False, solo_habilitados=True)
    sids = set(u["cat"]["strat_id"].astype(str))
    assert "IBS_L__ES" in sids and "MB_IBS_NATIVO_L__ES" not in sids
    assert "IBS_S__ES" in sids and "MB_IBS_NATIVO_S__ES" not in sids
    assert "SQX_STOP_BB_HL_LS__ES" in sids and "XSEC_AC_ROC__FUT_XSEC" in sids

