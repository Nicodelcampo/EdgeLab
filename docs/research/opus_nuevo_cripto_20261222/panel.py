"""Paneles SÓLO con días DESC (UTC): BTC/ETH cada 15 min desde M1 y top 20 PIT en 4H. Se lee mes DESC por mes DESC."""
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
from edgelab.holdout import a5_bloque
R = Path(__file__).resolve().parents[3]; CA = Path(__file__).parent / "_cache"; CA.mkdir(exist_ok=True); D = Path("E:/EdgeLab-rev1206/data")
EXC = set("AAPL AMZN BUSD BZ CL COIN DRAM EUR EWY FDUSD GBP GLD GOOGL HOOD INTC JPY KORU META MSFT MSTR MU NVDA PAXG PLTR QQQ SKHYNIX SLV SNDK SOXL SPCX SPX TSLA TUSD USDC USDP USO XAG XAU BTCDOM DEFI".split())
dd = pd.date_range("2020-01-01", "2026-09-30"); dd = dd[[a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in dd]]
if __name__ == "__main__":
    meses = sorted(set(dd.to_period("M"))); AG = dict(open="first", high="max", low="min", close="last", quote_volume="sum", taker_quote="sum")
    for s in ("BTCUSDT", "ETHUSDT"):
        L = []
        for m in meses:
            a, b = m.start_time, (m + 1).start_time
            t = pq.read_table(D / f"crypto_binance_um_1m/{s}_1m.parquet", columns=list(AG) + ["dt"], filters=[("dt", ">=", a), ("dt", "<", b)]).to_pandas()
            if "dt" in t: t = t.set_index("dt")
            t = t[t.index.normalize().isin(dd)]; L.append(t.resample("15min").agg(AG).dropna())
        x = pd.concat(L).astype("float64"); x.to_parquet(CA / f"{s}_15m.parquet"); print(s, len(x) / 96, x.index[0], x.index[-1])
    G = pd.date_range("2020-10-01", "2026-09-30 20:00", freq="4h"); G = G[G.normalize().isin(dd)]
    u = pd.read_csv(R / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); u = u[(u.mes <= "2026-09") & (u.rango <= 25)]
    pit = {(m, s) for m, s in zip(u.mes, u.simbolo)}; P = {k: {} for k in "OHLCQT"}; F = {}
    for s in sorted(set(u.simbolo)):
        f = D / f"crypto_binance_pit_4h/{s}_4h.parquet"
        if not s.isascii() or s[:-4] in EXC or not f.exists(): continue
        x = pd.read_parquet(f, columns=["open", "high", "low", "close", "qvol", "taker_qvol"])
        if x.index.tz is not None: x.index = x.index.tz_localize(None)
        x = x[x.index.isin(G)]
        for k, c in zip("OHLCQT", x.columns): P[k][s] = x[c].astype("float64")
        g = D / f"crypto_binance_pit_1d/{s}_1d_funding.parquet"
        if g.exists():
            q = pd.read_parquet(g, columns=["funding"]).funding; q.index = q.index.tz_localize(None) if q.index.tz is not None else q.index; F[s] = q[q.index.isin(dd)]
    cols = sorted(P["C"]); mm = G.strftime("%Y-%m"); W = {k: pd.DataFrame(P[k]).reindex(index=G, columns=cols).to_numpy() for k in P}
    U = np.array([[(m, s) in pit for s in cols] for m in sorted(set(mm))]); U = U[pd.Series(mm).map({m: i for i, m in enumerate(sorted(set(mm)))}).to_numpy()]
    np.savez_compressed(CA / "p4h.npz", t=G.values, cols=np.array(cols), pit=U, F=pd.DataFrame(F).reindex(index=G.normalize(), columns=cols).to_numpy(), **W); print(len(cols), len(G) / 6, U.sum(1).mean())
