"""Lectura única de R5 en PROBAR y RECIENTE."""
from sostiene import *  # noqa: F401,F403
from con_stop import dias_de

w = pesos(pd.read_parquet(TMP / "comb_ELEGIR.parquet"), 32, 0.1)
R = []
for gr in ("PROBAR", "RECIENTE"):
    q, di = pd.read_parquet(TMP / f"comb_{gr}.parquet"), dias_de({gr})
    p = matriz(q) @ w
    y = objetivo(q, 32)
    v = np.isfinite(y)
    ic = pd.DataFrame(dict(p=p[v], y=y[v], t=q.t.values[v])).groupby("t").apply(lambda g: g.p.corr(g.y))
    g = corre(q, p, 0.003, 0)
    s = diaria(g)
    pl = pd.Series([ficha5(corre(q, p, 0.003, 0, azar=np.random.default_rng(k)), di)["Sh0"] for k in range(40)])
    R.append(dict(datos=gr, ic=ic.mean(), t_ic=ic.mean() / ic.std() * len(ic) ** .5, **ficha5(g, di), azar=pl.mean(), azar95=pl.quantile(.95)))
    s.index = pd.to_datetime(s.index, unit="D").strftime("%Y-%m-%d")
    s.to_csv(TMP / f"serie_R5_{gr}.csv", index_label="fecha", float_format="%.6f")
    print(gr, s.neto.groupby(s.index.str[:4]).sum().round(3).to_dict(), "por hora", (g.coin + g.btc).groupby(g.t // 3600 % 24).sum().round(3).to_dict())
R = pd.DataFrame(R)
R.to_csv(AQUI / "PRUEBA_R5.csv", index=False, float_format="%.4f")
pd.set_option("display.width", 260)
print(R.round(3).to_string(index=False))
