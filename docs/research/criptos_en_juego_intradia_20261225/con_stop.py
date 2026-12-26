"""Freno (stop) sobre la reversión de madrugada. El freno se mira con máximo y mínimo de cada vela de 15 min; si abre pasado, sale a la apertura."""
from madrugada import *  # noqa: F401,F403


def frenar(q, bl, k=None, pct=None, h=32, desliz=0.0010, obj=None):
    """k: freno en desvíos diarios de la moneda; pct: freno fijo. obj: objetivo en las mismas unidades (lleno sólo si el precio lo atraviesa 5 pb)."""
    out = []
    for b in bl:
        w = q[(q.t >= b.t[0]) & (q.t <= b.t[-1])].copy()
        if not len(w):
            continue
        i = ((w.t.values - b.t[0]) // 900).astype(int)
        j = np.searchsorted(b.sim, w.s.values)
        l = w.l.values
        p0 = b.O[i, j]
        d = np.full(len(w), pct) if pct else k * b.sb[i, j]
        do = obj * b.sb[i, j] if obj else np.full(len(w), np.inf)
        sal = np.full(len(w), np.nan)
        x = i + h
        frena = np.zeros(len(w), bool)
        for a in range(h):
            v = i + a
            viva = np.isnan(sal)
            O, H, L = b.O[v, j], b.H[v, j], b.L[v, j]
            niv = p0 * (1 - l * d)
            toca = viva & np.where(l > 0, L <= niv, H >= niv)
            px = np.where(l > 0, np.minimum(niv, O), np.maximum(niv, O)) * (1 - l * desliz)
            sal[toca], x[toca], frena[toca] = px[toca], v[toca], True
            no = p0 * (1 + l * do)
            gana = viva & ~toca & np.where(l > 0, H > no * 1.0005, L < no * 0.9995)
            sal[gana], x[gana] = no[gana], v[gana]
        q0 = np.isnan(sal)
        sal[q0] = b.Of[i + h, j][q0]
        w["r"] = l * (sal / p0 - 1)
        w["f"] = -l * (b.FC[x, j] - b.FC[i, j])
        w["btc"], w["fb"] = b.Of[x, b.btc] / b.O[i, b.btc] - 1, b.FC[x, b.btc] - b.FC[i, b.btc]
        w["freno"] = frena
        out.append(w)
    return pd.concat(out, ignore_index=True)


def serie2(q, alt=0.0020, btc=0.0012, w=0.1, bruto_max=2.0):
    """Como `serie`, pero cada moneda lleva su propia cobertura en BTC hasta que sale; el costo de BTC sólo se cobra sobre el neto de la entrada."""
    d = q.t // 86400
    g = q.groupby(d)
    n = g.size()
    k = np.minimum(w, bruto_max / n)
    c = np.where(q.s.isin(["BTCUSDT", "ETHUSDT"]), btc, alt)
    b = (q.r + q.f - q.l * (q.btc - q.fb)).groupby(d).sum() * k
    co = pd.Series(c).groupby(d.values).sum() * k + (g.l.sum() * k).abs() * btc
    if "freno" in q:                                        # recortar la cobertura al frenar también cuesta
        co = co + q.freno.groupby(d).sum() * k * btc / 2
    return pd.DataFrame(dict(bruto=b, neto=b - co, n=n))


def ficha2(q, dias):
    s = serie2(q)
    x = 1e4 * (q.r + q.f - q.l * (q.btc - q.fb))
    e, t = t_dia(x.values, (q.t // 86400).values)
    m = s.neto.groupby(pd.to_datetime(s.index, unit="D").strftime("%Y%m")).sum()
    r = dict(n=len(q), dias=len(s), op_btc=e, t=t, med=x.median(), gana=(x > 0).mean(), peor=x.min(), Sh0=sharpe(s.bruto, dias))
    r.update({f"Sh{int(c * 1e4)}": sharpe(serie2(q, alt=c, btc=min(c, .0012)).neto, dias) for c in (.0010, .0015, .0020, .0030)})
    return dict(r, frena=q.freno.mean() if "freno" in q else 0, anual=s.neto.sum() / len(dias) * 365, mpos=(m > 0).mean(), peordia=s.neto.min(),
                sin10=s.neto.sum() - s.neto.nlargest(10).sum(), suma=s.neto.sum())


def serie3(q, sb, meta=0.05, alt=0.0020, btc=0.0012, w=0.1, bruto_max=2.0):
    """Tamaño por volatilidad: w del capital a una moneda de recorrido diario `meta`, menos a las más movidas (nunca más de 1,5 w)."""
    d = (q.t // 86400).values
    p = np.minimum(w * meta / sb, 1.5 * w)
    p = p * np.minimum(1, bruto_max / pd.Series(p).groupby(d).transform("sum").values)
    c = np.where(q.s.isin(["BTCUSDT", "ETHUSDT"]), btc, alt)
    g = lambda v: pd.Series(np.asarray(v)).groupby(d).sum()
    b = g((q.r + q.f - q.l * (q.btc - q.fb)) * p)
    co = g(c * p) + g(q.l * p).abs() * btc + (g(q.freno * p) * btc / 2 if "freno" in q else 0)
    return pd.DataFrame(dict(bruto=b, neto=b - co, n=g(np.ones(len(q))), noc=g(p))), p


def ficha3(q, sb, dias):
    s, p = serie3(q, sb)
    x = 1e4 * (q.r + q.f - q.l * (q.btc - q.fb)).values
    d = (q.t // 86400).values
    e = pd.Series(p * x).groupby(d).sum()
    m = s.neto.groupby(pd.to_datetime(s.index, unit="D").strftime("%Y%m")).sum()
    r = dict(n=len(q), dias=len(s), pb_por_nocional=(p * x).sum() / p.sum(), t=e.mean() / e.std() * len(e) ** .5, Sh0=sharpe(s.bruto, dias))
    for c in (.0010, .0015, .0020, .0030):
        r[f"Sh{int(c * 1e4)}"] = sharpe(serie3(q, sb, alt=c, btc=min(c, .0012))[0].neto, dias)
    return dict(r, anual=s.neto.sum() / len(dias) * 365, mpos=(m > 0).mean(), peordia=s.neto.min(),
                sin10=s.neto.sum() - s.neto.nlargest(10).sum(), suma=s.neto.sum())


def recorrido(q):
    """Recorrido diario típico (10 días anteriores) de cada operación."""
    w = diario()
    w = pd.Series(w.sb.values, index=pd.MultiIndex.from_arrays([w.s.astype(str), w.d]))
    return w.reindex(pd.MultiIndex.from_arrays([q.s, q.t // 86400])).values
