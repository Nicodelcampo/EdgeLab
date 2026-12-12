"""Banco de primas plantadas (handoff 2026-12-11, punto 2, segunda mitad; acción 2 del plan de generadores).

Pregunta: si una prima mensual de Sharpe anual 0,3 / 0,5 / 0,8 existe de verdad, ¿la detecta EdgeLab con 10 años de meses DESC?
Y si se busca entre varias primas candidatas, ¿cuántas falsas pasan?

  base     rendimientos mensuales REALES de ETF líquidos (apertura→cierre del MISMO mes, así ningún otro mes entra en el cálculo),
           sólo meses DESC de A5 (`edgelab.holdout.a5_meses`). El signo de cada mes se sortea ±1, el mismo para todos los activos:
           la media desaparece, la volatilidad, sus rachas y la correlación entre activos quedan. Es RUIDO, nunca resultado.
  plantado a un subconjunto de activos («verdaderos») se le suma Sharpe·σ/√12 por mes, con signo sorteado por activo (la prima puede
           ser larga o corta; el test es de dos colas salvo en «prespecificada», que conoce el signo como lo conocería una hipótesis).
  ventana  10 años de calendario elegidos al azar dentro de 2006-2025 (≈ 70 meses DESC); también la serie DESC entera.

Protocolos:
  prespecificada   una prima con signo declarado de antemano: t unilateral ≤ 0,05.
  canasta          k primas prespecificadas, combinadas a volatilidad igual: t unilateral ≤ 0,05 sobre la cartera.
  busqueda         se miran las N primas, se declaran las que pasan BH q 0,10 en dos colas (lo que haría un escáner de primas).
  busqueda_rep     igual que búsqueda en pseudo-DESC (7/9 de los meses) y confirmación con el mismo signo en pseudo-REP, p ≤ 0,05.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from edgelab.research.motor_regimen_2etapas import _t_ppf_scalar, _t_sf_scalar   # t de Student sin scipy (no está en el entorno)

from edgelab.holdout import a5_meses


def meses_desc(df: pd.DataFrame) -> pd.DataFrame:
    """df: índice mensual (Timestamp del mes), columnas = activos, valores = rendimiento apertura→cierre del mes.
    Devuelve SOLO las filas de meses DESC, anteriores a la frontera TERMINAL. Las demás filas se descartan antes de cualquier uso."""
    idx = pd.DatetimeIndex(df.index)
    ok = np.array([(d.year < 2026 or (d.year == 2026 and d.month < 10)) and a5_meses(d.year)[d.month] == "DESC" for d in idx])
    return df.loc[ok]


def _t_col(X):
    n = np.isfinite(X).sum(0)
    m = np.nanmean(X, 0)
    s = np.nanstd(X, 0, ddof=1)
    return m / (s / np.sqrt(np.maximum(n, 2))), n


def _t_sf(t, df):
    """P(T >= t) de Student, elemento a elemento."""
    t, df = np.broadcast_arrays(np.asarray(t, float), np.asarray(df, int))
    return np.array([_t_sf_scalar(float(a), int(b)) for a, b in zip(t.ravel(), df.ravel())]).reshape(t.shape)


def _t_crit(alpha, df):
    """Valor crítico de una cola: P(T >= t_crit) = alpha."""
    return _t_ppf_scalar(1.0 - alpha, int(df))


def _p_dos_colas(t, n):
    return 2 * _t_sf(np.abs(t), np.maximum(n - 1, 1))


def _bh(p, q):
    p = np.asarray(p, float)
    o = np.argsort(p)
    m = len(p)
    ok = p[o] <= q * np.arange(1, m + 1) / m
    out = np.zeros(m, bool)
    if ok.any():
        out[o[: np.max(np.nonzero(ok)[0]) + 1]] = True
    return out


def correr_primas(R: pd.DataFrame, sharpes=(0.0, 0.3, 0.5, 0.8), reps=2000, anios=10, n_verdaderas=2, seed=20261211,
                  q=0.10, alpha=0.05) -> pd.DataFrame:
    """R: meses DESC × activos (salida de `meses_desc`). Devuelve una fila por réplica, Sharpe y protocolo."""
    X0 = R.to_numpy(float)
    fechas = pd.DatetimeIndex(R.index)
    anio = fechas.year.to_numpy()
    sd = np.nanstd(X0, 0, ddof=1)
    N = X0.shape[1]
    filas = []
    for sh in sharpes:
        rng = np.random.default_rng([seed, int(round(sh * 1000))])
        for r in range(reps):
            if anios is None:
                w = np.ones(len(X0), bool)
            else:
                a0 = rng.integers(anio.min(), anio.max() - anios + 2)
                w = (anio >= a0) & (anio < a0 + anios)
            X = X0[w] * rng.choice([-1.0, 1.0], size=(w.sum(), 1))
            disp = np.nonzero(np.isfinite(X).sum(0) >= 24)[0]
            verdaderas = rng.choice(disp, size=min(n_verdaderas, len(disp)), replace=False)
            signo = rng.choice([-1.0, 1.0], size=len(verdaderas))
            if sh > 0:
                X[:, verdaderas] += signo * sh * sd[verdaderas] / np.sqrt(12)
            es_v = np.zeros(N, bool)
            es_v[verdaderas] = True
            # prespecificada: la primera verdadera, signo conocido (bajo Sharpe 0 mide el falso positivo de una hipótesis)
            j = verdaderas[0]
            t, n = _t_col(signo[0] * X[:, [j]])
            filas.append(dict(sharpe=sh, rep=r, protocolo="prespecificada", meses=int(n[0]), descubiertas=int(t[0] > _t_crit(alpha, n[0] - 1)),
                              verdaderas=int(t[0] > _t_crit(alpha, n[0] - 1) and sh > 0), detecto=bool(t[0] > _t_crit(alpha, n[0] - 1) and sh > 0)))
            # canasta: las verdaderas a volatilidad igual, con su signo
            Z = signo * X[:, verdaderas] / sd[verdaderas]
            c = np.nanmean(Z, 1)
            t, n = _t_col(c[:, None])
            pasa = bool(t[0] > _t_crit(alpha, n[0] - 1))
            filas.append(dict(sharpe=sh, rep=r, protocolo=f"canasta_{len(verdaderas)}", meses=int(n[0]), descubiertas=int(pasa),
                              verdaderas=int(pasa and sh > 0), detecto=pasa and sh > 0))
            # búsqueda: todas las primas disponibles, BH dos colas
            Xd = X[:, disp]
            t, n = _t_col(Xd)
            dec = _bh(_p_dos_colas(t, n), q)
            v = int((dec & es_v[disp]).sum()) if sh > 0 else 0
            filas.append(dict(sharpe=sh, rep=r, protocolo="busqueda", meses=int(np.median(n)), descubiertas=int(dec.sum()),
                              verdaderas=v, detecto=bool(v > 0)))
            # búsqueda + réplica: meses al azar 7:2
            m_rep = rng.random(len(X)) < 2 / 9
            t1, n1 = _t_col(Xd[~m_rep])
            dec1 = _bh(_p_dos_colas(t1, n1), q)
            t2, n2 = _t_col(Xd[m_rep] * np.sign(t1))
            p2 = _t_sf(t2, np.maximum(n2 - 1, 1))
            dec2 = dec1 & (p2 <= alpha)
            v = int((dec2 & es_v[disp]).sum()) if sh > 0 else 0
            filas.append(dict(sharpe=sh, rep=r, protocolo="busqueda_rep", meses=int(np.median(n1 + n2)), descubiertas=int(dec2.sum()),
                              verdaderas=v, detecto=bool(v > 0)))
    D = pd.DataFrame(filas)
    D["falsas"] = D.descubiertas - D.verdaderas
    return D


def resumir_primas(D: pd.DataFrame) -> pd.DataFrame:
    g = D.groupby(["protocolo", "sharpe"])
    out = g.agg(reps=("rep", "size"), meses=("meses", "median"), potencia=("detecto", "mean"),
                p_algun_falso=("falsas", lambda s: float((s > 0).mean())), desc_medias=("descubiertas", "mean"),
                falsas_medias=("falsas", "mean")).reset_index()
    tot = g.agg(d=("descubiertas", "sum"), f=("falsas", "sum")).reset_index()
    out["fdr"] = np.where(tot.d > 0, tot.f / tot.d.where(tot.d > 0, 1), np.nan)
    return out


def fdr_con_prior(potencia: float, alpha: float, pi: float) -> float:
    """FDR esperado de un test que se aplica a hipótesis con tasa base `pi` de ser verdaderas."""
    num = alpha * (1 - pi)
    den = num + potencia * pi
    return float(num / den) if den > 0 else float("nan")
