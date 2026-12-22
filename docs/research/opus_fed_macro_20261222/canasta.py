"""Suma las patas ya guardadas en ronda3_ops.parquet: 1 R por día y pata repartido entre sus mercados."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk.stats import bootstrap_p_mensual
A = Path(__file__).resolve().parent; E = pd.read_parquet(A / "ronda3_ops.parquet"); J = json.load(open(A / "RONDA3.json", encoding="utf-8")); meses = J["meses"]; NM = {f["id"]: len(f["mercados"]) for f in J["fichas"]}
dia = lambda k, c="R": E[E.id == k].groupby("fecha")[c].sum() / NM[k]
def m(ks, c="R", w=None): s = sum((dia(k, c).mul((w or {}).get(k, 1)).groupby(lambda f: f // 100).sum().reindex(meses).fillna(0) for k in ks)); return s
def r(s): sh = lambda x: x.mean() / x.std(ddof=1) * 12 ** .5; t = s.sort_values(); return dict(R_mes=round(s.mean(), 4), Sh=round(sh(s), 2), sin3=round(sh(t[:-3]), 2), Sh22=round(sh(s[s.index >= 202201]), 2), Sh18=round(sh(s[s.index >= 201801]), 2), p=round(bootstrap_p_mensual(s.to_numpy(), seed=1), 4))
C = {k: [k] for k in ("R_IBS10", "R_PRE_FOMC", "R_MINUTAS", "R_TESTIMONIO", "R_NOC_FOMC", "NOC_FED2", "NOC_MINUTAS", "NOC_FED2_CPI_a0825")}
C["FED_INDICES"] = ["R_PRE_FOMC", "R_MINUTAS", "R_TESTIMONIO"]; C["FED_TOTAL"] = C["FED_INDICES"] + ["NOC_FED2"]; C["FED_TOTAL+IBS10"] = C["FED_TOTAL"] + ["R_IBS10"]; C["FED_INDICES+IBS10"] = C["FED_INDICES"] + ["R_IBS10"]
ib = m(["R_IBS10"]); out = {}
for k, ks in C.items():
    d = set().union(*(dia(x).index for x in ks)); s = m(ks); out[k] = dict(r(s), Sh_bruto=r(m(ks, "bruto"))["Sh"], Sh_adv=r(m(ks, "R_adv"))["Sh"], dias_mes=round(len(d) / len(meses), 2), corr_ibs=round(s.corr(ib), 2)); print(k, out[k])
json.dump(out, open(A / "CANASTA.json", "w"), indent=1)
x = E[E.id == "NOC_FED2"]; g = dia("NOC_FED2"); print("mejores", g.sort_values()[-6:].round(2).to_dict(), "peores", g.sort_values()[:4].round(2).to_dict(), "acierto", round((g > 0).mean(), 2), "t diaria", round(g.mean() / g.std() * len(g) ** .5, 2), len(g))
print("por año", g.groupby(lambda f: f // 10000).sum().round(2).to_dict())
print("lado", x.groupby("lado").R.agg(["mean", "size"]).round(3).to_dict())
q = x.pivot_table(index="fecha", columns="mercado", values="R"); print(q.corr().round(2).to_string()); print("unidad", x[x.fecha > 20220101].groupby("mercado").unidad.median().to_dict())
