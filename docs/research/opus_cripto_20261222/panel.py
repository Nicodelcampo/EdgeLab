"""Arma los paneles 4H y 1H SÓLO con días DESC (a5_bloque por día). Fuera de DESC todo queda NaN: los indicadores no ven otros bloques."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R)); DIR = Path(__file__).parent; CA = DIR / "_cache"; CA.mkdir(exist_ok=True)
from edgelab.holdout import a5_bloque
D = Path("E:/EdgeLab-rev1206/data")
EXC = set("AAPL AMZN BUSD BZ CL COIN DRAM EUR EWY FDUSD GBP GLD GOOGL HOOD INTC JPY KORU META MSFT MSTR MU NVDA PAXG PLTR QQQ SKHYNIX SLV SNDK SOXL SPCX SPX TSLA TUSD USDC USDP USO XAG XAU BTCDOM DEFI".split())
G = pd.date_range("2021-01-01", "2026-09-30 20:00", freq="4h")
dg = G.normalize(); ud = dg.unique(); esd = {d: a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in ud}
DESC = np.array([esd[d] for d in dg]); idx = G[DESC]                       # sólo estas filas se guardan de cada archivo
def main():
    u = pd.read_csv(R / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); u = u[u.mes <= "2026-09"]
    P = {k: {} for k in "C QV CNT TQV F".split()}
    for f in sorted((D / "crypto_binance_pit_4h").glob("*_4h.parquet")):
        s = f.name[:-11]
        if not s.isascii() or s[:-4] in EXC: continue
        d = pd.read_parquet(f, columns=["close", "qvol", "count", "taker_qvol"])
        if d.index.tz is not None: d.index = d.index.tz_localize(None)
        d = d[d.index.isin(idx)]
        if len(d) < 60: continue
        for k, c in zip("C QV CNT TQV".split(), d.columns): P[k][s] = d[c].astype("float64")
        g = D / "crypto_binance_pit_1d" / f"{s}_1d_funding.parquet"
        if g.exists():
            q = pd.read_parquet(g, columns=["funding"]); q.index = q.index.tz_localize(None) if q.index.tz is not None else q.index
            q = q[q.index.normalize().isin(idx)]; P["F"][s] = q.funding.groupby(q.index.normalize()).last()
    cols = sorted(P["C"]); W = {k: pd.DataFrame(P[k]).reindex(index=G, columns=cols) for k in "C QV CNT TQV".split()}
    Fd = pd.DataFrame(P["F"]).reindex(index=ud, columns=cols)
    pit = np.zeros((len(G), len(cols)), bool); m = G.strftime("%Y-%m"); pos = {c: j for j, c in enumerate(cols)}
    for mm, g in u.groupby("mes"):
        r = np.flatnonzero(m == mm)
        for s in g.simbolo:
            if s in pos and len(r): pit[r, pos[s]] = True
    T = pd.read_csv(R / "docs/research/cripto_prop_hyro_20261215/BYBIT_LISTADO.csv").set_index("binance"); byb = np.zeros_like(pit)
    for c, j in pos.items():
        a = T.alta.get(c); b = T.baja.get(c)
        if isinstance(a, str) and a < "2026-10-01":
            ok = G >= pd.Timestamp(a) + pd.Timedelta(days=180)
            if isinstance(b, str) and b < "2026-10-01": ok &= G < pd.Timestamp(b) - pd.Timedelta(days=2)
            byb[:, j] = ok
    assert not W["C"][~DESC].notna().any().any()
    np.savez_compressed(CA / "p4h.npz", t=G.values, cols=np.array(cols), desc=DESC, pit=pit, byb=byb, F=Fd.reindex(dg).to_numpy("float32"),
        **{k: W[k].to_numpy("float32" if k != "C" else "float64") for k in W})
    print(len(cols), DESC.sum() / 6, W["C"].notna().sum().sum())
    # 1H: cierre, max, min relativos (sólo meses que son DESC; filtro por día)
    H = pd.date_range("2022-01-01", "2026-09-30 23:00", freq="1h"); hd = np.array([esd[d] for d in H.normalize()]); H = H[hd]; hs = set(H.strftime("%Y-%m"))
    A = {k: np.full((len(H), len(cols)), np.nan, "float32") for k in ("c", "h", "l")}; n = 0
    for f in sorted((D / "crypto_binance_1h_prop").glob("*.parquet")):
        s, ym = f.stem.rsplit("_", 1)
        if ym not in hs or s not in pos: continue
        d = pd.read_parquet(f); d.index = pd.to_datetime(d.t, unit="ms"); d = d[~d.index.duplicated(keep="last")]; d = d[d.index.isin(H)]
        r = H.get_indexer(d.index); n += 1
        for k, c in (("c", "close"), ("h", "high"), ("l", "low")): A[k][r, pos[s]] = d[c].to_numpy()
    np.savez_compressed(CA / "p1h.npz", t=H.values, **A); print("1h", n, A["c"].shape)
if __name__ == "__main__": main()
