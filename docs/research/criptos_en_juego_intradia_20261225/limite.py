"""¿Se cobra el pronóstico entrando con orden límite? La orden se llena sólo si el precio ATRAVIESA el nivel por 2 pb. Velas de 15 min.
Costo por lado: 3 pb la límite (2 de comisión y 1 de margen) y 10 pb la de mercado (6 en BTC/ETH)."""
from sostiene import *  # noqa: F401,F403
from con_stop import dias_de

PASO = 2e-4


def elige_ops(q, p, h, u):
    k = np.abs(np.nan_to_num(p)) > u
    z = q.loc[k, ["t", "s", "sb_", "rk_"]].assign(l=np.sign(p[k]), p=p[k]).sort_values("t", kind="stable")
    c = pd.factorize(z.s.astype(str))[0].astype(np.int64)
    return z[sin_solapar((z.t.values // 900).astype(np.int64), c, h + 8, c.max() + 1)].assign(s=lambda v: v.s.astype(str)).reset_index(drop=True)


def ejecuta(z, bl, h, delta=0.0, vig=4, en_sigma=False):
    """Devuelve retornos de mercado (rm) y con límite (rl; vacío si no se llenó), y si la salida también fue límite."""
    out = []
    for b in bl:
        w = z[(z.t >= b.t[0]) & (z.t <= b.t[-1])].copy()
        i = ((w.t.values - b.t[0]) // 900).astype(int)
        k = i + h + 5 < b.N
        w, i = w[k], i[k]
        if not len(w):
            continue
        j, l = np.searchsorted(b.sim, w.s.values), w.l.values
        o = b.O[i, j]
        lim = o * (1 - l * (delta * (w.sb_.values if en_sigma else 1)))
        lleno = np.full(len(w), -1)
        for a in range(vig):
            t = np.where(l > 0, b.L[i + a, j] < lim * (1 - PASO), b.H[i + a, j] > lim * (1 + PASO))
            lleno = np.where((lleno < 0) & t, a, lleno)
        x = i + h
        ps = b.Of[x, j]
        sale = np.zeros(len(w), bool)
        for a in range(4):
            sale |= np.where(l > 0, b.H[x + a, j] > ps * (1 + PASO), b.L[x + a, j] < ps * (1 - PASO))
        fin = np.where(sale, ps, b.Of[x + 4, j])
        f = lambda e, s: -l * (b.FC[s, j] - b.FC[e, j])
        bt = lambda e, s: b.Of[s, b.btc] / b.O[e, b.btc] - 1 - (b.FC[s, b.btc] - b.FC[e, b.btc])
        w["rm"] = l * (ps / o - 1) + f(i, x) - l * bt(i, x)
        e = i + np.maximum(lleno, 0)                          # la cobertura en BTC entra recién al cerrar la vela del llenado
        w["rl"] = np.where(lleno >= 0, l * (ps / lim - 1) + f(e, x) - l * bt(e + 1, x), np.nan)
        w["rll"] = np.where(lleno >= 0, l * (fin / lim - 1) + f(e, np.where(sale, x, x + 4)) - l * bt(e + 1, x), np.nan)
        w["sale"] = sale
        out.append(w)
    return pd.concat(out, ignore_index=True)


def resume(w, di, col, c_ent, c_sal, cob=0.0006):
    """Operación cubierta con BTC una por una (conservador: paga la cobertura entera, sin netear, a la mitad)."""
    v = w[np.isfinite(w[col])]
    may = v.s.isin(["BTCUSDT", "ETHUSDT"]).values
    cs = np.where(v.sale, 0.0003, c_sal) if col == "rll" else np.full(len(v), c_sal)
    cs = np.where(may & (cs > 0.0006), 0.0006, cs)
    ce = np.where(may & (c_ent > 0.0006), 0.0006, c_ent)
    n = v[col].values - ce - cs - cob
    d = (v.t // 86400).values
    p = np.minimum(0.1 * 0.05 / v.sb_.values, 0.15)
    p = p * np.minimum(1, 2.0 / (pd.Series(p).groupby(d).transform("sum").values / 3))
    s = pd.Series(n * p).groupby(d).sum()
    m, t = t_dia(n, d)
    return dict(n=len(v), pb=1e4 * v[col].mean(), med=1e4 * v[col].median(), neto=1e4 * m, t=t, Sh=sh(s, di), sin10=s.sum() - s.nlargest(10).sum(), suma=s.sum())


if __name__ == "__main__":
    q, di, bl, R = pd.read_parquet(TMP / "comb_ELEGIR.parquet"), dias_de({"ELEGIR"}), list(bloques({"ELEGIR"})), []
    for h in (16, 32):
        p = fuera_de_mes(q, h, 0.1)
        for u in (5, 10, 20, 30):
            z = elige_ops(q, p, h, u / 1e4)
            azar = z.assign(l=np.random.default_rng(7).choice([-1.0, 1.0], len(z)))        # misma moneda y hora, lado al azar
            for delta, sg in ((0, False), (0.0025, False), (0.1, True), (0.2, True), (0.4, True)):
                w, wa = ejecuta(z, bl, h, delta, en_sigma=sg), ejecuta(azar, bl, h, delta, en_sigma=sg)
                if delta == 0:
                    R.append(dict(h=h // 4, u=u, modo="mercado", llena=1, **resume(w, di, "rm", .001, .001), azar_pb=1e4 * wa.rm.mean()))
                no = w[~np.isfinite(w.rl)]
                R.append(dict(h=h // 4, u=u, modo=f"limite {delta}{'d' if sg else ''}", llena=np.isfinite(w.rl).mean(), no_llenas=1e4 * no.rm.mean(),
                              **resume(w, di, "rl", .0003, .001), azar_pb=1e4 * wa.rl.mean(), Sh_sale_lim=resume(w, di, "rll", .0003, .001)["Sh"]))
    R = pd.DataFrame(R)
    R.to_csv(AQUI / "LIMITE_ELEGIR.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 220)
    print(R.round(2).to_string(index=False))
