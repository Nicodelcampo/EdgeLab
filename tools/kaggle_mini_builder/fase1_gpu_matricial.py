"""Fase 1 (GPU matricial con fallback NumPy): barrido masivo REAL + N nulos + ortogonalidad.

Corrección metodológica (2026-12-03):
  - Cuando se pasan `fechas_T` (días de calendario), el P&L se agrega por DÍA antes de calcular
    `t_real`, `t_max_nulo` y `rho_canasta`, eliminando la inflación de `t` por barras solapadas.
  - `ops_mes` cuenta episodios de entrada no consecutivos (flancos de subida `S[t]!=0 & S[t-1]==0`).
  - Reporta `delta_t = t_real - t_max_nulo`, `pctl_nulo` y `lift_vs_max_nulo` con piso honesto `0.50`.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

try:
    import torch  # type: ignore
except Exception:  # pragma: no cover
    torch = None

try:
    from numba import njit, prange  # type: ignore
    _NUMBA_F1 = True
except Exception:  # pragma: no cover
    _NUMBA_F1 = False

    def njit(*_a, **_kw):
        return lambda fn: fn

    prange = range


@njit(parallel=True)
def _agrupar_por_dia_nb(mat_TM: np.ndarray, inv_dias: np.ndarray, n_dias: int) -> np.ndarray:
    T, M = mat_TM.shape
    out = np.zeros((n_dias, M), dtype=np.float32)
    for m in prange(M):
        for t in range(T):
            out[inv_dias[t], m] += mat_TM[t, m]
    return out


@njit(parallel=True)
def _fase1_diaria_nb(
    S_eval: np.ndarray,
    abs_S: np.ndarray,
    r_vec: np.ndarray,
    escala_vec: np.ndarray,
    fric: float,
    inv_dias: np.ndarray,
    n_dias: int,
    usar_escala: bool,
) -> np.ndarray:
    """Funde retorno, fricción, normalización y suma por día sin matrices [T, M] temporales."""
    T, M = S_eval.shape
    out = np.zeros((n_dias, M), dtype=np.float32)
    for m in prange(M):
        for t in range(T):
            s = S_eval[t, m]
            a = abs_S[t, m]
            if s == 0.0 and a == 0.0:
                continue
            val = s * r_vec[t] - a * fric
            if usar_escala:
                val = val / escala_vec[t]
            out[inv_dias[t], m] += val
    return out


def _t_stat_cols_np(pnl: np.ndarray) -> np.ndarray:
    """Calcula t-stat por columna sobre matriz [N_obs, M]."""
    N = pnl.shape[0]
    if N < 3:
        return np.zeros(pnl.shape[1], dtype=np.float32)
    mean = pnl.mean(axis=0)
    std = pnl.std(axis=0, ddof=1)
    denom = std / math.sqrt(N)
    return np.divide(mean, denom, out=np.zeros_like(mean, dtype=np.float32), where=denom > 1e-12).astype(np.float32)


def _corr_contra_vector_np(pnl: np.ndarray, ref: np.ndarray) -> np.ndarray:
    """Correlación de Pearson de cada columna de `pnl` [N_obs, M] contra `ref` [N_obs]."""
    ref_c = ref - ref.mean()
    ref_n = float(np.linalg.norm(ref_c))
    if ref_n <= 1e-12:
        return np.zeros(pnl.shape[1], dtype=np.float32)
    x_c = pnl - pnl.mean(axis=0, keepdims=True)
    x_n = np.linalg.norm(x_c, axis=0)
    num = x_c.T @ ref_c
    return np.divide(num, x_n * ref_n, out=np.zeros(pnl.shape[1], dtype=np.float32), where=x_n > 1e-12).astype(np.float32)


def _agrupar_por_dia_np(mat_TM: np.ndarray, inv_dias: np.ndarray, n_dias: int) -> np.ndarray:
    """Suma filas por día calendario (`[T, M] -> [D, M]`) para evitar solapamiento intradía."""
    if _NUMBA_F1 and mat_TM.shape[0] > 0 and mat_TM.shape[1] > 0:
        return _agrupar_por_dia_nb(np.ascontiguousarray(mat_TM, dtype=np.float32), np.ascontiguousarray(inv_dias, dtype=np.int64), int(n_dias))
    out = np.zeros((n_dias, mat_TM.shape[1]), dtype=np.float32)
    np.add.at(out, inv_dias, mat_TM)
    return out


def _contar_episodios(S: np.ndarray) -> np.ndarray:
    """Cuenta inicios de señal (flanco de subida o cambio de signo) en vez de barras consecutivas."""
    activo = S != 0
    if S.shape[0] == 0:
        return np.zeros(S.shape[1], dtype=np.float32)
    inicios = np.empty_like(activo)
    inicios[0] = activo[0]
    inicios[1:] = activo[1:] & (S[1:] != S[:-1])
    return inicios.sum(axis=0).astype(np.float32)


def evaluar_matriz_gpu_o_numpy(
    senales_TM: np.ndarray,
    retornos_T: np.ndarray,
    canasta_T: np.ndarray | None = None,
    nulos_retornos_NT: np.ndarray | None = None,
    barras_por_mes: float = 440.0,
    usar_gpu: bool = True,
    friccion: float = 0.0,
    fechas_T: np.ndarray | None = None,
    escala_T: np.ndarray | None = None,
) -> dict[str, Any]:
    """Evalúa `M` combinaciones sobre `REAL` (+ `N` nulos y `canasta_T`), agregando por día si se pasa `fechas_T`."""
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
    escala_clean = None
    if escala_T is not None and len(escala_T) == T:
        arr_e = np.nan_to_num(np.asarray(escala_T, dtype=np.float32).reshape(-1), nan=1.0, posinf=1.0, neginf=1.0)
        escala_clean = np.maximum(arr_e, np.float32(1e-6))

    inv_dias = None
    n_dias = 0
    if fechas_T is not None and len(fechas_T) == T:
        _, inv_dias = np.unique(np.asarray(fechas_T), return_inverse=True)
        n_dias = int(inv_dias.max()) + 1 if T > 0 else 0
        meses = max(n_dias / 21.0, 1e-6)
    else:
        meses = max(T / float(barras_por_mes), 1e-6)

    ops_mes = _contar_episodios(S) / meses
    fr_f = float(friccion)

    # Para evitar solapamiento, solo pagamos/tomamos el primer disparo por episodio (flanco de entrada)
    # cuando se evalúa en modo diario; si no se pasan fechas, mantiene compatibilidad matricial directa.
    if inv_dias is not None:
        S_eval = np.zeros_like(S)
        S_eval[0] = S[0]
        S_eval[1:] = np.where(S[1:] != S[:-1], S[1:], 0.0)
    else:
        S_eval = S

    gpu_activa = bool(usar_gpu and torch is not None and torch.cuda.is_available() and inv_dias is None and escala_clean is None)
    if gpu_activa:
        dev = torch.device("cuda")
        S_t = torch.as_tensor(S_eval, device=dev, dtype=torch.float32)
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
            t_nulos_list = []
            for r_nulo in nulos_clean:
                rn_t = torch.as_tensor(r_nulo, device=dev, dtype=torch.float32).unsqueeze(1)
                pn_t = S_t * rn_t - abs_S_t * fr_f
                mn_t = pn_t.mean(dim=0)
                sn_t = pn_t.std(dim=0, unbiased=True)
                tn = torch.where(sn_t > 1e-12, mn_t / (sn_t / math.sqrt(T)), torch.zeros_like(mn_t)).cpu().numpy()
                t_nulos_list.append(tn)
            mat_nulos = np.vstack(t_nulos_list)
            t_max_nulo = np.max(mat_nulos, axis=0).astype(np.float32)
            t_mean_nulo = np.mean(mat_nulos, axis=0).astype(np.float32)
            pctl_nulo = (mat_nulos < t_real[None, :]).mean(axis=0).astype(np.float32)
        else:
            t_max_nulo = np.zeros(M, dtype=np.float32)
            t_mean_nulo = np.zeros(M, dtype=np.float32)
            pctl_nulo = np.zeros(M, dtype=np.float32)
    else:
        abs_S = np.abs(S_eval)
        usar_nb_rapido = bool(_NUMBA_F1 and inv_dias is not None and T > 0 and M > 0)
        if usar_nb_rapido:
            S_c = np.ascontiguousarray(S_eval, dtype=np.float32)
            a_c = np.ascontiguousarray(abs_S, dtype=np.float32)
            inv_c = np.ascontiguousarray(inv_dias, dtype=np.int64)
            esc_c = np.ascontiguousarray(escala_clean, dtype=np.float32) if escala_clean is not None else np.ones(1, dtype=np.float32)
            usar_esc = escala_clean is not None
            pnl = _fase1_diaria_nb(S_c, a_c, np.ascontiguousarray(R, dtype=np.float32), esc_c, fr_f, inv_c, n_dias, usar_esc)
        else:
            pnl_bar = S_eval * R[:, None] - abs_S * fr_f
            if escala_clean is not None:
                pnl_bar = pnl_bar / escala_clean[:, None]
            pnl = _agrupar_por_dia_np(pnl_bar, inv_dias, n_dias) if inv_dias is not None else pnl_bar
        t_real = _t_stat_cols_np(pnl)
        if canasta_clean is not None:
            ref = _agrupar_por_dia_np(canasta_clean[:, None], inv_dias, n_dias)[:, 0] if (inv_dias is not None and len(canasta_clean) == T) else canasta_clean
            rho_canasta = _corr_contra_vector_np(pnl, ref) if len(ref) == pnl.shape[0] else np.zeros(M, dtype=np.float32)
        else:
            rho_canasta = np.zeros(M, dtype=np.float32)
        if nulos_clean is not None:
            t_nulos_list = []
            for rn in nulos_clean:
                if usar_nb_rapido:
                    pn = _fase1_diaria_nb(S_c, a_c, np.ascontiguousarray(rn, dtype=np.float32), esc_c, fr_f, inv_c, n_dias, usar_esc)
                else:
                    pn_bar = S_eval * rn[:, None] - abs_S * fr_f
                    if escala_clean is not None:
                        pn_bar = pn_bar / escala_clean[:, None]
                    pn = _agrupar_por_dia_np(pn_bar, inv_dias, n_dias) if inv_dias is not None else pn_bar
                t_nulos_list.append(_t_stat_cols_np(pn))
            mat_nulos = np.vstack(t_nulos_list)
            t_max_nulo = np.max(mat_nulos, axis=0).astype(np.float32)
            t_mean_nulo = np.mean(mat_nulos, axis=0).astype(np.float32)
            pctl_nulo = (mat_nulos < t_real[None, :]).mean(axis=0).astype(np.float32)
        else:
            t_max_nulo = np.zeros(M, dtype=np.float32)
            t_mean_nulo = np.zeros(M, dtype=np.float32)
            pctl_nulo = np.zeros(M, dtype=np.float32)

    denom_lift = np.maximum(t_max_nulo, 0.50)
    lift_vs_max_nulo = np.where(t_real > 0, t_real / denom_lift, 0.0).astype(np.float32)
    delta_t = (t_real - t_max_nulo).astype(np.float32)
    z_exc = np.maximum(t_real - t_mean_nulo, np.float32(0.0))
    inv_sqrt2 = 1.0 / math.sqrt(2.0)
    p_valor = np.array([0.5 * math.erfc(float(z) * inv_sqrt2) for z in z_exc], dtype=np.float32)

    return {
        "backend": "cuda" if gpu_activa else "numpy",
        "t_real": t_real,
        "ops_mes": ops_mes,
        "rho_canasta": rho_canasta,
        "t_max_nulo": t_max_nulo,
        "t_mean_nulo": t_mean_nulo,
        "lift_vs_max_nulo": lift_vs_max_nulo,
        "delta_t": delta_t,
        "pctl_nulo": pctl_nulo,
        "p_valor": p_valor,
    }
