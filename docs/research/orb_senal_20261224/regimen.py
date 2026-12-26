"""Por qué pierde 2008-2017: costo, bruto y volatilidad por año, y dentro de cada época."""
from senales import *
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
for sym in ("NQ", "ES", "YM"):
    T = pd.read_pickle(TMP / f"sen_{sym}.pkl"); T = T[T.fe >= 20080101].reset_index(drop=True); i = elegir(T, T.ctx >= 2); e = T.iloc[i].copy(); e["y"] = e.fe // 10000
    e["bruto_pb"] = e.bruto * .4 * e.atr_pct * 1e4; e["costo_pb"] = e.costo * .4 * e.atr_pct * 1e4
    n = T.iloc[elegir(T, T.ctx < 2)]; g = e.groupby("y"); r = pd.DataFrame(dict(n=g.size(), atr_pct=g.atr_pct.median() * 100, vix=g.vix.median(), costo_R=g.costo.mean(), bruto_R=g.bruto.mean(), neto_R=g.R.mean(), bruto_pb=g.bruto_pb.mean(), costo_pb=g.costo_pb.mean(), t=g.R.mean() / g.R.std() * g.size() ** .5, bruto_sin_ctx=n.groupby(n.fe // 10000).bruto.mean()))
    print(sym); print(r.round(3).to_string() if sym == "NQ" else "")
    for ep, q in (("2008-17", e.y < 2018), ("2018+", e.y >= 2018)):
        z = e[q]; print(ep, len(z), "bruto", round(z.bruto.mean(), 3), "costo", round(z.costo.mean(), 3), "neto", round(z.R.mean(), 3))
        for col, cor in (("vix", [0, 15, 20, 25, 99]), ("atr_pct", [0, .008, .011, .015, .02, 1]), ("costo", [0, .015, .03, .05, .08, 9])):
            c = pd.cut(z[col], cor); print("  ", col, {str(k): (len(w), round(w.bruto.mean(), 3), round(w.R.mean(), 3)) for k, w in z.groupby(c, observed=True) if len(w) > 15})
