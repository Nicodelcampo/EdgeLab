"""Grupos de eventos en perpetuos cripto: elige en media lista y medios años, mide en la otra mitad. Uso: grupos.py SALIDA.csv [placebos]"""
# K68: ajusta — perpetuos, sin cambio de contrato.
import sys, zlib
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
R4, R1 = Path("data/crypto_binance_pit_4h"), Path("data/crypto_binance_pit_1d")
H = (6, 18, 42); K = ["ev", "lado", "h", "cub", "va"]


def matrices():
    X = {f.name[:-11]: pd.read_parquet(f) for f in sorted(R4.glob("*_4h.parquet"))}
    X = {s: d[~d.index.duplicated()] for s, d in X.items() if len(d) > 200}
    ix = pd.date_range(min(d.index[0] for d in X.values()), max(d.index[-1] for d in X.values()), freq="4h"); g = lambda c: pd.DataFrame({s: d[c].reindex(ix) for s, d in X.items()})
    M = {c: g(c) for c in ("open", "high", "low", "close", "qvol", "count", "taker_qvol")}
    F = {}
    for s in X:
        p = R1 / f"{s}_1d_funding.parquet"
        if p.exists(): z = pd.read_parquet(p)["funding"]; z.index = z.index.tz_localize(None); F[s] = z[~z.index.duplicated()]
    M["fd"] = pd.DataFrame(F).reindex(columns=M["open"].columns).reindex(ix.normalize().unique())
    u = pd.read_csv("docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); u = set(zip(u.mes, u.simbolo)); me = ix.strftime("%Y-%m")   # lista del mes, hecha con los 30 días previos. Los archivos traen también dos meses anteriores: sólo sirven de pasado
    M["lista"] = pd.DataFrame({k: [(x, k) in u for x in me] for k in M["open"]}, index=ix); return ix, M


def eventos(ix, M):
    """Signo del evento (+1, -1, 0) al cierre de cada vela, sólo con lo ya cerrado."""
    o, h, l, c = M["open"], M["high"], M["low"], M["close"]; r = c / c.shift() - 1; s = r.rolling(180, min_periods=90).std().shift(); r6 = c / c.shift(6) - 1
    sg = lambda a, b: a.fillna(False).astype(int) - b.fillna(False).astype(int); rom = lambda n, m: sg(c > h.rolling(n, min_periods=m).max().shift(), c < l.rolling(n, min_periods=m).min().shift())
    z = lambda x: (x - x.rolling(180, min_periods=90).mean().shift()) / x.rolling(180, min_periods=90).std().shift()
    q = M["qvol"]; fl = 2 * M["taker_qvol"].rolling(6).sum() / q.rolling(6).sum() - 1; zf = z(fl); rg = (h.rolling(6).max() - l.rolling(6).min()) / c; ch = (rg < .6 * rg.rolling(180, min_periods=90).mean()).shift(1).fillna(False).astype(bool)
    b = r6["BTCUSDT"].abs() > 2.5 * s["BTCUSDT"] * 6 ** .5; btc = np.sign(r6["BTCUSDT"]).where(b, 0); fd = M["fd"].shift(1); fz = fd.reindex(ix, method="ffill"); tam = z(np.log(q / M["count"]).rolling(6).mean())
    E = dict(ROMPE_20D=rom(120, 100), ROMPE_5D=rom(30, 30), GOLPE_4H=np.sign(r).where(r.abs() > 3 * s, 0), GOLPE_24H=np.sign(r6).where(r6.abs() > 2.5 * s * 6 ** .5, 0), VOLUMEN=np.sign(r).where(q > 4 * q.rolling(180, min_periods=90).mean().shift(), 0),
             FLUJO=np.sign(zf).where(zf.abs() > 2, 0), FLUJO_CONTRA_PRECIO=np.sign(zf).where((zf.abs() > 1.5) & (np.sign(zf) == -np.sign(r6)), 0), COMPRIME_Y_ROMPE=rom(6, 6).where(ch, 0),
             GOLPE_BTC=pd.DataFrame({k: btc for k in c if k != "BTCUSDT"}, index=ix).reindex(columns=c.columns), FUNDING=sg(fz > .001, fz < -.001), TAMANIO=np.sign(r6).where(tam > 2, 0))
    return {k: v.where(s.notna() & c.notna() & M["lista"], 0).fillna(0).to_numpy().astype(int) for k, v in E.items()}, s.to_numpy()


def operar(ix, M, E, s, corre=0):
    """Una fila por operación: bruto y costo en pb, tamaño inverso a la volatilidad. corre: velas que se corren los retornos (placebo)."""
    o = M["open"].to_numpy(); n, m = o.shape; col = list(M["open"].columns); ib = col.index("BTCUSDT"); costo = np.array([12. if k in ("BTCUSDT", "ETHUSDT") else 20. for k in col])
    blq = np.array([a5_bloque(f"{d:%Y%m%d}") == "DESC" for d in ix.normalize().unique()]); de = np.repeat(blq, 6)[:n] if len(blq) * 6 == n else pd.Series(blq, ix.normalize().unique()).reindex(ix.normalize()).to_numpy()
    sal = M["open"].where(M["open"].notna(), M["close"].ffill()).to_numpy()                                              # si la moneda sale de la lista, se cierra al último precio
    malos = np.r_[0, np.cumsum(~de)]; fd = M["fd"].reindex(ix.normalize()).to_numpy() / 6; fc = np.vstack([np.zeros(m), np.cumsum(np.nan_to_num(fd), 0)]); med = np.nanmedian(s, 1, keepdims=True); w = np.clip(med / s, .25, 2.); mes = (ix.year * 100 + ix.month).to_numpy(); L = []
    for h in H:
        t = np.arange(n - h - 2); ok = (malos[t + h + 2] - malos[t] == 0)[:, None]                                      # vela de señal, entrada y salida: todo DESC
        ret = sal[t + 1 + h] / o[t + 1] - 1; f = fc[t + 1 + h] - fc[t + 1]; rb, fb = ret[:, [ib]], f[:, [ib]]
        if corre: ret, f, rb, fb, ok = (np.roll(x, corre, 0) for x in (ret, f, rb, fb, ok)); ok = ok & (malos[t + 1] - malos[t] == 0)[:, None]
        va = ok & np.isfinite(ret) & np.isfinite(w[t])
        for k, e in E.items():
            for lado in (1, -1):
                a = (e[t] == lado) & va; T, C = np.nonzero(a.T)[::-1]; q = np.zeros(len(T), bool); u = {}                # una posición por moneda
                for i, (x, y) in enumerate(zip(T.tolist(), C.tolist())):
                    if x >= u.get(y, -1): q[i] = True; u[y] = x + h
                T, C = T[q], C[q]; W = w[T, C]
                for cub in (0, 1):
                    g = 1e4 * W * lado * (ret[T, C] - f[T, C] - cub * (rb[T, 0] - fb[T, 0])); cc = W * (costo[C] + 12 * cub)
                    if cub: z = C != ib; g, cc, T2, C2 = g[z], cc[z], T[z], C[z]
                    else: T2, C2 = T, C
                    L.append(pd.DataFrame(dict(ev=k, lado=lado, h=h, cub=cub, mes=mes[T2], dia=T2 // 6, c=C2, g=g.astype("f4"), cc=cc.astype("f4"))))
    X = pd.concat(L, ignore_index=True); X["ev"] = X.ev.astype("category"); mc = np.array([zlib.crc32(k.encode()) % 2 for k in col]); X["mc"] = mc[X.c.to_numpy()]; X["ma"] = X.mes // 100 % 2; return X


def ts(x): return x.mean() / x.std() * len(x) ** .5 if len(x) > 3 and x.std() > 0 else 0.


def celdas(X):
    """Por celda y mes: suma de g y cc y cuántas; las dos direcciones."""
    q = X.groupby(["ev", "lado", "h", "cub", "mc", "ma", "mes"], observed=True).agg(g=("g", "sum"), cc=("cc", "sum"), n=("g", "size")).reset_index(); return pd.concat([q.assign(va=1), q.assign(va=-1, g=-q.g)], ignore_index=True)


def resumen(q):
    A = q.groupby(K, observed=True).agg(g=("g", "sum"), cc=("cc", "sum"), n=("n", "sum"), meses=("mes", "nunique")); p = q.merge((A.g / A.n).rename("m").reset_index(), on=K); p["e2"] = (p.g - p.n * p.m)
    e = p.groupby([*K, "mes"], observed=True).e2.sum().pow(2).groupby(level=K, observed=True).sum() ** .5; A["bruto"], A["costo"] = A.g / A.n, A.cc / A.n; A["neto"] = A.bruto - A.costo; A["t"] = A.g / e.reindex(A.index); return A


def cruzada(Q):
    """Rota las cuatro mitades. Devuelve el neto por mes de la canasta (media por operación y celda, promedio entre celdas) y lo elegido."""
    N, S = [], []
    for a in (0, 1):
        for b in (0, 1):
            A = resumen(Q[(Q.mc == a) & (Q.ma == b)]); e = A[(A.n >= 60) & (A.meses >= 8) & (A.bruto > 1.5 * A.costo) & (A.t > 1.5)].reset_index().sort_values("t", ascending=False).drop_duplicates(["ev", "lado"]); S.append(e.assign(elige=f"{a}{b}"))
            if len(e): z = Q[(Q.mc != a) & (Q.ma != b)].merge(e[K], on=K); N.append(z.assign(elige=f"{a}{b}"))
    if not N: return pd.Series(dtype=float), pd.concat(S), None
    Z = pd.concat(N); p = Z.groupby(["mes", "elige"])[["g", "cc", "n"]].sum(); neto = ((p.g - p.cc) / p.n); return neto.groupby("mes").mean(), pd.concat(S), Z


def plac(k):
    ix, M, E, s = G; c, _, _ = cruzada(celdas(operar(ix, M, E, s, k))); return (c.mean(), ts(c)) if len(c) else (0., 0.)


if __name__ == "__main__":
    ix, M = matrices(); E, s = eventos(ix, M); X = operar(ix, M, E, s); Q = celdas(X); A = resumen(Q); A.drop(columns=["g", "cc"]).round(3).to_csv(sys.argv[1]); X.to_pickle(Path(sys.argv[2]))
    print("monedas", M["open"].shape[1], "celdas", len(A) // 2, "ops", len(X), "| bruto medio", X.g.mean().round(2), "costo", X.cc.mean().round(1)); print(A[A.bruto > 0].drop(columns=["g", "cc"]).sort_values("t", ascending=False).head(16).round(2).to_string())
    c, S, Z = cruzada(Q); print("\nELEGIDAS Y SU RESULTADO AFUERA"); z = Z.groupby(["elige", *K], observed=True)[["g", "cc", "n"]].sum(); z["bruto"], z["neto"] = z.g / z.n, (z.g - z.cc) / z.n; print(S.set_index(["elige", *K])[["n", "bruto", "t"]].join(z[["n", "bruto", "neto"]], rsuffix="_af").round(1).to_string())
    print("\nCANASTA AFUERA: meses", len(c), "neto pb por operación", round(c.mean(), 1), "t", round(ts(c), 2), "| por año", c.groupby(c.index // 100).mean().round(0).to_dict())
    G = ix, M, E, s; B = int(sys.argv[3]); g = np.random.default_rng(3); n = len(ix)
    with Pool(3) as p: P = np.array(p.map(plac, g.integers(180, n - 300, B).tolist(), chunksize=2))
    print("placebo corrido en el tiempo: neto medio", P[:, 0].mean().round(1), "t medio", P[:, 1].mean().round(2), "| p", (P[:, 0] >= c.mean()).sum() + 1, "de", B + 1, "| p por t", (P[:, 1] >= ts(c)).sum() + 1)
