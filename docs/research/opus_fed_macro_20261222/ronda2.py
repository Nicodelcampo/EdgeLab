"""Ronda 2: ¿los metales y divisas siguen de largo (subreacción) tras una noticia de la Fed o macro? Vecinos, otros eventos y frecuencia."""
import json, sys, gc
from pathlib import Path
import pandas as pd
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A))
import senales_macro as SM
from edgelab.sdk import fichas as F
G6 = ["GC", "SI", "HG", "6E", "6B", "6J"]; L = []
def f(id, s, v, st=None, m=G6, **p): L.append(dict(id=id, senal=s, ventana=list(v), stop_atr=st, mercados=m, parametros=p))
D = ("18:30", "15:55")
# vecinos de la sesión siguiente a la decisión
f("SIG_FOMC", "OP_SIGUIENTE", D, 1.5, grupos=["FOMC"]); f("SIG_FOMC_SINSTOP", "OP_SIGUIENTE", D, None, grupos=["FOMC"]); f("SIG_FOMC_S10", "OP_SIGUIENTE", D, 1.0, grupos=["FOMC"])
f("SIG_FOMC_b1445", "OP_SIGUIENTE", D, 1.5, grupos=["FOMC"], b="14:45"); f("SIG_FOMC_b1625", "OP_SIGUIENTE", D, 1.5, grupos=["FOMC"], b="16:25"); f("SIG_FOMC_a0930", "OP_SIGUIENTE", D, 1.5, grupos=["FOMC"], a="09:30")
f("SIG_FOMC_MIN05", "OP_SIGUIENTE", D, 1.5, grupos=["FOMC"], minimo=0.5)
f("SIG_FOMC_NOCHE", "OP_SIGUIENTE", ("18:30", "08:20"), 1.0, grupos=["FOMC"]); f("SIG_FOMC_DIA", "OP_SIGUIENTE", ("08:20", "15:55"), 1.0, grupos=["FOMC"]); f("SIG_FOMC_LONDRES", "OP_SIGUIENTE", ("03:00", "15:55"), 1.5, grupos=["FOMC"])
# mismo día, otras horas de lectura
for h, v in (("14:15", "14:16"), ("14:30", "14:31"), ("15:00", "15:01")): f(f"DIA_FOMC_{h.replace(':','')}", f"OP_REAC_{SM.S.minuto(h)}", (v, "16:35"), 0.75, grupos=["FOMC"])
# réplica en otros eventos: la misma regla, sin retocar
for g, a in (("MINUTAS", "13:55"), ("TESTIMONIO", "09:55"), ("CPI", "08:25"), ("EMPLEO", "08:25"), ("PPI_VENTAS", "08:25"), ("DATOS_1000", "09:55"), ("BEIGE", "13:55")): f(f"SIG_{g}", "OP_SIGUIENTE", D, 1.5, grupos=[g], a=a)
f("SIG_CPI_CORTA", "OP_SIGUIENTE", D, 1.5, grupos=["CPI"], a="08:25", b="09:35"); f("SIG_EMPLEO_CORTA", "OP_SIGUIENTE", D, 1.5, grupos=["EMPLEO"], a="08:25", b="09:35")
f("SIG_TODOS_DIA", "OP_SIGUIENTE", D, 1.5, grupos=["FOMC", "MINUTAS", "TESTIMONIO", "CPI", "EMPLEO"], a="08:25")
f("SIG_TODOS_DIA_MIN05", "OP_SIGUIENTE", D, 1.5, grupos=["FOMC", "MINUTAS", "TESTIMONIO", "CPI", "EMPLEO"], a="08:25", minimo=0.5)
# contraste de lado fijo tras la Fed (¿es sólo largo en metales?)
f("SIG_FOMC_BONOS", "OP_SIGUIENTE", D, 1.5, ["ZN", "ZB"], grupos=["FOMC"])
if __name__ == "__main__":
    X, ev = {}, []; por = {}
    for x in L: por.setdefault(tuple(x["mercados"]), []).append(x)
    for ms, fs in por.items():
        O = F.operaciones(fs)
        for k, d in O.items(): SM.verificar(d); X[k] = F.medir_canasta(d); ev.append(d[d.clase == "EVENTO"][["fecha", "mercado", "lado", "bruto", "R", "R_adv", "mae"]].assign(id=k))
        del O; gc.collect()
    con = [k for k in X if "p" in X[k]]
    for k, q in zip(con, F.bh_fdr([X[k]["p"] for k in con], 0.10)[1]): X[k]["q"] = round(float(q), 4)
    json.dump(dict(estado="EXPLORACION", bloque="DESC", variantes=len(L), fichas=L, medidas=X), open(A / "RONDA2.json", "w", encoding="utf-8"), indent=1); pd.concat(ev).to_parquet(A / "ronda2_ops.parquet")
    for k, x in X.items(): print(f"{k:22s} n{x['ops']:5d} d/m{x['dias_mes']:5.2f} br{x['bruto']:+.3f} net{x['neto']:+.3f} adv{x['neto_adverso']:+.3f} sin{x['sin_senal']:+.3f} Sh{x['sharpe']:+.2f} p{x['p']:.3f} q{x['q']:.2f} pp{x['p_placebo']:.3f} {x['mercados_pos']} {x['anios_pos']} {list(x['por_epoca'].values())} {list(x['por_mercado'].values())}")
