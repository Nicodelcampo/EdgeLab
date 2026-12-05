#!/usr/bin/env python3
"""MOTOR_V4_PRIMAS (EF2, sólo DESC+REP): ¿darle al motor V3-T primas fechadas nuevas mejora el proceso contra su placebo?

Pre-registro: docs/research/motor_v4_primas_20261205/PREREGISTRO.md (1 prueba). Reutiliza el universo sellado del V2
(`metasimu_v2_m1_universo.py`), las barras de `load_or_build_bars_v2`, el motor `backtest_single_v2`, el placebo `_null_signal_v2`
(NULO_DIR: misma dirección, mismo ciclo de actividad y tenencia, entradas al azar), el selector con topes de
`motor_v3_20261130.seleccionar_con_topes` y la medida en exceso de caja de `metasimu_v2_holdout` (K66). No lee HOLDOUT A5 ni TERMINAL.

  python tools/motor_v4_primas_20261205.py construir   # reglas nuevas reales + 20 semillas de placebo → data/metasimu_cache/primas_v4.npz
  python tools/motor_v4_primas_20261205.py correr      # BASE (V3-T), V4 (V3-T + primas) y 20 placebos → RESULTADO.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

from edgelab.metasimu import CACHE_DIR  # noqa: E402

OUT = ROOT / "docs/research/motor_v4_primas_20261205"
PRE = OUT / "PREREGISTRO.md"
NPZ, CAT = CACHE_DIR / "primas_v4.npz", CACHE_DIR / "primas_v4.parquet"
SEMILLAS = 20
ORIGENES = tuple(range(2010, 2026))


def construir() -> None:
    from registro_global import exigir_contada
    from edgelab.metasimu import primas_v4 as PV
    from edgelab.metasimu.datos_v2 import load_or_build_bars_v2
    from edgelab.metasimu.generador_v2 import _null_signal_v2
    from edgelab.metasimu.motor_v2 import backtest_single_v2
    exigir_contada(PRE)
    z = np.load(CACHE_DIR / "universo_v2.npz")
    f, dr = z["fechas_int"].astype(np.int64), z["mask_dr"].astype(bool)
    cal = pd.to_datetime(f.astype(str), format="%Y%m%d")
    bars = load_or_build_bars_v2(use_cache=True)
    ctx = PV.contexto(ROOT)
    filas, cols = [], {k: [] for k in ("r1", "r_timing", "tr", "p_daily")}
    nul = {s: {"r1": [], "tr": [], "p": []} for s in range(1, SEMILLAS + 1)}
    for key, sa in bars.items():
        if sa.timeframe != "D1":
            continue
        for rn, arq, dt, hold, p1, psym, pos in PV.reglas_primas(sa.df, key, ctx):
            sid = f"{rn}__{key}"
            res = backtest_single_v2(sa.df, pos, cal, has_ohlc=sa.has_ohlc, compute_timing_100=True)
            for k in cols:
                cols[k].append(res[k])
            filas.append(dict(strat_id=sid, rule_name=rn, archetype=arq, timeframe="D1", asset_key=key, asset_class=sa.asset_class,
                              direction_type=dt, expected_hold_bars=hold, is_edgelab_prior=p1, is_prior_sym=psym,
                              is_multi_asset=False, n_assets_used=1, null_kind="REAL", parent_id=""))
            for s in range(1, SEMILLAS + 1):
                npos = _null_signal_v2(pos, f"{sid}#s{s}", sa.df, hold, preserve_direction=True, dtype=dt)
                nr = backtest_single_v2(sa.df, npos, cal, has_ohlc=sa.has_ohlc, compute_timing_100=False)
                nul[s]["r1"].append(nr["r1"])
                nul[s]["tr"].append(nr["tr"])
                nul[s]["p"].append(nr["p_daily"])
        print(key, len(filas), flush=True)
    sel = {k: np.column_stack(v).astype(np.float32) for k, v in cols.items()}
    for k in ("r1", "r_timing"):
        sel[k][~dr, :] = np.nan
    for s in nul:
        sel[f"r1_s{s}"] = np.column_stack(nul[s]["r1"]).astype(np.float32)
        sel[f"r1_s{s}"][~dr, :] = np.nan
        sel[f"tr_s{s}"] = np.column_stack(nul[s]["tr"]).astype(np.float32)
        sel[f"p_s{s}"] = np.column_stack(nul[s]["p"]).astype(np.float32)
    assert np.array_equal(f, z["fechas_int"]) and int(f.max()) < 20261001
    pd.DataFrame(filas).to_parquet(CAT, index=False)
    np.savez_compressed(NPZ, fechas_int=f, **sel)
    print("escrito", NPZ, len(filas), "reglas reales ×", SEMILLAS, "placebos")


def _variante(cat, R1, TR, RX, RT, f, dr, cal, nuevos: np.ndarray | None) -> dict:
    import metasimu_v2_holdout as H
    from motor_v3_20261130 import seleccionar_con_topes
    tot, tim, n_nuevas, n_act, ops = [], [], [], [], []
    for y in ORIGENES:
        sel = seleccionar_con_topes(cat, R1, TR, f, dr, y * 10000 + 101, True)
        filas = (f // 10000 == y) & dr
        tot.append(H.serie(RX, f, cal, filas, sel))
        if RT is not None:
            tim.append(H.serie(RT, f, cal, filas, sel))
        n_nuevas.append(int(nuevos[sel].sum()) if nuevos is not None else 0)
        n_act.append(len(set(cat["asset_key"].to_numpy()[sel])))
        ops.append(float(np.nansum(TR[np.ix_(filas, sel)])) / max(len(set(f[filas] // 100)), 1))
    out = dict(exceso=H.stats(pd.concat(tot)), reglas_nuevas_elegidas_media=round(float(np.mean(n_nuevas)), 2),
               activos_distintos_medio=round(float(np.mean(n_act)), 1), entradas_por_mes=round(float(np.mean(ops)), 1),
               sharpe_por_origen={y: round(float(np.sqrt(12) * s.mean() / s.std(ddof=1)), 2) if s.std(ddof=1) > 0 else 0.0
                                  for y, s in zip(ORIGENES, tot)})
    if tim:
        out["timing"] = H.stats(pd.concat(tim))
    return out


def correr() -> None:
    from registro_global import exigir_contada
    import metasimu_v2_holdout as H
    exigir_contada(PRE)
    cat0, z, f, dr, cal = H._cache()
    catn = pd.read_parquet(CAT)
    zn = np.load(NPZ)
    assert np.array_equal(zn["fechas_int"], f)
    R1_0, TR_0, P_0, RT_0 = (z[k].astype(np.float64) for k in ("r1", "tr", "p_daily", "r_timing"))
    rf = H.rf_diaria(f)

    def rx(cat, R1, P):
        return np.where(dr[:, None], R1 - np.nan_to_num(P) * (rf[:, None] * H.cobra_rf(cat)[None, :]), np.nan)

    res = {"universo": dict(estrategias_base=int((cat0["null_kind"] == "REAL").sum()), reglas_nuevas=len(catn),
                            por_regla=catn.groupby("rule_name").size().to_dict())}
    res["BASE_V3T"] = _variante(cat0, R1_0, TR_0, rx(cat0, R1_0, P_0), RT_0, f, dr, cal, None)
    print("BASE", res["BASE_V3T"]["exceso"], flush=True)
    cat = pd.concat([cat0, catn], ignore_index=True)
    nuevos = np.r_[np.zeros(len(cat0), bool), np.ones(len(catn), bool)]
    Pn = zn["p_daily"].astype(np.float64)
    P = np.hstack([P_0, Pn])
    R1 = np.hstack([R1_0, zn["r1"].astype(np.float64)])
    TR = np.hstack([TR_0, zn["tr"].astype(np.float64)])
    RT = np.hstack([RT_0, zn["r_timing"].astype(np.float64)])
    res["V4"] = _variante(cat, R1, TR, rx(cat, R1, P), RT, f, dr, cal, nuevos)
    print("V4", res["V4"]["exceso"], flush=True)
    plac = []
    for s in range(1, SEMILLAS + 1):
        R1s = np.hstack([R1_0, zn[f"r1_s{s}"].astype(np.float64)])
        TRs = np.hstack([TR_0, zn[f"tr_s{s}"].astype(np.float64)])
        Ps = np.hstack([P_0, zn[f"p_s{s}"].astype(np.float64)])
        v = _variante(cat, R1s, TRs, rx(cat, R1s, Ps), None, f, dr, cal, nuevos)
        plac.append(v["exceso"]["sh"])
        print("placebo", s, v["exceso"]["sh"], v["reglas_nuevas_elegidas_media"], flush=True)
    sh4, sh0 = res["V4"]["exceso"]["sh"], res["BASE_V3T"]["exceso"]["sh"]
    p = (1 + sum(x >= sh4 for x in plac)) / (1 + SEMILLAS)
    res["placebo"] = dict(sharpe_por_semilla=plac, media=round(float(np.mean(plac)), 3), percentil_V4=round(float(np.mean(np.array(plac) < sh4)), 3),
                          p=round(p, 4))
    res["veredicto"] = ("ADOPTA_V4" if p <= 0.10 and sh4 >= sh0 - 0.05 else
                        "NO_CONCLUYENTE" if sh4 > sh0 else "NO_MEJORA")
    sel26 = __import__("motor_v3_20261130").seleccionar_con_topes(cat, R1, TR, f, dr, 20260101, True)
    res["cartera_origen_2026_V4"] = cat.iloc[sel26][["strat_id", "rule_name", "asset_key", "archetype"]].to_dict("records")
    # Diagnóstico de mecanismo: cada regla nueva sola, Sharpe en exceso de DESC+REP 2006–2025 por activo (descriptivo, no elige nada)
    RXn = rx(catn, zn["r1"].astype(np.float64), Pn)
    m = (f < 20260101) & dr
    sh = np.sqrt(252) * np.nanmean(RXn[m], axis=0) / np.nanstd(RXn[m], axis=0, ddof=1)
    d = catn.assign(sh=sh).groupby("rule_name")["sh"]
    res["diagnostico_reglas_nuevas"] = {k: dict(mediana=round(float(v.median()), 3), positivas=f"{int((v > 0).sum())}/{len(v)}")
                                        for k, v in d}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("BASE_V3T", "V4", "placebo", "veredicto")}, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    {"construir": construir, "correr": correr}[sys.argv[1]]()
