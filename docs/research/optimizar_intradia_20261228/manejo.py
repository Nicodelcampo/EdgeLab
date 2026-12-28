"""K68: excluye — operaciones base sin empalmes. Familias A (salida) y B (entrada) de IDEAS.md sobre todas las reglas. Uso: manejo.py CARPETA_LOCAL SALIDA_LOCAL"""
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from base import AQUI, tablas  # noqa: E402

from edgelab.sdk import senales as S, variantes as V  # noqa: E402

STOPS, OBJ, RELOJ = (0.0, .60, .40, .25, .15), (0.0, 1.0, .75, .50, .25), (0, 240, 120, 60)
DEMORA, CONFIRMA, VUELVE = (5, 15, 30), (.03, .06, .10, .15), (0.0, .05, .10)
FIN = 955 - S.M0


def grilla_a():
    L_ = [(s, o, r) for s, o, r in product(STOPS, OBJ, RELOJ)] + [(s, o, -1) for s, o in product(STOPS[1:], OBJ)]; pos = {v: k for k, v in enumerate(L_)}; ve = []
    for s, o, r in L_:
        q = {pos[(s, o, r)]}
        for eje, L in ((0, STOPS), (1, OBJ), (2, RELOJ)):
            v = (s, o, r)
            if v[eje] not in L: continue
            k = L.index(v[eje])
            for d in (-1, 1):
                if 0 <= k + d < len(L): w = list(v); w[eje] = L[k + d]; q.add(pos.get(tuple(w), pos[(s, o, r)]))
        ve.append(sorted(q))
    return L_, ve


def entradas(M, x):
    """Familia B, neta: una columna por variante; la 0 es la original."""
    c = x.costo.to_numpy(); K = [("original", 0)] + [("demora", d) for d in DEMORA] + [("confirma", q) for q in CONFIRMA] + [("vuelve", v) for v in VUELVE]
    R = [x.b.to_numpy()] + [V.con_demora(M, x, d) for d in DEMORA] + [V.con_confirmacion(M, x, q) for q in CONFIRMA] + [V.con_vuelta(M, x, v, c, .25, 870 - S.M0, 900 - S.M0, FIN) for v in VUELVE]; ve = [[0]]
    for L, d in ((DEMORA, 1), (CONFIRMA, 1 + len(DEMORA)), (VUELVE, 1 + len(DEMORA) + len(CONFIRMA))): ve += [[d + j for j in (k - 1, k, k + 1) if 0 <= j < len(L)] for k in range(len(L))]
    return K, ve, np.c_[tuple(R)] - c[:, None]


def main():
    G, dif, W = [], {}, {}; g, ve = grilla_a()
    for n, s, M, x in tablas(Path(sys.argv[1])):
        A = V.con_salidas(M, x, g, FIN) - x.costo.to_numpy()[:, None]; K, vb, B = entradas(M, x); W[n] = (x, A, B)
        for fam, Z, vv, nom in (("A", A, ve, g), ("B", B, vb, K)): r, dif[n, fam] = V.elegir_afuera(Z, x.fecha.to_numpy(), vv); G.append(dict(regla=n, familia=fam, variante=str(nom[r["elegida"]])) | r)
    G = pd.DataFrame(G); G.round(4).to_csv(AQUI / "MANEJO_ENTRADA.csv", index=False); pd.to_pickle((W, g, K), Path(sys.argv[2])); pd.set_option("display.width", 260, "display.max_columns", 40); print(G[(G.elegida > 0) | (G.anios_que_cambia > 0)].drop(columns="elegida").round(3).to_string())
    for f in "AB":
        d = pd.concat([v for (n, k), v in dif.items() if k == f]).groupby(level=0).sum(); q = G[G.familia == f]; print(f, "todas juntas, año afuera:", round(d.sum(), 2), "rangos, t", round(d.mean() / d.std() * len(d) ** .5, 2), "| en los años que eligen:", round(q.dentro.sum(), 2), "| antes de 2018:", round(q.previo.sum(), 2))


if __name__ == "__main__": main()
