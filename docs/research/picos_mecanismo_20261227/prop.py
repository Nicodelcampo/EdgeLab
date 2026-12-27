"""Riesgo en cuenta: dos primeras señales del día, stop 0,5 ATR. Uso: prop.py <base.parquet> <serie de salida>."""
# K68: no aplica — usa operaciones ya calculadas.
import sys
import numpy as np, pandas as pd
import fenomeno as E
from edgelab.holdout import a5_bloque
if __name__ == "__main__":
    Y = pd.read_parquet(sys.argv[1]); Y["R"] = Y["stop 0,5"] / .5; Y["pr"] = Y.trabp - Y.mov - Y.amp; Y = Y.dropna(subset=["R"]).sort_values(["dia", "hora", "pr"]); cal = pd.bdate_range(pd.to_datetime(str(Y.dia.min())), pd.to_datetime(str(Y.dia.max()))); cal = pd.Index([v for v in cal.strftime("%Y%m%d").astype(int) if a5_bloque(int(v)) == "DESC"]); S = {}
    for n, x in (("todas", Y), ("dos por día", Y.groupby("dia").head(2)), ("una por día", Y.groupby("dia").head(1))):
        d = x.groupby("dia").R.sum().reindex(cal).fillna(0); S[n] = d; c = d.cumsum(); m = d.groupby(d.index // 100).sum(); print(f"{n}: {len(x) / len(m):.1f} ops/mes, {x.R.mean():+.3f} R por op, aciertos {(x.R > 0).mean():.0%}, ganancia media {x.R[x.R > 0].mean():.2f} R, pérdida media {x.R[x.R <= 0].mean():.2f} R; {m.mean():+.2f} R por mes, meses a favor {(m > 0).mean():.0%}, peor mes {m.min():.1f} R, peor día {d.min():.1f} R, mayor caída {(c - c.cummax()).min():.1f} R; Sharpe {d.mean() / d.std() * 252 ** .5:.2f}")
    x = Y.groupby("dia").head(2); print("sin las 20 mejores", np.sort(x.R)[:-20].mean().round(3)); s = S["dos por día"]; pd.DataFrame(dict(fecha=s.index, neto=s.to_numpy() * .005)).to_csv(sys.argv[2], index=False)
    print("lado:", Y.groupby(["fam", "g"]).R.agg(["size", "mean"]).round(3).unstack().to_string())
