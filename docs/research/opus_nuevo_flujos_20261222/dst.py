"""Chequeos sueltos del candidato (k 0,30, stop 0,75): verano/invierno de NY, dia de la semana, hora de entrada, costo x2, con y sin alta volatilidad."""
import numpy as np, pandas as pd
from base import *; from base import _loc
p = panel("GC"); T = np.array([_loc(int(f), "Asia/Shanghai", "15:00") for f in p.ses]); s = (p.px(T) - p.px("19:00")) / p.u; z = np.where(np.abs(s) > .3, np.sign(s), 0)
f = lambda n, D: print(n, {k: float(v) if not isinstance(v, str) else v for k, v in mide(D).items() if v is not None})
f("invierno 02:05", ops(p, z, T + 5, "16:30", filtro=T == 120, stop=.75)); f("verano 03:05", ops(p, z, T + 5, "16:30", filtro=T == 180, stop=.75))
for d in range(5): f(f"dia{d}", ops(p, z, T + 5, "16:30", filtro=p.dow == d, stop=.75))
for m in (0, 15, 30, 60, 120): f(f"entrada +{m}", ops(p, z, T + 5 + m, "16:30", stop=.75))
for h in ("15:55", "16:15"): f(f"salida {h}", ops(p, z, T + 5, h, stop=.75))
o = ops(p, z, T + 5, "16:30", stop=.75); f("costo x2", o.assign(costo=2 * o.costo)); y = (s > 0)
f("siempre largo mismos dias", ops(p, np.abs(z), T + 5, "16:30", stop=.75)); f("siempre corto mismos dias", ops(p, -np.abs(z), T + 5, "16:30", stop=.75))
