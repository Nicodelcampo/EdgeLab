"""Ronda 3: noche siguiente a FOMC/minutas/CPI siguiendo la reacción (metales y divisas), vecinos, placebo fino, y canasta con las patas Fed de índices."""
import json, sys, gc
from pathlib import Path
import numpy as np, pandas as pd
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A))
import senales_macro as SM
from edgelab.sdk import fichas as F
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual
from edgelab.sdk.senales import INDICES
I = list(INDICES); G6 = ["GC", "SI", "HG", "6E", "6B", "6J"]; L = []
def f(id, s, v, st=None, m=G6, ref=False, **p): L.append(dict(id=id, senal=s, ventana=list(v), stop_atr=st, mercados=m, parametros=p))
N = ("18:30", "08:20")
f("NOC_MINUTAS", "OP_SIGUIENTE", N, 1.0, grupos=["MINUTAS"]); f("NOC_CPI", "OP_SIGUIENTE", N, 1.0, grupos=["CPI"], a="08:25"); f("NOC_EMPLEO", "OP_SIGUIENTE", N, 1.0, grupos=["EMPLEO"], a="08:25")
f("NOC_FED2", "OP_SIGUIENTE", N, 1.0, grupos=["FOMC", "MINUTAS"])
f("NOC_FED2_CPI_a0825", "OP_SIGUIENTE", N, 1.0, grupos=["FOMC", "MINUTAS", "CPI"], a="08:25")
f("NOC_FED2_h0300", "OP_SIGUIENTE", ("18:30", "03:00"), 1.0, grupos=["FOMC", "MINUTAS"]); f("NOC_FED2_h0500", "OP_SIGUIENTE", ("18:30", "05:00"), 1.0, grupos=["FOMC", "MINUTAS"])
f("NOC_FED2_h0925", "OP_SIGUIENTE", ("18:30", "09:25"), 1.0, grupos=["FOMC", "MINUTAS"]); f("NOC_FED2_d2000", "OP_SIGUIENTE", ("20:00", "08:20"), 1.0, grupos=["FOMC", "MINUTAS"])
f("NOC_FED2_s15", "OP_SIGUIENTE", N, 1.5, grupos=["FOMC", "MINUTAS"]); f("NOC_FED2_sin", "OP_SIGUIENTE", N, None, grupos=["FOMC", "MINUTAS"])
f("NOC_FED2_b1445", "OP_SIGUIENTE", N, 1.0, grupos=["FOMC", "MINUTAS"], b="14:45"); f("NOC_FED2_b1625", "OP_SIGUIENTE", N, 1.0, grupos=["FOMC", "MINUTAS"], b="16:25"); f("NOC_FED2_min03", "OP_SIGUIENTE", N, 1.0, grupos=["FOMC", "MINUTAS"], minimo=0.3)
f("NOC_FED2_IDX", "OP_SIGUIENTE", N, 1.0, I, grupos=["FOMC", "MINUTAS"])
REF = ["R_IBS10", "R_PRE_FOMC", "R_MINUTAS", "R_TESTIMONIO", "R_NOC_FOMC"]
f("R_NOC_FOMC", "OP_SIGUIENTE", N, 1.0, grupos=["FOMC"])
f("R_IBS10", "IBS10", ("18:30", "15:55"), 1.5, I); f("R_PRE_FOMC", "PRE_FOMC", ("18:30", "13:55"), 1.5, I); f("R_MINUTAS", "OP_EVENTO", ("09:30", "13:55"), 1.0, I, grupos=["MINUTAS"]); f("R_TESTIMONIO", "OP_EVENTO", ("18:30", "15:55"), 1.5, I, grupos=["TESTIMONIO"])
def placebo(O, reps=4000):
    R = O.pivot(index="fecha", columns="mercado", values="R"); E = (O.assign(e=O.clase == "EVENTO").pivot(index="fecha", columns="mercado", values="e") == True).to_numpy(); V = R.fillna(0).to_numpy(); hay = R.notna().to_numpy()
    obs = V[E].mean(); rng = np.random.default_rng(7); z = [V[np.roll(E, int(k), 0) & hay].mean() for k in rng.integers(5, len(E) - 5, reps)]
    return obs, float(np.mean(z)), (1 + sum(x >= obs for x in z)) / (reps + 1)       # misma regla (seguir la reacción de ese día), otras fechas
if __name__ == "__main__":
    X, ev, dias = {}, [], {}; por = {}
    for x in L: por.setdefault(tuple(x["mercados"]), []).append(x)
    for ms, fs in por.items():
        O = F.operaciones(fs)
        for k, d in O.items():
            SM.verificar(d); X[k] = F.medir_canasta(d); _, X[k]["placebo_fecha_media"], X[k]["p_placebo_fecha"] = placebo(d); e = d[d.clase == "EVENTO"]
            ev.append(e[["fecha", "mercado", "lado", "unidad", "bruto", "R", "R_adv", "mae"]].assign(id=k)); X[k]["meses"] = sorted({int(m) for m in d.fecha // 100})
        del O; gc.collect()
    E = pd.concat(ev); E.to_parquet(A / "ronda3_ops.parquet"); meses = sorted(set().union(*(x.pop("meses") for x in X.values())))
    for k, x in X.items(): print(f"{k:20s} n{x['ops']:5d} d/m{x['dias_mes']:5.2f} br{x['bruto']:+.3f} net{x['neto']:+.3f} adv{x['neto_adverso']:+.3f} sin{x['sin_senal']:+.3f} Sh{x['sharpe']:+.2f} p{x['p']:.3f} pp{x['p_placebo']:.3f} pf{x['p_placebo_fecha']:.4f} {x['mercados_pos']} {x['anios_pos']} {list(x['por_epoca'].values())} {list(x['por_mercado'].values())}")
    json.dump(dict(estado="EXPLORACION", bloque="DESC", variantes=len(L) - len(REF), fichas=L, medidas=X, meses=meses), open(A / "RONDA3.json", "w", encoding="utf-8"), indent=1)
