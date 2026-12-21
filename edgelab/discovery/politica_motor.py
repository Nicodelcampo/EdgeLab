"""Política doble del motor para nominar una estrategia de un menú de celdas (series mensuales netas).

Calibrada en el banco sintético V5 a escala real (`docs/research/OPUS_V5_ORACULO_Y_ADAPTATIVO.md`, pasos 8–10):
- individual: la celda de mayor t (error estándar con corrección AR(1));
- contraída: medias contraídas hacia la media común, pesos ∝ max(media contraída, 0) / varianza;
- doble: la de mayor margen sobre su corte; cortes calibrados en placebos del mismo menú (percentil 95);
- vigencia: además, t > umbral en los últimos meses del tramo.
Sólo decide sobre el tramo que recibe: quien llama le pasa DESC, nunca REP ni HOLDOUT."""
from __future__ import annotations

from typing import Iterable

import numpy as np


def t_ar1(s: np.ndarray) -> np.ndarray:
    """t de la media por columna (o de un vector) con el error estándar inflado por √((1+ρ)/(1−ρ)); ρ con corrección de Kendall."""
    s = np.asarray(s, float)
    T = s.shape[0]
    c = s - s.mean(0)
    r = (c[1:] * c[:-1]).sum(0) / np.maximum((c * c).sum(0), 1e-12)
    r = np.clip(r + (1 + 3 * r) / T, -0.9, 0.95)
    se = s.std(0, ddof=1) / np.sqrt(T) * np.sqrt((1 + r) / (1 - r))
    return np.divide(s.mean(0), se, out=np.zeros_like(np.asarray(se, float)), where=np.asarray(se) > 1e-12)


def pesos_contraidos(X: np.ndarray) -> np.ndarray:
    """Pesos de la contraída sobre una matriz [meses, celdas]; ceros si ninguna media contraída es positiva."""
    X = np.asarray(X, float)
    m, v = X.mean(0), X.var(0, ddof=1)
    inc = v / len(X)
    centro = m.mean()
    disp = max(float(m.var(ddof=1) - inc.mean()), 0.0) if X.shape[1] > 1 else 0.0
    aj = centro + disp / (disp + inc + 1e-15) * (m - centro)
    b = np.clip(aj, 0, None) / (v + inc + 1e-15)
    return b / b.sum() if b.sum() > 0 else np.zeros_like(b)


def estadisticos(X: np.ndarray) -> dict:
    """t de la mejor celda y t de la contraída, con lo que hace falta para reconstruir cada estrategia."""
    X = np.asarray(X, float)
    t = t_ar1(X)
    k = int(np.argmax(t))
    w = pesos_contraidos(X)
    t_con = float(t_ar1(X @ w)) if w.sum() > 0 else float("-inf")
    return dict(t_ind=float(t[k]), celda_ind=k, t_con=t_con, pesos_con=w, t_celdas=t)


def rotar_senal_conjunta(senal: np.ndarray, rng: np.random.Generator, paso: int = 1) -> np.ndarray:
    """Placebo de la señal: la misma rotación circular en el tiempo (eje 0) para todos los mercados.

    Conserva las rachas de la señal y su dependencia entre mercados, que barajar por mercado destruye.
    Auditoría de Astra (PLACEBO_SERIES_MEDIDO, 2026-12-19): con mercados persistentes y correlacionados,
    barajar por mercado dio 6,6 % de nominaciones nulas contra 2,9 % con rotación conjunta (objetivo 5 %).
    `paso` fija el desplazamiento mínimo (p. ej. 20 ruedas para no rotar dentro del mismo mes)."""
    senal = np.asarray(senal)
    T = senal.shape[0]
    k = int(rng.integers(1, max(T // paso, 2))) * paso
    return np.roll(senal, k % T, axis=0)


def calibrar(placebos: Iterable[np.ndarray], cuantil: float = 0.95) -> dict:
    """Cortes de cada política y del margen doble, del mismo menú bajo placebos.

    Fabricar los placebos con `rotar_senal_conjunta`, no barajando la señal por mercado."""
    E = [estadisticos(P) for P in placebos]
    ti = np.array([e["t_ind"] for e in E])
    tc = np.array([e["t_con"] for e in E])
    c_ind = float(np.quantile(ti, cuantil))
    c_con = float(np.quantile(tc[np.isfinite(tc)], cuantil)) if np.isfinite(tc).any() else float("inf")
    margen = np.maximum(ti - c_ind, tc - c_con)
    return dict(c_ind=c_ind, c_con=c_con, c_margen=float(np.quantile(margen, cuantil)), n_placebos=len(E))


def decidir(X: np.ndarray, cortes: dict, vigencia_meses: int = 40, vigencia_t: float = 1.0) -> dict:
    """Política doble con vigencia. Devuelve la estrategia elegida (pesos sobre las celdas) y si se nomina."""
    X = np.asarray(X, float)
    e = estadisticos(X)
    m_ind, m_con = e["t_ind"] - cortes["c_ind"], e["t_con"] - cortes["c_con"]
    usa_con = m_con >= m_ind
    w = e["pesos_con"] if usa_con else np.eye(X.shape[1])[e["celda_ind"]]
    serie = X @ w
    t_vig = float(t_ar1(serie[-vigencia_meses:])) if len(serie) >= vigencia_meses else float("nan")
    margen = float(max(m_ind, m_con))
    nomina = bool(margen > cortes["c_margen"] and np.isfinite(t_vig) and t_vig > vigencia_t)
    return dict(politica="contraida" if usa_con else "individual", pesos=w.tolist(), margen=margen, t_elegida=float(t_ar1(serie)),
                t_vigencia=t_vig, nomina=nomina, t_ind=e["t_ind"], celda_ind=e["celda_ind"], t_con=e["t_con"],
                t_celdas=e["t_celdas"].tolist())
