"""Ir en contra de un día grande con amplitud. Sólo DESC. Uso: contra.py <matrices> <tmp>."""
# K68: ajusta — las mismas filas que `mayor.py`.
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
import mayor as M
GR = {**{s: "índices" for s in ("ES", "NQ", "YM", "RTY", "EMD", "NKD")}, "GC": "metales", "SI": "metales", "HG": "metales", "CL": "energía", "NG": "energía", "ZN": "bonos", "ZB": "bonos"}

if __name__ == "__main__":
    pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
    with Pool(4) as p: X = pd.concat(p.map(M.diario, [(s, *sys.argv[1:3]) for s in M.T.G.FUT]), ignore_index=True)
    s, n = X.groupby("dia").p1.transform("sum"), X.groupby("dia").p1.transform("count"); a = (s - X.p1) / (n - 1).where(n >= 6); X["am"] = np.concatenate([M.lugar(a[X.sym == k].to_numpy()) for k in X.sym.unique()]); X["gr"] = X.sym.map(GR).fillna("divisas"); g = -np.sign(X.m1); me = np.unique(X.dia[X.de] // 100); R = []
    for k in (1, 3, 5):
        z = X[(X.p1 >= .5) & X[f"f{k}"].notna()]; am = z.am >= .67; idx = z.gr == "índices"; F = {"todos": am, "control: sin amplitud": z.am < .67, "amplitud muy alta (décimo)": am & (z.am >= .9), **{q: am & (z.gr == q) for q in sorted(z.gr.unique())}, "sin índices": am & ~idx, "índices, comprar tras caída": am & idx & (z.m1 < 0), "índices, vender tras suba": am & idx & (z.m1 > 0), "sin índices, comprar": am & ~idx & (z.m1 < 0), "sin índices, vender": am & ~idx & (z.m1 > 0)}
        for q, b in F.items():
            x = M.sueltas(z[b], k); br = g[x.index] * x[f"f{k}"]; y = br - x.co; f = lambda v: M.t(v.groupby(x.dia // 100).sum().reindex(me).fillna(0).to_numpy()); e = x.dia > 20170000; R.append(dict(sesiones=k, corte=q, ops=len(x), bruto=br.mean(), t_bruto=f(br), costo=x.co.mean(), neto=y.mean(), t_neto=f(y), hasta2016=y[~e].mean(), desde2017=y[e].mean()))
    R = pd.DataFrame(R); R.round(4).to_csv(M.DIR / "CONTRA.csv", index=False); print(R.round(3).to_string(index=False))
