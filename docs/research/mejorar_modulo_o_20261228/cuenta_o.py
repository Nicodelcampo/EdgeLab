"""K68: excluye — operaciones sin empalmes. Parte 4 de IDEAS.md: O con stop o con salida a las 8:25 al lado de ORB_NQ y de T+R+Z en la cuenta; sólo DESC. Uso: cuenta_o.py CARPETA_GRUPO CARPETA_MODULOS"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "grupo_rupturas_20261228")]
from acompanada import dolares  # noqa: E402
from grupo import cuenta, resumen, tablas  # noqa: E402

from edgelab.sdk import variantes as V  # noqa: E402


def main(D, todas):
    M, x = next((M, x) for n, s, M, x in tablas(todas) if n == "O"); x = V.preparar(M, x, nombre="O"); x = x[x.y0 > 900].reset_index(drop=True); f = x.fecha.to_numpy(); G = pd.read_pickle(D / "GRUPO.pkl"); ses = G["T"][0]; z = lambda v: pd.Series(v).groupby(f).sum().reindex(ses, fill_value=0.0).to_numpy(); F = []; U = {}; add = lambda u, v: (u[0] + v[0], u[1] + v[1])
    for n, st, re in (("O como está", 0, 0), ("O, stop 0,8", .8, 0), ("O, stop 0,6", .6, 0), ("O, stop 0,4", .4, 0), ("O, sale 8:25", 0, 865), ("O, stop 0,6 y sale 8:25", .6, 865)):
        y = x.assign(b=V.con_salidas(M, x, [(st, 0, re)], 930)[:, 0], y0=x.m0 + re if re else x.y0); u, p = dolares(M, y, "MNQ", 2)
        if st: tope = st * y.a.to_numpy() * 2 * M.ultimo(960)[np.isfinite(M.ultimo(960)) & M.pedidas()][-1] / y.e.to_numpy(); p = np.minimum(p, np.maximum(tope + 3, -u))          # con stop no se pierde más que el stop o el hueco
        U[n] = (z(u), -z(p))
    for et, base in (("solo", None), ("ORB_NQ", G["ORB_NQ"][1:]), ("T+R+Z", G["T+R+Z"][1:])):
        for n, v in ([] if base is None else [("nada más", (0.0, 0.0))]) + list(U.items()):
            a, b = v if base is None else add(base, v); k = cuenta(a, b, ses, .3); F.append(dict(junto_a=et, que=n, **resumen(a, ses), **cuenta(a, b, ses), neto_30=k["cuenta_mitad"], pierde_30=k["pierde"]))
    F = pd.DataFrame(F); F.round(3).to_csv(AQUI / "CUENTA.csv", index=False); print(F.round(2).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]), Path(sys.argv[2]))
