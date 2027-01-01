"""Diagnóstico posterior de la hora anterior del cierre japonés."""

from medir52 import calendario, barras, np, pd, save, intervalo
from contraste52 import medir


def transferir(x):
    cal = calendario()
    d = (
        pd.to_datetime(cal.index.astype(str), utc=True).as_unit("ns").asi8
        + 360 * 60 * 10**9
    )
    t = d[:, None] + np.array([-15, -1, 1, 2, 16, 17]) * 60 * 10**9
    y = x.query("jst==900 and fuerte and lag==0").set_index("sesion")
    idx = cal.index.get_indexer(y.index)
    aud = barras("AUDJPY", t)
    lado = -np.sign(aud[:, 1].mean(axis=1) - aud[:, 0].mean(axis=1))[idx]
    z = y[["ev"]].copy()
    z["lado"] = lado
    z["grupo"] = cal.loc[z.index]
    z["sydney"] = pd.to_datetime(d[idx], utc=True).tz_convert("Australia/Sydney").hour
    for par in ["AUDJPY", "EURJPY", "GBPJPY"]:
        a = aud if par == "AUDJPY" else barras(par, t)
        for j in [0, 1]:
            ini = a[idx, j + 2]
            fin = a[idx, j + 4]
            mid = lado * (fin.mean(axis=1) - ini.mean(axis=1)) / 10000
            costo = (np.diff(ini).ravel() + np.diff(fin).ravel()) / 20000
            z[par + str(j)] = 1.9 * (mid > 0.5) - 1
            if not j:
                z[par + "_puntas"] = 1.9 * (mid > costo) - 1
                z[par + "_falta"] = ~np.isfinite(mid)
    assert np.allclose(z.ev, z.AUDJPY0)
    return z


def resumen(z):
    a = z[z.index >= 20241105]
    for k, g in [
        ("previo", z[z.index < 20241105]),
        ("posterior", a),
        *a.groupby(a.index // 10000),
        *a.groupby("grupo"),
        *a.groupby("lado"),
        *a.groupby("sydney"),
    ]:
        for par in ["AUDJPY", "EURJPY", "GBPJPY"]:
            v = g[par + "0"]
            l, h = intervalo(v)
            yield dict(
                corte=k,
                par=par,
                n=len(v),
                falta=g[par + "_falta"].sum(),
                wr=(v > 0).mean(),
                ev90=v.mean(),
                ev80=1.8 * (v > 0).mean() - 1,
                p025=l,
                p975=h,
                puntas=g[par + "_puntas"].mean(),
                demora=g[par + "1"].mean(),
                sin5=v.sort_values().iloc[:-5].mean(),
            )


if __name__ == "__main__":
    z = transferir(pd.DataFrame(medir()))
    save(z.reset_index(), "FECHAS")
    save(pd.DataFrame(resumen(z)), "TRANSFERENCIA")
