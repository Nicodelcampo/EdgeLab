#!/usr/bin/env python3
"""Ejecuta la validación integral y generación HOY del Motor de Régimen en 2 Etapas.

Corre sobre DOS universos reales complementarios (nunca toca >= 2026-10-01 ni HOLDOUT A5):
  - POOL A: 100 estrategias reales EdgeLab (`SERIES_DIARIAS.csv.gz`, 2019-07-01..2026-09-29).
  - POOL B: Grilla paramétrica estructurada de 540 celdas con vecinos + `Sensor != Ejecución`
            sobre M1 ajustado por roll (`NQ, ES, YM, GC, 6E`, 2015-01-01..2026-09-30, A5 DESC+REP).

Genera:
  - `docs/research/motor_regimen_2etapas_20261207/RESULTADOS.json`
  - `docs/research/motor_regimen_2etapas_20261207/RESULTADO_MOTOR_REGIMEN.md`
  - Gráficos PNG de decaimiento y comparación contra controles.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402
from edgelab.metasimu import roll_nt8  # noqa: E402
from edgelab.research import motor_regimen_2etapas as MR  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "motor_regimen_2etapas_20261207"
USD_R_CARTERA = 200.0


def _cargar_pool_a() -> MR.UniversoDiario:
    ruta = ROOT / "docs" / "research" / "estabilidad_cartera_20261126" / "SERIES_DIARIAS.csv.gz"
    df = pd.read_csv(ruta, index_col=0)
    fechas = np.array([int(str(x).replace("-", "")[:8]) for x in df.index], dtype=np.int64)
    vals = df.to_numpy(dtype=np.float64)
    act = np.isfinite(vals) & (vals != 0.0)
    R = np.where(act, vals / USD_R_CARTERA, 0.0)
    C = act.astype(np.float32)

    nombres = list(df.columns)
    familias, instrumentos = [], []
    for col in nombres:
        partes = col.split("_")
        inst = partes[-1]
        fam = "_".join(partes[:-1]) if len(partes) > 1 else col
        familias.append(fam)
        instrumentos.append(inst)

    u = MR.UniversoDiario(
        fechas=fechas,
        R=R,
        C=C,
        nombres=nombres,
        familias=familias,
        instrumentos=instrumentos,
        sensores=instrumentos,
        es_cruzado=np.zeros(len(nombres), dtype=bool),
        friccion_rel=np.zeros(len(nombres), dtype=np.float64),
    )
    MR.validar_universo_sin_holdout(u, exigir_a5=False, familia="POOL_A_SERIES")
    return u


def _extraer_sesiones_m1(sym: str, desde: str = "2015-01-01", hasta: str = "2026-09-30") -> dict[str, np.ndarray]:
    """Carga M1 NT8, ajusta roll hacia atrás, filtra A5 DESC+REP y extrae bloques RTH."""
    ruta = ROOT / "data" / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet"
    df = pd.read_parquet(ruta).loc[desde:hasta, ["open", "high", "low", "close"]]
    df = df.rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"})
    rolls = roll_nt8.detectar_rolls(df, sym)
    adj = roll_nt8.ajustar(df, rolls, modo="suma")

    # Convertir UTC -> America/New_York vectorizado
    idx_ny = adj.index.tz_localize("UTC").tz_convert("America/New_York")
    ny_date = (idx_ny.year * 10000 + idx_ny.month * 100 + idx_ny.day).to_numpy(dtype=np.int64)
    ny_min = (idx_ny.hour * 60 + idx_ny.minute).to_numpy(dtype=np.int32)

    # Ventana de sesión RTH según tipo de futuro
    min_ini = 510 if sym in ("GC", "6E") else 570   # 08:30 NY para GC/6E, 09:30 NY para índices
    min_fin = 960                                    # 16:00 NY cierre RTH

    in_rth = (ny_min >= min_ini) & (ny_min < min_fin)
    o = adj["o"].to_numpy(dtype=np.float64)[in_rth]
    h = adj["h"].to_numpy(dtype=np.float64)[in_rth]
    l = adj["l"].to_numpy(dtype=np.float64)[in_rth]
    c = adj["c"].to_numpy(dtype=np.float64)[in_rth]
    d_rth = ny_date[in_rth]
    m_rth = ny_min[in_rth] - min_ini

    # Agrupar por fecha NY; filtrar estrictamente HOLDOUT A5 DESC/REP antes de calcular nada
    fechas_unicas, starts = np.unique(d_rth, return_index=True)
    ends = np.append(starts[1:], len(d_rth))
    n_min_esp = min_fin - min_ini  # 390 o 450

    fechas_ok = []
    bars_list = []
    for f, a, b in zip(fechas_unicas, starts, ends):
        fi = int(f)
        if fi >= holdout.HOLDOUT_PRIMERA_SESION_INT:
            continue
        if holdout.a5_bloque(fi) not in ("DESC", "REP"):
            continue
        if (b - a) < int(0.80 * n_min_esp):
            continue
        # Matriz fija (n_min_esp, 4) rellenando por minuto relativo
        mat = np.full((n_min_esp, 4), np.nan, dtype=np.float64)
        ms = m_rth[a:b]
        valid = (ms >= 0) & (ms < n_min_esp)
        mat[ms[valid], 0] = o[a:b][valid]
        mat[ms[valid], 1] = h[a:b][valid]
        mat[ms[valid], 2] = l[a:b][valid]
        mat[ms[valid], 3] = c[a:b][valid]
        # Rellenar huecos aislados M1 causalmente solo con ffill de la misma sesión
        # Solo aceptamos sesiones donde minuto 0 y último minuto son válidos o rellenables
        if not np.isfinite(mat[0, 0]):
            continue
        for col_i in range(4):
            s_col = pd.Series(mat[:, col_i]).ffill().to_numpy()
            mat[:, col_i] = s_col
        if np.any(~np.isfinite(mat)):
            continue
        fechas_ok.append(fi)
        bars_list.append(mat)

    fechas_arr = np.asarray(fechas_ok, dtype=np.int64)
    bars = np.stack(bars_list, axis=0)  # (D_sym, T, 4)
    rth_o = bars[:, 0, 0]
    rth_h = bars[:, :, 1].max(axis=1)
    rth_l = bars[:, :, 2].min(axis=1)
    rth_c = bars[:, -1, 3]
    tr = np.maximum(
        rth_h - rth_l,
        np.maximum(np.abs(rth_h - np.roll(rth_c, 1)), np.abs(rth_l - np.roll(rth_c, 1))),
    )
    tr[0] = rth_h[0] - rth_l[0]
    atr14_prev = pd.Series(tr).rolling(14, min_periods=5).mean().shift(1).to_numpy()

    # Días calendario desde sesión previa para invalidar indicadores multi-día si cruzaron mes HOLDOUT A5
    fechas_dt = [dt.date(f // 10000, f // 100 % 100, f % 100) for f in fechas_arr]
    cal_gap = np.array([99] + [(fechas_dt[i] - fechas_dt[i - 1]).days for i in range(1, len(fechas_dt))], dtype=np.int32)

    return {
        "sym": sym,
        "fechas": fechas_arr,
        "bars": bars,
        "rth_o": rth_o,
        "rth_h": rth_h,
        "rth_l": rth_l,
        "rth_c": rth_c,
        "rng": rth_h - rth_l,
        "atr14_prev": atr14_prev,
        "cal_gap": cal_gap,
        "fric_pts": float(costos.friccion_rt_puntos(sym, "base")),
    }


def _simular_trade_intradia(
    bars_day: np.ndarray,
    t_entry: int,
    direction: int,
    risk_pts: float,
    tp_mult: float,
    fric_pts: float,
) -> float:
    """Simula trade desde open(t_entry) hasta cierre RTH; ante empate SL/TP en vela M1, gana SL."""
    if t_entry >= bars_day.shape[0] - 1 or risk_pts <= 0 or not np.isfinite(risk_pts):
        return np.nan
    entry = float(bars_day[t_entry, 0])
    sl_px = entry - direction * risk_pts
    tp_px = (entry + direction * tp_mult * risk_pts) if tp_mult > 0 else np.nan
    exit_px = float(bars_day[-1, 3])
    for t in range(t_entry, bars_day.shape[0]):
        hi = float(bars_day[t, 1])
        lo = float(bars_day[t, 2])
        if direction > 0:
            hit_sl = lo <= sl_px
            hit_tp = (tp_mult > 0) and (hi >= tp_px)
            if hit_sl:
                exit_px = sl_px
                break
            if hit_tp:
                exit_px = tp_px
                break
        else:
            hit_sl = hi >= sl_px
            hit_tp = (tp_mult > 0) and (lo <= tp_px)
            if hit_sl:
                exit_px = sl_px
                break
            if hit_tp:
                exit_px = tp_px
                break
    gross_pts = direction * (exit_px - entry)
    return (gross_pts - fric_pts) / risk_pts


def _construir_pool_b() -> MR.UniversoDiario:
    """Construye grilla estructurada de 540 celdas con vecinos + Sensor != Ejecución sobre A5 limpio."""
    syms = ("NQ", "ES", "YM", "GC", "6E")
    datos = {s: _extraer_sesiones_m1(s) for s in syms}
    # Intersección estricta de fechas limpias A5 donde todos los activos operaron
    fechas_comunes = datos[syms[0]]["fechas"]
    for s in syms[1:]:
        fechas_comunes = np.intersect1d(fechas_comunes, datos[s]["fechas"])
    fechas_comunes = np.sort(fechas_comunes)
    holdout.exigir_sin_holdout_no_abierto(fechas_comunes.tolist(), "MOTOR_REGIMEN_2ETAPAS")

    # Alinear cada símbolo al eje común
    al: dict[str, dict[str, np.ndarray]] = {}
    for s in syms:
        d = datos[s]
        pos = np.searchsorted(d["fechas"], fechas_comunes)
        fechas_dt = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fechas_comunes]
        cal_gap = np.array([99] + [(fechas_dt[i] - fechas_dt[i - 1]).days for i in range(1, len(fechas_dt))], dtype=np.int32)
        rth_c_p = np.roll(d["rth_c"][pos], 1)
        rth_h_p = np.roll(d["rth_h"][pos], 1)
        rth_l_p = np.roll(d["rth_l"][pos], 1)
        rth_c_3p = np.roll(d["rth_c"][pos], 3)
        # Gap consecutivo válido (sin saltar feriado largo ni mes HOLDOUT A5)
        cont_1 = (cal_gap <= 4)
        cont_3 = cont_1 & (np.roll(cal_gap, 1) <= 4) & (np.roll(cal_gap, 2) <= 4)
        cont_3[:3] = False
        bars = d["bars"][pos]
        rng = d["rng"][pos]
        rng_p = np.roll(rng, 1)
        al[s] = {
            "bars": bars,
            "rth_o": d["rth_o"][pos],
            "rth_c": d["rth_c"][pos],
            "rth_c_prev": rth_c_p,
            "rth_h_prev": rth_h_p,
            "rth_l_prev": rth_l_p,
            "rth_c_3prev": rth_c_3p,
            "atr_prev": d["atr14_prev"][pos],
            "rng_prev": rng_p,
            "cont_1": cont_1,
            "cont_3": cont_3,
            "fric_pts": d["fric_pts"],
            "n_days": len(fechas_comunes),
        }

    d_tot = len(fechas_comunes)
    cols_r, cols_c = [], []
    nombres, familias, instrumentos, sensores = [], [], [], []
    es_cruzado_list, fric_rel_list = [], []
    coords_map: dict[tuple, int] = {}
    celdas_coords: list[tuple] = []

    def _add_col(
        r_vec: np.ndarray,
        c_vec: np.ndarray,
        nom: str,
        fam: str,
        sen: str,
        exe: str,
        frel: float,
        coord: tuple,
    ) -> None:
        idx = len(nombres)
        cols_r.append(r_vec)
        cols_c.append(c_vec)
        nombres.append(nom)
        familias.append(fam)
        instrumentos.append(exe)
        sensores.append(sen)
        es_cruzado_list.append(sen != exe)
        fric_rel_list.append(frel)
        coords_map[coord] = idx
        celdas_coords.append(coord)

    # --- Familia 1: GAP_ATR (self + cross-sensor índices) ---
    pares_gap = [("NQ", "NQ"), ("ES", "ES"), ("YM", "YM"), ("ES", "NQ"), ("NQ", "ES"), ("YM", "NQ")]
    r_gaps = [0.25, 0.45, 0.65, 0.85]
    modos_gap = [1, -1]  # DIR=1, FADE=-1
    sl_atrs = [0.50, 0.75, 1.00]
    for sen, exe in pares_gap:
        ds, de = al[sen], al[exe]
        med_atr = float(np.nanmedian(de["atr_prev"]))
        gap_norm = (ds["rth_o"] - ds["rth_c_prev"]) / ds["atr_prev"]
        valid_day = ds["cont_1"] & de["cont_1"] & np.isfinite(gap_norm) & np.isfinite(de["atr_prev"]) & (de["atr_prev"] > 0)
        for ig, rg in enumerate(r_gaps):
            for im, sg in enumerate(modos_gap):
                for isl, sa in enumerate(sl_atrs):
                    r_v = np.zeros(d_tot, dtype=np.float64)
                    c_v = np.zeros(d_tot, dtype=np.float32)
                    mask = valid_day & (np.abs(gap_norm) >= rg)
                    for d_i in np.flatnonzero(mask):
                        direc = int(np.sign(gap_norm[d_i])) * sg
                        res = _simular_trade_intradia(
                            de["bars"][d_i], 1, direc, sa * float(de["atr_prev"][d_i]), 1.5, de["fric_pts"]
                        )
                        if np.isfinite(res):
                            r_v[d_i] = res
                            c_v[d_i] = 1.0
                    frel = float(de["fric_pts"] / max(sa * med_atr, 1e-9))
                    nom = f"GAP_{sen}>{exe}_r{rg:.2f}_{'DIR' if sg>0 else 'FADE'}_sl{sa:.2f}"
                    _add_col(r_v, c_v, nom, "GAP_ATR", sen, exe, frel, ("GAP_ATR", f"{sen}>{exe}", ig, im, isl))

    # --- Familia 2: ORB (NQ, ES, YM, GC, 6E + cross ES->NQ, NQ->ES) ---
    pares_orb = [("NQ", "NQ"), ("ES", "ES"), ("YM", "YM"), ("GC", "GC"), ("6E", "6E"), ("ES", "NQ"), ("NQ", "ES")]
    orb_mins = [15, 30, 60]
    modos_orb = [1, -1]
    sl_mults = [0.50, 1.00, 1.50]
    for sen, exe in pares_orb:
        ds, de = al[sen], al[exe]
        med_atr = float(np.nanmedian(de["atr_prev"]))
        for iom, om in enumerate(orb_mins):
            # Precalcular primera barra de ruptura del Opening Range en sensor
            or_h = ds["bars"][:, :om, 1].max(axis=1)
            or_l = ds["bars"][:, :om, 2].min(axis=1)
            or_rng_exe = de["bars"][:, :om, 1].max(axis=1) - de["bars"][:, :om, 2].min(axis=1)
            sig_t = np.full(d_tot, -1, dtype=np.int32)
            sig_dir = np.zeros(d_tot, dtype=np.int32)
            for d_i in range(d_tot):
                if not np.isfinite(de["atr_prev"][d_i]) or de["atr_prev"][d_i] <= 0:
                    continue
                cs = ds["bars"][d_i, om:-15, 3]
                hi_hit = np.flatnonzero(cs > or_h[d_i])
                lo_hit = np.flatnonzero(cs < or_l[d_i])
                t_hi = int(hi_hit[0]) + om if len(hi_hit) > 0 else 99999
                t_lo = int(lo_hit[0]) + om if len(lo_hit) > 0 else 99999
                if t_hi < t_lo and t_hi < 99999:
                    sig_t[d_i] = t_hi + 1
                    sig_dir[d_i] = 1
                elif t_lo < t_hi and t_lo < 99999:
                    sig_t[d_i] = t_lo + 1
                    sig_dir[d_i] = -1
            for im, sg in enumerate(modos_orb):
                for isl, sm in enumerate(sl_mults):
                    r_v = np.zeros(d_tot, dtype=np.float64)
                    c_v = np.zeros(d_tot, dtype=np.float32)
                    rks = []
                    for d_i in np.flatnonzero(sig_t >= 0):
                        rk = sm * max(float(or_rng_exe[d_i]), 0.25 * float(de["atr_prev"][d_i]))
                        rks.append(rk)
                        res = _simular_trade_intradia(
                            de["bars"][d_i], int(sig_t[d_i]), int(sig_dir[d_i]) * sg, rk, 1.5, de["fric_pts"]
                        )
                        if np.isfinite(res):
                            r_v[d_i] = res
                            c_v[d_i] = 1.0
                    med_rk = float(np.median(rks)) if rks else med_atr * sm * 0.3
                    frel = float(de["fric_pts"] / max(med_rk, 1e-9))
                    nom = f"ORB_{sen}>{exe}_m{om}_{'BO' if sg>0 else 'FADE'}_sl{sm:.2f}"
                    _add_col(r_v, c_v, nom, "ORB", sen, exe, frel, ("ORB", f"{sen}>{exe}", iom, im, isl))

    # --- Familia 3: MOM_3D (Tendencia / Reversión 3 días en RTH) ---
    pares_mom = [("NQ", "NQ"), ("ES", "ES"), ("YM", "YM"), ("GC", "GC"), ("6E", "6E"),
                 ("ES", "NQ"), ("NQ", "ES"), ("YM", "NQ")]
    z_ths = [0.40, 0.80, 1.20]
    modos_mom = [1, -1]
    for sen, exe in pares_mom:
        ds, de = al[sen], al[exe]
        med_atr = float(np.nanmedian(de["atr_prev"]))
        mom_z = (ds["rth_c_prev"] - ds["rth_c_3prev"]) / (ds["atr_prev"] * np.sqrt(3.0))
        valid_day = ds["cont_3"] & de["cont_1"] & np.isfinite(mom_z) & np.isfinite(de["atr_prev"]) & (de["atr_prev"] > 0)
        for iz, zt in enumerate(z_ths):
            for im, sg in enumerate(modos_mom):
                for isl, sa in enumerate(sl_atrs):
                    r_v = np.zeros(d_tot, dtype=np.float64)
                    c_v = np.zeros(d_tot, dtype=np.float32)
                    mask = valid_day & (np.abs(mom_z) >= zt)
                    for d_i in np.flatnonzero(mask):
                        direc = int(np.sign(mom_z[d_i])) * sg
                        res = _simular_trade_intradia(
                            de["bars"][d_i], 1, direc, sa * float(de["atr_prev"][d_i]), 1.5, de["fric_pts"]
                        )
                        if np.isfinite(res):
                            r_v[d_i] = res
                            c_v[d_i] = 1.0
                    frel = float(de["fric_pts"] / max(sa * med_atr, 1e-9))
                    nom = f"MOM3_{sen}>{exe}_z{zt:.2f}_{'CONT' if sg>0 else 'REV'}_sl{sa:.2f}"
                    _add_col(r_v, c_v, nom, "MOM_3D", sen, exe, frel, ("MOM_3D", f"{sen}>{exe}", iz, im, isl))

    # --- Familia 4: NR_BO (Compresión de volatilidad NR4 / NR7 / NR10) ---
    pares_nr = pares_orb
    n_comps = [4, 7, 10]
    modos_nr = [1, -1]
    for sen, exe in pares_nr:
        ds, de = al[sen], al[exe]
        med_atr = float(np.nanmedian(de["atr_prev"]))
        for inc, nc in enumerate(n_comps):
            roll_min_rng = pd.Series(ds["rng_prev"]).rolling(nc, min_periods=nc).min().to_numpy()
            es_nr = ds["cont_1"] & de["cont_1"] & (ds["rng_prev"] <= roll_min_rng + 1e-12) & np.isfinite(de["atr_prev"]) & (de["atr_prev"] > 0)
            # Primera ruptura del High/Low previo del sensor
            sig_t = np.full(d_tot, -1, dtype=np.int32)
            sig_dir = np.zeros(d_tot, dtype=np.int32)
            for d_i in np.flatnonzero(es_nr):
                cs = ds["bars"][d_i, :-15, 3]
                hi_hit = np.flatnonzero(cs > ds["rth_h_prev"][d_i])
                lo_hit = np.flatnonzero(cs < ds["rth_l_prev"][d_i])
                t_hi = int(hi_hit[0]) if len(hi_hit) > 0 else 99999
                t_lo = int(lo_hit[0]) if len(lo_hit) > 0 else 99999
                if t_hi < t_lo and t_hi < 99999:
                    sig_t[d_i] = t_hi + 1
                    sig_dir[d_i] = 1
                elif t_lo < t_hi and t_lo < 99999:
                    sig_t[d_i] = t_lo + 1
                    sig_dir[d_i] = -1
            for im, sg in enumerate(modos_nr):
                for isl, sa in enumerate(sl_atrs):
                    r_v = np.zeros(d_tot, dtype=np.float64)
                    c_v = np.zeros(d_tot, dtype=np.float32)
                    for d_i in np.flatnonzero(sig_t >= 0):
                        res = _simular_trade_intradia(
                            de["bars"][d_i], int(sig_t[d_i]), int(sig_dir[d_i]) * sg,
                            sa * float(de["atr_prev"][d_i]), 1.5, de["fric_pts"]
                        )
                        if np.isfinite(res):
                            r_v[d_i] = res
                            c_v[d_i] = 1.0
                    frel = float(de["fric_pts"] / max(sa * med_atr, 1e-9))
                    nom = f"NR{nc}_{sen}>{exe}_{'BO' if sg>0 else 'FADE'}_sl{sa:.2f}"
                    _add_col(r_v, c_v, nom, "NR_BO", sen, exe, frel, ("NR_BO", f"{sen}>{exe}", inc, im, isl))

    # Construir vecinos paramétricos inmediatos (±1 en umbral/N o ±1 en SL, manteniendo misma dirección y par)
    vecinos: list[list[int]] = [[] for _ in range(len(nombres))]
    for j, (fam, par, ax1, direc, ax2) in enumerate(celdas_coords):
        nbs = []
        for d1, d2 in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            k = coords_map.get((fam, par, ax1 + d1, direc, ax2 + d2))
            if k is not None:
                nbs.append(k)
        vecinos[j] = nbs

    u = MR.UniversoDiario(
        fechas=fechas_comunes,
        R=np.column_stack(cols_r),
        C=np.column_stack(cols_c),
        nombres=nombres,
        familias=familias,
        instrumentos=instrumentos,
        sensores=sensores,
        es_cruzado=np.asarray(es_cruzado_list, dtype=bool),
        vecinos=vecinos,
        friccion_rel=np.asarray(fric_rel_list, dtype=np.float64),
    )
    MR.validar_universo_sin_holdout(u, exigir_a5=True, familia="MOTOR_REGIMEN_2ETAPAS_POOL_B")
    return u


def _escribir_resumen_md(res: dict) -> Path:
    pa, pb = res["pool_a"], res["pool_b"]
    wa, wb = pa["walk_forward"], pb["walk_forward"]
    na, nb = pa["nulo_sign_flip"], pb["nulo_sign_flip"]

    def _fmt_cands(cands: list[dict]) -> str:
        if not cands:
            return "_Ninguna candidata pasó BH/Simes en la ventana más reciente._\n"
        lines = [
            "| Candidata | Familia | Sensor -> Ejec | Ops IS | t_ses IS | Meseta | Ops REP | R/ses REP | t_ses REP | q_BH |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for c in cands:
            cruz = f"{c['sensor']}->{c['instrumento']}" if c["es_cruzado"] else c["instrumento"]
            lines.append(
                f"| `{c['nombre']}` | {c['familia']} | {cruz} | {c['is_n_ops']} | {c['is_t_ses']:.2f} | "
                f"{c['meseta']:.2f} | {c['rep_n_ops']} | {c['rep_mu_r']:+.3f} R | {c['rep_t_ses']:.2f} | {c['rep_q_bh']:.3f} |"
            )
        return "\n".join(lines) + "\n"

    md = f"""# Resultados del Motor de Régimen en 2 Etapas (`MOTOR_REGIMEN_2ETAPAS`)

Fecha: `2026-12-07` | Script: `tools/run_motor_regimen_2etapas.py` | Módulo: `edgelab/research/motor_regimen_2etapas.py`
Gobernanza: **0 sesiones `>= 2026-10-01`**; **Pool B** restringido estrictamente a bloques **`DESC + REP` de `HOLDOUT A5`**.

---

## 1. Comparación central: Motor 2 Etapas vs Controles (Walk-Forward OOS)

| Métrica (`VIVO` OOS no solapado) | **Pool A: 100 Estrategias EdgeLab** (`2019-07..2026-09`) | **Pool B: Grilla 540 Celdas + Cruzados** (`2015..2026-09` A5) |
|---|---:|---:|
| Folds evaluados (`% folds activos >= 1 surv`) | `{wa['n_folds']}` (`{wa['cartera_condicional']['pct_folds_activos']:.1f}%`) | `{wb['n_folds']}` (`{wb['cartera_condicional']['pct_folds_activos']:.1f}%`) |
| Sobrevivientes medios por fold (`Real` vs **`Nulo Sign-Flip`**) | **`{wa['media_surv_por_fold']:.2f}`** vs `{na['null_surv_por_fold_media']:.2f}` | **`{wb['media_surv_por_fold']:.2f}`** vs `{nb['null_surv_por_fold_media']:.2f}` |
| **FDR empírico de sobreajuste (`nulo / real`)** | **`{na['fdr_empirico_sobreajuste']*100:.1f}%`** | **`{nb['fdr_empirico_sobreajuste']*100:.1f}%`** |
| **Motor 2 Etapas (Incondicional)** — Sharpe (`R total`, `MDD`) | **`{wa['cartera_uncond']['motor_2etapas']['sharpe_anual']:.2f}`** (`{wa['cartera_uncond']['motor_2etapas']['r_total']:+.1f} R`, `{wa['cartera_uncond']['motor_2etapas']['mdd_r']:.1f}`) | **`{wb['cartera_uncond']['motor_2etapas']['sharpe_anual']:.2f}`** (`{wb['cartera_uncond']['motor_2etapas']['r_total']:+.1f} R`, `{wb['cartera_uncond']['motor_2etapas']['mdd_r']:.1f}`) |
| **Motor 2 Etapas (Condicional activo)** — Sharpe | **`{wa['cartera_condicional']['motor_2etapas_cond']['sharpe_anual']:.2f}`** | **`{wb['cartera_condicional']['motor_2etapas_cond']['sharpe_anual']:.2f}`** |
| Control 2: **Estático Match** (misma `n`) — Sharpe | `{wa['cartera_uncond']['ctrl_estatico_match']['sharpe_anual']:.2f}` (Cond `{wa['cartera_condicional']['estatico_match_cond']['sharpe_anual']:.2f}`) | `{wb['cartera_uncond']['ctrl_estatico_match']['sharpe_anual']:.2f}` (Cond `{wb['cartera_condicional']['estatico_match_cond']['sharpe_anual']:.2f}`) |
| Control 2b: **Estático Fijo Top-5** — Sharpe | `{wa['cartera_uncond']['ctrl_estatico_fijo']['sharpe_anual']:.2f}` | `{wb['cartera_uncond']['ctrl_estatico_fijo']['sharpe_anual']:.2f}` |
| Control 3: **1 Etapa (sin réplica Etapa 2)** — Sharpe | `{wa['cartera_uncond']['ctrl_1etapa']['sharpe_anual']:.2f}` | `{wb['cartera_uncond']['ctrl_1etapa']['sharpe_anual']:.2f}` |
| Ablación: **Sin filtro de meseta** — Sharpe (`surv/fold`) | N/A (sin grilla) | `{wb['cartera_uncond']['ctrl_sin_meseta']['sharpe_anual']:.2f}` (`{wb['media_surv_sin_meseta']:.2f}`) |
| Control **Azar** (universo elegible) — Sharpe | `{wa['cartera_uncond']['ctrl_azar']['sharpe_anual']:.2f}` | `{wb['cartera_uncond']['ctrl_azar']['sharpe_anual']:.2f}` |
| Control 1: **Nulo Sign-Flip (`B={na['B']}`)** — Sharpe mediana / q95 | `{na['null_sharpe_mediana']:.2f}` / `{na['null_sharpe_q95']:.2f}` | `{nb['null_sharpe_mediana']:.2f}` / `{nb['null_sharpe_q95']:.2f}` |
| **`p_regimen` (Sharpe / R medio vs Nulo Sign-Flip)** | **`{na['p_regimen_sharpe']:.4f}`** / `{na['p_regimen_r_medio']:.4f}` | **`{nb['p_regimen_sharpe']:.4f}`** / `{nb['p_regimen_r_medio']:.4f}` |
| Retención post-descubrimiento (`VIVO / IS` y `VIVO / REP`) | `{wa['retencion']['ratio_vivo_vs_is']*100:.1f}%` / `{wa['retencion']['ratio_vivo_vs_rep']*100:.1f}%` | `{wb['retencion']['ratio_vivo_vs_is']*100:.1f}%` / `{wb['retencion']['ratio_vivo_vs_rep']*100:.1f}%` |
| **Vida media empírica** (primer mes `< 50%` del pico `+1..+3m`) | `{wa['vida_media_meses']}` meses | `{wb['vida_media_meses']}` meses |

---

## 2. Curva de decaimiento mes a mes en VIVO (`+1m .. +12m`, R mensual por estrategia)

### Pool A (`SERIES_DIARIAS`, `W_is=189d`, `W_rep=84d`)
| Mes `+m` | Folds | Motor 2 Etapas | Ctrl 1 Etapa | Ctrl Estático | Ctrl Azar | `% estrategias +` |
|---:|---:|---:|---:|---:|---:|---:|
"""
    for f in wa["curva_decay"]:
        m2 = f"{f['motor_2etapas']:+.3f}" if f["motor_2etapas"] is not None else "—"
        m1 = f"{f['ctrl_1etapa']:+.3f}" if f["ctrl_1etapa"] is not None else "—"
        me = f"{f['ctrl_estatico']:+.3f}" if f["ctrl_estatico"] is not None else "—"
        ma = f"{f['ctrl_azar']:+.3f}" if f["ctrl_azar"] is not None else "—"
        pp = f"{f['pct_estrategias_pos_2et']:.1f}%" if f["pct_estrategias_pos_2et"] is not None else "—"
        md += f"| +{f['mes']} | {f['n_folds_2et']} | **{m2}** | {m1} | {me} | {ma} | {pp} |\n"

    md += """
### Pool B (`M1 540 celdas`, `W_is=180d`, `W_rep=84d`)
| Mes `+m` | Folds | Motor 2 Etapas | Cruzados (`Sen!=Ej`) | Propios | Ctrl 1 Etapa | Ctrl Estático | `% estrategias +` |
|---:|---:|---:|---:|---:|---:|---:|---:|
"""
    for f in wb["curva_decay"]:
        m2 = f"{f['motor_2etapas']:+.3f}" if f["motor_2etapas"] is not None else "—"
        mc = f"{f['cruzados_2etapas']:+.3f}" if f["cruzados_2etapas"] is not None else "—"
        mp = f"{f['propios_2etapas']:+.3f}" if f["propios_2etapas"] is not None else "—"
        m1 = f"{f['ctrl_1etapa']:+.3f}" if f["ctrl_1etapa"] is not None else "—"
        me = f"{f['ctrl_estatico']:+.3f}" if f["ctrl_estatico"] is not None else "—"
        pp = f"{f['pct_estrategias_pos_2et']:.1f}%" if f["pct_estrategias_pos_2et"] is not None else "—"
        md += f"| +{f['mes']} | {f['n_folds_2et']} | **{m2}** | {mc} | {mp} | {m1} | {me} | {pp} |\n"

    md += """
---

## 3. Reglas de corte temprano en VIVO (`kill-switch` / e-proceso sobre horizonte 6m)

| Regla | Pool A: R medio / Sharpe / % cortadas | Pool B: R medio / Sharpe / % cortadas |
|---|---|---|
"""
    ca, cb = wa["cortes_vivo"]["reglas"], wb["cortes_vivo"]["reglas"]
    for nom in ca:
        ra, rb = ca[nom], cb.get(nom, {})
        sa = f"{ra['r_medio_estrategia']:+.3f} / {ra['sharpe_por_estrategia']:.2f} / {ra['pct_cortadas']:.1f}%"
        sb = f"{rb['r_medio_estrategia']:+.3f} / {rb['sharpe_por_estrategia']:.2f} / {rb['pct_cortadas']:.1f}%" if rb else "—"
        md += f"| `{nom}` | {sa} | {sb} |\n"

    ha, hb = pa["candidatos_hoy"], pb["candidatos_hoy"]
    md += f"""
---

## 4. Candidatas de Régimen generadas HOY (corte limpio pre-holdout `<= 2026-09-30`)

### Pool A (`IS={ha['ventana_is'][0]}..{ha['ventana_is'][1]}`, `REP={ha['ventana_rep'][0]}..{ha['ventana_rep'][1]}`, `p_Simes={ha['p_simes_lote']:.4f}`)
{_fmt_cands(ha['candidatos'])}

### Pool B (`IS={hb['ventana_is'][0]}..{hb['ventana_is'][1]}`, `REP={hb['ventana_rep'][0]}..{hb['ventana_rep'][1]}`, `p_Simes={hb['p_simes_lote']:.4f}`)
{_fmt_cands(hb['candidatos'])}
"""
    ruta_md = OUT_DIR / "RESULTADO_MOTOR_REGIMEN.md"
    ruta_md.write_text(md, encoding="utf-8")
    return ruta_md


def main() -> None:
    t0 = time.perf_counter()
    print("[1/4] Cargando Pool A (100 estrategias EdgeLab)...", flush=True)
    ua = _cargar_pool_a()
    print(f"      Pool A: D={len(ua.fechas)} ({ua.fechas[0]}..{ua.fechas[-1]}), M={ua.R.shape[1]}", flush=True)

    wf_a = MR.ejecutar_walk_forward(
        ua, w_is=189, w_rep=84, paso=21, meses_decay=12, dias_mes=21, k_top=15,
        min_ops_is=20, min_dias_is=18, min_ops_rep=10, min_dias_rep=8,
        max_friccion_rel=1.0, min_meseta=0.0, max_por_grupo=2, alpha_bh=0.15, exigir_a5=False,
    )
    print(f"[2/4] Corriendo Nulo Sign-Flip Pool A (B=100)...", flush=True)
    null_a = MR.nulo_volteo_sesion(
        ua, wf_a, B=100, seed=20261207, w_is=189, w_rep=84, paso=21, k_top=15,
        min_ops_is=20, min_dias_is=18, min_ops_rep=10, min_dias_rep=8,
        max_friccion_rel=1.0, min_meseta=0.0, max_por_grupo=2, alpha_bh=0.15,
    )
    wf_a_12_6 = MR.ejecutar_walk_forward(
        ua, w_is=252, w_rep=126, paso=21, meses_decay=12, dias_mes=21, k_top=15,
        min_ops_is=25, min_dias_is=22, min_ops_rep=15, min_dias_rep=12,
        max_friccion_rel=1.0, min_meseta=0.0, max_por_grupo=2, alpha_bh=0.15, exigir_a5=False,
    )
    hoy_a = MR.generar_candidatos_hoy(
        ua, w_is=189, w_rep=84, k_top=15, min_ops_is=20, min_dias_is=18,
        min_ops_rep=10, min_dias_rep=8, max_friccion_rel=1.0, min_meseta=0.0,
        max_por_grupo=2, alpha_bh=0.15, exigir_a5=False,
    )

    print("[3/4] Construyendo Pool B (M1 540 celdas + Sensor != Ejecución en A5 DESC+REP)...", flush=True)
    ub = _construir_pool_b()
    print(f"      Pool B: D={len(ub.fechas)} ({ub.fechas[0]}..{ub.fechas[-1]}), M={ub.R.shape[1]}, cruzados={int(ub.es_cruzado.sum())}", flush=True)

    wf_b = MR.ejecutar_walk_forward(
        ub, w_is=180, w_rep=84, paso=21, meses_decay=12, dias_mes=21, k_top=20,
        min_ops_is=20, min_dias_is=20, min_ops_rep=10, min_dias_rep=10,
        max_friccion_rel=0.08, min_meseta=0.50, max_por_grupo=2, alpha_bh=0.15, exigir_a5=True,
    )
    print(f"[4/4] Corriendo Nulo Sign-Flip Pool B (B=100)...", flush=True)
    null_b = MR.nulo_volteo_sesion(
        ub, wf_b, B=100, seed=20261208, w_is=180, w_rep=84, paso=21, k_top=20,
        min_ops_is=20, min_dias_is=20, min_ops_rep=10, min_dias_rep=10,
        max_friccion_rel=0.08, min_meseta=0.50, max_por_grupo=2, alpha_bh=0.15,
    )
    hoy_b = MR.generar_candidatos_hoy(
        ub, w_is=180, w_rep=84, k_top=20, min_ops_is=20, min_dias_is=20,
        min_ops_rep=10, min_dias_rep=10, max_friccion_rel=0.08, min_meseta=0.50,
        max_por_grupo=2, alpha_bh=0.15, exigir_a5=True,
    )

    res_total = {
        "pool_a": {
            "meta": {"D": int(len(ua.fechas)), "M": int(ua.R.shape[1]), "rango": [int(ua.fechas[0]), int(ua.fechas[-1])]},
            "walk_forward": wf_a,
            "walk_forward_12m_6m": {
                "cartera_uncond": wf_a_12_6["cartera_uncond"],
                "media_surv_por_fold": wf_a_12_6["media_surv_por_fold"],
                "vida_media_meses": wf_a_12_6["vida_media_meses"],
            },
            "nulo_sign_flip": null_a,
            "candidatos_hoy": hoy_a,
        },
        "pool_b": {
            "meta": {"D": int(len(ub.fechas)), "M": int(ub.R.shape[1]), "cruzados": int(ub.es_cruzado.sum()), "rango": [int(ub.fechas[0]), int(ub.fechas[-1])]},
            "walk_forward": wf_b,
            "nulo_sign_flip": null_b,
            "candidatos_hoy": hoy_b,
        },
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    json_path = OUT_DIR / "RESULTADOS.json"
    json_path.write_text(json.dumps(res_total, indent=1, default=float), encoding="utf-8")
    md_path = _escribir_resumen_md(res_total)

    dt_s = time.perf_counter() - t0
    print(f"OK en {dt_s:.1f}s -> {md_path}")


if __name__ == "__main__":
    main()
