"""El grupo que sobrevivió: divisas tras los bancos centrales, por banco, por divisa y por mitad. Uso: bancos.py eventos.pkl"""
# K68: ajusta — operaciones ya armadas con matrices sin escalones de contrato.
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import eventos as E
B = E.B; T = pd.read_pickle(sys.argv[1]); T = T[(T.grupo == "BANCOS") & (T.cl == "DIVISAS") & (T.va == 1) & (T.clase == 1)]; T["neto"] = T.bruto - T.costo; T["par"] = np.where(T.y % 2 == 0, "par", "impar"); T["ep"] = np.where(T.y >= 2020, "desde 2020", "antes")
f = lambda x: pd.Series(dict(n=len(x), dias=x.fecha.nunique(), bruto=x.bruto.mean(), neto=x.neto.mean(), t=B.t_dia(x.neto, x.fecha)))
for e in (30, 60, 105): X = T[T.E == e]; print("espera", e); print(pd.concat([X.groupby(k).apply(f) for k in ("grupo", "hora", "sym", "par", "ep")]).round(3).to_string())
X = T[(T.E == 105) & ~((T.hora == "13:45Berlin") & T.sym.isin(["6E", "6B"]))]; print("horas", sorted(T.hora.unique())); print("sin lo que eligió la regla (BCE en 6E y 6B):", f(X).round(3).to_dict())
