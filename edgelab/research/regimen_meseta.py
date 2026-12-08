"""Regímenes causales, gestión dinámica E-process y búsqueda de pares decorrelacionados en meseta amplia.

Diseñado sin dependencias fuera de lock (stdlib + numpy + pandas). Todo etiquetado de régimen
usa información previa al inicio de la sesión (`prev_close`, `dtb3_prev`, calendario conocido).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab.research import a5 as A5
from edgelab.research import riesgo_metricas as RM

ROOT = Path(__file__).resolve().parents[2]
DATA_M1_DEF = ROOT / "data" / "m1nt8"

_IVP_COL_POR_SYM = {
    "ES": "vix_ivp_252_prev_close",
    "MES": "vix_ivp_252_prev_close",
    "NQ": "vxn_ivp_252_prev_close",
    "MNQ": "vxn_ivp_252_prev_close",
    "YM": "vxd_ivp_252_prev_close",
    "MYM": "vxd_ivp_252_prev_close",
    "GC": "gvz_ivp_252_prev_close",
    "MGC": "gvz_ivp_252_prev_close",
}


def cargar_tabla_regimenes_causales(data_dir: str | Path | None = None) -> pd.DataFrame:
    """Construye tabla diaria causal (`YYYYMMDD` -> etiquetas de volatilidad, estructura VIX, tasas y eventos)."""
    d = Path(data_dir) if data_dir is not None else DATA_M1_DEF
    vix = pd.read_parquet(d / "cboe_volatility_daily.parquet").copy()
    ev = pd.read_parquet(d / "us_market_events_calendar_2006_2026.parquet").copy()

    vix.index = pd.to_datetime(vix.index).tz_localize(None)
    ev.index = pd.to_datetime(ev.index).tz_localize(None)

    df = vix.join(ev, how="outer").sort_index()
    # Solo variables conocidas ANTES de abrir la sesión
    cols_ffill = [
        "vix_ivp_252_prev_close", "vxn_ivp_252_prev_close", "vxd_ivp_252_prev_close",
        "gvz_ivp_252_prev_close", "vix9d_prev_close", "vix_prev_close", "risk_free_dtb3_prev",
    ]
    for c in cols_ffill:
        if c in df:
            df[c] = df[c].ffill()

    out = pd.DataFrame(index=df.index)
    out["ses"] = out.index.strftime("%Y%m%d").astype(np.int64)

    for sym_key, col_ivp in (("ES", "vix_ivp_252_prev_close"), ("NQ", "vxn_ivp_252_prev_close"),
                             ("YM", "vxd_ivp_252_prev_close"), ("GC", "gvz_ivp_252_prev_close")):
        ivp = df[col_ivp].to_numpy(dtype=float) if col_ivp in df else np.full(len(df), np.nan)
        med_ivp = float(np.nanmedian(ivp)) if np.any(np.isfinite(ivp)) else 0.5
        lo_v, hi_v = (33.0, 67.0) if med_ivp > 1.5 else (0.33, 0.67)
        et = np.where(~np.isfinite(ivp), "VOL_NA", np.where(ivp < lo_v, "VOL_BAJA", np.where(ivp < hi_v, "VOL_MEDIA", "VOL_ALTA")))
        out[f"vol_reg_{sym_key}"] = et

    v9 = df["vix9d_prev_close"].to_numpy(dtype=float) if "vix9d_prev_close" in df else np.full(len(df), np.nan)
    v30 = df["vix_prev_close"].to_numpy(dtype=float) if "vix_prev_close" in df else np.full(len(df), np.nan)
    ratio_ok = np.isfinite(v9) & np.isfinite(v30) & (v30 > 0.0)
    out["estres_reg"] = np.where(~ratio_ok, "ESTRES_NA", np.where((v9 / np.where(ratio_ok, v30, 1.0)) > 1.0, "BACKWARDATION", "CONTANGO"))

    dtb = df["risk_free_dtb3_prev"].to_numpy(dtype=float) if "risk_free_dtb3_prev" in df else np.full(len(df), np.nan)
    med_dtb = float(np.nanmax(dtb)) if np.any(np.isfinite(dtb)) else 0.05
    umb_tasa = 2.0 if med_dtb > 0.5 else 0.02
    out["tasas_reg"] = np.where(~np.isfinite(dtb), "TASAS_NA", np.where(dtb >= umb_tasa, "ALTA_TASA", "ZIRP_BAJA"))

    fomc = df["is_fomc_day"].fillna(False).to_numpy(dtype=bool) if "is_fomc_day" in df else np.zeros(len(df), dtype=bool)
    opex = df["is_monthly_opex"].fillna(False).to_numpy(dtype=bool) if "is_monthly_opex" in df else np.zeros(len(df), dtype=bool)
    vexp = df["is_vix_expiry"].fillna(False).to_numpy(dtype=bool) if "is_vix_expiry" in df else np.zeros(len(df), dtype=bool)
    out["evento_reg"] = np.where(fomc | opex | vexp, "EVENTO_MACRO", "DIA_NORMAL")

    return out.drop_duplicates(subset=["ses"], keep="last").set_index("ses").sort_index()


def _stats_bucket(ses: np.ndarray, r: np.ndarray) -> dict[str, Any]:
    n = int(len(r))
    if n == 0:
        return {"n": 0, "mean_R": float("nan"), "sum_R": 0.0, "pf_R": 0.0, "p_ses": 1.0}
    m, _, p = A5.cluster(ses, r)
    return {
        "n": n,
        "mean_R": float(m),
        "sum_R": float(np.sum(r)),
        "pf_R": RM._pf(r),
        "p_ses": float(p),
    }


def _etiquetas_para_sesiones(ses: np.ndarray, sym: str, tabla_reg: pd.DataFrame) -> dict[str, np.ndarray]:
    """Alinea etiquetas causales a `ses` aplicando backfill/asof previo más cercano si hay feriados."""
    sym_u = str(sym).upper()
    col_vol = f"vol_reg_{sym_u}" if f"vol_reg_{sym_u}" in tabla_reg.columns else "vol_reg_ES"
    idx_tab = tabla_reg.index.to_numpy(dtype=np.int64)
    pos = np.searchsorted(idx_tab, ses, side="right") - 1
    valid = pos >= 0
    pos_c = np.clip(pos, 0, max(len(idx_tab) - 1, 0))

    ejes = {}
    for nom, col in (("vol_reg", col_vol), ("estres_reg", "estres_reg"), ("tasas_reg", "tasas_reg"), ("evento_reg", "evento_reg")):
        vals = tabla_reg[col].to_numpy(dtype=object)[pos_c] if len(idx_tab) else np.full(len(ses), "NA", dtype=object)
        vals = np.where(valid, vals, f"{nom.upper()}_NA")
        ejes[nom] = vals
    return ejes


def analizar_regimenes_estrategia(
    ses_desc: Any,
    r_desc: Any,
    ses_rep: Any,
    r_rep: Any,
    sym: str,
    tabla_reg: pd.DataFrame,
    min_n_bucket: int = 20,
) -> dict[str, Any]:
    """Descompone desempeño causalmente por régimen en DESC, congela filtro si hay brecha y valida en REP."""
    sd = np.asarray(ses_desc, dtype=np.int64)
    rd = np.asarray(r_desc, dtype=float)
    ok_d = np.isfinite(rd)
    sd, rd = sd[ok_d], rd[ok_d]

    sr = np.asarray(ses_rep, dtype=np.int64)
    rr = np.asarray(r_rep, dtype=float)
    ok_r = np.isfinite(rr)
    sr, rr = sr[ok_r], rr[ok_r]

    ej_d = _etiquetas_para_sesiones(sd, sym, tabla_reg)
    ej_r = _etiquetas_para_sesiones(sr, sym, tabla_reg)

    descomp: dict[str, dict[str, dict[str, Any]]] = {}
    candidatos_filtro: list[tuple[float, str, str]] = []

    for eje in ("vol_reg", "estres_reg", "tasas_reg", "evento_reg"):
        descomp[eje] = {}
        vals_d = ej_d[eje]
        vals_r = ej_r[eje]
        cats = sorted({str(v) for v in vals_d if not str(v).endswith("_NA")})
        buckets_ok = []
        for cat in cats:
            md = vals_d == cat
            mr = vals_r == cat
            st_d = _stats_bucket(sd[md], rd[md])
            st_r = _stats_bucket(sr[mr], rr[mr])
            descomp[eje][cat] = {"desc": st_d, "rep": st_r}
            if st_d["n"] >= int(min_n_bucket) and np.isfinite(st_d["mean_R"]):
                buckets_ok.append((cat, st_d["mean_R"]))
        if len(buckets_ok) >= 2:
            buckets_ok.sort(key=lambda x: x[1])
            peor_cat, peor_m = buckets_ok[0]
            mejor_cat, mejor_m = buckets_ok[-1]
            if mejor_m >= 0.05 and peor_m <= -0.05:
                candidatos_filtro.append((mejor_m - peor_m, eje, mejor_cat, peor_cat))

    # Clasificación de perfil dominante en DESC (detecta regímenes incluso si la media incondicional es <= 0)
    base_d = _stats_bucket(sd, rd)
    base_r = _stats_bucket(sr, rr)
    perfil = "SIN_SENAL"
    if candidatos_filtro:
        candidatos_filtro.sort(key=lambda x: -x[0])
        _, top_eje, mejor_cat, _ = candidatos_filtro[0]
        if top_eje == "vol_reg":
            perfil = f"REGIMEN_{mejor_cat}"
        elif top_eje == "tasas_reg":
            perfil = f"REGIMEN_{mejor_cat}"
        elif top_eje == "estres_reg":
            perfil = "REGIMEN_ESTRES" if mejor_cat == "BACKWARDATION" else "REGIMEN_CONTANGO"
        else:
            perfil = f"REGIMEN_{mejor_cat}"
    elif base_d["n"] >= 10 and base_d["mean_R"] > 0.0:
        perfil = "ESTRUCTURAL_ESTABLE"

    filtro_eje = None
    filtro_excluir = None
    rep_con_filtro = None
    if candidatos_filtro:
        candidatos_filtro.sort(key=lambda x: -x[0])
        _, filtro_eje, _, filtro_excluir = candidatos_filtro[0]
        mr_keep = ej_r[filtro_eje] != filtro_excluir
        rep_con_filtro = _stats_bucket(sr[mr_keep], rr[mr_keep])

    return {
        "sym": str(sym),
        "perfil": perfil,
        "base_desc": base_d,
        "base_rep": base_r,
        "filtro_eje": filtro_eje,
        "filtro_excluir": filtro_excluir,
        "rep_con_filtro": rep_con_filtro,
        "por_eje": descomp,
    }


def gestor_eprocess_regimen(
    ses: Any,
    r_neto: Any,
    lam: float = 0.35,
    umb_apagado: float = 0.25,
    umb_encendido: float = 1.50,
    escala_sonda: float = 0.25,
) -> dict[str, Any]:
    """Control dinámico causal basado en E-process por sesión (escala 1.0 activo vs sonda en deterioro)."""
    s_a = np.asarray(ses, dtype=np.int64)
    r_a = np.asarray(r_neto, dtype=float)
    ok = np.isfinite(r_a)
    s_a, r_a = s_a[ok], r_a[ok]
    if len(s_a) == 0:
        return {
            "n_ses": 0,
            "base": {"sum_R": 0.0, "mdd_R": 0.0, "ret_mdd": 0.0},
            "gestionada": {"sum_R": 0.0, "mdd_R": 0.0, "ret_mdd": 0.0},
            "pct_dias_full": 1.0,
            "estado_final": "ACTIVO",
        }

    ser_d = pd.Series(r_a).groupby(s_a, sort=True).sum().to_numpy(dtype=float)
    gest_d = np.empty_like(ser_d)
    pesos = np.empty_like(ser_d)

    e_val = 1.0
    e_pico = 1.0
    e_valle = 1.0
    activo = True

    for i, r_d in enumerate(ser_d):
        w_i = 1.0 if activo else float(escala_sonda)
        pesos[i] = w_i
        gest_d[i] = w_i * float(r_d)

        # Actualización estrictamente causal para el día siguiente
        r_clip = float(np.clip(r_d, -2.0, 2.0))
        mult = max(0.10, 1.0 + float(lam) * r_clip)
        e_val *= mult
        if activo:
            e_pico = max(e_pico, e_val)
            if (e_val / max(e_pico, 1e-12)) <= float(umb_apagado):
                activo = False
                e_valle = e_val
        else:
            e_valle = min(e_valle, e_val)
            if (e_val / max(e_valle, 1e-12)) >= float(umb_encendido):
                activo = True
                e_pico = e_val

    sum_b = float(np.sum(ser_d))
    mdd_b = RM._mdd_desde_serie(ser_d)
    sum_g = float(np.sum(gest_d))
    mdd_g = RM._mdd_desde_serie(gest_d)

    return {
        "n_ses": int(len(ser_d)),
        "base": {
            "sum_R": sum_b,
            "mdd_R": mdd_b,
            "ret_mdd": float(sum_b / mdd_b) if mdd_b > 1e-12 else 0.0,
        },
        "gestionada": {
            "sum_R": sum_g,
            "mdd_R": mdd_g,
            "ret_mdd": float(sum_g / mdd_g) if mdd_g > 1e-12 else 0.0,
        },
        "pct_dias_full": float(np.mean(pesos > 0.75)),
        "estado_final": "ACTIVO" if activo else "SONDA",
    }


def _sharpe_diario(x: np.ndarray) -> float:
    if len(x) < 2:
        return 0.0
    sd = float(np.std(x, ddof=1))
    return float((np.mean(x) / sd) * np.sqrt(252.0)) if sd > 1e-12 else 0.0


def _jaccard_activos(a: np.ndarray, b: np.ndarray) -> float:
    ma = np.abs(a) > 1e-12
    mb = np.abs(b) > 1e-12
    u = int(np.sum(ma | mb))
    return float(np.sum(ma & mb) / u) if u > 0 else 0.0


def buscar_pares_meseta_decorrelacionados(
    df_desc: pd.DataFrame,
    df_rep: pd.DataFrame,
    meta: dict[str, dict[str, Any]],
    corr_max: float = 0.45,
    overlap_max: float = 0.65,
    min_dias_desc: int = 20,
    min_t_desc: float = 1.0,
) -> list[dict[str, Any]]:
    """Descubre pares (A, B) de la misma familia rentables en DESC, decorrelacionados, y valida OOS en REP."""
    pares: list[dict[str, Any]] = []
    por_fam: dict[str, list[str]] = {}
    for col in df_desc.columns:
        if col not in meta or col not in df_rep.columns:
            continue
        fam = str(meta[col]["familia"])
        x = df_desc[col].to_numpy(dtype=float)
        n_act = int(np.sum(np.abs(x) > 1e-12))
        if n_act < int(min_dias_desc):
            continue
        m_d = float(np.mean(x))
        sd_d = float(np.std(x, ddof=1)) if len(x) > 1 else 0.0
        t_d = float((m_d / sd_d) * np.sqrt(len(x))) if sd_d > 1e-12 else 0.0
        pf_d = RM._pf(x[np.abs(x) > 1e-12])
        if m_d > 0.0 and pf_d > 1.0 and t_d >= float(min_t_desc):
            por_fam.setdefault(fam, []).append(col)

    for fam, cols in sorted(por_fam.items()):
        if len(cols) < 2:
            continue
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                ca, cb = cols[i], cols[j]
                xa_d = df_desc[ca].to_numpy(dtype=float)
                xb_d = df_desc[cb].to_numpy(dtype=float)
                sa_d = float(np.std(xa_d, ddof=1))
                sb_d = float(np.std(xb_d, ddof=1))
                if sa_d <= 1e-12 or sb_d <= 1e-12:
                    continue
                corr_d = float(np.corrcoef(xa_d, xb_d)[0, 1])
                jacc_d = _jaccard_activos(xa_d, xb_d)
                if not np.isfinite(corr_d) or corr_d > float(corr_max) or jacc_d > float(overlap_max):
                    continue

                sh_a_d = _sharpe_diario(xa_d)
                sh_b_d = _sharpe_diario(xb_d)
                comb_d = 0.5 * (xa_d / sa_d) + 0.5 * (xb_d / sb_d)
                sh_c_d = _sharpe_diario(comb_d)
                if sh_c_d <= 0.5 * (sh_a_d + sh_b_d) * 1.08:
                    continue

                # Validación congelada OOS en REP (mismas desviaciones de DESC)
                xa_r = df_rep[ca].to_numpy(dtype=float)
                xb_r = df_rep[cb].to_numpy(dtype=float)
                sa_r = float(np.std(xa_r, ddof=1))
                sb_r = float(np.std(xb_r, ddof=1))
                corr_r = float(np.corrcoef(xa_r, xb_r)[0, 1]) if (sa_r > 1e-12 and sb_r > 1e-12) else 0.0
                jacc_r = _jaccard_activos(xa_r, xb_r)
                comb_r = 0.5 * (xa_r / sa_d) + 0.5 * (xb_r / sb_d)
                sh_a_r = _sharpe_diario(xa_r)
                sh_b_r = _sharpe_diario(xb_r)
                sh_c_r = _sharpe_diario(comb_r)
                mdd_c_r = RM._mdd_desde_serie(comb_r)
                ret_mdd_c_r = float(np.sum(comb_r) / mdd_c_r) if mdd_c_r > 1e-12 else 0.0

                ia = str(meta[ca]["instrumento"])
                ib = str(meta[cb]["instrumento"])
                tipo = "INTRA_ACTIVO" if ia == ib else "CROSS_ACTIVO"
                mean_a_r, mean_b_r = float(np.mean(xa_r)), float(np.mean(xb_r))
                if mean_a_r > 0.0 and mean_b_r > 0.0 and corr_r <= float(corr_max) + 0.10:
                    verd = "CONFIRMADO_OOS"
                elif sh_c_r > 0.0 and corr_r <= float(corr_max) + 0.10:
                    verd = "PARCIAL_OOS"
                else:
                    verd = "NO_CONFIRMA"

                pares.append({
                    "familia": fam,
                    "tipo": tipo,
                    "var_a": ca,
                    "var_b": cb,
                    "inst_a": ia,
                    "inst_b": ib,
                    "corr_desc": corr_d,
                    "corr_rep": float(corr_r) if np.isfinite(corr_r) else 0.0,
                    "jaccard_desc": jacc_d,
                    "jaccard_rep": jacc_r,
                    "sh_a_desc": sh_a_d,
                    "sh_b_desc": sh_b_d,
                    "sh_combo_desc": sh_c_d,
                    "sh_a_rep": sh_a_r,
                    "sh_b_rep": sh_b_r,
                    "sh_combo_rep": sh_c_r,
                    "ret_mdd_combo_rep": ret_mdd_c_r,
                    "veredicto": verd,
                })

    pares.sort(key=lambda x: (-int(x["veredicto"] == "CONFIRMADO_OOS"), -int(x["tipo"] == "INTRA_ACTIVO"), -x["sh_combo_rep"]))
    return pares
