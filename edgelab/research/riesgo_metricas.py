"""Métricas canónicas de riesgo (`R` vs puntos), buckets de stop, sizing y evaluación prop.

Diseñado para cero dependencias fuera del lock de EdgeLab (solo stdlib + numpy + pandas)
y uso uniforme tanto en barridos de investigación (`HOLDOUT-A5`) como en asignación
de riesgo por operación y de cartera.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgelab.research import a5 as A5


def _mdd_desde_serie(x: np.ndarray) -> float:
    """Magnitud positiva de máximo drawdown sobre una secuencia de retornos."""
    if len(x) == 0:
        return 0.0
    eq = np.cumsum(np.asarray(x, dtype=float))
    pk = np.maximum.accumulate(np.concatenate([[0.0], eq]))[1:]
    dd = pk - eq
    return float(np.max(dd)) if len(dd) else 0.0


def _pf(x: np.ndarray) -> float:
    """Profit factor acotado a [0, 99.0] para estabilidad numérica y JSON limpio."""
    if len(x) == 0:
        return 0.0
    pos = float(np.sum(x[x > 0.0]))
    neg = float(np.abs(np.sum(x[x < 0.0])))
    if neg <= 1e-12:
        return 99.0 if pos > 1e-12 else 0.0
    return float(min(pos / neg, 99.0))


def _spearman_np(x: np.ndarray, y: np.ndarray) -> float:
    """Correlación de Spearman sin scipy (rangos medios via pandas)."""
    if len(x) < 3:
        return 0.0
    rx = pd.Series(x).rank(method="average").to_numpy(dtype=float)
    ry = pd.Series(y).rank(method="average").to_numpy(dtype=float)
    sx = float(np.std(rx))
    sy = float(np.std(ry))
    if sx <= 1e-12 or sy <= 1e-12:
        return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])


def diagnostico_r_vs_puntos(
    ses: Any,
    pnl_neto_pts: Any,
    risk_pts: Any,
    fric_base_pts: float,
    mult_usd: float = 1.0,
) -> dict[str, Any]:
    """Compara expectativa en `R` (`neto/risk`) frente a puntos/1 contrato fijo y detecta sesgo de stop."""
    ses_a = np.asarray(ses, dtype=np.int64)
    pnl_a = np.asarray(pnl_neto_pts, dtype=float)
    rsk_a = np.asarray(risk_pts, dtype=float)
    ok = np.isfinite(pnl_a) & np.isfinite(rsk_a) & (rsk_a > 0.0)
    n = int(np.sum(ok))
    if n < 1:
        return {
            "n": 0,
            "mean_R": float("nan"),
            "sum_R": 0.0,
            "pf_R": 0.0,
            "wr": float("nan"),
            "mdd_R": 0.0,
            "ret_mdd_R": 0.0,
            "p_ses_R": 1.0,
            "mean_pts": float("nan"),
            "sum_pts": 0.0,
            "sum_usd": 0.0,
            "pf_pts": 0.0,
            "mdd_pts": 0.0,
            "ret_mdd_pts": 0.0,
            "p_ses_pts": 1.0,
            "risk_min": float("nan"),
            "risk_p10": float("nan"),
            "risk_med": float("nan"),
            "risk_p90": float("nan"),
            "risk_max": float("nan"),
            "risk_p90_p10": float("nan"),
            "fric_med_R": float("nan"),
            "spearman_risk_r": 0.0,
            "sesgo_puntos_ok": False,
            "alerta_sesgo_puntos": False,
        }

    s = ses_a[ok]
    pts = pnl_a[ok]
    rsk = rsk_a[ok]
    r = pts / rsk
    fric_r = float(fric_base_pts) / rsk

    m_r, _, p_r = A5.cluster(s, r)
    m_pts, _, p_pts = A5.cluster(s, pts)
    sum_r = float(np.sum(r))
    sum_pts = float(np.sum(pts))
    pf_r = _pf(r)
    pf_pts = _pf(pts)
    mdd_r = _mdd_desde_serie(r)
    mdd_pts = _mdd_desde_serie(pts)
    ret_mdd_r = float(sum_r / mdd_r) if mdd_r > 1e-12 else (99.0 if sum_r > 0 else 0.0)
    ret_mdd_pts = float(sum_pts / mdd_pts) if mdd_pts > 1e-12 else (99.0 if sum_pts > 0 else 0.0)

    q10, q50, q90 = np.quantile(rsk, [0.10, 0.50, 0.90])
    disp = float(q90 / max(float(q10), 1e-9))
    sp = _spearman_np(rsk, r)

    sesgo_ok = bool((n >= 5) and (m_r > 0.0) and (sum_r > 0.0) and (pf_r > 1.0))
    alerta = bool(
        (m_pts > 0.0 and m_r <= 0.0)
        or (pf_pts / max(pf_r, 1e-6) >= 1.5 and disp >= 2.0)
        or (disp >= 4.0 and abs(sp) >= 0.12)
    )

    return {
        "n": n,
        "mean_R": float(m_r),
        "sum_R": sum_r,
        "pf_R": pf_r,
        "wr": float(np.mean(r > 0.0)),
        "mdd_R": mdd_r,
        "ret_mdd_R": ret_mdd_r,
        "p_ses_R": float(p_r),
        "mean_pts": float(m_pts),
        "sum_pts": sum_pts,
        "sum_usd": float(sum_pts * float(mult_usd)),
        "pf_pts": pf_pts,
        "mdd_pts": mdd_pts,
        "ret_mdd_pts": ret_mdd_pts,
        "p_ses_pts": float(p_pts),
        "risk_min": float(np.min(rsk)),
        "risk_p10": float(q10),
        "risk_med": float(q50),
        "risk_p90": float(q90),
        "risk_max": float(np.max(rsk)),
        "risk_p90_p10": disp,
        "fric_med_R": float(np.median(fric_r)),
        "spearman_risk_r": sp,
        "sesgo_puntos_ok": sesgo_ok,
        "alerta_sesgo_puntos": alerta,
    }


def descomposicion_buckets_stop(
    pnl_neto_pts: Any,
    risk_pts: Any,
    fric_base_pts: float,
    cortes_pts: list[float] | None = None,
) -> dict[str, Any]:
    """Descompone desempeño en `R` y puntos por tamaño de stop y por fricción relativa (`fric/R`)."""
    pnl_a = np.asarray(pnl_neto_pts, dtype=float)
    rsk_a = np.asarray(risk_pts, dtype=float)
    ok = np.isfinite(pnl_a) & np.isfinite(rsk_a) & (rsk_a > 0.0)
    pts = pnl_a[ok]
    rsk = rsk_a[ok]
    r = pts / rsk
    fric_r = float(fric_base_pts) / rsk

    if len(rsk) == 0:
        return {"cortes_pts": [], "por_stop": [], "por_fric": []}

    if cortes_pts is None:
        qs = np.quantile(rsk, [0.25, 0.50, 0.75])
        internos = sorted({round(float(v), 4) for v in qs if np.isfinite(v) and v > 0.0})
    else:
        internos = sorted({float(v) for v in cortes_pts if np.isfinite(v) and v > 0.0})

    edges = [0.0] + internos + [float("inf")]
    por_stop: list[dict[str, Any]] = []
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        if i == 0:
            m = rsk <= hi if np.isfinite(hi) else np.ones(len(rsk), dtype=bool)
        elif np.isfinite(hi):
            m = (rsk > lo) & (rsk <= hi)
        else:
            m = rsk > lo
        etiq = f"[{lo:.2f}, {hi:.2f}]" if np.isfinite(hi) else f"({lo:.2f}, inf)"
        n_b = int(np.sum(m))
        if n_b == 0:
            por_stop.append(
                {
                    "etiqueta": etiq,
                    "n": 0,
                    "mean_R": float("nan"),
                    "sum_R": 0.0,
                    "mean_pts": float("nan"),
                    "sum_pts": 0.0,
                    "wr": float("nan"),
                    "fric_med_R": float("nan"),
                    "pf_R": 0.0,
                }
            )
            continue
        rb, pb, fb = r[m], pts[m], fric_r[m]
        por_stop.append(
            {
                "etiqueta": etiq,
                "n": n_b,
                "mean_R": float(np.mean(rb)),
                "sum_R": float(np.sum(rb)),
                "mean_pts": float(np.mean(pb)),
                "sum_pts": float(np.sum(pb)),
                "wr": float(np.mean(rb > 0.0)),
                "fric_med_R": float(np.median(fb)),
                "pf_R": _pf(rb),
            }
        )

    fric_bins = [(0.0, 0.04, "[0.00, 0.04]"), (0.04, 0.08, "(0.04, 0.08]"), (0.08, 0.15, "(0.08, 0.15]"), (0.15, float("inf"), "(0.15, inf)")]
    por_fric: list[dict[str, Any]] = []
    for idx_f, (lo, hi, etiq) in enumerate(fric_bins):
        if idx_f == 0:
            m = fric_r <= hi
        elif np.isfinite(hi):
            m = (fric_r > lo) & (fric_r <= hi)
        else:
            m = fric_r > lo
        n_b = int(np.sum(m))
        if n_b == 0:
            por_fric.append({"etiqueta": etiq, "n": 0, "mean_R": float("nan"), "sum_R": 0.0, "wr": float("nan"), "pf_R": 0.0})
            continue
        rb = r[m]
        por_fric.append(
            {
                "etiqueta": etiq,
                "n": n_b,
                "mean_R": float(np.mean(rb)),
                "sum_R": float(np.sum(rb)),
                "wr": float(np.mean(rb > 0.0)),
                "pf_R": _pf(rb),
            }
        )

    return {"cortes_pts": internos, "por_stop": por_stop, "por_fric": por_fric}


def simular_sizing_operaciones(
    ses: Any,
    pnl_neto_pts: Any,
    risk_pts: Any,
    mult_usd_micro: float,
    politica: str,
    riesgo_objetivo_usd: float = 200.0,
    cap_mult: float | None = None,
    alpha: float = 1.0,
    med_risk_usd: float | None = None,
    min_risk_pts: float | None = None,
    max_fric_r: float | None = None,
    fric_pts: float | None = None,
    max_loss_dia_usd: float | None = None,
) -> dict[str, Any]:
    """Simula sizing discreto o fraccional trade a trade respetando pisos de stop y disyuntor diario."""
    ses_a = np.asarray(ses, dtype=np.int64)
    pnl_a = np.asarray(pnl_neto_pts, dtype=float)
    rsk_a = np.asarray(risk_pts, dtype=float)
    ok = np.isfinite(pnl_a) & np.isfinite(rsk_a) & (rsk_a > 0.0)
    ses_v = ses_a[ok]
    pts_v = pnl_a[ok]
    rsk_v = rsk_a[ok]
    n_tot = len(rsk_v)

    if n_tot == 0:
        return {
            "politica": politica,
            "n_total": 0,
            "n_tomadas": 0,
            "pct_omitidas": 0.0,
            "sum_usd": 0.0,
            "mean_usd": float("nan"),
            "pf_usd": 0.0,
            "mdd_usd": 0.0,
            "ret_mdd": 0.0,
            "peor_op_usd": 0.0,
            "peor_dia_usd": 0.0,
            "n_ses": 0,
            "sharpe_diario": 0.0,
            "calmar_aprox": 0.0,
            "qty_media": 0.0,
            "pnl_diario": {},
        }

    risk_usd_1m = rsk_v * float(mult_usd_micro)
    med_ref = float(med_risk_usd) if med_risk_usd is not None else float(np.median(risk_usd_1m))
    fric_ref = float(fric_pts) if fric_pts is not None else 0.0
    dll_lim = -abs(float(max_loss_dia_usd)) if max_loss_dia_usd is not None else None

    qty = np.zeros(n_tot, dtype=float)
    pnl_usd = np.zeros(n_tot, dtype=float)
    usd_por_ses: dict[int, float] = {}
    ses_orden: list[int] = []

    for i in range(n_tot):
        s_i = int(ses_v[i])
        if s_i not in usd_por_ses:
            usd_por_ses[s_i] = 0.0
            ses_orden.append(s_i)

        if dll_lim is not None and usd_por_ses[s_i] <= dll_lim:
            continue
        if min_risk_pts is not None and rsk_v[i] < float(min_risk_pts):
            continue
        if max_fric_r is not None and (fric_ref / rsk_v[i]) > float(max_fric_r):
            continue

        rk_u = risk_usd_1m[i]
        if cap_mult is not None and rk_u > float(cap_mult) * float(riesgo_objetivo_usd):
            continue

        if politica == "fijo_1m":
            q_i = 1.0
        elif politica == "exacto_1R_cont":
            q_i = float(riesgo_objetivo_usd) / rk_u
        elif politica == "inv_stop_floor_min1":
            q_i = float(max(1, int(np.floor(float(riesgo_objetivo_usd) / rk_u))))
        elif politica == "inv_stop_round_min1":
            q_i = float(max(1, int(np.round(float(riesgo_objetivo_usd) / rk_u))))
        elif politica == "inv_stop_cap_skip":
            lim = float(cap_mult) if cap_mult is not None else 1.5
            if rk_u > lim * float(riesgo_objetivo_usd):
                continue
            q_i = float(max(1, int(np.floor(float(riesgo_objetivo_usd) / rk_u))))
        elif politica == "sublineal_alpha":
            budget = float(riesgo_objetivo_usd) * (rk_u / max(med_ref, 1e-9)) ** (1.0 - float(alpha))
            q_i = float(max(1, int(np.round(budget / rk_u))))
        else:
            raise ValueError(f"Política de sizing desconocida: {politica}")

        op_u = float(pts_v[i] * float(mult_usd_micro) * q_i)
        qty[i] = q_i
        pnl_usd[i] = op_u
        usd_por_ses[s_i] += op_u

    tomadas = qty > 0.0
    n_tom = int(np.sum(tomadas))
    ops_tom = pnl_usd[tomadas]
    dias_arr = np.array([usd_por_ses[s_i] for s_i in ses_orden], dtype=float)
    sum_usd = float(np.sum(ops_tom))
    mdd_usd = _mdd_desde_serie(ops_tom)
    mdd_dia = _mdd_desde_serie(dias_arr)
    mdd_ref = max(mdd_usd, mdd_dia)
    ret_mdd = float(sum_usd / mdd_ref) if mdd_ref > 1e-9 else (99.0 if sum_usd > 0 else 0.0)

    std_d = float(np.std(dias_arr, ddof=1)) if len(dias_arr) > 1 else 0.0
    sharpe_d = float((np.mean(dias_arr) / std_d) * np.sqrt(252.0)) if std_d > 1e-9 else 0.0
    anios = max(len(dias_arr) / 252.0, 1.0 / 252.0)
    calmar = float((sum_usd / anios) / mdd_ref) if mdd_ref > 1e-9 else 0.0

    return {
        "politica": politica,
        "n_total": int(n_tot),
        "n_tomadas": n_tom,
        "pct_omitidas": float((n_tot - n_tom) / n_tot),
        "sum_usd": sum_usd,
        "mean_usd": float(np.mean(ops_tom)) if n_tom else 0.0,
        "pf_usd": _pf(ops_tom),
        "mdd_usd": float(mdd_ref),
        "ret_mdd": ret_mdd,
        "peor_op_usd": float(np.min(ops_tom)) if n_tom else 0.0,
        "peor_dia_usd": float(np.min(dias_arr)) if len(dias_arr) else 0.0,
        "n_ses": int(len(ses_orden)),
        "sharpe_diario": sharpe_d,
        "calmar_aprox": calmar,
        "qty_media": float(np.mean(qty[tomadas])) if n_tom else 0.0,
        "pnl_diario": {int(k): float(v) for k, v in usd_por_ses.items()},
    }


def evaluar_prop_firm_mc(
    pnl_diario_usd: Any,
    target_usd: float,
    max_dd_usd: float,
    max_dll_usd: float | None = None,
    trailing_eod: bool = True,
    dias_max: int = 60,
    costo_eval: float = 120.0,
    payout_split: float = 0.80,
    n_sim: int = 4000,
    block_len: int = 3,
    seed: int = 20261207,
) -> dict[str, Any]:
    """Evalúa supervivencia y EV en prop firm mediante Moving Block Bootstrap diario."""
    arr = np.asarray(pnl_diario_usd, dtype=float)
    arr = arr[np.isfinite(arr)]
    m = len(arr)
    if m < 3:
        return {
            "p_pass": 0.0,
            "p_bust": 1.0,
            "p_timeout": 0.0,
            "dias_med_pass": float("nan"),
            "mdd_p50": 0.0,
            "mdd_p95": 0.0,
            "ev_eval_usd": -float(costo_eval),
        }

    rng = np.random.default_rng(int(seed))
    bl = max(1, min(int(block_len), m))
    n_bloques = int(np.ceil(dias_max / bl))
    starts = rng.integers(0, m - bl + 1, size=(int(n_sim), n_bloques))
    offs = np.arange(bl, dtype=np.int64)
    idx = starts[:, :, None] + offs[None, None, :]
    rutas = arr[idx].reshape(int(n_sim), n_bloques * bl)[:, : int(dias_max)]

    dll_floor = -abs(float(max_dll_usd)) if max_dll_usd is not None else -float("inf")
    n_s = int(n_sim)
    eq = np.zeros(n_s, dtype=float)
    hwm = np.zeros(n_s, dtype=float)
    mdd = np.zeros(n_s, dtype=float)
    activo = np.ones(n_s, dtype=bool)
    passed = np.zeros(n_s, dtype=bool)
    busted = np.zeros(n_s, dtype=bool)
    dias_pass = np.full(n_s, np.nan, dtype=float)

    for d_idx in range(int(dias_max)):
        if not np.any(activo):
            break
        ret_d = rutas[:, d_idx]
        dll_hit = activo & (ret_d <= dll_floor)
        if np.any(dll_hit):
            busted[dll_hit] = True
            activo[dll_hit] = False

        if not np.any(activo):
            break
        eq_act = eq[activo] + ret_d[activo]
        eq[activo] = eq_act
        hwm_act = np.maximum(hwm[activo], eq_act) if trailing_eod else np.zeros_like(eq_act)
        if trailing_eod:
            hwm[activo] = hwm_act
        dd_act = hwm_act - eq_act
        mdd[activo] = np.maximum(mdd[activo], dd_act)

        idx_act = np.flatnonzero(activo)
        dd_hit = dd_act >= float(max_dd_usd)
        tgt_hit = (~dd_hit) & (eq_act >= float(target_usd))

        if np.any(dd_hit):
            busted[idx_act[dd_hit]] = True
            activo[idx_act[dd_hit]] = False
        if np.any(tgt_hit):
            win_idx = idx_act[tgt_hit]
            passed[win_idx] = True
            dias_pass[win_idx] = float(d_idx + 1)
            activo[win_idx] = False

    p_pass = float(np.mean(passed))
    p_bust = float(np.mean(busted))
    p_to = float(np.mean(~passed & ~busted))
    d_med = float(np.nanmedian(dias_pass)) if np.any(passed) else float("nan")
    ev_eval = float(p_pass * float(payout_split) * float(target_usd) - float(costo_eval))

    return {
        "p_pass": p_pass,
        "p_bust": p_bust,
        "p_timeout": p_to,
        "dias_med_pass": d_med,
        "mdd_p50": float(np.quantile(mdd, 0.50)),
        "mdd_p95": float(np.quantile(mdd, 0.95)),
        "ev_eval_usd": ev_eval,
    }


def _proyectar_simplex_caja(v: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Proyecta pesos en {w >= lo, w <= hi, sum(w) == 1} por bisección del multiplicador."""
    n = len(v)
    lo_a = np.full(n, float(lo), dtype=float)
    hi_a = np.full(n, float(hi), dtype=float)
    if np.sum(lo_a) >= 1.0 - 1e-12:
        return np.full(n, 1.0 / n, dtype=float)
    if np.sum(hi_a) <= 1.0 + 1e-12:
        return hi_a / np.sum(hi_a)
    l_min = float(np.min(v - hi_a)) - 1.0
    l_max = float(np.max(v - lo_a)) + 1.0
    for _ in range(80):
        mid = 0.5 * (l_min + l_max)
        s = float(np.sum(np.clip(v - mid, lo_a, hi_a)))
        if s > 1.0:
            l_min = mid
        else:
            l_max = mid
    return np.clip(v - 0.5 * (l_min + l_max), lo_a, hi_a)


def pesos_erc_numpy(
    cov: Any,
    max_w: float = 0.35,
    min_w: float = 0.0,
    iters: int = 400,
    shrink: float = 0.25,
) -> np.ndarray:
    """Calcula pesos Equal Risk Contribution (Risk Parity) sin scipy con shrinkage diagonal."""
    S_raw = np.asarray(cov, dtype=float)
    n = S_raw.shape[0]
    if n == 0:
        return np.array([], dtype=float)
    if n == 1:
        return np.array([1.0], dtype=float)

    S = (1.0 - float(shrink)) * S_raw + float(shrink) * np.diag(np.diag(S_raw))
    S = 0.5 * (S + S.T) + 1e-12 * np.eye(n)
    max_w_eff = max(float(max_w), 1.0 / n + 1e-6)
    min_w_eff = min(float(min_w), 1.0 / n)

    w = np.full(n, 1.0 / n, dtype=float)
    for _ in range(int(iters)):
        Sw = S @ w
        rc = np.maximum(w * Sw, 1e-16)
        tot = float(np.sum(rc))
        target = tot / n
        w_next = w * np.sqrt(target / rc)
        w_next = _proyectar_simplex_caja(w_next / np.sum(w_next), min_w_eff, max_w_eff)
        if np.max(np.abs(w_next - w)) < 1e-9:
            w = w_next
            break
        w = w_next
    return w / float(np.sum(w))
