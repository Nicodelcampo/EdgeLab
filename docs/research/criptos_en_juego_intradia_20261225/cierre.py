"""Control de datos contra el disco del repo, R4 y R5 fuera de ELEGIR juntos, correlación con el COMBO y serie diaria."""
import glob
import pickle

from sostiene import *  # noqa: F401,F403
from con_stop import dias_de

# 1. mis velas de 15 min contra las de 1 h del repo
peor, n = 0, 0
for f in sorted(glob.glob("/home/user/EdgeLab/data/cripto_1h_desc/*.parquet"))[::60]:
    s, mes = f.split("/")[-1][:-8].split("_")
    a = pd.read_parquet(f)
    z = np.load(TMP / f"v15_{mes.replace('-', '')}.npz")
    if s not in list(z["sim"]):
        continue
    b = pd.DataFrame(z["x"][:, list(z["sim"]).index(s)], columns=list("ohlcqv"), index=pd.to_datetime(z["t"], unit="s")).resample("1h").agg(dict(o="first", h="max", l="min", c="last", q="sum")).dropna()
    k = a.index.intersection(b.index)
    peor, n = max(peor, float((a.loc[k, ["o", "h", "l", "c"]] / b.loc[k, ["o", "h", "l", "c"]] - 1).abs().max().max())), n + len(k)
print("control contra 1 h del repo:", n, "velas, diferencia máxima", peor)
# 2. R5 y R4 fuera de ELEGIR
w = pesos(pd.read_parquet(TMP / "comb_ELEGIR.parquet"), 32, 0.1)
g = {}
for gr in ("PROBAR", "RECIENTE"):
    q = pd.read_parquet(TMP / f"comb_{gr}.parquet")
    g[gr] = corre(q, matriz(q) @ w, 0.003, 0)
G, di = pd.concat(g.values()), np.sort(np.r_[dias_de({"PROBAR"}), dias_de({"RECIENTE"})])
f = ficha5(G, di)
print("R5 afuera junto", {k: round(float(v), 3) for k, v in f.items()})
s = diaria(G).reindex(di).fillna(0)
s.index = pd.to_datetime(s.index, unit="D")
c = pickle.load(open("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/p2/inta/series.pkl", "rb"))["c"]
c.index = pd.DatetimeIndex(c.index)
r4 = pd.concat([pd.read_csv(TMP / f"serie_R4_{x}.csv", index_col=0, parse_dates=True) for x in ("PROBAR", "RECIENTE")]).sort_index()
for nom, x in (("R5", s.neto), ("R4", r4.neto)):
    k = x.index.intersection(c.index)
    print(nom, "días comunes", len(k), "correlación con", {v: round(float(x[k].corr(c.loc[k, v])), 3) for v in c.columns if not v.endswith("min")},
          "Sharpe afuera", round(float(x.mean() / x.std() * 365 ** .5), 2))
s.round(6).to_csv(AQUI / "SERIE_DIARIA_R5_AFUERA.csv", index_label="fecha", date_format="%Y-%m-%d")
# 3. a qué costo por lado se empata afuera
for lado in (0, .0002, .0005, .00075, .001, .0015):
    x = diaria(G, lado=lado).neto.reindex(di).fillna(0)
    print(f"R5 afuera a {lado * 1e4:.1f} pb por lado: Sharpe {sh(x, di):.2f}, t {x.mean() / x.std() * len(x) ** .5:.2f}")
