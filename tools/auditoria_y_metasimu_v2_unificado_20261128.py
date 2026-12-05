#!/usr/bin/env python3
"""Suite unificada de auditoria a Claude + M5 --completo (V1) + META_SIMULADOR_EDGELAB_V2 (56 series, 100 despl., fechado).

Incluye:
  1. Claude M5 --completo (V1 27 series + 12 multi-activo = 39 series/canastas, 100 despl.) + contraste con P5 decorrelacionado.
  2. V2 (56 series reales 20y, open[i+1], timing 100 despl., fechas_publicacion, 16 origenes + 7 origenes 24m):
     - Cuatro columnas: Total, Timing (100 despl.), Exposicion (100 despl.) y Alpha vs Buy&Hold.
     - Error estandar por origen, t_mensual, IC95%, MDE (K65) y analisis de error Tipo II / Bayesiano.
     - Curva K=1..100 + regla pre-registrada K*_IS(org).
     - Signal Netting exacto D1 + H1 (11 mercados) con timing 100 despl.
     - Forense Signed_R2 vs Unsigned_R2 + cadencia de regeneracion (Frozen..6m, EWMA, Macro_VIX).
     - Sensibilidad a DESPL_MIN (60 vs 252/500 barras) en tendencias lentas.
  3. Cierre auditoria Fase 3 / Espiral:
     - Cripto Spot 2018-2020 pata compradora sola (Top-4 Long-Only vs Universo PiT 1/vol) y Post-Margen 2019-08..2020-12.
     - CARRIL2_VOL_LOCAL en ASX200 (^AXVI vs ^VIX) estrictamente en DESC+REP (lo que falto en el entorno de Claude).
"""
from __future__ import annotations

import json
import os
import math
import shutil
import sys
import time
from pathlib import Path

try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
    import matplotlib
except ImportError as _e:  # pragma: no cover
    raise SystemExit(f"falta {_e.name}: instalalo para usar tools/auditoria_y_metasimu_v2_unificado_20261128.py") from _e
matplotlib.use("Agg")
try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
    import matplotlib.pyplot as plt
except ImportError as _e:  # pragma: no cover
    raise SystemExit(f"falta {_e.name}: instalalo para usar tools/auditoria_y_metasimu_v2_unificado_20261128.py") from _e
import numpy as np
import pandas as pd
try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
    from scipy.stats import spearmanr
except ImportError as _e:  # pragma: no cover
    raise SystemExit(f"falta {_e.name}: instalalo para usar tools/auditoria_y_metasimu_v2_unificado_20261128.py") from _e

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from cripto_pit_v2 import _normalize_active_neutral, _pnl, _safe_close_returns, _stagger_weights, stats_serie  # noqa: E402
from cripto_ofi_pre_2017_2020_20261128 import W_OFI1_FROZEN, W_OFI3_FROZEN, load_spot_ofi_universe  # noqa: E402
import carril2_vol_local_20261127 as CVL  # noqa: E402
import confianza_sin_forward as CSF  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.metasimu import CACHE_DIR, datos as DT, generador as G1, nulo_timing as NT  # noqa: E402
from edgelab.metasimu.datos_v2 import OUT_V2_DIR, PRE_PATH_V2, load_or_build_bars_v2, verificar_sin_holdout_v2  # noqa: E402
from edgelab.metasimu.fechas_publicacion import habilitada  # noqa: E402
from edgelab.metasimu.maquina_tiempo import ORIGENES_INT, _add_months_int, compute_col_stats, greedy_decorr_select  # noqa: E402
from edgelab.metasimu.motor import backtest_single_series, backtest_weights_matrix  # noqa: E402
from edgelab.metasimu.motor_v2 import backtest_single_v2  # noqa: E402
from edgelab.research.a5 import bh  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

# Copia opcional de graficos al panel de Antigravity. Fuera de esa maquina (p. ej. Kaggle)
# la ruta no existe y savefig reventaba al final de la corrida: se saltea.
ART_DIR = Path(os.environ.get("EDGELAB_ART_DIR", r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1"))
ORIGENES_V2_16 = tuple(y * 10000 + 101 for y in range(2010, 2026))
AUDIT_DIR = ROOT / "docs/research/auditoria_claude_20261128"


def _phi(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _vectorized_v1_timing(df: pd.DataFrame, pos: np.ndarray, cal: pd.DatetimeIndex, is_h1: bool) -> tuple[np.ndarray, np.ndarray]:
    """Reproduce exactamente `NT.descomponer(backtest_single_series(..., pos), k=100)` en forma vectorizada."""
    c = df["c"].to_numpy(np.float64)
    fecha = df["fecha"].to_numpy(np.int64)
    fric = df["fric_rt_pct"].to_numpy(np.float64)
    p = np.nan_to_num(np.asarray(pos, dtype=np.float64), nan=0.0).clip(-1.0, 1.0)
    n = len(c)

    ret_bar = np.zeros(n, dtype=np.float64)
    ret_bar[1:] = np.clip(c[1:] / np.maximum(c[:-1], 1e-9) - 1.0, -0.25, 0.25)
    p_prev = np.r_[0.0, p[:-1]]
    dp = np.abs(p_prev - np.r_[0.0, p_prev[:-1]])
    net1_bar = p_prev * ret_bar - 0.5 * dp * fric

    ls = NT.desfases(n, k=NT.N_DESPL, minimo=NT.DESPL_MIN, semilla=NT.SEMILLA)
    rows_ar = np.arange(n, dtype=np.int64)[:, None]
    acc = np.zeros(n, dtype=np.float64)
    for s0 in range(0, len(ls), 50):
        lc = ls[s0 : s0 + 50]
        Q = p[(rows_ar - lc[None, :]) % n]
        Qp = np.vstack([np.zeros((1, len(lc)), dtype=np.float64), Q[:-1]])
        Qp2 = np.vstack([np.zeros((1, len(lc)), dtype=np.float64), Qp[:-1]])
        dQ = np.abs(Qp - Qp2)
        acc += (Qp * ret_bar[:, None] - 0.5 * dQ * fric[:, None]).sum(axis=1)
    expo_bar = acc / float(len(ls))

    tmp = pd.DataFrame({"fecha": fecha, "c": c, "n1": net1_bar, "eb": expo_bar})
    g = tmp.groupby("fecha", sort=True)
    d_ret = g["c"].last().pct_change().fillna(0.0).clip(-0.25, 0.25)
    vol_d = (d_ret.rolling(60, min_periods=20).std() * np.sqrt(252.0)).shift(1).clip(lower=0.04, upper=0.80)
    lev = (0.10 / vol_d).clip(upper=3.0).fillna(0.0)

    d_tot = g["n1"].sum() * lev
    d_exp = g["eb"].sum() * lev
    d_idx = pd.to_datetime(d_tot.index.astype(str), format="%Y%m%d")
    first_dt = d_idx.min()

    def _al(ser: pd.Series) -> np.ndarray:
        s = pd.Series(ser.to_numpy(np.float64), index=d_idx).reindex(cal)
        return s.where(cal >= first_dt, np.nan).fillna(0.0).where(cal >= first_dt, np.nan).to_numpy(np.float64)

    tot = _al(d_tot)
    exp = _al(d_exp)
    return tot, tot - exp


def run_m5_completo() -> dict:
    """Corre exactamente la especificación de `tools/metasimu_m5_beta_timing.py --completo` + compara P5_fechado."""
    pre_m5 = "docs/research/metasimu_beta_timing_20261128/PREREGISTRO.md"
    exigir_contada(pre_m5)
    out_dir = ROOT / "docs/research/metasimu_beta_timing_20261128/completo"
    out_dir.mkdir(parents=True, exist_ok=True)

    cal = pd.bdate_range("2006-01-03", "2026-09-30")
    fechas = np.asarray(cal.strftime("%Y%m%d"), dtype=np.int64)
    dr = DT.mascara_dr_fechas(fechas)
    exigir_sin_holdout_no_abierto(fechas[dr].tolist(), "METASIMU_BETA_TIMING")
    bars = DT.load_or_build_bars(use_cache=True, include_fx_h1=True)

    metas, R, TIM = [], [], []
    for key, sa in bars.items():
        df = sa.df
        specs = G1._rules_h1(df) if sa.timeframe == "H1" else (G1._rules_cme_d1(df) if sa.has_ohlc else G1._rules_etf_d1(df))
        h1 = sa.timeframe == "H1"
        for rname, arch, dtype, hold_b, is_prior, pos in specs:
            p = pd.Series(pos, index=df.index).fillna(0.0).to_numpy(np.float64)
            tot, tim = _vectorized_v1_timing(df, p, cal, h1)
            metas.append(dict(
                strat_id=f"{rname}__{key}", rule_name=rname, archetype=arch, timeframe=sa.timeframe,
                asset=key, direction=dtype, prior=bool(is_prior),
                exposicion_media=float(np.mean(np.abs(p))), sesgo_largo=float(np.mean(p)),
            ))
            R.append(tot)
            TIM.append(tim)
    for meta, C_sub, W_sub, F_sub in G1._weights_cross_asset(bars, cal):
        tot, tim, _ = NT.descomponer_pesos(lambda W: backtest_weights_matrix(C_sub, W, F_sub, cal)[0], W_sub.fillna(0.0))
        metas.append(dict(
            strat_id=meta.strat_id, rule_name=meta.rule_name, archetype=meta.archetype, timeframe="D1",
            asset="MULTI_ASSET", direction=meta.direction_type, prior=bool(meta.is_edgelab_prior),
            exposicion_media=float(W_sub.abs().sum(axis=1).mean()), sesgo_largo=float(W_sub.sum(axis=1).mean()),
        ))
        R.append(tot)
        TIM.append(tim)

    cat = pd.DataFrame(metas)
    R_mat = np.column_stack(R).astype(np.float64)
    T_mat = np.column_stack(TIM).astype(np.float64)

    def _t_is(v: np.ndarray) -> float:
        v = v[np.isfinite(v)]
        return float(v.mean() / v.std(ddof=1) * math.sqrt(len(v))) if len(v) > 30 and v.std(ddof=1) > 0 else np.nan

    def _st_mens_k65(s: pd.Series, sh_orgs: list[float]) -> dict:
        m = s.dropna()
        n = len(m)
        if n < 6 or m.std(ddof=1) == 0:
            return {"meses": n}
        sh_m = float(m.mean() / m.std(ddof=1) * math.sqrt(12.0))
        t = float(m.mean() / (m.std(ddof=1) / math.sqrt(n)))
        se_sh = math.sqrt((1.0 + 0.5 * sh_m * sh_m / 12.0) / (n / 12.0))
        se_org = float(np.std(sh_orgs, ddof=1) / math.sqrt(len(sh_orgs))) if len(sh_orgs) > 1 else se_sh
        t_org = float(np.mean(sh_orgs) / max(se_org, 1e-9)) if len(sh_orgs) > 1 else t
        return {
            "meses": n,
            "sharpe_anual": round(sh_m, 3),
            "t": round(t, 2),
            "ic95": [round(sh_m - 1.96 * se_sh, 3), round(sh_m + 1.96 * se_sh, 3)],
            "se_origen": round(se_org, 3),
            "t_origen": round(t_org, 2),
            "mde_a05_80": round(2.487 * se_sh, 3),
            "p_una_cola": round(1.0 - _phi(t), 4),
            "pct_meses_pos": round(float((m > 0).mean()), 3),
        }

    KS = (1, 5, 10, 25)
    keys_p = [f"Top{k}" for k in KS] + ["NoValidadas_08_20", "Top10_fechado", "P5_EdgeLab_fechado"]
    sel_meses = {k: {"total": [], "timing": [], "exposicion": [], "sh_org_tot": [], "sh_org_tim": [], "sh_org_exp": []} for k in keys_p}
    blq_v1 = np.asarray([a5_bloque(int(f)) for f in fechas])
    por_origen = []

    for T in ORIGENES_INT:
        fin = _add_months_int(T, 24)
        is_m = dr & (fechas < T)
        oos_m = dr & (fechas >= T) & (fechas < fin)
        tis = np.array([_t_is(R_mat[is_m, j]) for j in range(R_mat.shape[1])])
        ok = np.isfinite(tis) & (np.isfinite(R_mat[is_m]).sum(axis=0) >= 500)
        orden = [j for j in np.argsort(-np.where(ok, tis, -np.inf)) if ok[j]]
        idx_oos = cal[oos_m]

        grupos = {f"Top{k}": orden[:k] for k in KS}
        grupos["NoValidadas_08_20"] = [j for j in range(len(tis)) if ok[j] and 0.8 <= tis[j] < 2.0]
        fech = [j for j in orden if habilitada(cat.rule_name.iloc[j], T)]
        grupos["Top10_fechado"] = fech[:10]

        # Contraste clave: P5 decorrelacionado (|corr|<0.25 + multi-activo) sobre reglas fechadas
        tr_dummy = np.zeros_like(R_mat)
        sd_d = compute_col_stats(R_mat, tr_dummy, is_m & (blq_v1 == "DESC"), fechas, min_days=150)
        sd_r = compute_col_stats(R_mat, tr_dummy, is_m & (blq_v1 == "REP"), fechas, min_days=50)
        pr_rate = np.zeros(len(cat), dtype=np.float64)
        for _, idxs in cat.groupby(["rule_name", "timeframe"]).groups.items():
            ix = np.asarray(list(idxs), dtype=np.int64)
            if cat["asset"].iloc[ix[0]] == "MULTI_ASSET":
                pr_rate[ix] = 1.0
            else:
                vix = ix[sd_d["ok"].to_numpy()[ix]]
                if len(vix) >= 3:
                    pr_rate[ix] = float(np.mean(sd_d["sh"].to_numpy()[vix] > 0.0))
        fech_mask = np.asarray([habilitada(rn, T) for rn in cat["rule_name"]], dtype=bool)
        cand_p5 = np.flatnonzero(
            fech_mask & ok & sd_d["ok"].to_numpy() & sd_r["ok"].to_numpy()
            & (sd_d["t"].to_numpy() >= 1.2) & (sd_r["t"].to_numpy() >= 0.5) & (pr_rate >= 0.50)
        )
        grupos["P5_EdgeLab_fechado"] = list(greedy_decorr_select(cand_p5, tis, R_mat[is_m], max_corr=0.25, max_k=25))

        fila = {"origen": T, "candidatas": int(ok.sum())}
        for g, js in grupos.items():
            if not js:
                continue
            tot = pd.Series(np.nanmean(R_mat[oos_m][:, js], axis=1), index=idx_oos)
            tim = pd.Series(np.nanmean(T_mat[oos_m][:, js], axis=1), index=idx_oos)
            exp = tot - tim
            for nom, s, sk in (("total", tot, "sh_org_tot"), ("timing", tim, "sh_org_tim"), ("exposicion", exp, "sh_org_exp")):
                sel_meses[g][nom].append(s.groupby(s.index.to_period("M")).sum())
                sd_s = float(s.std(ddof=1))
                sel_meses[g][sk].append(float(math.sqrt(252.0) * s.mean() / sd_s) if sd_s > 1e-9 else 0.0)
            fila[g] = {
                "n": len(js),
                "sesgo_largo_medio": round(float(cat.sesgo_largo.iloc[js].mean()), 3),
                "total_oos": round(float(tot.sum()), 4),
                "timing_oos": round(float(tim.sum()), 4),
            }
        por_origen.append(fila)

    res = {
        "universo": {"estrategias": len(cat), "series": sorted(bars), "desplazamientos": NT.N_DESPL},
        "por_origen": por_origen,
        "carteras": {},
    }
    for g, d in sel_meses.items():
        if d["total"]:
            res["carteras"][g] = {
                "total": _st_mens_k65(pd.concat(d["total"]), d["sh_org_tot"]),
                "timing": _st_mens_k65(pd.concat(d["timing"]), d["sh_org_tim"]),
                "exposicion": _st_mens_k65(pd.concat(d["exposicion"]), d["sh_org_exp"]),
            }

    pr = [res["carteras"]["Top10"]["timing"], res["carteras"]["NoValidadas_08_20"]["timing"], res["carteras"]["Top10"]["exposicion"]]
    res["BH_q010"] = dict(zip(["P1_top10_timing", "P2_novalidadas_timing", "P3_top10_exposicion"], map(bool, bh([x.get("p_una_cola", 1.0) for x in pr], q=0.10))))
    res["veredicto"] = {
        k: ("CONFIRMA" if x.get("t", 0) >= 1.645 else ("NO_CONCLUYENTE" if x.get("t", 0) > 0 else "EN_CONTRA"))
        for k, x in zip(["P1", "P2", "P3"], pr)
    }
    tot_all = np.nansum(R_mat[dr], axis=0)
    tim_all = np.nansum(T_mat[dr], axis=0)
    res["universo_DR"] = {
        "frac_estrategias_con_timing_pos": round(float((tim_all > 0).mean()), 3),
        "corr_sesgo_largo_vs_total": round(float(np.corrcoef(cat.sesgo_largo, tot_all)[0, 1]), 3),
        "corr_sesgo_largo_vs_timing": round(float(np.corrcoef(cat.sesgo_largo, tim_all)[0, 1]), 3),
    }
    pd.DataFrame({
        "strat_id": cat.strat_id, "total_DR": tot_all, "timing_DR": tim_all,
        "sesgo_largo": cat.sesgo_largo, "prior": cat.prior, "archetype": cat.archetype, "timeframe": cat.timeframe,
    }).to_csv(out_dir / "UNIVERSO_DR.csv.gz", index=False)
    (out_dir / "RESULTADO.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    return res


def _stats_4cols(df_m_by_col: dict[str, pd.Series], sh_org: dict[str, list[float]]) -> dict:
    out = {}
    for col, s in df_m_by_col.items():
        m = s.dropna()
        n = len(m)
        orgs = sh_org[col]
        if n < 6 or m.std(ddof=1) == 0:
            out[col] = {"sh": 0.0, "t": 0.0, "se_org": 0.0, "t_org": 0.0, "ic95": [0.0, 0.0], "mde_80": 0.0, "p_1c": 0.5, "p_bayes": 0.5}
            continue
        sh_m = float(m.mean() / m.std(ddof=1) * math.sqrt(12.0))
        t_m = float(m.mean() / (m.std(ddof=1) / math.sqrt(n)))
        se_sh = math.sqrt((1.0 + 0.5 * sh_m * sh_m / 12.0) / (n / 12.0))
        se_org = float(np.std(orgs, ddof=1) / math.sqrt(len(orgs))) if len(orgs) > 1 else se_sh
        t_org = float(np.mean(orgs) / max(se_org, 1e-9)) if len(orgs) > 1 else t_m
        # Posterior Bayesiano con prior esceptico neutro Sh ~ N(0, 0.50)
        prec_data = 1.0 / (se_sh * se_sh)
        prec_0 = 1.0 / (0.50 * 0.50)
        post_sd = math.sqrt(1.0 / (prec_data + prec_0))
        post_mu = (prec_data * sh_m) / (prec_data + prec_0)
        p_bayes = 1.0 - _phi(-post_mu / post_sd)
        # Error Tipo II respecto a umbral 1.645 si el verdadero Sharpe es 0.35
        beta_035 = _phi(1.645 - 0.35 / se_sh)
        out[col] = {
            "meses": n,
            "sh": round(sh_m, 3),
            "t": round(t_m, 2),
            "se_org": round(se_org, 3),
            "t_org": round(t_org, 2),
            "ic95": [round(sh_m - 1.96 * se_sh, 3), round(sh_m + 1.96 * se_sh, 3)],
            "mde_t1645": round(1.645 * se_sh, 3),
            "mde_80pct": round(2.487 * se_sh, 3),
            "p_1c": round(1.0 - _phi(t_m), 4),
            "p_bayes_gt0": round(p_bayes, 4),
            "beta_tipo2_sh035": round(beta_035, 3),
        }
    return out


def run_v2_unificado() -> dict:
    exigir_contada(PRE_PATH_V2)
    cat = pd.read_parquet(CACHE_DIR / "catalogo_v2.parquet")
    z = np.load(CACHE_DIR / "universo_v2.npz")
    fechas_int = z["fechas_int"].astype(np.int64)
    mask_dr = z["mask_dr"].astype(bool)
    R1 = z["r1"].astype(np.float64)
    R2 = z["r2"].astype(np.float64)
    RDyn = z["r_dyn"].astype(np.float64)
    RDly = z["r_delay1"].astype(np.float64)
    RAlp = z["r_alpha"].astype(np.float64)
    RTim = z["r_timing"].astype(np.float64)
    RExp = z["r_expo"].astype(np.float64)
    PDay = z["p_daily"].astype(np.float64)
    TR = z["tr"].astype(np.float64)
    vix_prev = z["vix_prev"].astype(np.float64)
    vixr_prev = z["vix_ratio_prev"].astype(np.float64)
    asset_keys = [str(a) for a in z["asset_keys"]]
    asset_to_col = {a: i for i, a in enumerate(asset_keys)}
    A_ret10 = z["asset_ret10"].astype(np.float64)

    verificar_sin_holdout_v2(fechas_int, mask_dr)
    blq_arr = np.asarray([a5_bloque(int(f)) for f in fechas_int])
    cal_dt = pd.to_datetime(fechas_int.astype(str), format="%Y%m%d")
    bars = load_or_build_bars_v2(use_cache=True)

    h1_pos_cache = {}
    for hp in (CACHE_DIR / "h1_pos_v2").glob("*.npz"):
        hz = np.load(hp)
        sids = [str(s) for s in hz["strat_ids"]]
        h1_pos_cache[hp.stem] = ({s: i for i, s in enumerate(sids)}, hz["pos_int8"])

    nk = cat["null_kind"].to_numpy()
    is_sym = cat["is_prior_sym"].to_numpy()
    is_v1 = cat["is_edgelab_prior"].to_numpy()
    fech_cache: dict[int, np.ndarray] = {}

    def _fech(org: int) -> np.ndarray:
        if org not in fech_cache:
            fech_cache[org] = np.asarray([habilitada(rn, org) for rn in cat["rule_name"]], dtype=bool)
        return fech_cache[org]

    gen_fns = {
        "GEN_FECHADO_SIMETRICO": lambda org: (nk == "REAL") & is_sym & _fech(org),
        "GEN_PRIOR_SIMETRICO": lambda org: (nk == "REAL") & is_sym,
        "GEN_EDGELAB_PRIOR": lambda org: (nk == "REAL") & is_v1,
        "GEN_NEUTRO_FECHADO": lambda org: (nk == "REAL") & _fech(org),
        "GEN_NULO_DIR": lambda org: (nk == "NULO_DIR"),
        "GEN_NULO_SIM": lambda org: (nk == "NULO_SIM"),
    }

    def _select_proto(proto: str, gmask: np.ndarray, org: int) -> tuple[np.ndarray, np.ndarray]:
        is_exp = (fechas_int < org) & mask_dr
        w6 = int((pd.Timestamp(str(org)) - pd.DateOffset(years=6)).strftime("%Y%m%d"))
        is_6y = (fechas_int >= w6) & (fechas_int < org) & mask_dr

        if proto == "P1_Naive_Top10":
            st = compute_col_stats(R1, TR, is_exp, fechas_int, min_days=160)
            cands = np.flatnonzero(gmask & st["ok"].to_numpy())
            if not len(cands):
                return cands, np.array([])
            sel = cands[np.argsort(-st["t"].to_numpy()[cands])][:10]
            return sel, np.ones(len(sel)) / len(sel)

        if proto == "NoValidadas_08_20":
            st = compute_col_stats(R1, TR, is_exp, fechas_int, min_days=160)
            sel = np.flatnonzero(gmask & st["ok"].to_numpy() & (st["t"].to_numpy() >= 0.8) & (st["t"].to_numpy() < 2.0))
            if not len(sel):
                return sel, np.array([])
            return sel, np.ones(len(sel)) / len(sel)

        if proto == "P2_Split_Chrono":
            f_is = fechas_int[is_exp]
            if len(f_is) < 350:
                return np.array([], dtype=np.int64), np.array([])
            cut_c = int(f_is[int(len(f_is) * 0.70)])
            sa = compute_col_stats(R1, TR, is_exp & (fechas_int < cut_c), fechas_int, min_days=120)
            sb = compute_col_stats(R1, TR, is_exp & (fechas_int >= cut_c), fechas_int, min_days=80)
            sel = np.flatnonzero(gmask & sa["ok"].to_numpy() & sb["ok"].to_numpy() & (sa["t"].to_numpy() >= 1.5) & (sb["t"].to_numpy() >= 0.8))
            if not len(sel):
                return sel, np.array([])
            sd_is = np.clip(np.nanstd(R1[np.ix_(is_exp, sel)], axis=0, ddof=1), 0.0005, 0.15)
            w = 1.0 / np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01)
            return sel, w / np.sum(w)

        m_desc = is_exp & (blq_arr == "DESC")
        m_rep = is_exp & (blq_arr == "REP")
        sd_desc = compute_col_stats(R1, TR, m_desc, fechas_int, min_days=120)
        sd_rep = compute_col_stats(R1, TR, m_rep, fechas_int, min_days=40)
        st_full = compute_col_stats(R1, TR, is_exp, fechas_int, min_days=160)

        if proto == "P3_Interleaved_A5":
            sel = np.flatnonzero(gmask & sd_desc["ok"].to_numpy() & sd_rep["ok"].to_numpy() & (sd_desc["t"].to_numpy() >= 1.5) & (sd_rep["t"].to_numpy() >= 0.8))
        else:
            sh_desc = sd_desc["sh"].to_numpy()
            ok_desc = sd_desc["ok"].to_numpy()
            pass_rate = np.zeros(len(cat), dtype=np.float64)
            for _, idxs in cat.groupby(["rule_name", "timeframe", "null_kind"]).groups.items():
                ix = np.asarray(list(idxs), dtype=np.int64)
                if cat["is_multi_asset"].iloc[ix[0]]:
                    pass_rate[ix] = 1.0
                else:
                    vix = ix[ok_desc[ix]]
                    if len(vix) >= 3:
                        pass_rate[ix] = float(np.mean(sh_desc[vix] > 0.0))

            if proto == "P4_MultiAsset_Transfer":
                sel = np.flatnonzero(gmask & sd_desc["ok"].to_numpy() & (sd_desc["t"].to_numpy() >= 1.2) & (pass_rate >= 0.50))
            elif proto in ("P5_v2_EdgeLab_Full", "K_Star_PreReg"):
                st_2x = compute_col_stats(R2, TR, is_exp, fechas_int, min_days=160)
                cand = np.flatnonzero(
                    gmask & sd_desc["ok"].to_numpy() & sd_rep["ok"].to_numpy() & st_full["ok"].to_numpy()
                    & (sd_desc["t"].to_numpy() >= 1.2) & (sd_rep["t"].to_numpy() >= 0.5)
                    & (st_full["sh"].to_numpy() >= 0.35) & (st_full["t"].to_numpy() >= 1.2)
                    & (pass_rate >= 0.50) & (st_2x["sh"].to_numpy() > 0.20) & (st_full["top5_share"].to_numpy() < 0.60)
                )
                sel = greedy_decorr_select(cand, st_full["t"].to_numpy(), R1[is_exp], max_corr=0.25, max_k=50 if proto == "K_Star_PreReg" else 25)
                if proto == "K_Star_PreReg" and len(sel) > 2:
                    # Regla pre-registrada causal: menor K en (1,2,5,10,15,25,50) >= 90% del plateau IS de Alpha_Sharpe
                    k_cands = [k for k in (1, 2, 5, 10, 15, 25, 50) if k <= len(sel)]
                    if len(sel) not in k_cands:
                        k_cands.append(len(sel))
                    sh_is_k = []
                    for kk in k_cands:
                        sk = sel[:kk]
                        s_i = np.clip(np.nanstd(R1[np.ix_(is_exp, sk)], axis=0, ddof=1), 0.0005, 0.15)
                        wk = (1.0 / s_i); wk /= np.sum(wk)
                        pa_is = np.nan_to_num(RAlp[np.ix_(is_exp, sk)], nan=0.0) @ wk
                        sd_p = float(np.std(pa_is, ddof=1))
                        sh_is_k.append(float(math.sqrt(252.0) * np.mean(pa_is) / sd_p) if sd_p > 1e-9 else 0.0)
                    sh_max = max(sh_is_k)
                    k_star = k_cands[-1]
                    for kk, sv in zip(k_cands, sh_is_k):
                        if sv >= 0.90 * sh_max:
                            k_star = kk
                            break
                    sel = sel[:k_star]
            else:
                raise ValueError(proto)

        if not len(sel):
            return sel, np.array([])
        sd_is = np.clip(np.nanstd(R1[np.ix_(is_exp, sel)], axis=0, ddof=1), 0.0005, 0.15)
        w = 1.0 / np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01)
        return sel, w / np.sum(w)

    def _eval_scheme(origins: tuple[int, ...], horizon_m: int, gen_name: str, proto: str) -> dict:
        cols = ("total", "timing", "exposicion", "alpha", "dyn", "delay1", "x2")
        ms = {c: [] for c in cols}
        sh_orgs = {c: [] for c in cols}
        nsel_l = []
        gfn = gen_fns[gen_name]
        for org in origins:
            end_o = min(_add_months_int(org, horizon_m), 20261001)
            oos_m = (fechas_int >= org) & (fechas_int < end_o) & mask_dr
            sel, w = _select_proto(proto, gfn(org), org)
            nsel_l.append(len(sel))
            if not len(sel):
                continue
            idx_o = cal_dt[oos_m]
            mats = {
                "total": R1, "timing": RTim, "exposicion": RExp, "alpha": RAlp,
                "dyn": RDyn, "delay1": RDly, "x2": R2,
            }
            for c, M in mats.items():
                s = pd.Series(np.nan_to_num(M[np.ix_(oos_m, sel)], nan=0.0) @ w, index=idx_o)
                ms[c].append(s.groupby(s.index.to_period("M")).sum())
                sd_s = float(s.std(ddof=1))
                sh_orgs[c].append(float(math.sqrt(252.0) * s.mean() / sd_s) if sd_s > 1e-9 else 0.0)
        if not ms["total"]:
            return {"n_sel_mean": 0.0}
        res = _stats_4cols({c: pd.concat(ms[c]) for c in cols}, sh_orgs)
        res["n_sel_mean"] = round(float(np.mean(nsel_l)), 1)
        return res

    # 1) Comparacion directa de criterio Claude sobre 7 origenes 24m (2012..2024) y 16 origenes 12m (2010..2025)
    criterio_24m_7orig = {
        "Top10_fechado_V2": _eval_scheme(ORIGENES_INT, 24, "GEN_FECHADO_SIMETRICO", "P1_Naive_Top10"),
        "Top10_Neutro_fechado_V2": _eval_scheme(ORIGENES_INT, 24, "GEN_NEUTRO_FECHADO", "P1_Naive_Top10"),
        "P5_v2_fechado_24m": _eval_scheme(ORIGENES_INT, 24, "GEN_FECHADO_SIMETRICO", "P5_v2_EdgeLab_Full"),
        "NoValidadas_08_20_fech_24m": _eval_scheme(ORIGENES_INT, 24, "GEN_FECHADO_SIMETRICO", "NoValidadas_08_20"),
    }
    protos_16 = {}
    for gn in ("GEN_FECHADO_SIMETRICO", "GEN_PRIOR_SIMETRICO", "GEN_EDGELAB_PRIOR", "GEN_NEUTRO_FECHADO", "GEN_NULO_DIR", "GEN_NULO_SIM"):
        protos_16[gn] = {}
        pr_list = ("P1_Naive_Top10", "P2_Split_Chrono", "P3_Interleaved_A5", "P4_MultiAsset_Transfer", "P5_v2_EdgeLab_Full", "K_Star_PreReg", "NoValidadas_08_20") if gn == "GEN_FECHADO_SIMETRICO" else ("P1_Naive_Top10", "P5_v2_EdgeLab_Full")
        for pr in pr_list:
            protos_16[gn][pr] = _eval_scheme(ORIGENES_V2_16, 12, gn, pr)

    # 2) Curva de K (1..100) separada en Timing vs Exposicion con SE por origen (GEN_FECHADO_SIMETRICO + P5 decorrelacionado, fallback top-t)
    k_grid = (1, 2, 5, 10, 15, 25, 50, 100)
    k_curves = {}
    for kk in k_grid:
        ms = {"total": [], "timing": [], "exposicion": [], "alpha": []}
        sh_o = {"total": [], "timing": [], "exposicion": [], "alpha": []}
        for org in ORIGENES_V2_16:
            is_exp = (fechas_int < org) & mask_dr
            oos_m = (fechas_int >= org) & (fechas_int < min(_add_months_int(org, 12), 20261001)) & mask_dr
            gm = gen_fns["GEN_FECHADO_SIMETRICO"](org)
            st = compute_col_stats(R1, TR, is_exp, fechas_int, min_days=160)
            cands = np.flatnonzero(gm & st["ok"].to_numpy() & (st["t"].to_numpy() >= 0.8))
            sel = greedy_decorr_select(cands, st["t"].to_numpy(), R1[is_exp], max_corr=0.35, max_k=kk)
            if len(sel) < kk:
                # completar si decorr estricto tiene menos de kk
                rem = [int(i) for i in cands[np.argsort(-st["t"].to_numpy()[cands])] if i not in set(sel.tolist())]
                sel = np.asarray(list(sel) + rem[: kk - len(sel)], dtype=np.int64)
            sd_is = np.clip(np.nanstd(R1[np.ix_(is_exp, sel)], axis=0, ddof=1), 0.0005, 0.15)
            w = 1.0 / np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01)
            w /= np.sum(w)
            idx_o = cal_dt[oos_m]
            for c, M in (("total", R1), ("timing", RTim), ("exposicion", RExp), ("alpha", RAlp)):
                s = pd.Series(np.nan_to_num(M[np.ix_(oos_m, sel)], nan=0.0) @ w, index=idx_o)
                ms[c].append(s.groupby(s.index.to_period("M")).sum())
                sd_s = float(s.std(ddof=1))
                sh_o[c].append(float(math.sqrt(252.0) * s.mean() / sd_s) if sd_s > 1e-9 else 0.0)
        k_curves[str(kk)] = _stats_4cols({c: pd.concat(ms[c]) for c in ms}, sh_o)

    # 3) Signal Netting exacto (D1 + H1 11 mercados, GEN_FECHADO_SIMETRICO y H1 solo)
    def _netting_suite(pool_fn, k_net_grid=(5, 10, 25, 50, 100), with_h1_timing: bool = False) -> dict:
        out_n = {}
        for kk in k_net_grid:
            m_sep, m_net, m_tim = [], [], []
            so_sep, so_net, so_tim = [], [], []
            c_sep_tot, c_net_tot = 0.0, 0.0
            for org in ORIGENES_V2_16:
                is_m = (fechas_int < org) & mask_dr
                oos_m = (fechas_int >= org) & (fechas_int < min(_add_months_int(org, 12), 20261001)) & mask_dr
                st_is = compute_col_stats(R1, TR, is_m, fechas_int, min_days=160)
                cands = pool_fn(st_is, org)
                if not len(cands):
                    continue
                ord_c = cands[np.argsort(-st_is["t"].to_numpy()[cands])][:kk]
                sd_is = np.clip(np.nanstd(R1[np.ix_(is_m, ord_c)], axis=0, ddof=1), 0.0005, 0.15)
                w = 1.0 / np.where(np.isfinite(sd_is) & (sd_is > 1e-5), sd_is, 0.01)
                w /= np.sum(w)

                sep1_y = np.nan_to_num(R1[np.ix_(oos_m, ord_c)], nan=0.0) @ w
                net1_y = np.zeros(int(oos_m.sum()), dtype=np.float64)
                tim_y = np.nan_to_num(RTim[np.ix_(oos_m, ord_c)], nan=0.0) @ w
                sub_cat = cat.iloc[ord_c]
                for (ak, tf, is_ma), grp_locs in sub_cat.groupby(["asset_key", "timeframe", "is_multi_asset"]).groups.items():
                    lp = [int(np.where(ord_c == gi)[0][0]) for gi in grp_locs]
                    g_idx = ord_c[lp]
                    w_grp = w[lp]
                    w_sum = float(np.sum(w_grp))
                    if is_ma or len(g_idx) == 1:
                        net1_y += np.nan_to_num(R1[np.ix_(oos_m, g_idx)], nan=0.0) @ w_grp
                        continue
                    if tf == "D1" and ak in asset_to_col:
                        p_net = np.nan_to_num(PDay[np.ix_(oos_m, g_idx)], nan=0.0) @ (w_grp / w_sum)
                        sep_1 = np.nan_to_num(R1[np.ix_(oos_m, g_idx)], nan=0.0) @ w_grp
                        sep_2 = np.nan_to_num(R2[np.ix_(oos_m, g_idx)], nan=0.0) @ w_grp
                        c_s = sep_1 - sep_2
                        f_pct = np.nan_to_num(bars[ak].df.set_index("fecha")["fric_rt_pct"].reindex(fechas_int[oos_m]).ffill().bfill().to_numpy(np.float64), nan=0.0005)
                        c_n = 0.5 * np.abs(np.diff(np.r_[0.0, p_net])) * f_pct * w_sum
                        net1_y += (sep_1 + c_s) - c_n
                        c_sep_tot += float(np.sum(c_s))
                        c_net_tot += float(np.sum(c_n))
                    elif tf == "H1" and ak in h1_pos_cache:
                        sid_map, p_int8 = h1_pos_cache[ak]
                        sep_1 = np.nan_to_num(R1[np.ix_(oos_m, g_idx)], nan=0.0) @ w_grp
                        sep_2 = np.nan_to_num(R2[np.ix_(oos_m, g_idx)], nan=0.0) @ w_grp
                        c_sep_tot += float(np.sum(sep_1 - sep_2))
                        w_norm = w_grp / w_sum
                        p_net_h1 = np.zeros(p_int8.shape[0], dtype=np.float64)
                        for sid, wi in zip(sub_cat.loc[g_idx, "strat_id"], w_norm):
                            if sid in sid_map:
                                p_net_h1 += wi * p_int8[:, sid_map[sid]].astype(np.float64)
                        bt = backtest_single_v2(bars[ak].df, p_net_h1, cal_dt, has_ohlc=True, compute_timing_100=(with_h1_timing and kk in (10, 25)))
                        n1 = np.nan_to_num(bt["r1"][oos_m].astype(np.float64), nan=0.0) * w_sum
                        n2 = np.nan_to_num(bt["r2"][oos_m].astype(np.float64), nan=0.0) * w_sum
                        c_net_tot += float(np.sum(n1 - n2))
                        net1_y += n1
                idx_o = cal_dt[oos_m]
                for arr, ml, sl in ((sep1_y, m_sep, so_sep), (net1_y, m_net, so_net), (tim_y, m_tim, so_tim)):
                    s = pd.Series(arr, index=idx_o)
                    ml.append(s.groupby(s.index.to_period("M")).sum())
                    sd_s = float(s.std(ddof=1))
                    sl.append(float(math.sqrt(252.0) * s.mean() / sd_s) if sd_s > 1e-9 else 0.0)
            st_n = _stats_4cols({"sep": pd.concat(m_sep), "net": pd.concat(m_net), "tim": pd.concat(m_tim)}, {"sep": so_sep, "net": so_net, "tim": so_tim})
            sav = (1.0 - c_net_tot / c_sep_tot) * 100.0 if c_sep_tot > 1e-9 else 0.0
            st_n["ahorro_friccion_pct"] = round(float(sav), 1)
            out_n[str(kk)] = st_n
        return out_n

    mask_h1_fech = lambda st, org: np.flatnonzero((nk == "REAL") & _fech(org) & (cat["timeframe"].to_numpy() == "H1") & st["ok"].to_numpy() & (st["t"].to_numpy() > 0.3))
    mask_sym_fech = lambda st, org: np.flatnonzero(gen_fns["GEN_FECHADO_SIMETRICO"](org) & st["ok"].to_numpy() & (st["t"].to_numpy() > 0.5))
    netting_res = {
        "GEN_FECHADO_SIMETRICO": _netting_suite(mask_sym_fech, (5, 10, 25, 50, 100), with_h1_timing=False),
        "H1_Alta_Frec_11m": _netting_suite(mask_h1_fech, (5, 10, 25, 50), with_h1_timing=True),
    }

    # 4) Forense Signed_R2 vs Unsigned_R2 contra Sh_Timing_OOS (100 despl.) + Cadencia de regeneracion
    real_idx = np.flatnonzero(nk == "REAL")
    f_rows = []
    for org in ORIGENES_V2_16:
        is_m = (fechas_int < org) & mask_dr
        oos_m = (fechas_int >= org) & (fechas_int < min(_add_months_int(org, 12), 20261001)) & mask_dr
        st1 = compute_col_stats(R1, TR, is_m, fechas_int, min_days=160)
        st2 = compute_col_stats(R2, TR, is_m, fechas_int, min_days=160)
        sto = compute_col_stats(R1, TR, oos_m, fechas_int, min_days=90)
        stt = compute_col_stats(RTim, TR, oos_m, fechas_int, min_days=90)
        sta = compute_col_stats(RAlp, TR, oos_m, fechas_int, min_days=90)
        M_is = R1[is_m]
        ur2 = np.zeros(len(cat)); sr2 = np.zeros(len(cat))
        for j in real_idx:
            v = M_is[:, j]; v = v[np.isfinite(v)]
            if len(v) >= 60:
                eq = np.cumsum(v)
                c = float(np.corrcoef(np.arange(len(eq)), eq)[0, 1]) if np.std(eq) > 1e-12 else 0.0
                if np.isfinite(c):
                    ur2[j] = c * c
                    sr2[j] = (1.0 if c >= 0 else -1.0) * (c * c)
        for j in real_idx:
            if not (st1["ok"].iloc[j] and sto["ok"].iloc[j]):
                continue
            s1 = float(st1["sh"].iloc[j]); s2 = float(st2["sh"].iloc[j])
            f_rows.append({
                "origen": org, "t_IS": float(st1["t"].iloc[j]), "Sharpe_IS": s1,
                "Unsigned_R2": float(ur2[j]), "Signed_R2": float(sr2[j]),
                "retencion_2x": float(np.clip(s2 / max(s1, 0.2), -1.0, 1.5)) if s1 > 0.2 else (1.0 if s2 > 0 else 0.0),
                "N_trades_anio": float(st1["tr_yr"].iloc[j]),
                "Sh_Tot_OOS": float(sto["sh"].iloc[j]), "Sh_Tim_OOS": float(stt["sh"].iloc[j]), "Sh_Alp_OOS": float(sta["sh"].iloc[j]),
            })
    df_f = pd.DataFrame(f_rows)
    pred_rows = []
    for f in ("t_IS", "Sharpe_IS", "Signed_R2", "Unsigned_R2", "retencion_2x", "N_trades_anio"):
        ic_t, ic_tim = [], []
        for _, g in df_f.groupby("origen"):
            if g[f].nunique() > 3:
                rt, _ = spearmanr(g[f], g["Sh_Tot_OOS"])
                rm, _ = spearmanr(g[f], g["Sh_Tim_OOS"])
                if np.isfinite(rt):
                    ic_t.append(float(rt))
                if np.isfinite(rm):
                    ic_tim.append(float(rm))
        t_ic = float(np.mean(ic_tim) / (np.std(ic_tim, ddof=1) / math.sqrt(len(ic_tim)))) if len(ic_tim) > 1 and np.std(ic_tim, ddof=1) > 1e-9 else 0.0
        pred_rows.append({"predictor": f, "ic_tot": round(float(np.mean(ic_t)), 4), "ic_timing_100": round(float(np.mean(ic_tim)), 4), "t_timing": round(t_ic, 2)})

    # 5) Cadencia de regeneracion sobre GEN_FECHADO_SIMETRICO (Total, Timing 100 despl., Exposicion)
    wf_idx = np.flatnonzero((fechas_int >= 20100101) & mask_dr)
    wf_dt = cal_dt[wf_idx]
    cad_res = {}
    for lbl, cad_m, mode in (("Frozen_2010", 999, "STD"), ("Regen_24m", 24, "STD"), ("Regen_12m", 12, "STD"), ("Regen_6m", 6, "STD"), ("EWMA_Smooth_12m", 12, "EWMA"), ("Macro_VIX_6m", 6, "MACRO")):
        wt = np.zeros(len(cat), dtype=np.float64)
        nxt = 20100101
        t_arr = np.zeros(len(wf_idx)); m_arr = np.zeros(len(wf_idx)); e_arr = np.zeros(len(wf_idx))
        for kp, gi in enumerate(wf_idx):
            d_i = int(fechas_int[gi])
            if d_i >= nxt:
                sel, wn = _select_proto("P5_v2_EdgeLab_Full", gen_fns["GEN_FECHADO_SIMETRICO"](d_i), d_i)
                wn_full = np.zeros(len(cat), dtype=np.float64)
                if len(sel) > 0:
                    wn_full[sel] = wn
                    if mode == "MACRO":
                        stress = (np.isfinite(vix_prev[gi]) and vix_prev[gi] > 24.0) or (np.isfinite(vixr_prev[gi]) and vixr_prev[gi] > 1.0)
                        if stress:
                            archs = cat["archetype"].to_numpy()
                            mult = np.where((archs == "VOL_REGIME") | (archs == "TREND_BO") | (archs == "CROSS_ASSET"), 1.35, np.where(archs == "MEAN_REV", 0.70, 1.0))
                            wn_full *= mult
                            if np.sum(wn_full) > 0:
                                wn_full /= np.sum(wn_full)
                    if mode == "EWMA" and np.sum(wt) > 0.5:
                        wn_full = 0.30 * wn_full + 0.70 * wt
                        wn_full /= np.sum(wn_full)
                tc = 0.0005 * float(np.sum(np.abs(wn_full - wt)))
                wt = wn_full
                nxt = 99999999 if cad_m >= 900 else _add_months_int(d_i, cad_m)
            else:
                tc = 0.0
            act = np.flatnonzero(wt > 1e-8)
            if len(act) > 0:
                t_arr[kp] = float(np.nan_to_num(R1[gi, act], nan=0.0) @ wt[act]) - tc
                m_arr[kp] = float(np.nan_to_num(RTim[gi, act], nan=0.0) @ wt[act]) - tc
                e_arr[kp] = float(np.nan_to_num(RExp[gi, act], nan=0.0) @ wt[act])
        cad_res[lbl] = _stats_4cols({
            "total": pd.Series(t_arr, index=wf_dt).groupby(wf_dt.to_period("M")).sum(),
            "timing": pd.Series(m_arr, index=wf_dt).groupby(wf_dt.to_period("M")).sum(),
            "exposicion": pd.Series(e_arr, index=wf_dt).groupby(wf_dt.to_period("M")).sum(),
        }, {"total": [float(t_arr.mean() / max(t_arr.std(ddof=1), 1e-9) * math.sqrt(252.0))], "timing": [float(m_arr.mean() / max(m_arr.std(ddof=1), 1e-9) * math.sqrt(252.0))], "exposicion": [float(e_arr.mean() / max(e_arr.std(ddof=1), 1e-9) * math.sqrt(252.0))]})

    # 6) Fuga de DESPL_MIN=60 en tendencia lenta
    df_es = bars["ES"].df
    pos_tsm126 = np.sign(df_es["c"] / df_es["c"].shift(126) - 1.0).fillna(0.0).to_numpy(np.float64)
    despl_sens = {}
    for dmin in (60, 252, 504):
        _, tim_d, exp_d = NT.descomponer(
            lambda q: backtest_single_v2(df_es, q, cal_dt, has_ohlc=True)["r1"],
            pos_tsm126, k=100, semilla=NT.SEMILLA,
        ) if dmin == 60 else (lambda Ls: (lambda nul: (None, backtest_single_v2(df_es, pos_tsm126, cal_dt, True)["r1"] - np.nanmean(np.vstack(nul), axis=0), np.nanmean(np.vstack(nul), axis=0)))([backtest_single_v2(df_es, NT.desplazar(pos_tsm126, L), cal_dt, True)["r1"] for L in Ls]))(NT.desfases(len(pos_tsm126), 100, dmin, NT.SEMILLA))
        t_dr = tim_d[mask_dr & np.isfinite(tim_d)]; e_dr = exp_d[mask_dr & np.isfinite(exp_d)]
        despl_sens[f"ES_TSMOM126_dmin_{dmin}"] = {
            "sh_timing": round(float(math.sqrt(252.0) * np.mean(t_dr) / max(np.std(t_dr, ddof=1), 1e-9)), 3),
            "sh_expo": round(float(math.sqrt(252.0) * np.mean(e_dr) / max(np.std(e_dr, ddof=1), 1e-9)), 3),
        }

    # Benchmark pasivo BH_EQVOL_56 en 2010..2026-09
    bh_l = []
    for org in ORIGENES_V2_16:
        is_m = (fechas_int < org) & mask_dr
        oos_m = (fechas_int >= org) & (fechas_int < min(_add_months_int(org, 12), 20261001)) & mask_dr
        ok_a = np.sum(np.isfinite(A_ret10[is_m]), axis=0) >= 180
        sub = np.nan_to_num(A_ret10[np.ix_(oos_m, ok_a)], nan=0.0)
        s = pd.Series(np.mean(sub, axis=1) if sub.shape[1] else np.zeros(int(oos_m.sum())), index=cal_dt[oos_m])
        bh_l.append(s.groupby(s.index.to_period("M")).sum())
    bh_m = pd.concat(bh_l)
    bh_sh = float(bh_m.mean() / max(bh_m.std(ddof=1), 1e-9) * math.sqrt(12.0))

    OUT_V2_DIR.mkdir(parents=True, exist_ok=True)
    res_v2 = {
        "n_series": len(bars),
        "n_estrategias": len(cat),
        "bh_eqvol_56_sh": round(bh_sh, 3),
        "criterio_claude_24m_7orig": criterio_24m_7orig,
        "protocolos_16orig_12m": protos_16,
        "curva_k_16orig": k_curves,
        "signal_netting": netting_res,
        "forense_predictores_timing": pred_rows,
        "cadencia_regeneracion": cad_res,
        "sensibilidad_despl_min_tendencia_lenta": despl_sens,
    }
    (OUT_V2_DIR / "V2_RESULTADOS_UNIFICADOS.json").write_text(json.dumps(res_v2, indent=2, ensure_ascii=False), encoding="utf-8")
    return res_v2


def run_cripto_long_only_y_margen() -> dict:
    """Auditoría solicitada por Claude: pata compradora sola 2018-2020 vs Universo PiT + post-Binance Margin 2019-08+ + corr(CM4, OFI1)."""
    exigir_contada("docs/research/cripto_ofi_pre_2017_2020_20261128/PREREGISTRO.md")
    exigir_contada("docs/research/cripto_cm4_pre_2017_2020_20261128/PREREGISTRO.md")
    bars = load_spot_ofi_universe()
    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    QV = pd.DataFrame({s: df["qvol"] for s, df in bars.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in bars.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in bars.items()}).reindex(C.index)
    corte = pd.Timestamp("2021-01-01")
    C = C[C.index < corte]
    QV, CNT, TQV = QV.reindex(C.index), CNT.reindex(C.index), TQV.reindex(C.index)
    F_zero = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    r_safe = _safe_close_returns(C).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r_safe.rolling(60, min_periods=20).std() * np.sqrt(365.0)
    vol30 = r_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live25 = C.notna().rolling(25, min_periods=25).sum() >= 25
    m_qvol = QV.resample("ME").sum().shift(1)
    top25_m = m_qvol.where(m_qvol > 0).rank(axis=1, ascending=False, method="first") <= 25
    per_idx = C.index.to_period("M")
    tmap = {p: top25_m.loc[ts] for ts, p in zip(top25_m.index, top25_m.index.to_period("M"))}
    pit_m = pd.DataFrame(False, index=C.index, columns=C.columns)
    for i, p in enumerate(per_idx):
        if p in tmap:
            pit_m.iloc[i] = tmap[p].reindex(C.columns, fill_value=False).to_numpy()
    E_pit = pit_m & live25 & (vol60 >= 0.25) & C.notna() & (TQV > 0) & (CNT > 0)
    valid_months = E_pit.sum(axis=1).groupby(per_idx).median()
    start_ts = valid_months[valid_months >= 8].index.min().start_time

    # Senales congeladas OFI1, OFI3 y CM4
    ofi = ((2.0 * TQV - QV) / QV.clip(lower=1e-6)).clip(-1.0, 1.0)
    avg_sz = np.log((QV / CNT.clip(lower=1.0)).clip(lower=1.0))
    ofi21 = (ofi.rolling(21, min_periods=10).mean() / ofi.rolling(21, min_periods=10).std().clip(lower=1e-4)).where(E_pit)
    wf14 = ((ofi * avg_sz.where(E_pit).rank(axis=1, pct=True)).rolling(14, min_periods=8).mean() / ofi.rolling(14, min_periods=8).std().clip(lower=1e-4)).where(E_pit)
    eff14 = (C - C.shift(14)) / C.diff().abs().rolling(14, min_periods=7).sum().clip(lower=1e-9)
    cnt14 = CNT.rolling(14, min_periods=7).mean() / CNT.rolling(60, min_periods=20).mean().clip(lower=1.0)
    cm4 = (eff14 * np.log1p(cnt14.clip(lower=0.0))).where(E_pit)

    # Benchmark Universo Elegible PiT 1/vol (peso bruto total +1.0 para comparar patas largas puras)
    w_univ_base = inv_vol.where(E_pit, 0.0)
    w_univ_raw = w_univ_base.div(w_univ_base.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
    w_univ = _stagger_weights(w_univ_raw, E_pit, 5)
    s_univ, _, _, _ = _pnl(C, w_univ, F_zero, 20.0 / 10_000.0, r_override=r_safe)
    s_univ = s_univ.loc[start_ts:]

    def _legs(score_df: pd.DataFrame) -> dict[str, pd.DataFrame]:
        rk = score_df.rank(axis=1, ascending=False, method="first")
        na = score_df.notna().sum(axis=1).to_numpy()[:, None]
        pl = ((rk <= 4) & (na >= 8)).astype(float)
        ps = -((rk >= na - 3) & (na >= 8)).astype(float)
        # Pata larga sola normalizada a +1.0 gross (= suma pesos 1.0, igual que Universo PiT) y L/S canonico (+0.5/-0.5 = 1.0 gross)
        wl_raw = (pl * inv_vol).where(E_pit, 0.0)
        wl_raw = wl_raw.div(wl_raw.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0).clip(upper=0.40)
        wl_raw = wl_raw.div(wl_raw.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
        wl = _stagger_weights(wl_raw, E_pit, 5)
        wls = _stagger_weights(_normalize_active_neutral(pl + ps, inv_vol, max_w=0.20), E_pit, 5)
        return {"L_only": wl, "LS": wls}

    def _st_k65(ser: pd.Series) -> dict:
        m = ser.resample("ME").sum()
        n = int(len(m))
        mu, sd = float(m.mean()), float(m.std(ddof=1))
        sh = mu / sd * math.sqrt(12.0) if sd > 0 else 0.0
        t = mu / (sd / math.sqrt(n)) if sd > 0 and n > 1 else 0.0
        se = math.sqrt((1.0 + 0.5 * sh * sh / 12.0) / max(n / 12.0, 0.1))
        return {"meses": n, "sh": round(sh, 3), "t": round(t, 2), "ic95": [round(sh - 1.96 * se, 3), round(sh + 1.96 * se, 3)], "mde_80": round(2.487 * se, 3), "p": round(1.0 - _phi(t), 4)}

    legs_map = {n: _legs(sc) for n, sc in (("OFI1", ofi21), ("OFI3", wf14), ("CM4", cm4))}
    out_c = {"n_pares": len(bars), "inicio": str(start_ts.date()), "reglas": {}}

    pnl_cache = {}
    for nom in ("OFI1", "OFI3", "CM4"):
        sl20, _, _, _ = _pnl(C, legs_map[nom]["L_only"], F_zero, 20.0 / 10_000.0, r_override=r_safe)
        sls20, _, _, _ = _pnl(C, legs_map[nom]["LS"], F_zero, 20.0 / 10_000.0, r_override=r_safe)
        sls40, _, _, _ = _pnl(C, legs_map[nom]["LS"], F_zero, 40.0 / 10_000.0, r_override=r_safe)
        sl20 = sl20.loc[start_ts:]
        sls20 = sls20.loc[start_ts:]
        sls40 = sls40.loc[start_ts:]
        pnl_cache[nom] = (sl20, sls20, sls40)
        ex_long = sl20 - s_univ
        out_c["reglas"][nom] = {
            "long_only_exceso_vs_pit_32m_20pb": _st_k65(ex_long),
            "long_short_post_margen_1908_17m_20pb": _st_k65(sls20.loc[sls20.index >= "2019-08-01"]),
            "long_short_post_margen_1908_17m_40pb": _st_k65(sls40.loc[sls40.index >= "2019-08-01"]),
            "long_short_full_32m_20pb": _st_k65(sls20),
        }

    # OFI_Canasta_InvVol con pesos DESC congelados (0.5317 / 0.4683)
    can_l = W_OFI1_FROZEN * pnl_cache["OFI1"][0] + W_OFI3_FROZEN * pnl_cache["OFI3"][0]
    can_ls20 = W_OFI1_FROZEN * pnl_cache["OFI1"][1] + W_OFI3_FROZEN * pnl_cache["OFI3"][1]
    can_ls40 = W_OFI1_FROZEN * pnl_cache["OFI1"][2] + W_OFI3_FROZEN * pnl_cache["OFI3"][2]
    out_c["reglas"]["OFI_Canasta"] = {
        "long_only_exceso_vs_pit_32m_20pb": _st_k65(can_l - s_univ),
        "long_short_post_margen_1908_17m_20pb": _st_k65(can_ls20.loc[can_ls20.index >= "2019-08-01"]),
        "long_short_post_margen_1908_17m_40pb": _st_k65(can_ls40.loc[can_ls40.index >= "2019-08-01"]),
        "long_short_full_32m_20pb": _st_k65(can_ls20),
    }

    (ROOT / "docs/research/cripto_ofi_pre_2017_2020_20261128/AUDITORIA_LONG_ONLY_Y_MARGEN.json").write_text(
        json.dumps(out_c, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return out_c


def run_asx_vol_local_sin_holdout() -> dict:
    """Ejecuta `CARRIL2_VOL_LOCAL` sobre ASX200 (^AXVI vs ^VIX) estrictamente en DESC+REP (sin HOLDOUT A5), lo que Claude no tenía."""
    exigir_contada("docs/research/carril2_vol_local_20261127/PREREGISTRO.md")
    B = CSF._barras("ASX200")
    axvi = pd.read_parquet(ROOT / "data/confianza_sf/AXVI.parquet")["c"]
    vix = pd.read_parquet(ROOT / "data/confianza_sf/VIX.parquet")["c"]
    all_f = B[(B["fecha"] >= 20080102) & (B["fecha"] < 20261001)]["fecha"].to_numpy(np.int64)
    all_m_dr = sorted({pd.Timestamp(str(int(f))).to_period("M") for f in all_f if a5_bloque(int(f)) in ("DESC", "REP")})
    out = {}
    for mode, iv_s in (("LOCAL_AXVI", axvi), ("VIX_EEUU", vix)):
        T = CVL._eval_pair(B, None, iv_s, 3.0, None, 20080102)
        in_dr = np.asarray([(a5_bloque(int(a)) in ("DESC", "REP")) and (a5_bloque(int(b)) in ("DESC", "REP")) for a, b in zip(T["fecha"], T["fecha_sal"])], dtype=bool)
        T = T[in_dr].copy()
        T["mes"] = pd.to_datetime(T["fecha"].astype(str)).dt.to_period("M")
        exigir_sin_holdout_no_abierto(T["fecha"].astype(int).tolist() + T["fecha_sal"].astype(int).tolist(), "CARRIL2_VOL_LOCAL")
        out[mode] = {}
        for r in ("C2_VBB", "C2_VZ_1F", "C2_EVRP_1F"):
            mr = T[T["definicion"] == r].groupby("mes")["R"].sum().reindex(all_m_dr).fillna(0.0)
            mc = T[T["definicion"] == r + "N"].groupby("mes")["R"].sum().reindex(all_m_dr).fillna(0.0)
            out[mode][r] = {"regla": CVL._stats(mr), "control_N": CVL._stats(mc), "diff": CVL._stats(mr - mc), "ops": int((T["definicion"] == r).sum())}
    return {"meses_dr": len(all_m_dr), "resultados": out}


def build_charts(m5_comp: dict, v2_res: dict, cr_res: dict, asx_res: dict) -> None:
    plt.rcParams.update({"figure.facecolor": "#fff", "axes.facecolor": "#fafafa", "axes.grid": True, "grid.alpha": 0.3, "font.size": 8.4})

    # Gráfico 1: Auditoría de Sesgo Tipo II vs Control Tipo I de Claude
    fig, axes = plt.subplots(2, 2, figsize=(15.0, 9.2), dpi=150)
    fig.suptitle("Auditoría a Claude: Control Tipo I vs Sesgo Tipo II en Evaluación del Motor, Potencia y Frentes", fontsize=11.8, fontweight="bold", y=0.98)

    # Panel A: Error Tipo II (probabilidad de fallar t >= 1.645 cuando existe timing verdadero Sh_true=0.35)
    ax = axes[0, 0]
    yrs_grid = np.array([5, 10.5, 16.0, 25, 40, 60])
    se_grid = np.sqrt((1.0 + 0.5 * 0.35**2 / 12.0) / yrs_grid)
    for sh_true, col in ((0.25, "#fd7e14"), (0.35, "#dc3545"), (0.50, "#0d6efd")):
        power = [1.0 - _phi(1.645 - sh_true / s) for s in se_grid]
        ax.plot(yrs_grid, np.array(power) * 100.0, marker="o", lw=2.0, color=col, label=f"Potencia si Timing real = {sh_true:.2f}")
    ax.axhline(80, color="#198754", ls="--", lw=1.2, label="Meta 80% potencia (Beta <= 20%)")
    ax.axvline(10.5, color="#333", ls=":", lw=1.2, label="M5 Claude (126m = 10.5a)")
    ax.axvline(16.75, color="#6f42c1", ls="-.", lw=1.2, label="V2 (201m = 16.75a)")
    ax.set_xlabel("Años independientes equivalentes (T)")
    ax.set_ylabel("Probabilidad de superar t >= 1.645 (%)")
    ax.set_ylim(0, 102)
    ax.set_title("A. ASIMETRÍA TIPO I / TIPO II: EL UMBRAL BINARIO DESTRUYE TIMING REAL", fontweight="bold")
    ax.legend(fontsize=7.2)

    # Panel B: Progresión M5 (9 series) -> M5 --completo (30 series) -> V2 (56 series P5_v2 Fechado Simétrico)
    ax = axes[0, 1]
    c5_top = m5_comp["carteras"]["Top10_fechado"]["timing"]["sharpe_anual"]
    c5_p5 = m5_comp["carteras"]["P5_EdgeLab_fechado"]["timing"]["sharpe_anual"]
    v2_top7 = v2_res["criterio_claude_24m_7orig"]["Top10_fechado_V2"]["timing"]["sh"]
    v2_p5_7 = v2_res["criterio_claude_24m_7orig"]["P5_v2_fechado_24m"]["timing"]["sh"]
    v2_p5_16 = v2_res["protocolos_16orig_12m"]["GEN_FECHADO_SIMETRICO"]["P5_v2_EdgeLab_Full"]["timing"]["sh"]
    v2_tot_16 = v2_res["protocolos_16orig_12m"]["GEN_FECHADO_SIMETRICO"]["P5_v2_EdgeLab_Full"]["total"]["sh"]
    v2_exp_16 = v2_res["protocolos_16orig_12m"]["GEN_FECHADO_SIMETRICO"]["P5_v2_EdgeLab_Full"]["exposicion"]["sh"]
    lbls = ["M5v3 9s\nTop10", "M5 comp\nTop10", "M5 comp\nP5_fech", "V2 56s 24m\nTop10", "V2 56s 24m\nP5_v2", "V2 56s 16o\nP5_v2 Tim", "V2 56s 16o\nP5_v2 Exp"]
    vals = [0.38, c5_top, c5_p5, v2_top7, v2_p5_7, v2_p5_16, v2_exp_16]
    cols = ["#adb5bd", "#6c757d", "#20c997", "#0dcaf0", "#0d6efd", "#198754", "#6f42c1"]
    x = np.arange(len(lbls))
    ax.bar(x, vals, color=cols, edgecolor="#333")
    for xi, vi in zip(x, vals):
        ax.text(xi, vi + 0.02, f"{vi:+.2f}", ha="center", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(lbls, fontsize=7.1)
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_ylabel("Sharpe OOS anualizado")
    ax.set_title("B. TOP-10 INGENUO (M5) VS MOTOR DECORRELACIONADO P5_V2", fontweight="bold")

    # Panel C: Cripto OFI / CM4 Spot 2018-2020 (Pata Compradora Sola vs PiT + Post-Margen)
    ax = axes[1, 0]
    cr_names = ["OFI1", "OFI_Canasta", "CM4"]
    xc = np.arange(len(cr_names))
    l_sh = [cr_res["reglas"][n]["long_only_exceso_vs_pit_32m_20pb"]["sh"] for n in cr_names]
    pm_sh = [cr_res["reglas"][n]["long_short_post_margen_1908_17m_20pb"]["sh"] for n in cr_names]
    f_sh = [cr_res["reglas"][n]["long_short_full_32m_20pb"]["sh"] for n in cr_names]
    ax.bar(xc - 0.25, l_sh, width=0.24, color="#198754", edgecolor="#333", label="Pata Compradora > PiT (32m)")
    ax.bar(xc, pm_sh, width=0.24, color="#0d6efd", edgecolor="#333", label="L/S Post-Margen 19-08 (17m)")
    ax.bar(xc + 0.25, f_sh, width=0.24, color="#6f42c1", edgecolor="#333", label="L/S Completo Spot (32m)")
    ax.set_xticks(xc); ax.set_xticklabels(cr_names)
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_ylabel("Sharpe OOS Spot (20 pb RT)")
    ax.set_title("C. CRIPTO SPOT 2018-2020: PATA COMPRADORA Y POST-MARGEN", fontweight="bold")
    ax.legend(fontsize=7.1)

    # Panel D: H1 Separado vs Netted + ASX200 DESC+REP
    ax = axes[1, 1]
    hk = ("5", "10", "25", "50")
    xh = np.arange(len(hk))
    h_sep = [v2_res["signal_netting"]["H1_Alta_Frec_11m"][k]["sep"]["sh"] for k in hk]
    h_net = [v2_res["signal_netting"]["H1_Alta_Frec_11m"][k]["net"]["sh"] for k in hk]
    h_sav = [v2_res["signal_netting"]["H1_Alta_Frec_11m"][k]["ahorro_friccion_pct"] for k in hk]
    ax.bar(xh - 0.18, h_sep, width=0.35, color="#dc3545", edgecolor="#333", label="H1 Separado (Sh)")
    ax.bar(xh + 0.18, h_net, width=0.35, color="#198754", edgecolor="#333", label="H1 Signal-Netted (Sh)")
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_xticks(xh); ax.set_xticklabels([f"K={k}" for k in hk])
    ax.set_ylabel("Sharpe OOS H1 (11 mercados)")
    ax.set_title("D. SIGNAL NETTING EN H1 (11 MERCADOS): AHORRO DE COSTOS REAL", fontweight="bold")
    ax2 = ax.twinx()
    ax2.plot(xh, h_sav, color="#0d6efd", marker="o", lw=1.8, label="Ahorro fricción (%)")
    ax2.set_ylabel("Ahorro fricción (%)"); ax2.set_ylim(0, 100); ax2.grid(False)
    ax.legend(loc="lower right", fontsize=7.2)

    plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.95])
    for dest in (AUDIT_DIR / "auditoria_sesgo_tipo2_claude_20261128.png",) + ((ART_DIR / "auditoria_sesgo_tipo2_claude_20261128.png",) if ART_DIR.is_dir() else ()):
        fig.savefig(dest, dpi=150)
    plt.close(fig)

    # Gráfico 2: V2-M4 Síntesis 56 series (Curva K Timing vs Expo, K*, Protocolos 4 columnas, Cadencia)
    fig, axes = plt.subplots(2, 2, figsize=(15.0, 9.2), dpi=150)
    fig.suptitle("META_SIMULADOR_EDGELAB V2 (56 Series 20y): Timing (100 Despl.) vs Exposición, Curva K*, Protocolos y Cadencia", fontsize=11.8, fontweight="bold", y=0.98)

    ax = axes[0, 0]
    ks = (1, 2, 5, 10, 15, 25, 50, 100)
    y_t = [v2_res["curva_k_16orig"][str(k)]["timing"]["sh"] for k in ks]
    se_t = [v2_res["curva_k_16orig"][str(k)]["timing"]["se_org"] for k in ks]
    y_e = [v2_res["curva_k_16orig"][str(k)]["exposicion"]["sh"] for k in ks]
    y_tot = [v2_res["curva_k_16orig"][str(k)]["total"]["sh"] for k in ks]
    ax.errorbar(ks, y_tot, yerr=0.0, marker="s", lw=1.6, ls="--", color="#0d6efd", label="Total OOS")
    ax.errorbar(ks, y_t, yerr=se_t, marker="o", capsize=3, lw=2.1, color="#198754", label="Timing (100 despl. ± SE origen)")
    ax.plot(ks, y_e, marker="^", lw=1.6, ls=":", color="#fd7e14", label="Exposición (100 despl.)")
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_xscale("log"); ax.set_xticks(ks); ax.set_xticklabels([str(k) for k in ks])
    ax.set_title("A. LEY DE N_STRATS EN TIMING VS EXPOSICIÓN (GEN_FECHADO_SIMETRICO)", fontweight="bold")
    ax.set_xlabel("K estrategias (escala log)"); ax.set_ylabel("Sharpe OOS (16 orígenes)")
    ax.legend(fontsize=7.2)

    ax = axes[0, 1]
    pr_keys = ["P1_Naive_Top10", "P2_Split_Chrono", "P3_Interleaved_A5", "P4_MultiAsset_Transfer", "P5_v2_EdgeLab_Full", "K_Star_PreReg"]
    pr_lbls = ["P1\nTop10", "P2\nSplit", "P3\nA5", "P4\nMultiA", "P5_v2\nFull", "K*\nPreReg"]
    xp = np.arange(len(pr_keys))
    p_d = v2_res["protocolos_16orig_12m"]["GEN_FECHADO_SIMETRICO"]
    ax.bar(xp - 0.25, [p_d[k]["total"]["sh"] for k in pr_keys], width=0.24, color="#0d6efd", edgecolor="#333", label="Total")
    ax.bar(xp, [p_d[k]["timing"]["sh"] for k in pr_keys], width=0.24, color="#198754", edgecolor="#333", label="Timing (100 despl.)")
    ax.bar(xp + 0.25, [p_d[k]["exposicion"]["sh"] for k in pr_keys], width=0.24, color="#fd7e14", edgecolor="#333", label="Exposición")
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_xticks(xp); ax.set_xticklabels(pr_lbls, fontsize=7.6)
    ax.set_title("B. PROTOCOLOS 16 ORÍGENES (56 SERIES, GEN_FECHADO_SIMETRICO)", fontweight="bold")
    ax.set_ylabel("Sharpe OOS mensual")
    ax.legend(fontsize=7.2)

    ax = axes[1, 0]
    g_keys = ["GEN_FECHADO_SIMETRICO", "GEN_PRIOR_SIMETRICO", "GEN_EDGELAB_PRIOR", "GEN_NEUTRO_FECHADO", "GEN_NULO_DIR", "GEN_NULO_SIM"]
    g_lbls = ["FECHADO\nSIM", "PRIOR\nSIM", "EDGELAB\nPRIOR V1", "NEUTRO\nFECH", "NULO\nDIR", "NULO\nSIM"]
    xg = np.arange(len(g_keys))
    ax.bar(xg - 0.18, [v2_res["protocolos_16orig_12m"][g]["P5_v2_EdgeLab_Full"]["timing"]["sh"] for g in g_keys], width=0.35, color="#198754", edgecolor="#333", label="P5_v2 Timing (100 despl.)")
    ax.bar(xg + 0.18, [v2_res["protocolos_16orig_12m"][g]["P5_v2_EdgeLab_Full"]["exposicion"]["sh"] for g in g_keys], width=0.35, color="#fd7e14", edgecolor="#333", label="P5_v2 Exposición")
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_xticks(xg); ax.set_xticklabels(g_lbls, fontsize=7.3)
    ax.set_title("C. GENERADORES EN P5_V2: TIMING VS EXPOSICIÓN VS NULOS", fontweight="bold")
    ax.set_ylabel("Sharpe OOS mensual")
    ax.legend(fontsize=7.2)

    ax = axes[1, 1]
    c_keys = list(v2_res["cadencia_regeneracion"].keys())
    xc = np.arange(len(c_keys))
    ax.bar(xc - 0.18, [v2_res["cadencia_regeneracion"][k]["timing"]["sh"] for k in c_keys], width=0.35, color="#198754", edgecolor="#333", label="Timing (100 despl.)")
    ax.bar(xc + 0.18, [v2_res["cadencia_regeneracion"][k]["total"]["sh"] for k in c_keys], width=0.35, color="#0d6efd", edgecolor="#333", label="Total")
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_xticks(xc); ax.set_xticklabels(["Frozen", "24m", "12m", "6m", "EWMA\n12m", "Macro\nVIX"], fontsize=7.3)
    ax.set_title("D. CADENCIA DE REGENERACIÓN Y RÉGIMEN EN TIMING PURO", fontweight="bold")
    ax.set_ylabel("Sharpe OOS (2010-2026-09)")
    ax.legend(fontsize=7.2)

    plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.95])
    for dest in (OUT_V2_DIR / "v2_m4_v1_vs_v2_sintesis.png",) + ((ART_DIR / "v2_m4_v1_vs_v2_sintesis.png",) if ART_DIR.is_dir() else ()):
        fig.savefig(dest, dpi=150)
    plt.close(fig)


def main() -> int:
    t0 = time.time()
    print("=== 1. Corriendo M5 --completo (V1 39 series/canastas, 100 despl.) ===", flush=True)
    m5_comp = run_m5_completo()
    print("=== 2. Corriendo Meta-Simulador V2 Unificado (56 series, 100 despl.) ===", flush=True)
    v2_res = run_v2_unificado()
    print("=== 3. Corriendo Auditoria Cripto Spot 2018-2020 (Long-Only & Post-Margen) ===", flush=True)
    cr_res = run_cripto_long_only_y_margen()
    print("=== 4. Corriendo CARRIL2_VOL_LOCAL ASX200 (^AXVI vs ^VIX) en DESC+REP limpio ===", flush=True)
    asx_res = run_asx_vol_local_sin_holdout()

    build_charts(m5_comp, v2_res, cr_res, asx_res)
    audit_num = {
        "elapsed_s": round(time.time() - t0, 1),
        "m5_completo_carteras": m5_comp["carteras"],
        "v2_criterio_claude_24m_7orig": v2_res["criterio_claude_24m_7orig"],
        "v2_p5_fechado_16orig": v2_res["protocolos_16orig_12m"]["GEN_FECHADO_SIMETRICO"],
        "cripto_long_only_y_margen": cr_res,
        "asx200_vol_local_desc_rep": asx_res,
    }
    (AUDIT_DIR / "AUDITORIA_ANTIGRAVITY_NUMEROS.json").write_text(json.dumps(audit_num, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(audit_num, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())