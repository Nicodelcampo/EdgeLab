"""K68: excluye — operaciones sin empalmes. Revisión del módulo O, la única serie que pasó la vara de `existentes.py`: años, horas, costo, demora y qué hace en la cuenta al lado de T+R+Z; sólo DESC. Sólo totales. Uso: modulo_o.py CARPETA_GRUPO CARPETA_MODULOS"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "grupo_rupturas_20261228")]
from acompanada import dolares  # noqa: E402
from grupo import CORTE, cuenta, linea, resumen, tablas  # noqa: E402

from edgelab.sdk import senales as S, variantes as V  # noqa: E402


def main(D, todas):
    M, x = next((M, x) for n, s, M, x in tablas(todas) if n == "O"); f = x.fecha.to_numpy(); d = (x.b - x.costo).to_numpy(); print(linea(d, f), "bruto", x.b[f >= CORTE].mean().round(4), "costo", x.costo[f >= CORTE].mean().round(4), "acierta", (d[f >= CORTE] > 0).mean().round(3)); print("doble costo", linea((x.b - 2 * x.costo).to_numpy(), f)["neto"].round(4))
    A = pd.DataFrame(dict(a=f // 10000, d=d, l=x.lado, m=(x.m0 + S.M0) // 30 * 30, y=x.y0 + S.M0)); print(A.groupby("a").d.agg(["count", "mean"]).round(3).T.to_string()); q = f >= CORTE; print(A[q].groupby("l").d.agg(["count", "mean"]).round(3)); print(A[q].groupby("m").d.agg(["count", "mean"]).round(3)); print("salida", A[q].y.describe().round(0).to_dict()); s = np.sort(d[q]); print("sin los 10 mejores", s[:-10].mean().round(4))
    for k in (1, 2, 5): print("entrar", k, "min después", linea(V.con_demora(M, x, k) - x.costo.to_numpy(), f)["neto"].round(4))
    G = pd.read_pickle(D / "GRUPO.pkl"); ses = G["T"][0]; u, p = dolares(M, x, "MNQ", 2); z = lambda v: pd.Series(v).groupby(f).sum().reindex(ses, fill_value=0.0).to_numpy(); o = (z(u), -z(p)); tz, orb = G["T+R+Z"][1:], G["ORB_NQ"][1:]; add = lambda *v: tuple(sum(w[j] for w in v) for j in (0, 1)); k2 = tuple(2 * w for w in o); U = {"O": o, "T+R+Z": tz, "T+R+Z + O": add(tz, o), "T+R+Z + 2 O": add(tz, k2), "ORB_NQ": orb, "ORB_NQ + O": add(orb, o), "ORB_NQ + 2 O": add(orb, k2), "T+R+Z + ORB_NQ": add(tz, orb), "T+R+Z + ORB_NQ + O": add(tz, orb, o)}
    Q = pd.DataFrame([dict(que=n, **resumen(a, ses), **cuenta(a, b, ses), **{"neto_30": (c := cuenta(a, b, ses, .3))["cuenta_mitad"], "pierde_30": c["pierde"]}) for n, (a, b) in U.items()]); Q.round(3).to_csv(AQUI / "CUENTA_O.csv", index=False); print(Q.round(2).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]), Path(sys.argv[2]))
