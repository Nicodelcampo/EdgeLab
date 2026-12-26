"""Prueba 2 de N1 en OANDA (medio, bruto; costo supuesto) y N2 en EMD. Uso: afuera.py <carpeta n4 de metales>."""
from base import *
from prueba import general, n2, extra
def oanda(s, dirs):
    f = [x for d in dirs for x in sorted(Path(d).glob(f"{s[:6]}_*.parquet"))]; d = pd.concat([pd.read_parquet(x) for x in f]); v = [c for c in d.columns if c.lower().startswith("vol")][0]
    ny = pd.to_datetime(d.time, unit="s", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None) + pd.Timedelta(hours=6); ses = ny.dt.strftime("%Y%m%d").astype(int).to_numpy(); m = (ny.dt.hour * 60 + ny.dt.minute).to_numpy()
    ok = {x: a5_bloque(int(x)) == "DESC" and pd.Timestamp(str(x)).weekday() < 5 for x in np.unique(ses)}; k = np.array([ok[x] for x in ses]) & (m < 1360); q, i = np.unique(ses[k], return_inverse=True); p = P(); p.s, p.ses = s, q
    for x, c in zip("OHLCV", ["open", "high", "low", "close", v]): a = np.full((len(q), NM), np.nan); a[i, m[k]] = d[c].to_numpy()[k]; setattr(p, x, a)
    return termina(p, np.zeros(len(q), bool))
F = []; A = []; G = dict(petroleo=["BCOUSD"], azucar=["SUGARUSD"], divisas=["USDSEK", "USDNOK", "USDMXN", "USDZAR", "USDSGD"], platino_paladio=["XPTUSD", "XPDUSD"]); COS = dict(petroleo=.045, azucar=.10, divisas=.06, platino_paladio=.10)
for g, l in G.items():
    for s in l:
        p = oanda(s, [TMP / "oanda", sys.argv[1]]); p.s = s
        for n, kw in (("N1", {}), ("tarde", dict(atraso=2)), ("placebo cargada", dict(alto=True))): x = general(p, **kw).assign(c=COS[g], grupo=g, regla=n); A.append(x)
        print(s, p.n, "flaca<.4:", round(np.mean(p.vr < .4), 2), flush=True)
A = pd.concat(A); A.to_pickle(TMP / "afuera.pkl")
for n, a in A.groupby("regla"):
    nuevo = a[a.grupo != "platino_paladio"]
    for c, x in [("TODOS LOS NUEVOS", nuevo), ("nuevos 2010-2018", nuevo[nuevo.ses < 20190101]), ("nuevos 2019-2026", nuevo[nuevo.ses > 20190101])] + list(a.groupby("grupo")) + (list(a.groupby("sym")) if n == "N1" else []): F.append(fila(x, regla=n, corte=c) | dict(sin10=extra(x)["sin10"]))
T = pd.DataFrame(F); T.to_csv(AQUI / "T7_AFUERA_N1.csv", index=False); pd.set_option("display.width", 220); print(T.to_string(index=False))
CLASE["emd"] = ["EMD"]; e = n2(panel("EMD")); print("N2 en EMD, bruto:", fila(e), "| compras", tt(e.g[e.lado > 0]), (e.lado > 0).sum(), "| ventas", tt(e.g[e.lado < 0]))
# compras de N2 contra comprar todas las noches a la misma hora, por mitad
B = pd.read_pickle(TMP / "n2.pkl"); C = []
for s in CLASE["indices"]:
    p = panel(s); g = (px(p, 570) - px(p, 37)) / p.u; C.append(pd.DataFrame(dict(sym=s, ses=p.ses, g=g))[p.ok & np.isfinite(g)])
C = pd.concat(C); 
for n, r in (("impares", 1), ("pares", 0)):
    z = lambda d: d[(d.ses // 10000) % 2 == r]; b = z(B); y = z(C); print(n, "compras", np.round(tt(dia(b.g[b.lado > 0] - b.c[b.lado > 0], b.ses[b.lado > 0])), 3), "ventas", np.round(tt(dia(b.g[b.lado < 0] - b.c[b.lado < 0], b.ses[b.lado < 0])), 3), "| comprar todas las noches, bruto", np.round(tt(dia(y.g, y.ses)), 3))
