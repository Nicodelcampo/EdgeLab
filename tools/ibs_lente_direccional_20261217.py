#!/usr/bin/env python3
"""IBS_LENTE_DIRECCIONAL_20261217: el IBS < 0,10 dice «compra la sesión siguiente» (F-IBS-SESION-SIGUIENTE-PROP); el catálogo técnico de
`edgelab.research.lente_direccional` decide cuándo entrar. Cada entrada se mide contra la base (09:30) el mismo día (diferencia pareada) y,
como placebo, en las sesiones sin señal.

  python tools/ibs_lente_direccional_20261217.py

K61/K68: ver el módulo y `tools/ibs_dia_siguiente_rth_20261217.py`. Reglas y decisión: docs/research/ibs_lente_direccional_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path: sys.path.insert(0, str(p))

import ibs_dia_siguiente_rth_20261217 as IBS  # noqa: E402
from edgelab.research import lente_direccional as LD  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402
from edgelab.sdk import stats as ST  # noqa: E402

DIR = ROOT / "docs/research/ibs_lente_direccional_20261217"
BASE, Q_BH = "BASE_0930", 0.10


def filas() -> pd.DataFrame:
    out = []
    for datos, micro in IBS.INDICES.items():
        t = IBS.tabla(datos); s = pd.DataFrame(dict(d=1.0, clase=np.where(t.ibs_prev < IBS.IBS_TOPE, "EVENTO", "NADA"), unidad_pb=t.U, bloque=t.blq), index=t.index)
        out.append(LD.medir(s, datos, micro, IBS.BLOQUES))
    return pd.concat(out, ignore_index=True)


_CACHE: dict[str, pd.DataFrame] = {}


def todas() -> pd.DataFrame:
    if "x" not in _CACHE: _CACHE["x"] = filas()
    return _CACHE["x"]


def reglas() -> dict[str, pd.DataFrame]:
    x = todas(); x = x.assign(stop=False)
    return {e: g.drop(columns=["entrada", "vela", "R_base"]).sort_values(["fecha", "mercado"], ignore_index=True) for e, g in x.groupby("entrada") if e != BASE}


def pareada(bloque: str) -> dict[str, dict]:
    """Por entrada, en los días con señal: R de la entrada (0 si no entró) menos R de la base, sumado por mes."""
    x = todas(); x = x[(x.clase == "EVENTO") & (x.bloque == bloque)]; b = x[x.entrada == BASE].set_index(["fecha", "mercado"]).R
    meses = np.array(sorted(b.index.get_level_values(0).unique() // 100)); res = {}
    for e, g in x[x.entrada != BASE].groupby("entrada"):
        r = g.set_index(["fecha", "mercado"]).R.reindex(b.index).fillna(0.0); dif = (r - b).rename("R").reset_index()
        m = RF.mensual(dif, meses); res[e] = dict(dias_entra=int(len(g)), de=int(len(b)), dif_media=round(float((r - b).mean()), 4),
                                                   t_mes=RF._t(m), p=round(ST.bootstrap_p_mensual(m), 4))
    ok, q = ST.bh_fdr([v["p"] for v in res.values()], Q_BH)
    for (k, v), a, b_ in zip(res.items(), ok, q): v["q_bh"] = round(float(b_), 4); v["mejora"] = bool(a and v["dif_media"] > 0)
    return res


def main():
    r = RF.correr(DIR, reglas, extra={"pareada_DESC": pareada("DESC")})
    elegidas = [k for k, v in r["pareada_DESC"].items() if v["mejora"]]
    if elegidas:
        rep = pareada("REP"); r["pareada_REP"] = {k: rep[k] for k in elegidas}
        (DIR / "RESULTADO.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(r, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
