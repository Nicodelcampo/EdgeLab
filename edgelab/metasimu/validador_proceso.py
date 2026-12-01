"""Validador histórico de procesos: puente entre el Meta-Simulador, el Generador Viable y la Fábrica SQX.

Premisa central (EdgeLab): antes de lanzar o confiar en la salida presente de cualquier generador de estrategias, se simula su proceso
exacto de selección en orígenes pasados (100% causal, sólo en bloques permitidos DESC o DESC+REP, jamás HOLDOUT ni TERMINAL).
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.metasimu import CACHE_DIR, ROOT
from edgelab.metasimu import nulo_timing as NT
from edgelab.metasimu.datos_v2 import ASSET_CLASS_V2, ETF_FRIC_RT_BPS_V2, ESTIMADOS_K33, ETFS_D1_V2, load_or_build_bars_v2
from edgelab.metasimu.fechas_publicacion import habilitada
from edgelab.metasimu.generador_v2 import _rules_h1_v2
from edgelab.metasimu.motor_v2 import backtest_single_v2

BLOQUES_VALIDOS = {"DESC", "REP"}
SIMBOLO_A_FUTURO_OPS = {
    "NQ": "NQ", "ES": "ES", "YM": "YM", "RTY": "RTY", "GC": "GC",
    "CL": "CL", "EURUSD": "6E", "GBPUSD": "6B", "USDJPY": "6J",
    "ZB": "ZB", "ZN": "ZN", "NG": "NG", "SI": "SI", "HG": "HG",
}
ESTIMADOS_OPS = {"CL", "6J", "ZB", "ZN", "NG", "SI", "HG", "M2K"}


def _norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _resumen_mensual(m: pd.Series) -> dict:
    m = m.dropna()
    n = int(len(m))
    if n < 3:
        return dict(meses=n, sh=0.0, t=0.0, p_1c=0.5, ic95=[0.0, 0.0], mde_p80=float("inf"), ret_anual=0.0)
    sd = float(m.std(ddof=1))
    mu = float(m.mean())
    sh = float(math.sqrt(12.0) * mu / sd) if sd > 1e-12 else 0.0
    t = float(mu / (sd / math.sqrt(n))) if sd > 1e-12 else 0.0
    se = math.sqrt(12.0 / n)
    return dict(
        meses=n,
        sh=round(sh, 3),
        t=round(t, 2),
        p_1c=round(1.0 - _norm_cdf(t), 4),
        ic95=[round(sh - 1.96 * se, 3), round(sh + 1.96 * se, 3)],
        mde_p80=round(2.487 * se, 3),
        ret_anual=round(mu * 12.0, 4),
    )


def _bayes_p_pos(m: pd.Series, prior_sh_sd: float = 0.35) -> float:
    """Posterior Normal-Normal conjugado para P(Sharpe verdadero > 0 | datos OOS) con prior conservador N(0, prior_sh_sd^2)."""
    m = m.dropna()
    n = len(m)
    if n < 6 or float(m.std(ddof=1)) <= 1e-12:
        return 0.5
    sd_m = float(m.std(ddof=1))
    mu_m = float(m.mean())
    tau0 = (prior_sh_sd * sd_m) / math.sqrt(12.0)
    se2 = (sd_m * sd_m) / n
    prec0 = 1.0 / (tau0 * tau0)
    prec_d = 1.0 / se2
    post_var = 1.0 / (prec0 + prec_d)
    post_mu = post_var * (prec_d * mu_m)
    return round(_norm_cdf(post_mu / math.sqrt(post_var)), 4)


def cargar_matriz_desde_ops(
    ops_csv: Path,
    solo_bloques: tuple[str, ...] = ("DESC",),
    excluir_nulos: bool = True,
    corregir_6j: bool = True,
    px_ref_usdjpy: float = 120.0,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Carga `OPS.csv.gz` estrictamente en `solo_bloques` (`DESC` o `DESC,REP`; jamás HOLDOUT/TERMINAL).

    Devuelve `(ret_diarios_real, meta, extras)` donde `extras` incluye `requiere_reingesta_6j` y `placebos_diarios`.
    """
    if not set(solo_bloques) <= BLOQUES_VALIDOS:
        raise ValueError(f"solo_bloques prohibido: {solo_bloques}; máximo permitido={sorted(BLOQUES_VALIDOS)}")

    df = pd.read_csv(ops_csv, parse_dates=["dia", "salida"])
    max_dia = int(df["dia"].max().strftime("%Y%m%d")) if len(df) else 0
    if max_dia >= HOLDOUT_PRIMERA_SESION_INT:
        raise RuntimeError(f"Custodia violada en {ops_csv}: dia >= {HOLDOUT_PRIMERA_SESION_INT} ({max_dia})")

    # Filtrado inmediato fail-closed antes de cualquier lectura o cálculo
    df = df[df["bloque"].isin(solo_bloques)].copy()
    if df.empty:
        raise ValueError(f"No hay operaciones en bloques {solo_bloques} dentro de {ops_csv}")

    req_reingesta_6j = False
    if corregir_6j:
        m_jpy = df["instrumento"].isin(["USDJPY", "6J"])
        if m_jpy.any():
            fr_obs = (df.loc[m_jpy, "bruto"] - df.loc[m_jpy, "neto"]).median()
            if float(fr_obs) < 0.001:
                with costos.estimados_permitidos("validador_proceso: corrección recíproca 6J/USDJPY en memoria"):
                    f6j_pts = float(costos.friccion_rt_puntos("6J", "base"))
                fr_jpy = f6j_pts * (float(px_ref_usdjpy) ** 2)
                df.loc[m_jpy, "neto"] = df.loc[m_jpy, "bruto"].astype(float) - fr_jpy
                req_reingesta_6j = True

    df["fric_aplicada"] = (df["bruto"] - df["neto"]).astype(float)
    df["abs_bruto"] = df["bruto"].abs().astype(float)

    real = df[~df["nulo"].astype(bool)].copy()
    if real.empty:
        raise ValueError("No hay operaciones reales (nulo=False) en los bloques solicitados")

    cal = pd.bdate_range(real["dia"].min(), real["dia"].max())
    cal = cal[[a5_bloque(int(d.strftime("%Y%m%d"))) in solo_bloques for d in cal]]

    def _to_daily(sub: pd.DataFrame, cols_order: Iterable[str] | None = None) -> pd.DataFrame:
        mat = sub.groupby(["dia", "estrategia"])["neto"].sum().unstack().reindex(cal).fillna(0.0)
        ini_map = sub.groupby("estrategia")["dia"].min().to_dict()
        for col, d0 in ini_map.items():
            if col in mat.columns:
                mat.loc[mat.index < d0, col] = np.nan
        if cols_order is not None:
            mat = mat.reindex(columns=list(cols_order))
        return mat

    ret_real = _to_daily(real)
    g_meta = real.groupby("estrategia").agg(
        instrumento=("instrumento", "first"),
        arquetipo=("arquetipo", "first"),
        familia=("familia", "first"),
        ops_desc=("neto", "size"),
        mov_abs_medio=("abs_bruto", "mean"),
        fric_media=("fric_aplicada", "mean"),
    )
    g_meta["edge_requerido"] = np.where(
        g_meta["mov_abs_medio"] > 0,
        g_meta["fric_media"] / g_meta["mov_abs_medio"],
        np.inf,
    )
    meta = g_meta.loc[ret_real.columns].copy()

    placebos: dict[int, pd.DataFrame] = {}
    sem_por_estrat = pd.Series(0, index=meta.index, dtype=int)
    if not excluir_nulos:
        nul = df[df["nulo"].astype(bool)]
        sem_counts = nul.groupby("estrategia")["semilla"].nunique()
        sem_por_estrat = sem_counts.reindex(meta.index).fillna(0).astype(int)
        for sem, x in nul.groupby("semilla"):
            placebos[int(sem)] = _to_daily(x, cols_order=ret_real.columns)
    meta["placebo_semillas"] = sem_por_estrat

    return ret_real, meta, dict(
        requiere_reingesta_6j=req_reingesta_6j,
        bloques=solo_bloques,
        placebos_diarios=placebos,
        dias_calendario=len(cal),
    )


def _seleccionar_en_origen(
    ret_is: pd.DataFrame,
    meta: pd.DataFrame,
    *,
    k: int,
    tope_activo: int,
    tope_arq: int,
    corr_max: float,
    edge_req_max: float | None,
    min_dias_is: int,
    col_activo: str,
    col_arq: str,
    elegibles_mask: np.ndarray | None = None,
) -> tuple[list[str], np.ndarray]:
    """Selección 100% causal sobre `ret_is`: devuelve `(columnas_elegidas, pesos_norm_1_entre_sd)`."""
    cols = list(ret_is.columns)
    X = ret_is.to_numpy(dtype=np.float64)
    valid = np.isfinite(X)
    cnt = valid.sum(axis=0)
    ok = cnt >= int(min_dias_is)
    if elegibles_mask is not None:
        ok &= np.asarray(elegibles_mask, dtype=bool)
    if edge_req_max is not None and "edge_requerido" in meta.columns:
        ok &= (meta["edge_requerido"].to_numpy(dtype=np.float64) <= float(edge_req_max))

    t_vals = np.full(len(cols), -np.inf, dtype=np.float64)
    sd_vals = np.ones(len(cols), dtype=np.float64)
    for j in np.flatnonzero(ok):
        v = X[valid[:, j], j]
        sd = float(np.std(v, ddof=1)) if len(v) > 1 else 0.0
        if sd > 1e-12:
            sd_vals[j] = sd
            t_vals[j] = float(np.mean(v)) / (sd / math.sqrt(len(v)))
        else:
            ok[j] = False

    cands = np.flatnonzero(ok & np.isfinite(t_vals))
    orden = cands[np.argsort(-t_vals[cands])]

    sel_idx: list[int] = []
    por_act, por_arq = {}, {}
    X0 = np.nan_to_num(X, nan=0.0)
    for j in orden:
        col = cols[j]
        act = str(meta.loc[col, col_activo])
        arq = str(meta.loc[col, col_arq])
        if por_act.get(act, 0) >= tope_activo or por_arq.get(arq, 0) >= tope_arq:
            continue
        if sel_idx and corr_max < 1.0:
            v_j = X0[:, j]
            sd_j = float(np.std(v_j))
            if sd_j <= 1e-12:
                continue
            saltar = False
            for s in sel_idx:
                v_s = X0[:, s]
                sd_s = float(np.std(v_s))
                if sd_s > 1e-12:
                    c_js = abs(float(np.corrcoef(v_j, v_s)[0, 1]))
                    if np.isfinite(c_js) and c_js > corr_max:
                        saltar = True
                        break
            if saltar:
                continue
        sel_idx.append(int(j))
        por_act[act] = por_act.get(act, 0) + 1
        por_arq[arq] = por_arq.get(arq, 0) + 1
        if len(sel_idx) == k:
            break

    if not sel_idx:
        return [], np.zeros(0, dtype=np.float64)

    # Normalización por volatilidad IS al 10% anual por pata (inv_sd / K): evita cambios de escala entre activos en puntos (NQ vs EURUSD)
    w = np.array([(0.10 / math.sqrt(252.0)) / (len(sel_idx) * max(sd_vals[j], 1e-9)) for j in sel_idx], dtype=np.float64)
    return [cols[j] for j in sel_idx], w


def _simular_core(
    ret_diarios: pd.DataFrame,
    meta: pd.DataFrame,
    origenes: tuple[int, ...],
    *,
    k: int,
    tope_activo: int,
    tope_arq: int,
    corr_max: float,
    edge_req_max: float | None,
    min_dias_is: int,
    ret_timing_neto: pd.DataFrame | None,
    ret_seleccion: pd.DataFrame | None,
    col_activo: str,
    col_arq: str,
    elegibles_por_origen: dict[int, np.ndarray] | None,
    equal_weight: bool,
) -> dict:
    idx = pd.DatetimeIndex(ret_diarios.index)
    if not idx.is_monotonic_increasing:
        raise ValueError("El índice de `ret_diarios` debe ser cronológico creciente")
    sel_mat = ret_diarios if ret_seleccion is None else ret_seleccion

    tot_mensual, tim_mensual = [], []
    por_origen, congeladas = {}, {}
    n_activos, rc_max_list, origenes_pos = [], [], []
    ultima_sel: list[str] = []
    ultima_w = np.zeros(0, dtype=np.float64)

    for y in origenes:
        cut = pd.Timestamp(f"{y}-01-01")
        fin_y = pd.Timestamp(f"{y}-12-31")
        m_is = idx < cut
        m_oos_y = (idx >= cut) & (idx <= fin_y)
        if not m_is.any() or not m_oos_y.any():
            continue

        em = elegibles_por_origen.get(y) if elegibles_por_origen else None
        sel_cols, w_inv = _seleccionar_en_origen(
            sel_mat.loc[m_is],
            meta,
            k=k,
            tope_activo=tope_activo,
            tope_arq=tope_arq,
            corr_max=corr_max,
            edge_req_max=edge_req_max,
            min_dias_is=min_dias_is,
            col_activo=col_activo,
            col_arq=col_arq,
            elegibles_mask=em,
        )
        if not sel_cols:
            continue

        w = (np.ones(len(sel_cols)) / len(sel_cols)) if equal_weight else w_inv
        ultima_sel, ultima_w = sel_cols, w

        # Concentración de riesgo ex ante en ventana IS reciente (756 d)
        X_is = np.nan_to_num(ret_diarios.loc[m_is, sel_cols].tail(756).to_numpy(dtype=np.float64), nan=0.0)
        C = np.cov(X_is.T) if len(sel_cols) > 1 else np.array([[float(np.var(X_is))]])
        denom = float(w @ C @ w)
        if denom > 1e-18:
            rc = (w * (C @ w)) / denom
            acts = meta.loc[sel_cols, col_activo].astype(str).to_numpy()
            rc_max_list.append(float(pd.Series(rc, index=acts).groupby(level=0).sum().max()))
        n_activos.append(len(set(meta.loc[sel_cols, col_activo].astype(str))))

        # Retorno OOS del año [y] (repondera por fracción activa conservando la escala de riesgo objetivo del vector w_vec)
        def _eval_slice(mat_df: pd.DataFrame, cols: list[str], w_vec: np.ndarray, mask: np.ndarray) -> pd.Series:
            sub = mat_df.loc[mask, cols]
            val = sub.notna().to_numpy(dtype=np.float64)
            num = np.nan_to_num(sub.to_numpy(dtype=np.float64), nan=0.0) @ w_vec
            aw = np.abs(w_vec)
            frac_act = (val @ aw) / max(float(aw.sum()), 1e-12)
            ret_d = np.where(frac_act > 1e-12, num / np.where(frac_act > 1e-12, frac_act, 1.0), 0.0)
            s_d = pd.Series(ret_d, index=sub.index)
            return s_d.groupby(s_d.index.to_period("M")).sum()

        my = _eval_slice(ret_diarios, sel_cols, w, m_oos_y)
        tot_mensual.append(my)
        st_y = _resumen_mensual(my)
        por_origen[y] = dict(k=len(sel_cols), sh=st_y["sh"], ret_anual=st_y["ret_anual"])
        origenes_pos.append(float(my.mean() > 0))

        # Curva congelada desde el origen y hasta el final permitido (mide decaimiento por antigüedad)
        m_cong = idx >= cut
        congeladas[y] = _eval_slice(ret_diarios, sel_cols, w, m_cong)

        if ret_timing_neto is not None:
            tot_t = _eval_slice(ret_timing_neto, sel_cols, w, m_oos_y)
            tim_mensual.append(tot_t)

    if not tot_mensual:
        return dict(
            exceso=_resumen_mensual(pd.Series(dtype=float)),
            timing_neto=None,
            origenes_activos=0,
            frac_origenes_pos=0.0,
            activos_distintos_medio=0.0,
            riesgo_activo_max_medio=1.0,
            bayes_p_sh_pos=0.5,
            curva_antiguedad_anios={},
            por_origen={},
            seleccion_ultima=[],
        )

    s_all = pd.concat(tot_mensual).sort_index()
    st_all = _resumen_mensual(s_all)
    st_tim = _resumen_mensual(pd.concat(tim_mensual).sort_index()) if tim_mensual else None

    antig: dict[int, list[float]] = {}
    for y, mc in congeladas.items():
        for per, val in mc.items():
            antig.setdefault(int(per.year - y), []).append(float(val))
    curva = {
        str(a): dict(
            meses=len(v),
            sh=round(float(math.sqrt(12.0) * np.mean(v) / np.std(v, ddof=1)), 3) if len(v) > 2 and np.std(v, ddof=1) > 1e-12 else 0.0,
        )
        for a, v in sorted(antig.items())
    }

    return dict(
        exceso=st_all,
        timing_neto=st_tim,
        origenes_activos=len(por_origen),
        frac_origenes_pos=round(float(np.mean(origenes_pos)), 3) if origenes_pos else 0.0,
        activos_distintos_medio=round(float(np.mean(n_activos)), 1) if n_activos else 0.0,
        riesgo_activo_max_medio=round(float(np.mean(rc_max_list)), 3) if rc_max_list else 1.0,
        bayes_p_sh_pos=_bayes_p_pos(s_all),
        curva_antiguedad_anios=curva,
        por_origen=por_origen,
        seleccion_ultima=ultima_sel,
        pesos_ultima=[round(float(x), 4) for x in ultima_w],
    )


def simular_proceso_pasado(
    ret_diarios: pd.DataFrame,
    meta: pd.DataFrame,
    origenes: tuple[int, ...],
    *,
    k: int = 10,
    tope_activo: int = 2,
    tope_arq: int = 4,
    corr_max: float = 0.50,
    edge_req_max: float | None = 0.07,
    min_dias_is: int = 160,
    ret_timing_neto: pd.DataFrame | None = None,
    ret_seleccion: pd.DataFrame | None = None,
    placebos_diarios: dict[int, pd.DataFrame] | None = None,
    col_activo: str = "instrumento",
    col_arq: str = "arquetipo",
    elegibles_por_origen: dict[int, np.ndarray] | None = None,
    equal_weight: bool = False,
) -> dict:
    """Ejecuta la máquina del tiempo causal del proceso y emite el veredicto `compuerta_lanzamiento`."""
    base = _simular_core(
        ret_diarios,
        meta,
        origenes,
        k=k,
        tope_activo=tope_activo,
        tope_arq=tope_arq,
        corr_max=corr_max,
        edge_req_max=edge_req_max,
        min_dias_is=min_dias_is,
        ret_timing_neto=ret_timing_neto,
        ret_seleccion=ret_seleccion,
        col_activo=col_activo,
        col_arq=col_arq,
        elegibles_por_origen=elegibles_por_origen,
        equal_weight=equal_weight,
    )

    pctl_plac = None
    semillas_plac = 0
    sh_plac = {}
    if placebos_diarios is not None:
        semillas_plac = len(placebos_diarios)
        for sem, p_df in sorted(placebos_diarios.items()):
            r_p = _simular_core(
                p_df,
                meta,
                origenes,
                k=k,
                tope_activo=tope_activo,
                tope_arq=tope_arq,
                corr_max=corr_max,
                edge_req_max=edge_req_max,
                min_dias_is=min_dias_is,
                ret_timing_neto=None,
                ret_seleccion=None,
                col_activo=col_activo,
                col_arq=col_arq,
                elegibles_por_origen=elegibles_por_origen,
                equal_weight=equal_weight,
            )
            sh_plac[int(sem)] = r_p["exceso"]["sh"]
        if len(sh_plac) >= 10:
            vals = np.array(list(sh_plac.values()), dtype=float)
            pctl_plac = round(float((vals < base["exceso"]["sh"]).mean()), 3)

    sh_oos = base["exceso"]["sh"]
    t_oos = base["exceso"]["t"]
    fpos = base["frac_origenes_pos"]
    tim_ok = True if base["timing_neto"] is None else (base["timing_neto"]["sh"] > 0.0)
    plac_aprob = True if placebos_diarios is None else (semillas_plac >= 10 and (pctl_plac or 0.0) >= 0.90)
    plac_piloto = True if placebos_diarios is None else (semillas_plac >= 10 and (pctl_plac or 0.0) >= 0.75)

    motivos: list[str] = []
    if base["origenes_activos"] < 3:
        motivos.append(f"pocos_origenes ({base['origenes_activos']} < 3)")
    if sh_oos < 0.40:
        motivos.append(f"sharpe_oos ({sh_oos:.3f} < 0.40)")
    if t_oos < 1.645:
        motivos.append(f"t_oos ({t_oos:.2f} < 1.645)")
    if fpos < 0.65:
        motivos.append(f"origenes_pos ({fpos:.2f} < 0.65)")
    if not tim_ok:
        motivos.append(f"timing_neto_negativo ({base['timing_neto']['sh']:.3f})")
    if placebos_diarios is not None and semillas_plac < 10:
        motivos.append(f"placebo_incompleto ({semillas_plac} < 10)")
    elif placebos_diarios is not None and (pctl_plac or 0.0) < 0.90:
        motivos.append(f"pctl_placebo ({pctl_plac:.2f} < 0.90)")

    if base["origenes_activos"] >= 3 and sh_oos >= 0.40 and t_oos >= 1.645 and fpos >= 0.65 and tim_ok and plac_aprob:
        compuerta = "APROBADO_LANZAR"
    elif base["origenes_activos"] >= 3 and sh_oos >= 0.25 and t_oos >= 1.00 and fpos >= 0.55 and tim_ok and plac_piloto:
        compuerta = "PILOTO_CHICO"
    else:
        compuerta = "NO_LANZAR"

    base["placebo"] = dict(semillas=semillas_plac, percentil_real=pctl_plac, sh_por_semilla=sh_plac) if placebos_diarios is not None else None
    base["compuerta_lanzamiento"] = compuerta
    base["motivos_compuerta"] = motivos
    return base


def cargar_universo_metasimu_corregido(corregir_6j: bool = True) -> dict:
    """Carga `universo_v2.npz` (DESC+REP), calcula exceso K66, `timing_neto` y recalcula `USDJPY_H1` con fricción recíproca 6J corregida."""
    cat = pd.read_parquet(CACHE_DIR / "catalogo_v2.parquet")
    z = np.load(CACHE_DIR / "universo_v2.npz")
    f = z["fechas_int"].astype(np.int64)
    dr = z["mask_dr"].astype(bool)
    cal = pd.to_datetime(f.astype(str), format="%Y%m%d")

    R1 = z["r1"].astype(np.float64).copy()
    R2 = z["r2"].astype(np.float64).copy()
    RT = z["r_timing"].astype(np.float64).copy()
    P = z["p_daily"].astype(np.float64).copy()

    # Tasa libre K66 (IDX_IRX t-1) sobre ETFs/multi-activo
    irx_df = pd.read_parquet(ROOT / "data/macro_risk_premia/IDX_IRX.parquet")
    if irx_df.index.tz is not None:
        irx_df.index = irx_df.index.tz_convert("America/New_York").tz_localize(None)
    s_irx = pd.to_numeric(irx_df["val"], errors="coerce").groupby(irx_df.index.normalize()).last()
    rf_d = (s_irx.reindex(s_irx.index.union(cal)).ffill().reindex(cal).shift(1).fillna(0.0) / 100.0 / 252.0).to_numpy()
    cobra = (cat["asset_key"].isin(ETFS_D1_V2) | cat["is_multi_asset"]).to_numpy()
    rf = rf_d[:, None] * cobra[None, :]

    if corregir_6j:
        bars = load_or_build_bars_v2(use_cache=True)
        df_jpy = bars["USDJPY_H1"].df.copy()
        with costos.estimados_permitidos("validador_proceso: corrección 6J en USDJPY_H1"):
            f6j_pts = float(costos.friccion_rt_puntos("6J", "base"))
        if float(df_jpy["fric_rt_pct"].median()) < 1e-5:
            df_jpy["fric_rt_pct"] = (f6j_pts * df_jpy["c"].clip(lower=1e-6)).astype(np.float64)
        specs_jpy = {r[0]: r[-1] for r in _rules_h1_v2(df_jpy)}
        for j, row in enumerate(cat.itertuples(index=False)):
            if row.null_kind == "REAL" and row.asset_key == "USDJPY_H1" and row.rule_name in specs_jpy:
                bf = backtest_single_v2(df_jpy, specs_jpy[row.rule_name], cal, has_ohlc=True, compute_timing_100=False)
                R1[:, j] = np.where(dr, bf["r1"].astype(np.float64), np.nan)
                R2[:, j] = np.where(dr, bf["r2"].astype(np.float64), np.nan)
                P[:, j] = np.where(dr, bf["p_daily"].astype(np.float64), np.nan)

    RX = np.where(dr[:, None], R1 - np.nan_to_num(P) * rf, np.nan)
    RT_NET = np.where(dr[:, None], NT.timing_neto(RT, R1, R2), np.nan)

    # Limitar a columnas REAL y fechas DESC+REP válidas
    real_idx = np.flatnonzero(cat["null_kind"].to_numpy() == "REAL")
    cat_real = cat.iloc[real_idx].reset_index(drop=True)
    idx_dr = cal[dr]
    rx_df = pd.DataFrame(RX[np.ix_(dr, real_idx)], index=idx_dr, columns=cat_real["strat_id"].tolist())
    r1_df = pd.DataFrame(R1[np.ix_(dr, real_idx)], index=idx_dr, columns=cat_real["strat_id"].tolist())
    rtn_df = pd.DataFrame(RT_NET[np.ix_(dr, real_idx)], index=idx_dr, columns=cat_real["strat_id"].tolist())
    rt_bruto_df = pd.DataFrame(RT[np.ix_(dr, real_idx)], index=idx_dr, columns=cat_real["strat_id"].tolist())

    meta = cat_real.set_index("strat_id")[["asset_key", "archetype", "rule_name", "timeframe", "is_prior_sym"]].copy()
    return dict(
        cat=cat_real,
        meta=meta,
        rx_df=rx_df,
        r1_df=r1_df,
        rtn_df=rtn_df,
        rt_bruto_df=rt_bruto_df,
        f_dr=f[dr],
    )
