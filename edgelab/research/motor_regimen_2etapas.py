"""Motor de Generación y Validación de Estrategias de Régimen en 2 Etapas.

Codifica el método empírico que produjo `U1-CRUZADO`:
  1. ETAPA 1 (`IS_REGIMEN`, ventana 8-12 meses): barrido sobre familias/grillas con
     control de fricción relativa, pisos de operaciones y días, `IC90_low > 0` por
     sesión, filtro de meseta local entre vecinos paramétricos y deduplicación por
     `(familia, instrumento)` para extraer un lote compacto `Top-K` (`K = 10-20`).
  2. ETAPA 2 (`REP_REGIMEN`, 4-6 meses inmediatos): evalúa únicamente las `Top-K`
     congeladas mediante p-valor unilateral por sesión + Benjamini-Hochberg / Simes
     (concentrando potencia sin matar regímenes reales con 1M de pruebas).
  3. EVALUACIÓN `VIVO_REGIMEN` (+1..+12m) y 3 CONTROLES OBLIGATORIOS:
     - Control 1: Nulo por volteo de signo por sesión (`B >= 100`), preservando
       correlación cruzada, frecuencia y estructura de vecindad;
     - Control 2: Selección estática (todo el histórico previo);
     - Control 3: Selección en 1 etapa (sin réplica de Etapa 2).

Gobernanza estricta: nunca incluye sesiones `>= 2026-10-01` (Holdout Terminal A4),
y en campañas nuevas sobre M1 exige partición A5 limpia (`DESC` o `REP`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

import numpy as np

from edgelab import holdout


def _betacf(a: float, b: float, x: float) -> float:
    """Fracción continua de Lentz modificada para función beta incompleta."""
    maxit, eps, fpmin = 200, 3.0e-14, 1.0e-30
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        del_v = d * c
        h *= del_v
        if abs(del_v - 1.0) < eps:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def _t_sf_scalar(t_val: float, df: int) -> float:
    """Cola derecha P(T >= t_val) de t de Student."""
    if not math.isfinite(t_val):
        return 1.0
    x = df / (df + t_val * t_val)
    p_tail = 0.5 * _betainc(0.5 * df, 0.5, x)
    return p_tail if t_val >= 0.0 else (1.0 - p_tail)


@lru_cache(maxsize=4096)
def _t_ppf_scalar(q: float, df: int) -> float:
    """Cuantil t de Student por bisección exacta sobre `_t_sf_scalar` (cacheado por df)."""
    target_sf = 1.0 - q
    lo, hi = 0.0, 40.0
    if target_sf > 0.5:
        lo, hi, target_sf = -40.0, 0.0, 1.0 - target_sf
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if _t_sf_scalar(mid, df) < q:
                hi = mid
            else:
                lo = mid
        return 0.5 * (lo + hi)
    while _t_sf_scalar(hi, df) > target_sf:
        hi *= 2.0
    for _ in range(64):
        mid = 0.5 * (lo + hi)
        if _t_sf_scalar(mid, df) > target_sf:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


@dataclass
class UniversoDiario:
    """Matriz diaria alineada de retornos netos en R y conteos de operaciones."""

    fechas: np.ndarray                      # (D,) int YYYYMMDD ordenado ascendente
    R: np.ndarray                           # (D, M) float64 suma de R neto del día (0 si no operó)
    C: np.ndarray                           # (D, M) float32 cantidad de operaciones del día
    nombres: list[str]
    familias: list[str]
    instrumentos: list[str]
    sensores: list[str] | None = None
    es_cruzado: np.ndarray | None = None    # (M,) bool True si Sensor != Ejecución
    vecinos: list[list[int]] = field(default_factory=list)
    friccion_rel: np.ndarray | None = None  # (M,) fricción / riesgo por operación en R

    def __post_init__(self) -> None:
        self.fechas = np.asarray(self.fechas, dtype=np.int64)
        self.R = np.asarray(self.R, dtype=np.float64)
        self.C = np.asarray(self.C, dtype=np.float32)
        d, m = self.R.shape
        if self.fechas.shape != (d,):
            raise ValueError(f"fechas shape {self.fechas.shape} != ({d},)")
        if np.any(np.diff(self.fechas) <= 0):
            raise ValueError("fechas debe ser estrictamente creciente")
        if self.C.shape != (d, m):
            raise ValueError(f"C shape {self.C.shape} != {(d, m)}")
        if len(self.nombres) != m or len(self.familias) != m or len(self.instrumentos) != m:
            raise ValueError("nombres, familias e instrumentos deben tener largo M")
        if self.sensores is None:
            self.sensores = list(self.instrumentos)
        if self.es_cruzado is None:
            self.es_cruzado = np.array(
                [s != i for s, i in zip(self.sensores, self.instrumentos)], dtype=bool
            )
        else:
            self.es_cruzado = np.asarray(self.es_cruzado, dtype=bool)
        if not self.vecinos:
            self.vecinos = [[] for _ in range(m)]
        if self.friccion_rel is None:
            self.friccion_rel = np.zeros(m, dtype=np.float64)
        else:
            self.friccion_rel = np.asarray(self.friccion_rel, dtype=np.float64)


def validar_universo_sin_holdout(
    u: UniversoDiario,
    exigir_a5: bool = False,
    familia: str = "MOTOR_REGIMEN_2ETAPAS",
) -> None:
    """Falla cerrado si el universo toca TERMINAL (>= 2026-10-01) o HOLDOUT A5 no autorizado."""
    if len(u.fechas) == 0:
        raise ValueError("UniversoDiario vacío")
    if int(u.fechas.max()) >= holdout.HOLDOUT_PRIMERA_SESION_INT:
        raise ValueError(
            f"{familia}: fecha {int(u.fechas.max())} >= {holdout.HOLDOUT_PRIMERA_SESION} (TERMINAL)"
        )
    if exigir_a5:
        holdout.exigir_sin_holdout_no_abierto(u.fechas.tolist(), familia)
        no_limpias = [int(f) for f in u.fechas if holdout.a5_bloque(int(f)) not in ("DESC", "REP")]
        if no_limpias:
            raise ValueError(
                f"{familia}: {len(no_limpias)} sesiones fuera de DESC/REP en partición A5 (p.ej. {no_limpias[:3]})"
            )


def estadisticas_ventana(
    R_w: np.ndarray,
    C_w: np.ndarray,
    alpha_ic: float = 0.10,
) -> dict[str, np.ndarray]:
    """Estadísticas vectorizadas por sesión activa (C_w > 0) para todas las columnas M."""
    act = C_w > 0
    n_days = act.sum(axis=0).astype(np.int64)
    n_ops = C_w.sum(axis=0, dtype=np.float64)
    r_act = np.where(act, R_w, 0.0)
    sum_r = r_act.sum(axis=0)
    pos_days = ((R_w > 0) & act).sum(axis=0).astype(np.float64)

    with np.errstate(invalid="ignore", divide="ignore"):
        mu = np.where(n_days > 0, sum_r / np.maximum(n_days, 1), np.nan)
        diff = np.where(act, r_act - mu[None, :], 0.0)
        var = np.where(n_days > 1, (diff * diff).sum(axis=0) / np.maximum(n_days - 1, 1), np.nan)
        sd = np.sqrt(var)
        se = sd / np.sqrt(np.maximum(n_days, 1))
        t_ses = np.where((n_days > 1) & (se > 1e-12), mu / se, np.nan)
        df = np.maximum(n_days - 1, 1)
        q_ic = 1.0 - alpha_ic / 2.0
        t_crit = np.array([_t_ppf_scalar(q_ic, int(d_i)) for d_i in df], dtype=np.float64)
        ic_low = mu - t_crit * se
        pos_rate = np.where(n_days > 0, pos_days / np.maximum(n_days, 1), 0.0)
        p_one = np.array(
            [_t_sf_scalar(float(tv), int(d_i)) if np.isfinite(tv) else 1.0 for tv, d_i in zip(t_ses, df)],
            dtype=np.float64,
        )

    return {
        "n_days": n_days,
        "n_ops": n_ops,
        "sum_r": sum_r,
        "mu": mu,
        "sd": sd,
        "se": se,
        "t_ses": t_ses,
        "ic90_low": ic_low,
        "pos_rate": pos_rate,
        "p_one": p_one,
    }


def bootstrap_ic90_sesion(
    r_col: np.ndarray,
    c_col: np.ndarray,
    B: int = 1000,
    seed: int = 0,
) -> tuple[float, float]:
    """Bootstrap por sesiones activas (solo para Top-K finales / reporte detallado)."""
    vals = r_col[c_col > 0]
    n = len(vals)
    if n < 2:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(B, n))
    medias = vals[idx].mean(axis=1)
    q05, q95 = np.quantile(medias, [0.05, 0.95])
    return (float(q05), float(q95))


def calcular_meseta(
    vecinos: list[list[int]],
    t_ses: np.ndarray,
    elegible_base: np.ndarray,
) -> np.ndarray:
    """Fracción de vecinos paramétricos inmediatos elegibles y con t_ses > 0."""
    m = len(t_ses)
    meseta = np.ones(m, dtype=np.float64)
    for j in range(m):
        nb = vecinos[j]
        if not nb:
            continue
        nb_arr = np.asarray(nb, dtype=np.int64)
        ok_nb = elegible_base[nb_arr]
        if not np.any(ok_nb):
            meseta[j] = 0.0
        else:
            pos = np.isfinite(t_ses[nb_arr]) & (t_ses[nb_arr] > 0.0) & ok_nb
            meseta[j] = float(pos.sum()) / float(len(nb_arr))
    return meseta


def seleccionar_etapa1(
    u: UniversoDiario,
    s0: int,
    s1: int,
    k_top: int = 15,
    min_ops_is: int = 20,
    min_dias_is: int = 15,
    max_friccion_rel: float = 0.08,
    min_meseta: float = 0.50,
    max_por_grupo: int = 2,
    exigir_ic90_pos: bool = True,
    max_corr_mismo_grupo: float | None = None,
) -> dict[str, Any]:
    """Etapa 1: selecciona Top-K deduplicado en IS por `t_ses` con meseta, IC90_low > 0 y tope de correlación intra-grupo."""
    st = estadisticas_ventana(u.R[s0:s1], u.C[s0:s1])
    base = (
        (st["n_ops"] >= min_ops_is)
        & (st["n_days"] >= min_dias_is)
        & (u.friccion_rel <= max_friccion_rel)
        & np.isfinite(st["t_ses"])
    )
    meseta = calcular_meseta(u.vecinos, st["t_ses"], base) if min_meseta > 0 else np.ones(u.R.shape[1])
    ok = base & (meseta >= min_meseta) & (st["mu"] > 0.0)
    if exigir_ic90_pos:
        ok &= st["ic90_low"] > 0.0

    cand_idx = np.flatnonzero(ok)
    if len(cand_idx) == 0:
        return {"indices": [], "stats": st, "meseta": meseta, "n_elegibles": 0}

    orden = cand_idx[np.argsort(-st["t_ses"][cand_idx], kind="stable")]
    elegidos: list[int] = []
    elegidos_por_grupo: dict[tuple[str, str], list[int]] = {}
    R_is = u.R[s0:s1]
    for j in orden:
        j_int = int(j)
        grp = (u.familias[j_int], u.instrumentos[j_int])
        prevs = elegidos_por_grupo.get(grp, [])
        if len(prevs) >= max_por_grupo:
            continue
        if max_corr_mismo_grupo is not None and prevs:
            col_j = R_is[:, j_int]
            sj = float(np.std(col_j))
            demasiado_igual = False
            if sj > 1e-12:
                for p_idx in prevs:
                    col_p = R_is[:, p_idx]
                    sp = float(np.std(col_p))
                    if sp > 1e-12:
                        c_val = float(np.corrcoef(col_j, col_p)[0, 1])
                        if np.isfinite(c_val) and c_val > float(max_corr_mismo_grupo):
                            demasiado_igual = True
                            break
            if demasiado_igual:
                continue
        elegidos.append(j_int)
        elegidos_por_grupo.setdefault(grp, []).append(j_int)
        if len(elegidos) >= k_top:
            break

    return {
        "indices": elegidos,
        "stats": st,
        "meseta": meseta,
        "n_elegibles": int(len(cand_idx)),
    }


def benjamini_hochberg(pvals: np.ndarray) -> tuple[np.ndarray, float]:
    """Devuelve q-valores BH ajustados y p global de Simes sobre un lote de K p-valores."""
    k = len(pvals)
    if k == 0:
        return (np.array([], dtype=np.float64), 1.0)
    p = np.clip(np.asarray(pvals, dtype=np.float64), 0.0, 1.0)
    orden = np.argsort(p, kind="mergesort")
    p_ord = p[orden]
    ranks = np.arange(1, k + 1, dtype=np.float64)
    raw = (k * p_ord) / ranks
    p_simes = float(np.min(raw))
    q_ord = np.minimum.accumulate(raw[::-1])[::-1]
    q_ord = np.clip(q_ord, 0.0, 1.0)
    q = np.empty_like(q_ord)
    q[orden] = q_ord
    return (q, min(p_simes, 1.0))


def replicar_etapa2(
    u: UniversoDiario,
    top_k: list[int],
    r0: int,
    r1: int,
    min_ops_rep: int = 10,
    min_dias_rep: int = 8,
    alpha_bh: float = 0.15,
) -> dict[str, Any]:
    """Etapa 2: evalúa únicamente los K candidatos congelados con BH/Simes en REP."""
    if not top_k:
        return {"sobrevivientes": [], "p_simes": 1.0, "q_bh": [], "p_rep": [], "stats": None}
    idx = np.asarray(top_k, dtype=np.int64)
    st = estadisticas_ventana(u.R[r0:r1, idx], u.C[r0:r1, idx])
    elig = (
        (st["n_ops"] >= min_ops_rep)
        & (st["n_days"] >= min_dias_rep)
        & np.isfinite(st["t_ses"])
        & (st["mu"] > 0.0)
    )
    p_eff = np.where(elig, st["p_one"], 1.0)
    q_bh, p_simes = benjamini_hochberg(p_eff)
    sobrevivientes = [int(top_k[i]) for i in range(len(top_k)) if elig[i] and q_bh[i] <= alpha_bh]
    return {
        "sobrevivientes": sobrevivientes,
        "p_simes": float(p_simes),
        "q_bh": q_bh.tolist(),
        "p_rep": p_eff.tolist(),
        "elig_rep": elig.tolist(),
        "stats": st,
    }


def _seleccionar_estatico(
    u: UniversoDiario,
    t_dec: int,
    n_objetivo: int,
    min_ops: int,
    min_dias: int,
    max_friccion_rel: float,
    max_por_grupo: int,
) -> list[int]:
    """Control 2: selección usando TODO el histórico previo `[0, t_dec)` sin límite reciente."""
    if n_objetivo <= 0:
        return []
    st = estadisticas_ventana(u.R[0:t_dec], u.C[0:t_dec])
    ok = (
        (st["n_ops"] >= min_ops)
        & (st["n_days"] >= min_dias)
        & (u.friccion_rel <= max_friccion_rel)
        & np.isfinite(st["t_ses"])
        & (st["mu"] > 0.0)
    )
    cand = np.flatnonzero(ok)
    if len(cand) == 0:
        return []
    orden = cand[np.argsort(-st["t_ses"][cand], kind="stable")]
    elegidos: list[int] = []
    conteo: dict[tuple[str, str], int] = {}
    for j in orden:
        ji = int(j)
        grp = (u.familias[ji], u.instrumentos[ji])
        if conteo.get(grp, 0) >= max_por_grupo:
            continue
        elegidos.append(ji)
        conteo[grp] = conteo.get(grp, 0) + 1
        if len(elegidos) >= n_objetivo:
            break
    return elegidos


def _resumen_serie_diaria(r_diario: np.ndarray) -> dict[str, float]:
    """Métricas de serie diaria de cartera (días calendario del tramo OOS)."""
    if len(r_diario) == 0:
        return {"dias": 0, "r_total": 0.0, "r_medio_dia": 0.0, "sharpe_anual": 0.0, "mdd_r": 0.0, "t_dia": 0.0}
    mu = float(np.mean(r_diario))
    sd = float(np.std(r_diario, ddof=1)) if len(r_diario) > 1 else 0.0
    sharpe = (np.sqrt(252.0) * mu / sd) if sd > 1e-12 else 0.0
    t_dia = (mu / (sd / np.sqrt(len(r_diario)))) if sd > 1e-12 else 0.0
    eq = np.cumsum(r_diario)
    peak = np.maximum.accumulate(np.concatenate([[0.0], eq]))[1:]
    mdd = float(np.min(eq - peak))
    return {
        "dias": int(len(r_diario)),
        "r_total": float(np.sum(r_diario)),
        "r_medio_dia": mu,
        "sharpe_anual": float(sharpe),
        "mdd_r": mdd,
        "t_dia": float(t_dia),
    }


def _calibrar_cortes_vivo(registros_trayectorias: list[dict[str, Any]]) -> dict[str, Any]:
    """Evalúa reglas de corte temprano (kill-switch por DD y e-proceso) sobre trayectorias de 6m."""
    if not registros_trayectorias:
        return {"n_trayectorias": 0, "reglas": {}}

    reglas = {
        "hold_63d_3m": {"lim": 63, "dd": None, "e_piso": None},
        "hold_126d_6m": {"lim": 126, "dd": None, "e_piso": None},
        "dd_stop_2R_6m": {"lim": 126, "dd": -2.0, "e_piso": None},
        "dd_stop_3R_6m": {"lim": 126, "dd": -3.0, "e_piso": None},
        "dd_stop_4R_6m": {"lim": 126, "dd": -4.0, "e_piso": None},
        "e_val_020_6m": {"lim": 126, "dd": None, "e_piso": 0.20},
        "e_val_035_6m": {"lim": 126, "dd": None, "e_piso": 0.35},
    }
    out: dict[str, Any] = {}
    for nombre, cfg in reglas.items():
        r_fines = []
        cortadas = 0
        dias_activos = []
        for reg in registros_trayectorias:
            r_seq = reg["r_seq"][: cfg["lim"]]
            c_seq = reg["c_seq"][: cfg["lim"]]
            lam = reg["lam"]
            eq = 0.0
            peak = 0.0
            e_val = 1.0
            cortada = False
            n_d = 0
            for t_i in range(len(r_seq)):
                n_d += 1
                if c_seq[t_i] > 0:
                    ret = float(r_seq[t_i])
                    eq += ret
                    if eq > peak:
                        peak = eq
                    e_val *= max(1.0 + lam * ret, 1e-6)
                    if cfg["dd"] is not None and (eq - peak) <= cfg["dd"]:
                        cortada = True
                        break
                    if cfg["e_piso"] is not None and e_val <= cfg["e_piso"]:
                        cortada = True
                        break
            r_fines.append(eq)
            dias_activos.append(n_d)
            if cortada:
                cortadas += 1
        arr = np.asarray(r_fines, dtype=np.float64)
        mu = float(arr.mean())
        sd = float(arr.std(ddof=1)) if len(arr) > 1 else 0.0
        out[nombre] = {
            "r_medio_estrategia": mu,
            "r_std": sd,
            "sharpe_por_estrategia": float(mu / sd) if sd > 1e-12 else 0.0,
            "pct_positivas": float((arr > 0).mean()) * 100.0,
            "pct_cortadas": 100.0 * cortadas / len(arr),
            "dias_medios": float(np.mean(dias_activos)),
        }
    return {"n_trayectorias": len(registros_trayectorias), "reglas": out}


def ejecutar_walk_forward(
    u: UniversoDiario,
    w_is: int = 189,
    w_rep: int = 84,
    paso: int = 21,
    meses_decay: int = 12,
    dias_mes: int = 21,
    k_top: int = 15,
    min_ops_is: int = 20,
    min_dias_is: int = 15,
    min_ops_rep: int = 10,
    min_dias_rep: int = 8,
    max_friccion_rel: float = 0.08,
    min_meseta: float = 0.50,
    max_por_grupo: int = 2,
    alpha_bh: float = 0.15,
    horizonte_eval_dias: int = 63,
    n_estatico_fijo: int = 5,
    exigir_a5: bool = False,
    max_corr_mismo_grupo: float | None = None,
) -> dict[str, Any]:
    """Corre walk-forward estricto del Motor 2 Etapas + Controles Estático, 1 Etapa, Sin Meseta y Azar."""
    validar_universo_sin_holdout(u, exigir_a5=exigir_a5)
    d_total = len(u.fechas)
    inicio = w_is + w_rep
    if d_total <= inicio + dias_mes:
        raise ValueError(f"Insuficientes fechas ({d_total}) para w_is={w_is} + w_rep={w_rep}")

    # Acumuladores por fold (ventanas no solapadas de tamaño `paso` para cartera continua real,
    # y curvas de decaimiento `+1..+12m` sobre horizontes fijos desde `t_dec`).
    cartera_uncond: dict[str, list[np.ndarray]] = {
        "motor_2etapas": [],
        "ctrl_1etapa": [],
        "ctrl_estatico_match": [],
        "ctrl_estatico_fijo": [],
        "ctrl_sin_meseta": [],
        "ctrl_azar": [],
    }
    cartera_cond_2et: list[np.ndarray] = []
    cartera_cond_est_match: list[np.ndarray] = []
    cartera_cond_1et_match: list[np.ndarray] = []

    decay_r: dict[str, list[list[float]]] = {
        "motor_2etapas": [[] for _ in range(meses_decay)],
        "ctrl_1etapa": [[] for _ in range(meses_decay)],
        "ctrl_estatico": [[] for _ in range(meses_decay)],
        "ctrl_sin_meseta": [[] for _ in range(meses_decay)],
        "ctrl_azar": [[] for _ in range(meses_decay)],
        "cruzados_2etapas": [[] for _ in range(meses_decay)],
        "propios_2etapas": [[] for _ in range(meses_decay)],
    }
    decay_pos_pct: list[list[float]] = [[] for _ in range(meses_decay)]

    folds_info: list[dict[str, Any]] = []
    ret_is_vals: list[float] = []
    ret_rep_vals: list[float] = []
    ret_vivo_vals: list[float] = []
    trayectorias_vivo: list[dict[str, Any]] = []

    for t_dec in range(inicio, d_total - dias_mes + 1, paso):
        s0, s1 = t_dec - w_rep - w_is, t_dec - w_rep
        r0, r1 = t_dec - w_rep, t_dec
        v_end = min(d_total, t_dec + paso)

        e1 = seleccionar_etapa1(
            u, s0, s1, k_top=k_top, min_ops_is=min_ops_is, min_dias_is=min_dias_is,
            max_friccion_rel=max_friccion_rel, min_meseta=min_meseta, max_por_grupo=max_por_grupo,
            max_corr_mismo_grupo=max_corr_mismo_grupo,
        )
        e2 = replicar_etapa2(
            u, e1["indices"], r0, r1, min_ops_rep=min_ops_rep, min_dias_rep=min_dias_rep, alpha_bh=alpha_bh
        )
        surv = e2["sobrevivientes"]

        # Ablación sin meseta
        e1_sm = seleccionar_etapa1(
            u, s0, s1, k_top=k_top, min_ops_is=min_ops_is, min_dias_is=min_dias_is,
            max_friccion_rel=max_friccion_rel, min_meseta=0.0, max_por_grupo=max_por_grupo,
        )
        e2_sm = replicar_etapa2(
            u, e1_sm["indices"], r0, r1, min_ops_rep=min_ops_rep, min_dias_rep=min_dias_rep, alpha_bh=alpha_bh
        )
        surv_sm = e2_sm["sobrevivientes"]

        # Control estático y 1 etapa (en ventana reciente + completo)
        est_fijo = _seleccionar_estatico(
            u, t_dec, n_estatico_fijo, min_ops_is, min_dias_is, max_friccion_rel, max_por_grupo
        )
        est_match = _seleccionar_estatico(
            u, t_dec, len(surv), min_ops_is, min_dias_is, max_friccion_rel, max_por_grupo
        )
        e1_direct = e1["indices"][:n_estatico_fijo]
        e1_match = e1["indices"][:len(surv)]

        # Control azar (media de elegibles al cierre de IS+REP)
        st_prev = estadisticas_ventana(u.R[s0:r1], u.C[s0:r1])
        eleg_azar = np.flatnonzero(
            (st_prev["n_ops"] >= min_ops_is) & (st_prev["n_days"] >= min_dias_is) & (u.friccion_rel <= max_friccion_rel)
        )

        # Cartera en tramo [t_dec, v_end) (sin solape si paso == dias_mes)
        zeros = np.zeros(v_end - t_dec, dtype=np.float64)
        r_2et = u.R[t_dec:v_end, surv].mean(axis=1) if surv else zeros
        r_1et = u.R[t_dec:v_end, e1_direct].mean(axis=1) if e1_direct else zeros
        r_est_m = u.R[t_dec:v_end, est_match].mean(axis=1) if est_match else zeros
        r_est_f = u.R[t_dec:v_end, est_fijo].mean(axis=1) if est_fijo else zeros
        r_sm = u.R[t_dec:v_end, surv_sm].mean(axis=1) if surv_sm else zeros
        r_az = u.R[t_dec:v_end, eleg_azar].mean(axis=1) if len(eleg_azar) > 0 else zeros

        cartera_uncond["motor_2etapas"].append(r_2et)
        cartera_uncond["ctrl_1etapa"].append(r_1et)
        cartera_uncond["ctrl_estatico_match"].append(r_est_m)
        cartera_uncond["ctrl_estatico_fijo"].append(r_est_f)
        cartera_uncond["ctrl_sin_meseta"].append(r_sm)
        cartera_uncond["ctrl_azar"].append(r_az)

        if surv:
            cartera_cond_2et.append(r_2et)
            cartera_cond_est_match.append(r_est_m)
            cartera_cond_1et_match.append(u.R[t_dec:v_end, e1_match].mean(axis=1) if e1_match else zeros)

        # Retención IS -> REP -> VIVO (horizonte_eval_dias)
        if surv and t_dec + horizonte_eval_dias <= d_total:
            st_is = e1["stats"]
            st_rep_all = estadisticas_ventana(u.R[r0:r1, surv], u.C[r0:r1, surv])
            st_vivo = estadisticas_ventana(u.R[t_dec:t_dec + horizonte_eval_dias, surv],
                                           u.C[t_dec:t_dec + horizonte_eval_dias, surv])
            for k_i, j in enumerate(surv):
                mu_i = float(st_is["mu"][j])
                mu_r = float(st_rep_all["mu"][k_i])
                mu_v = float(st_vivo["mu"][k_i]) if np.isfinite(st_vivo["mu"][k_i]) else 0.0
                ret_is_vals.append(mu_i)
                ret_rep_vals.append(mu_r)
                ret_vivo_vals.append(mu_v)

        # Trayectorias para calibración de kill-switch / e-proceso
        if surv and t_dec + 63 <= d_total:
            st_prev_s = estadisticas_ventana(u.R[s0:r1, surv], u.C[s0:r1, surv])
            for k_i, j in enumerate(surv):
                mu_p = float(st_prev_s["mu"][k_i]) if np.isfinite(st_prev_s["mu"][k_i]) else 0.1
                sd_p = float(st_prev_s["sd"][k_i]) if np.isfinite(st_prev_s["sd"][k_i]) and st_prev_s["sd"][k_i] > 1e-6 else 1.0
                lam = float(np.clip(0.5 * max(mu_p, 0.02) / (sd_p * sd_p), 0.02, 0.25))
                end_tr = min(d_total, t_dec + 126)
                trayectorias_vivo.append({
                    "r_seq": u.R[t_dec:end_tr, j],
                    "c_seq": u.C[t_dec:end_tr, j],
                    "lam": lam,
                })

        # Curva de decaimiento mes a mes (+1..+12m)
        for m_i in range(meses_decay):
            a0 = t_dec + m_i * dias_mes
            a1 = min(d_total, a0 + dias_mes)
            if a1 - a0 < dias_mes // 2:
                break
            if surv:
                r_m = u.R[a0:a1, surv]
                decay_r["motor_2etapas"][m_i].append(float(r_m.mean()))
                sum_strat = r_m.sum(axis=0)
                decay_pos_pct[m_i].append(float((sum_strat > 0).mean()) * 100.0)
                cruz = [j for j in surv if u.es_cruzado[j]]
                prop = [j for j in surv if not u.es_cruzado[j]]
                if cruz:
                    decay_r["cruzados_2etapas"][m_i].append(float(u.R[a0:a1, cruz].mean()))
                if prop:
                    decay_r["propios_2etapas"][m_i].append(float(u.R[a0:a1, prop].mean()))
            if e1_direct:
                decay_r["ctrl_1etapa"][m_i].append(float(u.R[a0:a1, e1_direct].mean()))
            if est_fijo:
                decay_r["ctrl_estatico"][m_i].append(float(u.R[a0:a1, est_fijo].mean()))
            if surv_sm:
                decay_r["ctrl_sin_meseta"][m_i].append(float(u.R[a0:a1, surv_sm].mean()))
            if len(eleg_azar) > 0:
                decay_r["ctrl_azar"][m_i].append(float(u.R[a0:a1, eleg_azar].mean()))

        folds_info.append({
            "fecha_dec": int(u.fechas[t_dec - 1]),
            "fecha_vivo_0": int(u.fechas[t_dec]),
            "n_elegibles_is": e1["n_elegibles"],
            "n_top_k": len(e1["indices"]),
            "n_surv_2et": len(surv),
            "n_surv_sin_meseta": len(surv_sm),
            "p_simes": e2["p_simes"],
            "nombres_surv": [u.nombres[j] for j in surv],
        })

    # Agregación de series continuas (concatenando segmentos de cartera)
    series_resumen = {
        k: _resumen_serie_diaria(np.concatenate(v) if v else np.array([], dtype=np.float64))
        for k, v in cartera_uncond.items()
    }
    condicional_resumen = {
        "folds_activos": len(cartera_cond_2et),
        "folds_totales": len(folds_info),
        "pct_folds_activos": 100.0 * len(cartera_cond_2et) / max(len(folds_info), 1),
        "motor_2etapas_cond": _resumen_serie_diaria(np.concatenate(cartera_cond_2et) if cartera_cond_2et else np.array([])),
        "estatico_match_cond": _resumen_serie_diaria(np.concatenate(cartera_cond_est_match) if cartera_cond_est_match else np.array([])),
        "ctrl_1etapa_match_cond": _resumen_serie_diaria(np.concatenate(cartera_cond_1et_match) if cartera_cond_1et_match else np.array([])),
    }

    # Curva mensual de decaimiento
    curva_decay = []
    for m_i in range(meses_decay):
        fila: dict[str, Any] = {"mes": m_i + 1, "n_folds_2et": len(decay_r["motor_2etapas"][m_i])}
        for clave in ("motor_2etapas", "ctrl_1etapa", "ctrl_estatico", "ctrl_sin_meseta", "ctrl_azar", "cruzados_2etapas", "propios_2etapas"):
            arr = decay_r[clave][m_i]
            fila[clave] = float(np.mean(arr)) * 21.0 if arr else None   # R acumulado por mes (~21d) por estrategia
        arr_p = decay_pos_pct[m_i]
        fila["pct_estrategias_pos_2et"] = float(np.mean(arr_p)) if arr_p else None
        curva_decay.append(fila)

    # Vida media (primer mes donde motor_2etapas cae debajo del 50% de la media de meses 1..3)
    m1_3 = [x["motor_2etapas"] for x in curva_decay[:3] if x["motor_2etapas"] is not None]
    pico_inicial = float(np.mean(m1_3)) if m1_3 else 0.0
    vida_media_meses: int | None = None
    if pico_inicial > 0:
        for x in curva_decay:
            v = x["motor_2etapas"]
            if v is not None and v < 0.5 * pico_inicial:
                vida_media_meses = int(x["mes"])
                break

    retencion = {
        "n_pares": len(ret_is_vals),
        "mu_is_diario": float(np.mean(ret_is_vals)) if ret_is_vals else 0.0,
        "mu_rep_diario": float(np.mean(ret_rep_vals)) if ret_rep_vals else 0.0,
        "mu_vivo_diario": float(np.mean(ret_vivo_vals)) if ret_vivo_vals else 0.0,
        "ratio_vivo_vs_is": float(np.mean(ret_vivo_vals) / np.mean(ret_is_vals)) if ret_is_vals and abs(np.mean(ret_is_vals)) > 1e-9 else 0.0,
        "ratio_vivo_vs_rep": float(np.mean(ret_vivo_vals) / np.mean(ret_rep_vals)) if ret_rep_vals and abs(np.mean(ret_rep_vals)) > 1e-9 else 0.0,
    }

    surv_counts = [f["n_surv_2et"] for f in folds_info]
    surv_sm_counts = [f["n_surv_sin_meseta"] for f in folds_info]

    return {
        "config": {
            "w_is": w_is, "w_rep": w_rep, "paso": paso, "k_top": k_top,
            "min_meseta": min_meseta, "alpha_bh": alpha_bh, "max_por_grupo": max_por_grupo,
        },
        "n_folds": len(folds_info),
        "media_surv_por_fold": float(np.mean(surv_counts)) if surv_counts else 0.0,
        "media_surv_sin_meseta": float(np.mean(surv_sm_counts)) if surv_sm_counts else 0.0,
        "cartera_uncond": series_resumen,
        "cartera_condicional": condicional_resumen,
        "curva_decay": curva_decay,
        "vida_media_meses": vida_media_meses,
        "pico_inicial_r_mes": pico_inicial,
        "retencion": retencion,
        "cortes_vivo": _calibrar_cortes_vivo(trayectorias_vivo),
        "folds": folds_info,
    }


def nulo_volteo_sesion(
    u: UniversoDiario,
    wf_real: dict[str, Any],
    B: int = 100,
    seed: int = 20261207,
    w_is: int = 189,
    w_rep: int = 84,
    paso: int = 21,
    k_top: int = 15,
    min_ops_is: int = 20,
    min_dias_is: int = 15,
    min_ops_rep: int = 10,
    min_dias_rep: int = 8,
    max_friccion_rel: float = 0.08,
    min_meseta: float = 0.50,
    max_por_grupo: int = 2,
    alpha_bh: float = 0.15,
    max_corr_mismo_grupo: float | None = None,
) -> dict[str, Any]:
    """Control 1 obligatorio: volteo de signo por SESIÓN (±1 común a todas las columnas) B veces.

    Mide exactamente:
      1) Tasa de sobreajuste bajo señal nula (`media_surv_nulo` vs `media_surv_real`),
      2) `p_regimen`: fracción de réplicas nulas cuyo Sharpe / R medio VIVO >= observado.
    """
    rng = np.random.default_rng(seed)
    d_total = len(u.fechas)
    inicio = w_is + w_rep
    real_sharpe = wf_real["cartera_uncond"]["motor_2etapas"]["sharpe_anual"]
    real_r_dia = wf_real["cartera_uncond"]["motor_2etapas"]["r_medio_dia"]
    real_surv = wf_real["media_surv_por_fold"]

    sharpes_null = np.zeros(B, dtype=np.float64)
    r_dias_null = np.zeros(B, dtype=np.float64)
    surv_mean_null = np.zeros(B, dtype=np.float64)
    cond_r_null = []

    for b in range(B):
        signos = rng.choice([-1.0, 1.0], size=d_total)[:, None]
        R_null = u.R * signos
        u_null = UniversoDiario(
            fechas=u.fechas,
            R=R_null,
            C=u.C,
            nombres=u.nombres,
            familias=u.familias,
            instrumentos=u.instrumentos,
            sensores=u.sensores,
            es_cruzado=u.es_cruzado,
            vecinos=u.vecinos,
            friccion_rel=u.friccion_rel,
        )
        segs = []
        segs_cond = []
        surv_b = []
        for t_dec in range(inicio, d_total - paso + 1, paso):
            s0, s1 = t_dec - w_rep - w_is, t_dec - w_rep
            r0, r1 = t_dec - w_rep, t_dec
            v_end = min(d_total, t_dec + paso)
            e1 = seleccionar_etapa1(
                u_null, s0, s1, k_top=k_top, min_ops_is=min_ops_is, min_dias_is=min_dias_is,
                max_friccion_rel=max_friccion_rel, min_meseta=min_meseta, max_por_grupo=max_por_grupo,
                max_corr_mismo_grupo=max_corr_mismo_grupo,
            )
            e2 = replicar_etapa2(
                u_null, e1["indices"], r0, r1, min_ops_rep=min_ops_rep, min_dias_rep=min_dias_rep, alpha_bh=alpha_bh
            )
            surv = e2["sobrevivientes"]
            surv_b.append(len(surv))
            r_seg = R_null[t_dec:v_end, surv].mean(axis=1) if surv else np.zeros(v_end - t_dec)
            segs.append(r_seg)
            if surv:
                segs_cond.append(r_seg)
        res_b = _resumen_serie_diaria(np.concatenate(segs) if segs else np.array([]))
        sharpes_null[b] = res_b["sharpe_anual"]
        r_dias_null[b] = res_b["r_medio_dia"]
        surv_mean_null[b] = float(np.mean(surv_b)) if surv_b else 0.0
        if segs_cond:
            cond_r_null.append(float(np.mean(np.concatenate(segs_cond))))

    null_surv_avg = float(np.mean(surv_mean_null))
    fdr_emp = min(1.0, null_surv_avg / max(real_surv, 1e-9)) if real_surv > 0 else 1.0
    return {
        "B": int(B),
        "real_sharpe_uncond": float(real_sharpe),
        "real_r_medio_dia": float(real_r_dia),
        "real_surv_por_fold": float(real_surv),
        "null_sharpe_mediana": float(np.median(sharpes_null)),
        "null_sharpe_q95": float(np.quantile(sharpes_null, 0.95)),
        "null_r_medio_mediana": float(np.median(r_dias_null)),
        "null_r_medio_q95": float(np.quantile(r_dias_null, 0.95)),
        "null_surv_por_fold_media": null_surv_avg,
        "null_surv_por_fold_q95": float(np.quantile(surv_mean_null, 0.95)),
        "fdr_empirico_sobreajuste": float(fdr_emp),
        "p_regimen_sharpe": float(np.mean(sharpes_null >= real_sharpe)),
        "p_regimen_r_medio": float(np.mean(r_dias_null >= real_r_dia)),
        "null_cond_r_medio_media": float(np.mean(cond_r_null)) if cond_r_null else 0.0,
    }


def generar_candidatos_hoy(
    u: UniversoDiario,
    w_is: int = 189,
    w_rep: int = 84,
    k_top: int = 20,
    min_ops_is: int = 20,
    min_dias_is: int = 15,
    min_ops_rep: int = 10,
    min_dias_rep: int = 8,
    max_friccion_rel: float = 0.08,
    min_meseta: float = 0.50,
    max_por_grupo: int = 2,
    alpha_bh: float = 0.15,
    exigir_a5: bool = False,
    max_corr_mismo_grupo: float | None = None,
) -> dict[str, Any]:
    """Ejecuta Etapa 1 + Etapa 2 sobre el tramo más reciente limpio hasta `u.fechas[-1]`."""
    validar_universo_sin_holdout(u, exigir_a5=exigir_a5)
    d_total = len(u.fechas)
    if d_total < w_is + w_rep:
        raise ValueError(f"Insuficientes días ({d_total}) para w_is+w_rep={w_is + w_rep}")
    s0, s1 = d_total - w_rep - w_is, d_total - w_rep
    r0, r1 = d_total - w_rep, d_total

    e1 = seleccionar_etapa1(
        u, s0, s1, k_top=k_top, min_ops_is=min_ops_is, min_dias_is=min_dias_is,
        max_friccion_rel=max_friccion_rel, min_meseta=min_meseta, max_por_grupo=max_por_grupo,
        max_corr_mismo_grupo=max_corr_mismo_grupo,
    )
    e2 = replicar_etapa2(
        u, e1["indices"], r0, r1, min_ops_rep=min_ops_rep, min_dias_rep=min_dias_rep, alpha_bh=alpha_bh
    )
    st_is = e1["stats"]
    st_rep = e2["stats"]
    candidatos = []
    top_pos = {j: pos for pos, j in enumerate(e1["indices"])}
    for j in e2["sobrevivientes"]:
        pos = top_pos[j]
        ic_b_lo, ic_b_hi = bootstrap_ic90_sesion(u.R[r0:r1, j], u.C[r0:r1, j], B=1000, seed=j + 17)
        candidatos.append({
            "indice": int(j),
            "nombre": u.nombres[j],
            "familia": u.familias[j],
            "instrumento": u.instrumentos[j],
            "sensor": u.sensores[j],
            "es_cruzado": bool(u.es_cruzado[j]),
            "friccion_rel": float(u.friccion_rel[j]),
            "is_n_ops": int(st_is["n_ops"][j]),
            "is_n_dias": int(st_is["n_days"][j]),
            "is_mu_r": float(st_is["mu"][j]),
            "is_t_ses": float(st_is["t_ses"][j]),
            "is_ic90_low": float(st_is["ic90_low"][j]),
            "meseta": float(e1["meseta"][j]),
            "rep_n_ops": int(st_rep["n_ops"][pos]),
            "rep_n_dias": int(st_rep["n_days"][pos]),
            "rep_mu_r": float(st_rep["mu"][pos]),
            "rep_t_ses": float(st_rep["t_ses"][pos]),
            "rep_p_one": float(e2["p_rep"][pos]),
            "rep_q_bh": float(e2["q_bh"][pos]),
            "rep_ic90_boot": [ic_b_lo, ic_b_hi],
        })
    candidatos.sort(key=lambda x: (x["rep_q_bh"], -x["rep_t_ses"]))
    return {
        "ventana_is": [int(u.fechas[s0]), int(u.fechas[s1 - 1])],
        "ventana_rep": [int(u.fechas[r0]), int(u.fechas[r1 - 1])],
        "n_elegibles_is": e1["n_elegibles"],
        "n_top_k": len(e1["indices"]),
        "p_simes_lote": float(e2["p_simes"]),
        "n_sobrevivientes": len(candidatos),
        "candidatos": candidatos,
    }
