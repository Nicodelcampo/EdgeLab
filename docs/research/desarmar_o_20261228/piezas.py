"""K68: excluye — la sesión del empalme y la siguiente; las medias van sobre precios sin escalones. Paso 1 de IDEAS.md: de qué está hecha la ganancia de O y qué aporta cada condición con las otras fijas; sólo DESC. Uso: piezas.py CARPETA_LOCAL"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "estado_o_20261228")]
from estado import S, corrimiento, mercado  # noqa: E402

EPOCAS = dict(e1=(20060101, 20100601), e2=(20100601, 20180101), e3=(20180101, 20990101)); TRAMOS = dict(noche=(-355, 570), hasta_3=(-355, 180), desde_3=(180, 570), dia=(570, 955)); PIEZAS = ("SOBRE", "SUBE", "CALMA", "DOMINGO")


def panel():
    """Una fila por sesión de NQ: resultados brutos por tramo de cada índice, costo y piezas (sí o no, y como número)."""
    X = {}
    for s in ("NQ", "ES", "YM"):
        M, _, ok, a, c = mercado(s, 20060101); d = {f"{s}_{n}": ((M.primera(M.O, y, 5) - M.primera(M.O, x, 10)) / a) for n, (x, y) in TRAMOS.items()} | {f"{s}_costo": c}
        if s == "NQ":
            p = pd.Series(M.ultimo(960) - corrimiento(M)); m = p.rolling(20).mean(); h, l = M.rango(S.M0, 1019); T = pd.Series(h - l); r = (T / T.shift(1).rolling(20).mean()).shift(1); z = dict(dist=(p - m) / a, pend=(m - m.shift(6)) / a, rango=r); z = {k: np.asarray(v, float) for k, v in z.items()}; d |= {k: M.previo(v) for k, v in z.items()} | {f"{k}_p": M.previo(S._rango_previo(v)) for k, v in z.items()}
            d |= dict(SOBRE=np.where(np.isfinite(d["dist"]), d["dist"] > 0, np.nan), SUBE=np.where(np.isfinite(d["pend"]), d["pend"] > 0, np.nan), CALMA=np.where(np.isfinite(d["rango"]), d["rango"] <= 1.5, np.nan), DOMINGO=(pd.to_datetime(M.ses.astype(str)).dayofweek == 0).astype(float))
        X[s] = pd.DataFrame(d, index=M.ses)[ok]
    P = X["NQ"].join(X["ES"]).join(X["YM"]).dropna(subset=["NQ_noche", *PIEZAS]); g = lambda t: P[[f"ES_{t}", f"YM_{t}"]].mean(axis=1)
    for t in TRAMOS: P[f"mercado_{t}"] = g(t); P[f"propio_{t}"] = P[f"NQ_{t}"] - P[f"mercado_{t}"]
    P["O"] = ((P.SOBRE == 1) & (P.SUBE == 1) & (P.CALMA == 1) & (P.DOMINGO == 0)).astype(float); return P


def regresion(y, X):
    """Coeficientes y t robustos a varianza desigual (una fila por día)."""
    k = np.isfinite(y) & np.isfinite(X).all(1); y, X = y[k], np.c_[np.ones(k.sum()), X[k]]; I = np.linalg.pinv(X.T @ X); b = I @ X.T @ y; u = (y - X @ b)[:, None] * X; return b, b / np.sqrt(np.maximum(np.diag(I @ (u.T @ u) @ I), 1e-18))


def en(P, e): a, b = EPOCAS[e]; return P[(P.index >= a) & (P.index < b)]


def m_t(y): y = y[np.isfinite(y)]; return y.mean(), y.mean() / y.std() * len(y) ** .5


def main(local):
    P = panel(); P.to_pickle(Path(local) / "PIEZAS.pkl"); print({e: (len(en(P, e)), int(en(P, e).O.sum())) for e in EPOCAS}); F = []
    for t in TRAMOS:
        for q in ("NQ", "mercado", "propio"):
            f = dict(que=q, tramo=t)
            for e in EPOCAS: z = en(P, e); y = z[f"{q}_{t}"]; f |= dict(zip((f"todas_{e}", f"t_todas_{e}", f"O_{e}", f"t_O_{e}", f"resto_{e}"), (*m_t(y), *m_t(y[z.O == 1]), y[z.O == 0].mean())))
            F.append(f)
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "1_GANANCIA.csv", index=False); print("De qué está hecha la ganancia, bruto"); print(F.round(3).to_string())
    y = P[(P.O == 1) & (P.index >= 20180101)].NQ_noche; o = np.sort(y)[::-1]; r = P[(P.O == 0) & (P.index >= 20180101)].NQ_noche; print("forma con O:", dict(acierta=(y > 0).mean().round(3), gana=y[y > 0].mean().round(3), pierde=y[y < 0].mean().round(3), desvio=y.std().round(3), top10=(o[:10].sum() / y.sum()).round(2), mediana=y.median().round(3)), "| sin O:", dict(acierta=(r > 0).mean().round(3), gana=r[r > 0].mean().round(3), pierde=r[r < 0].mean().round(3), desvio=r.std().round(3), mediana=r.median().round(3)))
    A = []; pares = list(combinations(PIEZAS[:3], 2)); base = P[list(PIEZAS)] - P[list(PIEZAS)].mean(); X = pd.concat([base, *(pd.Series(base[a] * base[b], name=f"{a} × {b}") for a, b in pares)], axis=1)
    for q in ("NQ_noche", "mercado_noche", "propio_noche", "NQ_dia"):
        k = [(P.index > 0)] + [(P.index >= a) & (P.index < b) for a, b in EPOCAS.values()]; R = [regresion(P[q].to_numpy()[z], X.to_numpy()[z]) for z in k]
        for j, n in enumerate(X.columns): A.append(dict(resultado=q, pieza=n, efecto=R[0][0][j + 1], t=R[0][1][j + 1], **{f"{v}_{e}": R[i + 1][w][j + 1] for i, e in enumerate(EPOCAS) for w, v in enumerate(("ef", "t"))}))
    A = pd.DataFrame(A); s = np.sign(A[["ef_e1", "ef_e2", "ef_e3"]]); A["sirve"] = (s.abs().sum(axis=1) == 3) & (s.sum(axis=1).abs() == 3) & (A.t.abs() >= 2.5); A["de_epoca"] = ~A.sirve & (A.t_e3.abs() >= 3); A.round(4).to_csv(AQUI / "1_CONDICIONES.csv", index=False); print("Cada condición con las otras fijas"); print(A.round(3).to_string())
    G = []
    for n in ("dist", "pend", "rango"):
        q = np.ceil(P[f"{n}_p"].clip(1e-6, 1) * 5)
        for e in EPOCAS: z = en(P, e); v = q.reindex(z.index); G += [dict(pieza=n, epoca=e, escalon=int(j), n=len(y), NQ=y.NQ_noche.mean(), t=m_t(y.NQ_noche)[1], mercado=y.mercado_noche.mean(), propio=y.propio_noche.mean()) for j, y in z.groupby(v)]
    G = pd.DataFrame(G); G.round(4).to_csv(AQUI / "1_ESCALONES.csv", index=False); print("Escalones de menor a mayor, NQ de noche"); print(G.pivot_table(index=["pieza", "epoca"], columns="escalon", values=["NQ", "t"]).round(3).to_string())
    C = P.assign(celda=P.SOBRE.astype(int).astype(str) + P.SUBE.astype(int).astype(str) + P.CALMA.astype(int).astype(str)).groupby("celda"); print("celdas sobre/sube/calma"); print(pd.concat({e: en(P, e).groupby(C.ngroup().map(dict(enumerate(C.groups))).reindex(en(P, e).index)).NQ_noche.agg(["count", "mean"]) for e in EPOCAS}, axis=1).round(3).to_string())


if __name__ == "__main__": main(sys.argv[1])
