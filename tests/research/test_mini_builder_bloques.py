"""Tests de cobertura, causalidad estricta (EXP-041), monodireccionalidad y compositor del Mini-Builder."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tools.kaggle_mini_builder import (
    DatosMercado,
    cargar_catalogo,
    compositor,
    ejecutar_fase1,
    fase1_gpu_matricial,
    fase2_cpu_numba,
    listar_bloques_registrados,
)
from tools.kaggle_mini_builder.bloques_base import REGISTRO_CONTEXTOS, REGISTRO_GATILLOS, REGISTRO_SALIDAS

ROOT = Path(__file__).resolve().parents[2]
CATALOGO = ROOT / "config" / "mini_builder" / "catalogo_bloques.json"
CATALOGO_V2 = ROOT / "config" / "mini_builder" / "catalogo_bloques_v2.json"
CATALOGO_V3 = ROOT / "config" / "mini_builder" / "catalogo_bloques_v3.json"
CATALOGO_V4 = ROOT / "config" / "mini_builder" / "catalogo_bloques_v4_stop.json"


def _datos_sinteticos(n: int = 300, seed: int = 7, con_cross: bool = True) -> DatosMercado:
    rng = np.random.default_rng(seed)
    ts = pd.date_range("2020-01-02 00:00", periods=n, freq="h")
    pasos = rng.normal(0.05, 1.0, n)
    close = 100.0 + np.cumsum(pasos)
    open_ = np.concatenate([[close[0]], close[:-1] + rng.normal(0.0, 0.2, n - 1)])
    spread = np.abs(rng.normal(0.8, 0.3, n)) + 0.1
    high = np.maximum(open_, close) + spread
    low = np.minimum(open_, close) - spread
    vol = rng.integers(500, 5000, n).astype(np.float64)
    cross = {}
    if con_cross:
        cross = {
            "ZB": 150.0 + np.cumsum(rng.normal(0.0, 0.4, n)),
            "IV_LOCAL": 18.0 + np.cumsum(rng.normal(0.0, 0.5, n)),
            "HERMANO": close * 0.5 + rng.normal(0.0, 0.5, n),
        }
    return DatosMercado(timestamps=ts, open=open_, high=high, low=low, close=close, volume=vol, cross_asset=cross)


def test_cobertura_total_catalogo_29_bloques():
    cat = cargar_catalogo(CATALOGO)
    reg = listar_bloques_registrados()
    ctx_cat = {b["id"] for b in cat["contextos"]}
    gat_cat = {b["id"] for b in cat["gatillos"]}
    sal_cat = {b["id"] for b in cat["salidas"]}

    assert len(ctx_cat) + len(gat_cat) + len(sal_cat) == 29              # v1 congelado
    vs = [cargar_catalogo(c) for c in (CATALOGO_V2, CATALOGO_V3, CATALOGO_V4)]  # registro = v1 ∪ v2 ∪ v3 ∪ v4
    for tipo, base in (("contextos", ctx_cat), ("gatillos", gat_cat), ("salidas", sal_cat)):
        assert base.union(*({b["id"] for b in v[tipo]} for v in vs)) == set(reg[tipo])


@pytest.mark.parametrize("catalogo", [CATALOGO, CATALOGO_V2, CATALOGO_V3, CATALOGO_V4])
def test_causalidad_estricta_todos_los_bloques(catalogo):
    """Muta las barras >= 150 con valores extremos: las señales en [:150] deben ser bit-a-bit idénticas."""
    cat = cargar_catalogo(catalogo)
    orig = _datos_sinteticos(n=300, seed=11, con_cross=True)

    corte = 150
    o2, h2, l2, c2, v2 = (arr.copy() for arr in (orig.open, orig.high, orig.low, orig.close, orig.volume))
    o2[corte:] *= 50.0
    h2[corte:] *= 50.0
    l2[corte:] *= 0.2
    c2[corte:] *= 40.0
    v2[corte:] *= 100.0
    cross2 = {k: v.copy() for k, v in orig.cross_asset.items()}
    for k in cross2:
        cross2[k][corte:] *= 25.0
    mutado = DatosMercado(timestamps=orig.timestamps, open=o2, high=h2, low=l2, close=c2, volume=v2, cross_asset=cross2)

    for b in cat["contextos"]:
        fn = REGISTRO_CONTEXTOS[b["id"]]
        for p in compositor.expandir_celdas(b.get("parametros")):
            out1 = fn(orig, p)
            out2 = fn(mutado, p)
            assert np.array_equal(out1[:corte], out2[:corte]), f"Fuga futura en contexto {b['id']} ({p})"

    for b in cat["gatillos"]:
        fn = REGISTRO_GATILLOS[b["id"]]
        for p in compositor.expandir_celdas(b.get("parametros")):
            out1 = fn(orig, p)
            out2 = fn(mutado, p)
            assert np.array_equal(out1[:corte], out2[:corte]), f"Fuga futura en gatillo {b['id']} ({p})"


@pytest.mark.parametrize("catalogo", [CATALOGO, CATALOGO_V2, CATALOGO_V3])
def test_monodireccionalidad_estricta_todos_los_gatillos(catalogo):
    cat = cargar_catalogo(catalogo)
    datos = _datos_sinteticos(n=350, seed=29, con_cross=True)
    for b in cat["gatillos"]:
        bid = b["id"]
        fn = REGISTRO_GATILLOS[bid]
        for p in compositor.expandir_celdas(b.get("parametros")):
            sig = fn(datos, p)
            assert sig.dtype == np.int8
            vals = set(np.unique(sig).tolist())
            if bid.endswith("_LONG"):
                assert vals.issubset({0, 1}), f"{bid} emitió señales short: {vals}"
            elif bid.endswith("_SHORT"):
                assert vals.issubset({0, -1}), f"{bid} emitió señales long: {vals}"
            else:
                pytest.fail(f"Gatillo sin sufijo _LONG/_SHORT: {bid}")


def test_bloques_cross_asset_sin_datos_no_fallan():
    cat = cargar_catalogo(CATALOGO)
    datos = _datos_sinteticos(n=200, seed=3, con_cross=False)
    for b in cat["contextos"]:
        for p in compositor.expandir_celdas(b.get("parametros")):
            out = REGISTRO_CONTEXTOS[b["id"]](datos, p)
            assert out.shape == (200,) and out.dtype == bool
    for b in cat["gatillos"]:
        for p in compositor.expandir_celdas(b.get("parametros")):
            out = REGISTRO_GATILLOS[b["id"]](datos, p)
            assert out.shape == (200,) and out.dtype == np.int8


def test_compositor_toggle_on_off_y_fase1_end_to_end():
    datos = _datos_sinteticos(n=350, seed=99, con_cross=True)
    activos = {"CTX_SIN_FILTRO_BASE", "CTX_COMP_ATR_BAJA", "GAT_RUPTURA_RANGO_LONG", "GAT_IBS_EXTREMO_LONG"}
    rng = np.random.default_rng(100)
    nulos = rng.normal(0.0, 1.5, (5, datos.n)).astype(np.float32)

    res = ejecutar_fase1(
        datos,
        CATALOGO,
        salida_id="SAL_HORIZONTE_FIJO_N_BARRAS",
        salida_params={"barras": 4},
        friccion=0.1,
        activos=activos,
        nulos_retornos_NT=nulos,
        usar_gpu=False,
    )
    # CTX_SIN_FILTRO_BASE (1) + CTX_COMP_ATR_BAJA (8) = 9 contextos
    # GAT_RUPTURA_RANGO_LONG (3) + GAT_IBS_EXTREMO_LONG (2) = 5 gatillos -> 45 combinaciones
    assert len(res) == 45
    assert all(r.firma.endswith("SAL_HORIZONTE_FIJO_N_BARRAS(barras=4)") for r in res)
    assert all(0.0 <= r.pctl_nulo <= 1.0 and np.isfinite(r.delta_t) for r in res)
    # Ordenamiento por (pctl_nulo, delta_t, t_real)
    claves = [(r.pctl_nulo, r.delta_t, r.t_real) for r in res]
    assert claves == sorted(claves, reverse=True)


def test_fase1_agregacion_diaria_no_solapada_y_piso_lift():
    # 10 días con 10 barras/día; 5 episodios (0->1) de 5 barras cada uno -> 5 ops en 10/21 meses
    T = 100
    fechas = np.repeat(np.arange(10, dtype=np.int64), 10)
    S = np.zeros((T, 1), dtype=np.float32)
    for d in range(0, 10, 2):
        S[d * 10 : d * 10 + 5, 0] = 1.0
    R = np.full(T, 0.5, dtype=np.float32)
    nulos = np.zeros((5, T), dtype=np.float32)  # t_max_nulo = 0 -> denom_lift debe tener piso 0.50

    res = fase1_gpu_matricial.evaluar_matriz_gpu_o_numpy(
        S, R, nulos_retornos_NT=nulos, usar_gpu=False, friccion=0.0, fechas_T=fechas
    )
    assert res["ops_mes"][0] == pytest.approx(5.0 / (10.0 / 21.0), rel=1e-4)
    assert res["t_real"][0] > 0.0
    assert res["lift_vs_max_nulo"][0] == pytest.approx(res["t_real"][0] / 0.50, rel=1e-4)
    assert res["delta_t"][0] == pytest.approx(res["t_real"][0], rel=1e-4)
    assert res["pctl_nulo"][0] == pytest.approx(1.0)


def test_friccion_simetrica_en_shorts():
    S = np.array([[1.0, -1.0], [1.0, -1.0], [0.0, 0.0]], dtype=np.float32)
    R = np.array([1.0, 1.0, 1.0], dtype=np.float32)
    # Long con R=1 y fric=0.2 gana 0.8; Short con R=1 y fric=0.2 pierde 1.2 -> t_real[1] < 0
    res = fase1_gpu_matricial.evaluar_matriz_gpu_o_numpy(S, R, usar_gpu=False, friccion=0.2)
    assert res["t_real"][0] > 0.0
    assert res["t_real"][1] < 0.0


def test_fase2_trailing_atr_conservador():
    T = 40
    open_ = np.linspace(100.0, 115.0, T)
    high = open_ + 1.0
    low = open_ - 0.5
    close = open_ + 0.4
    # En barra 15 el mercado revierte fuerte para disparar el trailing stop
    low[15:] = 90.0
    high[15:] = 91.0
    close[15:] = 90.5
    atr = np.full(T, 2.0)
    senales = np.zeros((T, 1), dtype=np.int8)
    senales[2, 0] = 1

    sal_cfg = REGISTRO_SALIDAS["SAL_TRAILING_ATR_SEGURO"](_datos_sinteticos(T), {"trail_atr": 1.5, "max_barras": 30}, friccion=0.2)
    res = fase2_cpu_numba.simular_estado_cpu(
        open_, high, low, close, atr, senales,
        sl_atr=sal_cfg["sl_atr"], tp_atr=sal_cfg["tp_atr"],
        max_barras=sal_cfg["max_barras"], friccion=sal_cfg["friccion"],
        trail_atr=sal_cfg["trail_atr"],
    )
    assert res["n_trades"][0] == 1
    assert res["pnl_total"][0] > 0.0
    assert res["unidad"] == "R"
    assert res["pnl_R"][0] == pytest.approx(res["pnl_total"][0])
    assert "t_trade" in res and "max_dd" in res
    assert np.isfinite(res["t_trade"][0]) and res["max_dd_R"][0] >= 0.0


def test_fase2_invariante_a_escala_en_unidades_R():
    T = 80
    rng = np.random.default_rng(71)
    c = 100.0 + np.cumsum(rng.normal(0.05, 1.0, T))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + 0.8
    l = np.minimum(o, c) - 0.8
    atr = np.full(T, 2.0)
    senales = np.zeros((T, 1), dtype=np.int8)
    senales[[5, 25, 45], 0] = 1
    fric = 0.2

    r1 = fase2_cpu_numba.simular_estado_cpu(o, h, l, c, atr, senales, sl_atr=1.5, tp_atr=3.0, max_barras=15, friccion=fric)
    r10 = fase2_cpu_numba.simular_estado_cpu(
        o * 10.0, h * 10.0, l * 10.0, c * 10.0, atr * 10.0, senales, sl_atr=1.5, tp_atr=3.0, max_barras=15, friccion=fric * 10.0
    )
    assert r1["unidad"] == "R" and r10["unidad"] == "R"
    assert r1["n_trades"][0] == r10["n_trades"][0] > 0
    assert r1["pnl_R"][0] == pytest.approx(r10["pnl_R"][0], rel=1e-6)
    assert r1["t_trade"][0] == pytest.approx(r10["t_trade"][0], rel=1e-6)
    assert r1["max_dd_R"][0] == pytest.approx(r10["max_dd_R"][0], rel=1e-6)


def test_K28_calibracion_fase2_vs_caminata_y_ejecucion():
    """K28: (a) sesgo cero en caminata aleatoria simétrica; (b) paridad en R contra edgelab/research/ejecucion.py."""
    from edgelab.research import ejecucion as EJ, grilla_generica as GG, sintetico

    # (a) Caminata simétrica sin deriva: media en R cercana a 0 (5 semillas × ~150 trades)
    medias = []
    for seed in (3, 4, 5, 6, 7):
        rng = np.random.default_rng(seed)
        T = 4000
        pasos = rng.normal(0.0, 1.0, T)
        c = 1000.0 + np.cumsum(pasos)
        o = np.r_[c[0], c[:-1]]
        h = np.maximum(o, c) + 0.4
        l = np.minimum(o, c) - 0.4
        atr = np.full(T, 2.0)
        senales = np.zeros((T, 1), dtype=np.int8)
        idx = np.arange(10, T - 30, 25)
        senales[idx, 0] = rng.choice([-1, 1], size=len(idx))
        res = fase2_cpu_numba.simular_estado_cpu(o, h, l, c, atr, senales, sl_atr=1.5, tp_atr=1.5, max_barras=20, friccion=0.0)
        medias.append(res["pnl_R"][0] / max(int(res["n_trades"][0]), 1))
    assert abs(float(np.mean(medias))) < 0.08, medias

    # (b) Paridad en R contra el motor único edgelab/research/ejecucion.py (en modo M1 continuo)
    ctx_raw = GG.contexto_m1(sintetico.bloques(dias=8, planta=False, seed=11), tick=0.25)
    ctx_m1 = EJ._como_m1(ctx_raw)
    o = ctx_m1["o"].astype(np.float64)
    h = ctx_m1["h"].astype(np.float64)
    l = ctx_m1["l"].astype(np.float64)
    c = ctx_m1["c"].astype(np.float64)
    T = len(o)
    atr = np.full(T, 4.0)
    sl_atr, tp_atr = 1.5, 3.0

    # Disparos espaciados dentro del mismo tramo continuo (sin salto de sesión)
    ks = np.array([20, 140], dtype=np.int64)
    senales = np.zeros((T, 1), dtype=np.int8)
    senales[ks, 0] = 1
    res_f2 = fase2_cpu_numba.simular_estado_cpu(o, h, l, c, atr, senales, sl_atr=sl_atr, tp_atr=tp_atr, max_barras=240, friccion=0.0)

    ent = o[ks + 1]
    D = pd.DataFrame({
        "k": ks,
        "lado": np.ones(len(ks), dtype=np.int64),
        "ref": ent + tp_atr * atr[ks],
        "ext": ent - sl_atr * atr[ks],
        "rg": atr[ks],
        "col_obj": ent + tp_atr * atr[ks],
        "col_stop": ent - sl_atr * atr[ks],
    })
    out_ej = EJ.desenlaces(D, ctx_m1, [("PRECIOS", "col_obj", "col_stop")])
    col_r = f"r_{EJ.nombre(('PRECIOS', 'col_obj', 'col_stop'))}"
    r_ej = out_ej[col_r].dropna().to_numpy(dtype=np.float64)
    assert res_f2["n_trades"][0] == len(r_ej)
    assert res_f2["pnl_R"][0] == pytest.approx(float(r_ej.sum()), abs=0.15)


def test_nan_en_precios_y_atr_no_contamina_metricas():
    datos = _datos_sinteticos(n=180, seed=55, con_cross=False)
    c_nan = datos.close.copy()
    c_nan[50] = np.nan
    dm_nan = DatosMercado(datos.timestamps, datos.open, datos.high, datos.low, c_nan, datos.volume)
    res_f1 = ejecutar_fase1(
        dm_nan,
        CATALOGO,
        salida_id="SAL_HORIZONTE_FIJO_N_BARRAS",
        salida_params={"barras": 4},
        friccion=0.1,
        activos={"CTX_SIN_FILTRO_BASE", "GAT_RUPTURA_RANGO_LONG"},
        usar_gpu=False,
    )
    assert res_f1
    assert all(np.isfinite(r.t_real) and np.isfinite(r.lift_vs_max_nulo) for r in res_f1)

    T = 30
    atr_nan = np.full(T, 2.0)
    atr_nan[5] = np.nan
    senales = np.zeros((T, 1), dtype=np.int8)
    senales[5, 0] = 1
    res_f2 = fase2_cpu_numba.simular_estado_cpu(
        np.full(T, 100.0),
        np.full(T, 102.0),
        np.full(T, 98.0),
        np.full(T, 100.0),
        atr_nan,
        senales,
        sl_atr=1.5,
        tp_atr=3.0,
        max_barras=10,
        friccion=0.1,
    )
    assert res_f2["n_trades"][0] == 0
    assert res_f2["pnl_total"][0] == pytest.approx(0.0)
