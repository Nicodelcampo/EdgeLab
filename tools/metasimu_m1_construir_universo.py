#!/usr/bin/env python3
"""Módulo 1 (`META_SIMULADOR_EDGELAB`): construye y cachea el universo 20y multi-activo/D1+H1 y sella HOLDOUT A5 en NaN."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from edgelab.metasimu import CACHE_DIR, PRE_PATH  # noqa: E402
from edgelab.metasimu.datos import load_or_build_bars, mascara_dr_fechas, verificar_universo_sin_holdout  # noqa: E402
from edgelab.metasimu.generador import generate_universe  # noqa: E402
from registro_global import exigir_contada  # noqa: E402


def build_and_save() -> dict:
    exigir_contada(PRE_PATH)
    t0 = time.time()
    bars = load_or_build_bars(use_cache=True, include_fx_h1=True)
    print(f"Barras cargadas/cacheadas: {len(bars)} series en {time.time()-t0:.1f}s", flush=True)

    # Calendario común de sesiones hábiles basado en SPY (< 2026-10-01)
    cal_fechas = bars["SPY"].df["fecha"].to_numpy(np.int64)
    cal_fechas = cal_fechas[(cal_fechas >= 20060103) & (cal_fechas <= 20260930)]
    cal_dt = pd.to_datetime(cal_fechas.astype(str), format="%Y%m%d")

    t1 = time.time()
    cat, R1, R2, TR = generate_universe(bars, cal_dt, include_null=True)
    print(f"Universo generado: {len(cat)} estrategias ({int((~cat['is_null']).sum())} reales + {int(cat['is_null'].sum())} nulas) en {time.time()-t1:.1f}s", flush=True)

    # Sellar HOLDOUT A5 y EMBARGO en NaN antes de persistir
    mask_dr = mascara_dr_fechas(cal_fechas)
    verificar_universo_sin_holdout(cal_fechas, mask_dr)
    R1_sealed = R1.copy()
    R2_sealed = R2.copy()
    TR_sealed = TR.copy()
    R1_sealed[~mask_dr, :] = np.nan
    R2_sealed[~mask_dr, :] = np.nan
    TR_sealed[~mask_dr, :] = np.nan

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cat.to_parquet(CACHE_DIR / "catalogo_v1.parquet", index=False)
    np.savez_compressed(
        CACHE_DIR / "universo_base_v1.npz",
        fechas_int=cal_fechas,
        mask_dr=mask_dr,
        R1=R1_sealed,
        R2=R2_sealed,
        TR=TR_sealed,
    )

    summary = {
        "n_series_activas": len(bars),
        "n_d1": sum(1 for v in bars.values() if v.timeframe == "D1"),
        "n_h1": sum(1 for v in bars.values() if v.timeframe == "H1"),
        "n_dias_cal": int(len(cal_fechas)),
        "n_dias_dr_activos": int(mask_dr.sum()),
        "n_dias_a5_sellados": int((~mask_dr).sum()),
        "n_estrategias_total": int(len(cat)),
        "n_reales": int((~cat["is_null"]).sum()),
        "n_edgelab_prior": int((cat["is_edgelab_prior"] & (~cat["is_null"])).sum()),
        "n_nulas": int(cat["is_null"].sum()),
        "por_arquetipo_reales": cat[~cat["is_null"]].groupby("archetype").size().to_dict(),
        "por_tf_reales": cat[~cat["is_null"]].groupby("timeframe").size().to_dict(),
        "elapsed_s": round(time.time() - t0, 1),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    build_and_save()
