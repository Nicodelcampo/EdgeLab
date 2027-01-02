"""K68: excluye — operaciones sin empalmes. Parte 3 de IDEAS.md: stop, objetivo, hora de salida y de entrada del módulo O en NQ, elegidos dejando un año afuera; sólo DESC. Uso: salidas_o.py CARPETA_MODULOS"""
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "grupo_rupturas_20261228")]
from grupo import linea, tablas  # noqa: E402

from edgelab.sdk import variantes as V  # noqa: E402

EJES = ((0, .8, .6, .4, .25), (0, 1.0, .5), (0, 865, 660, 540))          # 0 = la salida de la regla (9:30); 8:25, 5:00 y 3:00 desde las 18:00


def main(todas):
    M, x = next((M, x) for n, s, M, x in tablas(todas) if n == "O"); x = V.preparar(M, x, nombre="O"); x = x[x.y0 > 900].reset_index(drop=True); L = list(product(*EJES)); pos = {v: k for k, v in enumerate(L)}; ve = []
    for v in L:
        q = [pos[v]]
        for j in range(3):
            k = EJES[j].index(v[j]); q += [pos[(*v[:j], EJES[j][h], *v[j + 1:])] for h in (k - 1, k + 1) if 0 <= h < len(EJES[j])]
        ve.append(q)
    f, c = x.fecha.to_numpy(), x.costo.to_numpy(); print("prueba al azar, t", round(V.prueba_neutra(lambda m, z: V.con_salidas(m, z, [v for v in L if v[2] == 0], 390)), 2)); Z = V.con_salidas(M, x, L, 930) - c[:, None]; F = [dict(stop=v[0], objetivo=v[1], sale=("9:30", "8:25", "5:00", "3:00")[EJES[2].index(v[2])], **linea(Z[:, k], f)) for k, v in enumerate(L)]; F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "SALIDAS.csv", index=False); print(F[(F.objetivo == 0) | (F.t > 3.3)].round(3).to_string()); r, _ = V.elegir_afuera(Z, f, ve); print(L[r["elegida"]], {k: round(float(v), 3) for k, v in r.items()})
    for m in (5, 30, 60): d = V.con_demora(M, x, m) - c; k = np.isfinite(d); print("entra", m, "min después", {q: round(float(v), 3) for q, v in linea(d[k], f[k]).items()})


if __name__ == "__main__": main(Path(sys.argv[1]))
