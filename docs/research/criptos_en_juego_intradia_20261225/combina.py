"""Familia combinada: junta las señales chicas (que solas no pagan) en un pronóstico lineal por moneda, cada 4 h, y opera sólo si supera el costo.

Se ajusta en ELEGIR dejando un mes afuera cada vez; así su resultado en ELEGIR ya es fuera del mes que lo ajustó. Después se congela.
Uso: combina.py arma GRUPO [0 = decide a las 00, 04, 08…] | combina.py elige
"""
import sys

from antes_del_cobro import premio
from base import *  # noqa: F401,F403
from familia_oi import carga_oi

RASGOS = ["r1", "r4", "r8", "r24", "r72", "t1", "t4", "t24", "v4", "v24", "alto", "bajo", "prem", "dprem", "fund", "sb", "rk", "doi1", "doi4", "doi24",
          "ls4", "top4"]
HORAS = (0, 4, 8, 12, 16, 20)


def arma(grupo, desfase=2):
    """Decide a las 02, 06, 10, 14, 18 y 22 UTC (lejos del cobro de las 00/08/16)."""
    out = []
    for b in bloques({grupo}):
        P = pd.DataFrame(premio(b)).shift(1).ffill(limit=8).values
        oi, ls, tp = carga_oi(b), carga_oi(b, "ls_n"), carga_oi(b, "top_v")
        with np.errstate(all="ignore"):
            q = {k: suma(b.Q, k) for k in (4, 16, 96)}
            imb = {k: 2 * suma(b.T, k) / q[k] - 1 for k in q}
            c = np.vstack([np.full((1, b.C.shape[1]), np.nan), b.Cf[:-1]])
            hi = pd.DataFrame(b.H).rolling(96).max().shift(1).values
            lo = pd.DataFrame(b.L).rolling(96).min().shift(1).values
            fr = pd.DataFrame(np.where(b.F != 0, b.F, np.nan)).shift(1).ffill().values
            pm = pd.DataFrame(P).rolling(4, min_periods=2).mean().values
            pl = pd.DataFrame(P).rolling(96, min_periods=20).mean().values
            dif = lambda m, k: np.vstack([np.full((k, m.shape[1]), np.nan), np.log(m[k:] / m[:-k])])
            X = dict(r1=atras(b, 4), r4=atras(b, 16), r8=atras(b, 32), r24=atras(b, 95), r72=atras(b, 288), t1=imb[4], t4=imb[16], t24=imb[96],
                     v4=q[16] / b.vb, v24=q[96] / b.vb, alto=c / hi, bajo=c / lo, prem=pm, dprem=pm - pl, fund=fr, sb=b.sb, rk=b.rk,
                     doi1=dif(oi, 4), doi4=dif(oi, 16), doi24=dif(oi, 96), ls4=dif(ls, 16), top4=dif(tp, 16))
        i = np.flatnonzero((b.hora % 4 == desfase) & (b.g == grupo))
        uni = (b.rk[i] <= 100) & np.isfinite(b.O[i])
        x, y = np.nonzero(uni)
        d = dict(t=b.t[i][x], s=b.sim[y], rk_=b.rk[i][x, y], sb_=b.sb[i][x, y], z4=(X["r4"][i] / (b.sb[i] * .408))[x, y])
        for k, v in X.items():
            w = pd.DataFrame(np.where(uni & np.isfinite(v[i]), v[i], np.nan)).rank(axis=1, pct=True).values - 0.5
            d[k] = np.nan_to_num(w[x, y]).astype(np.float32)
        for h in (16, 32, 95):
            a, f = adelante(b, h)
            fin = np.minimum(i + h, b.N - 1)
            a = np.where((b.g[fin] == grupo)[:, None] & (i + h < b.N)[:, None], a[i], np.nan)
            d[f"a{h}"], d[f"f{h}"] = a[x, y], f[i][x, y]
            d[f"btc{h}"] = (a[:, b.btc] - f[i][:, b.btc])[x]
            d[f"m{h}"] = np.nanmean(np.where(uni, a - f[i], np.nan), 1)[x]
        out.append(pd.DataFrame(d))
    q = pd.concat(out, ignore_index=True)
    q["s"] = q.s.astype("category")
    q.to_parquet(TMP / f"comb{desfase if desfase != 2 else ''}_{grupo}.parquet")
    print(grupo, q.shape)


def matriz(q):
    """Rasgos + cruce de los cinco retornos, la agresión y el volumen con la hora, y retorno de 4 h con volumen y OI."""
    X = q[RASGOS].values.astype(np.float64)
    h = ((q.t.values % 86400) // 3600)
    c = [X]
    for v in ((2, 6, 10, 14, 18) if h[0] % 4 == 2 else (0, 4, 8, 12, 16)):
        c.append(X[:, [0, 1, 2, 3, 6]] * (h == v)[:, None])
    c.append((q.r4 * q.v4).values[:, None]), c.append((q.r4 * q.doi4).values[:, None]), c.append((q.r24 * q.prem).values[:, None])
    e = np.clip(q.z4.values, -6, 6)
    c.append(np.column_stack([np.where(np.abs(e) > 1.5, e, 0), np.where((np.abs(e) > 1.5) & (h == (2 if h[0] % 4 == 2 else 0)), e, 0)]))
    return np.column_stack(c)


def ajusta(X, y, lam):
    A = X.T @ X
    return np.linalg.solve(A + lam * np.diag(np.diag(A).mean() * np.ones(len(A))), X.T @ y)


def objetivo(q, h):
    return np.clip((q[f"a{h}"] - q[f"f{h}"] - q[f"m{h}"]).values, -0.10, 0.10)


def cartera(q, p, h, u, w=0.1, alt=0.0020, btc=0.0012, bruto=2.0):
    """Entra si |pronóstico| > u (fracción); una posición por moneda; tamaño por volatilidad; cubre el neto con BTC."""
    k = (np.abs(p) > u) & np.isfinite(q[f"a{h}"].values)
    z = q[k]
    l = np.sign(p[k])
    o = np.argsort(z.t.values, kind="stable")
    z, l = z.iloc[o], l[o]
    cod = pd.factorize(z.s.astype(str))[0]
    ok = sin_solapar((z.t.values // 900).astype(np.int64), cod.astype(np.int64), h, cod.max() + 1 if len(cod) else 1)
    z, l = z[ok], l[ok]
    s = z.s.astype(str).values
    return pd.DataFrame(dict(t=z.t.values, s=s, l=l, r=l * z[f"a{h}"].values, f=-l * z[f"f{h}"].values, m=l * z[f"m{h}"].values, btc=z[f"btc{h}"].values,
                             fb=0.0, sb=z.sb_.values, rk=z.rk_.values))


if __name__ == "__main__":
    if sys.argv[1] == "arma":
        arma(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2)
    else:
        from con_stop import dias_de, ficha3
        q = pd.read_parquet(TMP / "comb_ELEGIR.parquet")
        mes = pd.to_datetime(q.t, unit="s").dt.strftime("%Y%m").values
        X, di, R, W = matriz(q), dias_de({"ELEGIR"}), [], {}
        for h in (16, 32, 95):
            y = objetivo(q, h)
            v = np.isfinite(y)
            for lam in (0.01, 0.1, 1.0):
                p = np.full(len(q), np.nan)
                for m in np.unique(mes):
                    k = v & (mes != m)
                    p[mes == m] = X[mes == m] @ ajusta(X[k], y[k], lam)
                ic = pd.DataFrame(dict(p=p[v], y=y[v], t=q.t.values[v])).groupby("t").apply(lambda g: g.p.corr(g.y))
                W[h, lam] = ajusta(X[v], y[v], lam)
                for u in (0.0010, 0.0020, 0.0030, 0.0040, 0.0060):
                    c = cartera(q, p, h, u)
                    if len(c) > 100:
                        R.append(dict(h=(h + 1) // 4, lam=lam, u=1e4 * u, ic=ic.mean(), t_ic=ic.mean() / ic.std() * len(ic) ** .5, **ficha3(c, c.sb.values, di)))
        R = pd.DataFrame(R)
        R.to_csv(AQUI / "COMBINA_ELEGIR.csv", index=False, float_format="%.4f")
        pd.set_option("display.width", 250)
        print(R.round(3).to_string(index=False))
        np.savez(TMP / "pesos_comb.npz", **{f"h{h}_{lam}": w for (h, lam), w in W.items()})
