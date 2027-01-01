"""Diagnóstico posterior, controles contemporáneos no disponibles para operar."""

from medir47 import D, guardar, pd, intervalo, cortes


def atribuir(x):
    for ep, y in cortes(x):
        for complete in [False, True]:
            a = y[y.ausentes == 0] if complete else y
            c = a[a.grupo == "control"]
            p = a[a.grupo == "pago"].set_index("sesion")
            for col in ["medio", "acierto"]:
                ref = c.groupby(c.sesion // 100)[col].mean()
                w = p.join(ref.rename("ref"), on=p.index // 100).dropna(subset=["ref"])
                v = 1.9 * (w[col] - w.ref)
                lo, hi = intervalo(v)
                yield dict(
                    periodo=ep,
                    completas=complete,
                    serie=col,
                    n=len(v),
                    sin_par=len(p) - len(v),
                    pago=1.9 * w[col].mean() - 1,
                    control=1.9 * w.ref.mean() - 1,
                    diferencia=v.mean(),
                    p025=lo,
                    p975=hi,
                )


if __name__ == "__main__":
    guardar(pd.DataFrame(atribuir(pd.read_csv(D / "FX_DIAS47.csv"))), "ATRIBUCION")
