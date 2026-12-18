#!/usr/bin/env python3
"""IBS_CUENTA_LUCID_20261217: la cartera Lucid de 8 estrategias (tools/cartera_lucid.py) con y sin la pata IBS de la sesión siguiente
(compra MES y MNQ a las 09:30 tras un IBS < 0,10, venta a las 15:55), en la cuenta LucidFlex 150K. Sólo sesiones DESC y REP de A5:
las demás quedan afuera de todas las patas (la simulación anterior de la cartera usaba también meses HOLDOUT).

  python tools/ibs_cuenta_lucid_20261217.py

Descriptivo de cuenta, decisión en docs/research/ibs_cuenta_lucid_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path: sys.path.insert(0, str(p))

import cartera_lucid as CL  # noqa: E402
import ibs_dia_siguiente_rth_20261217 as IBS  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

DIR = ROOT / "docs/research/ibs_cuenta_lucid_20261217"
CUENTA, SIMS, SEMILLA, BLOQUES = "150K", 10000, 7, ("DESC", "REP")
PLANES = [("UNOx1", 0), ("UNOx2", 0), ("UNOx3", 0), ("INV_VOL", 200), ("INV_VOL", 400)]
PATAS_IBS = {"IBS_ES": ("ES", "MES"), "IBS_NQ": ("NQ", "MNQ")}


def pata_ibs(datos: str, micro: str) -> pd.DataFrame:
    q = IBS.tabla(datos); q = q[(q.ibs_prev < IBS.IBS_TOPE) & q.blq.isin(BLOQUES)]
    pv = costos.tick_value_usd(micro) / costos.tick_size(micro); fr = costos.friccion_rt_puntos(micro, "base")
    pts = (np.exp(q.dia / 1e4) - 1) * q.p; riesgo = q.U / 1e4 * q.p                            # 1 desvío de la sesión, en puntos
    dt = pd.to_datetime(q.index.astype(str), format="%Y%m%d")
    return pd.DataFrame(dict(ses=q.index.astype(np.int64), side=1, R=(pts - fr) / riesgo, usd1=((pts - fr) * pv).to_numpy(), stop_usd=(riesgo * pv).to_numpy(), dt=dt,
                             en_ny=dt + pd.Timedelta(hours=9, minutes=30), ex_ny=dt + pd.Timedelta(hours=15, minutes=55))).reset_index(drop=True)


def dias_validos(idx: pd.DatetimeIndex) -> np.ndarray:
    return np.array([a5_bloque(int(d.strftime("%Y%m%d"))) in BLOQUES for d in idx])


def evaluar(ops: dict) -> dict:
    tope = CL.CUENTAS[CUENTA][7]; out = {}
    for e, B in PLANES:
        x, tabla = CL.serie(ops, B, e, tope=tope); x = x[dias_validos(x.index)]
        activos = {k: i for k, (_, i) in CL.ESTR.items()}
        activos.update({k: i for k, (i, _) in PATAS_IBS.items()})
        r = dict(usd_dia=round(float(x.mean()), 1), sd_dia=round(float(x.std()), 1), peor_dia=round(float(x.min()), 0),
                 maxDD_usd=round(CL.caida_usd(x), 0), dias=int(len(x)),
                 max_micros_simultaneos=CL.simultaneos(ops, tabla, sesiones=x.index),
                 max_micros_netos=CL.simultaneos(ops, tabla, sesiones=x.index, netear=activos),
                 pesos_base={str(t.date()): {k: n[k] for k in CL.ESTR} for t, n in tabla.items()})
        for nom, f in (("dev", 1.0), ("contraida", 0.5), ("cero", 0.0)):
            s = CL._sim_cuenta(x.to_numpy(), float(x.mean() * f), SIMS, SEMILLA, CUENTA); r[nom] = {k: round(v, 3) for k, v in s.items()}
        out[f"{e}|B{B}"] = r
    return out


def main():
    base = {k: o[dias_validos(o.dt)] for k, o in CL.cargar().items()}
    ibs = {k: pata_ibs(*v) for k, v in PATAS_IBS.items()}; ibs = {k: o[o.dt >= "2019-01-01"] for k, o in ibs.items()}
    dia = lambda o: o.groupby(o.dt).usd1.sum()
    serie_base = pd.concat([dia(o) for o in base.values()], axis=1).sum(axis=1); serie_ibs = pd.concat([dia(o) for o in ibs.values()], axis=1).sum(axis=1)
    j = pd.concat([serie_base.rename("base"), serie_ibs.rename("ibs")], axis=1).fillna(0.0); j = j[j.index >= "2020-01-01"]
    res = dict(cuenta=CUENTA, schema="lucid_ibs_v2", dll="solo_cierre", ops_ibs={k: int(len(o)) for k, o in ibs.items()}, usd_op_ibs={k: round(float(o.usd1.mean()), 1) for k, o in ibs.items()},
               corr_diaria_base_ibs=round(float(j.base.corr(j.ibs)), 3), corr_dias_con_ibs=round(float(j[j.ibs != 0].base.corr(j[j.ibs != 0].ibs)), 3),
               SIN_IBS=evaluar(base), CON_IBS=evaluar({**base, **ibs}))
    res["mejora"] = {p: dict(p_ganar_contraida=round(res["CON_IBS"][p]["contraida"]["p_ganar"] - res["SIN_IBS"][p]["contraida"]["p_ganar"], 3),
                             ev_contraida=round(res["CON_IBS"][p]["contraida"]["ev"] - res["SIN_IBS"][p]["contraida"]["ev"], 0)) for p in res["SIN_IBS"]}
    for plan, delta in res["mejora"].items():
        delta["cambia_asignacion_base"] = res["SIN_IBS"][plan]["pesos_base"] != res["CON_IBS"][plan]["pesos_base"]
    DIR.mkdir(parents=True, exist_ok=True); (DIR / "RESULTADO_v2.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
