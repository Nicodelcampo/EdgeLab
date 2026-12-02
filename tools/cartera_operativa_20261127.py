#!/usr/bin/env python3
"""PLAN_ESPIRAL #6: Cartera Operativa Calibrada en Vivo por Cuenta + Protocolo Congelado de Forward.

Designa la asignacion operativa realista de EdgeLab usando Sharpes esperados en vivo (NO los historicos
de desarrollo/backtest) repartida por cuenta:
  1. FTMO Swing 100K (Carril2_Sell16 con MTM diario + minimo intradia reconstruidos desde M1 D1)
  2. Cuenta Propia Swing (ETFs / IBKR / CFDs: Solo Carril2 vs 75/25 Bayes Calibrado con Macro_RP)
  3. LucidFlex 150K (flat 16:40 ET, DLL intradia $2,700: sensibilidad de TR_NUCLEO, INTRA8, DIVERSIFICADA10)
  4. Binance Futures USDT-M (Piloto Cripto_v3 + Cripto_OFI desapalancado, capital minimo por MIN_NOTIONAL)
  5. Cartera Maestra Integrada + Kelly Fraccionario Bayesiano + Protocolo EProceso congelado.

Gobernanza:
  - CERO pruebas estadisticas nuevas (no toca TRIAL_REGISTRY_GLOBAL.jsonl ni HOLDOUT_VENTANAS.jsonl).
  - CERO lecturas de TERMINAL >= 2026-10-01 ni holdouts no abiertos (validado via exigir_sin_holdout_no_abierto).
  - CERO poda o re-optimizacion post hoc sobre canastas congeladas.

Uso:
  python -u tools/cartera_operativa_20261127.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import cartera_lucid as CL  # noqa: E402
import intradia_min_cartera as IM  # noqa: E402
from datos import ruta  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.funnel.secuencial import EProceso  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.research import sqx_catalogo as Q  # noqa: E402
from m1_largo import cargar as cargar_m1  # noqa: E402

OUT = ROOT / "docs/research/cartera_operativa_20261127"
OUT.mkdir(parents=True, exist_ok=True)
CUTOFF_INT = 20260930
CUTOFF_TS = pd.Timestamp("2026-09-30")

CREENCIAS = {
    "Carril2_Sell16": {"nulo": 0.00, "pesimista": 0.35, "base": 0.50, "optimista": 0.65, "ref_ho": 1.06},
    "Macro_RP_Canasta": {"nulo": 0.00, "pesimista": 0.10, "base": 0.25, "optimista": 0.38, "ref_ho": 0.38},
    "Cripto_v3_Canasta": {"nulo": 0.00, "pesimista": 0.00, "base": 0.25, "optimista": 0.45, "ref_ho": 0.49},
    "Cripto_OFI_Canasta": {"nulo": 0.00, "pesimista": 0.05, "base": 0.35, "optimista": 0.55, "ref_ho": 1.13},
}
CME_SHARPES = [0.00, 0.25, 0.40, 0.60, 0.80, 1.10]


# ------------------------------------------------------------------------------------------------- helpers
def _assert_cutoff_index(idx: pd.Index, familia: str) -> None:
    if len(idx) == 0:
        raise ValueError(f"Serie vacia para {familia}")
    fechas = pd.to_datetime(idx).strftime("%Y%m%d").astype(int).tolist()
    if max(fechas) > CUTOFF_INT:
        raise ValueError(f"Violacion TERMINAL en {familia}: max={max(fechas)} > {CUTOFF_INT}")
    exigir_sin_holdout_no_abierto(fechas, familia)


def recentrar_serie(
    r: np.ndarray,
    sh_tgt: float,
    ann: float = 252.0,
    r_low: np.ndarray | None = None,
) -> Tuple[np.ndarray, np.ndarray | None]:
    """Desplaza la media diaria manteniendo intactas vol, asimetria, colas y autocorrelacion."""
    y = np.asarray(r, dtype=np.float64)
    sd = float(np.std(y, ddof=1))
    mu_tgt = sh_tgt * sd / math.sqrt(ann)
    sh = mu_tgt - float(np.mean(y))
    y_cal = y + sh
    if r_low is None:
        return y_cal, None
    yl = np.asarray(r_low, dtype=np.float64) + sh
    yl = np.minimum(yl, np.minimum(y_cal, 0.0))
    return y_cal, yl


def _stats_serie_diaria(r: np.ndarray, ann: float = 252.0) -> dict:
    y = np.asarray(r, dtype=np.float64)
    mu = float(np.mean(y))
    sd = float(np.std(y, ddof=1))
    sh = (mu / sd) * math.sqrt(ann) if sd > 0 else 0.0
    c = np.cumsum(y)
    pk = np.maximum.accumulate(np.r_[0.0, c])[1:]
    mdd = float(np.min(c - pk))
    return {
        "n_dias": int(len(y)),
        "sharpe_anual": round(sh, 3),
        "vol_anual": round(sd * math.sqrt(ann), 4),
        "ret_anual": round(mu * ann, 4),
        "mdd": round(mdd, 4),
        "peor_dia": round(float(np.min(y)), 4),
        "p01_dia": round(float(np.percentile(y, 1)), 4),
    }


# ------------------------------------------------------------------------------------------------- 1. Carril 2 MTM
def construir_carril2_mtm() -> dict:
    """Reconstruye el MTM diario exacto y el minimo intradia de Carril2_Sell16 sobre D1 CME."""
    pesos = json.loads((ROOT / "docs/research/canasta_amplia_20261127/PESOS_CARRIL2_SELLADA.json").read_text(encoding="utf-8"))
    canon = pd.read_csv(ROOT / "docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz", index_col=0, parse_dates=True)
    ops = pd.read_csv(ROOT / "docs/research/confianza_sin_forward_20261127/OPS_H3_PLACEBO.csv.gz")

    reg = ops[(ops["tipo"] == "regla") & (ops["serie"].isin(pesos.keys()))].copy()
    if int(reg["fecha_sal"].max()) > CUTOFF_INT:
        raise ValueError(f"Carril2 OPS supera {CUTOFF_INT}")
    exigir_sin_holdout_no_abierto(reg["fecha"].astype(int).tolist() + reg["fecha_sal"].astype(int).tolist(), "CARRIL2_A5")
    reg["inst"] = reg["serie"].str.split("_").str[-1]
    reg["w"] = reg["serie"].map(pesos).astype(float)

    # Cargar barras D1 de los 5 instrumentos CME cortadas <= 2026-09-30
    bars_map: Dict[str, dict] = {}
    all_fechas: set[int] = set()
    for inst in sorted(reg["inst"].unique()):
        D = cargar_m1(inst, ruta("M1NT8"))
        B = Q.barras_desde_m1(D, "D1")
        B = B[B["fecha"] <= CUTOFF_INT].copy()
        f_arr = B["fecha"].to_numpy(np.int64)
        bars_map[inst] = {
            "fecha": f_arr,
            "c": B["c"].to_numpy(np.float64),
            "l": B["l"].to_numpy(np.float64),
            "pos": {int(x): i for i, x in enumerate(f_arr)},
        }
        all_fechas.update(int(x) for x in f_arr)

    cal_int = np.array(sorted(all_fechas), dtype=np.int64)
    cal_idx = pd.to_datetime(cal_int.astype(str), format="%Y%m%d")
    pos_cal = {int(f): i for i, f in enumerate(cal_int)}
    N_d = len(cal_int)

    mtm_wR = np.zeros(N_d, dtype=np.float64)
    low_wR = np.zeros(N_d, dtype=np.float64)
    realized_wR = np.zeros(N_d, dtype=np.float64)
    open_w = np.zeros(N_d, dtype=np.float64)
    open_eq_w = np.zeros(N_d, dtype=np.float64)
    gross_per_100 = np.zeros(N_d, dtype=np.float64)  # nocional USD con R_base=100

    for row in reg.itertuples(index=False):
        rg = abs(float(row.entrada) - float(row.stop0))
        if rg <= 0:
            continue
        inst = row.inst
        bm = bars_map[inst]
        i0 = bm["pos"].get(int(row.fecha))
        i1 = bm["pos"].get(int(row.fecha_sal))
        if i0 is None or i1 is None or i1 < i0:
            raise ValueError(f"Fecha fuera de barras D1 para {inst}: {row.fecha} -> {row.fecha_sal}")

        lado = float(row.lado)
        w = float(row.w)
        R_tr_w = float(row.R)                   # OPS_H3_PLACEBO.R ya viene multiplicada por w = PESOS_CARRIL2_SELLADA
        R_tr = R_tr_w / w
        fric_R = (lado * (float(row.salida_px) - float(row.entrada)) / rg) - R_tr
        notional_per_100 = w * 100.0 * (float(row.entrada) / rg)

        j_out = pos_cal[int(bm["fecha"][i1])]
        realized_wR[j_out] += R_tr_w

        v_prev = 0.0
        c_arr = bm["c"]
        l_arr = bm["l"]
        ent = float(row.entrada)

        for k in range(i0, i1 + 1):
            f_k = int(bm["fecha"][k])
            jk = pos_cal[f_k]
            if k == i1:
                v_curr = R_tr
            else:
                v_curr = lado * (c_arr[k] - ent) / rg - fric_R

            dv = v_curr - v_prev
            if k == i0:
                d_low_raw = lado * (l_arr[k] - ent) / rg - fric_R
                d_low = min(dv, d_low_raw)
            else:
                d_low_raw = lado * (l_arr[k] - c_arr[k - 1]) / rg
                d_low = min(dv, d_low_raw)

            mtm_wR[jk] += w * dv
            low_wR[jk] += w * d_low
            gross_per_100[jk] += notional_per_100
            if k < i1:  # posicion abierta al cierre hacia el dia siguiente
                open_w[jk] += w
                if inst != "GC":
                    open_eq_w[jk] += w
            v_prev = v_curr

    err_tel_ops = float(abs(mtm_wR.sum() - realized_wR.sum()))
    err_tel_canon = float(abs(mtm_wR.sum() - float(canon["Carril2_Sell16_Canonica"].sum())))
    if err_tel_ops > 1e-6 or err_tel_canon > 1e-3:
        raise AssertionError(f"Fallo telescopico MTM Carril2: ops={err_tel_ops}, canon={err_tel_canon}")

    # Stops 2024-2026 reales en 1 micro CME
    micro_map = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC"}
    pv_map = {k: costos.tick_value_usd(v) / costos.tick_size(v) for k, v in micro_map.items()}
    reg["stop_pts"] = (reg["entrada"] - reg["stop0"]).abs()
    reg["stop_usd_1m"] = reg["stop_pts"] * reg["inst"].map(pv_map)
    r24 = reg[reg["fecha_sal"] >= 20240101]
    stops_24_26 = {}
    for inst, grp in r24.groupby("inst"):
        stops_24_26[inst] = {
            "micro": micro_map[inst],
            "n_ops": int(len(grp)),
            "stop_pts_med": round(float(grp["stop_pts"].median()), 1),
            "stop_usd_1m_med": round(float(grp["stop_usd_1m"].median()), 1),
            "stop_usd_1m_p90": round(float(np.percentile(grp["stop_usd_1m"], 90)), 1),
            "barras_med": round(float(grp["barras"].median()), 1),
        }

    # Notional multiplier promedio por wR (entry/stop)
    reg["notional_mult"] = reg["w"] * (reg["entrada"] / reg["stop_pts"].clip(lower=1e-6))

    s_mtm = pd.Series(mtm_wR, index=cal_idx, name="Carril2_MTM_wR")
    s_low = pd.Series(low_wR, index=cal_idx, name="Carril2_Low_wR")
    s_gross100 = pd.Series(gross_per_100, index=cal_idx)

    # Gap shocks overnight usando exposicion equity abierta al cierre
    gap_5pct_wr_p95 = float(np.percentile(open_eq_w, 95)) * 0.05 * float(np.median(reg[reg["inst"] != "GC"]["entrada"] / reg[reg["inst"] != "GC"]["stop_pts"]))

    diag = {
        "n_trades": int(len(reg)),
        "n_dias": int(N_d),
        "err_telescopico_ops": round(err_tel_ops, 9),
        "err_telescopico_canonica": round(err_tel_canon, 6),
        "sum_wR_canonica": round(float(canon["Carril2_Sell16_Canonica"].sum()), 4),
        "sd_diaria_mtm_wR": round(float(s_mtm.std(ddof=1)), 4),
        "vol_anual_wR": round(float(s_mtm.std(ddof=1) * math.sqrt(252)), 2),
        "peor_dia_mtm_wR": round(float(s_mtm.min()), 3),
        "peor_intradia_low_wR": round(float(s_low.min()), 3),
        "mdd_mtm_wR": round(float((s_mtm.cumsum() - np.maximum.accumulate(np.r_[0.0, s_mtm.cumsum()])[1:]).min()), 2),
        "open_w_mean": round(float(open_w.mean()), 2),
        "open_w_p95": round(float(np.percentile(open_w, 95)), 2),
        "open_w_max": round(float(open_w.max()), 2),
        "open_eq_w_p95": round(float(np.percentile(open_eq_w, 95)), 2),
        "open_eq_w_max": round(float(open_eq_w.max()), 2),
        "gap_5pct_eq_p95_wR": round(gap_5pct_wr_p95, 2),
        "notional_p95_per_R100_usd": round(float(np.percentile(s_gross100, 95)), 0),
        "notional_max_per_R100_usd": round(float(s_gross100.max()), 0),
        "stops_2024_2026_1micro": stops_24_26,
    }
    return {"mtm": s_mtm, "low": s_low, "gross100": s_gross100, "open_eq_w": open_eq_w, "diag": diag}


# ------------------------------------------------------------------------------------------------- 2. Simuladores
@njit(cache=False)
def _mc_ftmo_100k(y_usd, ym_usd, n_paths, seed):
    """FTMO Swing 100K exacto: fee $580 (refund 1er payout), P1 +$10k (>=4d), P2 +$5k (>=4d), DLL -$5k, ML -$10k fijo."""
    L = len(y_usd)
    fee = 580.0
    p1 = 0
    p2 = 0
    cob_n = 0
    q_dll = 0
    q_ml = 0
    ev_tot = 0.0
    wins = 0
    dias_tot = 0.0

    for k in range(n_paths):
        s = (seed + k * 2654435761) & 0xFFFFFFFF
        pos = 0
        rem = 0
        phase = 1
        eq = 0.0
        d_ph = 0
        d_all = 0
        ret = 0.0
        payouts = 0
        broke = False

        for _ in range(600):
            if rem == 0:
                s = (1664525 * s + 1013904223) & 0xFFFFFFFF
                pos = int(s % L)
                rem = 10
            idx = (pos + (10 - rem)) % L
            rem -= 1

            dy = y_usd[idx]
            dm = ym_usd[idx]
            if dy < dm:
                dm = dy
            if dm > 0.0:
                dm = 0.0

            if dm <= -5000.0:
                q_dll += 1
                broke = True
                break
            if eq + dm <= -10000.0:
                q_ml += 1
                broke = True
                break

            eq += dy
            d_ph += 1
            d_all += 1

            if phase == 1 and eq >= 10000.0 and d_ph >= 4:
                p1 += 1
                phase = 2
                eq = 0.0
                d_ph = 0
            elif phase == 2 and eq >= 5000.0 and d_ph >= 4:
                p2 += 1
                phase = 3
                eq = 0.0
                d_ph = 0
            elif phase == 3 and d_ph >= 10:
                if eq >= 1000.0:
                    ret += 0.80 * eq + (fee if payouts == 0 else 0.0)
                    eq = 0.0
                    payouts += 1
                d_ph = 0
                if payouts >= 6:
                    break

        if payouts > 0:
            cob_n += 1
        net = ret - fee
        ev_tot += net
        if net > 0.0:
            wins += 1
        dias_tot += d_all if broke or payouts > 0 else d_all

    ev_mean = ev_tot / n_paths
    d_mean = dias_tot / n_paths
    return (
        p1 / n_paths,
        p2 / n_paths,
        cob_n / n_paths,
        ev_mean,
        ev_mean / max(1.0, d_mean) * 21.0,
        wins / n_paths,
        q_dll / n_paths,
        q_ml / n_paths,
        d_mean,
    )


@njit(cache=False)
def _mc_propia_tails(y, n_days, n_paths, seed):
    """Block bootstrap (bloques de 10 sesiones) para retornos acumulados y MDD sobre cuenta propia."""
    L = len(y)
    rets = np.empty(n_paths, dtype=np.float64)
    mdds = np.empty(n_paths, dtype=np.float64)
    worst_days = np.empty(n_paths, dtype=np.float64)

    for k in range(n_paths):
        s = (seed + k * 2654435761) & 0xFFFFFFFF
        eq = 0.0
        pk = 0.0
        mdd = 0.0
        wd = 0.0
        pos = 0
        rem = 0
        for _ in range(n_days):
            if rem == 0:
                s = (1664525 * s + 1013904223) & 0xFFFFFFFF
                pos = int(s % L)
                rem = 10
            idx = (pos + (10 - rem)) % L
            rem -= 1
            dy = y[idx]
            if dy < wd:
                wd = dy
            eq += dy
            if eq > pk:
                pk = eq
            if eq - pk < mdd:
                mdd = eq - pk
        rets[k] = eq
        mdds[k] = mdd
        worst_days[k] = wd
    return rets, mdds, worst_days


def _resumen_tails(rets: np.ndarray, mdds: np.ndarray, wds: np.ndarray) -> dict:
    return {
        "ret_mean_pct": round(float(np.mean(rets) * 100), 2),
        "ret_p10_pct": round(float(np.percentile(rets, 10) * 100), 2),
        "ret_p50_pct": round(float(np.percentile(rets, 50) * 100), 2),
        "ret_p90_pct": round(float(np.percentile(rets, 90) * 100), 2),
        "p_pos": round(float(np.mean(rets > 0)), 4),
        "mdd_p50_pct": round(float(np.percentile(mdds, 50) * 100), 2),
        "mdd_p95_pct": round(float(np.percentile(mdds, 5) * 100), 2),
        "mdd_p99_pct": round(float(np.percentile(mdds, 1) * 100), 2),
        "peor_dia_p99_pct": round(float(np.percentile(wds, 1) * 100), 2),
    }


def simular_ftmo(c2: dict, n_paths: int = 20000) -> dict:
    mtm = c2["mtm"].to_numpy(np.float64)
    low = c2["low"].to_numpy(np.float64)
    r_grid = [100, 150, 200, 250, 300, 400, 500, 600]
    sh_grid = [0.00, 0.35, 0.50, 0.65, 1.06]
    notional_p95_100 = c2["diag"]["notional_p95_per_R100_usd"]
    notional_max_100 = c2["diag"]["notional_max_per_R100_usd"]

    filas = []
    ev0_by_r = {}
    for sh in sh_grid:
        y_cal, yl_cal = recentrar_serie(mtm, sh, ann=252.0, r_low=low)
        for rb in r_grid:
            p1, p2, cob, ev, ev_m, pw, qd, qm, d_m = _mc_ftmo_100k(y_cal * rb, yl_cal * rb, n_paths, 20261127)
            if sh == 0.0:
                ev0_by_r[rb] = (ev, ev_m)
            v_net = ev - ev0_by_r[rb][0]
            v_mes = ev_m - ev0_by_r[rb][1]
            lev_p95 = (notional_p95_100 * (rb / 100.0)) / 100_000.0
            lev_max = (notional_max_100 * (rb / 100.0)) / 100_000.0
            filas.append({
                "sh_vivo": sh,
                "R_base_usd": rb,
                "p_p1": round(p1, 4),
                "p_p2": round(p2, 4),
                "p_cobrar": round(cob, 4),
                "p_ganar": round(pw, 4),
                "ev_neto": round(ev, 1),
                "ev_mes": round(ev_m, 1),
                "ventaja_neta": round(v_net, 1),
                "ventaja_mes": round(v_mes, 1),
                "dias_medios": round(d_m, 1),
                "p_quiebra_dll": round(qd, 4),
                "p_quiebra_ml": round(qm, 4),
                "lev_p95": round(lev_p95, 2),
                "margin_pico_1a15_pct": round(lev_max / 15.0 * 100.0, 1),
            })

    base_rows = [f for f in filas if f["sh_vivo"] == 0.50]
    opt_base = max(base_rows, key=lambda x: x["ventaja_mes"])
    return {
        "n_paths": n_paths,
        "tabla": filas,
        "recomendado_sh050": opt_base,
    }


def simular_propia(c2: dict, macro_s: pd.Series, n_paths: int = 20000) -> dict:
    # Ventana comun DESC+REP de ambos para preservacion exacta de co-movimientos diarios
    c2_mtm = c2["mtm"]
    idx_com = c2_mtm.index.intersection(macro_s.index)
    r_c2 = c2_mtm.reindex(idx_com).fillna(0.0).to_numpy(np.float64)
    r_mc = macro_s.reindex(idx_com).fillna(0.0).to_numpy(np.float64)

    sd_c2 = float(np.std(r_c2, ddof=1)) * math.sqrt(252.0)
    sd_mc = float(np.std(r_mc, ddof=1)) * math.sqrt(252.0)
    u_c2 = r_c2 / sd_c2  # vol anualizada = 1.0
    u_mc = r_mc / sd_mc

    # Multiplicador gross para macro a vol=1.0
    gross_mc_at_10pct = 0.10 / sd_mc
    gross_c2_p95_10pct = (c2["diag"]["notional_p95_per_R100_usd"] / 100.0) * (0.10 / sd_c2)  # por $1 capital -> %

    composiciones = {
        "Solo_Carril2_100_0": (1.00, 0.00),
        "Bayes_Calibrada_75_25": (0.75, 0.25),
        "Paridad_Vol_50_50": (0.50, 0.50),
    }
    escenarios = ("pesimista", "base", "optimista")
    vols = (0.06, 0.08, 0.10, 0.12)

    resultados = []
    for nom_comp, (wc, wm) in composiciones.items():
        for esc in escenarios:
            c2_cal, _ = recentrar_serie(u_c2, CREENCIAS["Carril2_Sell16"][esc], ann=252.0)
            mc_cal, _ = recentrar_serie(u_mc, CREENCIAS["Macro_RP_Canasta"][esc], ann=252.0)
            mezcla_u = wc * c2_cal + wm * mc_cal
            # Re-escalar para que la mezcla tenga exactamente vol objetivo (teniendo en cuenta rho)
            sd_mezcla = float(np.std(mezcla_u, ddof=1)) * math.sqrt(252.0)
            sh_mezcla = float(np.mean(mezcla_u)) / float(np.std(mezcla_u, ddof=1)) * math.sqrt(252.0)
            for vt in vols:
                y_v = mezcla_u * (vt / sd_mezcla)
                r1, m1, w1 = _mc_propia_tails(y_v, 252, n_paths, 30261127)
                r3, m3, _ = _mc_propia_tails(y_v, 756, n_paths, 30261128)
                resultados.append({
                    "composicion": nom_comp,
                    "w_c2": wc,
                    "w_macro": wm,
                    "escenario": esc,
                    "vol_objetivo": vt,
                    "sh_esperado": round(sh_mezcla, 3),
                    "1y": _resumen_tails(r1, m1, w1),
                    "3y_p10_pct": round(float(np.percentile(r3, 10) * 100), 2),
                    "3y_p50_pct": round(float(np.percentile(r3, 50) * 100), 2),
                    "3y_p_pos": round(float(np.mean(r3 > 0)), 4),
                    "lev_p95_c2": round((wc * vt / sd_mezcla) * (c2["diag"]["notional_p95_per_R100_usd"] / 100.0) / sd_c2, 2),
                    "lev_macro_const": round((wm * vt / sd_mezcla) / sd_mc, 2),
                })

    # Capitales reales de implementacion para Bayes_Calibrada 75/25 a vol=8% (recomendado en cuenta propia)
    fila_rec = [x for x in resultados if x["composicion"] == "Bayes_Calibrada_75_25" and x["escenario"] == "base" and x["vol_objetivo"] == 0.08][0]
    w_c2_eff = 0.75 * 0.08 / float(np.std(0.75 * u_c2 + 0.25 * u_mc, ddof=1) * math.sqrt(252.0))
    r_usd_por_100k = (w_c2_eff / sd_c2) * 100_000.0  # $ por w=1.0 sobre $100K

    implementacion = []
    for cap in (10_000, 25_000, 50_000, 100_000, 200_000):
        r_base_cap = r_usd_por_100k * (cap / 100_000.0)
        # 1 micro MNQ mediano stop = $1346.8; MES = $628.0; MGC = $1149.9
        c2_micros_viables = cap >= 150_000
        # ETFs equivalentes (SPY/QQQ/DIA/IWM/GLD fractional or whole shares; min ticket $100)
        implementacion.append({
            "capital_usd": cap,
            "R_base_c2_usd": round(r_base_cap, 1),
            "ret_base_1y_usd": round(cap * fila_rec["1y"]["ret_p50_pct"] / 100.0, 0),
            "mdd_p95_usd": round(cap * fila_rec["1y"]["mdd_p95_pct"] / 100.0, 0),
            "micro_futuros_cme_viable": c2_micros_viables,
            "vehiculo_recomendado": "Micro Futuros CME + ETFs IBKR" if c2_micros_viables else "ETFs IBKR fraccionados / CFDs regulados 0.01 lote",
        })

    return {
        "n_dias_comunes": int(len(idx_com)),
        "corr_diaria_c2_macro": round(float(np.corrcoef(r_c2, r_mc)[0, 1]), 3),
        "gross_macro_a_10pct_vol": round(gross_mc_at_10pct, 2),
        "gross_c2_p95_a_10pct_vol": round(gross_c2_p95_10pct, 2),
        "resultados": resultados,
        "implementacion_por_capital": implementacion,
    }


def simular_lucid(n_paths: int = 10000) -> dict:
    ops8 = CL.cargar(CL.UNIVERSOS["INTRA8"])
    ops10 = CL.cargar(CL.UNIVERSOS["DIVERSIFICADA10"])
    ops_tr = {k: ops8[k] for k in ("T_NQ", "R_NQ")}

    cam10_ext = IM.caminos(CL.UNIVERSOS["DIVERSIFICADA10"], precio="extremo")
    cam8_ext = {k: cam10_ext[k] for k in CL.UNIVERSOS["INTRA8"]}
    cam_tr_ext = {k: cam10_ext[k] for k in ("T_NQ", "R_NQ")}

    cam10_cie = IM.caminos(CL.UNIVERSOS["DIVERSIFICADA10"], precio="cierre")
    cam8_cie = {k: cam10_cie[k] for k in CL.UNIVERSOS["INTRA8"]}
    cam_tr_cie = {k: cam10_cie[k] for k in ("T_NQ", "R_NQ")}

    configs = [
        ("TR_NUCLEO_1m", ops_tr, cam_tr_ext, cam_tr_cie, "UNO", 0),
        ("TR_NUCLEO_2m", ops_tr, cam_tr_ext, cam_tr_cie, "UNOx2", 0),
        ("INTRA8_1m", ops8, cam8_ext, cam8_cie, "UNO", 0),
        ("INTRA8_2m", ops8, cam8_ext, cam8_cie, "UNOx2", 0),
        ("DIVERSIFICADA10_1m", ops10, cam10_ext, cam10_cie, "UNO", 0),
        ("DIVERSIFICADA10_2m", ops10, cam10_ext, cam10_cie, "UNOx2", 0),
    ]

    filas = []
    for nom, ops_u, cam_ext, cam_cie, esq, B in configs:
        x, tabla = CL.serie(ops_u, B, esq, tope=100)
        xm_ext = IM.minimo_plan(cam_ext, tabla, x.index).to_numpy()
        xm_cie = IM.minimo_plan(cam_cie, tabla, x.index).to_numpy()
        sd_d = float(x.std(ddof=1))
        sh_hist = float(x.mean()) / sd_d * math.sqrt(252.0)

        ev_m_0_ext = None
        ev_m_0_cie = None
        for sh_v in CME_SHARPES:
            mu_d = sh_v * sd_d / math.sqrt(252.0)
            r_ext = CL._sim_cuenta(x.to_numpy(), mu_d, n_paths, 7, "150K", xmin=xm_ext)
            r_cie = CL._sim_cuenta(x.to_numpy(), mu_d, n_paths, 7, "150K", xmin=xm_cie)
            if sh_v == 0.0:
                ev_m_0_ext = r_ext["ev_por_mes"]
                ev_m_0_cie = r_cie["ev_por_mes"]
            filas.append({
                "plan": nom,
                "sh_vivo": sh_v,
                "sh_hist_serie": round(sh_hist, 2),
                "usd_dia_calibrated": round(mu_d, 1),
                "sd_dia_usd": round(sd_d, 1),
                "peor_dia_usd": round(float(x.min()), 0),
                "p_pasa_ext": round(r_ext["pasa"], 4),
                "p_cobra_ext": round(r_ext["cobra"], 4),
                "p_ganar_ext": round(r_ext["p_ganar"], 4),
                "ev_ext": round(r_ext["ev"], 1),
                "ev_mes_ext": round(r_ext["ev_por_mes"], 1),
                "ventaja_mes_ext": round(r_ext["ev_por_mes"] - ev_m_0_ext, 1),
                "ev_mes_cie": round(r_cie["ev_por_mes"], 1),
                "ventaja_mes_cie": round(r_cie["ev_por_mes"] - ev_m_0_cie, 1),
                "dias_medios": round(r_ext["dias"], 1),
            })

    return {"n_paths": n_paths, "filas": filas}


def simular_binance(cr3_s: pd.Series, ofi_s: pd.Series, n_paths: int = 20000) -> dict:
    # Ambos en $/dia sobre $10,000 gross 1.0x
    idx_com = cr3_s.index.intersection(ofi_s.index)
    r_cr3 = (cr3_s.reindex(idx_com).fillna(0.0) / 10_000.0).to_numpy(np.float64)
    r_ofi = (ofi_s.reindex(idx_com).fillna(0.0) / 10_000.0).to_numpy(np.float64)

    sd_cr3 = float(np.std(r_cr3, ddof=1)) * math.sqrt(365.0)
    sd_ofi = float(np.std(r_ofi, ddof=1)) * math.sqrt(365.0)
    u_cr3 = r_cr3 / sd_cr3
    u_ofi = r_ofi / sd_ofi

    configs = {
        "Solo_CR3": (1.0, 0.0),
        "Solo_OFI": (0.0, 1.0),
        "Piloto_50_50": (0.50, 0.50),
        "Piloto_40_60": (0.40, 0.60),
    }
    escenarios = ("pesimista", "base", "optimista")
    vols = (0.08, 0.10, 0.12)

    filas = []
    for nom, (w3, wo) in configs.items():
        for esc in escenarios:
            c_cal, _ = recentrar_serie(u_cr3, CREENCIAS["Cripto_v3_Canasta"][esc], ann=365.0)
            o_cal, _ = recentrar_serie(u_ofi, CREENCIAS["Cripto_OFI_Canasta"][esc], ann=365.0)
            m_u = w3 * c_cal + wo * o_cal
            sd_m = float(np.std(m_u, ddof=1)) * math.sqrt(365.0)
            sh_m = float(np.mean(m_u)) / float(np.std(m_u, ddof=1)) * math.sqrt(365.0)
            for vt in vols:
                y_v = m_u * (vt / sd_m)
                r1, m1, w1 = _mc_propia_tails(y_v, 365, n_paths, 40261127)
                r3, _, _ = _mc_propia_tails(y_v, 1095, n_paths, 40261128)
                gross_cr3 = (w3 * vt / sd_m) / sd_cr3
                gross_ofi = (wo * vt / sd_m) / sd_ofi
                gross_tot = gross_cr3 + gross_ofi
                filas.append({
                    "config": nom,
                    "escenario": esc,
                    "vol_objetivo": vt,
                    "sh_esperado": round(sh_m, 3),
                    "gross_leverage": round(gross_tot, 2),
                    "1y": _resumen_tails(r1, m1, w1),
                    "3y_p50_pct": round(float(np.percentile(r3, 50) * 100), 2),
                    "3y_p_pos": round(float(np.mean(r3 > 0)), 4),
                })

    # Capital minimo Binance Futures: 5 cohortes x (~16 monedas activas max entre CR3 + OFI) con orden minima $15
    rec_row = [x for x in filas if x["config"] == "Piloto_40_60" and x["escenario"] == "base" and x["vol_objetivo"] == 0.10][0]
    lev_rec = rec_row["gross_leverage"]
    # Cada moneda en una cohorte tiene peso aprox 1/(5 * 8) = 1/40 del gross_total (top-4/bot-4 x 5 cohortes)
    cap_min_orden_15 = round(15.0 * 40.0 / max(lev_rec, 0.1), 0)
    return {
        "n_dias": int(len(idx_com)),
        "vol_1x_cr3": round(sd_cr3, 4),
        "vol_1x_ofi": round(sd_ofi, 4),
        "corr_diaria_cr3_ofi": round(float(np.corrcoef(r_cr3, r_ofi)[0, 1]), 3),
        "filas": filas,
        "recomendado": rec_row,
        "capital_min_binance_usd": int(max(2500, cap_min_orden_15)),
        "nota_min_notional": "16 patas netas (top-4/bot-4 x 2 patas en 5 cohortes) -> orden >= USD 15 por cohorte requiere ~USD 2,500-3,500 minimos",
    }


# ------------------------------------------------------------------------------------------------- 3. Maestra + Kelly
def simular_maestra_y_kelly(hm: pd.DataFrame, n_paths: int = 20000) -> dict:
    cols = ["Carril2_Sell16", "Macro_RP_Canasta", "Cripto_v3_Canasta", "Cripto_OFI_Canasta"]
    hm_sub = hm[cols].dropna().copy()  # 69 meses comunes (<= 2026-09, ya abierto)
    hm_249 = hm[["Carril2_Sell16", "Macro_RP_Canasta"]].dropna().copy()

    corr_69 = hm_sub.corr()
    corr_249 = hm_249.corr()
    # Matriz de correlacion hibrida robusta: usa 249m para el par (C2, Macro) y 69m para pares con Cripto
    R = corr_69.to_numpy(np.float64).copy()
    R[0, 1] = R[1, 0] = float(corr_249.iloc[0, 1])
    # Regularizar suavemente 95% + 5% I
    R_reg = 0.95 * R + 0.05 * np.eye(4)

    mu_base = np.array([CREENCIAS[c]["base"] for c in cols], dtype=np.float64)
    w_kelly_raw = np.linalg.solve(R_reg, mu_base)
    w_kelly_pos = np.clip(w_kelly_raw, 0.0, None)
    w_kelly_norm = w_kelly_pos / float(w_kelly_pos.sum())
    # Topar cualquier pata a 0.55 para evitar concentracion extrema si la matriz varia
    w_kelly_capped = np.minimum(w_kelly_norm, 0.55)
    w_kelly_capped = w_kelly_capped / float(w_kelly_capped.sum())

    # Estandarizar columnas mensuales a vol anual = 1.0 sobre la muestra comun 69m
    U = np.zeros((len(hm_sub), 4), dtype=np.float64)
    for j, c in enumerate(cols):
        x = hm_sub[c].to_numpy(np.float64)
        U[:, j] = x / (float(np.std(x, ddof=1)) * math.sqrt(12.0))

    carteras = {
        "Solo_Carril2": np.array([1.00, 0.00, 0.00, 0.00]),
        "Core_Swing_75_25": np.array([0.75, 0.25, 0.00, 0.00]),
        "Maestra_Conservadora_4F": np.array([0.50, 0.15, 0.15, 0.20]),
        "Maestra_VolParity_4F": np.array([0.25, 0.25, 0.25, 0.25]),
        "Maestra_Bayes_Kelly": w_kelly_capped,
    }

    vt = 0.08  # 8% vol objetivo anual conservadora para la cartera maestra integrada
    resultados = []
    rng = np.random.default_rng(50261127)
    for nom, w in carteras.items():
        if abs(float(w.sum()) - 1.0) > 1e-6:
            raise AssertionError(f"Pesos {nom} no suman 1")
        for esc in ("pesimista", "base", "optimista"):
            sh_vec = np.array([CREENCIAS[c][esc] for c in cols], dtype=np.float64)
            # Re-centrar columnas U mensualmente al Sharpe escenario
            U_cal = np.empty_like(U)
            for j in range(4):
                U_cal[:, j] = U[:, j] - float(np.mean(U[:, j])) + sh_vec[j] / 12.0
            m_mix = U_cal @ w
            sd_m = float(np.std(m_mix, ddof=1)) * math.sqrt(12.0)
            sh_teorico = float(w @ sh_vec) / math.sqrt(float(w @ R_reg @ w))
            m_vt = m_mix * (vt / sd_m)

            # Bootstrap mensual 12 meses y 36 meses (con bloques de 3 meses para capturar autocorrelacion)
            ret1 = np.empty(n_paths)
            mdd1 = np.empty(n_paths)
            ret3 = np.empty(n_paths)
            L = len(m_vt)
            idx36 = rng.integers(0, L - 2, size=(n_paths, 12))
            for k in range(n_paths):
                seq = np.concatenate([m_vt[s : s + 3] for s in idx36[k]])
                s1 = seq[:12]
                c1 = np.cumsum(s1)
                pk1 = np.maximum.accumulate(np.r_[0.0, c1])[1:]
                ret1[k] = c1[-1]
                mdd1[k] = float(np.min(c1 - pk1))
                ret3[k] = float(np.sum(seq))

            resultados.append({
                "cartera": nom,
                "pesos": {c: round(float(w[i]), 4) for i, c in enumerate(cols)},
                "escenario": esc,
                "vol_objetivo": vt,
                "sh_esperado_vivo": round(sh_teorico, 3),
                "kelly_completo_vol_anual": round(sh_teorico / 1.0 * 1.0, 2),
                "1y_ret_p50_pct": round(float(np.percentile(ret1, 50) * 100), 2),
                "1y_ret_p10_pct": round(float(np.percentile(ret1, 10) * 100), 2),
                "1y_p_pos": round(float(np.mean(ret1 > 0)), 4),
                "1y_mdd_p95_pct": round(float(np.percentile(mdd1, 5) * 100), 2),
                "3y_ret_p50_pct": round(float(np.percentile(ret3, 50) * 100), 2),
                "3y_p_pos": round(float(np.mean(ret3 > 0)), 4),
            })

    return {
        "corr_69m": corr_69.round(3).to_dict(),
        "corr_249m_c2_macro": round(float(corr_249.iloc[0, 1]), 3),
        "kelly_pesos_bayes": {c: round(float(w_kelly_capped[i]), 4) for i, c in enumerate(cols)},
        "resultados": resultados,
    }


# ------------------------------------------------------------------------------------------------- 4. EProceso Forward
def _simular_eproceso(serie_m: np.ndarray, mu0: float, mu_util: float, piso: float, techo: float,
                      sh_eval: float, sd_m: float, dd_corte: float, n_paths: int = 2000, max_m: int = 180) -> dict:
    rng = np.random.default_rng(60261127)
    x0 = np.asarray(serie_m, dtype=np.float64)
    # Verificar que la serie historica cabe dentro de [piso, techo] sin violar limites
    mu_target = sh_eval / math.sqrt(12.0) * sd_m
    x = x0 - float(np.mean(x0)) + mu_target
    L = len(x)

    n_edge = 0
    n_fut = 0
    n_dd = 0
    t_dec = []
    t_edge = []
    for _ in range(n_paths):
        E = EProceso(mu0, piso, techo, "mayor")
        Fu = EProceso(mu_util, piso, techo, "menor")
        eq = 0.0
        pk = 0.0
        dec = None
        for m in range(1, max_m + 1):
            v = float(np.clip(x[int(rng.integers(0, L))], piso + 1e-6, techo - 1e-6))
            E.agregar(v)
            Fu.agregar(v)
            eq += v
            if eq > pk:
                pk = eq
            if eq - pk <= dd_corte:
                n_dd += 1
                dec = m
                break
            if E.e_valor >= 20.0:
                n_edge += 1
                t_edge.append(m)
                dec = m
                break
            if Fu.e_valor >= 10.0:
                n_fut += 1
                dec = m
                break
        if dec is not None:
            t_dec.append(dec)

    return {
        "sh_simulado": sh_eval,
        "p_edge_20": round(n_edge / n_paths, 3),
        "p_futilidad_10": round(n_fut / n_paths, 3),
        "p_corte_dd": round(n_dd / n_paths, 3),
        "p_sin_decidir_15y": round(1.0 - (n_edge + n_fut + n_dd) / n_paths, 3),
        "meses_med_a_edge": round(float(np.median(t_edge)), 1) if t_edge else None,
        "meses_med_a_decision": round(float(np.median(t_dec)), 1) if t_dec else None,
    }


def disenar_protocolo_eproceso(hm: pd.DataFrame) -> dict:
    c2_m = hm["Carril2_Sell16"].dropna().to_numpy(np.float64)
    mc_m = hm["Macro_RP_Canasta"].dropna().to_numpy(np.float64)
    cr3_m = hm["Cripto_v3_Canasta"].dropna().to_numpy(np.float64)
    ofi_m = hm["Cripto_OFI_Canasta"].dropna().to_numpy(np.float64)

    # Normalizar Macro @ 8% vol anual mensual y Cripto Piloto 40/60 @ 10% vol anual mensual
    sd_mc_1x = float(np.std(mc_m, ddof=1)) * math.sqrt(12.0)
    mc_8 = mc_m * (0.08 / sd_mc_1x) * 100.0  # en % mensual

    u_cr3 = cr3_m / (float(np.std(cr3_m, ddof=1)) * math.sqrt(12.0))
    u_ofi = ofi_m / (float(np.std(ofi_m, ddof=1)) * math.sqrt(12.0))
    piloto_u = 0.40 * u_cr3 + 0.60 * u_ofi
    piloto_10 = (piloto_u / (float(np.std(piloto_u, ddof=1)) * math.sqrt(12.0))) * 0.10 * 100.0  # en % mensual

    specs = []
    definiciones = [
        ("Carril2_Sell16_mensual", "wR / mes", c2_m, 0.40, -30.0, -45.0, (0.00, 0.35, 0.50, 0.65)),
        ("Macro_RP_8pct_mensual", "% mensual (@8% vol)", mc_8, 0.25, -16.0, -24.0, (0.00, 0.25, 0.38)),
        ("Cripto_Piloto_40_60_10pct", "% mensual (@10% vol)", piloto_10, 0.35, -20.0, -30.0, (0.00, 0.35, 0.55)),
    ]

    for nom, unidad, arr, sh_util, dd_red, dd_pausa, sh_evals in definiciones:
        sd_m = float(np.std(arr, ddof=1))
        min_h, max_h = float(np.min(arr)), float(np.max(arr))
        # Cotas estructurales >= 1.5x extremo historico (simetrico conservador respecto a sd_m)
        piso = round(min(-4.5 * sd_m, 1.5 * min_h), 2)
        techo = round(max(4.5 * sd_m, 1.5 * max_h), 2)
        mu0 = 0.0
        mu_util = round(sh_util / math.sqrt(12.0) * sd_m, 4)

        # Validar en vivo compatibilidad exacta con EProceso
        ep_test = EProceso(mu0, piso, techo, "mayor")
        fu_test = EProceso(mu_util, piso, techo, "menor")
        assert ep_test.piso < ep_test.mu0 < fu_test.mu0 < ep_test.techo

        sims = [_simular_eproceso(arr, mu0, mu_util, piso, techo, s, sd_m, dd_pausa) for s in sh_evals]
        sh_base_ref = sh_evals[1] if len(sh_evals) > 1 else sh_util
        anios_t245 = round((2.45 / max(sh_base_ref, 0.05)) ** 2, 1)
        specs.append({
            "nombre": nom,
            "unidad": unidad,
            "sd_mensual": round(sd_m, 3),
            "min_hist": round(min_h, 3),
            "max_hist": round(max_h, 3),
            "mu0": mu0,
            "mu_util": mu_util,
            "sh_util_anual": sh_util,
            "anios_teoricos_e20_a_sh_base": anios_t245,
            "piso": piso,
            "techo": techo,
            "freno_reducir_50pct": dd_red,
            "freno_pausa_auditoria": dd_pausa,
            "simulaciones": sims,
        })

    # Referencia inmutable al forward CME ya registrado
    cme_vigente = {
        "nombre": "CME_CANASTA_TR (tools/regimen_forward.py, vigente desde 2026-11-14)",
        "unidad": "R combinado / sesion",
        "mu0": 0.0,
        "mu_util": 0.13,
        "piso": -6.0,
        "techo": 16.0,
        "freno_pausa_auditoria": -26.0,
        "nota": "No se crea una segunda serie para T+R+Z: dividir alfa anularia la ganancia (ESTADO_DEL_EDGE #2).",
    }
    return {"patas_mensuales": specs, "cme_vigente": cme_vigente}


# ------------------------------------------------------------------------------------------------- 5. Grafico 2x2
def generar_grafico(ftmo: dict, lucid: dict, maestra: dict, proto: dict) -> None:
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        import matplotlib
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/cartera_operativa_20261127.py") from _e
    matplotlib.use("Agg")
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        import matplotlib.pyplot as plt
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/cartera_operativa_20261127.py") from _e
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), dpi=140)
    fig.suptitle("EdgeLab #6 — Cartera Operativa Calibrada en Vivo (NO Historica)", fontsize=13, fontweight="bold", y=0.98)

    # Panel A: FTMO Swing 100K ventaja/mes vs R_base
    ax = axes[0, 0]
    for sh, col, mk in ((0.35, "#c0392b", "o"), (0.50, "#1f618d", "s"), (0.65, "#1e8449", "^")):
        sub = sorted([r for r in ftmo["tabla"] if r["sh_vivo"] == sh], key=lambda x: x["R_base_usd"])
        ax.plot([r["R_base_usd"] for r in sub], [r["ventaja_mes"] for r in sub], marker=mk, color=col, lw=2, label=f"Sh vivo = {sh:.2f}")
    ax.axhline(0.0, color="black", ls="--", lw=1)
    ax.set_title("A. FTMO Swing 100K (Carril2 MTM+Intradia): Ventaja/mes vs R_base")
    ax.set_xlabel("R_base (USD por w=1.0)")
    ax.set_ylabel("Ventaja sobre Sh=0 (USD/mes)")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)

    # Panel B: LucidFlex 150K ventaja/mes (DLL intradia extremo) vs Sh_vivo
    ax = axes[0, 1]
    for plan, col, ls in (
        ("TR_NUCLEO_2m", "#8e44ad", "-"),
        ("INTRA8_1m", "#2980b9", "--"),
        ("INTRA8_2m", "#16a085", "-"),
        ("DIVERSIFICADA10_2m", "#d35400", ":"),
    ):
        sub = sorted([r for r in lucid["filas"] if r["plan"] == plan], key=lambda x: x["sh_vivo"])
        ax.plot([r["sh_vivo"] for r in sub], [r["ventaja_mes_ext"] for r in sub], marker="o", color=col, ls=ls, lw=2, label=plan)
    ax.axhline(0.0, color="black", ls="--", lw=1)
    ax.axvline(0.40, color="#7f8c8d", ls=":", lw=1.2, label="Creencia rebajada (0.40)")
    ax.set_title("B. LucidFlex 150K (DLL intradia $2,700): Ventaja/mes vs Sh_vivo")
    ax.set_xlabel("Sharpe anual neto asumido en vivo (Sh_vivo)")
    ax.set_ylabel("Ventaja sobre Sh=0 (USD/mes)")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)

    # Panel C: Cartera Maestra (@8% vol) Retorno p50 vs MDD p95 a 1 ano
    ax = axes[1, 0]
    order = ["Solo_Carril2", "Core_Swing_75_25", "Maestra_Conservadora_4F", "Maestra_Bayes_Kelly"]
    labels = ["Solo C2", "Core Swing\n75/25", "Maestra\nCons 4F", "Maestra\nBayes Kelly"]
    x_pos = np.arange(len(order))
    w = 0.25
    for i, (esc, col) in enumerate((("pesimista", "#e74c3c"), ("base", "#2980b9"), ("optimista", "#27ae60"))):
        vals = [[r for r in maestra["resultados"] if r["cartera"] == o and r["escenario"] == esc][0]["1y_ret_p50_pct"] for o in order]
        ax.bar(x_pos + (i - 1) * w, vals, width=w, color=col, alpha=0.88, label=esc.capitalize())
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_title("C. Cartera Integrada (@8% vol): Retorno Mediano 1 Ano (%)")
    ax.set_ylabel("Retorno p50 a 1 ano (%)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8)

    # Panel D: P(ano > 0) y P(3 anos > 0) vs anos teoricos para e>=20 (EProceso guardrail)
    ax = axes[1, 1]
    c_order = ["Solo_Carril2", "Core_Swing_75_25", "Maestra_Conservadora_4F", "Maestra_Bayes_Kelly"]
    c_labels = ["Carril 2\n(Sh 0.50)", "Core 75/25\n(Sh 0.53)", "Maestra 4F\n(Sh 0.69)", "Kelly Bayes\n(Sh 0.73)"]
    p1y = [[r for r in maestra["resultados"] if r["cartera"] == c and r["escenario"] == "base"][0]["1y_p_pos"] * 100.0 for c in c_order]
    p3y = [[r for r in maestra["resultados"] if r["cartera"] == c and r["escenario"] == "base"][0]["3y_p_pos"] * 100.0 for c in c_order]
    sh_c = [[r for r in maestra["resultados"] if r["cartera"] == c and r["escenario"] == "base"][0]["sh_esperado_vivo"] for c in c_order]
    xp = np.arange(len(c_order))
    b1 = ax.bar(xp - 0.18, p1y, width=0.35, color="#5499c7", label="P(1 ano > 0)")
    b3 = ax.bar(xp + 0.18, p3y, width=0.35, color="#1f618d", label="P(3 anos > 0)")
    for i, s_v in enumerate(sh_c):
        yrs = (2.45 / max(s_v, 0.1)) ** 2
        ax.text(xp[i], max(p1y[i], p3y[i]) + 2.0, f"e>=20: ~{yrs:.0f}a", ha="center", fontsize=8, fontweight="bold")
    ax.set_xticks(xp)
    ax.set_xticklabels(c_labels, fontsize=8.5)
    ax.set_ylim(0, 108)
    ax.set_title("D. Probabilidad Positiva (Base) y Anos para Confirmar (e>=20)")
    ax.set_ylabel("Probabilidad de retorno positivo (%)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(fontsize=8, loc="lower right")

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(OUT / "cartera_operativa_20261127.png", dpi=140)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------- Main
def main() -> None:
    print("=== #6 CARTERA OPERATIVA CALIBRADA EN VIVO ===", flush=True)
    c2 = construir_carril2_mtm()
    print("Carril2 MTM diag:", json.dumps(c2["diag"], ensure_ascii=False))

    macro_df = pd.read_csv(ROOT / "docs/research/macro_risk_premia_20261127/SERIES_MACRO_RP_DR.csv.gz", index_col=0, parse_dates=True)
    macro_s = macro_df["RP_Canasta_InvVol"].dropna()
    _assert_cutoff_index(macro_s.index, "MACRO_RISK_PREMIA")

    cr3_df = pd.read_csv(ROOT / "docs/research/cripto_pit_v3_20261127/SERIES_CRIPTO_PIT_V3_DR.csv.gz", index_col=0, parse_dates=True)
    cr3_s = cr3_df["CR3_Canasta_InvVol"].dropna()
    _assert_cutoff_index(cr3_s.index, "CRIPTO_BINANCE")

    ofi_df = pd.read_csv(ROOT / "docs/research/cripto_ofi_20261127/SERIES_CRIPTO_OFI_DR.csv.gz", index_col=0, parse_dates=True)
    ofi_s = ofi_df["OFI_Canasta_InvVol"].dropna()
    _assert_cutoff_index(ofi_s.index, "CRIPTO_ORDERFLOW_PIT")

    hm = pd.read_csv(ROOT / "docs/research/holdout_a5_nocme_20261127/SERIES_HOLDOUT_A5_NOCME_MENSUAL.csv.gz", index_col=0)
    if str(hm.index.max()) > "2026-09":
        raise ValueError(f"SERIES_HOLDOUT_A5 supera 2026-09: {hm.index.max()}")

    ftmo = simular_ftmo(c2, n_paths=20000)
    print("\n--- FTMO Swing 100K (Sh_vivo = 0.50 base) ---")
    for r in [x for x in ftmo["tabla"] if x["sh_vivo"] == 0.50]:
        print(f"  R=${r['R_base_usd']:3d} | P1={r['p_p1']:.3f} P2={r['p_p2']:.3f} Cob={r['p_cobrar']:.3f} | EV=${r['ev_neto']:6.0f} ({r['ev_mes']:+5.0f}/m) | Ventaja={r['ventaja_mes']:+5.0f}/m | Q_DLL={r['p_quiebra_dll']:.3f} Marg={r['margin_pico_1a15_pct']:4.1f}%")

    propia = simular_propia(c2, macro_s, n_paths=20000)
    print("\n--- Cuenta Propia Swing (Bayes 75/25 base @8% vol) ---")
    for x in [r for r in propia["resultados"] if r["composicion"] == "Bayes_Calibrada_75_25" and r["vol_objetivo"] == 0.08]:
        print(f"  {x['escenario']:9s} | Sh={x['sh_esperado']:.3f} | 1y p50={x['1y']['ret_p50_pct']:+5.1f}% p10={x['1y']['ret_p10_pct']:+5.1f}% P>0={x['1y']['p_pos']:.3f} MDD95={x['1y']['mdd_p95_pct']:+5.1f}% | 3y P>0={x['3y_p_pos']:.3f}")

    lucid = simular_lucid(n_paths=10000)
    print("\n--- LucidFlex 150K (DLL intradia $2,700 extremo) ---")
    for p in ("TR_NUCLEO_1m", "TR_NUCLEO_2m", "INTRA8_1m", "INTRA8_2m", "DIVERSIFICADA10_2m"):
        sub = [x for x in lucid["filas"] if x["plan"] == p and x["sh_vivo"] in (0.0, 0.4, 0.6, 0.8)]
        txt = " | ".join(f"Sh{r['sh_vivo']:.2f}:V{r['ventaja_mes_ext']:+4.0f}(P{r['p_cobra_ext']:.2f})" for r in sub)
        print(f"  {p:19s} -> {txt}")

    binance = simular_binance(cr3_s, ofi_s, n_paths=20000)
    print("\n--- Binance Futures Piloto 40/60 (@10% vol) ---")
    for x in [r for r in binance["filas"] if r["config"] == "Piloto_40_60" and r["vol_objetivo"] == 0.10]:
        print(f"  {x['escenario']:9s} | Sh={x['sh_esperado']:.3f} Lev={x['gross_leverage']:.2f}x | 1y p50={x['1y']['ret_p50_pct']:+5.1f}% MDD95={x['1y']['mdd_p95_pct']:+5.1f}% P>0={x['1y']['p_pos']:.3f}")

    maestra = simular_maestra_y_kelly(hm, n_paths=20000)
    print("\n--- Cartera Maestra (@8% vol, escenario base) ---")
    for x in [r for r in maestra["resultados"] if r["escenario"] == "base"]:
        print(f"  {x['cartera']:24s} | Sh={x['sh_esperado_vivo']:.3f} | 1y p50={x['1y_ret_p50_pct']:+5.1f}% MDD95={x['1y_mdd_p95_pct']:+5.1f}% P>0={x['1y_p_pos']:.3f} | 3y P>0={x['3y_p_pos']:.3f}")

    proto = disenar_protocolo_eproceso(hm)
    print("\n--- Protocolo Forward EProceso ---")
    for p in proto["patas_mensuales"]:
        print(f"  {p['nombre']:25s} | piso={p['piso']} mu_util={p['mu_util']} techo={p['techo']} | sims={p['simulaciones']}")

    generar_grafico(ftmo, lucid, maestra, proto)

    resumen = {
        "fecha_corte_datos": "2026-09-30",
        "creencias_en_vivo": CREENCIAS,
        "carril2_diag": c2["diag"],
        "ftmo_swing_100k": ftmo,
        "cuenta_propia_swing": propia,
        "lucidflex_150k": lucid,
        "binance_futures": binance,
        "cartera_maestra": maestra,
        "protocolo_eproceso": proto,
    }
    (OUT / "RESUMEN_SIMULACIONES.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")

    # Especificacion operativa congelada y machine-readable
    ftmo_opt = ftmo["recomendado_sh050"]
    spec = {
        "estado": "VIGENTE_DISENO_OPERATIVO",
        "plan_ref": "docs/research/PLAN_ESPIRAL_20261127.md #6",
        "fecha_corte_datos": "2026-09-30",
        "terminal_sellado": True,
        "creencias_en_vivo": CREENCIAS,
        "cuentas": {
            "FTMO_Swing_100K": {
                "motor": "Carril2_Sell16 (16 pares congelados, PESOS_CARRIL2_SELLADA.json)",
                "R_base_usd_recomendado": ftmo_opt["R_base_usd"],
                "techo_seguro_R_base_usd": 300,
                "metricas_sh050": ftmo_opt,
                "freno_diario_interno_usd": -3500,
            },
            "Cuenta_Propia_Swing": {
                "composicion": "Bayes_Calibrada_75_25 (75% Carril2_Sell16 / 25% Macro_RP_Canasta en presupuesto de vol)",
                "vol_objetivo_anual": 0.08,
                "capital_minimo_etfs_cfd_usd": 10000,
                "capital_minimo_micro_futuros_cme_usd": 150000,
                "implementacion_por_capital": propia["implementacion_por_capital"],
            },
            "LucidFlex_150K": {
                "universo_recomendado": "INTRA8_2m (alternativa TR_NUCLEO_2m si Sh_vivo >= 0.60)",
                "nota_sh_rebajado": "Debajo de Sh_vivo ~0.40 la ventaja neta mensual con DLL intradia es negativa/marginal; requiere confirmar edge en forward.",
                "presupuesto_max_cuotas_prop_pct_anual": 0.06,
            },
            "LucidFlex_25K_Activa": {
                "id": "LFE02575951920002",
                "estado": "RESCATE (colchon <= 270.10 USD)",
                "regla": "NO apta para INTRA8/DIVERSIFICADA10 por DLL intradia; solo 1 MNQ o 1 MES modo rescate ($120 DLL).",
            },
            "Binance_Futures_USDTM": {
                "composicion": "Piloto_40_60 (40% CR3_Canasta_InvVol + 60% OFI_Canasta_InvVol en vol)",
                "vol_objetivo_anual": 0.10,
                "gross_leverage": binance["recomendado"]["gross_leverage"],
                "capital_minimo_usd": binance["capital_min_binance_usd"],
                "nota": "Solo piloto de forward; no retirar BAB de CR3 hasta registrar prueba en forward.",
            },
        },
        "cartera_maestra_recomendada": {
            "conservadora_4F": {"Carril2_Sell16": 0.50, "Macro_RP_Canasta": 0.15, "Cripto_v3_Canasta": 0.15, "Cripto_OFI_Canasta": 0.20},
            "kelly_bayesiano_4F": maestra["kelly_pesos_bayes"],
            "vol_objetivo_anual": 0.08,
        },
        "protocolo_forward_eproceso": proto,
    }
    (OUT / "ESPECIFICACION_OPERATIVA.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\nArchivos generados en:", OUT)


if __name__ == "__main__":
    main()
