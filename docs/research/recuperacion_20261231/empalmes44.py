"""K68: excluir ventanas de posible empalme sobre liquidaciones DESC ya guardadas."""

from riesgo44 import D, dias, pd
from edgelab.metasimu.roll_nt8 import CALENDARIO
import numpy as np


def ventana(m, s):
    meses, (i, j) = CALENDARIO[m]
    return np.isin((s // 100) % 100, meses) & (s % 100 >= i) & (s % 100 <= j)


def medir(z):
    return dict(
        n=len(z),
        base=z.base.mean(),
        antes=z.loc[:20221231].base.mean(),
        despues=z.loc[20230101:].base.mean(),
        adverso=z.adverso.mean(),
        total=z.adverso.sum(),
        sin5=z.adverso.sum() - z.adverso.nlargest(5).sum(),
    )


def main():
    x = pd.read_csv(D / "YEN_OPS44.csv.gz").set_index("sesion")
    canasta = dias()["con_orb", "historico"].index
    v = x[~ventana("6J", x.index)]
    rows = []
    for f, g in v.groupby("fila"):
        for nombre, y in [("todas", g), ("comunes", g[g.index.isin(canasta)])]:
            rows.append(dict(fila=f, muestra=nombre, **medir(y)))
    pd.DataFrame(rows).to_csv(D / "YEN_K68.csv", index=False, float_format="%.6f")
    precios = (
        pd.read_csv(D / "MATRIZ44.csv")
        .query("situacion=='recalculada'")
        .set_index("fila")
    )
    ops = pd.read_parquet(D / "SESIONES44.parquet")
    out = []
    for f, g in ops.groupby("fila"):
        m = precios.loc[f, "mercado"]
        z = g[~ventana(m, g.sesion)].set_index("sesion")
        net = z.bruto - z.costo
        out.append(
            dict(
                fila=f,
                mercado=m,
                n=len(z),
                base=net.mean(),
                antes=net.loc[:20221231].mean(),
                despues=net.loc[20230101:].mean(),
                doble=(net - z.costo).mean(),
            )
        )
    pd.DataFrame(out).to_csv(D / "MATRIZ_K68.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
