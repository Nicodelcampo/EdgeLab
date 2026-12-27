"""Las dos que pasaron y la ruptura con balance: cuánto se pisan y qué dan juntas, en los 163 meses DESC. Uso: juntas.py <tmp>. Descriptivo."""
# K68: no aplica — acciones al contado.
import json, sys
import numpy as np, pandas as pd
import lados as Z
M = Z.M; tmp = sys.argv[1]; c = json.loads((Z.AQ / "CONGELADO.json").read_text()); S = []; pd.set_option("display.width", 220); e = pd.read_parquet(f"{tmp}/f/earn.parquet"); a = pd.to_datetime(e.accepted_et); w = a.dt.hour < 10; hoy = set(zip(e.ticker[w], a[w].dt.strftime("%Y%m%d").astype(int)))
for g in ("eleccion", "reserva", "tercero"):
    G = Z.abrir(tmp, g); x = G["x"]; b = (x.bal == 1).to_numpy(); R = Z.reglas(G); antes = np.array([(t, d) not in hoy for t, d in zip(x.tk, x.dia)]); gr = np.abs(x.salto.to_numpy()) > c["grande"]; F = {"salto": (R["sigue el salto 09:35"], b & gr), "vela": (R["sigue lo hecho 09:35"], b & antes)}
    for n, (r, q) in F.items():
        T, T1 = (M.simular(G, ent=Z.entrada(G, *r, ta))[0] for ta in (0, 1)); k = q & np.isfinite(T.r).to_numpy(); S.append(pd.DataFrame(dict(regla=n, dia=x.dia[k], tk=x.tk[k], lado=T.lado[k], n=(T.r - x.costo)[k], n1=(T1.r - x.costo)[k], r=T.r[k])))
    T, _ = M.simular(G); T1, _ = M.simular(G, tarde=1); k = b & (x.pos <= 20).to_numpy() & np.isfinite(T.r).to_numpy(); S.append(pd.DataFrame(dict(regla="ruptura", dia=x.dia[k], tk=x.tk[k], lado=T.lado[k], n=(T.r - x.costo)[k], n1=(T1.r - x.costo)[k], r=T.r[k])))
A = pd.concat(S, ignore_index=True); mes = A.dia // 100; nm = 151
j = A[A.regla != "ruptura"].drop_duplicates(["dia", "tk", "lado"]); op = j.groupby(["dia", "tk"]).lado.transform("nunique") > 1; j = j[~op]; C = {"salto": A[A.regla == "salto"], "vela": A[A.regla == "vela"], "ruptura": A[A.regla == "ruptura"], "salto o vela": j}; L = []
for n, z in C.items():
    d = z.groupby("dia")[["r", "n", "n1"]].mean(); m = z.groupby([z.dia // 100, "dia"]).n.mean().groupby(level=0).sum(); y = d.index // 10000; q = d.n.groupby(y).mean(); L.append(dict(regla=n, ops=len(z), por_mes=len(z) / nm, dias_mes=len(d) / nm, bruto=d.r.mean(), neto=d.n.mean(), t=M.t(d.n), tarde=d.n1.mean(), t_tarde=M.t(d.n1), sin10=np.sort(d.n)[:-10].mean(), desvio=d.n.std(), peor_dia=d.n.min(), años_pos=f"{(q > 0).sum()}/{len(q)}", neto_15pb=d.r.mean() - 15, desde17=d.n[d.index > 20170101].mean()))
print(pd.DataFrame(L).round(1).to_string(index=False)); K = {n: z.set_index(["dia", "tk", "lado"]).index for n, z in C.items()}; print("misma operación:", {f"{p} dentro de {q}": round(K[p].isin(K[q]).mean(), 2) for p in K for q in K if p != q}); D = pd.DataFrame({n: z.groupby("dia").n.mean() for n, z in C.items()}); print(D.corr().round(2).to_string()); pd.DataFrame(L).round(2).to_csv(Z.AQ / "JUNTAS.csv", index=False)
