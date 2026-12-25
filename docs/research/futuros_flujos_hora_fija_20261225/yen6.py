"""Última pregunta: ¿sirve todo el tramo del 25 al último hábil (más frecuencia) o sólo los dos días? Impares hasta 2019 contra el resto. Y potencia de una lectura en REP."""
import warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
from yen2 import pagos, reg
from edgelab.holdout import a5_meses
pd.set_option("display.width", 230); p = panel("usdjpy"); an = p.ses // 10000; imp = (an % 2 == 1) & (an <= 2019); K = pagos(p, (25,), True); f1 = np.zeros(p.n, bool); f1[:] = [pd.Timestamp(q.year, q.month, 25) - pd.Timedelta(days=max(0, pd.Timestamp(q.year, q.month, 25).dayofweek - 4)) <= q for q in p.q]
out = []
for n, k in (("25 y último", K), ("del 25 al último, todos", f1), ("entre el 25 y el último, sin ellos", f1 & ~K), ("antes del 25", ~f1 & ~K)):
    for g, m in (("impares hasta 2019", imp), ("el resto", ~imp), ("2021-2025", an >= 2021)):
        for at in (0, 1): out.append(med(reg(p, k=k & m, at=at), f"{n} | {g} | {at} min tarde"))
T = pd.DataFrame(out); T.to_csv(AQUI / "T14_YEN_TRAMO.csv", index=False); print(T.to_string(index=False))
d = reg(p, k=K); x = (d.g - d.c).dropna(); nrep = sum(sum(v == "REP" for v in a5_meses(y).values()) for y in range(2000, 2027)); n = nrep * len(x) / len(np.unique(p.ses // 100)); s = x.std()
for e, nom in ((x.mean(), "ventaja medida"), (x[(d.ses // 10000 >= 2013).reindex(x.index)].mean(), "la de 2013 en adelante"), (x.mean() / 2, "mitad")): print(nom, round(e, 3), "ATR; REP con", nrep, "meses y unas", round(n), "operaciones: t esperado", round(e / s * n ** .5, 2))
