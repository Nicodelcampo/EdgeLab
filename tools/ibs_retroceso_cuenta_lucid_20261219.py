#!/usr/bin/env python3
"""IBS_RETROCESO_CUENTA_LUCID_20261219: la pata IBS con entrada en retroceso de 0,25 U y fill «atraviesa» (ES, NQ, YM, RTY) dentro de la
cartera LucidFlex 150K, contra la cartera sin IBS y con la pata IBS base. Medias: desarrollo, contraída con el libro (0,51),
escéptica (0,32) y cero.

  python tools/ibs_retroceso_cuenta_lucid_20261219.py

Reglas y decisión: docs/research/ibs_retroceso_cuenta_lucid_20261219/PREREGISTRO.md."""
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
import ibs_cuenta_lucid_20261217 as ICL  # noqa: E402
import ibs_dia_siguiente_rth_20261217 as IBS  # noqa: E402
import ibs_retroceso_ejecucion_20261219 as RE  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.research.puerta_corrida import _esta_en_registro_global  # noqa: E402

DIR = ROOT / "docs/research/ibs_retroceso_cuenta_lucid_20261219"
MEDIAS = (("dev", 1.0), ("libro", 0.51), ("esceptica", 0.32), ("cero", 0.0))
PATAS_RET = {"RET_ES": ("ES", "MES"), "RET_NQ": ("NQ", "MNQ"), "RET_YM": ("YM", "MYM"), "RET_RTY": ("RTY", "M2K")}
ENTRADA = "RETROCESO_025U_ATRAVIESA"


def pata_ret(x: pd.DataFrame, datos: str, micro: str) -> pd.DataFrame:
    q = IBS.tabla(datos)[["p", "U"]]
    g = x[(x.mercado == datos) & (x.entrada == ENTRADA) & (x.clase == "EVENTO") & x.bloque.isin(ICL.BLOQUES)].join(q, on="fecha", how="inner")
    pv = costos.tick_value_usd(micro) / costos.tick_size(micro); fr = costos.friccion_rt_puntos(micro, "base")
    pts = (np.exp(g.bruto * g.unidad_pb / 1e4) - 1) * g.p; riesgo = g.U / 1e4 * g.p
    dt = pd.to_datetime(g.fecha.astype(str), format="%Y%m%d")
    return pd.DataFrame(dict(ses=g.fecha.astype(np.int64).to_numpy(), side=1, R=((pts - fr) / riesgo).to_numpy(), usd1=((pts - fr) * pv).to_numpy(),
                             stop_usd=(riesgo * pv).to_numpy(), dt=dt.to_numpy(), en_ny=(dt + pd.Timedelta(hours=9, minutes=30) + pd.to_timedelta(g.vela, unit="m")).to_numpy(),
                             ex_ny=(dt + pd.Timedelta(hours=15, minutes=55)).to_numpy())).reset_index(drop=True)


def evaluar_medias(ops: dict, patas: dict) -> dict:
    tope = CL.CUENTAS[ICL.CUENTA][7]; out = {}
    for e, B in ICL.PLANES:
        x, tabla = CL.serie(ops, B, e, tope=tope); x = x[ICL.dias_validos(x.index)]
        activos = {k: i for k, (_, i) in CL.ESTR.items()}; activos.update({k: i for k, (i, _) in patas.items()})
        r = dict(usd_dia=round(float(x.mean()), 1), sd_dia=round(float(x.std()), 1), peor_dia=round(float(x.min()), 0), maxDD_usd=round(CL.caida_usd(x), 0),
                 dias=int(len(x)), max_micros_netos=CL.simultaneos(ops, tabla, sesiones=x.index, netear=activos))
        for nom, f in MEDIAS:
            s = CL._sim_cuenta(x.to_numpy(), float(x.mean() * f), ICL.SIMS, ICL.SEMILLA, ICL.CUENTA); r[nom] = {k: round(v, 3) for k, v in s.items()}
        out[f"{e}|B{B}"] = r
    return out


def main():
    if not _esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: campaña sin contar (python -m edgelab bloquear …)")
    base = {k: o[ICL.dias_validos(o.dt)] for k, o in CL.cargar().items()}
    ibs = {k: ICL.pata_ibs(*v) for k, v in ICL.PATAS_IBS.items()}; ibs = {k: o[o.dt >= "2019-01-01"] for k, o in ibs.items()}
    x = RE.todas()
    ret = {k: pata_ret(x, *v) for k, v in PATAS_RET.items()}; ret = {k: o[o.dt >= "2019-01-01"] for k, o in ret.items()}
    dia = lambda o: o.groupby(o.dt).usd1.sum()
    sb = pd.concat([dia(o) for o in base.values()], axis=1).sum(axis=1); sr = pd.concat([dia(o) for o in ret.values()], axis=1).sum(axis=1)
    j = pd.concat([sb.rename("base"), sr.rename("ret")], axis=1).fillna(0.0); j = j[j.index >= "2020-01-01"]
    res = dict(cuenta=ICL.CUENTA, ops_ret={k: int(len(o)) for k, o in ret.items()}, usd_op_ret={k: round(float(o.usd1.mean()), 1) for k, o in ret.items()},
               usd_op_ibs_base={k: round(float(o.usd1.mean()), 1) for k, o in ibs.items()},
               corr_diaria_base_ret=round(float(j.base.corr(j.ret)), 3), corr_dias_con_ret=round(float(j[j.ret != 0].base.corr(j[j.ret != 0].ret)), 3),
               SIN_IBS=evaluar_medias(base, {}), CON_IBS_BASE=evaluar_medias({**base, **ibs}, ICL.PATAS_IBS), CON_RET=evaluar_medias({**base, **ret}, PATAS_RET))
    delta = {}
    for p in res["SIN_IBS"]:
        d = {m: round(res["CON_RET"][p][m]["p_ganar"] - res["SIN_IBS"][p][m]["p_ganar"], 3) for m, _ in MEDIAS}
        d.update({f"ev_{m}": round(res["CON_RET"][p][m]["ev"] - res["SIN_IBS"][p][m]["ev"], 0) for m, _ in MEDIAS})
        d["ret_menos_base_libro"] = round(res["CON_RET"][p]["libro"]["p_ganar"] - res["CON_IBS_BASE"][p]["libro"]["p_ganar"], 3)
        delta[p] = d
    sube = sum(d["libro"] > 0 for d in delta.values()); peor = min(d["libro"] for d in delta.values()); bajo_base = sum(d["ret_menos_base_libro"] < 0 for d in delta.values())
    res.update(delta=delta, decision=dict(planes_que_suben=sube, peor_caida=peor, planes_debajo_de_base=bajo_base,
                                          reemplaza_a_base=bool(sube >= 3 and peor >= -0.02 and bajo_base <= 2)))
    (DIR / "RESULTADO_CUENTA.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("ops_ret", "usd_op_ret", "usd_op_ibs_base", "corr_diaria_base_ret", "corr_dias_con_ret", "delta", "decision")}, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
