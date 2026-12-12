"""RUPTURA3H-REGIMEN (2026-12-12): la ruptura de 3 h de USDJPY leída como ventaja de régimen.

Pre-registro: docs/research/ruptura3h_regimen_20261212/PREREGISTRO.md. Las operaciones salen de `tools/rupturas_historia_motor.py`
(regla congelada, sin cambios). Este módulo sólo agrega lo que lee el régimen, todo causal (cada día y cada mes se decide con datos
anteriores):
- `por_anio`: estabilidad por año calendario (R por operación, R por mes, peso de cada año y media sin ese año).
- `filtro_propio`: regla de corte por desempeño propio: se opera el mes m sólo si la suma del R neto de los K meses DESC anteriores > 0.
- `p_filtro`: placebo del filtro: máscaras al azar con la misma cantidad de meses prendidos.
- `estado_diario`: estados de mercado del día (eficiencia de tendencia y volatilidad a 60 días DESC), como percentil expansivo.
- `p_estado`: diferencia de R diario entre días de estado alto y bajo contra corrimientos circulares de la serie de estados.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

VENTANA = 60
MIN_HIST = 250


def t_p(x):
    """t de una cola (media > 0) con aproximación normal si no hay scipy."""
    x = np.asarray(x, float); n = len(x)
    if n < 3: return float("nan"), 1.0
    sd = x.std(ddof=1)
    if not sd > 0: return 0.0, 1.0
    t = x.mean() / (sd / math.sqrt(n))
    try:
        from scipy.stats import t as T
        return float(t), float(T.sf(t, n - 1))
    except ImportError:
        return float(t), float(0.5 * math.erfc(t / math.sqrt(2)))


def serie_mes(mes_op, R, meses):
    pos = {m: i for i, m in enumerate(meses)}
    S = np.zeros(len(meses))
    np.add.at(S, np.array([pos[m] for m in mes_op], np.int64), np.asarray(R, float))
    return S


def por_anio(dias, R, meses_desc):
    """R por operación y por mes DESC de cada año, peso del año en el total y media mensual sin ese año."""
    dias = np.asarray(dias, np.int64); R = np.asarray(R, float)
    meses_desc = np.asarray(sorted(meses_desc), np.int64)
    S = serie_mes(dias // 100, R, list(meses_desc)); anio_m = meses_desc // 100
    tot = R.sum(); out = {}
    for a in sorted(set(int(x) for x in anio_m)):
        m = (dias // 10000) == a; mm = anio_m == a
        out[str(a)] = dict(ops=int(m.sum()), meses=int(mm.sum()), R_op=round(float(R[m].mean()), 4) if m.any() else None,
                           R_mes=round(float(S[mm].mean()), 2), peso=round(float(R[m].sum() / tot), 3) if tot else None,
                           media_mes_sin=round(float(S[~mm].mean()), 2) if (~mm).any() else None)
    return out


def filtro_propio(S, K):
    """Máscara del mes m: suma de S en los K meses anteriores > 0. Los primeros K meses quedan apagados."""
    S = np.asarray(S, float); on = np.zeros(len(S), bool)
    for m in range(K, len(S)):
        on[m] = S[m - K:m].sum() > 0
    return on


def p_filtro(S, on, rng, n=2000, K=0):
    """p de la media mensual filtrada contra máscaras al azar con los mismos meses prendidos (entre los meses elegibles ≥ K)."""
    S = np.asarray(S, float); el = np.arange(K, len(S)); k = int(on[el].sum())
    obs = float(np.where(on, S, 0.0)[el].mean())
    if k == 0: return obs, 1.0
    pl = np.empty(n)
    for i in range(n):
        idx = rng.choice(el, k, replace=False); pl[i] = S[idx].sum() / len(el)
    return obs, float((1 + (pl >= obs).sum()) / (1 + n))


def _pct_expansivo(x, min_hist=MIN_HIST):
    """Percentil de x[t] dentro de x[:t] (sólo el pasado); NaN hasta tener min_hist valores."""
    x = np.asarray(x, float); out = np.full(len(x), np.nan); hist = []
    for t in range(len(x)):
        if len(hist) >= min_hist and np.isfinite(x[t]):
            out[t] = np.searchsorted(np.sort(hist), x[t]) / len(hist)
        if np.isfinite(x[t]): hist.append(x[t])
    return out


def estado_diario(cierres: pd.Series, ventana=VENTANA, min_hist=MIN_HIST):
    """Para cada día DESC (índice ordenado), con cierres de los días DESC ANTERIORES: EF = |c[t-1]-c[t-1-v]| / Σ|Δc| y VOL = desvío de los
    retornos logarítmicos de esos v días; los dos como percentil expansivo. Devuelve DataFrame con ef, vol, ef_pct, vol_pct."""
    c = cierres.sort_index().to_numpy(float); n = len(c)
    ef = np.full(n, np.nan); vol = np.full(n, np.nan)
    lr = np.diff(np.log(c)); ad = np.abs(np.diff(c))
    for t in range(ventana + 1, n):
        a, b = t - 1 - ventana, t - 1                      # usa c[a..b], todos anteriores al día t
        den = ad[a:b].sum()
        ef[t] = abs(c[b] - c[a]) / den if den > 0 else np.nan
        vol[t] = lr[a:b].std(ddof=1)
    return pd.DataFrame(dict(ef=ef, vol=vol, ef_pct=_pct_expansivo(ef, min_hist), vol_pct=_pct_expansivo(vol, min_hist)),
                        index=cierres.sort_index().index)


def p_estado(r_dia, alto, rng, n=2000, minimo=20):
    """Diferencia media(R diario | alto) − media(R diario | bajo), contra corrimientos circulares de la serie de estados (conserva su
    persistencia). r_dia y alto alineados por día; alto es bool (NaN fuera)."""
    r = np.asarray(r_dia, float); a = np.asarray(alto, float); ok = np.isfinite(a) & np.isfinite(r)
    r, a = r[ok], a[ok].astype(bool); m = len(r)
    if a.sum() < minimo or (~a).sum() < minimo: return float("nan"), 1.0
    obs = float(r[a].mean() - r[~a].mean()); pl = np.empty(n)
    for i in range(n):
        b = np.roll(a, int(rng.integers(minimo, m - minimo))); pl[i] = r[b].mean() - r[~b].mean()
    return obs, float((1 + (pl >= obs).sum()) / (1 + n))
