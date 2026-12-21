"""Frente Macro → Intradía Prop: descompone ventajas macro/swing en sub-ventanas intradía.

Permite evaluar en qué franja horaria (< 16:40 ET, flat antes del cierre diario de props)
se concentra la expectativa neta y la excursión adversa intradía (MAE) de una señal
macro/swing calculada de forma estrictamente causal antes del inicio de cada sesión CME.

K68: intrasesión — toda operación abre y cierra dentro de una única sesión CME (< 16:40 ET)
sin cruzar el empalme de roll nocturno de las series M1_nonadj_utc.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

from edgelab import holdout
from edgelab.sdk.stats import bootstrap_p_mensual

VENTANAS_CME_NY: dict[str, tuple[str, str]] = {
    "GLOBEX_NIGHT": ("18:05", "03:00"),
    "LONDON": ("03:00", "08:20"),
    "PRE_US": ("08:20", "09:30"),
    "RTH_OPEN": ("09:30", "12:00"),
    "RTH_MID": ("12:00", "14:00"),
    "RTH_CLOSE": ("14:00", "15:55"),
    "RTH_FULL": ("09:30", "15:55"),
    "BOND_NY": ("08:20", "15:00"),
    "PRE_FOMC_NY": ("08:30", "13:55"),
}

PLANES_LUCIDFLEX: dict[str, dict[str, float]] = {
    "LUCID_FLEX_50K": {
        "piso_eod_usd": 2000.0,
        "objetivo_usd": 3000.0,
        "min_dias_positivos": 5,
        "min_dia_usd": 150.0,
        "precio_eval_usd": 135.0,
        "reparto": 0.90,
        "retiro_min_usd": 500.0,
        "retiro_cap_usd": 2000.0,
    },
    "LUCID_FLEX_150K": {
        "piso_eod_usd": 4500.0,
        "objetivo_usd": 9000.0,
        "min_dias_positivos": 5,
        "min_dia_usd": 250.0,
        "precio_eval_usd": 360.0,
        "reparto": 0.90,
        "retiro_min_usd": 500.0,
        "retiro_cap_usd": 3000.0,
    },
}


def _hhmm_a_min(hhmm: str) -> int:
    hh, mm = hhmm.split(":")
    return int(hh) * 60 + int(mm)


def asignar_sesion_cme(idx_ny: pd.DatetimeIndex) -> np.ndarray:
    """Asigna fecha de sesión CME (int `AAAAMMDD`): barras >= 18:00 ET pasan al próximo día hábil."""
    minutos = idx_ny.hour * 60 + idx_ny.minute
    base = pd.DatetimeIndex(idx_ny.normalize().tz_localize(None))
    # Domingo (6) o lunes-jueves desde las 18:00 ET -> siguiente fecha calendario (luego domingo/sábado avanzan a lunes)
    shift_days = np.where(minutos >= 18 * 60, 1, 0)
    fechas = base + pd.to_timedelta(shift_days, unit="D")
    wd = fechas.dayofweek
    weekend_add = np.where(wd == 5, 2, np.where(wd == 6, 1, 0))
    fechas = fechas + pd.to_timedelta(weekend_add, unit="D")
    return (fechas.year * 10000 + fechas.month * 100 + fechas.day).astype(np.int64)


def recortar_sesion_ventana(
    df_m1_ny: pd.DataFrame,
    ventanas: dict[str, tuple[str, str]] | None = None,
) -> pd.DataFrame:
    """Extrae `(sesion, ventana, open_px, close_px, high_px, low_px, n_bars)` desde barras M1.

    Si el índice no tiene zona horaria, se interpreta como UTC y se convierte a `America/New_York`.
    """
    cfg = ventanas if ventanas is not None else VENTANAS_CME_NY
    if df_m1_ny.empty:
        return pd.DataFrame(columns=["sesion", "ventana", "open_px", "close_px", "high_px", "low_px", "n_bars"])

    df = df_m1_ny
    idx = df.index
    if not isinstance(idx, pd.DatetimeIndex):
        raise ValueError("df_m1_ny debe tener DatetimeIndex")
    if idx.tz is None:
        idx_ny = idx.tz_localize("UTC").tz_convert("America/New_York")
    else:
        idx_ny = idx.tz_convert("America/New_York")

    # Reloj de sesión desplazado: [18:00..23:59] -> [-360..-1], [00:00..17:59] -> [0..1079]
    mins = (idx_ny.hour * 60 + idx_ny.minute).to_numpy(dtype=np.int32)
    ses_min = np.where(mins >= 18 * 60, mins - 24 * 60, mins)
    sesion_arr = asignar_sesion_cme(idx_ny)

    # Recortar estrictamente fuera de la pausa/flat diario 16:40..17:59 ET
    valido = ses_min < (16 * 60 + 40)
    if not valido.any():
        return pd.DataFrame(columns=["sesion", "ventana", "open_px", "close_px", "high_px", "low_px", "n_bars"])

    work = pd.DataFrame(
        {
            "sesion": sesion_arr[valido],
            "ses_min": ses_min[valido],
            "open": df["open"].to_numpy(dtype=np.float64)[valido],
            "high": df["high"].to_numpy(dtype=np.float64)[valido],
            "low": df["low"].to_numpy(dtype=np.float64)[valido],
            "close": df["close"].to_numpy(dtype=np.float64)[valido],
        }
    )

    partes: list[pd.DataFrame] = []
    for nombre, (ini_s, fin_s) in cfg.items():
        mi = _hhmm_a_min(ini_s)
        mf = _hhmm_a_min(fin_s)
        smi = mi - 24 * 60 if mi >= 18 * 60 else mi
        smf = mf - 24 * 60 if mf >= 18 * 60 else mf
        if smf <= smi:
            raise ValueError(f"ventana inválida o cruza 18:00 ET: {nombre} ({ini_s}..{fin_s})")
        mask = (work["ses_min"] >= smi) & (work["ses_min"] <= smf)
        sub = work.loc[mask]
        if sub.empty:
            continue
        grp = sub.groupby("sesion", sort=True).agg(
            open_px=("open", "first"),
            close_px=("close", "last"),
            high_px=("high", "max"),
            low_px=("low", "min"),
            n_bars=("open", "count"),
        )
        grp = grp.reset_index()
        grp.insert(1, "ventana", nombre)
        partes.append(grp)

    if not partes:
        return pd.DataFrame(columns=["sesion", "ventana", "open_px", "close_px", "high_px", "low_px", "n_bars"])
    return pd.concat(partes, ignore_index=True)


def _epoca_tramo(ses: np.ndarray) -> dict[str, np.ndarray]:
    y = ses // 10000
    return {
        "2006-2014": y <= 2014,
        "2015-2021": (y >= 2015) & (y <= 2021),
        "2022-2026": y >= 2022,
    }


def _sharpe_mensual(m: np.ndarray) -> float:
    if len(m) < 2:
        return 0.0
    sd = float(np.std(m, ddof=1))
    if sd <= 0.0:
        return 0.0
    return round(float(np.mean(m)) / sd * math.sqrt(12.0), 3)


def evaluar_descomposicion(
    resumen_ventanas: pd.DataFrame,
    senales: pd.Series,
    costo_base_pts: float,
    costo_adv_pts: float,
    valor_punto_usd: float,
    semilla: int = 20261220,
    min_bars: int = 5,
    reps_placebo: int = 400,
) -> dict[str, Any]:
    """Evalúa cada ventana de `resumen_ventanas` estrictamente en `DESC` (`a5_bloque == 'DESC'`).

    `senales` debe estar indexada por `sesion` (int `AAAAMMDD`) con valores en `{-1, 0, +1}`,
    calculados de forma estrictamente causal antes del inicio de cada sesión.
    """
    if resumen_ventanas.empty or senales.empty:
        return {"ventanas": {}, "sesiones_desc": 0, "mejor_ventana": None}

    sen = senales.copy()
    sen.index = sen.index.astype(np.int64)
    sen = sen[~sen.index.duplicated(keep="last")]

    rv = resumen_ventanas.copy()
    rv["sesion"] = rv["sesion"].astype(np.int64)
    # Filtro estricto DESC (cero REP, EMBARGO, HOLDOUT, TERMINAL)
    bloques = {int(s): holdout.a5_bloque(int(s)) for s in rv["sesion"].unique()}
    rv = rv[rv["sesion"].map(bloques) == "DESC"]
    if rv.empty:
        return {"ventanas": {}, "sesiones_desc": 0, "mejor_ventana": None}

    rng = np.random.default_rng(semilla)
    ses_desc_total = int(rv["sesion"].nunique())
    out_ventanas: dict[str, Any] = {}

    for nombre, df_v in rv.groupby("ventana", sort=True):
        df_v = df_v[df_v["n_bars"] >= min_bars].copy()
        if df_v.empty:
            continue
        df_v["lado"] = df_v["sesion"].map(sen).fillna(0.0).astype(float)
        ev = df_v[df_v["lado"] != 0.0].copy()
        nada = df_v[df_v["lado"] == 0.0].copy()
        if len(ev) < 10:
            continue

        meses_desc = np.unique((df_v["sesion"].to_numpy(dtype=np.int64) // 100))
        n_meses = max(len(meses_desc), 1)

        lado = ev["lado"].to_numpy(dtype=np.float64)
        op = ev["open_px"].to_numpy(dtype=np.float64)
        cl = ev["close_px"].to_numpy(dtype=np.float64)
        hi = ev["high_px"].to_numpy(dtype=np.float64)
        lo = ev["low_px"].to_numpy(dtype=np.float64)
        ses = ev["sesion"].to_numpy(dtype=np.int64)

        bruto_pts = lado * (cl - op)
        pos_op = op > 0.0
        bruto_pb = np.zeros_like(bruto_pts)
        costo_pb_arr = np.zeros_like(bruto_pts)
        neto_pts = bruto_pts - costo_base_pts
        neto_adv_pts = bruto_pts - costo_adv_pts
        neto_pb = np.zeros_like(bruto_pts)
        neto_adv_pb = np.zeros_like(bruto_pts)
        np.divide(bruto_pts * 1e4, op, out=bruto_pb, where=pos_op)
        np.divide(np.full_like(op, costo_base_pts * 1e4), op, out=costo_pb_arr, where=pos_op)
        np.divide(neto_pts * 1e4, op, out=neto_pb, where=pos_op)
        np.divide(neto_adv_pts * 1e4, op, out=neto_adv_pb, where=pos_op)
        neto_usd = neto_pts * valor_punto_usd

        # MAE intradía real en USD (incluye costo base para reflejar excursión de cuenta)
        mae_pts = np.where(lado > 0.0, np.maximum(0.0, op - lo), np.maximum(0.0, hi - op)) + costo_base_pts
        mae_usd = mae_pts * valor_punto_usd

        # Agregado mensual (en pb netos y USD netos) sobre todos los meses DESC de esa ventana
        ev_mes = ses // 100
        s_mes_pb = pd.Series(neto_pb).groupby(ev_mes).sum().reindex(meses_desc).fillna(0.0).to_numpy(dtype=np.float64)
        s_mes_usd = pd.Series(neto_usd).groupby(ev_mes).sum().reindex(meses_desc).fillna(0.0).to_numpy(dtype=np.float64)
        p_mes = float(bootstrap_p_mensual(s_mes_pb, reps=1000, seed=semilla))
        sh_mes = _sharpe_mensual(s_mes_pb)

        # Placebo pareado con el signo dominante de la estrategia sobre días NADA
        signo_dom = 1.0 if float(np.mean(lado)) >= 0.0 else -1.0
        placebo_pb = 0.0
        p_placebo = 1.0
        if len(nada) >= 10:
            nada_op = nada["open_px"].to_numpy(dtype=np.float64)
            nada_cl = nada["close_px"].to_numpy(dtype=np.float64)
            nada_bruto_pb = np.where(nada_op > 0.0, signo_dom * (nada_cl - nada_op) / nada_op * 1e4, 0.0)
            nada_neto_pb = nada_bruto_pb - np.where(nada_op > 0.0, costo_base_pts / nada_op * 1e4, 0.0)
            placebo_pb = float(np.mean(nada_neto_pb))
            obs = float(np.mean(neto_pb))
            reemplazo = len(ev) > len(nada_neto_pb)
            sorteos = np.empty(reps_placebo, dtype=np.float64)
            for i in range(reps_placebo):
                idx_s = rng.choice(len(nada_neto_pb), size=len(ev), replace=reemplazo)
                sorteos[i] = float(np.mean(nada_neto_pb[idx_s]))
            p_placebo = float((1 + int(np.sum(sorteos >= obs))) / (reps_placebo + 1))

        # Desglose por época
        epocas: dict[str, Any] = {}
        for ep_nom, ep_mask in _epoca_tramo(ses).items():
            if int(ep_mask.sum()) >= 5:
                epocas[ep_nom] = {
                    "ops": int(ep_mask.sum()),
                    "bruto_pb": round(float(np.mean(bruto_pb[ep_mask])), 3),
                    "neto_pb": round(float(np.mean(neto_pb[ep_mask])), 3),
                }

        b_mean = float(np.mean(bruto_pb))
        c_mean = float(np.mean(costo_pb_arr))
        ratio_bc = round(b_mean / c_mean, 3) if c_mean > 0.0 else 0.0
        n_adv_mean = float(np.mean(neto_adv_pb))
        ep22_pos = epocas.get("2022-2026", {}).get("neto_pb", 0.0) > 0.0
        pasa_tamiz = bool(b_mean >= 2.0 * c_mean and n_adv_mean > 0.0 and p_placebo <= 0.10 and ep22_pos)

        out_ventanas[str(nombre)] = {
            "ops": int(len(ev)),
            "meses_desc": int(n_meses),
            "ops_mes": round(len(ev) / n_meses, 2),
            "bruto_pb": round(b_mean, 3),
            "costo_pb": round(c_mean, 3),
            "neto_pb": round(float(np.mean(neto_pb)), 3),
            "neto_adv_pb": round(n_adv_mean, 3),
            "neto_usd_op": round(float(np.mean(neto_usd)), 2),
            "neto_usd_mes": round(float(np.mean(s_mes_usd)), 2),
            "ratio_bruto_costo": ratio_bc,
            "sharpe_mensual": sh_mes,
            "p_mensual": round(p_mes, 4),
            "placebo_pb": round(placebo_pb, 3),
            "p_placebo": round(p_placebo, 4),
            "acierto": round(float(np.mean(neto_pts > 0.0)), 3),
            "mae_p95_usd": round(float(np.percentile(mae_usd, 95)), 2),
            "mae_max_usd": round(float(np.max(mae_usd)), 2),
            "por_epoca": epocas,
            "pasa_tamiz_desc": pasa_tamiz,
        }

    mejor = max(out_ventanas.items(), key=lambda kv: (kv[1]["pasa_tamiz_desc"], kv[1]["sharpe_mensual"]))[0] if out_ventanas else None
    return {
        "ventanas": out_ventanas,
        "sesiones_desc": ses_desc_total,
        "mejor_ventana": mejor,
    }


def _recorrer_caminos_lucid(
    pnl_diario: np.ndarray,
    mae_diario: np.ndarray,
    piso_eod_usd: float,
    objetivo_usd: float,
    min_dias_positivos: int,
    min_dia_usd: float,
    precio_eval_usd: float,
    reparto: float,
    retiro_min_usd: float,
    retiro_cap_usd: float,
    reps: int,
    bloque: int,
    max_dias: int,
    rng: np.random.Generator,
) -> dict[str, Any]:
    n = len(pnl_diario)
    n_bloques = max(1, (max_dias + bloque - 1) // bloque)
    pasa_eval = 0
    cobra_12m = 0
    quiebra_mae = 0
    quiebra_eod = 0
    netos: list[float] = []

    for _ in range(reps):
        starts = rng.integers(0, max(1, n - bloque + 1), size=n_bloques)
        idxs = np.concatenate([np.arange(s, min(s + bloque, n)) for s in starts])[:max_dias]
        eq = 0.0
        peak = 0.0
        piso = -piso_eod_usd
        fase = "eval"
        dias_pos = 0
        cobrado = 0.0
        vivo = True
        ya_cobro = False

        for i in idxs:
            pnl = float(pnl_diario[i])
            mae = float(mae_diario[i])
            # Control estricto intradía: si la excursión adversa toca el piso EOD, cuenta quemada
            if eq - mae <= piso:
                quiebra_mae += 1
                vivo = False
                break
            eq += pnl
            if eq <= piso:
                quiebra_eod += 1
                vivo = False
                break
            # Actualización EOD trailing con tope en saldo inicial (0.0)
            if eq > peak:
                peak = eq
                piso = min(0.0, peak - piso_eod_usd)
            if pnl >= min_dia_usd:
                dias_pos += 1
            if fase == "eval":
                if eq >= objetivo_usd and dias_pos >= min_dias_positivos:
                    pasa_eval += 1
                    fase = "funded"
                    eq = 0.0
                    peak = 0.0
                    piso = -piso_eod_usd
                    dias_pos = 0
            else:
                if eq >= retiro_min_usd and dias_pos >= min_dias_positivos:
                    bruto_retiro = min(eq * 0.5, retiro_cap_usd)
                    if bruto_retiro >= retiro_min_usd:
                        cobrado += bruto_retiro * reparto
                        eq -= bruto_retiro
                        ya_cobro = True
                        dias_pos = 0
        if ya_cobro:
            cobra_12m += 1
        netos.append(cobrado - precio_eval_usd)

    return {
        "p_pasa_eval": round(pasa_eval / reps, 4),
        "p_cobro_12m": round(cobra_12m / reps, 4),
        "p_quiebra_mae_intradia": round(quiebra_mae / reps, 4),
        "p_quiebra_eod": round(quiebra_eod / reps, 4),
        "neto_medio_12m_usd": round(float(np.mean(netos)), 2),
        "neto_mediana_12m_usd": round(float(np.median(netos)), 2),
        "media_diaria_usd": round(float(np.mean(pnl_diario)), 2),
        "mae_max_usd": round(float(np.max(mae_diario)), 2),
    }


def evaluar_canasta_prop_intradia(
    trayectorias_diarias_usd: pd.DataFrame,
    mae_diario_usd: pd.Series,
    planes: dict[str, dict[str, float]] | None = None,
    reps: int = 2000,
    bloque: int = 10,
    max_dias: int = 252,
    semilla: int = 20261220,
) -> dict[str, Any]:
    """Evalúa una canasta diaria intradía con MAE real contra reglas EOD LucidFlex."""
    cfg_planes = planes if planes is not None else PLANES_LUCIDFLEX
    if trayectorias_diarias_usd.empty:
        return {"planes": {}, "dias": 0}

    pnl = trayectorias_diarias_usd.sum(axis=1).astype(float)
    mae = mae_diario_usd.reindex(pnl.index).fillna(0.0).clip(lower=0.0).astype(float)
    arr_pnl = pnl.to_numpy(dtype=np.float64)
    arr_mae = mae.to_numpy(dtype=np.float64)
    mu = float(np.mean(arr_pnl))

    escenarios = {
        "completa": arr_pnl,
        "contraida_50": arr_pnl - 0.5 * mu,
        "cero": arr_pnl - mu,
    }

    resultados: dict[str, Any] = {}
    for p_nom, p_cfg in cfg_planes.items():
        resultados[p_nom] = {}
        for esc_nom, serie_esc in escenarios.items():
            rng = np.random.default_rng(semilla)
            resultados[p_nom][esc_nom] = _recorrer_caminos_lucid(
                pnl_diario=serie_esc,
                mae_diario=arr_mae,
                piso_eod_usd=float(p_cfg["piso_eod_usd"]),
                objetivo_usd=float(p_cfg["objetivo_usd"]),
                min_dias_positivos=int(p_cfg["min_dias_positivos"]),
                min_dia_usd=float(p_cfg["min_dia_usd"]),
                precio_eval_usd=float(p_cfg["precio_eval_usd"]),
                reparto=float(p_cfg["reparto"]),
                retiro_min_usd=float(p_cfg["retiro_min_usd"]),
                retiro_cap_usd=float(p_cfg["retiro_cap_usd"]),
                reps=reps,
                bloque=bloque,
                max_dias=max_dias,
                rng=rng,
            )

    sd = float(np.std(arr_pnl, ddof=1)) if len(arr_pnl) > 1 else 0.0
    sh = round(mu / sd * math.sqrt(252.0), 3) if sd > 0.0 else 0.0
    return {
        "dias": int(len(arr_pnl)),
        "patas": list(trayectorias_diarias_usd.columns),
        "sharpe_anual_canasta": sh,
        "mae_p95_usd": round(float(np.percentile(arr_mae, 95)), 2),
        "mae_max_usd": round(float(np.max(arr_mae)), 2),
        "planes": resultados,
    }
