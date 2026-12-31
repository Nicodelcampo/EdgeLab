"""Atribución ex post de carteras y cotas de pago. Sólo agregados DESC de la 42."""

from pathlib import Path
import sys
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[2]))
from edgelab.holdout import a5_bloque

BASE = D.parent / "patas_y_binarias_20261231"


def cotas(w, ev, media):
    """EV con media fija, payout en [0.50,0.92], dependencia arbitraria."""
    if not (0 <= w <= 1 and 0.50 <= media <= 0.92):
        raise ValueError("Fuera del soporte")
    return ev - min((media - 0.50) * w, (0.92 - media) * (1 - w))


def binarias():
    x = pd.read_csv(BASE / "DEMORAS42.csv")
    x = x.query("demora in ['uniforme','peor'] and pago in [70,80,90]").copy()
    x["piso_ev"] = [cotas(r.acierto, r.ev, r.pago / 100) for r in x.itertuples()]
    x["piso_faltan_pierden"] = (x.piso_ev * x.n - x.faltan) / (x.n + x.faltan)
    return x


def contrastes(x):
    for modo in ("referencia", "con_orb"):
        yield "oro", modo, x[modo, "sin"], x[modo, "1554"]
    for oro in ("sin", "1554"):
        yield "orb", oro, x["referencia", oro], x["con_orb", oro]


def cartera():
    ruta = BASE / "DIAS42.csv.gz"
    if any(
        a5_bloque(s) != "DESC"
        for s in pd.read_csv(ruta, usecols=["praga"]).praga.unique()
    ):
        raise ValueError("Fuera de DESC")
    a = pd.read_csv(ruta, dtype={"oro": str})
    x = (
        a.query("base=='espera' and caso=='historico' and oro!='original'")
        .pivot(index="praga", columns=["modo", "oro"], values="neto")
        .sort_index()
    )
    if x.isna().any().any():
        raise ValueError("Calendarios distintos")
    for pata, contexto, resto, total in contrastes(x):
        d = total - resto
        rojo = resto < -1e-6
        evento = d.abs() > 1e-6
        # Todos los desplazamientos no nulos de cada mes, promediados.
        g = d.groupby(d.index // 100)
        control = ((g.transform("sum") - d) / (g.transform("size") - 1)).fillna(d)
        yield dict(
            pata=pata,
            contexto=contexto,
            dias=len(d),
            activos=evento.sum(),
            negativos=rojo.sum(),
            coincidencias=(rojo & evento).sum(),
            aporte=d.sum(),
            hasta22=d[d.index < 20230101].sum(),
            desde23=d[d.index >= 20230101].sum(),
            sin5=d.sum() - d.nlargest(5).sum(),
            en_rojos=d[rojo].sum(),
            control=control[rojo].sum(),
            rescates=(rojo & (total >= 0)).sum(),
            agrava=(rojo & (d < -1e-6)).sum(),
        )


if __name__ == "__main__":
    pd.DataFrame(cartera()).to_csv(D / "APORTE43.csv", index=False, float_format="%.2f")
    binarias().to_csv(D / "PAGOS43.csv", index=False, float_format="%.8f")
