"""K68: excluye — operaciones DESC ya limpias. Cuánto queda de R y Z si se entra y se sale tarde (Yahoo demora 10 minutos). Sólo DESC desde 2020. Uso: tarde_rz.py CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import senales as S


def main(local):
    M = S.cargar_con_pasado("NQ", ("DESC",)); fila = pd.Series(np.arange(len(M.ses)), M.ses); F = []
    for k in "RZ":
        o = pd.read_pickle(local / f"{k}_NQ.pkl"); o = o[o.fecha >= 20200101]; m, y = (t.dt.hour * 60 + t.dt.minute - 1 for t in (o.t_in, o.t_out)); i = fila[o.fecha].to_numpy(); px = lambda j: np.array([M.primera(M.O, int(min(a, 959)), 5)[b] for a, b in zip(j, i)])
        for d, dy in ((0, 0), (1, 1), (11, 0), (11, 11), (30, 0)):
            va = (m + d < y).to_numpy(); e = o.precio.to_numpy() if d == 0 else px(m + d); s = o.precio.to_numpy() + o.lado.to_numpy() * o.bruto.to_numpy() if k == "Z" or dy == 0 else px(y + dy); g = (o.lado.to_numpy() * (s - e) * 2 * 28402.75 / o.precio.to_numpy() - 3.955)[va]; F.append(dict(regla=k, entra_tarde=d, sale_tarde=dy if k == "R" else 0, ops=len(g), usd=round(g.mean(), 1), total=round(g.sum()), t=round(g.mean() / g.std() * len(g) ** .5, 2)))
    F = pd.DataFrame(F); F.to_csv(Path(__file__).parent / "TARDE_RZ.csv", index=False); print(F.to_string())


if __name__ == "__main__": main(Path(sys.argv[1]))
