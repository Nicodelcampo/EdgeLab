#!/usr/bin/env python3
"""Diagnóstico (no cuenta pruebas): ¿sumar IBS por sesión CME (H1) a los planes A y B ya publicados de LucidFlex mejora la cuenta?

Reutiliza `lucid_plan` (piso y DLL intradía). Sólo sesiones DESC+REP de A5 en las dos ramas. Dos medias: contraída a la mitad, y cero
(control: en una prop el riesgo solo ya sube el valor esperado). K68: excluye — los tramos salen de OPS de `huecos_intradia_prop_20261215`."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import lucid_plan as LP  # noqa: E402
from edgelab import costos, holdout  # noqa: E402
from huecos_intradia_prop_20261215 import DIR, cargar  # noqa: E402

PLANES = {"25K_T+R_s2": ("25K", "T+R", 2, False), "B_50K_T+R_s5": ("50K", "T+R", 5, False), "A_150K_T+R+ZB_s9": ("150K", "T+R+ZB", 9, True)}
USD_PUNTO = {"ES": 5.0, "NQ": 2.0}                                          # micros MES y MNQ


def tramos_usd(sym):
    """P&L neto y excursión adversa en USD por micro de cada tramo 18:05 → 16:00, con fricción base del contrato grande por punto."""
    T = pd.read_csv(DIR / "TRAMOS_H1.csv.gz"); F = T[T.act == sym].fecha.to_numpy(); _, D = cargar(sym)
    p18 = D[(D.m >= 1080) & (D.m <= 1085)].groupby("f").c.last().reindex(F).to_numpy(float)
    p16 = D[(D.m > 570) & (D.m <= 960)].groupby("f").c.last().reindex(F).to_numpy(float)
    lo = D[(D.m > 1085) | (D.m <= 960)].groupby("f").l.min().reindex(F).to_numpy(float)
    try: fr = costos.friccion_rt_usd("M" + sym, "base")
    except Exception: fr = 2.0 * costos.friccion_rt_usd(sym, "base") / 10.0  # sin micro medido: el doble, proporcional
    return pd.DataFrame(dict(ses=pd.to_datetime(F.astype(str)), usd=(p16 - p18) * USD_PUNTO[sym] - fr, adv=np.maximum(p18 - lo, 0) * USD_PUNTO[sym] + fr)), fr


def main():
    frm = LP._fr()[1]; base = LP.ops_desarrollo(); dias = pd.bdate_range(LP.DESDE, LP.HASTA)
    ok = np.array([holdout.a5_bloque(int(d.strftime("%Y%m%d"))) in ("DESC", "REP") for d in dias]); limpio = set(dias[ok])
    base = base[base.ses.isin(limpio)]; R = dict(dias=int(ok.sum())); orig = LP.dias
    LP.dias = lambda x, c, f, **k: tuple(v[ok] for v in orig(x, c, f, **k))
    T = pd.read_csv(DIR / "TRAMOS_H1.csv.gz"); Z = pd.read_csv(LP.ROOT / "docs/research/auditoria_cartera_20261126/SERIES_AUDITORIA_DIARIAS.csv.gz")
    Z.index = pd.to_datetime(Z.dia); Z = Z[Z.index.isin(limpio)][["T_NQ", "R_NQ", "Z_NQ", "RQ5_NQ", "FR_NQ"]].copy()      # sin HOLDOUT ni embargo
    s0 = T.groupby("fecha").R.mean(); s0.index = pd.to_datetime(s0.index.astype(str)); Z["IBS"] = s0.reindex(Z.index).fillna(0.0)
    con = Z[Z.index.isin(s0.index)]; R["correlacion"] = dict(dias=len(Z), todos=Z.corr()["IBS"].round(3).to_dict(), dias_con_ibs=len(con), solo_con_ibs=con.corr()["IBS"].round(3).to_dict())
    extra = {}
    for s in USD_PUNTO:
        t, fr = tramos_usd(s); t = t[t.ses.isin(limpio)]
        extra[s] = pd.DataFrame(dict(ses=t.ses, hora=t.ses - pd.Timedelta(hours=6), regla="IBS", bruto=t.usd / 2 + frm, mae=t.adv / 2 - frm))
        R["IBS_" + s] = dict(tramos=int(len(t)), friccion_usd=round(fr, 2), usd_tramo=round(float(t.usd.mean()), 1), peor_dia=round(float(t.usd.min())),
                             adversa_p95=round(float(t.adv.quantile(.95))), adversa_peor=round(float(t.adv.max())))
    cont0 = LP.contratos
    for nom, (tam, can, s, pol) in PLANES.items():
        for var, sym, k in (("base", None, 0), ("+1 MES", "ES", 1), ("+2 MES", "ES", 2), ("+1 MNQ", "NQ", 1), ("IBS solo 2 MES", "ES", -2)):
            x = base if sym is None else pd.concat([base, extra[sym]]).sort_values(["ses", "hora"]).reset_index(drop=True)
            LP.contratos = (lambda c, u, k=k: cont0(c, u) if k == 0 else ({"IBS": -k} if k < 0 else {**cont0(c, u), "IBS": k}))
            fila = {}
            for fn, f in (("contraida", 0.5), ("cero", 0.0)):
                e = LP.evaluar_plan(x, tam, can, s, True, 0.5, pol, 3, f, N=4000)
                fila[fn] = dict(neto12=round(e["neto12_medio"]), p_pos=round(e["p_neto12_pos"], 3), evals=round(e["evals"], 1), fondeadas=round(e["fondeadas"], 1),
                                usd_dia=round(e["usd_dia"], 1), peor_min=round(e["peor_minimo"]))
            R.setdefault(nom, {})[var] = fila; print(nom, var, fila, flush=True)
    (DIR / "LUCID.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8"); print({k: v for k, v in R.items() if k.startswith("IBS") or k == "dias"})


if __name__ == "__main__":
    main()
