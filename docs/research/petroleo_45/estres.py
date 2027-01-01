"""Sensibilidad en DESC con fechas comunes, sin duplicar las observaciones por demora."""

from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent


def intervalo(x):
    # Remuestreo de meses completos, misma ponderación por evento.
    mes = x.groupby(x.index // 100).agg(["sum", "size"]).to_numpy()
    r = np.random.default_rng(45).integers(len(mes), size=(10000, len(mes)))
    v = mes[r].sum(axis=1)
    return np.quantile(v[:, 0] / v[:, 1], [0.025, 0.975])


def stress(x):
    for (par, cal, grupo), g in x.groupby(["par", "cal", "grupo"]):
        z = g.pivot(index="sesion", columns="modo", values="cambio")[
            ["estricto", "mas1", "mas2", "mas5"]
        ]
        w = z.dropna()
        for offset in [0, 0.1, 0.5, 1.0]:
            ok = w.gt(offset * (0.01 if par == "USDJPY" else 0.0001))
            p = ok.mean(axis=1)
            v = 1.8 * p - 1
            l, h = intervalo(v)
            yield dict(
                par=par,
                cal=cal,
                grupo=grupo,
                pips=offset,
                n=len(v),
                faltan=len(z) - len(w),
                acierto=p.mean(),
                ev70=1.7 * p.mean() - 1,
                ev80=v.mean(),
                ev90=1.9 * p.mean() - 1,
                p025=l,
                p975=h,
                peor=1.8 * ok.all(axis=1).mean() - 1,
                faltan_pierden=(v.sum() + len(v) - len(z)) / len(z),
            )


def crudo(x):
    for (reloj, tramo), g in x.groupby(["reloj", "tramo"]):
        for corte, y in [("todo", g), ("desde23", g[g.sesion >= 20230101])]:
            v = y.set_index("sesion").delta.dropna()
            l, h = intervalo(v)
            yield dict(
                reloj=reloj,
                tramo=tramo,
                corte=corte,
                n=len(v),
                sin_par=len(y) - len(v),
                delta=v.mean(),
                p025=l,
                p975=h,
            )


if __name__ == "__main__":
    pd.DataFrame(stress(pd.read_csv(D / "FX_OPS45.csv.gz"))).to_csv(
        D / "ESTRES45.csv", index=False, float_format="%.6f"
    )
    pd.DataFrame(crudo(pd.read_csv(D / "PARES45.csv"))).to_csv(
        D / "CALENDARIO45.csv", index=False, float_format="%.6f"
    )
