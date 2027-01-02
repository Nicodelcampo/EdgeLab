"""Pista 4: RUPTURA_NY congelada (k 2, 14 días, ancla 09:30 NY, vuelta a la apertura, sale 17:00) y su filtro de funding, en datos que no la eligieron.
python cripto.py <carpeta de bajar_cripto.py> <carpeta con BTCUSDT_15m.parquet y ETHUSDT_15m.parquet de 2020-26>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from comun import AQUI, RAIZ, desc, fila, t_dia

D, E = Path(sys.argv[1]), Path(sys.argv[2]); N = 30
OFF = np.array([i for i in range(N) if 60 <= (i + 1) * 15 <= 390 and (i + 1) * 15 % 30 == 0])


def ruptura(ruta, sym, costo_hoy):
    """Una fila por operación, más la matriz de aperturas por día para el placebo."""
    x = pd.read_parquet(ruta, columns=["open", "close"]); g = pd.date_range(x.index[0].normalize(), x.index[-1].normalize() + pd.Timedelta(days=2), freq="15min"); x = x.reindex(g); O, C = x.open.to_numpy(), x.close.to_numpy()
    ny = g.tz_localize("UTC").tz_convert("America/New_York"); a = np.flatnonzero((ny.hour * 60 + ny.minute) == 570); a = a[a + N + 1 < len(g)]; f = np.array(ny[a].strftime("%Y%m%d").astype(int)); utc = g.normalize(); dd = desc(utc.strftime("%Y%m%d").astype(int)[a]) & desc(utc.strftime("%Y%m%d").astype(int)[a + N])
    M = C[a[:, None] + np.arange(N)] / O[a][:, None] - 1; V = pd.DataFrame(np.abs(M)).rolling(14, min_periods=14).mean().shift(1).to_numpy(); P = O[a[:, None] + np.arange(N + 1)]; R = []
    for i in range(len(a)):
        z = M[i, OFF] > 2 * V[i, OFF]
        if not z.any() or not dd[i]: continue
        e = OFF[z.argmax()] + 1; w = np.flatnonzero(C[a[i] + e:a[i] + N] < O[a[i]]); s = e + w[0] + 1 if len(w) else N; b = P[i, s] / P[i, e] - 1
        if not np.isfinite(b): continue
        t0, t1 = g[a[i] + e], g[a[i] + s]; cortes = int(t1.timestamp() // 28800 - t0.timestamp() // 28800); hoy = costo_hoy + cortes; ep = 50 if t0 < pd.Timestamp("2017-08-17") else 24 if t0 < pd.Timestamp("2020-01-01") or costo_hoy == 20 else 12 + cortes
        R.append(dict(sym=sym, f=f[i], lado=1., e=e, s=s, dia=t0.normalize(), bruto=b * 1e4, neto=b * 1e4 - hoy, neto_epoca=b * 1e4 - ep))
    return pd.DataFrame(R), (f[dd], P[dd]), int((np.isfinite(V[:, 10]) & dd).sum())


def azar(o, U, reps=1000):
    """Mismas monedas, horas de entrada y salida, en otro día DESC del mismo año; el día se sortea junto para todas las monedas."""
    rng = np.random.default_rng(20261225); tot = np.zeros(reps); n = 0
    for (a, _), g in o.assign(a=o.f // 10000).groupby(["a", "f"]):
        T = [pd.Series(1e4 * (U[r.sym][1][:, r.s] / U[r.sym][1][:, r.e] - 1), U[r.sym][0]) for r in g.itertuples()]; T = pd.concat([q[q.index // 10000 == a] for q in T], axis=1).dropna().to_numpy()
        if len(T): tot += T[rng.integers(0, len(T), reps)].sum(1); n += len(g)
    m = tot / n; return round(float(m.mean()), 1), round(float((1 + (m >= o.bruto.mean()).sum()) / (reps + 1)), 3)


def funding(o, minimo="2019-09-01"):
    """1 si el funding de ayer <= mediana de 30 días (sólo días DESC, mínimo 15)."""
    q = np.full(len(o), np.nan); dd = pd.date_range(minimo, "2026-09-30"); de = dd[desc(dd.strftime("%Y%m%d").astype(int))]
    for s in o.sym.unique():
        x = pd.read_parquet(RAIZ / f"data/crypto_binance_pit_1d/{s}USDT_1d_funding.parquet", columns=["funding"]).funding; x.index = pd.DatetimeIndex(x.index).tz_localize(None).normalize(); x = x[x.index.isin(de)]; x = x.groupby(level=0).last().reindex(dd).shift(1); m = x.rolling(30, min_periods=15).median(); z = (x <= m).astype(float).where(x.notna() & m.notna()); k = (o.sym == s).to_numpy(); q[k] = z.reindex(o.dia[k]).to_numpy()
    return q


def main():
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_colwidth", 130); T = []; U = {}
    def junta(L): return pd.concat([q[0] for q in L]).sort_values(["f", "sym"]).reset_index(drop=True)
    def agrega(n, o, u):
        r = fila(n, o, dec=1); r.update(dict(zip(("placebo", "p"), azar(o, u)))) if len(o) >= 10 else None; T.append(r); return r
    pub = {s: ruptura(E / f"{s}USDT_15m.parquet", s, 12) for s in ("BTC", "ETH")}; o = junta(pub.values()); u = {s: q[1] for s, q in pub.items()}; print("CONTROL publicado 370 ops, bruto 48,5, neto 36,0:", len(o), round(o.bruto.mean(), 1), round(o.neto.mean(), 1)); agrega("publicado 2020-26 (control)", o, u)
    q = funding(o); a = o[(o.f > 20220000)]; qa = q[(o.f > 20220000)]; print("CONTROL funding 137/69,4 y 125/1,7:", (qa == 1).sum(), round(a.neto[qa == 1].mean(), 1), (qa == 0).sum(), round(a.neto[qa == 0].mean(), 1)); agrega("publicado funding bajo 2022+", a[qa == 1], u); se_f = a[qa == 1]; pubo = o
    v = {("BTC", 0): ruptura(D / "bs_BTC.parquet", "BTC", 12), ("ETH", 0): ruptura(D / "cb_ETH.parquet", "ETH", 12), ("BTC", 1): ruptura(D / "bn_BTCUSDT.parquet", "BTC", 12), ("ETH", 1): ruptura(D / "bn_ETHUSDT.parquet", "ETH", 12)}
    u = {s: tuple(np.concatenate([v[s, 0][1][k], v[s, 1][1][k]]) for k in (0, 1)) for s in ("BTC", "ETH")}; no = junta(v.values()); print("días útiles", {k: q[2] for k, q in v.items()}); agrega("PRINCIPAL BTC+ETH 2013-2019", no, u)
    for s in ("BTC", "ETH"): agrega(f"{s} sólo", no[no.sym == s], u)
    agrega("BTC+ETH 2013-2016", no[no.f < 20170000], u); agrega("BTC+ETH 2017-2019", no[no.f >= 20170000], u); agrega("BTC+ETH 2018-2019", no[no.f >= 20180000], u)
    al = {f.stem[3:-4]: ruptura(f, f.stem[3:-4], 20) for f in sorted(D.glob("bn_*USDT.parquet")) if f.stem[3:6] not in ("BTC", "ETH")}; ao = junta(al.values()); ua = {s: q[1] for s, q in al.items()}; agrega("10 altcoins 2018-2021", ao, ua); agrega("10 altcoins 2018-2019", ao[ao.f < 20200000], ua); agrega("10 altcoins 2020-2021", ao[ao.f >= 20200000], ua)
    a2 = ao[ao.f >= 20200000].reset_index(drop=True); q = funding(a2); agrega("altcoins 2020-21, funding bajo", a2[q == 1], ua); agrega("altcoins 2020-21, funding alto", a2[q == 0], ua)
    rc = {f.stem[3:-4]: ruptura(f, f.stem[3:-4], 20) for f in sorted(D.glob("rc_*USDT.parquet"))}; ro = junta(rc.values()); ur = {s: z[1] for s, z in rc.items()}; agrega("[después] 10 altcoins 2022-2026, mismas fechas que lo elegido", ro, ur); w = funding(ro); agrega("[después] las mismas, funding bajo", ro[w == 1], ur); agrega("[después] las mismas, funding alto", ro[w == 0], ur)
    d = a2.assign(q=q).dropna(subset="q"); x, y = (d[d.q == k] for k in (1, 0)); from comun import ee; print("funding bajo - alto en altcoins: dif bruta", round(x.bruto.mean() - y.bruto.mean(), 1), "t", round((x.bruto.mean() - y.bruto.mean()) / (ee(x, "bruto") ** 2 + ee(y, "bruto") ** 2) ** .5, 2))
    # ¿la hora de NY importa también en lo viejo? lo que hay es lo congelado; sólo se parte por año
    print("por año", no.groupby(no.f // 10000).neto.agg(["size", "mean"]).round(1).T.to_dict()); print("altcoins por año", ao.groupby(ao.f // 10000).neto.agg(["size", "mean"]).round(1).T.to_dict())
    R = pd.DataFrame(T); print(R.to_string()); R.to_csv(AQUI / "TABLA_4_CRIPTO.csv", index=False)
    S = pd.concat([no.assign(dato="BTC_ETH_2013_2019"), ao.assign(dato="ALTCOINS_2018_2021"), ro.assign(dato="ALTCOINS_2022_2026"), pubo.assign(dato="PUBLICADO_2020_2026")]); S[["dato", "sym", "f", "bruto", "neto", "neto_epoca"]].round(2).to_csv(AQUI / "OPS_4_CRIPTO.csv", index=False)


if __name__ == "__main__":
    main()
