"""K68: excluye — la sesión del empalme y la siguiente. Cierre de IDEAS.md: la pieza más simple (comprar todas las noches) contra O, neta de costo, por época, por año, sin las mejores noches y en la cuenta al lado de ORB_NQ; sólo DESC.
RECORRIDO: el peor momento sale de `dolares`, con las velas entre la entrada y la salida. Uso: base.py CARPETA_GRUPO CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI), str(AQUI.parent / "grupo_rupturas_20261228")]
from piezas import EPOCAS, S, m_t, mercado  # noqa: E402
from acompanada import dolares  # noqa: E402
from grupo import cuenta, resumen  # noqa: E402

MICRO = dict(NQ=("MNQ", 2), ES=("MES", 5), YM=("MYM", .5), RTY=("M2K", 5))


def noches(s, sale):
    """Una compra por noche, 18:05 a `sale`, en rangos medios."""
    M, _, ok, a, c = mercado(s, 20060101); en, fin = M.primera(M.O, -355, 10), M.primera(M.O, sale, 5); j = lambda m, t: M.col(m) + np.isfinite(M.O[:, M.col(m):M.col(m + t) + 1]).argmax(1); k = ok & np.isfinite(en + fin)
    return M, pd.DataFrame(dict(fecha=M.ses, i=np.arange(len(M.ses)), m0=j(-355, 10), y0=j(sale, 5), lado=1.0, e=en, a=a, b=(fin - en) / a, costo=c))[k].reset_index(drop=True)


def main(D, local):
    con = pd.read_pickle(Path(local) / "PIEZAS.pkl").O; G = pd.read_pickle(D / "GRUPO.pkl"); ses, orb = G["ORB_NQ"][0], G["ORB_NQ"][1:]; F, U, An = [], {}, {}
    for s in MICRO:
        for et, sale in (("a 3:00", 180), ("a 9:30", 570)):
            M, x = noches(s, sale); o = con.reindex(x.fecha).to_numpy() == 1; d = (x.b - x.costo).to_numpy(); f = x.fecha.to_numpy()
            for q, w in (("todas las noches", np.ones(len(x), bool)), ("noches con O", o)):
                r = dict(mercado=s, sale=et, que=q)
                for e, (a, b) in EPOCAS.items():
                    k = w & (f >= a) & (f < b)
                    if k.sum() > 40: r |= {f"n_{e}": int(k.sum()), f"neto_{e}": m_t(d[k])[0], f"t_{e}": m_t(d[k])[1]}
                z = d[w]; r |= dict(neto=z.mean(), t=m_t(z)[1], sin_10=np.sort(z)[:-10].mean(), doble_costo=(d - x.costo.to_numpy())[w].mean()); F.append(r)
                if s == "NQ": u, p = dolares(M, x[w].reset_index(drop=True), *MICRO[s]); h = lambda v: pd.Series(v).groupby(f[w]).sum().reindex(ses, fill_value=0.0).to_numpy(); U[f"NQ {q} {et}"] = (h(u), -h(p)); An[f"{q} {et}"] = pd.Series(z).groupby(f[w] // 10000).mean()
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "4_BASE.csv", index=False); print(F.round(3).to_string()); An = pd.DataFrame(An); An.round(4).to_csv(AQUI / "4_ANIOS.csv"); print(An.round(3).to_string()); Q = []; malo = (orb[0] < 0) & (ses >= 20180101)
    for n, v in {"nada más": (0.0, 0.0), **U}.items():
        for j, (a, b) in (("solo", v), ("con ORB_NQ", (orb[0] + v[0], orb[1] + v[1]))):
            if np.ndim(a) == 0: continue
            k = cuenta(a, b, ses, .3); Q.append(dict(que=n, junto=j, **resumen(a, ses), **cuenta(a, b, ses), neto_30=k["cuenta_mitad"], pierde_30=k["pierde"], dia_malo_orb=np.nan if np.ndim(v[0]) == 0 else v[0][malo].mean()))
    Q = pd.DataFrame(Q); Q.round(3).to_csv(AQUI / "4_CUENTA.csv", index=False); print(Q.round(2).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]), sys.argv[2])
