"""Los dos eventos que dieron positivo en las cuatro mitades, por día y sin sus mejores días. Uso: restos.py operaciones.pkl"""
# K68: ajusta — perpetuos, sin cambio de contrato.
import sys
import pandas as pd
X = pd.read_pickle(sys.argv[1]); X["neto"] = X.g - X.cc
for n, q, v in (("Comprar la lista contra BTC, 1 día, tras caída fuerte de BTC", (X.ev == "GOLPE_BTC") & (X.lado == -1) & (X.h == 6) & (X.cub == 1), -1), ("Comprar tras flujo comprador con precio en baja, 1 día, sola", (X.ev == "FLUJO_CONTRA_PRECIO") & (X.lado == 1) & (X.h == 6) & (X.cub == 0), 1), ("Lo mismo, contra BTC", (X.ev == "FLUJO_CONTRA_PRECIO") & (X.lado == 1) & (X.h == 6) & (X.cub == 1), 1)):
    Z = X[q].assign(neto=lambda z: v * z.g - z.cc); d = Z.groupby("dia").neto.mean(); y = Z.groupby(Z.mes // 100).neto.mean().round(0).to_dict(); o = d.sort_values()
    print(n, "| ops", len(Z), "días", len(d), "por mes", round(len(d) / 40, 1), "| neto por op", round(Z.neto.mean(), 1), "| neto por día", round(d.mean(), 1), "t", round(d.mean() / d.std() * len(d) ** .5, 2), "| sin los 5 mejores días", round(o.iloc[:-5].mean(), 1), "mediana", round(d.median(), 1), y)
