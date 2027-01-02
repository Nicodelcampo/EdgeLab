"""Paneles SÓLO con días DESC (UTC): 4H del universo PIT (para rehacer FC84 y OFI), 1H, y pesos congelados de CRIPTO_COMBO en días DESC.
  python docs/research/s2i_cripto_20261224/panel.py <carpeta_temporal>"""
import gc, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R)); D = R / "data"
from edgelab.holdout import a5_bloque
EXC = set("AAPL AMZN BUSD BZ CL COIN DRAM EUR EWY FDUSD GBP GLD GOOGL HOOD INTC JPY KORU META MSFT MSTR MU NVDA PAXG PLTR QQQ SKHYNIX SLV SNDK SOXL SPCX SPX TSLA TUSD USDC USDP USO XAG XAU BTCDOM DEFI".split())
ud = pd.date_range("2021-01-01", "2026-09-30"); DE = ud[[a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in ud]]
def plano(x): x.index = pd.DatetimeIndex(x.index); x.index = x.index.tz_localize(None) if x.index.tz is not None else x.index; return x
def main(CA):
    G = pd.date_range("2021-01-01", "2026-09-30 20:00", freq="4h"); DESC = G.normalize().isin(DE); idx = G[DESC]
    u = pd.read_csv(R / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); u = u[u.mes <= "2026-09"]; P = {k: {} for k in "C QV CNT TQV F".split()}
    for f in sorted((D / "crypto_binance_pit_4h").glob("*_4h.parquet")):
        s = f.name[:-11]
        if not s.isascii() or s[:-4] in EXC: continue
        d = plano(pd.read_parquet(f, columns=["close", "qvol", "count", "taker_qvol"])); d = d[d.index.isin(idx)]
        if len(d) < 60: continue
        for k, c in zip("C QV CNT TQV".split(), d.columns): P[k][s] = d[c].astype("float64")
        g = D / f"crypto_binance_pit_1d/{s}_1d_funding.parquet"
        if g.exists(): q = plano(pd.read_parquet(g, columns=["funding"])); q = q[q.index.normalize().isin(DE)]; P["F"][s] = q.funding.groupby(q.index.normalize()).last()
    L1, L4 = pickle.load(open(D / "cripto_tope_1m/pesos.pkl", "rb"))["sin_tope"]; w1, w4 = L1["W"], L4["W"]; del L1, L4; gc.collect()
    cols = sorted(set(P["C"]) | set(w1.columns[(w1 != 0).any()]) | set(w4.columns[(w4 != 0).any()])); W = {k: pd.DataFrame(P[k]).reindex(index=G, columns=cols) for k in "C QV CNT TQV".split()}
    # posición del combo que se TIENE durante cada vela de 4 h, sólo en velas DESC (peso diario de ayer y peso de 4 h de la vela previa)
    P0 = .5 * w1.shift(1).reindex(G.normalize()).set_axis(G).reindex(columns=cols).fillna(0.) + .5 * w4.shift(1).reindex(G).reindex(columns=cols).fillna(0.); P0[~DESC] = 0.
    Fd = pd.DataFrame(P["F"]).reindex(index=ud, columns=cols); pit = np.zeros((len(G), len(cols)), bool); m = G.strftime("%Y-%m"); pos = {c: j for j, c in enumerate(cols)}
    for mm, g in u.groupby("mes"):
        r = np.flatnonzero(m == mm)
        for s in g.simbolo:
            if s in pos and len(r): pit[r, pos[s]] = True
    T = pd.read_csv(R / "docs/research/cripto_prop_hyro_20261215/BYBIT_LISTADO.csv").set_index("binance"); byb = np.zeros_like(pit)
    for c, j in pos.items():
        a, b = T.alta.get(c), T.baja.get(c)
        if isinstance(a, str) and a < "2026-10-01":
            ok = G >= pd.Timestamp(a) + pd.Timedelta(days=180)
            if isinstance(b, str) and b < "2026-10-01": ok &= G < pd.Timestamp(b) - pd.Timedelta(days=2)
            byb[:, j] = ok
    assert not W["C"][~DESC].notna().any().any()
    np.savez_compressed(CA / "p4h.npz", t=G.values, cols=np.array(cols), desc=DESC, pit=pit, byb=byb, F=Fd.reindex(G.normalize()).to_numpy("float32"), P0=P0.to_numpy("float32"), **{k: W[k].to_numpy("float64" if k == "C" else "float32") for k in W})
    H = pd.date_range("2021-01-01", "2026-09-30 23:00", freq="1h"); A = {k: np.full((len(H), len(cols)), np.nan, "float32") for k in "ohlcq"}; hd = H.normalize().isin(DE); n = 0
    for f in sorted((D / "cripto_1h_desc").glob("*.parquet")):
        s = f.stem.rsplit("_", 1)[0]
        if s not in pos: continue
        d = pd.read_parquet(f); d = d[~d.index.duplicated(keep="last")]; d = d[d.index.normalize().isin(DE)]; r = H.get_indexer(d.index); n += 1
        for k in A: A[k][r[r >= 0], pos[s]] = d[k].to_numpy()[r >= 0]
    np.savez_compressed(CA / "p1h.npz", t=H.values, desc=hd, **A); print(len(cols), DESC.sum() / 6, "archivos 1h", n)
if __name__ == "__main__": main(Path(sys.argv[1]))
