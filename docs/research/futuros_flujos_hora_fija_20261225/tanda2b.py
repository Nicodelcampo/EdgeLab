"""Vuelta 2 de la elección (años impares): los tramos con bruto real, sólo cuando el costo previsto es chico (rango grande) o hay fin de mes. 'par' sólo para lo nominado."""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
RESTO = 1 if sys.argv[1] == "impar" else 0
E = lambda p, h, mi=0: p.hora("Europe/Berlin", h, mi); L = lambda p, h, mi=0: p.hora("Europe/London", h, mi)
TR = {"FX vender 08:00 Fráncfort a BCE": (["6E", "6B"], lambda p: (E(p, 8), E(p, 14, 15), -1)),
      "FX comprar BCE a 16:50": (["6E", "6B"], lambda p: (E(p, 14, 15), 1010, 1)),
      "FX comprar Londres 16:00 a 16:50": (["6E", "6B"], lambda p: (L(p, 16), 1010, 1)),
      "GC vender 13:00 a 15:00 Londres": (["GC"], lambda p: (L(p, 13), L(p, 15), -1)),
      "GC comprar 15:05 Londres a 16:50": (["GC"], lambda p: (L(p, 15, 5), 1010, 1))}
F = {"todos": lambda p: np.ones(p.n, bool), "costo < 0,025": lambda p: p.c < .025, "costo < 0,020": lambda p: p.c < .020,
     "rango ayer > 1,2 del medio": lambda p: pd.Series(p.r / p.u).shift(1).to_numpy() > 1.2, "últimos 3 hábiles del mes": lambda p: habil_desde_fin(p) <= 3, "resto del mes": lambda p: habil_desde_fin(p) > 3,
     "lunes": lambda p: p.q.dayofweek == 0, "viernes": lambda p: p.q.dayofweek == 4}
out = []
for t, (S, f) in TR.items():
    for n, k in F.items():
        D = []
        for s in S:
            p = panel(s); a, b, l = f(p); D.append(op(p, a, b, np.where(k(p) & (p.ses // 10000 % 2 == RESTO), l, 0)))
        r = med(pd.concat(D), t); r["filtro"] = n; out.append(r)
T = pd.DataFrame(out)[["regla", "filtro", "n", "dias", "bruto", "tb", "neto", "tn", "anios", "sin10"]]; T.to_csv(AQUI / f"T2b_FILTROS_{sys.argv[1]}.csv", index=False); pd.set_option("display.width", 220); print(T.to_string(index=False))
