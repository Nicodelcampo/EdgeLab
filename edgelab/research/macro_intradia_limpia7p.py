"""Campaña formal de edge puro: `Macro → Intradía (limpia_7p)`.

Regla congelada de 7 patas intradía disjuntas (`< 16:40 ET`, 1 micro/pata, largo `+1`,
stop barra-a-barra M1 conservador de `$150 USD` por pata) sobre `RTY/NQ/YM/ES`.
Evalúa `DESC` y realiza **una única lectura confirmatoria en `REP`** (`holdout.a5_bloque == "REP"`,
`< 2026-10-01`) reservada y resuelta en `LibroLord`. Nunca lee `EMBARGO`, `HOLDOUT` ni `TERMINAL`.

K68: intrasesión — toda operación abre y cierra dentro de una única sesión CME (< 16:40 ET)
sin cruzar el empalme de roll nocturno de las series M1_nonadj_utc.
"""
from __future__ import annotations

import gc
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab import costos, holdout
from edgelab.funnel.libro_lord import LibroLord
from edgelab.research import macro_a_intradia as MI
from edgelab.research.puerta_corrida import _esta_en_registro_global
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques

ROOT = Path(__file__).resolve().parents[2]

SIMBOLO_MICRO: dict[str, tuple[str, float]] = {
    "ES": ("MES", 5.0),
    "NQ": ("MNQ", 2.0),
    "YM": ("MYM", 0.5),
    "RTY": ("M2K", 5.0),
}

SLOTS_LIMPIA_7P: dict[str, tuple[str, str]] = {
    "GLOBEX_NIGHT": ("18:05", "03:00"),
    "LONDON": ("03:00", "08:20"),
    "RTH_OPEN": ("09:30", "12:00"),
    "RTH_CLOSE": ("14:00", "15:55"),
    "RTH_FULL": ("09:30", "15:55"),
}

PATAS_LIMPIA_7P: dict[str, list[tuple[str, str, str]]] = {
    "RTY": [
        ("F4_FOMC_RTY__GLOBEX", "GLOBEX_NIGHT", "FOMC"),
        ("F6_VIX_RTY__LONDON", "LONDON", "VIX"),
        ("F1_IBS10_RTY__RTH_CLOSE", "RTH_CLOSE", "IBS10"),
    ],
    "NQ": [
        ("F4_FOMC_NQ__GLOBEX", "GLOBEX_NIGHT", "FOMC"),
    ],
    "YM": [
        ("F4_FOMC_YM__RTH_OPEN", "RTH_OPEN", "FOMC"),
        ("F1_IBS10_YM__RTH_CLOSE", "RTH_CLOSE", "IBS10"),
    ],
    "ES": [
        ("F4_FOMC_ES__GLOBEX", "GLOBEX_NIGHT", "FOMC"),
    ],
}


def _hhmm_smin(hhmm: str) -> int:
    hh, mm = hhmm.split(":")
    m = int(hh) * 60 + int(mm)
    return m - 24 * 60 if m >= 18 * 60 else m


def simular_todas_sesiones_pata(
    df_ses: pd.DataFrame,
    ventana: str,
    costo_base_pts: float,
    valor_punto_usd: float,
    stop_usd: float = 150.0,
) -> tuple[pd.Series, pd.Series]:
    """Calcula el P&L neto en USD (1× y 2× costo) para TODAS las sesiones de `ventana` (permite placebo exacto).

    Fill conservador al stop: si la excursión adversa intradía toca `stop_usd - c_usd`, cierra en `-stop_usd`.
    """
    ini_s, fin_s = SLOTS_LIMPIA_7P[ventana]
    smi, smf = _hhmm_smin(ini_s), _hhmm_smin(fin_s)
    sub = df_ses[(df_ses["ses_min"] >= smi) & (df_ses["ses_min"] <= smf)]
    if sub.empty:
        return pd.Series(dtype=float), pd.Series(dtype=float)

    c1_usd = costo_base_pts * valor_punto_usd
    c2_usd = 2.0 * c1_usd
    p1_map: dict[int, float] = {}
    p2_map: dict[int, float] = {}

    for ses, g in sub.groupby("sesion", sort=True):
        if len(g) < 5:
            continue
        s_int = int(ses)
        op = float(g["open"].iloc[0])
        cl_fin = float(g["close"].iloc[-1])
        lows = g["low"].to_numpy(dtype=np.float64)
        adv_usd = (op - lows) * valor_punto_usd

        # Costo 1x
        raw1 = (cl_fin - op) * valor_punto_usd - c1_usd
        hit1 = bool((adv_usd >= max(10.0, stop_usd - c1_usd)).any())
        p1_map[s_int] = -stop_usd if hit1 else raw1

        # Costo 2x (estrés)
        raw2 = (cl_fin - op) * valor_punto_usd - c2_usd
        hit2 = bool((adv_usd >= max(10.0, stop_usd - c2_usd)).any())
        p2_map[s_int] = -stop_usd if hit2 else raw2

    return pd.Series(p1_map, dtype=float).sort_index(), pd.Series(p2_map, dtype=float).sort_index()


def _cargar_vix_diario(m1_dir: Path) -> pd.Series:
    df = pd.read_parquet(m1_dir / "cboe_volatility_daily.parquet", columns=["vix_prev_close"])
    d = pd.DatetimeIndex(pd.to_datetime(df.index))
    if d.tz is not None:
        d = d.tz_convert("UTC").tz_localize(None)
    s_int = (d.year * 10000 + d.month * 100 + d.day).to_numpy(dtype=np.int64)
    ser = pd.Series(df["vix_prev_close"].to_numpy(dtype=np.float64), index=s_int).sort_index()
    ser = ser[ser.index < 20261001]
    return ser[~ser.index.duplicated(keep="last")]


def _cargar_fomc_fechas(m1_dir: Path) -> set[int]:
    df = pd.read_parquet(m1_dir / "us_market_events_calendar_2006_2026.parquet", columns=["is_fomc_day"])
    d = pd.DatetimeIndex(pd.to_datetime(df.index))
    if d.tz is not None:
        d = d.tz_convert("UTC").tz_localize(None)
    s_int = (d.year * 10000 + d.month * 100 + d.day).to_numpy(dtype=np.int64)
    mask = df["is_fomc_day"].fillna(False).astype(bool).to_numpy() & (s_int < 20261001)
    return set(int(x) for x in s_int[mask])


def evaluar_bloques_desde_patas(
    sesiones_por_bloque: dict[str, list[int]],
    all_p1: dict[str, pd.Series],
    all_p2: dict[str, pd.Series],
    act_mask: dict[str, dict[int, bool]],
    *,
    stop_usd: float = 150.0,
    reps_placebo: int = 400,
    semilla: int = 20261220,
) -> dict[str, Any]:
    """Evalúa métricas de edge puro y placebo de fechas permutadas para `DESC` y `REP`."""
    rng = np.random.default_rng(semilla)
    res_bloques: dict[str, Any] = {}
    series_dict: dict[str, pd.DataFrame] = {}

    for blq in ("DESC", "REP"):
        ses_list = sorted(s for s in sesiones_por_bloque.get(blq, []) if holdout.a5_bloque(int(s)) == blq)
        if len(ses_list) < 30:
            res_bloques[blq] = {"sesiones": int(len(ses_list)), "error": "muestra insuficiente"}
            series_dict[blq] = pd.DataFrame(columns=["pnl_1x_usd", "pnl_2x_usd", "n_patas_activas"])
            continue

        idx_ses = pd.Index(ses_list, dtype=np.int64)
        idx_dt = pd.to_datetime(idx_ses.astype(str), format="%Y%m%d")

        df_p1 = pd.DataFrame(0.0, index=idx_ses, columns=list(all_p1.keys()))
        df_p2 = pd.DataFrame(0.0, index=idx_ses, columns=list(all_p2.keys()))
        df_act = pd.DataFrame(False, index=idx_ses, columns=list(all_p1.keys()))
        patas_info: dict[str, Any] = {}

        # Para placebo de fechas permutadas preservando cantidad de señales por tipo y estructura entre patas:
        # agrupamos las señales por clave (FOMC, VIX, IBS10) sobre el bloque.
        arr_all1: dict[str, np.ndarray] = {}
        sig_by_leg: dict[str, np.ndarray] = {}

        for leg_id in all_p1:
            s1_full = all_p1[leg_id].reindex(idx_ses)
            s2_full = all_p2[leg_id].reindex(idx_ses)
            ok_data = s1_full.notna().to_numpy()
            sig_arr = np.array([bool(act_mask[leg_id].get(int(s), False)) for s in ses_list], dtype=bool) & ok_data
            p1_arr = np.where(sig_arr, s1_full.fillna(0.0).to_numpy(dtype=np.float64), 0.0)
            p2_arr = np.where(sig_arr, s2_full.fillna(0.0).to_numpy(dtype=np.float64), 0.0)
            df_p1[leg_id] = p1_arr
            df_p2[leg_id] = p2_arr
            df_act[leg_id] = sig_arr
            arr_all1[leg_id] = s1_full.fillna(0.0).to_numpy(dtype=np.float64)
            sig_by_leg[leg_id] = sig_arr

            ops_l = int(sig_arr.sum())
            if ops_l > 0:
                tr1 = p1_arr[sig_arr]
                tr2 = p2_arr[sig_arr]
                patas_info[leg_id] = {
                    "ops": ops_l,
                    "neto_usd_sum": round(float(tr1.sum()), 2),
                    "neto_usd_op": round(float(tr1.mean()), 2),
                    "R_op": round(float(tr1.mean() / stop_usd), 4),
                    "neto_2x_usd_op": round(float(tr2.mean()), 2),
                    "acierto": round(float((tr1 > 0.0).mean()), 3),
                }
            else:
                patas_info[leg_id] = {"ops": 0, "neto_usd_sum": 0.0, "neto_usd_op": 0.0, "R_op": 0.0, "neto_2x_usd_op": 0.0, "acierto": 0.0}

        s1 = pd.Series(df_p1.sum(axis=1).to_numpy(dtype=np.float64), index=idx_dt, name="pnl_1x_usd")
        s2 = pd.Series(df_p2.sum(axis=1).to_numpy(dtype=np.float64), index=idx_dt, name="pnl_2x_usd")
        n_act = pd.Series(df_act.sum(axis=1).to_numpy(dtype=np.int64), index=idx_dt, name="n_patas_activas")
        series_dict[blq] = pd.concat([s1, s2, n_act], axis=1)

        mm1 = s1.resample("ME").sum()
        # Filtrar meses calendario sin ninguna sesión del bloque (los saltos de A5)
        ses_por_mes = pd.Series(1, index=idx_dt).resample("ME").sum()
        mm1 = mm1[ses_por_mes > 0]

        sd1 = float(s1.std(ddof=1))
        sd2 = float(s2.std(ddof=1))
        sh_d1 = float(s1.mean() / sd1 * math.sqrt(252.0)) if sd1 > 0.0 else 0.0
        sh_d2 = float(s2.mean() / sd2 * math.sqrt(252.0)) if sd2 > 0.0 else 0.0

        m_arr = mm1.to_numpy(dtype=np.float64)
        sh_m, ic90 = sharpe_ic90_bloques(m_arr, reps=500, bloque=min(3, max(1, len(m_arr) // 3)), seed=semilla)
        p_m = float(bootstrap_p_mensual(m_arr, reps=1000, seed=semilla))
        t_m = float(mm1.mean() / mm1.std(ddof=1) * math.sqrt(len(mm1))) if len(mm1) > 1 and mm1.std(ddof=1) > 0 else 0.0

        eq = s1.cumsum()
        mdd_usd = float((eq - eq.cummax()).min())
        ops_tot = int(n_act.sum())
        dias_act = int((n_act > 0).sum())
        r_medio = float(s1.sum() / (ops_tot * stop_usd)) if ops_tot > 0 else 0.0
        acierto_dia = float((s1[n_act > 0] > 0.0).mean()) if dias_act > 0 else 0.0

        # Placebo: permutación de fechas por pata (independiente de la fecha real de la señal), B = reps_placebo
        obs_tot = float(s1.sum())
        leg_ids = list(all_p1.keys())
        n_len = len(ses_list)
        pl_totals = np.zeros(reps_placebo, dtype=np.float64)
        for b in range(reps_placebo):
            tot_b = 0.0
            for leg_id in leg_ids:
                k_leg = int(sig_by_leg[leg_id].sum())
                if k_leg == 0:
                    continue
                valid_pos = np.flatnonzero(all_p1[leg_id].reindex(idx_ses).notna().to_numpy())
                if len(valid_pos) < k_leg:
                    continue
                pick = rng.choice(valid_pos, size=k_leg, replace=False)
                tot_b += float(arr_all1[leg_id][pick].sum())
            pl_totals[b] = tot_b
        p_pl = float((1 + int(np.sum(pl_totals >= obs_tot))) / (reps_placebo + 1))

        por_anio = {str(yr): round(float(grp.sum()), 2) for yr, grp in s1.groupby(s1.index.year)}
        res_bloques[blq] = {
            "sesiones": int(n_len),
            "meses": int(len(mm1)),
            "dias_activos": dias_act,
            "ops_totales": ops_tot,
            "neto_usd_sum": round(obs_tot, 2),
            "neto_2x_usd_sum": round(float(s2.sum()), 2),
            "neto_usd_dia_activo": round(float(s1[n_act > 0].mean()), 2) if dias_act > 0 else 0.0,
            "neto_usd_op": round(float(s1.sum() / ops_tot), 2) if ops_tot > 0 else 0.0,
            "R_medio_op": round(r_medio, 4),
            "R_total": round(float(s1.sum() / stop_usd), 2),
            "acierto_dia_activo": round(acierto_dia, 3),
            "mdd_usd": round(mdd_usd, 2),
            "sharpe_d_1x": round(sh_d1, 3),
            "sharpe_d_2x": round(sh_d2, 3),
            "sharpe_m": round(float(sh_m), 3),
            "ic90_m": [round(float(ic90[0]), 2), round(float(ic90[1]), 2)],
            "t_mes": round(t_m, 2),
            "p_mes": round(p_m, 4),
            "placebo_media_usd": round(float(np.mean(pl_totals)), 2),
            "p_placebo": round(p_pl, 4),
            "por_anio_usd": por_anio,
            "patas": patas_info,
        }

    return {"bloques": res_bloques, "series": series_dict}


def ejecutar_campana(
    camp_id: str = "macro_intradia_limpia7p_20261220",
    familia: str = "MACRO_INTRADIA_LIMPIA7P",
    root: Path | None = None,
    data_root: Path | None = None,
    stop_usd: float = 150.0,
    reps_placebo: int = 400,
    semilla: int = 20261220,
) -> dict[str, Any]:
    """Ejecuta la lectura confirmatoria única en `REP` con `LibroLord` y K51."""
    base = Path(root) if root is not None else ROOT
    droot = Path(data_root) if data_root is not None else base
    m1_dir = droot / "data" / "m1nt8"
    carpeta = base / "docs" / "research" / camp_id
    prereg = carpeta / "PREREGISTRO.md"
    if not _esta_en_registro_global(prereg, base):
        raise SystemExit(f"K51: {camp_id} no está contada en el registro global; no se abre REP")

    vix_prev = _cargar_vix_diario(m1_dir)
    vix_ma20 = vix_prev.rolling(20, min_periods=15).mean()
    fomc_days = _cargar_fomc_fechas(m1_dir)

    all_p1: dict[str, pd.Series] = {}
    all_p2: dict[str, pd.Series] = {}
    act_mask: dict[str, dict[int, bool]] = {}
    ses_por_sym: dict[str, dict[str, set[int]]] = {}

    # Reserva idempotente en LibroLord ANTES de abrir REP
    lord = LibroLord(base / "docs" / "research" / "LIBRO_LORD.json", alfa=0.05)
    reserva = lord.reservar(familia, camp_id, etiqueta=f"REP confirmatorio {camp_id}")

    for sym, legs in PATAS_LIMPIA_7P.items():
        contrato, mult = SIMBOLO_MICRO[sym]
        c_base = float(costos.friccion_rt_puntos(contrato, "base"))
        fp = m1_dir / f"{sym}_M1_nonadj_utc.parquet"
        df = pd.read_parquet(fp, columns=["open", "high", "low", "close"])
        df.index = pd.to_datetime(df.index)
        if df.index.tz is None:
            df.index = df.index.tz_localize("UTC")
        df = df[df.index < pd.Timestamp("2026-10-01", tz="UTC")].sort_index()
        idx_ny = df.index.tz_convert("America/New_York")
        mins = (idx_ny.hour * 60 + idx_ny.minute).to_numpy(dtype=np.int32)
        ses_min = np.where(mins >= 18 * 60, mins - 24 * 60, mins)
        sesion_arr = MI.asignar_sesion_cme(idx_ny)
        valido = ses_min < (16 * 60 + 40)

        u_ses = np.unique(sesion_arr[valido])
        d_set = {int(s) for s in u_ses if holdout.a5_bloque(int(s)) == "DESC"}
        r_set = {int(s) for s in u_ses if holdout.a5_bloque(int(s)) == "REP"}
        ses_por_sym[sym] = {"DESC": d_set, "REP": r_set}
        keep_set = d_set | r_set

        ok = valido & np.isin(sesion_arr, list(keep_set))
        df_ses = pd.DataFrame(
            {
                "sesion": sesion_arr[ok],
                "ses_min": ses_min[ok],
                "open": df["open"].to_numpy(dtype=np.float64)[ok],
                "high": df["high"].to_numpy(dtype=np.float64)[ok],
                "low": df["low"].to_numpy(dtype=np.float64)[ok],
                "close": df["close"].to_numpy(dtype=np.float64)[ok],
            }
        )
        del df
        gc.collect()

        # IBS lag-1 estricto dentro de cada bloque (sin cruzar fronteras A5)
        rth = df_ses[(df_ses["ses_min"] >= 9 * 60 + 30) & (df_ses["ses_min"] <= 15 * 60 + 55)]
        diario = rth.groupby("sesion", sort=True).agg(
            high_px=("high", "max"), low_px=("low", "min"), close_px=("close", "last")
        )
        ibs_raw = (diario["close_px"] - diario["low_px"]) / (diario["high_px"] - diario["low_px"]).replace(0.0, np.nan)
        ibs_prev = ibs_raw.shift(1)
        bloques_d = np.array([holdout.a5_bloque(int(s)) for s in diario.index])
        cruce = np.concatenate([[True], bloques_d[1:] != bloques_d[:-1]])
        ibs_prev = ibs_prev.mask(cruce, np.nan)

        ses_all = diario.index.to_numpy(dtype=np.int64)
        v_p = vix_prev.reindex(ses_all).to_numpy()
        v_m = vix_ma20.reindex(ses_all).to_numpy()
        sig_maps = {
            "FOMC": {int(s): True for s in ses_all if int(s) in fomc_days},
            "VIX": {int(s): True for s, vp, vm in zip(ses_all, v_p, v_m) if np.isfinite(vp) and np.isfinite(vm) and vp > 1.15 * vm},
            "IBS10": {int(s): True for s, iv in zip(ses_all, ibs_prev.to_numpy()) if np.isfinite(iv) and iv < 0.10},
        }

        for leg_id, vn, sig_key in legs:
            s1_all, s2_all = simular_todas_sesiones_pata(df_ses, vn, c_base, mult, stop_usd=stop_usd)
            all_p1[leg_id] = s1_all
            all_p2[leg_id] = s2_all
            act_mask[leg_id] = sig_maps[sig_key]

        del df_ses
        gc.collect()

    sesiones_por_bloque = {
        "DESC": sorted(ses_por_sym["RTY"]["DESC"]),
        "REP": sorted(ses_por_sym["RTY"]["REP"]),
    }
    ev = evaluar_bloques_desde_patas(
        sesiones_por_bloque,
        all_p1,
        all_p2,
        act_mask,
        stop_usd=stop_usd,
        reps_placebo=reps_placebo,
        semilla=semilla,
    )
    rep_stats = ev["bloques"]["REP"]
    p_rep = float(rep_stats.get("p_mes", 1.0))
    dec = lord.resolver(familia, camp_id, [("LIMPIA_7P_STOP150", p_rep)])

    if dec.get("rechazo") or dec.get("rechazos"):
        veredicto = "CONFIRMA_REP"
    elif rep_stats.get("sharpe_d_1x", 0.0) > 0.0 and rep_stats.get("sharpe_d_2x", 0.0) > 0.0 and p_rep <= 0.15:
        veredicto = "PISTA_VIVA_REP_SIN_POTENCIA"
    else:
        veredicto = "NO_CONFIRMA_REP"

    resultado = {
        "campaign_id": camp_id,
        "familia": familia,
        "stop_usd_por_pata": stop_usd,
        "patas": list(all_p1.keys()),
        "veredicto": veredicto,
        "libro_lord_reserva": reserva,
        "libro_lord_decision": dec,
        "DESC": ev["bloques"]["DESC"],
        "REP": rep_stats,
    }
    df_ser = pd.concat(
        [
            ev["series"]["DESC"].assign(bloque="DESC"),
            ev["series"]["REP"].assign(bloque="REP"),
        ]
    )
    df_ser.index.name = "date"
    carpeta.mkdir(parents=True, exist_ok=True)
    df_ser.to_csv(carpeta / "SERIES_DESC_REP.csv.gz", compression={"method": "gzip", "mtime": 0})
    (carpeta / "RESULTADO.json").write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return resultado
