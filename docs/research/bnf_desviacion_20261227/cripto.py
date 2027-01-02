"""K68: no aplica — perpetuos sin vencimiento. BNF diario en pares USDT, sólo los meses en que el par estaba en la lista (con los que después salieron). Costo 12 pb ida y vuelta más 8 pb de deslizamiento. Uso: cripto.py"""
import glob
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
AQUI = __file__.rsplit("/", 1)[0]; U = pd.read_csv("docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); C, OP, F = {}, {}, []
for a in sorted(glob.glob("data/crypto_binance_pit_4h/*USDT_4h.parquet")):
    d = pd.read_parquet(a); d = d[d.index < "2026-10-01"]; g = d.resample("1D"); n = a.rsplit("/", 1)[1][:-11]; C[n], OP[n] = g.close.last(), g.open.first()
C, OP = pd.DataFrame(C), pd.DataFrame(OP); m = C.index.strftime("%Y-%m"); L = U.assign(v=True).pivot_table(index="mes", columns="simbolo", values="v", aggfunc="any"); C.columns = OP.columns = [c if c.endswith("USDT") else c + "T" if c.endswith("USD") else c + "USDT" for c in C.columns]; uni = L.reindex(index=m, columns=C.columns).fillna(False).to_numpy(bool)
dev = (C / C.rolling(25).mean() - 1).to_numpy(); vol = C.pct_change(fill_method=None).rolling(60, min_periods=25).std().shift(5).to_numpy(); z = dev / (vol * 2.8); desc = np.array([a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in C.index]); print("dias", len(C), "DESC", desc.sum(), "pares por dia", uni.sum(1).mean().round(0))
hun = pd.Series(((dev < -.2) & uni).sum(1) / np.maximum(uni.sum(1), 1)).to_numpy(); mes = C.index.year * 100 + C.index.month
def mide(b, h, lado=1):
    p = np.vstack([np.zeros((1, b.shape[1]), bool), b[:-1]]); r = (C.shift(-h) / OP.shift(-1) - 1).to_numpy().copy(); q = np.zeros(len(C), bool); q[:-h] = np.logical_and.reduce([desc[k:len(C) - h + k] for k in range(h + 1)]); r[~q] = np.nan; mr = np.nanmean(np.where(uni, r, np.nan), 1); m = b & ~p & uni & np.isfinite(r); n = m.sum(1); d = n > 0
    if d.sum() < 15: return dict(ops=int(n.sum()), dias=int(d.sum()))
    x = lado * np.nansum(np.where(m, r, 0), 1)[d] / n[d] - .002; e = x + .002 - lado * mr[d]; w = pd.DataFrame(dict(x=x, e=e, m=mes[d])).groupby("m").agg(x=("x", "sum"), e=("e", "sum"), n=("x", "size")); t = lambda c, me: me * w.n.sum() / np.sqrt(((w[c] - me * w.n) ** 2).sum()); y = C.index.year.to_numpy()[d]
    return dict(ops=int(n.sum()), dias=int(d.sum()), op_neto=1e4 * (lado * r[m] - .002).mean(), op_mediana=1e4 * np.median(lado * r[m] - .002), dia_neto=1e4 * x.mean(), t=t("x", x.mean()), contra_mercado=1e4 * e.mean(), t_mercado=t("e", e.mean()), par=1e4 * x[y % 2 == 0].mean(), impar=1e4 * x[y % 2 == 1].mean(), sin5=1e4 * np.sort(x)[:-5].mean())
for h in (1, 2, 5, 10):
    for u in (-.15, -.25, -.35): F.append(dict(regla=f"{u:.0%}", plazo=h, **mide(dev <= u, h)))
    for u in (-2, -3): F.append(dict(regla=f"z {u}", plazo=h, **mide(z <= u, h)))
    for k, q in (("propia (<10 % hundidas)", hun < .1), ("compartida (>40 % hundidas)", hun > .4)): F.append(dict(regla="-25% " + k, plazo=h, **mide((dev <= -.25) & q[:, None], h)))
    F.append(dict(regla="vender +35%", plazo=h, **mide(dev >= .35, h, -1)))
D = pd.DataFrame(F); D.round(2).to_csv(AQUI + "/CRIPTO.csv", index=False); print(D.round(1).to_string())
