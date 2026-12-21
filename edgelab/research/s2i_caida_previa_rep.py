"""Campaña formal S2I: predicción causal de períodos cortos vía caída/retroceso previo (`REP`, `LibroLord`).

Evalúa en `DESC` y en **una única lectura confirmatoria `REP`** (`holdout.a5_bloque == "REP"`,
`< 2026-10-01`, `m = 2` pruebas primarias con Simes/BH en `LibroLord`):
  - P1: `IBS_US` (`ES, NQ, YM, RTY` completos) en `CME_FULL` (`18:05–15:55`, stop `1,5 ATR`) con
    entrada límite en retroceso `−0,25 ATR` (edge neto `1×/2×` + contraste pareado `lim025 − fijo`).
  - P2: `C2_VZ` (`ES, NQ, YM, RTY` completos) en `LONDON` (`03:00–08:20`, stop `1,0 ATR`), contraste
    causal unilateral `Asia roja − Asia verde` (estado de `18:05–03:00` conocido a las `03:00 ET`).
Diagnósticos secundarios declarados (no entran a `LibroLord`): `PRE_FOMC_CME` (`18:05–13:55`, `1,5 ATR`,
incondicional y `prev_roja − prev_verde`) y canasta ortogonal `2P` (`IBS + PRE_FOMC`).

K68: intrasesión — lee `M1_nonadj_utc` exclusivamente a través de `s2i_protocolo.cargar_m1_cme_ajustado`
(ajuste de roll `suma` vía `roll_nt8.ajustar` y corte estricto `< 2026-09-30 21:00Z`).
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
from edgelab.research import s2i_protocolo as S2I
from edgelab.research.puerta_corrida import _esta_en_registro_global
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques

ROOT = Path(__file__).resolve().parents[2]

MICRO_EQ: dict[str, str] = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K"}
IV_COL: dict[str, str] = {"ES": "vix_close", "NQ": "vxn_close", "YM": "vxd_close", "RTY": "rvx_close"}


def contraste_permutacion_grupos(
    val_a: np.ndarray,
    val_b: np.ndarray,
    *,
    reps: int = 1000,
    semilla: int = 20261220,
) -> dict[str, Any]:
    """Contraste unilateral `media(A) - media(B) > 0` por permutación exacta de etiquetas."""
    a = np.asarray(val_a, dtype=np.float64)
    b = np.asarray(val_b, dtype=np.float64)
    a = a[np.isfinite(a)]
    b = b[np.isfinite(b)]
    if len(a) < 5 or len(b) < 5:
        return {"n_a": int(len(a)), "n_b": int(len(b)), "delta": 0.0, "p_unilateral": 1.0}
    obs = float(a.mean() - b.mean())
    pool = np.concatenate([a, b])
    na = len(a)
    rng = np.random.default_rng(semilla)
    ge = 0
    for _ in range(reps):
        perm = rng.permutation(pool)
        if float(perm[:na].mean() - perm[na:].mean()) >= obs - 1e-12:
            ge += 1
    p_val = float((1 + ge) / (reps + 1))
    return {
        "n_a": int(na),
        "n_b": int(len(b)),
        "media_a": round(float(a.mean()), 4),
        "media_b": round(float(b.mean()), 4),
        "delta": round(obs, 4),
        "p_unilateral": round(p_val, 4),
    }


def contraste_pareado_mensual(
    s_a: pd.Series,
    s_b: pd.Series,
    *,
    reps: int = 1000,
    semilla: int = 20261220,
) -> dict[str, Any]:
    """Diferencia pareada diaria `A - B` agregada por mes y evaluada con bootstrap unilateral."""
    al = pd.concat([s_a.rename("a"), s_b.rename("b")], axis=1).fillna(0.0).sort_index()
    diff = al["a"] - al["b"]
    ses_m = pd.Series(1, index=al.index).resample("ME").sum()
    mm = diff.resample("ME").sum()[ses_m > 0]
    if len(mm) < 4:
        return {"meses": int(len(mm)), "delta_R_total": round(float(diff.sum()), 3), "p_unilateral": 1.0}
    arr = mm.to_numpy(dtype=np.float64)
    p_u = float(bootstrap_p_mensual(arr, reps=reps, seed=semilla))
    sh_d = float(diff.mean() / diff.std(ddof=1) * math.sqrt(252.0)) if diff.std(ddof=1) > 0 else 0.0
    return {
        "meses": int(len(mm)),
        "delta_R_total": round(float(diff.sum()), 3),
        "delta_R_mes": round(float(mm.mean()), 4),
        "sharpe_d_delta": round(sh_d, 3),
        "p_unilateral": round(p_u, 4),
    }


def _cargar_calendario_y_senales(m1_dir: Path) -> tuple[dict[str, set[int]], set[int]]:
    df_es = pd.read_parquet(m1_dir / "ES_M1_nonadj_utc.parquet", columns=["close"])
    df_es.index = pd.to_datetime(df_es.index)
    if df_es.index.tz is None:
        df_es.index = df_es.index.tz_localize("UTC")
    df_es = df_es[df_es.index < pd.Timestamp("2026-09-30 21:00:00", tz="UTC")]
    iny = df_es.index.tz_convert("America/New_York")
    rth = (iny.hour * 60 + iny.minute >= 570) & (iny.hour * 60 + iny.minute <= 955)
    cal_es = pd.DatetimeIndex(sorted(iny[rth].normalize().tz_localize(None).unique()))
    del df_es, iny
    gc.collect()

    cb = pd.read_parquet(m1_dir / "cboe_volatility_daily.parquet")
    cb.index = pd.to_datetime(cb.index)
    if cb.index.tz is not None:
        cb.index = cb.index.tz_localize(None)
    cb = cb[cb.index < pd.Timestamp("2026-10-01")].sort_index()

    c2vz: dict[str, set[int]] = {}
    cal_vals = cal_es.to_numpy()
    for sym, col in IV_COL.items():
        c = cb[[col, "vix9d_close"]].dropna()
        z_iv = (c[col] - c[col].rolling(6).mean()) / c[col].rolling(6).std()
        z_v9 = (c["vix9d_close"] - c["vix9d_close"].rolling(6).mean()) / c["vix9d_close"].rolling(6).std()
        on_d = (0.5 * (z_iv + z_v9) < -1.0)
        ses_set: set[int] = set()
        for d in on_d.index[on_d.fillna(False).to_numpy()]:
            pos = int(np.searchsorted(cal_vals, np.datetime64(d), side="right"))
            if pos < len(cal_vals):
                dt_next = pd.Timestamp(cal_vals[pos])
                if (dt_next - d).days <= 4:
                    ses_set.add(int(dt_next.strftime("%Y%m%d")))
        c2vz[sym] = ses_set

    ev = pd.read_parquet(m1_dir / "us_market_events_calendar_2006_2026.parquet", columns=["is_fomc_day"])
    de = pd.DatetimeIndex(pd.to_datetime(ev.index))
    if de.tz is not None:
        de = de.tz_convert("UTC").tz_localize(None)
    se = (de.year * 10000 + de.month * 100 + de.day).to_numpy(dtype=np.int64)
    fomc_set = set(int(x) for x in se[ev["is_fomc_day"].fillna(False).astype(bool).to_numpy() & (se < 20261001)])
    return c2vz, fomc_set


def _resumen_canasta(s1: pd.Series, s2: pd.Series, patas: list[str], corr: float, semilla: int = 20261220) -> dict[str, Any]:
    ses_m = pd.Series(1, index=s1.index).resample("ME").sum()
    mm1 = s1.resample("ME").sum()[ses_m > 0]
    sd1 = float(s1.std(ddof=1))
    sd2 = float(s2.std(ddof=1))
    sh1 = float(s1.mean() / sd1 * math.sqrt(252.0)) if sd1 > 0 else 0.0
    sh2 = float(s2.mean() / sd2 * math.sqrt(252.0)) if sd2 > 0 else 0.0
    sh_m, ic90 = sharpe_ic90_bloques(mm1.to_numpy(dtype=float), reps=500, bloque=min(3, max(1, len(mm1) // 3)), seed=semilla)
    p_m = float(bootstrap_p_mensual(mm1.to_numpy(dtype=float), reps=1000, seed=semilla))
    eq = s1.cumsum()
    mdd = float((eq - eq.cummax()).min())
    por_anio = {str(yr): round(float(g.sum()), 2) for yr, g in s1.groupby(s1.index.year)}
    return {
        "patas": patas,
        "meses": int(len(mm1)),
        "R_total_1x": round(float(s1.sum()), 2),
        "R_total_2x": round(float(s2.sum()), 2),
        "R_mes_1x": round(float(s1.sum() / max(len(mm1), 1)), 3),
        "mdd_R": round(mdd, 2),
        "sharpe_d_1x": round(sh1, 3),
        "sharpe_d_2x": round(sh2, 3),
        "sharpe_m": round(float(sh_m), 3),
        "ic90_m": [round(float(ic90[0]), 2), round(float(ic90[1]), 2)],
        "p_mes": round(p_m, 4),
        "corr_diaria": round(corr, 3),
        "anios_pos": f"{sum(1 for v in por_anio.values() if v > 0)}/{len(por_anio)}",
        "por_anio_R": por_anio,
    }


def _strip(r: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in r.items() if not k.startswith("serie_diaria_")}


def ejecutar_campana(
    camp_id: str = "s2i_caida_previa_rep_20261220",
    familia: str = "S2I_CAIDA_PREVIA_REP",
    root: Path | None = None,
    data_root: Path | None = None,
    reps_placebo: int = 400,
    semilla: int = 20261220,
) -> dict[str, Any]:
    """Ejecuta la lectura confirmatoria única en `REP` (`m = 2` en `LibroLord`) + diagnósticos secundarios."""
    base = Path(root) if root is not None else ROOT
    droot = Path(data_root) if data_root is not None else base
    m1_dir = droot / "data" / "m1nt8"
    carpeta = base / "docs" / "research" / camp_id
    prereg = carpeta / "PREREGISTRO.md"
    if not _esta_en_registro_global(prereg, base):
        raise SystemExit(f"K51: {camp_id} no está contada en el registro global; no se abre REP")

    c2vz_all, fomc_set = _cargar_calendario_y_senales(m1_dir)

    # Reserva idempotente en LibroLord ANTES de abrir REP
    lord = LibroLord(base / "docs" / "research" / "LIBRO_LORD.json", alfa=0.05)
    reserva = lord.reservar(familia, camp_id, etiqueta=f"REP confirmatorio {camp_id} (m=2)")

    evals_blq: dict[str, dict[str, dict[str, pd.DataFrame]]] = {"DESC": {}, "REP": {}}
    sigs_blq: dict[str, dict[str, dict[str, set[int]]]] = {
        "DESC": {k: {} for k in ("ibs10", "c2_roja", "c2_verde", "fomc", "fomc_roja", "fomc_verde")},
        "REP": {k: {} for k in ("ibs10", "c2_roja", "c2_verde", "fomc", "fomc_roja", "fomc_verde")},
    }

    for sym in ("ES", "NQ", "YM", "RTY"):
        c_pts = float(costos.friccion_rt_puntos(MICRO_EQ[sym], "base"))
        df_ses, diario = S2I.cargar_m1_cme_ajustado(sym, m1_dir, solo_bloques=("DESC", "REP"), ajuste_roll="suma")
        atr = diario["atr20_prev"]

        # Retorno Asia (18:05-03:00) estrictamente disponible a las 03:00 ET
        m_asia = df_ses[(df_ses["ses_min"] >= -355) & (df_ses["ses_min"] < 180)].groupby("sesion").agg(
            o=("open", "first"), c=("close", "last")
        )
        ret_asia = m_asia["c"] - m_asia["o"]

        # Retorno diario previo (lag-1 sin cruzar fronteras A5)
        ret_prev = (diario["close_px"] - diario["open_px"]).shift(1)
        blq_d = diario["bloque"].to_numpy()
        cruce = np.concatenate([[True], blq_d[1:] != blq_d[:-1]])
        ret_prev = ret_prev.mask(cruce, np.nan)

        ev_cme_fijo = S2I.evaluar_ventana_m1_atr(df_ses, "CME_FULL", atr, c_pts, stop_atr=1.5, entrada_lim_atr=None)
        ev_cme_lim = S2I.evaluar_ventana_m1_atr(df_ses, "CME_FULL", atr, c_pts, stop_atr=1.5, entrada_lim_atr=0.25)
        ev_lon = S2I.evaluar_ventana_m1_atr(df_ses, "LONDON", atr, c_pts, stop_atr=1.0, entrada_lim_atr=None)
        ev_fomc = S2I.evaluar_ventana_m1_atr(df_ses, "PRE_FOMC_CME", atr, c_pts, stop_atr=1.5, entrada_lim_atr=None)

        for blq in ("DESC", "REP"):
            ses_b = set(int(s) for s in diario.index[diario["bloque"] == blq])
            for k_ev, df_ev in (
                ("CME_FIJO", ev_cme_fijo),
                ("CME_LIM025", ev_cme_lim),
                ("LONDON_ST1", ev_lon),
                ("PRE_FOMC_CME", ev_fomc),
            ):
                evals_blq[blq].setdefault(k_ev, {})[sym] = df_ev[df_ev.index.isin(ses_b)]

            ibs_b = {int(s) for s in ses_b if np.isfinite(diario.at[s, "ibs_prev"]) and diario.at[s, "ibs_prev"] < 0.10}
            c2_b = c2vz_all[sym] & ses_b
            sigs_blq[blq]["ibs10"][sym] = ibs_b
            sigs_blq[blq]["c2_roja"][sym] = {s for s in c2_b if s in ret_asia.index and ret_asia.loc[s] < 0.0}
            sigs_blq[blq]["c2_verde"][sym] = {s for s in c2_b if s in ret_asia.index and ret_asia.loc[s] >= 0.0}
            fomc_b = fomc_set & ses_b
            sigs_blq[blq]["fomc"][sym] = fomc_b
            sigs_blq[blq]["fomc_roja"][sym] = {s for s in fomc_b if s in ret_prev.index and np.isfinite(ret_prev.loc[s]) and ret_prev.loc[s] < 0.0}
            sigs_blq[blq]["fomc_verde"][sym] = {s for s in fomc_b if s in ret_prev.index and np.isfinite(ret_prev.loc[s]) and ret_prev.loc[s] >= 0.0}

        del df_ses, diario
        gc.collect()

    eq4 = ("ES", "NQ", "YM", "RTY")
    eq3 = ("ES", "NQ", "YM")
    res_bloques: dict[str, Any] = {}
    series_export: list[pd.DataFrame] = []

    for blq in ("DESC", "REP"):
        evb = evals_blq[blq]
        sgb = sigs_blq[blq]

        # P1: IBS_US CME_FULL lim025 vs fijo
        r_ibs_lim = S2I.correr_compuertas_s2i(f"P1_IBS_CME_LIM025_{blq}", {s: evb["CME_LIM025"][s] for s in eq4}, {s: sgb["ibs10"][s] for s in eq4}, reps_placebo=reps_placebo, semilla=semilla)
        r_ibs_fijo = S2I.correr_compuertas_s2i(f"P1_IBS_CME_FIJO_{blq}", {s: evb["CME_FIJO"][s] for s in eq4}, {s: sgb["ibs10"][s] for s in eq4}, reps_placebo=reps_placebo, semilla=semilla)
        p1_pareado = contraste_pareado_mensual(r_ibs_lim["serie_diaria_1x"], r_ibs_fijo["serie_diaria_1x"], reps=1000, semilla=semilla)

        # P2: C2_VZ LONDON Asia roja vs Asia verde (contraste por día-cartera y por operación)
        r_c2_roja = S2I.correr_compuertas_s2i(f"P2_C2VZ_LON_ASIA_ROJA_{blq}", {s: evb["LONDON_ST1"][s] for s in eq4}, {s: sgb["c2_roja"][s] for s in eq4}, reps_placebo=reps_placebo, semilla=semilla)
        r_c2_verde = S2I.correr_compuertas_s2i(f"P2_C2VZ_LON_ASIA_VERDE_{blq}", {s: evb["LONDON_ST1"][s] for s in eq4}, {s: sgb["c2_verde"][s] for s in eq4}, reps_placebo=reps_placebo, semilla=semilla)

        # Vectores por día-activo (evita inflar N por correlación entre los 4 índices el mismo día)
        dias_roja = sorted({s for sym in eq4 for s in sgb["c2_roja"][sym]})
        dias_verde = sorted({s for sym in eq4 for s in sgb["c2_verde"][sym]})
        # Promedio en R de los índices activos en cada día (1 observación independiente por fecha)
        def _vec_dias(dias_list: list[int], sig_d: dict[str, set[int]]) -> np.ndarray:
            vals = []
            for d in dias_list:
                xs = [float(evb["LONDON_ST1"][sym].at[d, "R_1x"]) for sym in eq4 if d in sig_d[sym] and d in evb["LONDON_ST1"][sym].index]
                if xs:
                    vals.append(float(np.mean(xs)))
            return np.asarray(vals, dtype=np.float64)

        p2_contraste = contraste_permutacion_grupos(
            _vec_dias(dias_roja, sgb["c2_roja"]),
            _vec_dias(dias_verde, sgb["c2_verde"]),
            reps=1000,
            semilla=semilla,
        )

        # Secundario: PRE_FOMC_CME incondicional + víspera roja vs verde
        r_fomc = S2I.correr_compuertas_s2i(f"SEC_PRE_FOMC_CME_{blq}", {s: evb["PRE_FOMC_CME"][s] for s in eq3}, {s: sgb["fomc"][s] for s in eq3}, reps_placebo=reps_placebo, semilla=semilla)
        r_fomc_r = S2I.correr_compuertas_s2i(f"SEC_PRE_FOMC_ROJA_{blq}", {s: evb["PRE_FOMC_CME"][s] for s in eq3}, {s: sgb["fomc_roja"][s] for s in eq3}, reps_placebo=reps_placebo, semilla=semilla)
        r_fomc_v = S2I.correr_compuertas_s2i(f"SEC_PRE_FOMC_VERDE_{blq}", {s: evb["PRE_FOMC_CME"][s] for s in eq3}, {s: sgb["fomc_verde"][s] for s in eq3}, reps_placebo=reps_placebo, semilla=semilla)

        # Canastas 2P (IBS lim025 + PRE_FOMC, e IBS fijo + PRE_FOMC)
        al_lim = pd.concat({"ibs": r_ibs_lim["serie_diaria_1x"], "fomc": r_fomc["serie_diaria_1x"]}, axis=1).fillna(0.0).sort_index()
        al_lim2 = pd.concat({"ibs": r_ibs_lim["serie_diaria_2x"], "fomc": r_fomc["serie_diaria_2x"]}, axis=1).fillna(0.0).sort_index()
        can_lim = _resumen_canasta(al_lim.sum(axis=1), al_lim2.sum(axis=1), ["IBS_CME_LIM025", "PRE_FOMC_CME"], float(al_lim["ibs"].corr(al_lim["fomc"])), semilla=semilla)

        al_fij = pd.concat({"ibs": r_ibs_fijo["serie_diaria_1x"], "fomc": r_fomc["serie_diaria_1x"]}, axis=1).fillna(0.0).sort_index()
        al_fij2 = pd.concat({"ibs": r_ibs_fijo["serie_diaria_2x"], "fomc": r_fomc["serie_diaria_2x"]}, axis=1).fillna(0.0).sort_index()
        can_fij = _resumen_canasta(al_fij.sum(axis=1), al_fij2.sum(axis=1), ["IBS_CME_FIJO", "PRE_FOMC_CME"], float(al_fij["ibs"].corr(al_fij["fomc"])), semilla=semilla)

        res_bloques[blq] = {
            "P1_IBS_CME_LIM025": _strip(r_ibs_lim),
            "P1_IBS_CME_FIJO": _strip(r_ibs_fijo),
            "P1_contraste_pareado_lim_vs_fijo": p1_pareado,
            "P2_C2VZ_LON_ASIA_ROJA": _strip(r_c2_roja),
            "P2_C2VZ_LON_ASIA_VERDE": _strip(r_c2_verde),
            "P2_contraste_asia_roja_vs_verde_dias": p2_contraste,
            "SEC_PRE_FOMC_CME": _strip(r_fomc),
            "SEC_PRE_FOMC_ROJA": _strip(r_fomc_r),
            "SEC_PRE_FOMC_VERDE": _strip(r_fomc_v),
            "SEC_CANASTA_2P_LIM025": can_lim,
            "SEC_CANASTA_2P_FIJO": can_fij,
        }
        df_ex = pd.concat(
            {
                "ibs_lim025_1x": r_ibs_lim["serie_diaria_1x"],
                "ibs_fijo_1x": r_ibs_fijo["serie_diaria_1x"],
                "c2_lon_roja_1x": r_c2_roja["serie_diaria_1x"],
                "c2_lon_verde_1x": r_c2_verde["serie_diaria_1x"],
                "fomc_cme_1x": r_fomc["serie_diaria_1x"],
            },
            axis=1,
        ).fillna(0.0).assign(bloque=blq)
        series_export.append(df_ex)

    # Resolver LibroLord (m = 2 pruebas primarias en REP)
    p1_rep = float(res_bloques["REP"]["P1_IBS_CME_LIM025"]["p_mes"])
    p2_rep = float(res_bloques["REP"]["P2_contraste_asia_roja_vs_verde_dias"]["p_unilateral"])
    dec = lord.resolver(
        familia,
        camp_id,
        [
            ("P1_IBS_CME_LIM025_ST15", p1_rep),
            ("P2_C2VZ_LON_ASIA_ROJA_VS_VERDE", p2_rep),
        ],
    )
    confirmadas = dec.get("confirmadas") or []
    if confirmadas:
        veredicto = "CONFIRMA_REP_PARCIAL" if len(confirmadas) < 2 else "CONFIRMA_REP"
    elif (
        (res_bloques["REP"]["P1_IBS_CME_LIM025"]["sharpe_d_2x"] > 0.0 and p1_rep <= 0.15)
        or (res_bloques["REP"]["P2_contraste_asia_roja_vs_verde_dias"]["delta"] > 0.0 and p2_rep <= 0.15)
    ):
        veredicto = "PISTA_VIVA_REP_SIN_POTENCIA"
    else:
        veredicto = "NO_CONFIRMA_REP"

    resultado = {
        "campaign_id": camp_id,
        "familia": familia,
        "veredicto": veredicto,
        "libro_lord_reserva": reserva,
        "libro_lord_decision": dec,
        "DESC": res_bloques["DESC"],
        "REP": res_bloques["REP"],
    }
    carpeta.mkdir(parents=True, exist_ok=True)
    df_all = pd.concat(series_export)
    df_all.index.name = "date"
    df_all.to_csv(carpeta / "SERIES_DESC_REP.csv.gz", compression={"method": "gzip", "mtime": 0})
    (carpeta / "RESULTADO.json").write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return resultado
