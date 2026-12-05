"""K66: remedición en exceso de caja de las familias en ETF (Macro RP = RP4, MVC1), sin cambiar reglas.

Envuelve `macro_risk_premia_20261127._eval_weights` para restar la exposición neta ejecutada × tasa a 13 semanas del día anterior
(IRX/100/252), y vuelve a correr las funciones originales (`compute_macro_rp_daily`, `compute_mvc_daily`). Publica, por bloque A5,
el Sharpe del retorno total (como se midió) y del exceso de caja. HOLDOUT: sólo el de MACRO_RISK_PREMIA, ya abierto el 2026-11-27.
MVC1 (`MACRO_CTA_VRP_20Y`) tiene su HOLDOUT sellado: sus meses HOLDOUT no se leen (se descartan antes de agregar).

Uso: python tools/k66_remedicion_etf_20261130.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

import macro_risk_premia_20261127 as MRP  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

OUT = ROOT / "docs/research/k66_remedicion_20261130"
_ORIG = MRP._eval_weights
_EXPO: dict[int, pd.Series] = {}


def _rf() -> pd.Series:
    d = pd.read_parquet(ROOT / "data/macro_risk_premia/IDX_IRX.parquet")
    if d.index.tz is not None:
        d.index = d.index.tz_convert("America/New_York").tz_localize(None)
    return pd.to_numeric(d["val"], errors="coerce").groupby(d.index.normalize()).last()


RF = _rf()


def _eval_exceso(R_df, W_sig, tx_bps=10.0, eq_borrow_bps=100.0, noneq_borrow_bps=50.0):
    net, net2, turn = _ORIG(R_df, W_sig, tx_bps, eq_borrow_bps, noneq_borrow_bps)
    W = W_sig.reindex(columns=R_df.columns).fillna(0.0).shift(1).fillna(0.0)   # la misma ejecución que _eval_weights
    expo = W.sum(axis=1)
    rf = (RF.reindex(RF.index.union(expo.index)).ffill().reindex(expo.index).shift(1) / 100.0 / 252.0).fillna(0.0)
    _EXPO[id(net)] = expo
    return net - expo * rf, net2 - expo * rf, turn


def _stats(m: pd.Series) -> dict:
    n = len(m)
    if n < 6:
        return dict(meses=n)
    mu, sd = float(m.mean()), float(m.std(ddof=1))
    t = mu / (sd / math.sqrt(n))
    se = math.sqrt(12 / n)
    sh = math.sqrt(12) * mu / sd
    return dict(meses=n, sh=round(sh, 3), t=round(t, 2), ic95_sh=[round(sh - 1.96 * se, 3), round(sh + 1.96 * se, 3)],
                mde_sh_p80=round(2.487 * se, 3))


def _por_bloque(s: pd.Series, bloques_ok: tuple[str, ...]) -> dict:
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in s.index], index=s.index)
    out = {}
    for nom, bl in (("DESC", ("DESC",)), ("REP", ("REP",)), ("DESC+REP", ("DESC", "REP")), ("HOLDOUT", ("HOLDOUT",))):
        if not set(bl) <= set(bloques_ok):
            continue
        x = s[blq.isin(bl)]
        out[nom] = _stats(x.groupby(x.index.to_period("M")).sum())
    return out


def main():
    total = {}
    rp = MRP.compute_macro_rp_daily()
    import macro_cta_vrp_20261127 as MCV
    mv = MCV.compute_mvc_daily()
    total["RP4_Rates_Curve_Credit"] = rp["raw_1x"]["RP4_Rates_Curve_Credit"]
    total["MVC1_CTA_NonEq_MultiHorizon"] = mv["raw_1x"]["MVC1_CTA_NonEq_MultiHorizon"]
    MRP._eval_weights = _eval_exceso
    try:
        rpx = MRP.compute_macro_rp_daily()
        mvx = MCV.compute_mvc_daily()
    finally:
        MRP._eval_weights = _ORIG
    exc = {"RP4_Rates_Curve_Credit": rpx["raw_1x"]["RP4_Rates_Curve_Credit"],
           "MVC1_CTA_NonEq_MultiHorizon": mvx["raw_1x"]["MVC1_CTA_NonEq_MultiHorizon"]}
    abiertos = {"RP4_Rates_Curve_Credit": ("DESC", "REP", "HOLDOUT"), "MVC1_CTA_NonEq_MultiHorizon": ("DESC", "REP")}
    res = {}
    for k in total:
        res[k] = dict(total=_por_bloque(total[k], abiertos[k]), exceso=_por_bloque(exc[k], abiertos[k]),
                      exposicion_neta_media=round(float((total[k] - exc[k]).mean() * 252 * 100), 3))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
