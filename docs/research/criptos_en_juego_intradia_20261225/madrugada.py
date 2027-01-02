"""Reversión de madrugada: a las hh UTC, contra la moneda que se apartó de la lista ≥ u desvíos en las últimas lb horas; se cierra h horas después.
El neto entre compras y ventas se cubre con BTC. Sin nada que mire adelante: lista, volumen y desvío son de días anteriores."""
from base import *  # noqa: F401,F403


def operaciones(solo, hh=2, lb=16, u=1.5, h=32, tope=100, demora=0, umax=99.0, rvmax=1e9, bl=None):
    out = []
    for b in (bl if bl is not None else bloques(set(solo))):
        i = np.flatnonzero((b.hora == hh) & np.isin(b.g, solo))
        i = i[(i + h + demora < b.N) & (i > lb)]
        i = i[b.g[i + h + demora] == b.g[i]] if len(i) else i
        if not len(i):
            continue
        r = b.Cf[i - 1] / b.Cf[i - 1 - lb] - 1
        uni = (b.rk[i] <= tope) & np.isfinite(r)
        with np.errstate(all="ignore"):
            e = r - np.nanmedian(np.where(uni, r, np.nan), 1)[:, None]
            z = e / (b.sb[i] * np.sqrt(lb / 96))
        rv = np.stack([np.nansum(b.Q[k - lb:k], 0) for k in i]) / (b.vb[i] * lb / 96)
        a = b.Of[i + demora + h] / b.O[i + demora] - 1
        f = b.FC[i + demora + h] - b.FC[i + demora]
        s = np.where(uni & np.isfinite(a) & (np.abs(z) >= u) & (np.abs(z) < umax) & (rv < rvmax), -np.sign(z), 0)
        x, y = np.nonzero(s)
        ap = np.nanmean(np.where(uni, a, np.nan), 1)
        out.append(pd.DataFrame(dict(t=b.t[i][x], s=b.sim[y], l=s[x, y], r=(s * a)[x, y], f=-(s * f)[x, y], m=(s * ap[:, None])[x, y],
                                     btc=a[x, b.btc], fb=f[x, b.btc], z=z[x, y], rk=b.rk[i][x, y], rv=rv[x, y])))
    return pd.concat(out, ignore_index=True)


def serie(q, alt=0.0020, btc=0.0012, w=0.1, bruto_max=2.0, cubre=True):
    """Serie diaria sobre capital: cada moneda w del capital, tope de bruto total; cobertura con BTC del neto. Devuelve bruto y neto."""
    d = q.t // 86400
    g = q.groupby(d)
    n = g.size()
    k = np.minimum(w, bruto_max / n)
    net = g.l.sum() * k
    c = np.where(q.s.isin(["BTCUSDT", "ETHUSDT"]), btc, alt)
    b = (q.r + q.f).groupby(d).sum() * k
    co = pd.Series(c).groupby(d.values).sum() * k
    if cubre:
        b = b - net * (g.btc.first() - g.fb.first())
        co = co + net.abs() * btc
    return pd.DataFrame(dict(bruto=b, neto=b - co, n=n, bruto_nocional=n * k))


def sharpe(x, dias):
    """Sharpe anual contando los días sin operaciones como cero."""
    x = x.reindex(dias).fillna(0)
    return x.mean() / x.std() * np.sqrt(365)


def dias_de(solo):
    q = diario()
    g = grupos()
    d = np.unique(q.d)
    return np.array([v for v in d if g.get(pd.Timestamp(int(v), unit="D").strftime("%Y%m")) in solo])


def ficha(q, dias, **kw):
    s = serie(q, **kw)
    x = 1e4 * (q.r + q.f - q.m)
    e, t = t_dia(x.values, (q.t // 86400).values)
    m = s.neto.groupby(pd.to_datetime(s.index, unit="D").strftime("%Y%m")).sum()
    return dict(n=len(q), dias=len(s), bruto_op=1e4 * (q.r + q.f).mean(), exc=e, t_exc=t, Sh0=sharpe(s.bruto, dias),
                **{f"Sh{int(c * 1e4)}": sharpe(serie(q, alt=c, btc=min(c, .0012), **{k: v for k, v in kw.items() if k != 'alt'}).neto, dias) for c in (.0010, .0015, .0020, .0030)},
                t20=s.neto.mean() / s.neto.std() * len(s) ** .5, anual=s.neto.sum() / len(dias) * 365, mpos=(m > 0).mean(),
                sin10=s.neto.sum() - s.neto.nlargest(10).sum(), suma=s.neto.sum())
