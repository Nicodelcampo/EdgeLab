"""Estado de toda la lista (participación, OI, premio, funding, agresión) para la DIRECCIÓN de BTC y ETH a 4, 8 y 24 h. Sólo ELEGIR; costo 12 pb."""
from antes_del_cobro import premio
from base import *  # noqa: F401,F403
from combina import ajusta
from con_stop import dias_de
from familia_oi import carga_oi
from sostiene import sh

out = []
for b in bloques({"ELEGIR"}):
    P = pd.DataFrame(premio(b)).shift(1).ffill(limit=8).values
    oi = carga_oi(b)
    e = int(np.searchsorted(b.sim, "ETHUSDT"))
    i = np.flatnonzero((b.hora % 4 == 2) & (b.g == "ELEGIR"))
    i = i[i > 97]
    u = np.where(b.rk[i] <= 100, 1.0, np.nan)
    med = lambda m: np.nanmedian(m[i] * u, 1)
    z = lambda k: atras(b, k) / (b.sb * np.sqrt(k / 96))
    r = {k: atras(b, k) for k in (4, 16, 95)}
    q = {k: suma(b.Q, k) for k in (4, 16, 96)}
    im = {k: 2 * suma(b.T, k) / q[k] - 1 for k in q}
    doi = lambda k: np.vstack([np.full((k, oi.shape[1]), np.nan), np.log(oi[k:] / oi[:-k])])
    fr = pd.DataFrame(np.where(b.F != 0, b.F, np.nan)).shift(1).ffill().values
    d = dict(t=b.t[i], amplitud4=np.nanmean(np.where(np.isfinite(r[16][i] * u), r[16][i] > 0, np.nan), 1), amplitud24=np.nanmean(np.where(np.isfinite(r[95][i] * u), r[95][i] > 0, np.nan), 1),
             btc1=z(4)[i, b.btc], btc4=z(16)[i, b.btc], btc24=z(95)[i, b.btc], alt4=med(r[16]) - r[16][i, b.btc], alt24=med(r[95]) - r[95][i, b.btc],
             dispersion=np.nanstd(r[16][i] * u, 1), agr1=med(im[4]), agr4=med(im[16]), agr24=med(im[96]), agrbtc4=im[16][i, b.btc], vol4=med(q[16] / b.vb), volbtc=(q[16] / b.vb)[i, b.btc],
             premio1=med(P), premiobtc=P[i, b.btc], fund=med(fr), fundbtc=fr[i, b.btc], doi4=med(doi(16)), doi24=med(doi(96)), doibtc4=doi(16)[i, b.btc], doibtc24=doi(96)[i, b.btc])
    for h in (16, 32, 95):
        a, f = adelante(b, h)
        ok = (i + h < b.N)
        ok &= b.g[np.minimum(i + h, b.N - 1)] == "ELEGIR"
        d[f"B{h}"], d[f"E{h}"] = np.where(ok, (a - f)[i, b.btc], np.nan), np.where(ok, (a - f)[i, e], np.nan)
    out.append(pd.DataFrame(d))
q = pd.concat(out, ignore_index=True)
F = [c for c in q.columns if c != "t" and c[0] not in "BE"]
di, R = dias_de({"ELEGIR"}), []
dia, mes = (q.t // 86400).values, pd.to_datetime(q.t, unit="s").dt.strftime("%Y%m").values
for h in (16, 32, 95):
    y = (q[f"B{h}"] + q[f"E{h}"]).values / 2
    for c in F:                                             # quintil alto y bajo de cada estado (cortes de todo ELEGIR: sólo descripción)
        v = q[c].rank(pct=True).values
        for nom, k in (("alto", v > .8), ("bajo", v <= .2)):
            k = k & np.isfinite(y)
            if k.sum() > 100:
                m, t = t_dia(1e4 * y[k], dia[k])
                R.append(dict(h=(h + 1) // 4, rasgo=c, lado=nom, n=int(k.sum()), pb=m, t=t))
    X = q[F].rank(pct=True).fillna(.5).values - .5
    X = np.column_stack([X, np.ones(len(X)) * .1])
    s = pd.Series(np.nanstd(y), index=q.index)
    v = np.isfinite(y)
    for lam in (.1, 1, 10):
        p = np.full(len(q), np.nan)
        for m in np.unique(mes):
            k = v & (mes != m)
            p[mes == m] = X[mes == m] @ ajusta(X[k], y[k], lam)
        for u in (0, 12e-4, 24e-4):
            k = v & (np.abs(p) > u)
            n = np.sign(p[k]) * y[k] - .0012
            if k.sum() > 60:
                m, t = t_dia(1e4 * n, dia[k])
                R.append(dict(h=(h + 1) // 4, rasgo=f"todos lam{lam} >{u * 1e4:.0f}pb", lado="neto", n=int(k.sum()), pb=m, t=t, corr=np.corrcoef(p[v], y[v])[0, 1]))
R = pd.DataFrame(R)
R.to_csv(AQUI / "MERCADO_ELEGIR.csv", index=False, float_format="%.3f")
pd.set_option("display.width", 200)
print(len(R), "celdas; |t|>2:", int((R.t.abs() > 2)[R.lado != "neto"].sum()))
print(R[R.lado != "neto"].assign(a=R.t.abs()).sort_values("a", ascending=False).head(14).round(2).to_string(index=False))
print(R[R.lado == "neto"].round(2).to_string(index=False))
