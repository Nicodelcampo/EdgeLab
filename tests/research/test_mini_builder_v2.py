"""Catálogo v2 del Mini-Builder (2026-12-05): gatillos diarios nativos y salidas direccionales en Fase 1."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tools.kaggle_mini_builder import bloques_gatillo  # noqa: F401  (registra los gatillos)
from tools.kaggle_mini_builder import compositor, fase2_cpu_numba
from tools.kaggle_mini_builder.bloques_base import REGISTRO_GATILLOS, REGISTRO_SALIDAS, DatosMercado
from tools.kaggle_mini_builder.contratos import cargar_catalogo

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "config/mini_builder/catalogo_bloques_v2.json"


def _datos(dias: int = 60, seed: int = 0) -> DatosMercado:
    """Barras de 1 h de la sesión CME (18:00 → 16:00 NY, 23 barras) en días hábiles, paseo aleatorio."""
    ts = []
    for d in pd.bdate_range("2024-01-02", periods=dias):
        ts += list(pd.date_range(d - pd.Timedelta(hours=6), periods=23, freq="1h"))
    ts = pd.DatetimeIndex(ts)
    rng = np.random.default_rng(seed)
    c = 100 + np.cumsum(rng.normal(0, 1, len(ts)))
    o = np.r_[c[0], c[:-1]]
    h, low = np.maximum(o, c) + rng.uniform(0, 1, len(ts)), np.minimum(o, c) - rng.uniform(0, 1, len(ts))
    return DatosMercado(timestamps=ts, open=o, high=h, low=low, close=c, volume=np.ones(len(ts)))


def test_gatillos_diarios_disparan_solo_al_cierre_de_sesion():
    d = _datos()
    for gid, p in (("GAT_IBS_DIARIO_LONG", {"ibs_max": 0.3}), ("GAT_REV_DIA_DIARIO_LONG", {"dias_neg": 2, "z_ret_min": -0.5}),
                   ("GAT_TOM_DIARIO_LONG", {"dias_antes_cierre_mes": 2})):
        s = REGISTRO_GATILLOS[gid](d, p)
        assert set(np.unique(s)) <= {0, 1} and s.sum() > 0, gid
        assert (d.timestamps[s == 1].hour == 16).all(), gid             # última barra de la sesión
    tom = REGISTRO_GATILLOS["GAT_TOM_DIARIO_LONG"](d, {"dias_antes_cierre_mes": 2})
    meses = d.timestamps[tom == 1].to_period("M")
    assert len(meses) == len(set(meses))                                 # un disparo por mes


@pytest.mark.parametrize("sl,tp,trail", [(1.5, 3.0, 0.0), (2.0, 0.0, 2.0)])
def test_resultado_por_entrada_reproduce_al_simulador_calibrado(sl, tp, trail):
    d = _datos(seed=1)
    atr, fric, mb = d.atr(20), 0.25, 24
    S = np.zeros((d.n, 1), dtype=np.int8)
    S[np.arange(30, d.n - 60, 70), 0] = 1                                # señales separadas: sin solapamiento
    S[np.arange(65, d.n - 60, 70), 0] = -1
    sim = fase2_cpu_numba.simular_estado_cpu(d.open, d.high, d.low, d.close, atr, S, sl_atr=sl, tp_atr=tp, max_barras=mb,
                                             friccion=fric, trail_atr=trail)
    total = 0.0
    for lado in (1, -1):
        pts, _ = fase2_cpu_numba.resultado_por_entrada(d.open, d.high, d.low, d.close, atr, lado, sl, tp, mb, trail)
        t = np.flatnonzero(S[:, 0] == lado)
        total += float(np.sum((pts[t] - fric) / (sl * atr[t])))
    assert sim["n_trades"][0] == (S != 0).sum()
    assert total == pytest.approx(float(sim["pnl_R"][0]), rel=1e-9, abs=1e-9)


def test_fase1_direccional_usa_el_resultado_de_cada_lado(tmp_path):
    d = _datos(seed=2)
    info = REGISTRO_SALIDAS["SAL_SL_TP_ATR_DIR"](d, {"sl_atr": 1.5, "tp_atr": 3.0, "max_barras": 24}, 0.0)
    assert info["direccional"] and info["fase"] == "gpu_matricial"
    L, C = np.nan_to_num(info["retornos_brutos"]), np.nan_to_num(info["retornos_corto"])
    assert not np.allclose(L, -C)                                        # con stop el corto no es el espejo del largo
    t = np.arange(d.n)
    S = np.zeros((d.n, 2), dtype=np.float32)
    S[t % 13 == 0, 0] = 1
    S[t % 17 == 0, 1] = -1
    nul = np.zeros((3, d.n), dtype=np.float32)
    res = compositor.ejecutar_fase1(d, V2, "SAL_SL_TP_ATR_DIR", {"sl_atr": 1.5, "tp_atr": 3.0, "max_barras": 24}, usar_gpu=False,
                                    cache_ctx_gat=(["L|G", "C|G"], S), nulos_retornos_NT=nul, nulos_retornos_corto_NT=nul)
    assert {r.firma.split("|")[0] for r in res} == {"L", "C"}
    with pytest.raises(ValueError):
        compositor.ejecutar_fase1(d, V2, "SAL_SL_TP_ATR_DIR", {}, usar_gpu=False, cache_ctx_gat=(["X|G"], S[:, :1] + S[:, 1:]))
    with pytest.raises(ValueError):
        compositor.ejecutar_fase1(d, V2, "SAL_SL_TP_ATR_DIR", {}, usar_gpu=False, cache_ctx_gat=(["L|G"], S[:, :1]), nulos_retornos_NT=nul)


def test_catalogo_v2_valido_y_v1_congelado():
    v2 = cargar_catalogo(V2)
    ids = {b["id"] for k in ("contextos", "gatillos", "salidas") for b in v2[k]}
    assert {"GAT_IBS_DIARIO_LONG", "GAT_REV_DIA_DIARIO_LONG", "GAT_TOM_DIARIO_LONG", "SAL_SL_TP_ATR_DIR", "SAL_TRAILING_ATR_DIR"} <= ids
    assert "GAT_IBS_EXTREMO_LONG" not in ids
    v1 = cargar_catalogo(ROOT / "config/mini_builder/catalogo_bloques.json")
    assert v1["version"] == "1.0" and "GAT_IBS_EXTREMO_LONG" in {b["id"] for b in v1["gatillos"]}


def test_tom_ventana_dispara_el_penultimo_dia_y_sale_a_las_4_sesiones():
    d = _datos(dias=70, seed=4)
    s = REGISTRO_GATILLOS["GAT_TOM_VENTANA_LONG"](d, {"dias_restantes": 2})
    t = d.timestamps[s == 1]
    assert len(t) == len(set(t.to_period("M"))) and (t.hour == 16).all()
    for x in t:                                                          # penúltimo día hábil del mes
        hab = pd.bdate_range(x.normalize(), x.normalize() + pd.offsets.MonthEnd(0))
        assert len(hab) == 2
    info = REGISTRO_SALIDAS["SAL_N_SESIONES"](d, {"sesiones": 4}, 0.0)
    i = int(np.flatnonzero(s == 1)[0])
    ses = pd.factorize((d.timestamps + pd.Timedelta(hours=6)).normalize())[0]
    ex = int(np.flatnonzero(ses == ses[i + 1] + 3)[-1])                  # cierre de la 4.ª sesión desde la entrada
    assert info["retornos_brutos"][i] == pytest.approx(d.close[ex] - d.open[i + 1], rel=1e-6)
