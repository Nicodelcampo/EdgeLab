"""Segundo análisis de sensibilidad. Un voto por fecha, no por demora."""

from fx50 import D, save, pd, intervalo, np


def evaluar_margen(x):
    for (par, h), g in x.groupby(["par", "h"]):
        for etiqueta, z in [("base", g), ("estrecho", g[g.spread <= 1])]:
            if etiqueta == "estrecho" and h != 300:
                continue
            for tramo, a in [
                ("principal", z[z.demora.isin([1, 2, 3, 6])]),
                ("7_15", z[z.demora.between(7, 15)]),
                ("16_30", z[z.demora.between(16, 30)]),
            ]:
                if a.empty:
                    continue
                for ep, b in [("todo", a), *a.groupby(a.sesion // 10000)]:
                    w = b.assign(m=b.medio > 0, s=b.medio > 0.5, p=b.neto > 0).groupby(
                        "sesion"
                    )
                    v = 1.9 * w.s.mean() - 1
                    lo, hi = intervalo(v)
                    yield dict(
                        par=par,
                        h=h,
                        filtro=etiqueta,
                        tramo=tramo,
                        epoca=ep,
                        n=len(v),
                        medio=1.9 * w.m.mean().mean() - 1,
                        medio05=v.mean(),
                        p025=lo,
                        p975=hi,
                        peor05=1.9 * w.s.min().mean() - 1,
                        puntas=1.9 * w.p.mean().mean() - 1,
                        peor_puntas=1.9 * w.p.min().mean() - 1,
                    )


if __name__ == "__main__":
    x = pd.read_csv(D / "EVENTOS50.csv.gz").query("grupo=='pago' and reloj=='fix'")
    save(pd.DataFrame(evaluar_margen(x)), "MARGEN")
