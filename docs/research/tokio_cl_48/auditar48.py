"""Estrés posterior en DESC. K68: operaciones CL filtradas en estudio48."""

from estudio48 import D, pd, np, os, Path, save, mascara_a5_desc, costos


def yen():
    x = (
        pd.read_csv(D / "YEN_DIAS48.csv")
        .query("grupo=='pago' and minuto==55")
        .dropna()
        .set_index("sesion")
    )
    for par in ["EURJPY", "GBPJPY", "AUDJPY"]:
        path = Path(os.environ["CRUCES48"]) / (par + "_m1_jforex.parquet")
        t = pd.to_datetime(
            pd.read_parquet(path, columns=["time_utc_ns"]).time_utc_ns, utc=True
        )
        s = t.dt.strftime("%Y%m%d").astype(int)
        assert mascara_a5_desc(s).all()
        a = pd.read_parquet(path, columns=["bid_open", "ask_open"])
        a.index = pd.MultiIndex.from_arrays([s, t.dt.minute + 60 * t.dt.hour])
        w = np.rint(a.unstack() * 1e6)
        delta = (w.bid_open[55] - w.ask_open[60]).loc[x.index]
        assert ((delta > 0) == x[par + "_puntas"]).all()
        for k, z in [("todo", delta), *delta.groupby(delta.index // 10000)]:
            yield dict(
                par=par,
                anio=k,
                n=len(z),
                neto=1.9 * (z > 0).mean() - 1,
                estres=1.9 * (z > 5000).mean() - 1,
            )


def cl():
    z = pd.read_csv(D / "CL_DIAS48.csv").query("estado=='ok' and sesion%100<=4")
    assert mascara_a5_desc(z.sesion).all()
    c = costos.friccion_rt_usd("MCL", "adverso")
    rec = z[z.sesion >= 20230101]
    for k, g in z.groupby(z.sesion // 10000):
        yield dict(
            anio=k,
            n=len(g),
            bruto=g.bruto.mean(),
            neto=g.bruto.mean() - c,
            doble=g.bruto.mean() - 2 * c,
            reciente_sin_anio=rec.loc[rec.sesion // 10000 != k, "bruto"].mean() - c
            if k >= 2023
            else np.nan,
        )


if __name__ == "__main__":
    save(pd.DataFrame(yen()), "STRESS")
    save(pd.DataFrame(cl()), "ANUAL")
