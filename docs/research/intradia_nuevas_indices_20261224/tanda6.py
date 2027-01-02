"""Tanda 6: la misma regla, sin tocar, en indices de otras plazas (hora propia) y en otra fuente para el S&P. DESC, precio medio, costo = spread de la entrada y la salida."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *; from edgelab import holdout
import pyarrow.parquet as pq
CF = [("USA500IDXUSD_m1_jforex", "America/New_York", "09:31", "15:30", "15:50", "15:55"), ("FRAIDXEUR_m1", "Europe/Paris", "09:01", "17:00", "17:20", "17:25"), ("GBRIDXGBP_m1", "Europe/London", "08:01", "16:00", "16:20", "16:25"),
      ("AUSIDXAUD_m1", "Australia/Sydney", "10:11", "15:30", "15:50", "15:55"), ("JPNIDXJPY_m1", "Asia/Tokyo", "09:01", "14:30", "14:50", "14:55")]
for n, tz, ap, w0, w1, ci in CF:
    f = ROOT / f"data/dukascopy_m1/{n}.parquet"; cs = ["time_utc_ns", "bid_open", "ask_open", "bid_high", "ask_low"]; d = pd.read_parquet(f, columns=[c for c in cs if c in pq.read_schema(f).names])
    d = d[d.time_utc_ns < holdout.HOLDOUT_APERTURA_UTC_NS]; t = pd.to_datetime(d.time_utc_ns, utc=True).dt.tz_convert(tz); fe = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).to_numpy(); hm = t.dt.strftime("%H:%M").to_numpy() if len(d) < 1 else (t.dt.hour * 60 + t.dt.minute).to_numpy()
    b = {x: holdout.a5_bloque(int(x)) == "DESC" for x in np.unique(fe)}; k = np.array([b[x] for x in fe]); d, fe, hm = d[k], fe[k], hm[k]; mid = ((d.bid_open + d.ask_open) / 2).to_numpy(); sp = (d.ask_open - d.bid_open).to_numpy(); m = lambda s: int(s[:2]) * 60 + int(s[3:])
    G = pd.DataFrame(dict(f=fe, m=hm, p=mid, s=sp)); rth = G[(G.m >= m(ap)) & (G.m <= m(ci))]; pt = lambda h, c="p": rth[rth.m == m(h)].set_index("f")[c]
    g = rth.groupby("f").p; X = pd.DataFrame(dict(a=pt(ap), c=pt(ci), w0=pt(w0), w1=pt(w1), sa=pt(ap, "s"), sc=pt(ci, "s"), rg=g.max() - g.min(), cnt=g.size())).sort_index(); X = X[X.cnt > 200]
    X["atr"] = X.rg.rolling(20, min_periods=15).mean().shift(1); fd = pd.to_datetime(pd.Series(X.index).astype(str)); cont = (fd.diff().dt.days.to_numpy() <= 5)
    u = ((X.w1 - X.w0) / X.atr).shift(1).where(cont); l = -np.sign(u).where(u.abs() > .15 * 1.25, 0)        # rango de sesion regular en lugar de ATR de 24 h: umbral un poco mayor
    y = l * (X.c - X.a) / X.atr; y = y[l != 0].dropna(); co = ((X.sa + X.sc) / 2 / X.atr).reindex(y.index); Y = y.index // 10000; z = y - co
    print(n, Y.min(), Y.max(), "n", len(y), "bruto", y.mean().round(4), "t", (y.mean() / y.std() * len(y) ** .5).round(2), "neto", z.mean().round(4), "t", (z.mean() / z.std() * len(z) ** .5).round(2), "2018+ bruto", y[Y >= 2018].mean().round(4))
