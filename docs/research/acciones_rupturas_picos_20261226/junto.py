"""Los tres grupos juntos, por época. Uso: python -I junto.py <tmp>. Descripción: ya se leyó todo."""
# K68: no aplica — acciones al contado.
import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np, pandas as pd
import congelar as K
M = K.M; tmp = sys.argv[1]; cor = json.loads((K.AQ / "CONGELADO.json").read_text()); L = []
for c in ("eleccion", "reserva", "tercero"):
    G = K.abrir(tmp, c); x = G["x"]; T, ent = M.simular(G); T1, _ = M.simular(G, tarde=1); R = K.reglas(K.condiciones(G, ent, tmp, cor)); L.append(pd.DataFrame(dict(grupo=c, dia=x.dia, tk=x.tk, lado=T.lado, r=T.r, n=T.r - x.costo, n1=T1.r - x.costo, costo=x.costo, rv=x.rv5, B=R["B con balance"], C=R["C sin velas previas hacia el stop"], E=R["E sin comprar las más fuertes"]))[(x.pos <= 20).to_numpy() & np.isfinite(T.r).to_numpy()]); del G
Z = pd.concat(L); Z["todas"] = True
def fila(q, n):
    z = Z[q]; d = z.groupby("dia")[["r", "n", "n1"]].mean(); s = np.sort(d.n); return dict(corte=n, ops=len(z), dias=len(d), bruto=d.r.mean(), neto=d.n.mean(), t=M.t(d.n), tarde=d.n1.mean(), t_tarde=M.t(d.n1), sin10=s[:-10].mean(), costo=z.costo.mean(), por_mes=len(z) / max(1, (Z.dia[Z.dia.isin(d.index)] // 100).nunique()))
F = []
for k in ("todas", "B", "C", "E"):
    for n, e in (("todo", Z.dia > 0), ("hasta 2010-06", Z.dia < 20100701), ("2010-07 a 2016", (Z.dia >= 20100701) & (Z.dia < 20170101)), ("2017 en adelante", Z.dia >= 20170101)): F.append(fila(Z[k] & e, f"{k} {n}"))
for n, q in (("B comprar", Z.B & (Z.lado > 0)), ("B vender", Z.B & (Z.lado < 0)), ("B vender, desde 2010-07", Z.B & (Z.lado < 0) & (Z.dia > 20100701)), ("B comprar, desde 2010-07", Z.B & (Z.lado > 0) & (Z.dia > 20100701))): F.append(fila(q, n))
F = pd.DataFrame(F).round(1); F.to_csv(K.AQ / "JUNTO.csv", index=False); print(F.to_string(index=False))
