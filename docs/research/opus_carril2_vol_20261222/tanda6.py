"""Tanda 6: el umbral de caída, por mercado (¿el máximo en x1,0 es selección?) y el promedio de umbrales."""
import contextlib, io
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): import tanda5 as T5
F = T5.F; F.clear(); E = (.6, .7, .8, .9, 1., 1.1, 1.2, 1.4, 1.6)
for m in ("6J", "BONOS", "GC"):
    for e in E: T5.add(f"x{e}", m, "S", T5.z(m, "S", T5.AL(e)))
for e in (.7, .9, 1.1, 1.4): T5.add(f"x{e}", "REF4", "S", T5.z("REF4", "S", T5.AL(e)))
D = pd.DataFrame(F); D.round(4).to_csv(T5.T.AQ / "TANDA6.csv", index=False); print(len(D)); print(D[["nom", "can", "n", "dm", "bruto", "neto", "p_pl", "sh", "sh22", "sin3", "p", "anios"]].round(3).to_string())
