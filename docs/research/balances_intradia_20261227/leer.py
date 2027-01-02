"""Las cinco reglas congeladas. Uso: leer.py <tmp> eleccion | leer.py <tmp> otros (una sola vez)."""
# K68: no aplica — acciones al contado.
import json, sys
import numpy as np, pandas as pd
import lados as Z
M = Z.M; tmp, cual = sys.argv[1:3]; f = Z.AQ / "CONGELADO.json"; pd.set_option("display.width", 240); S = []
e = pd.read_parquet(f"{tmp}/f/earn.parquet"); a = pd.to_datetime(e.accepted_et); w = a.dt.hour < 10; hoy = set(zip(e.ticker[w], a[w].dt.strftime("%Y%m%d").astype(int)))
for g in (("eleccion",) if cual == "eleccion" else ("reserva", "tercero")):
    G = Z.abrir(tmp, g); x = G["x"]; b = (x.bal == 1).to_numpy(); s = np.abs(x.salto.to_numpy())
    if cual == "eleccion" and not f.exists(): f.write_text(json.dumps(dict(chico=float(np.nanquantile(s[b], 1 / 3)), grande=float(np.nanquantile(s[b], 2 / 3)))))
    c = json.loads(f.read_text()); R = Z.reglas(G); antes = np.array([(t, d) not in hoy for t, d in zip(x.tk, x.dia)]); contra = np.sign(x.salto).to_numpy() * x.r20.to_numpy() < 0; t = np.ones(len(x), bool)
    for n, nm, q, kw in (("1 confirmado 11:30", "salto confirmado 11:30", t, dict(st=99.)), ("2 confirmado, salto chico", "salto confirmado 11:30", s <= c["chico"], dict(st=99.)), ("3 sigue salto grande 09:35", "sigue el salto 09:35", s > c["grande"], {}), ("4 sigue vela, presentó ayer", "sigue lo hecho 09:35", antes, {}), ("5 sigue vela, contra 20 días", "sigue lo hecho 09:35", contra, {})):
        T, T1 = (M.simular(G, ent=Z.entrada(G, *R[nm], ta), **kw)[0] for ta in (0, 1)); k = q & np.isfinite(T.r).to_numpy(); S.append(pd.DataFrame(dict(regla=n, bal=b[k], dia=x.dia[k], lado=T.lado[k], r=T.r[k], n=(T.r - x.costo)[k], e=(T.r - T.mk - x.costo)[k], n1=(T1.r - x.costo)[k])))
Z0 = pd.concat(S); L = []
for n, z in Z0.groupby("regla"):
    v = z[z.bal]
    for c, q in (("todo", v.dia > 0), ("hasta 2010-06", v.dia < 20100701), ("2010-07 a 2016", (v.dia >= 20100701) & (v.dia < 20170101)), ("desde 2017", v.dia >= 20170101), ("comprar", v.lado > 0), ("vender", v.lado < 0)):
        d = v[q].groupby("dia")[["r", "n", "e", "n1"]].mean(); L.append(dict(regla=n, corte=c, ops=int(q.sum()), dias=len(d), bruto=d.r.mean(), neto=d.n.mean(), t=M.t(d.n), sin_sp=d.e.mean(), t_sp=M.t(d.e), tarde=d.n1.mean(), t_tarde=M.t(d.n1), sin10=np.sort(d.n)[:-10].mean()))
    o = z[~z.bal & (z.r.abs() < 5000)].groupby("dia").n.mean(); L.append(dict(regla=n, corte="sin balance", ops=int((~z.bal).sum()), dias=len(o), neto=o.mean(), t=M.t(o)))
L = pd.DataFrame(L); L.round(2).to_csv(Z.AQ / f"{cual.upper()}.csv", index=False); print(f.read_text()); print(L.round(1).to_string(index=False))
