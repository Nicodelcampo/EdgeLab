#!/usr/bin/env python3
"""IBS_RETROCESO_CUENTAS_20261219: la cartera LucidFlex con la pata IBS retroceso en las cuentas 25K, 50K y 150K; cobrado esperado por
dólar de evaluación y por mes, con la media del libro (0,51), escéptica (0,32) y cero.

  python tools/ibs_retroceso_cuentas_20261219.py

Reglas y decisión: docs/research/ibs_retroceso_cuentas_20261219/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path: sys.path.insert(0, str(p))

import cartera_lucid as CL  # noqa: E402
import ibs_cuenta_lucid_20261217 as ICL  # noqa: E402
import ibs_retroceso_cuenta_lucid_20261219 as RC  # noqa: E402
import ibs_retroceso_ejecucion_20261219 as RE  # noqa: E402
from edgelab.research.puerta_corrida import _esta_en_registro_global  # noqa: E402

DIR = ROOT / "docs/research/ibs_retroceso_cuentas_20261219"
CUENTAS = ("25K", "50K", "150K")
MEDIAS = (("libro", 0.51), ("esceptica", 0.32), ("cero", 0.0))


def main():
    if not _esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: campaña sin contar (python -m edgelab bloquear …)")
    base = {k: o[ICL.dias_validos(o.dt)] for k, o in CL.cargar().items()}
    x = RE.todas()
    ret = {k: RC.pata_ret(x, *v) for k, v in RC.PATAS_RET.items()}; ret = {k: o[o.dt >= "2019-01-01"] for k, o in ret.items()}
    ops = {**base, **ret}
    res, filas = {}, []
    for cuenta in CUENTAS:
        costo, tope = CL.CUENTAS[cuenta][0], CL.CUENTAS[cuenta][7]
        for e, B in ICL.PLANES:
            try:
                s, _ = CL.serie(ops, B, e, tope=tope)
            except CL.TopeInviable as err:   # la cuenta no admite tantos micros: se registra, no se simula
                res[f"{cuenta}|{e}|B{B}"] = dict(inviable=str(err)); continue
            s = s[ICL.dias_validos(s.index)]
            r = {}
            for nom, f in MEDIAS:
                q = CL._sim_cuenta(s.to_numpy(), float(s.mean() * f), ICL.SIMS, ICL.SEMILLA, cuenta)
                r[nom] = {k: round(float(v), 3) for k, v in q.items()}
                r[nom]["ev_por_dolar"] = round(float(q["ev"]) / costo, 3)
            res[f"{cuenta}|{e}|B{B}"] = r
            filas.append(dict(cuenta=cuenta, plan=f"{e}|B{B}", costo=costo, p_ganar=r["libro"]["p_ganar"], ev=r["libro"]["ev"], ev_por_dolar=r["libro"]["ev_por_dolar"],
                              ev_por_mes=r["libro"]["ev_por_mes"], ev_esceptica=r["esceptica"]["ev"], ev_cero=r["cero"]["ev"]))
    t = pd.DataFrame(filas).sort_values("ev_por_dolar", ascending=False)
    ok = t[t.ev_esceptica > 0]
    mejor = ok.iloc[0].to_dict() if len(ok) else None
    out = dict(resultados=res, tabla=t.to_dict(orient="records"), recomendada=mejor)
    (DIR / "RESULTADO_CUENTAS.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(t.to_string(index=False)); print("recomendada:", mejor)


if __name__ == "__main__":
    main()
