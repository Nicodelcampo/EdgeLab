"""Prior del zoológico y metamodelo de replicabilidad (handoff 2026-12-11, punto 12; pasos 2 y 3 del documento de reuso de datos).

Ambos se entrenan SOLO con el banco de señales plantadas (`banco_plantado.candidatas`), donde la verdad se conoce y todo sale de meses
DESC de A5. No se usan los pares descubrimiento→réplica del embudo: su ventana de réplica (2026-04 → 09) incluye meses HOLDOUT de A5
(abril y septiembre de 2026), así que como etiqueta serían una métrica de holdout.

  metamodelo   regresión logística (L2, sin dependencias nuevas) que estima P(la candidata es real) con rasgos medidos sólo en
               pseudo-DESC. Validación agrupada: se deja afuera una FAMILIA entera por vez (AUC fuera de familia), y se compara con
               ordenar sólo por t (lo que hace hoy la cadena).
  prior        P(real | la cadena la confirmó) en función de la tasa base π de hipótesis reales en el zoológico y de la potencia que
               mide el banco: FDR = α(1−π) / (α(1−π) + β π).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.discovery.banco_plantado import RASGOS


def _estandarizar(X, mu=None, sd=None):
    mu = X.mean(0) if mu is None else mu
    sd = X.std(0) if sd is None else sd
    sd = np.where(sd > 0, sd, 1.0)
    return (X - mu) / sd, mu, sd


def ajustar_logistica(X: np.ndarray, y: np.ndarray, l2: float = 1.0, iters: int = 50, w=None):
    """IRLS con penalización L2 (no penaliza la ordenada). Devuelve (coef con ordenada primero, mu, sd)."""
    Xs, mu, sd = _estandarizar(np.asarray(X, float))
    A = np.column_stack([np.ones(len(Xs)), Xs])
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    b = np.zeros(A.shape[1])
    pen = np.full(A.shape[1], l2); pen[0] = 0.0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30)))
        W = w * p * (1 - p) + 1e-9
        g = A.T @ (w * (y - p)) - pen * b
        H = (A * W[:, None]).T @ A + np.diag(pen)
        paso = np.linalg.solve(H, g)
        b = b + paso
        if np.max(np.abs(paso)) < 1e-8:
            break
    return b, mu, sd


def predecir(modelo, X):
    b, mu, sd = modelo
    Xs, _, _ = _estandarizar(np.asarray(X, float), mu, sd)
    return 1 / (1 + np.exp(-np.clip(b[0] + Xs @ b[1:], -30, 30)))


def auc(y, s) -> float:
    y = np.asarray(y, int); s = np.asarray(s, float)
    n1 = y.sum(); n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = pd.Series(s).rank(method="average").to_numpy()   # rangos promedio en empates (como scipy.stats.rankdata)
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def validar_por_familia(C: pd.DataFrame, rasgos=RASGOS, objetivo="verdadera", l2=1.0) -> pd.DataFrame:
    """Deja afuera una familia por vez. Por familia: AUC del modelo, AUC de ordenar por t_desc, AUC de ordenar por la réplica
    (sólo como referencia: la réplica no se conoce al congelar), calibración (P media predicha vs tasa real)."""
    filas = []
    for fam in sorted(C.familia.unique()):
        tr, te = C[C.familia != fam], C[C.familia == fam]
        m = ajustar_logistica(tr[list(rasgos)].to_numpy(), tr[objetivo].to_numpy(), l2)
        p = predecir(m, te[list(rasgos)].to_numpy())
        filas.append(dict(familia=fam, candidatas=len(te), tasa_real=float(te[objetivo].mean()), p_media=float(p.mean()),
                          auc_modelo=auc(te[objetivo], p), auc_t=auc(te[objetivo], te.t_desc),
                          auc_replica=auc(te[objetivo], te.replico) if "replico" in te else np.nan,
                          brier=float(((p - te[objetivo]) ** 2).mean())))
    return pd.DataFrame(filas)


def coeficientes(C: pd.DataFrame, rasgos=RASGOS, objetivo="verdadera", l2=1.0) -> pd.Series:
    b, _, _ = ajustar_logistica(C[list(rasgos)].to_numpy(), C[objetivo].to_numpy(), l2)
    return pd.Series(b, index=["ordenada", *rasgos])


def fdr_confirmadas(potencia: float, alfa: float, pi) -> np.ndarray:
    """FDR de lo confirmado cuando una fracción `pi` de las hipótesis probadas es real (potencia β, falso positivo α por hipótesis)."""
    pi = np.asarray(pi, float)
    num = alfa * (1 - pi)
    return num / (num + potencia * pi)
