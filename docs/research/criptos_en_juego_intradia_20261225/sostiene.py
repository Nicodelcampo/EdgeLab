"""Cartera del pronóstico combinado: decide cada 4 h, sostiene mientras el pronóstico siga a favor (máximo 24 h) y cubre el neto con BTC."""
from combina import *  # noqa: F401,F403


def pesos(q, h, lam):
    y = objetivo(q, h)
    v = np.isfinite(y)
    return ajusta(matriz(q[v]), y[v], lam)


def fuera_de_mes(q, h, lam):
    """Pronóstico de cada mes con pesos de los demás meses."""
    X, y = matriz(q), objetivo(q, h)
    mes = pd.to_datetime(q.t, unit="s").dt.strftime("%Y%m").values
    v, p = np.isfinite(y), np.full(len(q), np.nan)
    for m in np.unique(mes):
        k = v & (mes != m)
        p[mes == m] = X[mes == m] @ ajusta(X[k], y[k], lam)
    return p


def corre(q, p, ent, sal, w=0.1, meta=0.05, bruto_max=2.0, maximo=6, azar=None, devuelve_ops=False):
    """Matrices tiempo x moneda. Devuelve por paso: bruto (con funding), giro en monedas, giro en BTC, nominal."""
    t = np.unique(q.t.values)
    s = q.s.cat.remove_unused_categories() if hasattr(q.s, "cat") else q.s.astype("category")
    i, j = np.searchsorted(t, q.t.values), s.cat.codes.values
    N = s.cat.categories.size
    M = lambda v, z=np.nan: _pon(np.full((len(t), N), z), i, j, v)
    Pm, A, F, S = M(p), M(q.a16.values), M(q.f16.values), M(q.sb_.values)
    if azar is not None:                                    # placebo: baraja el pronóstico entre monedas en cada hora
        for k in range(len(t)):
            m = np.flatnonzero(np.isfinite(Pm[k]))
            Pm[k, m] = Pm[k, azar.permutation(m)]
    B = np.full(len(t), np.nan)
    B[i] = q.btc16.values
    may = np.isin(s.cat.categories.astype(str), ["BTCUSDT", "ETHUSDT"])
    pos, edad = np.zeros(N), np.zeros(N, int)
    ini, ops, W = np.zeros(N), [], np.zeros((len(t), N))
    for k in range(len(t)):
        if k and t[k] - t[k - 1] != 14400:
            pos[:], edad[:] = 0, 0
        f, ok = Pm[k], np.isfinite(A[k]) & np.isfinite(Pm[k])
        sg = np.sign(pos)
        queda = (pos != 0) & ok & (sg * np.nan_to_num(f) > sal) & (edad < maximo)
        nuevo = ~queda & ok & (np.abs(np.nan_to_num(f)) > ent)
        with np.errstate(all="ignore"):
            tam = np.minimum(w * meta / S[k], 1.5 * w)
        pos = np.where(queda, pos, np.where(nuevo, np.sign(np.nan_to_num(f)) * np.nan_to_num(tam), 0))
        edad = np.where(queda, edad + 1, np.where(nuevo, 1, 0))
        W[k] = pos * min(1, bruto_max / max(np.abs(pos).sum(), 1e-9))
    r = np.nansum(W * np.nan_to_num(A - F), 1)
    salto = np.r_[True, np.diff(t) != 14400]
    ant = np.vstack([np.zeros((1, N)), W[:-1]])
    ant[salto] = 0
    giro = np.abs(W - ant)
    fin = np.r_[salto[1:], True]
    giro_may = giro[:, may].sum(1) + fin * np.abs(W[:, may]).sum(1)
    giro_alt = giro[:, ~may].sum(1) + fin * np.abs(W[:, ~may]).sum(1)
    n = W.sum(1)
    na = np.r_[0, n[:-1]]
    na[salto] = 0
    g = pd.DataFrame(dict(t=t, coin=r, btc=-n * np.nan_to_num(B), alt=giro_alt, may=giro_may, cob=np.abs(n - na) + fin * np.abs(n), nominal=np.abs(W).sum(1),
                          abre=((W != 0) & (np.sign(W) != np.sign(ant))).sum(1)))
    return (g, W, A - F, s.cat.categories) if devuelve_ops else g


def _pon(M, i, j, v):
    M[i, j] = v
    return M


def diaria(g, lado=0.0010, lado_may=0.0006, cubre=True):
    b = g.coin + (g.btc if cubre else 0)
    c = g.alt * lado + (g.may + (g.cob if cubre else 0)) * min(lado_may, lado)
    d = g.t // 86400
    return pd.DataFrame(dict(bruto=b.groupby(d).sum(), neto=(b - c).groupby(d).sum()))


def ficha5(g, dias, cubre=True):
    s = diaria(g, cubre=cubre)
    m = s.neto.groupby(pd.to_datetime(s.index, unit="D").strftime("%Y%m")).sum()
    giro = g.alt.sum() + g.may.sum()
    x = s.neto.reindex(dias).fillna(0)
    e = {f"Sh{int(c * 2e4)}": sh(diaria(g, lado=c, cubre=cubre).neto, dias) for c in (.0005, .00075, .0010, .0015)}
    return dict(ops=int(g.abre.sum()), pb_op=1e4 * 2 * s.bruto.sum() / giro, Sh0=sh(s.bruto, dias), **e, t20=x.mean() / x.std() * len(x) ** .5,
                nominal=g.nominal.mean(), anual=x.mean() * 365, vol=x.std() * 365 ** .5, mpos=(m > 0).mean(), peordia=x.min(),
                caida=(x.cumsum() - x.cumsum().cummax()).min(), sin10=x.sum() - x.nlargest(10).sum(), suma=x.sum())


def sh(x, dias):
    x = x.reindex(dias).fillna(0)
    return x.mean() / x.std() * np.sqrt(365)


if __name__ == "__main__":
    from con_stop import dias_de
    q, di, R = pd.read_parquet(TMP / "comb_ELEGIR.parquet"), dias_de({"ELEGIR"}), []
    for h in (32, 95):
        for lam in (0.1, 1.0):
            p = fuera_de_mes(q, h, lam)
            for ent in ((20, 30, 40) if h == 32 else (30, 45, 60)):
                for sal in (0, 10, 20):
                    R.append(dict(h=(h + 1) // 4, lam=lam, ent=ent, sal=sal, **ficha5(corre(q, p, ent / 1e4, sal / 1e4), di)))
    R = pd.DataFrame(R)
    R.to_csv(AQUI / "SOSTIENE_ELEGIR.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 260)
    print(R.round(2).to_string(index=False))
