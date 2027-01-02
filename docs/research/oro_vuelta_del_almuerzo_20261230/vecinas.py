"""K68: ajusta — matrices de base.py. Segunda mirada a ALMUERZO: otras horas, plata y cobre, umbral y mirada, y parecido con seguir la noche. Uso: vecinas.py MATRICES. Sólo DESC."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import medir as D  # noqa: E402
from edgelab.sdk import causa as K, senales as S  # noqa: E402
from edgelab.sdk.tanda import exigir_subido, minuto_utc  # noqa: E402


def fila(M, hora="05:30", atras=120, k=.1, lado=None):
    v = minuto_utc(M.ses, hora); w, e = D.sigue(M, v - atras, v, k); w = w if lado is None else lado(w); n = np.arange(len(M.ses)); o = D.B.operar(M, n, e, np.full(len(n), S.minuto("08:15")), w, .5); z = (o.bruto - o.costo)[o.fecha >= 20200101]
    return dict(ops=len(o), bruto=o.bruto.mean(), t_bruto=K.t(o.bruto), neto=(o.bruto - o.costo).mean(), neto_2020=z.mean(), t_2020=K.t(z), sin_10=z.sort_values().iloc[:-10].mean())


if __name__ == "__main__":
    exigir_subido(AQ); d = Path(sys.argv[1]); X = {s: D.B.Mkt(s, d) for s in ("GC", "SI", "HG")}; M = X["GC"]; F = []
    for h in ("03:00", "03:30", "04:00", "04:30", "05:00", "05:30", "06:00", "06:30", "07:00"): F.append(dict(que=f"hora {h}", **fila(M, h)))
    for s in ("SI", "HG"): F.append(dict(que=f"mercado {s}", **fila(X[s])))
    for k in (.05, .15, .2, .25): F.append(dict(que=f"umbral {k}", **fila(M, k=k)))
    for a in (60, 90, 150, 180): F.append(dict(que=f"mirada {a}", **fila(M, atras=a)))
    v = minuto_utc(M.ses, "05:30"); noche = np.sign(D.en(M, v) - np.asarray(M.p(S.minuto("18:06")), float))
    for q, n in ((1, "noche del mismo lado"), (-1, "noche del otro lado")): F.append(dict(que=n, **fila(M, lado=lambda w: np.where(w * noche == q, w, 0.))))
    T = pd.DataFrame(F).round(4); T.to_csv(AQ / "VECINAS.csv", index=False); print(T.to_string(index=False))
