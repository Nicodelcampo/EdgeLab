"""BH sobre todas las variantes, costo con micros, sin un mercado, y ops de la regla en las dos candidatas (usa lo ya guardado)."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual
A = Path(__file__).resolve().parent; P = {}
for n in (1, 2, 3):
    J = json.load(open(A / f"RONDA{n}.json", encoding="utf-8"))
    for k, x in J["medidas"].items():
        if "p" in x and not (k.startswith("REF_") or (n == 3 and k.startswith("R_"))): P[f"{n}:{k}"] = (x["p"], x["p_placebo"])
q = dict(zip(P, bh_fdr([a for a, _ in P.values()], 0.1)[1])); qp = dict(zip(P, bh_fdr([b for _, b in P.values()], 0.1)[1])); print("total", len(P)); out = {"variantes": len(P)}
for k in ("2:SIG_FOMC_NOCHE", "3:NOC_FED2", "3:NOC_FED2_CPI_a0825", "3:NOC_FED2_min03", "2:SIG_CPI"): out[k] = dict(p=P[k][0], q=round(float(q[k]), 3), p_placebo=P[k][1], q_placebo=round(float(qp[k]), 3)); print(k, out[k])
E = pd.read_parquet(A / "ronda3_ops.parquet"); meses = J["meses"]; MI = {"GC": "MGC", "SI": "SIL", "HG": "MHG", "6E": "M6E", "6B": "M6B", "6J": "M6J"}
def c(i, n):
    try: return costos.friccion_rt_puntos(i, n)
    except Exception as e: return None
cc = {k: (c(k, "base"), c(v, "base"), c(v, "adverso")) for k, v in MI.items()}; print("costos", cc); out["costos_puntos"] = cc
sh = lambda s: s.mean() / s.std(ddof=1) * 12 ** .5
for k in ("R_NOC_FOMC", "NOC_FED2_CPI_a0825"):
    e = E[E.id == k].copy(); out[k] = {}
    for n, i in (("micro_base", 1), ("micro_adv", 2)):
        co = e.mercado.map(lambda x: cc[x][i] if cc[x][i] is not None else (cc[x][0] * (2 if i == 2 else 1.5))); r = e.bruto - co.astype(float) / e.unidad; s = (r / 6).groupby(e.fecha // 100).sum().reindex(meses).fillna(0)
        out[k][n] = dict(neto=round(r.mean(), 4), Sh=round(sh(s), 2), Sh22=round(sh(s[s.index >= 202201]), 2), p=round(bootstrap_p_mensual(s.to_numpy(), seed=1), 4), por_mercado=r.groupby(e.mercado).mean().round(3).to_dict())
    s0 = lambda d, n: (d.R / n).groupby(d.fecha // 100).sum().reindex(meses).fillna(0)
    out[k]["sin_un_mercado"] = {m: round(sh(s0(e[e.mercado != m], 5)), 2) for m in MI}; out[k]["mae_max"] = round(e.groupby("fecha").mae.mean().max(), 2); g = (e.R / 6).groupby(e.fecha // 10000).sum(); out[k]["anios"] = g.round(2).to_dict()
    print(k, out[k])
json.dump(out, open(A / "CHEQUEOS.json", "w"), indent=1, default=float)
