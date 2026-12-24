import json, sys, gc
from pathlib import Path
import pandas as pd
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A))
import senales_macro as SM
from edgelab.sdk import fichas as F
from edgelab.sdk.senales import INDICES
I = list(INDICES); FX = ["6E", "6B", "6J"]; B = ["ZN", "ZB"]; ME = ["GC", "SI", "HG"]
L = []
def f(id, s, v, st=None, m=I, **p): L.append(dict(id=id, senal=s, ventana=list(v), stop_atr=st, mercados=m, parametros=p))
f("REF_IBS10", "IBS10", ("18:30", "15:55"), 1.5)                       # referencia, no cuenta
f("REF_MINUTAS", "OP_EVENTO", ("09:30", "13:55"), 1.0, grupos=["MINUTAS"])
M, N, D = ("09:30", "13:55"), ("18:30", "13:55"), ("18:30", "15:55")
# 1 Libro Beige: réplica de la regla de minutas en otro evento de las 14:00
for n, v, st in (("MAN", M, 1.0), ("NOCHE", N, 1.0), ("SES", D, 1.5)): f(f"BEIGE_{n}_IDX", "OP_EVENTO", v, st, grupos=["BEIGE"])
for n, m in (("FX", FX), ("BON", B), ("MET", ME)): f(f"BEIGE_MAN_{n}", "OP_EVENTO", M, 1.0, m, grupos=["BEIGE"])
f("MINUTAS_MAN_FX", "OP_EVENTO", M, 1.0, FX, grupos=["MINUTAS"]); f("TESTIMONIO_SES_FX", "OP_EVENTO", D, 1.5, FX, grupos=["TESTIMONIO"])
# 2 ciclo del FOMC
f("CICLO_PAR", "OP_CICLO", D, 1.5, semanas=[0, 2, 4, 6]); f("CICLO_IMPAR", "OP_CICLO", D, 1.5, semanas=[1, 3, 5])
for k in range(7): f(f"CICLO_S{k}", "OP_CICLO", D, 1.5, semanas=[k])
# 3 reacción al dato y a la Fed, a favor y en contra
for n, m in (("IDX", I), ("FX", FX), ("MET", ME)):
    for s, sn in ((1, "FAVOR"), (-1, "CONTRA")):
        for g in ("CPI", "EMPLEO", "PPI_VENTAS"): f(f"REAC_{g}_{sn}_{n}", "OP_REAC_0936", ("09:36", "15:55"), 1.0, m, grupos=[g], sentido=s)
        f(f"REAC_1000_{sn}_{n}", "OP_REAC_1016", ("10:16", "15:55"), 1.0, m, grupos=["DATOS_1000"], sentido=s)
        f(f"REAC_FOMC_{sn}_{n}", "OP_REAC_1446", ("14:46", "15:55"), 0.5, m, grupos=["FOMC"], sentido=s)
        f(f"DESPUES_FOMC_{sn}_{n}", "OP_DESPUES", D, 1.5, m, sentido=s)
# 4 subastas del Tesoro vistas desde los índices (alivio de oferta a las 13:00)
for g in ("SUB_LARGA", "SUB_CORTA"):
    f(f"{g}_POST_IDX", "OP_EVENTO", ("13:05", "15:55"), 0.75, grupos=[g]); f(f"{g}_PRE_IDX", "OP_EVENTO", ("09:30", "12:55"), 1.0, grupos=[g])
# 5 canasta Fed con la víspera roja o verde
FED = ["MINUTAS", "TESTIMONIO", "BEIGE", "JACKSON"]
f("FED4_SES", "OP_EVENTO", D, 1.5, grupos=FED); f("FED4_ROJA", "OP_EVENTO", D, 1.5, grupos=FED, vispera=-1); f("FED4_VERDE", "OP_EVENTO", D, 1.5, grupos=FED, vispera=1)
# 6 petróleo
for s, sn in ((1, "FAVOR"), (-1, "CONTRA")): f(f"CL_EIA_{sn}", "OP_REAC_1046", ("10:46", "14:25"), 1.0, ["CL"], grupos=["EIA"], sentido=s)
if __name__ == "__main__":
    import math
    prueba = "--prueba" in sys.argv
    por = {}
    for x in L: por.setdefault(tuple(x["mercados"]), []).append(x)
    X, ev = {}, []
    for ms, fs in por.items():
        if prueba and ms != ("CL",): continue
        O = F.operaciones(fs)
        for k, d in O.items():
            SM.verificar(d); X[k] = F.medir_canasta(d); e = d[d.clase == "EVENTO"][["fecha", "mercado", "lado", "bruto", "R", "R_adv", "mae"]].assign(id=k); ev.append(e)
        del O; gc.collect(); print(ms, "ok", flush=True)
    con = [k for k in X if "p" in X[k] and not k.startswith("REF_")]
    for k, q in zip(con, F.bh_fdr([X[k]["p"] for k in con], 0.10)[1]): X[k]["q"] = round(float(q), 4)
    if not prueba:
        json.dump(dict(estado="EXPLORACION", bloque="DESC", variantes=len(L) - 2, fichas=L, medidas=X), open(A / "RONDA1.json", "w", encoding="utf-8"), indent=1)
        pd.concat(ev).to_parquet(A / "ronda1_ops.parquet")
    for k, x in X.items():
        if "p" in x: print(f"{k:28s} n{x['ops']:5d} d/m{x['dias_mes']:5.2f} br{x['bruto']:+.3f} net{x['neto']:+.3f} adv{x['neto_adverso']:+.3f} sin{x['sin_senal'] if x['sin_senal'] is not None else 0:+.3f} Sh{x['sharpe']:+.2f} p{x['p']:.3f} q{x.get('q',9):.2f} pp{x['p_placebo']:.3f} {x['mercados_pos']} {x['anios_pos']} {list(x['por_epoca'].values())}")
        else: print(k, x)
