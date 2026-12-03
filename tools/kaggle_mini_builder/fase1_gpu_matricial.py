"""Fase 1 (GPU matricial con fallback NumPy): barrido masivo REAL + N nulos + ortogonalidad.

Para salidas de horizonte fijo / EOD (sin dependencia de trayectoria compleja), todo el backtest
se reduce a multiplicar la matriz de señales `S` [T, M] por el vector de retornos netos `R` [T].
En Kaggle T4x2 / P100 evalúa decenas de miles de combinaciones en < 1 segundo.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

try:
    import torch  # type: ignore
except Exception:  # pragma: no cover
    torch = None


def _t_stat_cols_np(pnl: np.ndarray) -> np.ndarray:
    """Calcula t-stat por columna sobre matriz [T, M]."""
    T = pnl.shape[0]
    if T < 3:
        return np.zeros(pnl.shape[1], dtype=np.float32)
    mean = pnl.mean(axis=0)
    std = pnl.std(axis=0, ddof=1)
    denom = std / math.sqrt(T)
    return np.divide(mean, denom, out=np.zeros_like(mean, dtype=np.float32), where=denom > 1e-12).astype(np.float32)


def _corr_contra_vector_np(pnl: np.ndarray, ref: np.ndarray) -> np.ndarray:
    """Correlación de Pearson de cada columna de `pnl` [T, M] contra `ref` [T]."""
    ref_c = ref - ref.mean()
    ref_n = float(np.linalg.norm(ref_c))
    if ref_n <= 1e-12:
        return np.zeros(pnl.shape[1], dtype=np.float32)
    x_c = pnl - pnl.mean(axis=0, keepdims=True)
    x_n = np.linalg.norm(x_c, axis=0)
    num = x_c.T @ ref_c
    return np.divide(num, x_n * ref_n, out=np.zeros(pnl.shape[1], dtype=np.float32), where=x_n > 1e-12).astype(np.float32)


def evaluar_matriz_gpu_o_numpy(
    senales_TM: np.ndarray,
    retornos_T: np.ndarray,
    canasta_T: np.ndarray | None = None,
    nulos_retornos_NT: np.ndarray | None = None,
    barras_por_mes: float = 440.0,
    usar_gpu: bool = True,
    friccion: float = 0.0,
) -> dict[str, Any]:
    """Evalúa `M` combinaciones en paralelo sobre `REAL` (+ `N` nulos y `canasta_T` opcionales).

    Parámetros:
      - senales_TM: matriz [T, M] con valores en {-1, 0, +1} (float32 / int8)
      - retornos_T: vector [T] de retornos netos (ya descontada fricción canónica)
      - canasta_T: vector [T] opcional de retornos de la canasta actual EdgeLab (para ortogonalidad)
      - nulos_retornos_NT: matriz [N, T] opcional con N series nulas de barras
    """
    S = np.nan_to_num(np.asarray(senales_TM, dtype=np.float32), nan=0.0, posinf=0.0, neginf=0.0)
    R = np.nan_to_num(np.asarray(retornos_T, dtype=np.float32).reshape(-1), nan=0.0, posinf=0.0, neginf=0.0)
    if S.ndim != 2 or S.shape[0] != R.shape[0]:
        raise ValueError(f"Dimensiones incompatibles: senales={S.shape}, retornos={R.shape}")
    canasta_clean = (
        np.nan_to_num(np.asarray(canasta_T, dtype=np.float32).reshape(-1), nan=0.0, posinf=0.0, neginf=0.0)
        if canasta_T is not None
        else None
    )
    nulos_clean = (
        np.nan_to_num(np.asarray(nulos_retornos_NT, dtype=np.float32), nan=0.0, posinf=0.0, neginf=0.0)
        if nulos_retornos_NT is not None and len(nulos_retornos_NT) > 0
        else None
    )

    T, M = S.shape
    meses = max(T / float(barras_por_mes), 1e-6)
    ops_mes = (np.abs(S) > 0).sum(axis=0).astype(np.float32) / meses

    gpu_activa = bool(usar_gpu and torch is not None and torch.cuda.is_available())
    fr_f = float(friccion)
    if gpu_activa:
        dev = torch.device("cuda")
        S_t = torch.as_tensor(S, device=dev, dtype=torch.float32)
        abs_S_t = torch.abs(S_t)
        R_t = torch.as_tensor(R, device=dev, dtype=torch.float32).unsqueeze(1)
        pnl_t = S_t * R_t - abs_S_t * fr_f
        mean_t = pnl_t.mean(dim=0)
        std_t = pnl_t.std(dim=0, unbiased=True)
        t_real = torch.where(std_t > 1e-12, mean_t / (std_t / math.sqrt(T)), torch.zeros_like(mean_t)).cpu().numpy()

        if canasta_clean is not None:
            ref_t = torch.as_tensor(canasta_clean, device=dev)
            ref_c = ref_t - ref_t.mean()
            ref_n = torch.linalg.norm(ref_c)
            x_c = pnl_t - mean_t.unsqueeze(0)
            x_n = torch.linalg.norm(x_c, dim=0)
            rho = torch.where((x_n > 1e-12) & (ref_n > 1e-12), (x_c.T @ ref_c) / (x_n * ref_n), torch.zeros_like(x_n))
            rho_canasta = rho.cpu().numpy()
        else:
            rho_canasta = np.zeros(M, dtype=np.float32)

        if nulos_clean is not None:
            t_nulos = []
            for r_nulo in nulos_clean:
                rn_t = torch.as_tensor(r_nulo, device=dev, dtype=torch.float32).unsqueeze(1)
                pn_t = S_t * rn_t - abs_S_t * fr_f
                mn_t = pn_t.mean(dim=0)
                sn_t = pn_t.std(dim=0, unbiased=True)
                tn = torch.where(sn_t > 1e-12, mn_t / (sn_t / math.sqrt(T)), torch.zeros_like(mn_t)).cpu().numpy()
                t_nulos.append(tn)
            t_max_nulo = np.max(np.vstack(t_nulos), axis=0).astype(np.float32)
        else:
            t_max_nulo = np.zeros(M, dtype=np.float32)
    else:
        abs_S = np.abs(S)
        pnl = S * R[:, None] - abs_S * fr_f
        t_real = _t_stat_cols_np(pnl)
        rho_canasta = _corr_contra_vector_np(pnl, canasta_clean) if canasta_clean is not None else np.zeros(M, dtype=np.float32)
        if nulos_clean is not None:
            t_nulos = [_t_stat_cols_np(S * rn[:, None] - abs_S * fr_f) for rn in nulos_clean]
            t_max_nulo = np.max(np.vstack(t_nulos), axis=0).astype(np.float32)
        else:
            t_max_nulo = np.zeros(M, dtype=np.float32)

    denom_lift = np.maximum(t_max_nulo, 0.25)
    lift_vs_max_nulo = np.where(t_real > 0, t_real / denom_lift, 0.0).astype(np.float32)

    return {
        "backend": "cuda" if gpu_activa else "numpy",
        "t_real": t_real,
        "ops_mes": ops_mes,
        "rho_canasta": rho_canasta,
        "t_max_nulo": t_max_nulo,
        "lift_vs_max_nulo": lift_vs_max_nulo,
    }
