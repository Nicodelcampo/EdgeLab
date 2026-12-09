"""Universo de futuros del MetaSimu (`METASIMU_FUTUROS`): 14 futuros CME del M1 de NT8, ajustados por roll (K68), en D1 de sesión y H1.

Reemplaza a las ETF y a los pesos cruzados de ETF de `datos_v2`: todo el universo son futuros que se pueden operar en una cuenta de
futuros, con la financiación ya dentro del precio (no hace falta restar la tasa, K66) y el costo canónico de `edgelab/costos.py`.

Fronteras: el lector `leer_m1nt8` corta en la apertura del TERMINAL; acá además se descarta todo lo posterior a la sesión del 2026-09-30.
Los meses HOLDOUT/EMBARGO de A5 se enmascaran en el universo (`mascara_dr_fechas_v2`), igual que en V2.

`ajuste`: "razon" (por defecto; retornos porcentuales exactos), "suma" o "ninguno" (sólo para medir la sensibilidad a K68).
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT
from edgelab.metasimu import ROOT
from edgelab.metasimu.datos_v2 import SerieActivaV2
from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls
from edgelab.research import m1_intradia, sqx_catalogo

FUTUROS = ("ES", "NQ", "YM", "RTY", "EMD", "ZN", "ZB", "6E", "6B", "GC", "SI", "HG", "CL", "NG")
CLASE = {
    **{s: "Equity_US" for s in ("ES", "NQ", "YM", "RTY", "EMD")},
    **{s: "Rates" for s in ("ZN", "ZB")},
    **{s: "FX" for s in ("6E", "6B")},
    **{s: "Metals" for s in ("GC", "SI", "HG")},
    **{s: "Energy" for s in ("CL", "NG")},
}
ESTIMADOS = ("EMD", "ZN", "ZB", "SI", "HG", "CL", "NG")      # costo canónico estimado: el pre-registro debe permitirlos (K33)
FECHA_MIN = 20060101


def barras_futuro(sym: str, tf: str, pre_path: str, ajuste: str = "razon", datos: Path | None = None, con_m1: bool = False):
    """Barras `tf` ('D1' de sesión o 'H1') del futuro `sym`, ajustadas por roll, con `fric_rt_pct` sobre el precio REAL (sin ajustar).
    `con_m1=True` devuelve `(B, m1)`, con `m1` = `sqx_catalogo.indices_m1` sobre el MISMO M1 ajustado, para que `simular` resuelva el orden
    dentro de la barra con el minuto real en vez de suponer lo peor (stop en la barra de entrada si su rango lo toca)."""
    datos = datos or ROOT / "data/m1nt8"
    D = m1_intradia.leer_m1nt8(datos / f"{sym}_M1_nonadj_utc.parquet")
    D = D[D.index < pd.Timestamp("2026-09-30 17:00:00")]
    A = D if ajuste == "ninguno" else ajustar(D, detectar_rolls(D, sym), modo=ajuste)
    B = sqx_catalogo.barras_desde_m1(A, tf)
    real = sqx_catalogo.barras_desde_m1(D, tf)["c"].reindex(B.index)
    B = B[(B["fecha"] >= FECHA_MIN) & (B["fecha"] < HOLDOUT_PRIMERA_SESION_INT)].copy()
    assert int(B["fecha"].max()) < HOLDOUT_PRIMERA_SESION_INT, f"TERMINAL en {sym} {tf}"
    with costos.estimados_permitidos(pre_path):
        pts = float(costos.friccion_rt_puntos(sym, "base"))
    B["fric_rt_pct"] = (pts / real.reindex(B.index).abs().clip(lower=1e-9)).astype(np.float64)
    return (B, sqx_catalogo.indices_m1(B, A, tf)) if con_m1 else B


def load_bars_fut(pre_path: str, ajuste: str = "razon", h1: bool = True, simbolos=None) -> Dict[str, SerieActivaV2]:
    """Universo `{clave: SerieActivaV2}`: `SYM` en D1 y `SYM_H1` en H1 (has_ohlc=True en ambos). `simbolos` None = FUTUROS."""
    simbolos = FUTUROS if simbolos is None else simbolos
    out: Dict[str, SerieActivaV2] = {}
    for s in simbolos:
        out[s] = SerieActivaV2(key=s, symbol=s, timeframe="D1", asset_class=CLASE[s], has_ohlc=True,
                               df=barras_futuro(s, "D1", pre_path, ajuste))
        if h1:
            out[f"{s}_H1"] = SerieActivaV2(key=f"{s}_H1", symbol=s, timeframe="H1", asset_class=CLASE[s], has_ohlc=True,
                                           df=barras_futuro(s, "H1", pre_path, ajuste))
    return out


def calendario(bars: Dict[str, SerieActivaV2]) -> np.ndarray:
    """Días de sesión de ES (calendario CME de índices) entre 2006-01-03 y 2026-09-30."""
    f = bars["ES"].df["fecha"].to_numpy(np.int64)
    return f[(f >= 20060103) & (f <= 20260930)]
# K68: ajusta — barras_futuro ajusta por roll_nt8 (razón por defecto; «ninguno» sólo para medir sensibilidad)
