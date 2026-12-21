"""Campaña formal ID17: `log(qvol_7d / qvol_30d) * sign(ret_7d)` XS dollar-neutral en cripto.

Evalúa la regla congelada en `DESC` y realiza **una única lectura confirmatoria en `REP`**
(`holdout.a5_bloque == "REP"`, `< 2026-10-01`) reservada y resuelta en `LibroLord`.
Nunca lee filas de `EMBARGO`, `HOLDOUT` ni `TERMINAL >= 2026-10-01`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab import holdout
from edgelab.funnel.libro_lord import LibroLord
from edgelab.research.puerta_corrida import _esta_en_registro_global
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques

ROOT = Path(__file__).resolve().parents[2]
TRADFI_BASE = {
    "USDCUSDT", "BUSDUSDT", "TUSDUSDT", "USDPUSDT", "FDUSDUSDT", "PAXGUSDT",
    "XAUUSDT", "XAGUSDT", "BTCDOMUSDT", "DEFIUSDT",
    "SNDKUSDT", "SKHYNIXUSDT", "NVDAUSDT", "TSLAUSDT", "AAPLUSDT", "AMZNUSDT",
    "COINUSDT", "GOOGLUSDT", "MSFTUSDT", "METAUSDT", "MSTRUSDT", "DRAMUSDT",
}


def calcular_pesos_id17(
    close_d: pd.DataFrame,
    qvol_d: pd.DataFrame,
    min_qvol_usd: float = 50_000_000.0,
    min_activos: int = 6,
    rebal_cada_dias: int = 7,
) -> pd.DataFrame:
    """Calcula pesos ejecutables en `t` usando sólo información disponible hasta `t-1` (estricto causal)."""
    q7 = qvol_d.rolling(7, min_periods=5).mean()
    q30 = qvol_d.rolling(30, min_periods=20).mean()
    r7 = close_d.pct_change(7, fill_method=None)
    ratio = np.log((q7 / q30.replace(0.0, np.nan)).clip(lower=1e-6))
    sig = (ratio * np.sign(r7)).replace([np.inf, -np.inf], np.nan)

    elig = q30 >= min_qvol_usd
    sig_e = sig.where(elig)
    rk = sig_e.rank(axis=1, pct=True)
    n_el = sig_e.notna().sum(axis=1)

    w_long = (rk >= 0.80).astype(float)
    w_short = (rk <= 0.20).astype(float)
    w_long = w_long.div(w_long.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0) * 0.5
    w_short = w_short.div(w_short.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0) * 0.5
    w = (w_long - w_short).where(n_el >= min_activos, 0.0)

    rebal = pd.Series(np.arange(len(w)) % max(1, rebal_cada_dias) == 0, index=w.index)
    w_hold = w.where(rebal).ffill().fillna(0.0)
    return w_hold.shift(1).fillna(0.0)


def evaluar_panel_id17(
    close_d: pd.DataFrame,
    qvol_d: pd.DataFrame,
    funding_d: pd.DataFrame,
    *,
    min_qvol_usd: float = 50_000_000.0,
    costo_rt_bps: float = 10.0,
    stress_rt_bps: float = 30.0,
    semilla: int = 20261220,
    reps_placebo: int = 400,
) -> dict[str, Any]:
    """Evalúa la estrategia ID17 separando estrictamente `DESC` y `REP` (cero `EMBARGO`/`HOLDOUT`)."""
    c = close_d.sort_index()
    c = c[c.index < pd.Timestamp("2026-10-01")]
    qv = qvol_d.reindex(index=c.index, columns=c.columns).fillna(0.0)
    fd = funding_d.reindex(index=c.index, columns=c.columns).fillna(0.0)

    w_exec = calcular_pesos_id17(c, qv, min_qvol_usd=min_qvol_usd)
    ret_d = c.pct_change(fill_method=None).clip(-0.8, 3.0).fillna(0.0)
    bloques = pd.Series([holdout.a5_bloque(int(d.strftime("%Y%m%d"))) for d in c.index], index=c.index)
    # Cortar retornos que cruzan fronteras de bloque A5
    cruce = bloques != bloques.shift(1)
    ret_d = ret_d.mask(cruce, 0.0)

    turn_d = w_exec.diff().abs().sum(axis=1).fillna(0.0) * 0.5
    # Deriva de pesos diaria (ajuste de cartera)
    W = w_exec.to_numpy(dtype=np.float64)
    R = ret_d.to_numpy(dtype=np.float64)
    P = (W * R).sum(axis=1, keepdims=True)
    sigue = np.vstack([(W[1:] != 0) & (np.sign(W[1:]) == np.sign(W[:-1])), np.zeros((1, W.shape[1]), dtype=bool)])
    with np.errstate(divide="ignore", invalid="ignore"):
        deriva = np.where(np.abs(1.0 + P) > 1e-6, np.abs(W * (1.0 + R) / (1.0 + P) - W), 0.0)
    deriva_d = pd.Series((deriva * sigue).sum(axis=1), index=c.index) * 0.5
    cost_tot = turn_d + deriva_d

    pnl_gross = (w_exec * ret_d).sum(axis=1)
    pnl_fund = -(w_exec * fd).sum(axis=1)
    net_base = pnl_gross + pnl_fund - cost_tot * (costo_rt_bps / 1e4)
    net_stress = pnl_gross + pnl_fund - cost_tot * (stress_rt_bps / 1e4)

    activo = w_exec.abs().sum(axis=1) > 0.0
    rng = np.random.default_rng(semilla)
    res_bloques: dict[str, Any] = {}
    series_dict: dict[str, pd.Series] = {}

    for blq in ("DESC", "REP"):
        m_b = activo & (bloques == blq)
        s = net_base[m_b]
        ss = net_stress[m_b]
        series_dict[blq] = s
        if len(s) < 30:
            res_bloques[blq] = {"dias": int(len(s)), "meses": 0, "error": "muestra insuficiente"}
            continue
        mm = s.resample("ME").sum()
        ms = ss.resample("ME").sum()
        sd_d = float(s.std(ddof=1))
        sh_d = float(s.mean() / sd_d * math.sqrt(365.0)) if sd_d > 0.0 else 0.0
        sd_s = float(ss.std(ddof=1))
        sh_ds = float(ss.mean() / sd_s * math.sqrt(365.0)) if sd_s > 0.0 else 0.0
        sh_m, ic = sharpe_ic90_bloques(mm.to_numpy(dtype=float), reps=500, bloque=min(3, max(1, len(mm) // 3)), seed=semilla)
        p_m = float(bootstrap_p_mensual(mm.to_numpy(dtype=float), reps=1000, seed=semilla))
        t_m = float(mm.mean() / mm.std(ddof=1) * math.sqrt(len(mm))) if len(mm) > 1 and mm.std(ddof=1) > 0 else 0.0
        eq = (1.0 + s).cumprod()
        mdd_pct = float((eq / eq.cummax() - 1.0).min() * 100.0)

        # Placebo de permutación transversal de columnas de pesos por día (conserva exposición y funding nulo)
        r_mat = R[m_b.to_numpy()]
        w_mat = W[m_b.to_numpy()]
        obs_mean = float(np.mean(s.to_numpy(dtype=float)))
        pl_means = np.empty(reps_placebo, dtype=np.float64)
        n_cols = w_mat.shape[1]
        for i in range(reps_placebo):
            perm = rng.permutation(n_cols)
            pl_ret = (w_mat[:, perm] * r_mat).sum(axis=1)
            pl_means[i] = float(np.mean(pl_ret))
        p_pl = float((1 + int(np.sum(pl_means >= obs_mean))) / (reps_placebo + 1))

        por_anio = {
            str(yr): round(float(grp.sum() * 100.0), 2)
            for yr, grp in s.groupby(s.index.year)
        }
        res_bloques[blq] = {
            "dias": int(len(s)),
            "meses": int(len(mm)),
            "n_ops_semanales_aprox": round(len(s) / 7.0, 1),
            "turn_diario_pct": round(float(turn_d[m_b].mean() * 100.0), 2),
            "ret_anual_pct": round(float(s.mean() * 365.0 * 100.0), 2),
            "ret_acum_pct": round(float((eq.iloc[-1] - 1.0) * 100.0), 2),
            "mdd_pct": round(mdd_pct, 2),
            "sharpe_d": round(sh_d, 3),
            "sharpe_d_stress_30bps": round(sh_ds, 3),
            "sharpe_m": round(float(sh_m), 3),
            "ic90_m": [round(float(ic[0]), 2), round(float(ic[1]), 2)],
            "t_mes": round(t_m, 2),
            "p_mes": round(p_m, 4),
            "placebo_perm_media_pb_d": round(float(np.mean(pl_means) * 1e4), 2),
            "p_placebo": round(p_pl, 4),
            "funding_anual_pct": round(float(pnl_fund[m_b].mean() * 365.0 * 100.0), 2),
            "por_anio_pct": por_anio,
        }

    return {"bloques": res_bloques, "series": series_dict}


def ejecutar_campana(
    camp_id: str = "cripto_id17_vol_ratio_20261220",
    familia: str = "CRIPTO_ID17_VOL_RATIO",
    root: Path | None = None,
    data_root: Path | None = None,
    funding_path: Path | None = None,
) -> dict[str, Any]:
    """Ejecuta la lectura confirmatoria única en `REP` con `LibroLord` y K51."""
    base = Path(root) if root is not None else ROOT
    droot = Path(data_root) if data_root is not None else base
    carpeta = base / "docs" / "research" / camp_id
    prereg = carpeta / "PREREGISTRO.md"
    if not _esta_en_registro_global(prereg, base):
        raise SystemExit(f"K51: {camp_id} no está contada en el registro global; no se abre REP")

    import sys
    for p_ext in (str(droot), str(droot / "tools")):
        if p_ext not in sys.path:
            sys.path.insert(0, p_ext)
    import cripto_pit_v2

    exclude_all = set(cripto_pit_v2.TRADFI_EXCLUDE) | TRADFI_BASE
    c_dir = droot / "data" / "crypto_binance_pit_4h"
    f_path = Path(funding_path) if funding_path is not None else Path(r"E:\DatosNuevos_EdgeLab\crypto_funding_8h\funding_1d_panel_pre20261001.parquet")

    c_d, qv_d = {}, {}
    for fp in sorted(c_dir.glob("*_4h.parquet")):
        sym = fp.name.replace("_4h.parquet", "")
        if sym in exclude_all:
            continue
        df = pd.read_parquet(fp, columns=["close", "qvol"])
        df.index = pd.to_datetime(df.index)
        if df.index.tz is not None:
            df.index = df.index.tz_convert("UTC").tz_localize(None)
        df = df[df.index < pd.Timestamp("2026-10-01")].sort_index()
        if len(df) < 180:
            continue
        g = df.groupby(df.index.floor("D"))
        c_d[sym] = g["close"].last()
        qv_d[sym] = g["qvol"].sum()

    C = pd.DataFrame(c_d).sort_index()
    QV = pd.DataFrame(qv_d).sort_index()
    fund = pd.read_parquet(f_path).copy()
    fund.index = pd.to_datetime(fund.index)
    if fund.index.tz is not None:
        fund.index = fund.index.tz_convert("UTC").tz_localize(None)
    fund = fund[fund.index < pd.Timestamp("2026-10-01")].reindex(index=C.index, columns=C.columns).fillna(0.0)

    # Reserva idempotente en LibroLord ANTES de evaluar REP
    lord = LibroLord(base / "docs" / "research" / "LIBRO_LORD.json", alfa=0.05)
    reserva = lord.reservar(familia, camp_id, etiqueta=f"REP confirmatorio {camp_id}")

    ev = evaluar_panel_id17(C, QV, fund, min_qvol_usd=50_000_000.0, costo_rt_bps=10.0, stress_rt_bps=30.0)
    rep_stats = ev["bloques"]["REP"]
    p_rep = float(rep_stats.get("p_mes", 1.0))
    dec = lord.resolver(familia, camp_id, [("ID17_VOL_RATIO_50M", p_rep)])

    # Contribución marginal contra CRIPTO_COMBO leyendo la serie local DESC/REP (cero red, cero EMBARGO/HOLDOUT)
    cb_path = base / "docs" / "research" / "cripto_prop_hyro_20261215" / "SERIES_DESC_REP.csv.gz"
    if not cb_path.exists():
        cb_path = droot / "docs" / "research" / "cripto_prop_hyro_20261215" / "SERIES_DESC_REP.csv.gz"
    cb_df = pd.read_csv(cb_path)
    col_dt = cb_df.columns[0]
    cb_df.index = pd.to_datetime(cb_df[col_dt])
    if cb_df.index.tz is not None:
        cb_df.index = cb_df.index.tz_localize(None)
    cb = cb_df["taker"].astype(float)
    cb = cb[cb.index < pd.Timestamp("2026-10-01")]

    marginal: dict[str, Any] = {}
    for blq in ("DESC", "REP"):
        s_i = ev["series"][blq]
        cb_b = cb[[holdout.a5_bloque(int(d.strftime("%Y%m%d"))) == blq for d in cb.index]]
        al = pd.concat([s_i.rename("id17"), cb_b.rename("combo")], axis=1).dropna()
        if len(al) >= 30:
            corr = float(al["id17"].corr(al["combo"]))
            q10 = al["combo"] <= al["combo"].quantile(0.10)
            corr_tail = float(al.loc[q10, "id17"].corr(al.loc[q10, "combo"]))
            sh_c = float(al["combo"].mean() / al["combo"].std(ddof=1) * math.sqrt(365.0))
            m70 = 0.7 * al["combo"] + 0.3 * al["id17"]
            m50 = 0.5 * al["combo"] + 0.5 * al["id17"]
            sh_70 = float(m70.mean() / m70.std(ddof=1) * math.sqrt(365.0))
            sh_50 = float(m50.mean() / m50.std(ddof=1) * math.sqrt(365.0))
            marginal[blq] = {
                "dias_comunes": int(len(al)),
                "corr_diaria": round(corr, 3),
                "corr_cola_10": round(corr_tail, 3) if np.isfinite(corr_tail) else None,
                "sharpe_combo": round(sh_c, 3),
                "sharpe_70_30": round(sh_70, 3),
                "sharpe_50_50": round(sh_50, 3),
                "delta_sh_70_30": round(sh_70 - sh_c, 3),
                "delta_sh_50_50": round(sh_50 - sh_c, 3),
            }

    if dec.get("rechazos"):
        veredicto = "CONFIRMA_REP"
    elif rep_stats.get("sharpe_d", 0.0) > 0.0 and rep_stats.get("sharpe_d_stress_30bps", 0.0) > 0.0 and p_rep <= 0.15:
        veredicto = "PISTA_VIVA_REP_SIN_POTENCIA"
    else:
        veredicto = "NO_CONFIRMA_REP"

    resultado = {
        "campaign_id": camp_id,
        "familia": familia,
        "pares_universo": int(C.shape[1]),
        "filtro_liquidez_usd_d": 50_000_000.0,
        "veredicto": veredicto,
        "libro_lord_reserva": reserva,
        "libro_lord_decision": dec,
        "DESC": ev["bloques"]["DESC"],
        "REP": rep_stats,
        "marginal_vs_cripto_combo": marginal,
    }
    df_ser = pd.concat(
        [ev["series"]["DESC"].rename("ret_neto").to_frame().assign(bloque="DESC"),
         ev["series"]["REP"].rename("ret_neto").to_frame().assign(bloque="REP")]
    )
    df_ser.index.name = "date"
    df_ser.to_csv(carpeta / "SERIES_DESC_REP.csv.gz", compression={"method": "gzip", "mtime": 0})
    (carpeta / "RESULTADO.json").write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return resultado
