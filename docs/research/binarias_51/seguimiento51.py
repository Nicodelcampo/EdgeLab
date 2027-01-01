"""Pruebas posteriores. Ningún resultado elegido en REP u HOLDOUT."""

from medir51 import D, P, save, pd, np, os, ds, Path, mascara_a5_desc, intervalo


def aud_m1():
    u = pd.read_csv(P.parent / "tokio_cl_47/FX_DIAS47.csv").set_index("sesion")
    assert mascara_a5_desc(u.index).all()
    t = pd.to_datetime(u.index.astype(str), utc=True).as_unit("ns").asi8

    def par(m, etapa):
        tiempos = t + m * 60 * 10**9
        cols = ["bid_" + etapa, "ask_" + etapa]
        a = (
            ds.dataset(Path(os.environ["AUD51"]) / "AUDJPY_m1_jforex.parquet")
            .to_table(
                columns=["time_utc_ns"] + cols,
                filter=ds.field("time_utc_ns").isin(tiempos),
            )
            .to_pandas()
            .set_index("time_utc_ns")
        )
        q = a.reindex(tiempos).to_numpy() * 100
        q[(q[:, 0] <= 0) | (q[:, 1] < q[:, 0])] = np.nan
        return q.mean(axis=1)

    u["aud"] = par(54, "close") - par(50, "open")
    u["ini"] = par(55, "open")
    u["move"] = np.round(par(60, "open") - u.ini, 5)
    u["div"] = u.aud - u.previo
    return u


def tabla(a):
    tick = pd.read_csv(D / "AUDTICK51.csv")
    pago = a.grupo.eq("pago")
    for tag, mask in [("div", ~pago & (a["div"].abs() >= 2)), ("pago", pago)]:
        g = a[mask]
        v = -g.move * np.sign(g["div"]) if tag == "div" else -g.move
        for k, r in [("base", v), ("inversa", -v)]:
            yield dict(caso=tag + "_" + k, **stats(r))
    x = tick.join(a[["grupo", "ini"]], on="sesion")
    print(
        "N",
        len(x) // 4,
        "pips de diferencia inicio",
        abs(x.ini - x.mid0).quantile([0.5, 0.95, 0.99]).to_dict(),
    )
    for k, z in x[x.grupo == "pago"].groupby("lag"):
        y = z.set_index("sesion")
        yield dict(caso="tick_" + str(k), **stats(y.mid))
    y = x[x.grupo == "pago"].set_index("sesion")
    yield dict(caso="M1_mismas", **stats(-a.loc[y.index.unique()].move))


def stats(r):
    v = 1.9 * (r > 0.5) - 1
    l, h = intervalo(v)
    return dict(
        n=len(r),
        medio=1.9 * (r > 0).mean() - 1,
        adverso=v.mean(),
        p025=l,
        p975=h,
        ev80=1.8 * (r > 0.5).mean() - 1,
    )


if __name__ == "__main__":
    a = aud_m1()
    save(pd.DataFrame(tabla(a)), "CONTRASTE")
