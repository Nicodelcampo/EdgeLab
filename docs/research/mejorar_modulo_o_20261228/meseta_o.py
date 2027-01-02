"""K68: excluye — la sesión del empalme y la siguiente; las medias van sobre precios sin escalones. ¿O depende de sus parámetros? Media de 10 a 60 días, pendiente contra 3 a 10 días atrás y tres medidas de calma; sólo DESC, no elige nada. Uso: meseta_o.py CARPETA_LOCAL"""
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "grupo_rupturas_20261228")]
from grupo import linea  # noqa: E402

from edgelab.sdk import senales as S  # noqa: E402
from edgelab.sdk.filtros import corrimiento  # noqa: E402


def main(local):
    X = pd.read_pickle(Path(local) / "O_NOCHES.pkl"); F = []
    for s, q in X.groupby("regla"):
        M = S.cargar_con_pasado(s, ("DESC",)); c = pd.Series(M.ultimo(960) - corrimiento(M)); i = q.i.to_numpy(); R = {k: pd.Series(np.subtract(*M.rango(a, b))) for k, a, b in (("sesión", S.M0, 1019), ("contado", 570, 960))}; T = {(k, h): (r <= 1.5 * r.shift(1).rolling(20).mean()).shift(h, fill_value=False) for k, r in R.items() for h in (0, 1)}
        for n, p, (z, t) in product((10, 15, 20, 30, 40, 60), (3, 6, 10), T.items()): m = c.rolling(n).mean(); w = (M.previo(((c > m) & (m > m.shift(p)) & t).to_numpy(float))[i] == 1) & ~q.lunes.to_numpy(); F.append(dict(mercado=s, media=n, pendiente=p, calma=f"{z[0]}, {('hoy', 'ayer')[z[1]]}", **linea(q.d.to_numpy()[w], q.fecha.to_numpy()[w])))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "MESETA.csv", index=False); print(F.groupby(["mercado", "media"])[["ops", "neto", "t", "antes", "t_antes"]].mean().round(3).to_string()); print(F.groupby("mercado").neto.describe().round(3).to_string())


if __name__ == "__main__": main(sys.argv[1])
