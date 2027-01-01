"""Contrastes posteriores DESC, sin nuevas entradas CL. K68 ya aplicado en estudio48."""

from estudio48 import D, P, pd, np, os, Path, save, intervalo, mascara_a5_desc, costos


def basket():
    x = pd.read_csv(D / "FX_DIAS48.csv").set_index("sesion")[["grupo"]]
    assert mascara_a5_desc(x.index).all()
    pares = ["EURJPY", "GBPJPY", "AUDJPY"]
    for m in [55, 56]:
        y = x.copy()
        for par in pares:
            path = Path(os.environ["CRUCES48"]) / (par + "_m1_jforex.parquet")
            t = pd.to_datetime(
                pd.read_parquet(path, columns=["time_utc_ns"]).time_utc_ns, utc=True
            )
            s = t.dt.strftime("%Y%m%d").astype(int)
            assert mascara_a5_desc(s).all()
            a = pd.read_parquet(path, columns=["bid_open", "ask_open"])
            a = a.where((a.bid_open > 0) & (a.ask_open >= a.bid_open))
            a.index = pd.MultiIndex.from_arrays([s, t.dt.minute + 60 * t.dt.hour])
            w = np.rint(a.unstack() * 1e6)
            b, o = w.bid_open, w.ask_open
            for k, r in [
                ("medio", b[m] + o[m] - b[m + 5] - o[m + 5]),
                ("puntas", b[m] - o[m + 5]),
            ]:
                y[par + "_" + k] = (r > 0).astype(float).where(r.notna())
        y["minuto"] = m
        yield y.reset_index()


def epocas(x):
    for name, mask in [
        ("todo", x.index > 0),
        ("antes", x.index < 20200101),
        ("2020_22", (x.index >= 20200101) & (x.index <= 20221231)),
        ("reciente", x.index > 20221231),
    ]:
        yield name, x[mask]


def analizar(x):
    for (m, g), a in x.groupby(["minuto", "grupo"]):
        for ep, b in epocas(a.set_index("sesion")):
            z = b.dropna()
            for par in ["EURJPY", "GBPJPY", "AUDJPY", "canasta"]:

                def valor(k):
                    w = z.filter(regex="_" + k + "$")
                    return w.mean(axis=1) if par == "canasta" else w[par + "_" + k]

                v = 1.9 * valor("puntas") - 1
                l, h = intervalo(v)
                yield dict(
                    minuto=m,
                    grupo=g,
                    periodo=ep,
                    par=par,
                    n=len(v),
                    faltan=len(b) - len(v),
                    medio=1.9 * valor("medio").mean() - 1,
                    acierto=valor("puntas").mean(),
                    puntas=v.mean(),
                    p025=l,
                    p975=h,
                    faltan_pierden=(v.sum() + len(v) - len(b)) / len(b),
                )


def cl():
    a = pd.read_csv(D / "CL_DIAS48.csv").query("estado=='ok'").set_index("sesion")
    assert mascara_a5_desc(a.index).all()
    for ep, x in epocas(a):
        for tramo, z in [
            ("inicio", x[x.index % 100 <= 4]),
            ("centro", x[(x.index % 100 > 4) & (x.index % 100 <= 25)]),
        ]:
            v = z.bruto - costos.friccion_rt_usd("MCL", "adverso")
            l, h = intervalo(v)
            yield dict(
                periodo=ep,
                tramo=tramo,
                n=len(v),
                bruto=z.bruto.mean(),
                neto=v.mean(),
                p025=l,
                p975=h,
                sin5=v.sort_values().iloc[:-5].mean(),
            )


def demora():
    a = pd.read_csv(P / "FX_DIAS47.csv").set_index("sesion")
    b = pd.read_csv(D / "FX_DIAS48.csv").set_index("sesion")
    for criterio, z in [
        ("todos", b),
        ("completos", b[(b.faltan == 0) & (a.ausentes == 0)]),
    ]:
        for g, y in z.groupby("grupo"):
            v = 1.9 * (y.puntas - a.loc[y.index, "acierto"])
            l, h = intervalo(v)
            yield dict(
                criterio=criterio,
                grupo=g,
                n=len(v),
                temprano=1.9 * a.loc[y.index, "acierto"].mean() - 1,
                tarde=1.9 * y.puntas.mean() - 1,
                delta=v.mean(),
                p025=l,
                p975=h,
            )


if __name__ == "__main__":
    x = pd.concat(basket())
    save(x, "YEN_DIAS")
    save(pd.DataFrame(analizar(x)), "YEN")
    save(pd.DataFrame(cl()), "UNION")
    save(pd.DataFrame(demora()), "DEMORA")
