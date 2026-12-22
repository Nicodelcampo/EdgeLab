"""Réplica en Binance spot 2018-2020 (días DESC, datos que no eligieron la regla), cascada de mercado sin solape, BTC que lleva a las alts y placebos."""
import exp3 as E, warnings
from ruptura import *
from panel import dd, D, EXC
warnings.simplefilter("ignore"); R = []
def spot():
    g = pd.date_range("2018-01-01", "2020-12-31 20:00", freq="4h"); ddx = pd.date_range("2018-01-01", "2020-12-31"); from edgelab.holdout import a5_bloque
    ddx = ddx[[a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in ddx]]; P = {k: {} for k in "OHLCQ"}
    for f in sorted((D / "crypto_binance_spot_4h_pre2021").glob("*.parquet")):
        s = f.name.split("_")[0]
        if s[:-4] in EXC or s[:-4] in ("USDS", "SUSD", "BUSD", "EUR", "GBP", "AUD") or s.endswith(("UPUSDT", "DOWNUSDT")): continue
        x = pd.read_parquet(f)
        if "dt" in x: x = x.set_index("dt")
        if not isinstance(x.index, pd.DatetimeIndex): continue
        x.index = x.index.tz_localize(None) if x.index.tz is not None else x.index; x = x[x.index.normalize().isin(ddx)]
        for k, c in zip("OHLCQ", ("open", "high", "low", "close", "qvol")): P[k][s] = x[c].astype("float64")
    cols = sorted(P["C"]); W = [pd.DataFrame(P[k]).reindex(index=g, columns=cols) for k in "OHLCQ"]; q = W[4].rolling(180, min_periods=90).mean().shift(1); pit = ((q.rank(axis=1, ascending=False) <= 25) & q.notna()).to_numpy(); return g, np.array(cols), [w.to_numpy() for w in W], pit
def usar_spot():
    g, c, (O, H, L, C, Q), pit = spot(); m = g < "2020-10-01"; E.GF = g; E.cols = c; E.O4, E.H4, E.L4, E.C4, E.Q4 = O, H, L, C, Q; E.PIT = pit; E.VIVO = np.isfinite(O).any(1) & m; E.O4 = np.where(m[:, None], O, np.nan); E.C4 = np.where(m[:, None], C, np.nan)
    E.F4 = np.zeros_like(O); E.D4 = pd.DatetimeIndex(sorted(set(g[E.VIVO].normalize()))); E.hh = g.hour.to_numpy(); E.hue = np.cumsum(~E.VIVO); E.ib = list(c).index("BTCUSDT"); E.ie = list(c).index("ETHUSDT")
def cascada(w, k, ho, lado=1, uni=None, unica=True, sube=False):
    """Mediana del top 25 en w velas de 4H cae más de k desvíos (30 días, corridos w). Compra el top 25 al open siguiente; una posición a la vez."""
    uni = E.PIT if uni is None else uni; rw = E.C4 / np.vstack([np.full((w - 1, len(E.cols)), np.nan), E.O4[:len(E.O4) - w + 1]]) - 1; rw = np.where(E.PIT, rw, np.nan); md = np.nanmedian(rw, 1); sg = pd.Series(md).rolling(180, min_periods=120).std().shift(w).to_numpy()
    e = np.flatnonzero((md > k * sg) if sube else (-md > k * sg)); q = []; lib = -1
    for i in e:
        if i >= lib or not unica: q.append(i); lib = i + ho
    e = np.array(q, int); e = e[e + 1 + ho < len(E.GF)]; x, c = np.nonzero(uni[e]); return E.op4(e[x] + 1, e[x] + 1 + ho, c, lado), e
def lleva(k, uni, hold=0):
    a = np.flatnonzero(E.hh == 12); a = a[a + 3 + hold < len(E.GF)]; L = []; hecho = np.zeros(len(a), bool)
    for q in range(2):
        m = E.C4[a + q, E.ib] / E.O4[a, E.ib] - 1; v = pd.Series(np.abs(m)).rolling(14, min_periods=14).mean().shift(1).to_numpy(); z = (m > k * v) & ~hecho; hecho |= z; x, c = np.nonzero(z[:, None] & uni[a]); L.append(E.op4(a[x] + q + 1, a[x] + 3 + hold, c, 1))
    return pd.concat(L)
def lote(tag):
    ALT = E.PIT.copy(); ALT[:, [E.ib, E.ie]] = False; M = E.PIT & ~ALT; add = lambda f, v, o, cupo=5: R.append(dict(muestra=tag, fam=f, v=v, **E.med4(o, cupo)))
    for h0 in (0, 4, 8, 12, 16, 20): add("anclas alts", f"{h0:02d}utc k2 largo", E.rup4(h0, 2, 1, uni=ALT))
    add("anclas alts", "12utc k2 corto", E.rup4(12, 2, -1, uni=ALT))
    for k in (1.5, 3): add("rup alts", f"12utc k{k}", E.rup4(12, k, 1, uni=ALT))
    for ho in (1, 2, 3): add("rup alts", f"12utc k2 +{4*ho}h", E.rup4(12, 2, 1, uni=ALT, hold=ho))
    for k in (1.5, 2, 3): add("rup BTC/ETH", f"12utc k{k}", E.rup4(12, k, 1, uni=M), 2)
    for k in (1.5, 2, 3): add("BTC lleva alts", f"k{k}", lleva(k, ALT), 10)
    for w in (1, 2, 3):
        for k in (2, 2.5, 3):
            for ho in (3, 6, 12): add("cascada", f"{w*4}h k{k} sale {ho*4}h", cascada(w, k, ho)[0], 10)
    for w in (1, 2): add("cascada BTC/ETH", f"{w*4}h k2.5 sale 24h", cascada(w, 2.5, 6, uni=M)[0], 2)
if __name__ == "__main__":
    lote("perp 2020-10+"); usar_spot(); lote("spot 2018-20")
    d = guarda("EXP4.json", R); pd.set_option("display.width", 250, "display.max_rows", 400); a, b = [d[d.muestra == m].drop(columns="muestra").reset_index(drop=True) for m in ("perp 2020-10+", "spot 2018-20")]
    print(len(d)); print(a.drop(columns=["sh24"]).join(b[["n", "ops_mes", "bruto_pb", "neto_pb", "sh", "t", "p", "sin3"]], rsuffix="_S").to_string())
