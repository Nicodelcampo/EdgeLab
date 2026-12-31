"""Simulación pareada a riesgo de cola equivalente en calibración, sólo DESC."""

from pathlib import Path
import sys, math
import pandas as pd

D = Path(__file__).resolve().parent
BASE = D.parent / "patas_y_binarias_20261231"
sys.path[:0] = [str(D.parents[2]), str(D.parent / "regimen_nocturno_20261230")]
from edgelab.holdout import a5_bloque
from gestion40 import retiros


def dias():
    ruta = BASE / "DIAS42.csv.gz"
    if any(
        a5_bloque(s) != "DESC"
        for s in pd.read_csv(ruta, usecols=["praga"]).praga.unique()
    ):
        raise ValueError("Fuera de DESC")
    a = pd.read_csv(ruta, dtype={"oro": str}).query("base=='espera' and oro=='1554'")
    grupos = {
        (modo, caso): g.set_index("praga")[["neto", "piso"]].sort_index()
        for (modo, caso), g in a.groupby(["modo", "caso"])
    }
    idx = grupos["referencia", "historico"].index
    if (
        not idx.is_unique
        or len(grupos) != 4
        or any(not x.index.equals(idx) or x.isna().any().any() for x in grupos.values())
    ):
        raise ValueError("Sesiones incompletas")
    return grupos


def cola(x):
    return -x.piso.nsmallest(math.ceil(len(x) * 0.05)).mean()


def comparar():
    g = dias()
    riesgo = {m: cola(x.loc[:20221231]) for (m, c), x in g.items() if c == "historico"}
    for (m, c), x in g.items():
        for tipo, k in [
            ("original", 1.0),
            ("igualado", min(riesgo.values()) / riesgo[m]),
        ]:
            y = x.loc[20230101:] * k
            for r in retiros(y):
                yield dict(
                    modo=m,
                    caso=c,
                    tipo=tipo,
                    k=k,
                    calibracion=riesgo[m] * k,
                    dias=len(y),
                    cola=cola(y),
                    peor=y.piso.min(),
                    neto=y.neto.sum(),
                    **r,
                )


if __name__ == "__main__":
    pd.DataFrame(comparar()).to_csv(
        D / "RIESGO44.csv", index=False, float_format="%.8f"
    )
