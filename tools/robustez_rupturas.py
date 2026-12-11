#!/usr/bin/env python3
"""Confianza sin forward para RB-DE40 y USDJPY-RUPTURA-3H (pre-registro docs/research/usdjpy_ruptura3h_20261211/PREREGISTRO_ROBUSTEZ.md):
Stouffer + Bonferroni, mesetas en DESC, permutación de signo por mes, Monte Carlo por bloques de mes y plan de potencia del HOLDOUT A5
(sin abrirlo: sólo cuenta meses del calendario).

  python tools/robustez_rupturas.py
"""
from __future__ import annotations
import json, sys
from pathlib import Path
from statistics import NormalDist
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import ath_rb_usdjpy as RB  # noqa: E402
import ath_robustez as AR  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research import holdout_ventanas as HV  # noqa: E402

OUT = ROOT / "docs/research/usdjpy_ruptura3h_20261211"; ATH = ROOT / "docs/research/ath_plantillas_20261209"
N = NormalDist()


def canasta(d, bloque, L, dur):
    return pd.concat([RB.correr(d, bloque, m0, None, L, m0 + dur) for m0 in range(max(180, L), 721, 60)], ignore_index=True)


def meses_holdout(desde):
    return sum(a5_bloque(int(m.strftime("%Y%m") + "15")) == "HOLDOUT" for m in pd.period_range(desde, "2026-09", freq="M"))


def plan(o, desde, nombre):
    m = o.groupby(pd.DatetimeIndex(o.entrada).to_period("M")).R.sum()
    return HV.plan_potencia("fijo", efecto=m.mean() / 2, sd_op=m.std(ddof=1), n=meses_holdout(desde),
                            fuente_efecto=f"{nombre}: mitad de la media mensual DESC+REP ({m.mean():.3f} R/mes)")


def main() -> int:
    res = {}
    # --- RB-DE40
    fu, zona, desp, ini, L, mfin, cb, ca = RB.REGLAS["RB-DE40"]; RB.COSTO.update(base=cb, adverso=ca)
    d = RB.cargar(fu, zona, desp)
    cel = []
    for st in (420, 480, 540):
        for Lr in (120, 180, 240):
            for c in (1020, 1080):
                x = RB.correr(d, "DESC", st + Lr, None, Lr, c); cel.append(dict(inicio=st, largo=Lr, cierre=c, n=len(x), R=round(float(x.R.mean()), 4)))
    pos = np.mean([c["R"] > 0 for c in cel])
    o = pd.concat([pd.read_csv(ATH / f"OPS_RB-DE40_{b}.csv.gz", parse_dates=["entrada"]) for b in ("DESC", "REP")]).sort_values("entrada")
    z = (N.inv_cdf(1 - 0.0135) + N.inv_cdf(1 - 0.3165)) / np.sqrt(2); p = 1 - N.cdf(z)
    res["RB-DE40"] = dict(meseta=dict(celdas=cel, frac_positivas=float(pos), lectura="MESETA" if pos >= 0.7 else ("PICO" if pos < 0.5 else "INTERMEDIA")),
                          stouffer=dict(z=round(z, 3), p=round(p, 4), p_bonferroni_20=round(min(1, 20 * p), 4)),
                          mc=AR.perm_y_mc(o), plan_holdout=plan(o, "2018-01", "RB-DE40"))
    print(json.dumps(res["RB-DE40"], default=str)[:1500], flush=True)
    # --- USDJPY ruptura 3h
    fu, zona, desp, ini, L, mfin, cb, ca = RB.REGLAS["RUPTURA3H-USDJPY"]; RB.COSTO.update(base=cb, adverso=ca)
    d = RB.cargar(fu, zona, desp)
    cel = []; desc = None
    for Lr in (120, 180, 240):
        for dur in (480, 720, 960):
            x = canasta(d, "DESC", Lr, dur); cel.append(dict(largo=Lr, duracion=dur, n=len(x), R=round(float(x.R.mean()), 4)))
            if Lr == 180 and dur == 720: desc = x
    pos = np.mean([c["R"] > 0 for c in cel])
    rep = pd.read_csv(OUT / "OPS_REP.csv.gz", parse_dates=["entrada"])
    o = pd.concat([desc, rep]).sort_values("entrada")
    res["USDJPY-RUPTURA-3H"] = dict(meseta=dict(celdas=cel, frac_positivas=float(pos), lectura="MESETA" if pos >= 0.7 else ("PICO" if pos < 0.5 else "INTERMEDIA")),
                                    mc=AR.perm_y_mc(o), mc_solo_REP=AR.perm_y_mc(rep), plan_holdout=plan(o, "2016-01", "USDJPY-RUPTURA-3H"))
    (OUT / "RESULTADO_ROBUSTEZ.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res["USDJPY-RUPTURA-3H"], default=str)[:2500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
