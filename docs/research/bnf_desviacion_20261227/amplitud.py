"""K68: `senales.cargar_con_pasado` (excluye empalmes). Cuántas acciones están hundidas contra su media de 25, como señal para comprar índices la sesión siguiente. Uso: amplitud.py PANEL.npz"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import en_cuenta as E, senales as S
AQUI = __file__.rsplit("/", 1)[0]; IND = ("NQ", "ES", "RTY", "YM"); VENT = {"noche y día 18:05-15:55": (-355, 955), "sólo noche 18:05-09:30": (-355, 570), "día 09:31-15:55": (571, 955), "mañana 09:31-12:00": (571, 720)}
def mercado(s):
    M = S.cargar_con_pasado(s, ("DESC",)); at = np.asarray(S.ancho_sesion(M), float); ok = M.pedidas() & ~M.empalme & M.contigua & np.isfinite(at); ct = E.contrato(s); u = M.ultimo(960); hoy = u[ok & (u > 0)][-1]; pv = costos.tick_value_usd(ct) / costos.tick_size(ct); d = pd.DataFrame(index=M.ses)
    for v, (a, b) in VENT.items(): e, x = M.primera(M.O, a, 5), M.primera(M.O, b, 5); d[v] = np.where(ok, (x - e) / at, np.nan); d[v + "_usd"] = np.where(ok, (x / e - 1) * hoy * pv - costos.friccion_rt_usd(ct, "base"), np.nan)
    return s, d
def main():
    z = np.load(sys.argv[1]); uni, dev, zz, dias, tr = (z[k] for k in ("uni", "dev", "z", "dias", "tramo")); n = np.maximum(uni.sum(1), 1); X = pd.DataFrame({f"{c}": ((dev < q) & uni).sum(1) / n for c, q in (("10", -.1), ("15", -.15), ("20", -.2))} | {"z2": ((zz < -2) & uni).sum(1) / n, "arriba15": ((dev > .15) & uni).sum(1) / n, "mediana": -np.nanmedian(np.where(uni, dev, np.nan), 1)}, dias); g = X.groupby(tr)
    for c in ("15", "z2"): X["gira_" + c] = np.where((X[c] < .8 * g[c].shift(1)) & (g[c].shift(1) >= g[c].transform(lambda x: x.rolling(5).max())), g[c].shift(1), 0.0)
    X.round(5).to_csv(AQUI + "/AMPLITUD.csv.gz", index_label="fecha"); print(X.quantile([.5, .8, .9, .95, .99]).round(3).to_string())
    with ProcessPoolExecutor(3) as ex: R = dict(ex.map(mercado, IND))
    T, D0 = [], {}
    for s, d in R.items():
        i = np.searchsorted(dias, d.index) - 1; bien = (i >= 0); fe = pd.to_datetime(pd.Series(d.index).astype(str)); ay = pd.to_datetime(pd.Series(dias[np.maximum(i, 0)]).astype(str)); bien &= ((fe - ay).dt.days <= 5).to_numpy(); Y = X.iloc[np.maximum(i, 0)].set_index(d.index); Y[~bien] = np.nan; D0[s] = d.join(Y.add_prefix("s_"))
    for v in VENT:
        A = pd.concat([D0[s][v] for s in IND], axis=1).mean(axis=1); US = pd.concat([D0[s][v + "_usd"] for s in IND], axis=1).sum(axis=1, min_count=2); Y = D0["ES"]
        for c, cs in (("10", (.1, .2, .3, .45)), ("15", (.05, .1, .15, .25)), ("20", (.02, .05, .1, .15)), ("z2", (.05, .1, .2, .3)), ("mediana", (.02, .04, .06)), ("gira_15", (.05, .1, .15)), ("gira_z2", (.05, .1, .2))):
            for q in cs:
                m = (Y["s_" + c] >= q).reindex(US.index).fillna(False) & US.notna() & (US.index >= 20060101); x, a = US[m], A[m]; y = x.index // 10000; r = x.index >= 20180101
                if len(x) < 30: continue
                T.append(dict(ventana=v, senal=c, corte=q, dias=len(x), atr=a.mean(), usd=x.mean(), t=x.mean() / x.std() * len(x) ** .5, par=x[y % 2 == 0].mean(), impar=x[y % 2 == 1].mean(), sin5=x.sort_values()[:-5].mean(), dias_2018=int(r.sum()), usd_2018=x[r].mean(), t_2018=x[r].mean() / x[r].std() * r.sum() ** .5 if r.sum() > 10 else np.nan))
        k = US[(US.index >= 20060101) & Y.s_15.reindex(US.index).notna()]; print(v, "todos los días", len(k), round(k.mean(), 1), "2018+", round(k[k.index >= 20180101].mean(), 1))
    F = pd.DataFrame(T); F.round(3).to_csv(AQUI + "/AMPLITUD_INDICES.csv", index=False); print(F.round(2).to_string()); V = pd.read_parquet("data/m1nt8/cboe_volatility_daily.parquet").vix_ivp_252_prev_close; V.index = V.index.strftime("%Y%m%d").astype(int); Y = D0["ES"]
    for v in ("noche y día 18:05-15:55", "día 09:31-15:55"):          # ¿agrega algo al miedo ya conocido? VIX de la víspera en el quinto más alto de un año
        u = pd.concat([D0[s][v + "_usd"] for s in IND], axis=1).sum(axis=1, min_count=2); u = u[u.index >= 20060101]; y, p = Y.reindex(u.index), V.reindex(u.index); al, hu = p >= 80, y.s_15 >= .05
        for n, m in (("miedo y hundidas", al & hu), ("miedo solo", al & ~hu), ("hundidas sin miedo", ~al & hu & p.notna()), ("nada", ~al & ~hu)): x = u[m].dropna(); print(v, n, len(x), round(x.mean()), "t", round(x.mean() / x.std() * len(x) ** .5, 2))
if __name__ == "__main__": main()
