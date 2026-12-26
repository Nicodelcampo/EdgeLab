"""Versiones de la gamma neta por día, sin perfil. Uso: definiciones.py CARPETA → definiciones_*.csv"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
D = Path(sys.argv[1]); COL = ["date", "expiration", "strike", "type", "open_interest", "volume", "implied_volatility", "gamma"]; N = {}


def dia(d, g, S):
    te = (g.expiration - d).dt.days.to_numpy(); K, v = g.strike.to_numpy(float), g.implied_volatility.to_numpy(float); oi, vo, gp = (np.nan_to_num(g[c].to_numpy(float)) for c in ("open_interest", "volume", "gamma")); c = np.where((g.type == "call").to_numpy(), 1., -1.)
    q = (te >= 1) & (v > .03) & (v < 3) & (K > S * .5) & (K < S * 1.6); te, K, v, oi, vo, gp, c = (x[q] for x in (te, K, v, oi, vo, gp, c))
    if len(te) < 20: return None
    T = te / 365.; s = v * np.sqrt(T); G = np.exp(-.5 * ((np.log(S / K) + .5 * s * s) / s) ** 2) / (2.5066 * s) / S; r = {}; cerca = np.abs(K / S - 1) < .02
    for n, w, m in (("todo", G * oi, te > 0), ("d45", G * oi, te <= 45), ("d7", G * oi, te <= 7), ("proxima", G * oi, te == te.min()), ("proveedor", gp * oi, te > 0), ("volumen", G * vo, te > 0), ("local2", G * oi, (te <= 45) & cerca), ("interes", oi, te > 0)):
        b = w[m].sum(); r[n] = (w[m] * c[m]).sum() / b if b > 0 else np.nan
    r["dolares"] = (G * oi * c).sum() * S * S; return dict(fecha=int(d.strftime("%Y%m%d")), **r)


def grupo(x):
    s, k = x; f = pq.ParquetFile(D / f"{s}.parquet"); d = f.read_row_group(k, columns=COL).to_pandas(); sp = pd.read_csv(D / f"niveles_{s}.csv").set_index("fecha").spot; out = []
    for a, g in d.groupby("date"):
        i = int(a.strftime("%Y%m%d"))
        if i in sp.index: out.append((s, len(g), dia(a, g, sp[i])))
    return out


if __name__ == "__main__":
    with Pool(4) as p: R = [r for x in p.map(grupo, [(s, k) for s in ("SPY", "QQQ") for k in range(pq.ParquetFile(D / f"{s}.parquet").num_row_groups)], chunksize=1) for r in x]
    for s in ("SPY", "QQQ"):          # una fecha partida entre dos grupos: vale el pedazo más grande
        t = pd.DataFrame([dict(r, filas=n) for a, n, r in R if a == s and r]).sort_values(["fecha", "filas"]).drop_duplicates("fecha", keep="last").drop(columns="filas"); t.to_csv(D / f"definiciones_{s}.csv", index=False); print(s, len(t)); print(t.drop(columns="fecha").rank().corr().todo.round(2).to_dict(), "positivos", (t.drop(columns="fecha") > 0).mean().round(2).to_dict())
