#!/usr/bin/env python3
"""CRIPTO_DEADBAND_V2 (pre-registro: docs/research/cripto_deadband_v2_20261206/PREREGISTRO.md).

Banda muerta de rebalanceo sobre V2_COMBO_UNIT (50 % V2 1D + 50 % V2 4H limpio), sólo DESC para decidir; REP se reporta después.
  python tools/cripto_deadband_v2.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

import run_cripto_hibrido_v31d_v24h as H  # noqa: E402  (reutiliza imports, pesos y evaluación exactos del runner)

PRE = "docs/research/cripto_deadband_v2_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_deadband_v2_20261206"
BANDAS = (0.0, 0.01, 0.015)


def aplicar_deadband(W: pd.DataFrame, banda: float) -> pd.DataFrame:
    """Peso ejecutado: se mantiene el anterior si |objetivo - anterior| < banda; objetivo 0 cierra siempre. Causal."""
    if banda <= 0:
        return W
    T = W.fillna(0.0).to_numpy()
    X = np.zeros_like(T)
    prev = np.zeros(T.shape[1])
    for i in range(T.shape[0]):
        t = T[i]
        mover = (np.abs(t - prev) >= banda) | (t == 0.0)
        cur = np.where(mover, t, prev)
        X[i] = cur
        prev = cur
    return pd.DataFrame(X, index=W.index, columns=W.columns)


def _sh(s):
    s = s.dropna()
    return float(s.mean() / s.std() * np.sqrt(365)) if s.std() > 0 else np.nan


def _boot(a: pd.Series, b: pd.Series, B=2000, L=21, seed=0):
    rng = np.random.default_rng(seed)
    a, b = a.to_numpy(), b.to_numpy(); n = len(a)
    out = np.empty(B)
    for k in range(B):
        st = rng.integers(0, n - L, size=n // L + 1)
        ix = np.concatenate([np.arange(s, s + L) for s in st])[:n]
        out[k] = _sh(pd.Series(a[ix])) - _sh(pd.Series(b[ix]))
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), float(np.mean(out <= 0))


def main() -> int:
    H.exigir_contada(PRE)
    p1d = H.cargar_paneles_ohlc_flujo()
    p4h = H.cargar_paneles_4h_pit()
    C = p1d["C"]
    idx_eval = C.index[(C.index >= "2021-01-01") & (C.index < H.CORTE)]
    blq = pd.Series([H.a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    mask_dr = blq.isin(["DESC", "REP"])
    H.exigir_sin_holdout_no_abierto(idx_eval[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "CRIPTO_DEADBAND_V2")

    w1 = H.reneutralizar_y_escalar_pesos(H.construir_pesos_v3_1d(p1d)["V2_1D_BASE"], bruto_objetivo=1.0, max_w=0.20)
    w4m = H.generar_pesos_4h(p4h["C"], p4h["QV"], p4h["CNT"], p4h["TQV"], p4h["E_hyst"], p4h["inv_vol"])
    w4r = H.reneutralizar_y_escalar_pesos(0.4789 * w4m["H4_CM4_42b_S12"] + 0.5211 * w4m["H4_XSMOM_CNT_42b_S12"], bruto_objetivo=1.0, max_w=0.20)
    w4s = H.aplicar_control_squeeze_4h(w4r, p4h["r_safe"], max_w_short=0.125, target_vol_ann=0.35)
    w4 = H.reneutralizar_y_escalar_pesos(w4s, bruto_objetivo=None, max_w=0.20, max_w_short=0.125)

    res, series = {}, {}
    for b in BANDAS:
        x1, x4 = aplicar_deadband(w1, b), aplicar_deadband(w4, b)
        e1 = H._evaluar_leg(p1d, x1, idx_eval, blq, mask_dr, "binance_taker", 10_000.0, False)
        e4 = H._evaluar_leg(p4h, x4, idx_eval, blq, mask_dr, "binance_taker", 10_000.0, True)
        s = (0.5 * e1["pnl_dr"] + 0.5 * e4["pnl_dr"]).where(mask_dr, np.nan)
        series[b] = s
        res[str(b)] = dict(
            DESC=H._sh_calmar(s[blq == "DESC"]), REP=H._sh_calmar(s[blq == "REP"]),
            rot_1d=e1["turnover_x_mes"], rot_4h=e4["turnover_x_mes"],
            costos_usd=round(0.5 * (e1["pnl_costos_sum"] + e4["pnl_costos_sum"]), 1),
            precio_usd=round(0.5 * (e1["pnl_precio_sum"] + e4["pnl_precio_sum"]), 1),
            funding_usd=round(0.5 * (e1["pnl_funding_sum"] + e4["pnl_funding_sum"]), 1),
            net_max_1d=round(float(x1.loc["2021-01-01":].sum(axis=1).abs().max()), 4),
            net_max_4h=round(float(x4.loc["2021-01-01":].sum(axis=1).abs().max()), 4))
    base_d = series[0.0][blq == "DESC"]
    decision = []
    for b in BANDAS[1:]:
        sd = series[b][blq == "DESC"]
        lo, hi, p = _boot(sd, base_d)
        r = res[str(b)]
        ok = (_sh(sd) >= _sh(base_d) and sd.mean() > base_d.mean() and p <= 0.30
              and max(r["net_max_1d"], r["net_max_4h"]) <= 0.05)
        r["boot_DESC_vs_base"] = dict(dSh=round(_sh(sd) - _sh(base_d), 3), ic95=[round(lo, 3), round(hi, 3)], p_d_le_0=round(p, 3))
        r["cumple"] = bool(ok)
        if ok: decision.append(b)
    adoptada = min(decision) if decision else 0.0
    out = dict(adoptada=adoptada, resultados=res)
    if adoptada:
        sr, br = series[adoptada][blq == "REP"], series[0.0][blq == "REP"]
        out["replica_REP"] = dict(dSh=round(_sh(sr) - _sh(br), 3), boot=_boot(sr, br))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    pd.DataFrame({f"banda_{b}": s for b, s in series.items()}).to_csv(OUT / "SERIES_DESC_REP.csv.gz")
    print(json.dumps(out, ensure_ascii=False, default=float)[:3000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
