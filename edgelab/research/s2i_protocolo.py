"""Protocolo estándar S2I (Swing → Intradía Prop): Compuertas G1..G4 en DESC.

Permite convertir de forma uniforme y fail-closed cualquier señal swing/calendario en
reglas intradía planas antes del corte diario CME (`< 16:40 ET`), midiendo siempre en `R`
homogéneo sobre `ATR20` causal y heredando el universo completo del edge madre (sin podar
activos perdedores mirando `DESC`).

K68: intrasesión — ajusta los empalmes de contrato de `M1_nonadj_utc` mediante
`edgelab.metasimu.roll_nt8.ajustar(..., modo="suma")` antes de segmentar en sesiones CME
(`< 16:40 ET`), evitando saltos artificiales en el tramo nocturno `22:00–23:00 ET`.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab import costos, holdout
from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls
from edgelab.research import macro_a_intradia as MI
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques

VENTANAS_S2I: dict[str, tuple[str, str]] = {
    "GLOBEX_NIGHT": ("18:05", "03:00"),
    "LONDON": ("03:00", "08:20"),
    "RTH_OPEN": ("09:30", "12:00"),
    "RTH_CLOSE": ("12:00", "15:55"),
    "GLOBEX_FULL": ("18:05", "09:30"),
    "RTH_FULL": ("09:30", "15:55"),
    "PRE_FOMC_CME": ("18:05", "13:55"),
    "BOND_NY": ("08:20", "15:00"),
    "CME_FULL": ("18:05", "15:55"),
}


def _hhmm_smin(hhmm: str) -> int:
    hh, mm = hhmm.split(":")
    m = int(hh) * 60 + int(mm)
    return m - 24 * 60 if m >= 18 * 60 else m


def cargar_m1_cme_ajustado(
    sym: str,
    m1_dir: Path,
    solo_bloques: tuple[str, ...] = ("DESC",),
    ajuste_roll: str = "suma",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Carga `{sym}_M1_nonadj_utc.parquet` (< 2026-09-30T21:00Z), ajusta rolls K68 y calcula diario RTH + ATR20 causal.

    Devuelve `(df_ses, diario)`:
      - `df_ses`: barras M1 dentro de la sesión CME (`< 16:40 ET`) filtradas estrictamente a `solo_bloques`.
      - `diario`: tabla indexada por `sesion` (int `AAAAMMDD`) con `open_px, high_px, low_px, close_px, ibs_prev, atr20_prev, bloque`.
    """
    fp = Path(m1_dir) / f"{sym}_M1_nonadj_utc.parquet"
    df = pd.read_parquet(fp, columns=["open", "high", "low", "close"])
    df.index = pd.to_datetime(df.index)
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    # Cortar estrictamente antes de la sesión sellada del 2026-10-01 (abre 2026-09-30 22:00Z)
    df = df[df.index < pd.Timestamp("2026-09-30 21:00:00", tz="UTC")].sort_index()

    if ajuste_roll != "ninguno" and len(df) > 100:
        d_roll = df.rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"})[["o", "h", "l", "c"]]
        rolls = detectar_rolls(d_roll, sym)
        if len(rolls) > 0:
            d_aj = ajustar(d_roll, rolls, modo=ajuste_roll)
            df = pd.DataFrame(
                {
                    "open": d_aj["o"].to_numpy(dtype=np.float64),
                    "high": d_aj["h"].to_numpy(dtype=np.float64),
                    "low": d_aj["l"].to_numpy(dtype=np.float64),
                    "close": d_aj["c"].to_numpy(dtype=np.float64),
                },
                index=df.index,
            )

    idx_ny = df.index.tz_convert("America/New_York")
    mins = (idx_ny.hour * 60 + idx_ny.minute).to_numpy(dtype=np.int32)
    ses_min = np.where(mins >= 18 * 60, mins - 24 * 60, mins)
    sesion_arr = np.asarray(MI.asignar_sesion_cme(idx_ny), dtype=np.int64)
    valido = ses_min < (16 * 60 + 40)

    # Construir tabla diaria RTH sobre todas las sesiones < 2026-10-01 ANTES de filtrar bloques
    # pero enmascarando shifts al cruzar fronteras A5 (estrictamente causal y sin fuga entre bloques)
    rth_ok = valido & (ses_min >= 9 * 60 + 30) & (ses_min <= 15 * 60 + 55)
    df_rth = pd.DataFrame(
        {
            "sesion": sesion_arr[rth_ok],
            "open": df["open"].to_numpy(dtype=np.float64)[rth_ok],
            "high": df["high"].to_numpy(dtype=np.float64)[rth_ok],
            "low": df["low"].to_numpy(dtype=np.float64)[rth_ok],
            "close": df["close"].to_numpy(dtype=np.float64)[rth_ok],
        }
    )
    diario = df_rth.groupby("sesion", sort=True).agg(
        open_px=("open", "first"),
        high_px=("high", "max"),
        low_px=("low", "min"),
        close_px=("close", "last"),
    )
    blq_arr = np.array([holdout.a5_bloque(int(s)) for s in diario.index])
    diario["bloque"] = blq_arr
    # Rango diario RTH y ATR20 lag-1 (causal); IBS lag-1 sin cruzar fronteras A5
    rng_d = (diario["high_px"] - diario["low_px"]).replace(0.0, np.nan)
    diario["atr20_prev"] = rng_d.rolling(20, min_periods=10).mean().shift(1)
    ibs_raw = (diario["close_px"] - diario["low_px"]) / rng_d
    diario["ibs_prev"] = ibs_raw.shift(1)
    cruce = np.concatenate([[True], blq_arr[1:] != blq_arr[:-1]])
    diario.loc[cruce, "ibs_prev"] = np.nan

    keep_blqs = set(solo_bloques)
    keep_ses = set(int(s) for s, b in zip(diario.index, blq_arr) if b in keep_blqs)
    diario = diario[diario["bloque"].isin(keep_blqs)].copy()

    ok = valido & np.isin(sesion_arr, list(keep_ses))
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
    return df_ses, diario


def evaluar_ventana_m1_atr(
    df_ses: pd.DataFrame,
    ventana: str,
    atr_por_ses: pd.Series,
    costo_base_pts: float,
    *,
    stop_atr: float | None = 1.5,
    entrada_lim_atr: float | None = None,
    salida_ff1_corte_min: int | None = None,
    lado: float = 1.0,
) -> pd.DataFrame:
    """Evalúa barra-a-barra M1 todas las sesiones de `ventana` en unidades homogéneas `R`.

    - Si `stop_atr` es float: `riesgo = stop_atr * atr` y stop conservador barra-a-barra.
    - Si `stop_atr` es None: `riesgo = atr` (unidad de riesgo = 1 ATR20) sin stop intradía.
    - Si `entrada_lim_atr` es float > 0: orden límite a `open - lado * entrada_lim_atr * atr`
      dentro de la ventana (si no llena, la sesión queda `llenada=False`).
    - Si `salida_ff1_corte_min` (ej. `15*60+25`) está activo: si a ese minuto el P&L acumulado
      de la operación es `< 0`, cierra en ese minuto; si es `>= 0`, sostiene hasta el fin de la ventana.
    """
    ini_s, fin_s = VENTANAS_S2I[ventana]
    smi, smf = _hhmm_smin(ini_s), _hhmm_smin(fin_s)
    sub = df_ses[(df_ses["ses_min"] >= smi) & (df_ses["ses_min"] <= smf)]
    cols_out = ["R_bruto", "R_1x", "R_2x", "fric_R", "mae_R", "pts_bruto", "llenada"]
    if sub.empty:
        return pd.DataFrame(columns=cols_out)

    atr_map = atr_por_ses.dropna().to_dict()
    filas: dict[int, dict[str, Any]] = {}
    c1 = float(costo_base_pts)
    c2 = 2.0 * c1

    for ses, g in sub.groupby("sesion", sort=True):
        s_int = int(ses)
        atr = atr_map.get(s_int)
        if atr is None or not np.isfinite(atr) or atr <= 0.0 or len(g) < 5:
            continue

        opens = g["open"].to_numpy(dtype=np.float64)
        highs = g["high"].to_numpy(dtype=np.float64)
        lows = g["low"].to_numpy(dtype=np.float64)
        closes = g["close"].to_numpy(dtype=np.float64)
        smins = g["ses_min"].to_numpy(dtype=np.int32)

        riesgo = float(stop_atr * atr) if stop_atr is not None else float(atr)
        if riesgo <= 0.0:
            continue

        if entrada_lim_atr is not None and entrada_lim_atr > 0.0:
            lim_px = opens[0] - lado * float(entrada_lim_atr) * atr
            if lado > 0.0:
                fills = np.flatnonzero(lows <= lim_px)
            else:
                fills = np.flatnonzero(highs >= lim_px)
            if len(fills) == 0:
                filas[s_int] = {
                    "R_bruto": 0.0, "R_1x": 0.0, "R_2x": 0.0,
                    "fric_R": c1 / riesgo, "mae_R": 0.0, "pts_bruto": 0.0, "llenada": False,
                }
                continue
            fi = int(fills[0])
            entry_px = float(lim_px)
        else:
            fi = 0
            entry_px = float(opens[0])

        # Determinar barra de salida (normal = última barra; opcional FF1 corte temprano si va en contra)
        end_i = len(closes) - 1
        if salida_ff1_corte_min is not None:
            idx_corte = np.flatnonzero(smins >= int(salida_ff1_corte_min))
            if len(idx_corte) > 0:
                ci = int(idx_corte[0])
                if ci >= fi:
                    pnl_corte = lado * (closes[ci] - entry_px)
                    if pnl_corte < 0.0:
                        end_i = ci

        h_seg = highs[fi : end_i + 1]
        l_seg = lows[fi : end_i + 1]
        cl_fin = float(closes[end_i])

        if lado > 0.0:
            adv_pts = entry_px - l_seg
            raw_pts = cl_fin - entry_px
        else:
            adv_pts = h_seg - entry_px
            raw_pts = entry_px - cl_fin

        max_adv = float(max(0.0, np.max(adv_pts)))
        if stop_atr is not None:
            # Conservador: si adv_pts toca >= riesgo, liquida exactamente en -riesgo bruto
            if bool((adv_pts >= riesgo).any()):
                pts_bruto = -riesgo
                mae_r = 1.0 + c1 / riesgo
            else:
                pts_bruto = raw_pts
                mae_r = min(1.0, max_adv / riesgo) + c1 / riesgo
        else:
            pts_bruto = raw_pts
            mae_r = max_adv / riesgo + c1 / riesgo

        filas[s_int] = {
            "R_bruto": pts_bruto / riesgo,
            "R_1x": (pts_bruto - c1) / riesgo,
            "R_2x": (pts_bruto - c2) / riesgo,
            "fric_R": c1 / riesgo,
            "mae_R": mae_r,
            "pts_bruto": pts_bruto,
            "llenada": True,
        }

    if not filas:
        return pd.DataFrame(columns=cols_out)
    df_out = pd.DataFrame.from_dict(filas, orient="index").sort_index()
    df_out.index.name = "sesion"
    return df_out


def correr_compuertas_s2i(
    nombre: str,
    eval_por_activo: dict[str, pd.DataFrame],
    senal_por_activo: dict[str, set[int]],
    *,
    reps_placebo: int = 400,
    semilla: int = 20261220,
) -> dict[str, Any]:
    """Evalúa las Compuertas G1..G4 en `DESC` sobre el universo completo de activos (sin podar perdedores).

    Combina todos los activos con igual peso en `R` (promedio diario de `R` entre los activos con señal,
    o suma dividida por `N_activos` para mantener escala estable entre estrategias de 2, 3 o 4 activos).
    """
    activos = sorted(eval_por_activo.keys())
    todas_ses = sorted({int(s) for df in eval_por_activo.values() for s in df.index})
    if len(todas_ses) < 30:
        return {"nombre": nombre, "error": "muestra insuficiente", "sesiones": len(todas_ses)}

    idx_ses = pd.Index(todas_ses, dtype=np.int64)
    idx_dt = pd.to_datetime(idx_ses.astype(str), format="%Y%m%d")
    n_act = max(len(activos), 1)

    mat_br = pd.DataFrame(0.0, index=idx_ses, columns=activos)
    mat_1x = pd.DataFrame(0.0, index=idx_ses, columns=activos)
    mat_2x = pd.DataFrame(0.0, index=idx_ses, columns=activos)
    mat_on = pd.DataFrame(False, index=idx_ses, columns=activos)

    all_1x_arrays: dict[str, np.ndarray] = {}
    valid_pos_map: dict[str, np.ndarray] = {}
    por_activo: dict[str, Any] = {}
    frics_all: list[float] = []
    maes_all: list[float] = []
    ops_tot = 0
    senales_tot = 0

    for a in activos:
        df_a = eval_por_activo[a]
        sig_set = senal_por_activo.get(a, set())
        s_br = df_a["R_bruto"].reindex(idx_ses)
        s_1x = df_a["R_1x"].reindex(idx_ses)
        s_2x = df_a["R_2x"].reindex(idx_ses)
        s_ll = df_a["llenada"].reindex(idx_ses).fillna(False).astype(bool)
        ok_data = s_1x.notna().to_numpy()
        es_sig = np.array([int(s) in sig_set for s in todas_ses], dtype=bool) & ok_data
        senales_tot += int(es_sig.sum())
        ejec = es_sig & s_ll.to_numpy()

        mat_br[a] = np.where(ejec, s_br.fillna(0.0).to_numpy(dtype=np.float64), 0.0)
        mat_1x[a] = np.where(ejec, s_1x.fillna(0.0).to_numpy(dtype=np.float64), 0.0)
        mat_2x[a] = np.where(ejec, s_2x.fillna(0.0).to_numpy(dtype=np.float64), 0.0)
        mat_on[a] = ejec

        # Para placebo: pool de todas las sesiones válidas con orden llenada (o todas las válidas si es fija)
        all_1x_arrays[a] = np.where(s_ll.to_numpy(), s_1x.fillna(0.0).to_numpy(dtype=np.float64), 0.0)
        valid_pos_map[a] = np.flatnonzero(ok_data)

        n_a = int(ejec.sum())
        ops_tot += n_a
        if n_a > 0:
            v1 = mat_1x[a].to_numpy()[ejec]
            v2 = mat_2x[a].to_numpy()[ejec]
            vb = mat_br[a].to_numpy()[ejec]
            fr_a = df_a["fric_R"].reindex(idx_ses).to_numpy()[ejec]
            mae_a = df_a["mae_R"].reindex(idx_ses).to_numpy()[ejec]
            frics_all.extend(fr_a[np.isfinite(fr_a)].tolist())
            maes_all.extend(mae_a[np.isfinite(mae_a)].tolist())
            por_activo[a] = {
                "ops": n_a,
                "bruto_R_op": round(float(vb.mean()), 4),
                "neto_1x_R_op": round(float(v1.mean()), 4),
                "neto_2x_R_op": round(float(v2.mean()), 4),
                "fric_med_R": round(float(np.median(fr_a)), 4),
                "acierto": round(float((v1 > 0.0).mean()), 3),
            }
        else:
            por_activo[a] = {"ops": 0, "bruto_R_op": 0.0, "neto_1x_R_op": 0.0, "neto_2x_R_op": 0.0, "fric_med_R": 0.0, "acierto": 0.0}

    # Serie diaria de cartera en R (igual riesgo por activo = suma / N_activos)
    s_br_d = pd.Series(mat_br.sum(axis=1).to_numpy(dtype=np.float64) / n_act, index=idx_dt, name="R_bruto")
    s_1x_d = pd.Series(mat_1x.sum(axis=1).to_numpy(dtype=np.float64) / n_act, index=idx_dt, name="R_1x")
    s_2x_d = pd.Series(mat_2x.sum(axis=1).to_numpy(dtype=np.float64) / n_act, index=idx_dt, name="R_2x")
    dias_act = int((mat_on.sum(axis=1) > 0).sum())

    ses_por_mes = pd.Series(1, index=idx_dt).resample("ME").sum()
    mm1 = s_1x_d.resample("ME").sum()[ses_por_mes > 0]
    n_meses = max(int(len(mm1)), 1)

    sd1 = float(s_1x_d.std(ddof=1))
    sd2 = float(s_2x_d.std(ddof=1))
    sh_d1 = float(s_1x_d.mean() / sd1 * math.sqrt(252.0)) if sd1 > 0.0 else 0.0
    sh_d2 = float(s_2x_d.mean() / sd2 * math.sqrt(252.0)) if sd2 > 0.0 else 0.0
    m_arr = mm1.to_numpy(dtype=np.float64)
    sh_m, ic90 = sharpe_ic90_bloques(m_arr, reps=500, bloque=min(3, max(1, len(m_arr) // 3)), seed=semilla)
    p_m = float(bootstrap_p_mensual(m_arr, reps=1000, seed=semilla))
    t_m = float(mm1.mean() / mm1.std(ddof=1) * math.sqrt(len(mm1))) if len(mm1) > 1 and mm1.std(ddof=1) > 0 else 0.0

    eq = s_1x_d.cumsum()
    mdd_r = float((eq - eq.cummax()).min())
    r_tot_1x = float(s_1x_d.sum())
    r_tot_2x = float(s_2x_d.sum())
    r_tot_br = float(s_br_d.sum())

    # Concentración por año (chequeo anti-un-solo-año)
    por_anio = {str(yr): round(float(grp.sum()), 3) for yr, grp in s_1x_d.groupby(s_1x_d.index.year)}
    max_anio_share = round(max(por_anio.values()) / r_tot_1x, 3) if r_tot_1x > 0.0 and por_anio else 1.0
    anios_pos = sum(1 for v in por_anio.values() if v > 0.0)

    # Placebo de fechas permutadas (preserva número exacto de días con señal por activo)
    rng = np.random.default_rng(semilla)
    obs_sum = float(mat_1x.to_numpy().sum())
    pl_sums = np.zeros(reps_placebo, dtype=np.float64)
    k_por_a = {a: int(len(senal_por_activo.get(a, set()) & set(eval_por_activo[a].index))) for a in activos}
    for b in range(reps_placebo):
        tot_b = 0.0
        for a in activos:
            ka = k_por_a[a]
            vpos = valid_pos_map[a]
            if ka <= 0 or len(vpos) < ka:
                continue
            pick = rng.choice(vpos, size=ka, replace=False)
            tot_b += float(all_1x_arrays[a][pick].sum())
        pl_sums[b] = tot_b
    p_pl = float((1 + int(np.sum(pl_sums >= obs_sum))) / (reps_placebo + 1))

    fric_med = round(float(np.median(frics_all)), 4) if frics_all else 0.0
    mae_p95 = round(float(np.percentile(maes_all, 95)), 3) if maes_all else 0.0
    ops_mes = round(ops_tot / n_meses, 2)
    activos_pos = sum(1 for v in por_activo.values() if v["neto_1x_R_op"] > 0.0)

    # Veredicto mecánico G1..G4
    motivos: list[str] = []
    if fric_med > 0.08:
        motivos.append(f"G1: fric_med_R={fric_med:.3f} > 0.08")
    if r_tot_1x <= 0.0 or r_tot_2x <= 0.0:
        motivos.append("G4: neto 1x o 2x <= 0")
    if p_pl > 0.05:
        motivos.append(f"G4: p_placebo={p_pl:.3f} > 0.05")
    if max_anio_share > 0.40:
        motivos.append(f"G4: un año concentra {max_anio_share:.0%} > 40%")
    if activos_pos < math.ceil(n_act / 2.0):
        motivos.append(f"G2: solo {activos_pos}/{n_act} activos positivos")

    if not motivos:
        veredicto = "PASA_G1_G4_DESC" if ops_mes >= 4.0 else "PASA_G1_G4_BAJA_FREC"
    else:
        veredicto = "NO_PASA_G1_G4"

    return {
        "nombre": nombre,
        "veredicto": veredicto,
        "motivos": motivos,
        "activos": activos,
        "activos_pos": f"{activos_pos}/{n_act}",
        "meses": n_meses,
        "dias_activos": dias_act,
        "ops_totales": ops_tot,
        "tasa_fill": round(ops_tot / max(senales_tot, 1), 3),
        "ops_mes": ops_mes,
        "bruto_R_op": round(float(mat_br.to_numpy().sum() / max(ops_tot, 1)), 4),
        "neto_1x_R_op": round(float(mat_1x.to_numpy().sum() / max(ops_tot, 1)), 4),
        "neto_2x_R_op": round(float(mat_2x.to_numpy().sum() / max(ops_tot, 1)), 4),
        "fric_med_R": fric_med,
        "mae_p95_R": mae_p95,
        "R_total_1x": round(r_tot_1x, 2),
        "R_total_2x": round(r_tot_2x, 2),
        "R_mes_1x": round(r_tot_1x / n_meses, 3),
        "mdd_R": round(mdd_r, 2),
        "sharpe_d_1x": round(sh_d1, 3),
        "sharpe_d_2x": round(sh_d2, 3),
        "sharpe_m": round(float(sh_m), 3),
        "ic90_m": [round(float(ic90[0]), 2), round(float(ic90[1]), 2)],
        "t_mes": round(t_m, 2),
        "p_mes": round(p_m, 4),
        "p_placebo": round(p_pl, 4),
        "max_anio_share": max_anio_share,
        "anios_pos": f"{anios_pos}/{len(por_anio)}",
        "por_anio_R": por_anio,
        "por_activo": por_activo,
        "serie_diaria_1x": s_1x_d,
        "serie_diaria_2x": s_2x_d,
    }
