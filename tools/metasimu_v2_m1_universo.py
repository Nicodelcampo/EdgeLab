#!/usr/bin/env python3
"""Módulo V2-M1 (`META_SIMULADOR_EDGELAB_V2`): construye o enriquece universo 56 series 20y + timing 100 despl. + estado macro + guarda A5."""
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

from edgelab.metasimu import CACHE_DIR  # noqa: E402
from edgelab.metasimu.datos_v2 import (  # noqa: E402
    PRE_PATH_V2,
    load_macro_state_daily,
    load_or_build_bars_v2,
    mascara_dr_fechas_v2,
    verificar_sin_holdout_v2,
)
from edgelab.metasimu.generador_v2 import generate_universe_v2  # noqa: E402
from registro_global import exigir_contada  # noqa: E402


def main() -> int:
    exigir_contada(PRE_PATH_V2)
    t0 = time.time()
    bars = load_or_build_bars_v2(use_cache=True)
    print(f"V2 barras cargadas/cacheadas: {len(bars)} series en {time.time()-t0:.1f}s", flush=True)

    cal_fechas = bars["SPY"].df["fecha"].to_numpy(np.int64)
    cal_fechas = cal_fechas[(cal_fechas >= 20060103) & (cal_fechas <= 20260930)]
    cal_dt = pd.to_datetime(cal_fechas.astype(str), format="%Y%m%d")
    mask_dr = mascara_dr_fechas_v2(cal_fechas)
    verificar_sin_holdout_v2(cal_fechas, mask_dr)

    cat_path = CACHE_DIR / "catalogo_v2.parquet"
    npz_path = CACHE_DIR / "universo_v2.npz"

    # Si ya existe universo_v2.npz completo (reales + NULO_SIM + NULO_DIR), recalcular SOLO las reales con timing_100 en ~25s!
    if cat_path.exists() and npz_path.exists():
        cat_old = pd.read_parquet(cat_path)
        z_old = np.load(npz_path)
        if np.array_equal(z_old["fechas_int"], cal_fechas) and len(cat_old) == z_old["r1"].shape[1]:
            if "r_timing" in z_old and "r_expo" in z_old:
                print(f"universo_v2.npz ya incluye r_timing y r_expo ({len(cat_old)} estrategias); nada que reconstruir.", flush=True)
                return 0

            t1 = time.time()
            uni_reales = generate_universe_v2(bars, cal_dt, include_nulls=False, save_h1_pos_dir="NONE", compute_timing_100=True)
            real_cat = uni_reales["cat"]
            real_map = {sid: i for i, sid in enumerate(real_cat["strat_id"])}

            old_data = {k: z_old[k] for k in z_old.files}
            n_rows, n_cols = old_data["r1"].shape
            r_timing = np.zeros((n_rows, n_cols), dtype=np.float32)
            r_expo = np.zeros((n_rows, n_cols), dtype=np.float32)

            max_par_diff = 0.0
            for j, row in enumerate(cat_old.itertuples(index=False)):
                if row.null_kind == "REAL":
                    ri = real_map[row.strat_id]
                    r1_new = uni_reales["r1"][:, ri].copy()
                    r1_new[~mask_dr] = np.nan
                    diff = np.nanmax(np.abs(np.nan_to_num(r1_new) - np.nan_to_num(old_data["r1"][:, j])))
                    max_par_diff = max(max_par_diff, float(diff))
                    r_timing[:, j] = uni_reales["r_timing"][:, ri]
                    r_expo[:, j] = uni_reales["r_expo"][:, ri]

            r_timing[~mask_dr, :] = np.nan
            r_expo[~mask_dr, :] = np.nan
            old_data["r_timing"] = r_timing
            old_data["r_expo"] = r_expo
            np.savez_compressed(npz_path, **old_data)
            print(f"Enriquecido universo_v2.npz con r_timing/r_expo (100 despl.) en {time.time()-t1:.1f}s | max_par_diff={max_par_diff:.2e}", flush=True)
            return 0

    t1 = time.time()
    uni = generate_universe_v2(bars, cal_dt, include_nulls=True, compute_timing_100=True)
    cat = uni["cat"]
    print(
        f"Universo V2 generado: {len(cat)} estrategias "
        f"({int((cat['null_kind'] == 'REAL').sum())} reales, "
        f"{int((cat['null_kind'] == 'NULO_SIM').sum())} NULO_SIM, "
        f"{int((cat['null_kind'] == 'NULO_DIR').sum())} NULO_DIR) en {time.time()-t1:.1f}s",
        flush=True,
    )

    macro = load_macro_state_daily(cal_dt)
    sealed = {}
    for k in ("r1", "r_dyn", "r2", "r_delay1", "r_alpha", "r_timing", "r_expo", "p_daily", "tr", "asset_ret10", "asset_f1", "asset_fdyn", "asset_f2"):
        arr = uni[k].copy()
        arr[~mask_dr, :] = np.nan
        sealed[k] = arr

    vix_arr = macro["vix_prev"].to_numpy(np.float32)
    vixr_arr = macro["vix_ratio_prev"].to_numpy(np.float32)
    ys_arr = macro["yield_slope_prev"].to_numpy(np.float32)
    for arr in (vix_arr, vixr_arr, ys_arr):
        arr[~mask_dr] = np.nan

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cat.to_parquet(cat_path, index=False)
    np.savez_compressed(
        npz_path,
        fechas_int=cal_fechas,
        mask_dr=mask_dr,
        asset_keys=uni["asset_keys"],
        vix_prev=vix_arr,
        vix_ratio_prev=vixr_arr,
        yield_slope_prev=ys_arr,
        **sealed,
    )

    reales = cat[cat["null_kind"] == "REAL"]
    sym_p = reales[reales["is_prior_sym"]]
    summary = {
        "n_series_activas": len(bars),
        "n_d1": sum(1 for v in bars.values() if v.timeframe == "D1"),
        "n_h1": sum(1 for v in bars.values() if v.timeframe == "H1"),
        "n_dias_cal": int(len(cal_fechas)),
        "n_dias_dr": int(mask_dr.sum()),
        "n_dias_a5_sellados": int((~mask_dr).sum()),
        "n_estrategias_total": int(len(cat)),
        "n_reales": int(len(reales)),
        "n_prior_v1": int(reales["is_edgelab_prior"].sum()),
        "n_prior_simetrico": int(len(sym_p)),
        "prior_simetrico_por_dir": sym_p.groupby("direction_type").size().to_dict(),
        "reales_por_tf": reales.groupby("timeframe").size().to_dict(),
        "elapsed_s": round(time.time() - t0, 1),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())