"""Sólo retornos de fechas comunes en DESC."""

from medir49 import D, P, pd, np, guardar, intervalo, mascara_a5_desc


def cartera(a):
    for name, v in a.items():
        l, h = intervalo(v)
        curva = np.r_[0, v.cumsum()]
        yield dict(
            serie=name,
            n=len(v),
            promedio=v.mean(),
            sd=v.std(),
            p025=l,
            p975=h,
            maxdd=(np.maximum.accumulate(curva) - curva).max(),
        )


if __name__ == "__main__":
    x = pd.read_csv(D / "M149.csv").set_index("sesion").sort_index()
    assert mascara_a5_desc(x.index).all()
    u = (
        pd.read_csv(P.parent / "tokio_cl_47/FX_DIAS47.csv")
        .query("grupo=='pago'")
        .set_index("sesion")
    )
    a = 1.9 * x.rename(columns={"neto": "eur_ticks", "EURJPY_puntas": "eur_m1"}) - 1
    a["usd_ticks"] = 1.9 * u.acierto - 1
    assert a.usd_ticks.notna().all()
    a["mitad"] = (a.eur_ticks + a.usd_ticks) / 2
    b = a.dropna()
    w = pd.DataFrame(cartera(a[["eur_ticks", "usd_ticks", "mitad"]]))
    v = pd.DataFrame(
        cartera(b[["eur_ticks", "eur_m1"]].assign(delta=b.eur_ticks - b.eur_m1))
    )
    guardar(pd.concat([w, v]), "CARTERA")
    guardar(a.reset_index(), "CARTERA_DIAS")
    print(a.eur_ticks.corr(a.usd_ticks))
