"""Utilidades de cartera: combinación ex-ante por 1/SD, colas y episodios."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgelab.sdk.stats import mdd_acumulado, neff_correlacion, sharpe_ic90_bloques


def combinar_ex_ante_1sd(
    series_eval: dict[str, pd.Series],
    sds_desc_rep: dict[str, float],
) -> pd.DataFrame:
    """Normaliza cada serie estrictamente por su SD ex-ante medida en DESC+REP."""
    comun = sorted(set.intersection(*(set(s.index) for s in series_eval.values())))
    data = {}
    for k, s in series_eval.items():
        sd = float(sds_desc_rep[k])
        if sd <= 0:
            raise ValueError(f"SD ex-ante inválida para {k}: {sd}")
        data[k] = s.reindex(comun).fillna(0.0) / sd
    return pd.DataFrame(data, index=comun)


def correlacion_cola_izquierda(
    s_cand: pd.Series,
    s_ref: pd.Series,
    cuantil: float = 0.20,
) -> float:
    """Correlación condicionada a los peores meses de la serie de referencia."""
    idx = sorted(set(s_cand.index) & set(s_ref.index))
    if len(idx) < 8:
        return 0.0
    a = s_cand.reindex(idx).fillna(0.0)
    b = s_ref.reindex(idx).fillna(0.0)
    mask = b <= float(np.quantile(b, cuantil))
    if int(mask.sum()) < 4 or float(a[mask].std(ddof=1)) == 0.0 or float(b[mask].std(ddof=1)) == 0.0:
        return 0.0
    return float(a[mask].corr(b[mask]))


def estres_episodios_mensual(s: pd.Series) -> dict[str, Any]:
    """Evalúa dependencia de top-3 / bot-3 meses y años críticos 2020/2025/2026."""
    s = s.dropna().sort_index()
    vals = s.to_numpy(float)
    sh_base, ic90 = sharpe_ic90_bloques(vals)
    idx_top3 = np.argsort(vals)[-3:] if len(vals) > 6 else np.array([], dtype=int)
    idx_bot3 = np.argsort(vals)[:3] if len(vals) > 6 else np.array([], dtype=int)
    m_top = np.ones(len(vals), dtype=bool)
    m_bot = np.ones(len(vals), dtype=bool)
    m_top[idx_top3] = False
    m_bot[idx_bot3] = False
    sh_ex_top3, _ = sharpe_ic90_bloques(vals[m_top])
    sh_ex_bot3, _ = sharpe_ic90_bloques(vals[m_bot])
    return {
        "n_meses": int(len(vals)),
        "sharpe": round(sh_base, 3),
        "ic90": [round(ic90[0], 3), round(ic90[1], 3)],
        "mdd": round(mdd_acumulado(vals), 3),
        "sh_ex_top3": round(sh_ex_top3, 3),
        "sh_ex_bot3": round(sh_ex_bot3, 3),
        "neff_dummy": round(neff_correlacion(np.array([[1.0]])), 2),
    }
