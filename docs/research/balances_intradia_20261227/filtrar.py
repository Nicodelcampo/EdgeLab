"""Filtros sobre las reglas que ganan solas. Uso: filtrar.py <tmp> <grupo> [salida.csv]."""
# K68: no aplica — acciones al contado.
import sys
import numpy as np, pandas as pd
import lados as Z
M = Z.M; tmp, cual = sys.argv[1:3]; pd.set_option("display.width", 240); pd.set_option("display.max_rows", 200); G = Z.abrir(tmp, cual); x = G["x"]; b = (x.bal == 1).to_numpy(); o = (x.bal == 0).to_numpy(); R = Z.reglas(G); L = []
e = pd.read_parquet(f"{tmp}/f/earn.parquet"); a = pd.to_datetime(e.accepted_et); hoy = set(zip(e.ticker[a.dt.hour < 10], a[a.dt.hour < 10].dt.strftime("%Y%m%d").astype(int))); man = np.array([(t, d) in hoy for t, d in zip(x.tk, x.dia)]); sp = G["spy"][x.cj.to_numpy(), 3]; s0 = G["spy"][x.cj.to_numpy(), 0, 0]
for nm in ("sigue lo hecho 09:35", "sigue el salto 09:35", "salto confirmado 11:30", "sigue lo hecho 11:30", "retroceso al VWAP, a favor del salto"):
    s, j = R[nm]; en, en1 = Z.entrada(G, s, j), Z.entrada(G, s, j, 1); kw = dict(st=99.) if "11:30" in nm else {}; T, T1 = M.simular(G, ent=en, **kw)[0], M.simular(G, ent=en1, **kw)[0]; jj = np.clip(np.nan_to_num(j).astype(int) - 1, 0, 389); mk = np.sign(sp[np.arange(len(x)), jj] - s0); F = {"todas": np.ones(len(x), bool), **Z.filtros(G, s), "presentó esta mañana": man, "presentó antes": ~man, "S&P a favor": mk == s, "S&P en contra": mk == -s}
    for f, q in F.items(): r = Z.fila(G, T, b & q, f, T1); z = Z.fila(G, T, o & q, ""); L.append(dict(base=nm, **r, sin_balance=z.get("neto")))
L = pd.DataFrame(L)
if len(sys.argv) > 3: L.round(2).to_csv(sys.argv[3], index=False)
print(L.drop(columns=["dias"]).round(1).to_string(index=False))
