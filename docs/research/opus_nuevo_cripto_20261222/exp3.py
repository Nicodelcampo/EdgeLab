"""La misma ruptura en altcoins (4H PIT top 25, 2020-10+), réplica por moneda; condiciones para BTC/ETH; y mercado amplio: cascada, dispersión y residuo."""
from ruptura import *
R = []; Z = np.load(CA / "p4h.npz"); T4 = pd.DatetimeIndex(Z["t"]); cols = Z["cols"]; O4, H4, L4, C4, Q4, TK4, PIT, F4 = (Z[k] for k in ("O", "H", "L", "C", "Q", "T", "pit", "F"))
GF = pd.date_range("2020-10-01", "2026-09-30 20:00", freq="4h"); r_ = GF.get_indexer(T4); 
def full(x, v=np.nan): y = np.full((len(GF), x.shape[1]), v, dtype=float if v != False or isinstance(v, float) else bool); y[r_] = x; return y
O4, H4, L4, C4, Q4, TK4, F4 = (full(x) for x in (O4, H4, L4, C4, Q4, TK4, F4)); pp = np.zeros((len(GF), len(cols)), bool); pp[r_] = PIT; PIT = pp
VIVO = np.isfinite(O4).any(1); D4 = pd.DatetimeIndex(sorted(set(GF[VIVO].normalize()))); hh = GF.hour.to_numpy(); CALT = 20e-4; hue = np.cumsum(~VIVO); ib = list(cols).index("BTCUSDT"); ie = list(cols).index("ETHUSDT")
def op4(i, j, c, lado, costo=CALT):
    """Entrada al open de la vela i, salida al open de la vela j (4H). Funding diario/3 por cada corte cruzado."""
    i, j, c = map(np.asarray, (i, j, c)); lado = np.broadcast_to(lado, i.shape).astype(float); ok = j < len(GF); i, j, c, lado = i[ok], j[ok], c[ok], lado[ok]; g = lado * (O4[j, c] / O4[i, c] - 1); ok = np.isfinite(g) & (hue[i] == hue[j])
    f = np.nan_to_num(F4[i, c]) / 3 * (j // 2 - i // 2) * lado; k = np.where((c == ib) | (c == ie), COSTO, costo)
    return pd.DataFrame(dict(t=GF[i[ok]], sal=GF[j[ok]], s=cols[c[ok]], lado=lado[ok], bruto=g[ok], neto=(g - f - k)[ok], i=i[ok], c=c[ok]))
def med4(o, cupo=5, extra=None):
    """Cartera: cada operación pesa 1/max(cupo, operaciones simultáneas por entrada)."""
    if len(o) < 20: return dict(n=len(o))
    o = o.copy(); w = 1 / np.maximum(o.groupby("t").t.transform("size"), cupo); b, n = o.bruto.mean(), o.neto.mean(); o["neto"] = o.neto * w; d = medir(o, 1, D4, extra); d["bruto_pb"], d["neto_pb"] = round(b * 1e4, 1), round(n * 1e4, 1); return d
def add(f, v, o, cupo=5, **e): R.append(dict(fam=f, v=v, **med4(o, cupo, e)))
def rup4(h0, k, lado, nbar=3, uni=PIT, look=14, hold=0, senal=None):
    a = np.flatnonzero(hh == h0); a = a[a + nbar + hold < len(GF)]; L = []; hecho = np.zeros((len(a), len(cols)), bool)
    for q in range(nbar - 1):
        M = C4[a + q] / O4[a] - 1; V = pd.DataFrame(np.abs(M)).rolling(look, min_periods=look).mean().shift(1).to_numpy(); z = (lado * M > k * V) & uni[a] & ~hecho
        if senal is not None: z = z[:, [senal]] & uni[a] & ~hecho
        hecho |= z; x, c = np.nonzero(z); L.append(op4(a[x] + q + 1, a[x] + nbar + hold, c, lado))
    return pd.concat(L)
if __name__ == "__main__":
    ALT = PIT.copy(); ALT[:, [ib, ie]] = False
    for h0 in (0, 4, 8, 12, 16, 20):
        for l in (1, -1): add("alts4h", f"ancla {h0:02d}utc 12h k2 lado{l}", rup4(h0, 2, l, uni=ALT))
    for k in (1.5, 3): add("alts4h", f"ancla 12utc k{k} largo", rup4(12, k, 1, uni=ALT))
    for ho in (2, 5): add("alts4h", f"ancla 12utc k2 largo +{ho*4}h mas", rup4(12, 2, 1, uni=ALT, hold=ho))
    for k in (1.5, 2, 3): add("btc_lleva", f"ruptura de BTC k{k}: compra alts", rup4(12, k, 1, uni=ALT, senal=ib), 10)
    # condiciones sobre BTC/ETH (15 min)
    P = {s: X[s] for s in ("BTCUSDT", "ETHUSDT")}; av = {}
    for s in P: base = MN == 555; c = pd.Series(np.where(base, X[s]["C"], np.nan)).dropna(); av[s] = {n: (c > c.rolling(n).mean()).reindex(range(len(G)), fill_value=False).to_numpy() for n in (10, 20)}
    def conf(s, tipo):
        o_ = "ETHUSDT" if s == "BTCUSDT" else "BTCUSDT"
        def f(ii, a, M, V):
            if tipo.startswith("tend"): n = int(tipo[4:6]); m = np.repeat(av[s][n][a - 1][:, None], M.shape[1], 1); return m if tipo.endswith("si") else ~m
            if tipo.startswith("otro"): m = X[o_]["C"][ii] / X[o_]["O"][a][:, None] - 1; v = pd.DataFrame(np.abs(m)).rolling(14, min_periods=14).mean().shift(1).to_numpy(); z = m > v; return z if tipo.endswith("si") else ~z
            tq = np.cumsum(X[s]["T"][ii], 1) / np.cumsum(X[s]["Q"][ii], 1); u = pd.DataFrame(tq).rolling(14, min_periods=14).mean().shift(1).to_numpy(); z = tq > u; return z if tipo.endswith("si") else ~z
        return f
    for tipo in ("tend10_si", "tend10_no", "tend20_si", "tend20_no", "otro_si", "otro_no", "flujo_si", "flujo_no"):
        R.append(dict(fam="cond", v=f"ruptura NY k2 largo, {tipo}", **medir(pd.concat([ruptura(X[s], s, 2., filtro=conf(s, tipo)) for s in P]))))
    # mercado amplio: caída/suba conjunta del top 20 en 4H o 8H
    ret = C4 / O4 - 1
    for w in (1, 2):
        rw = C4 / np.vstack([np.full((w - 1, len(cols)), np.nan), O4[:len(O4) - w + 1]]) - 1; rw[~PIT] = np.nan
        import warnings; warnings.simplefilter("ignore"); md = np.nanmedian(rw, 1); sg = pd.Series(md).rolling(180, min_periods=120).std().shift(w).to_numpy()
        for k in (2.5, 3.5):
            for l, nm in ((1, "caida: compra"), (-1, "suba: compra")):
                e = np.flatnonzero(-l * md > k * sg); e = e[np.diff(e, prepend=-99) > 1]
                for ho in (1, 2, 6):
                    x, c = np.nonzero(PIT[e]); add("mercado", f"{nm} top25 tras {w*4}h k{k}, {ho*4}h", op4(e[x] + 1, e[x] + 1 + ho, c, 1), 10)
    # residuo extremo contra la mediana del mercado (24h): sigue, con la moneda sola y con cobertura en BTC
    r24 = C4 / np.vstack([np.full((5, len(cols)), np.nan), O4[:-5]]) - 1; r24[~PIT] = np.nan; md = np.nanmedian(r24, 1); res = r24 - md[:, None]; sr = pd.DataFrame(res).rolling(84, min_periods=60).std().shift(6).to_numpy(); disp = np.nanstd(r24, 1); dq = pd.Series(disp).rolling(84, min_periods=60).median().shift(1).to_numpy()
    for l, nm in ((1, "suba"), (-1, "caida")):
        z = (l * res > 3 * sr); z &= ~np.vstack([np.zeros((6, len(cols)), bool), z[:-6]]) & ~np.vstack([np.zeros((1, len(cols)), bool), z[:-1]]); x, c = np.nonzero(z); x, c = x[x + 8 < len(GF)], c[x + 8 < len(GF)]
        for ho in (2, 6):
            for l2, m2 in ((l, "sigue"), (-l, "revierte")):
                a = op4(x + 1, x + 1 + ho, c, l2); b = op4(a.i + 1 - 1, a.i + ho, np.full(len(a), ib), -l2); a["bruto"] = a.bruto.to_numpy() + b.bruto.to_numpy() if len(b) == len(a) else np.nan; a["neto"] = a.neto.to_numpy() + b.neto.to_numpy() if len(b) == len(a) else np.nan
                add("residuo", f"{nm} 24h >3s {m2} {ho*4}h, cubierto con BTC", a)
    d = guarda("EXP3.json", R); pd.set_option("display.width", 250, "display.max_rows", 400); print(len(d)); print(d.to_string())
