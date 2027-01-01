"""Concentración temporal y recuento de nuevas fechas de riesgo."""

from medir52 import D, calendario, save, pd, np


def evaluar():
    f = pd.read_csv(D / "FECHAS52.csv").set_index("sesion").sort_index()
    corte = 20241105
    actual = f.loc[corte:]
    anterior = f[f.index < corte]
    r = anterior.ev.rolling(len(actual)).mean().dropna()
    save(r.rename("media").reset_index(), "RACHAS")
    u = (
        pd.read_csv(D.parent / "binarias_51/DIAS51.csv")
        .query("regla=='usdjpy_1pip' and modo=='relativo'")
        .set_index("sesion")
        .sort_index()
        .loc[corte:]
    )
    base = 1.9 * u.m05 - 1
    ad = actual.loc[~actual.index.isin(base.index)]
    c = calendario().sort_index().loc[corte:]
    for m in np.unique(c.index // 100):
        b = base[base.index // 100 == m]
        x = ad[ad.index // 100 == m]
        yield dict(
            mes=m,
            base=len(b),
            extra=len(x),
            n=len(b) + len(x),
            unidades_base=b.sum(),
            unidades_extra=x.ev.sum(),
            demora_extra=x.AUDJPY1.sum(),
            puntas_extra=x.AUDJPY_puntas.sum(),
        )


if __name__ == "__main__":
    save(pd.DataFrame(evaluar()), "APORTE")
