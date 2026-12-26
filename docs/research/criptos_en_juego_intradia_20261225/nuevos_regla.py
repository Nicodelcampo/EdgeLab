"""Vender contratos recién nacidos: una operación por moneda y día de vida, con freno. Cubierto con BTC o suelto."""
import sys

from nuevos import *  # noqa: F401,F403


def dias_vida(solo, nac, h0, K, frenos, desliz=0.0020):
    """Una fila por moneda y día de vida k (empieza en h0 + 24k horas). Vende a la apertura; el freno se mira vela a vela."""
    g, fu, q, out = grupos(), pd.read_parquet(TMP / "funding.parquet"), diario(), []
    lista = {d: set(v) for d, v in q[q.rk <= 100].assign(s=lambda v: v.s.astype(str)).groupby("d").s}
    fu = dict(tuple(fu[fu.s.isin(list(nac))].groupby("s")))
    for p in sorted(TMP.glob("v15_*.npz")):
        if g.get(p.stem[4:]) not in solo:
            continue
        z = np.load(p)
        t, sim, x = z["t"], list(z["sim"]), z["x"]
        pos = {s: k for k, s in enumerate(sim)}
        b = pos["BTCUSDT"]
        for s, t0 in nac.items():
            if s not in pos or t0 > t[-1] or t0 < t[0] - 40 * 86400:
                continue
            y = x[:, pos[s]].astype(float)
            for k in range(K):
                a = t0 + h0 * 3600 + 86400 * k
                ia = np.searchsorted(t, a)
                ic = ia + 96
                if a < t[0] or ic >= len(t) or t[ia] != a or t[ic] != a + 86400 or not np.isfinite(y[ia, 0]) or not np.isfinite(y[ic, 0]):
                    continue
                o = y[ia, 0]
                js = [pos[v] for v in lista.get(a // 86400, ()) if v in pos]
                can = np.nanmean(x[ic, js, 0] / x[ia, js, 0] - 1) if js else np.nan
                ff = fu.get(s)
                for fr in frenos:
                    sal, px, fre = ic, y[ic, 0], False
                    if fr:
                        c = np.flatnonzero(y[ia:ic, 1] >= o * (1 + fr))
                        if len(c):
                            sal, fre = ia + c[0], True
                            px = max(o * (1 + fr), y[sal, 0]) * (1 + desliz)
                    f = ff[(ff.t > a) & (ff.t <= t[sal])].f.sum() if ff is not None else 0.0
                    out.append((s, a, k, fr, 1 - px / o, f, x[sal, b, 0] / x[ia, b, 0] - 1, can, fre, y[max(ia - 96, 0):ia, 4].sum()))
    return pd.DataFrame(out, columns=["s", "t", "k", "freno", "r", "f", "btc", "canasta", "freno_toca", "vol"])


def mide(w, dias, costo_alt=0.0030, costo_btc=0.0012, cubre=True, peso=0.05):
    w = w.sort_values(["s", "t"])
    sigue = (w.s == w.s.shift(1)) & (w.t == w.t.shift(1) + 86400) & ~w.freno_toca.shift(1, fill_value=False).astype(bool)
    corta = ~((w.s == w.s.shift(-1)) & (w.t.shift(-1) == w.t + 86400)) | w.freno_toca
    lados = (~sigue).astype(int) + corta.astype(int)
    n = w.r + w.f - lados * costo_alt / 2 + (w.btc - lados * costo_btc / 2 if cubre else 0)
    br = w.r + w.f + (w.btc if cubre else 0)
    d = (w.t // 86400).values
    m, t = t_dia(1e4 * n.values, d)
    pl = 1e4 * (br - (-w.canasta + (w.btc if cubre else 0)))
    s = pd.Series(n.values * peso).groupby(d).sum().reindex(dias).fillna(0)
    y = pd.to_datetime(w.t, unit="s").dt.year
    mes = s.groupby(pd.to_datetime(s.index, unit="D").strftime("%Y%m")).sum()
    return dict(n=len(w), monedas=w.s.nunique(), bruto=1e4 * br.mean(), neto=m, t=t, med=1e4 * n.median(), gana=(n > 0).mean(), sobre_canasta=pl.mean(),
                t_canasta=t_dia(pl.fillna(0).values, d)[1], frena=w.freno_toca.mean(), Sh=s.mean() / s.std() * 365 ** .5, anual=s.mean() * 365, peordia=s.min(),
                sin10=s.sum() - s.nlargest(10).sum(), suma=s.sum(), mpos=(mes > 0).mean(), a22=1e4 * n[y <= 2022].mean(), a23=1e4 * n[y > 2022].mean())


if __name__ == "__main__":
    from con_stop import dias_de
    nac, di, R = nacidos(), dias_de({"ELEGIR"}), []
    for h0 in (1, 9, 24):
        q = dias_vida({"ELEGIR"}, nac, h0, 14, (0, .10, .15, .25))
        for K in (1, 3, 7, 14):
            for fr in (0, .10, .15, .25):
                w = q[(q.k < K) & (q.freno == fr)]
                R.append(dict(h0=h0, K=K, freno=fr, **mide(w, di)))
                if K in (3, 7) and h0 == 1 or fr == .15 and K == 7:
                    R.append(dict(h0=h0, K=K, freno=fr, sin_btc=1, **mide(w, di, cubre=False)))
    R = pd.DataFrame(R)
    R.to_csv(AQUI / "NUEVOS_REGLA_ELEGIR.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 250)
    print(R.round(2).to_string(index=False))
