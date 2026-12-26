#!/usr/bin/env python3
"""P0-B: Simulación de rotación Lucid Flex 50K para TRZ/TRZV V2 vs Original (y T_V2 solo).

Estrictamente DESC (`2020–2026 DESC`, 46m). Convierte R diario a USD reales con 1 micro MNQ ($2/pt)
y riesgo ATR20 de cada sesión (sin cruzar huecos DESC > 5d).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.research import diagnostico_grilla as DG
from edgelab.sdk import senales as Q

TRWN_PATH = ROOT / "docs/research/fundedsync_anticopy_r2_trwn_20261225/DAILY_R.json"
ZVS_PATH = ROOT / "docs/research/fundedsync_anticopy_r2_zvs_20261225/DAILY_R.json"
OUT_DIR = ROOT / "docs/research/trzv2_prop_sim_20261225"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Lucid Flex 50K (canon_props_intradia_20261225 / CUENTAS_Y_ROTACION.md)
FEE_USD = 97.60
BUDGET_USD = 500.0
EVAL_TARGET = 3000.0
EVAL_MAX_DD = 2000.0          # EOD trailing
EVAL_CONSISTENCY = 0.50       # best day <= 50% of total profit
FUNDED_MAX_DD = 2000.0        # EOD trailing (locks at start)
PAYOUT_MIN_DAYS = 5
PAYOUT_MIN_DAY_USD = 150.0
PAYOUT_SPLIT = 0.90
PAYOUT_MAX_USD = 2000.0
PAYOUT_CAP_N = 5
MNQ_PT_USD = 2.0

# Riesgo típico por operación (fracción de ATR20 diario de NQ) para escalar 1 micro MNQ de forma realista
RISK_FRAC_ATR = {
    "T_ORIG": 0.25, "T_V2": 0.15,
    "R_ORIG": 0.50, "R_V2": 0.50,
    "Z_ORIG": 0.30, "Z_V2": 0.30,
    "V_ORIG": 0.30, "V25_ORIG": 0.30, "V_V2": 0.30,
    "S_ORIG": 0.45, "S_V2": 0.30,
    "W_ORIG": 0.25, "W_V2": 0.25,
    "N_ORIG": 0.50, "N_V2": 0.50,
}


def _nq_atr20_map() -> tuple[list[str], dict[str, float]]:
    M = Q.cargar("NQ", ("DESC",))
    u = Q.ancho_sesion(M)
    dates = [str(int(s)) for s in M.ses]
    atr_map: dict[str, float] = {}
    ok_dates: list[str] = []
    for d, v in zip(dates, u):
        di = int(d)
        if di >= HOLDOUT_PRIMERA_SESION_INT or a5_bloque(di) != "DESC":
            continue
        if "20200101" <= d <= "20260731" and np.isfinite(v) and v > 0:
            atr_map[d] = float(v)
            ok_dates.append(d)
    return ok_dates, atr_map


def _build_usd_series(mods: dict[str, Any], names: list[str], dates: list[str], atr_map: dict[str, float]) -> np.ndarray:
    arr = np.zeros(len(dates), dtype=float)
    for i, d in enumerate(dates):
        atr = atr_map[d]
        tot = 0.0
        for nm in names:
            r_val = float(mods[nm]["daily_r_mnq"].get(d, 0.0))
            if r_val != 0.0:
                usd_1r = RISK_FRAC_ATR[nm] * atr * MNQ_PT_USD
                tot += r_val * usd_1r
        arr[i] = tot
    return arr


def _sim_lucid_paths(daily_usd: np.ndarray, edge_mult: float, n_paths: int = 800, horizon_days: int = 252, seed: int = 42) -> dict[str, Any]:
    """Bootstrap por bloques de 5 días hábiles sobre Lucid Flex 50K con presupuesto $500 (1 cuenta + recompra)."""
    rng = np.random.default_rng(seed)
    mu0 = float(daily_usd.mean())
    adj = (daily_usd - mu0) + mu0 * edge_mult  # escala solo la ventaja media, conserva varianza/colas
    n = len(adj)
    blk = 5
    nets = np.zeros(n_paths, dtype=float)
    first_payout_m = []

    for p in range(n_paths):
        # Construir camino de horizon_days
        need_b = (horizon_days + blk - 1) // blk
        starts = rng.integers(0, n - blk, size=need_b)
        path = np.concatenate([adj[s:s + blk] for s in starts])[:horizon_days]

        cash = BUDGET_USD
        state = "eval"  # eval / funded / dead
        bal = 0.0
        hwm = 0.0
        best_day = 0.0
        win_days = 0
        payouts = 0
        first_m = None

        cash -= FEE_USD
        for t in range(horizon_days):
            if state == "dead":
                break
            pnl = float(path[t])
            bal += pnl
            hwm = max(hwm, bal)
            if state == "eval":
                if pnl > best_day:
                    best_day = pnl
                floor = hwm - EVAL_MAX_DD
                if bal <= floor:
                    if cash >= FEE_USD:
                        cash -= FEE_USD
                        bal = 0.0; hwm = 0.0; best_day = 0.0
                    else:
                        state = "dead"
                elif bal >= EVAL_TARGET and best_day <= EVAL_CONSISTENCY * max(bal, 1.0):
                    state = "funded"
                    bal = 0.0; hwm = 0.0; win_days = 0; payouts = 0
            elif state == "funded":
                floor = min(0.0, hwm - FUNDED_MAX_DD)
                if bal <= floor:
                    if cash >= FEE_USD:
                        cash -= FEE_USD
                        state = "eval"; bal = 0.0; hwm = 0.0; best_day = 0.0
                    else:
                        state = "dead"
                else:
                    if pnl >= PAYOUT_MIN_DAY_USD:
                        win_days += 1
                    if win_days >= PAYOUT_MIN_DAYS and bal >= 300.0:
                        req = min(0.50 * bal, PAYOUT_MAX_USD)
                        pay = req * PAYOUT_SPLIT
                        cash += pay
                        bal -= req
                        hwm = max(bal, 0.0)
                        win_days = 0
                        payouts += 1
                        if first_m is None:
                            first_m = (t + 1) / 21.0
                        if payouts >= PAYOUT_CAP_N:
                            if cash >= FEE_USD:
                                cash -= FEE_USD
                                state = "eval"; bal = 0.0; hwm = 0.0; best_day = 0.0
                            else:
                                state = "dead"
        nets[p] = cash - BUDGET_USD
        if first_m is not None:
            first_payout_m.append(first_m)

    return {
        "net_mean": round(float(nets.mean()), 0),
        "net_med": round(float(np.median(nets)), 0),
        "p_lose": round(float((nets < 0).mean()), 3),
        "first_pay_m": round(float(np.median(first_payout_m)), 1) if first_payout_m else None,
    }


def main() -> int:
    mods = {}
    mods.update(json.loads(TRWN_PATH.read_text(encoding="utf-8"))["modules"])
    mods.update(json.loads(ZVS_PATH.read_text(encoding="utf-8"))["modules"])

    dates, atr_map = _nq_atr20_map()
    combos = {
        "TRZ_ORIG": ["T_ORIG", "R_ORIG", "Z_ORIG"],
        "TRZ_V2": ["T_V2", "R_V2", "Z_V2"],
        "TRZV_ORIG": ["T_ORIG", "R_ORIG", "Z_ORIG", "V_ORIG"],
        "TRZV_V2": ["T_V2", "R_V2", "Z_V2", "V_V2"],
        "CORE_TRZVS_V2": ["T_V2", "R_V2", "Z_V2", "V_V2", "S_V2"],
        "T_V2_solo": ["T_V2"],
        "T_ORIG_solo": ["T_ORIG"],
    }

    res: dict[str, Any] = {"dates_n": len(dates), "combos": {}}
    md = [
        "# P0 — Simulación Lucid Flex `50K`: Stack `V2` Anti-Copy vs `Original` (USD reales `MNQ`)",
        "",
        "Estado: RESULTADO EXPLORATORIO (estrictamente `DESC` `2020–2026`, `968` sesiones / `46` meses, `< 2026-10-01`).",
        f"Reglas Lucid Flex `50K` (`CUENTAS_Y_ROTACION.md`): cuota `USD {FEE_USD:.2f}`, presupuesto `USD {BUDGET_USD:.0f}` (`1` cuenta + recompras), target eval `USD {EVAL_TARGET:.0f}`, trailing DD `USD {EVAL_MAX_DD:.0f}` EOD, consistencia `50%` en eval, retiros `50%` hasta `USD {PAYOUT_MAX_USD:.0f}` (`90/10`) tras `5` días `>= USD 150`, tope `5` retiros/cuenta. `800` caminos bootstrap por bloques de `5` días hábiles.",
        "",
        "## 1. Perfil diario en USD (1 micro `MNQ` por pata, riesgo escalado por `ATR20` diario real)",
        "| Stack | Media USD/día | Desvío USD/día | USD/mes | Peor día USD | Días `< -1.200` | Sharpe anual |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for lbl, names in combos.items():
        usd = _build_usd_series(mods, names, dates, atr_map)
        mu, sd = float(usd.mean()), float(usd.std(ddof=1))
        sh = mu / sd * math.sqrt(252.0) if sd > 0 else 0.0
        s12_1 = _sim_lucid_paths(usd, 1.0, horizon_days=252)
        s12_h = _sim_lucid_paths(usd, 0.5, horizon_days=252)
        s12_q = _sim_lucid_paths(usd, 0.25, horizon_days=252)
        s12_0 = _sim_lucid_paths(usd, 0.0, horizon_days=252)
        s24_h = _sim_lucid_paths(usd, 0.5, horizon_days=504)
        df_ep = pd.DataFrame({"R": usd, "mes": [d[:6] for d in dates]})
        res["combos"][lbl] = {
            "daily_usd_mean": round(mu, 2), "daily_usd_std": round(sd, 2),
            "monthly_usd": round(mu * 21.0, 0), "worst_day_usd": round(float(usd.min()), 0),
            "days_lt_m1200": int((usd < -1200.0).sum()), "sharpe_usd": round(sh, 2),
            "m12_100": s12_1, "m12_50": s12_h, "m12_25": s12_q, "m12_0": s12_0, "m24_50": s24_h,
            "frecuencia": DG.frecuencia(df_ep, 46)["linea"],
            "episodios": DG.episodios(df_ep)["linea"],
        }
        md.append(f"| **`{lbl}`** | {mu:+.2f} | {sd:.0f} | {mu*21:+.0f} | {usd.min():.0f} | {int((usd<-1200).sum())} | {sh:.2f} |")

    md += [
        "",
        "## 2. Rotación Lucid Flex `50K` (`USD 500` presupuesto, `12 m` y `24 m`)",
        "| Stack | `12m` **MITAD** neto (med., `P_perder`) | `12m` **ENTERA** (`P_perder`) | `12m` **1/4** (`P_perder`) | `12m` **CERO** (`P_perder`) | `24m` **MITAD** (`P_perder`) | 1er cobro (`MITAD`) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | ---: |",
    ]
    for lbl, d in res["combos"].items():
        mh, m1, mq, m0, m24 = d["m12_50"], d["m12_100"], d["m12_25"], d["m12_0"], d["m24_50"]
        fp = f"mes {mh['first_pay_m']:.1f}" if mh["first_pay_m"] else "n/a"
        md.append(
            f"| **`{lbl}`** | **{mh['net_mean']:+.0f}** ({mh['net_med']:+.0f}, {mh['p_lose']:.2f}) | "
            f"{m1['net_mean']:+.0f} ({m1['p_lose']:.2f}) | {mq['net_mean']:+.0f} ({mq['p_lose']:.2f}) | "
            f"{m0['net_mean']:+.0f} ({m0['p_lose']:.2f}) | {m24['net_mean']:+.0f} ({m24['p_lose']:.2f}) | {fp} |"
        )

    md += [
        "",
        "## 3. Gobernanza (K55 / K56 / v7)",
        "- Diagnóstico de grilla: no aplica — evaluación operativa fija sobre los stacks congelados de Ronda 2 (sin búsqueda ni selección de parámetros).",
        f"- **`TRZ_V2` (USD):** {res['combos']['TRZ_V2']['frecuencia']}",
        f"- **`TRZ_V2` (USD):** {res['combos']['TRZ_V2']['episodios']}",
        f"- **`TRZV_V2` (USD):** {res['combos']['TRZV_V2']['frecuencia']}",
        f"- **`TRZV_V2` (USD):** {res['combos']['TRZV_V2']['episodios']}",
        "",
        "## 4. Nota de lectura honesta",
        "- La columna **MITAD** es la referencia de decisión (el intradía suele perder ~50% fuera de muestra). Las colas intradía y el deslizamiento real deben validarse con `nt8/strategies/EdgeLabTRZV2_AntiCopy.cs` durante 20 ruedas en demo antes de comprar evaluaciones.",
    ]
    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("OK:", (OUT_DIR / "RESULTADO.md").relative_to(ROOT))
    for lbl, d in res["combos"].items():
        mh = d["m12_50"]
        print(f"  {lbl:14s} usd/d={d['daily_usd_mean']:+6.2f} sd={d['daily_usd_std']:5.0f} Sh={d['sharpe_usd']:.2f} worst={d['worst_day_usd']:+6.0f} | 12m_MITAD={mh['net_mean']:+6.0f} (med {mh['net_med']:+6.0f}, P={mh['p_lose']:.2f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
