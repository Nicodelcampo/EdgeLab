"""K68: `senales.cargar_con_pasado` por medio de medir.py. Prueba congelada (IDEAS.md, 5) en los días DESC de 2010 a enero de 2019. Uso: antes.py CARPETA VIX.csv SERIES.csv.gz"""
import datetime as dt, glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E, fichas as F, senales as S
from medir import puesto
import medir
D = sys.argv[1]; FIN = 20190201; INDICES = ("NQ", "ES", "YM")
GIG = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AVGO"]
def cortos(carpeta):
    q = pd.concat([pd.read_csv(a, header=None, names=["f", "t", "c", "n"]).assign(d=a[-8:]) for a in sorted(glob.glob(D + f"/{carpeta}/20*")) if os.path.getsize(a)]); q["d"] = pd.to_datetime(q.d); q["t"] = q.t.replace({"FB": "META"})
    k = q.pivot_table(index="d", columns="t", values="c", aggfunc="sum") / q.pivot_table(index="d", columns="t", values="n", aggfunc="sum"); k["GOOGL"] = k.GOOGL.fillna(k.GOOG) if "GOOG" in k else k.GOOGL; return k.reindex(columns=GIG).mean(axis=1)
def seguro():
    L = "FGHJKMNQUVXZ"; C = []
    for a in glob.glob(D + "/vx2/*.csv") + glob.glob(D + "/vx/*.csv"):
        b = a.rsplit("/", 1)[1][:-4]
        if len(b) == 3:
            m, y = L.index(b[0]) + 1, 2000 + int(b[1:]); n = dt.date(y + (m == 12), m % 12 + 1, 1); v = n + dt.timedelta((4 - n.weekday()) % 7 + 14 - 30); filas = open(a).read().splitlines(); i = next(j for j, x in enumerate(filas) if x.startswith("Trade Date")); q = pd.read_csv(a, skiprows=i, index_col=False, on_bad_lines="skip")
        else: v = b; q = pd.read_csv(a, on_bad_lines="skip")
        C.append(pd.DataFrame(dict(d=pd.to_datetime(q["Trade Date"], errors="coerce"), v=pd.Timestamp(v), s=pd.to_numeric(q["Settle"], errors="coerce"))))
    C = pd.concat(C).dropna(); C = C[(C.s > 5) & (C.s < 100) & (C.v > C.d) & (C.d >= "2008-01-01") & (C.d < "2026-10-01")].drop_duplicates(["d", "v"]).sort_values(["d", "v"]); C["k"] = C.groupby("d").cumcount(); u, w = (C[C.k == k].set_index("d") for k in (0, 1)); n = (u.v - u.index.to_series()).dt.days; f = u.s * (n / 30).clip(upper=1) + w.s * (1 - n / 30).clip(lower=0)
    x = pd.read_csv(sys.argv[2]); x = pd.Series(x.CLOSE.to_numpy(), pd.to_datetime(x.DATE)); return (f / x[x.index < "2026-10-01"] - 1).dropna()
def mercado(a):
    s, X = a; M = S.cargar_con_pasado(s, ("DESC",)); f = F.completar(dict(id="mg", senal="_SIEMPRE", ventana=["09:31", "15:55"], unidad="sesion20", mercados=[s], stop_atr=.4, parametros=dict(lado=1))); o = E.en_dolares(M, f, F.operar(M, f)); o = o[o.clase == "EVENTO"].set_index("fecha")
    q = pd.DataFrame({c: puesto(S._de_la_vispera(M, X[c].dropna())) for c in X}, M.ses); return s, pd.DataFrame(dict(r=o.bruto - o.costo_usd / o.usd, usd=o.bruto * o.usd - o.costo_usd)).join(q)
if __name__ == "__main__":
    v, n = cortos("fin2"), cortos("fin"); j = pd.concat([v, n], axis=1).dropna(); print("parecido de las dos fuentes de FINRA:", len(j), "dias, corr", round(j.corr().iloc[0, 1], 3)); sg = seguro(); viejo = pd.read_csv(sys.argv[3], index_col=0, parse_dates=True).seguro.dropna(); k = pd.concat([sg, viejo], axis=1).dropna(); print("seguro contra el de datos.py:", round(k.corr().iloc[0, 1], 4), "dias por anio", sg.groupby(sg.index.year).size().loc[2009:2014].to_dict())
    X = pd.DataFrame(dict(gig=v[v.index < "2018-08-01"].combine_first(n), seguro=sg)); print("cortos gigantes por anio", v.groupby(v.index.year).agg(["size", "mean"]).round(3).T.to_dict())
    with ProcessPoolExecutor(3) as ex: R = dict(ex.map(mercado, [(s, X) for s in INDICES]))
    pd.to_pickle((R, X), D + "/ANTES.pkl"); g = np.random.default_rng(1)
    for u in ("usd", "r"):
        Y = pd.DataFrame({s: R[s][u] for s in INDICES}); Y = Y[(Y.index >= 20100101) & (Y.index < FIN)]; Q = R["ES"].reindex(Y.index)[["gig", "seguro"]]; y = Y.sum(axis=1, min_count=1); mi, a, b = Q.seguro < 1 / 3, Q.gig > 2 / 3, Q.gig < 1 / 3; e = lambda m: (int(m.sum()), round(y[m].mean(), 3), "t", round(y[m].mean() / y[m].std() * m.sum() ** .5, 2))
        d = y[mi & a].mean() - y[mi & b].mean(); m_, a_, b_ = (z.to_numpy() for z in (mi, a, b)); nul = []; yy = y.to_numpy()
        for c in g.integers(20, len(y) - 20, 3000): z = np.roll(yy, c); nul.append(np.nanmean(z[m_ & a_]) - np.nanmean(z[m_ & b_]))
        print(u, "MG", e(mi & a), "| miedo, sin cortos", e(mi & b), "| medio", e(mi & ~a & ~b), "| miedo", e(mi), "| cortos sin miedo", e(~mi & a), "| diferencia", round(d, 3), "p", round((1 + (np.array(nul) >= d).sum()) / 3001, 4))
    w = y[mi & a]; print("por anio (r)", w.groupby(w.index // 10000).agg(["size", "mean"]).round(2).T.to_dict())
