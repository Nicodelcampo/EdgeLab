"""Controles de horario sobre DESC. No elige un máximo entre cortes."""

from medir52 import calendario, barras, np, pd, intervalo, save, D


def medir():
    cal = calendario()
    d = pd.to_datetime(cal.index.astype(str), utc=True).as_unit("ns").asi8
    for marca in [360, 390, 315, 345]:
        t = d[:, None] + (marca + np.array([-15, -1, 1, 2, 16, 17])) * 60 * 10**9

        def cambio(a):
            return np.diff(a[:, :2].mean(axis=2), axis=1).ravel()

        z = barras("AUDJPY", t)
        mov = cambio(z)
        magnitud = (
            pd.Series(abs(mov))
            .shift(1)
            .rolling(60, min_periods=30)
            .quantile(0.75)
            .to_numpy()
        )
        ok = abs(mov) >= 20000
        for p in ["EURJPY", "GBPJPY"]:
            ok &= mov * cambio(barras(p, t[:, :2])) > 0
        for lag in [0, 1]:
            delta = (
                -np.sign(mov)
                * (z[:, lag + 4].mean(axis=1) - z[:, lag + 2].mean(axis=1))
                / 10000
            )
            for i, s in enumerate(cal.index):
                yield dict(
                    sesion=s,
                    jst=marca + 540,
                    lag=lag,
                    ok=ok[i],
                    fuerte=ok[i] and abs(mov[i]) >= magnitud[i],
                    ev=1.9 * float(delta[i] > 0.5) - 1,
                    medio=1.9 * float(delta[i] > 0) - 1,
                    ausente=not np.isfinite(delta[i]),
                )


def contrastes(x):
    for lag, z in x.groupby("lag"):
        for ep, y in [
            ("antes", z[z.sesion < 20241105]),
            ("despues", z[z.sesion >= 20241105]),
        ]:
            for regla in ["ok", "fuerte"]:
                w = y.assign(unidad=y.ev.where(y[regla], 0)).pivot(
                    index="sesion", columns="jst", values="unidad"
                )
                for j in (900, 930):
                    a = y[(y.jst == j) & y[regla]]
                    v = w[j] - w[j - 45]
                    lo, hi = intervalo(v)
                    yield dict(
                        epoca=ep,
                        hora=j,
                        lag=lag,
                        regla=regla,
                        n=len(a),
                        dias=len(w),
                        faltan=a.ausente.sum(),
                        ev=a.ev.mean(),
                        medio=a.medio.mean(),
                        por_dia=w[j].mean(),
                        control=w[j - 45].mean(),
                        delta=v.mean(),
                        p025=lo,
                        p975=hi,
                    )


def combinacion():
    a = pd.read_csv(D / "MESES52.csv")
    for (l, h), z in a.groupby(["lugar", "h"]):
        v = z.incremento.sum()
        yield dict(
            lugar=l,
            h=h,
            meses=len(z),
            dias=z.n.sum(),
            extra=z.extras.sum(),
            mediana=z.n.median(),
            p10=z.n.quantile(0.1),
            minimo=z.n.min(),
            meses_neg=(z.base < 0).sum(),
            ev=z.base.sum() / z.n.sum(),
            ev80=z.pago80.sum() / z.n.sum(),
            ev_extra=v / z.extras.sum(),
            incremento_unidades=v,
            meses_peor=(z.incremento < 0).sum(),
        )


if __name__ == "__main__":
    x = pd.DataFrame(medir())
    save(pd.DataFrame(contrastes(x)), "RELOJ")
    save(pd.DataFrame(combinacion()), "UNION")
