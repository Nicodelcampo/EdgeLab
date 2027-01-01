"""Comparación económica por día. La potencia binomial supone independencia."""

from medir51 import D, P, pd, np, save, mascara_a5_desc
from scipy.stats import binom


def potencia():
    for pago in [0.8, 0.9]:
        be = 1 / (1 + pago)
        for wr in [0.56, 0.58, 0.60, 0.62]:
            n = np.arange(1, 10001)
            k = binom.isf(0.05, n, be)
            p = binom.sf(k, n, wr)
            ok = n[p >= 0.8]
            yield dict(
                pago=pago,
                wr=wr,
                n80=ok.min() if len(ok) else np.nan,
                potencia143=p[142],
                potencia417=p[416],
            )


def grupos(x):
    aud = x.query("modo=='M1' and regla=='aud_fix5'").set_index("sesion")
    for label, z in [("aud_pago", aud[aud.grupo == "pago"]), ("aud_diario", aud)]:
        yield label, z, aud.index
    a = x.query("modo=='relativo' and regla=='usdjpy_1pip'").set_index("sesion")
    b = (
        x.query("regla.str.endswith('_fade')", engine="python")
        .groupby("sesion")[["m05", "puntas"]]
        .mean()
    )
    assert not len(a.index.intersection(b.index))
    meses = x.query("modo=='relativo'").sesion
    yield "usd_pago", a, meses
    yield "no_pago", b, meses
    yield "union", pd.concat([a, b]), meses


def meses(x):
    for label, z, d in grupos(x):
        calendario = pd.Index(np.unique(d // 100), name="mes")
        y = z[["m05", "puntas"]].sort_index()
        for m in calendario:
            a = y[y.index // 100 == m]
            yield dict(
                serie=label,
                mes=m,
                dias=len(a),
                unidades90=(1.9 * a.m05 - 1).sum(),
                unidades80=(1.8 * a.m05 - 1).sum(),
                puntas90=(1.9 * a.puntas - 1).sum(),
            )


def resumir(tab):
    for k, z in tab.groupby("serie"):
        yield dict(
            serie=k,
            meses=len(z),
            n=z.dias.sum(),
            mediana=z.dias.median(),
            p10=z.dias.quantile(0.1),
            minimo=z.dias.min(),
            meses_neg=(z.unidades90 < 0).sum(),
            meses_cero=(z.unidades90 == 0).sum(),
            ev90=z.unidades90.sum() / z.dias.sum(),
            ev80=z.unidades80.sum() / z.dias.sum(),
            puntas90=z.puntas90.sum() / z.dias.sum(),
        )


if __name__ == "__main__":
    x = pd.read_csv(D / "DIAS51.csv")
    m = pd.DataFrame(meses(x))
    save(m, "MESES")
    save(pd.DataFrame(resumir(m)), "FRECUENCIA")
    save(pd.DataFrame(potencia()), "POTENCIA")
