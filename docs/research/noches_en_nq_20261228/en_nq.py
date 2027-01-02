"""K68: excluye — la sesión del empalme y la siguiente. Las ocho reglas nocturnas congeladas: cada noche con aviso, el índice donde avisa contra NQ la misma noche y a las mismas horas; y la cuenta al lado de ORB_NQ; sólo DESC.
RECORRIDO: el peor momento sale de `dolares`, con las velas entre la entrada y la salida. Uso: en_nq.py CARPETA_GRUPO CARPETA_LOCAL"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / x) for x in ("desarmar_o_20261228", "grupo_rupturas_20261228")]
from piezas import EPOCAS, m_t, mercado  # noqa: E402
from acompanada import dolares  # noqa: E402
from grupo import cuenta, resumen  # noqa: E402

from edgelab.sdk import fichas as FI  # noqa: E402

REGLAS = json.loads((AQUI.parent / "avisos_nocturnos_rep_holdout_20261227/FICHAS.json").read_text(encoding="utf-8")); SALE = {"3:00": 180, "9:30": 570, "15:55": 955}; INDICES = ("ES", "NQ", "YM", "RTY")


def indice(s):
    """Neto de cada noche por salida y qué reglas avisan. Las señales salen del motor de fichas, sin tocarlas."""
    M, _, ok, a, c = mercado(s, 20060101); e = M.primera(M.O, -355, 10); D = pd.DataFrame({h: (M.primera(M.O, m, 5) - e) / a - c for h, m in SALE.items()} | dict(e=e, a=a, costo=c, i=np.arange(len(M.ses))), index=M.ses)
    for n, f in REGLAS.items(): o = FI.operar(M, f); D[n] = np.isin(M.ses, o[o.clase == "EVENTO"].fecha)
    return s, D[ok & np.isfinite(D["9:30"].to_numpy())]


def por_noche(d, f):
    """Media por noche en cada época y en total, con su t."""
    g = pd.Series(np.asarray(d)).groupby(np.asarray(f)).mean().dropna(); r = dict(noches=len(g), dif=m_t(g)[0], t=m_t(g)[1])
    for e, (a, b) in EPOCAS.items():
        q = g[(g.index >= a) & (g.index < b)]
        if len(q) > 15: r |= {f"dif_{e}": m_t(q)[0], f"t_{e}": m_t(q)[1]}
    return r


def main(D, local):
    with Pool(4) as p: X = dict(p.map(indice, INDICES, chunksize=1))
    N, R = X["NQ"], list(REGLAS); F = []; print({s: x[R].sum().to_dict() for s, x in X.items()})
    P = pd.concat([x.join(N[[*SALE, "costo"]], rsuffix="_nq", how="inner").assign(otro=s) for s, x in X.items() if s != "NQ"]).rename_axis("fecha").reset_index(); al = P[R].any(axis=1).to_numpy()
    for h in SALE:
        d = P[f"{h}_nq"] - P[h]; F += [dict(que="las ocho", contra="los tres", sale=h, en_otro=P[h][al].mean(), en_nq=P[f"{h}_nq"][al].mean(), **por_noche(d[al], P.fecha[al])), dict(que="sin aviso", contra="los tres", sale=h, en_otro=P[h][~al].mean(), en_nq=P[f"{h}_nq"][~al].mean(), **por_noche(d[~al], P.fecha[~al]))]
        for s in ("ES", "YM", "RTY"): k = al & (P.otro == s).to_numpy(); F.append(dict(que="las ocho", contra=s, sale=h, en_otro=P[h][k].mean(), en_nq=P[f"{h}_nq"][k].mean(), **por_noche(d[k], P.fecha[k])))
        for n in R: k = P[n].to_numpy(); F.append(dict(que=n, contra="los tres", sale=h, en_otro=P[h][k].mean(), en_nq=P[f"{h}_nq"][k].mean(), **por_noche(d[k], P.fecha[k])))
    for et, k in (("las ocho", al), ("sin aviso", ~al)):          # sin costo: lo que NQ sube de más, y lo que es sólo pagar menos
        c = P.costo - P.costo_nq; F += [dict(que=f"{et}, sin costo", contra="los tres", sale=h, **por_noche((P[f"{h}_nq"] - P[h] - c)[k], P.fecha[k])) for h in SALE] + [dict(que=f"{et}, sólo costo", contra="los tres", sale="", **por_noche(c[k], P.fecha[k]))]
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "EN_NQ.csv", index=False); print(F.round(3).to_string())
    av = N[R].any(axis=1); o = pd.read_pickle(Path(local) / "PIEZAS.pkl").O.reindex(N.index) == 1; G = []; qs = {"avisa alguna": av, "O": o, "alguna u O": av | o, "ni aviso ni O": ~(av | o)}; print("noches con aviso y O a la vez", int((av & o).sum()), "de", int(av.sum()), "y", int(o.sum()))
    for n, k in qs.items(): G += [dict(que=n, sale=h, neto=N[h][k].mean(), **{a.replace("dif", "neto") if a != "dif" else "neto_": b for a, b in por_noche(N[h][k], N.index[k]).items()}) for h in SALE]
    G = pd.DataFrame(G).drop(columns="neto_"); G.round(4).to_csv(AQUI / "NOCHES_NQ.csv", index=False); print("NQ, neto por noche"); print(G.round(3).to_string())
    M = mercado("NQ", 20060101)[0]; B = pd.read_pickle(D / "GRUPO.pkl")["ORB_NQ"]; ses = B[0]; Q = []; malo = (B[1] < 0) & (ses >= 20180101); col = lambda m, t: M.col(m) + np.isfinite(M.O[:, M.col(m):M.col(m + t) + 1]).argmax(1); en = col(-355, 10)
    def fila(n, h, u, w):
        k3 = cuenta(u, w, ses, .3); return dict(que=n, sale=h, **resumen(u, ses), **cuenta(u, w, ses), neto_30=k3["cuenta_mitad"], pierde_30=k3["pierde"])
    Q.append(fila("ORB_NQ sola", "", B[1], B[2]))
    for h, m in SALE.items():
        y = col(m, 5)
        for n, k in list(qs.items())[:3]:
            z = N[k & np.isfinite(N[h])]; i = z.i.to_numpy(int); x = pd.DataFrame(dict(i=i, m0=en[i], y0=y[i], lado=1.0, e=z.e.to_numpy(), a=z.a.to_numpy(), b=(z[h] + z.costo).to_numpy())); u, w = (pd.Series(v, index=z.index).reindex(ses, fill_value=0.0).to_numpy() for v in dolares(M, x, "MNQ", 2)); Q += [fila(f"{n}, sola", h, u, -w), fila(f"ORB_NQ + {n}", h, B[1] + u, B[2] - w) | dict(dia_malo_orb=u[malo].mean())]
    Q = pd.DataFrame(Q); Q.round(3).to_csv(AQUI / "CUENTA.csv", index=False); print(Q.round(2).to_string())


if __name__ == "__main__": main(Path(sys.argv[1]), sys.argv[2])
