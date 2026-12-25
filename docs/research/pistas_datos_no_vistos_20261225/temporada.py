"""Pista 3: TEMPORADA (días 10 a 45 del trimestre) tras 5 sesiones que suman menos de -1 ATR, comprar y cerrar en la misma sesión. Regla congelada.
INTA=<carpeta> python temporada.py <carpeta temporal>  (usa los lectores de indices.py)"""
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from comun import AQUI, RAIZ, desc, ee, fila
from indices import yahoo

W = ("open", "high", "low", "close"); HOY = 1_790_805_600_000_000_000


def sesiones(sym, desde=0, hasta=99999999, m1dk=False):
    """Sesión NY 18:00 a 17:00, sólo DESC: máximo, mínimo, último, precio de las 16:00, medio y horquilla a la entrada (02:05 Europa, 20:05 Asia) y a las 15:50."""
    ent = 485 if sym[:3] in ("DEU", "FRA", "GBR", "CHE") else 125; sal = 1310; P = []          # minutos desde las 18:00
    def corta(ns, O, H, L, C, sp):
        t = pd.DatetimeIndex(pd.to_datetime(ns, unit="ns", utc=True)).tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6); f = (t.year * 10000 + t.month * 100 + t.day).to_numpy(np.int64); m = (t.hour * 60 + t.minute).to_numpy(); k = desc(f) & (t.dayofweek < 5) & (m < 1380) & (f >= desde) & (f < hasta); P.append(pd.DataFrame(dict(f=f, m=m, o=O, h=H, l=L, c=C, sp=sp))[k])
    if m1dk:
        for d in pd.read_csv(RAIZ / f"data/m1dk/{sym}-M1-.csv", chunksize=800000):
            d = d[(d.Date < 20261001) & (d.Date >= desde - 10000)]
            if len(d): corta(pd.to_datetime(d.Date.astype(str) + " " + d.Time, format="%Y%m%d %H:%M:%S").to_numpy("datetime64[ns]").astype(np.int64), *(d[k].to_numpy(float) for k in ("Open", "High", "Low", "Close")), np.nan)
    else:
        a = f"data/dukascopy_m1/{sym}_m1" + ("_jforex" if sym[:3] == "CHE" else "") + ".parquet"; q = pq.ParquetFile(RAIZ / a)
        for G in np.array_split(np.arange(q.num_row_groups), min(q.num_row_groups, 6)):
            d = q.read_row_groups(G.tolist(), columns=["time_utc_ns"] + [f"{x}_{y}" for x in ("bid", "ask") for y in W]).to_pandas(); d = d[d.time_utc_ns < HOY]; corta(d.time_utc_ns.to_numpy(), *(((d["bid_" + y] + d["ask_" + y]) / 2).to_numpy() for y in W), (d.ask_open - d.bid_open).to_numpy())
    d = pd.concat(P).sort_values(["f", "m"], kind="stable").drop_duplicates(["f", "m"]); d = d[~(d.sp < 0)]; d = d[d.groupby("f").m.transform("size") >= 300]; g = d.groupby("f"); T = pd.DataFrame(dict(h=g.h.max(), l=g.l.min(), c=g.c.last(), c16=d[d.m < 1320].groupby("f").c.last()))
    for n, x in (("ent", ent), ("sal", sal)): v = d[(d.m >= x) & (d.m < x + 20)].groupby("f"); T[n] = v.o.first(); T["sp_" + n] = v.sp.first()
    return T


def prepara(T, sym, costo):
    """Agrega ATR, suma de 5 sesiones (los huecos cuentan 0, igual que la tanda original) y ventana de temporada."""
    dt = pd.to_datetime(T.index.astype(str)); cont = np.r_[False, np.diff(dt.to_numpy()).astype("timedelta64[D]").astype(int) <= 5]; cp = np.where(cont, T.c.shift(), np.nan); atr = pd.Series(np.fmax(T.h, cp) - np.fmin(T.l, cp)).rolling(20, min_periods=15).mean().shift(1).to_numpy()
    r = np.where(cont, T.c16.diff(), np.nan) / atr; s5 = pd.Series(np.nan_to_num(r)).rolling(5).sum().shift(1).to_numpy(); lu = dt - pd.to_timedelta(dt.dayofweek, unit="D"); q = pd.to_datetime(dict(year=lu.year, month=(lu.month - 1) // 3 * 3 + 1, day=1)) - pd.Timedelta(days=1); n = (lu - pd.DatetimeIndex(q)).days.to_numpy()
    g = (T.sal - T.ent).to_numpy(); hoy, ep = costo(T, atr); x = pd.DataFrame(dict(sym=sym, f=T.index.to_numpy(), lado=1., bruto=g / atr, neto=(g - hoy) / atr, neto_epoca=(g - ep) / atr, pb=1e4 * (g - hoy) / T.ent.to_numpy(), temp=(n >= 10) & (n <= 45), baja=s5 < -1)); return x[np.isfinite(x.neto) & (atr > 0)]


def cfd(T, atr): c = 1.25 * (T.sp_ent + T.sp_sal).to_numpy() / 2 + .6e-4 * T.c16.to_numpy(); return c, c
def dax(T, atr): c = 1.25 * .0094 * atr + .6e-4 * T.c16.to_numpy(); return c, c


def diario(y, sym):
    d = yahoo(y).set_index("f"); T = pd.DataFrame(dict(h=d.high, l=d.low, c=d.close, c16=d.close, sal=d.close, ent=d.close.shift())); cont = np.r_[False, np.diff(pd.to_datetime(T.index.astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) <= 5]; T["ent"] = T.ent.where(cont); T.loc[T.h < T.c, "h"] = T.c; return prepara(T, sym, lambda T, atr: (3e-4 * T.c.to_numpy(), 10e-4 * T.c.to_numpy()))


def main():
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_colwidth", 110); R, G = [], []; E = {}
    for n, s, k in (("DAX", "DEUIDXEUR", dict(m1dk=True, desde=20130901)), ("CAC", "FRAIDXEUR", {}), ("NIK", "JPNIDXJPY", {}), ("ASX", "AUSIDXAUD", {}), ("FTSE", "GBRIDXGBP", {}), ("SMI", "CHEIDXCHF", {})): E[n] = prepara(sesiones(s, **k), n, dax if n == "DAX" else cfd); print(n, len(E[n]), E[n].f.min(), E[n].f.max(), "costo ATR", round((E[n].bruto - E[n].neto).mean(), 3), flush=True)
    h = E["NIK"]; h = h[h.f < 20180000]; pb = float(((h.bruto - h.neto) / h.bruto.abs().clip(lower=1e-9)).median()); T = sesiones("JPNIDXJPY", m1dk=True, desde=20110901, hasta=20160101); T["sp_ent"] = T["sp_sal"] = 10e-4 * T.c16; E["NIK_11_15"] = prepara(T, "NIK_11_15", cfd); print("Japón 2011-15", len(T), "horquilla supuesta 10 pb; costo ATR", round((E["NIK_11_15"].bruto - E["NIK_11_15"].neto).mean(), 3))
    def pide(n, L, t=True, b=True, X=E):
        u = pd.concat([X[k] for k in L]); o = u[(u.temp == t) & (u.baja == b)]; r = fila(n, o, u); R.append(r); return o
    A = {k: E[k][E[k].f >= 20160101] for k in ("DAX", "CAC", "NIK", "ASX")}; G.append(pide("control (elegido) 369 ops, bruto +0,092, neto +0,065", list(A), X=A).assign(dato="ELEGIDO")); G.append(pide("3 PRINCIPAL: FTSE + SMI + Japón 2011-15", ["FTSE", "SMI", "NIK_11_15"]).assign(dato="AFUERA"))
    pide("3 FTSE + SMI 2016+ (mismas fechas que lo elegido)", ["FTSE", "SMI"]); pide("3 Japón 2011-15", ["NIK_11_15"]); pide("3 principal, temporada sin caída", ["FTSE", "SMI", "NIK_11_15"], b=False); pide("3 principal, caída fuera de temporada", ["FTSE", "SMI", "NIK_11_15"], t=False)
    Y = {n: diario(y, n) for n, y in (("DAX", "^GDAXI"), ("CAC", "^FCHI"), ("FTSE", "^FTSE"), ("SMI", "^SSMI"), ("NIK", "^N225"), ("HSI", "^HSI"), ("ASX", "^AXJO"), ("SPX", "^GSPC"), ("NDX", "^NDX"), ("DJI", "^DJI"), ("RUT", "^RUT"))}; print({k: (len(v), int(v.f.min())) for k, v in Y.items()}); X = ["DAX", "CAC", "FTSE", "SMI", "NIK", "HSI", "ASX"]; US = ["SPX", "NDX", "DJI", "RUT"]
    G.append(pide("3 diario 1990-2005: 4 mercados elegidos", ["DAX", "CAC", "NIK", "ASX"], X=Y).assign(dato="DIARIO_1990_2005_CUATRO")); G.append(pide("3 diario 1990-2005: 7 de afuera", X, X=Y).assign(dato="DIARIO_1990_2005_SIETE")); pide("3 diario 1990-2005: EE. UU.", US, X=Y); pide("3 diario, 7, temporada sin caída", X, b=False, X=Y); pide("3 diario, 7, caída fuera de temporada", X, t=False, X=Y)
    Q = pd.DataFrame(R); print(Q.to_string()); Q.to_csv(AQUI / "TABLA_3_TEMPORADA.csv", index=False); pd.concat(G)[["dato", "sym", "f", "bruto", "neto", "neto_epoca", "pb"]].round(4).to_csv(AQUI / "OPS_3_TEMPORADA.csv", index=False)


if __name__ == "__main__":
    main()
