"""Familia 12 afuera: último hábil del mes, contra lo movido en el mes (> 2 rangos), apertura a cierre, en ETF e índices diarios de Yahoo que no eligieron la regla. Sólo días DESC."""
import json, ssl, sys, time, urllib.parse, urllib.request
import numpy as np, pandas as pd
from flujos import *
pd.set_option("display.width", 220)
CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
LISTA = {"ETF EE. UU. hasta 2005": (["SPY", "QQQ", "DIA", "MDY", "IWM"], 1993, 2005, "America/New_York"), "índices de afuera": (["^GDAXI", "^N225", "^HSI", "^FCHI", "^STOXX50E", "^AXJO"], 1993, 2026, None),
         "ETF de países": (["EWJ", "EWG", "EWU", "EWC", "EWA", "EEM"], 1996, 2026, "America/New_York")}


def diario(s):
    f = N3 / "yahoo" / (s.replace("^", "i_") + ".csv"); f.parent.mkdir(exist_ok=True)
    if not f.exists():
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1=725846400&period2=1790726400&interval=1d&events=div"
        r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60, context=CTX))["chart"]["result"][0]; q = r["indicators"]["quote"][0]
        ses = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).strftime("%Y%m%d").astype(int); d = pd.DataFrame(dict(ses=ses, o=q["open"], h=q["high"], l=q["low"], c=q["close"])).dropna()
        d[[a5_bloque(int(x)) == "DESC" for x in d.ses]].to_csv(f, index=False); time.sleep(1)
    return pd.read_csv(f)


def ops(s, a, b, u=2., dia=1, medio=False):
    d = diario(s); d = d[(d.h > d.l)].reset_index(drop=True); q = pd.to_datetime(d.ses.astype(str)); mes = d.ses // 100; rg = (d.h - d.l).rolling(20, min_periods=8).mean().shift(1)
    rep = (d.o == d.c.shift(1)).groupby(d.ses // 10000).transform("mean"); m = ((d.c - d.o.groupby(mes).transform("first")) / rg).groupby(mes).shift(1)   # aperturas copiadas del cierre anterior: año descartado
    fin = np.array([np.busday_count(x, y) for x, y in zip(q.values.astype("M8[D]"), ((q + pd.offsets.MonthEnd(0)) + pd.Timedelta(days=1)).values.astype("M8[D]"))]); ini = np.array([np.busday_count(x, y) + 1 for x, y in zip(q.values.astype("M8[M]").astype("M8[D]"), q.values.astype("M8[D]"))])
    k = (((fin > 5) & (ini > 5)) if medio else (fin == dia)) & (np.abs(m) > u) & rg.gt(0) & (rep < .2) & (d.ses // 10000 >= a) & (d.ses // 10000 <= b)
    return pd.DataFrame(dict(sym=s, ses=d.ses, g=-np.sign(m) * (d.c - d.o) / rg, c=0.05, m=m))[k]


out = []
for g, (S, a, b, _) in LISTA.items():
    T = lambda **k: pd.concat([ops(s, a, b, **k) for s in S]); d = T(); out += [med(d, g), med(T(medio=True), "  placebo: hábiles del medio"), med(T(u=1.), "  vecina: más de 1"), med(T(u=3.), "  vecina: más de 3"), med(T(dia=2), "  penúltimo hábil"),
        med(d[d.m > 0], "  sólo ventas (el mes subió)"), med(d[d.m < 0], "  sólo compras")]
    print(g, {s: (len(x), round(x.g.mean(), 2)) for s, x in d.groupby("sym")})
T = pd.DataFrame(out); T.to_csv(AQUI / "T6_FINMES_INDICES_AFUERA.csv", index=False); print(T.to_string(index=False))
