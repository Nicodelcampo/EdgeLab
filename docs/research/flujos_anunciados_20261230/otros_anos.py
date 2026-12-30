"""K68: ajusta — matrices de base.py; entra y sale en la misma sesión. La regla 1 (vender el día de una salida a bolsa) en 2008-2018 de DESC. Uso: otros_anos.py MATRICES -> OTROS_ANOS.csv"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import medir as D
from edgelab.sdk import causa as K, flujos_publicos as P, tanda as N
MERCADOS = ("ES", "NQ", "YM", "EMD")


def dias(ses): F = P.salidas_florida(); return -(np.isin(ses, F.fecha[F.tipo.isin((1, 2))]) & (ses < 20190101)).astype(float)


def main():
    dir_ = Path(sys.argv[1]); todo = lambda ses: np.where(ses < 20190101, -1., 0.); L, T = {}, {}; r = lambda s, f: N.Regla(s, f, "09:32", "15:55")
    for s in MERCADOS: M = D.B.Mkt(s, dir_); L[s] = N.correr(M, D.B.operar, r(s, dias))[0].set_index("fecha"); T[s] = N.correr(M, D.B.operar, r(s, todo))[0].set_index("fecha")
    j = lambda X, c: pd.concat({s: x[c] for s, x in X.items()}, axis=1).mean(axis=1); F = []
    for s, x in L.items(): F.append(dict(mercado=s, n=len(x), bruto=x.bruto.mean(), t_bruto=K.t(x.bruto), costo=x.costo.mean(), neto=(x.bruto - x.costo).mean(), t_neto=K.t(x.bruto - x.costo)))
    b, c, t = j(L, "bruto"), j(L, "costo"), j(T, "bruto").sort_index(); w = dias(t.index.to_numpy()); v = t.to_numpy()
    _, p = K.p_corrida(w, np.arange(len(w)), lambda z: float(v[z != 0].mean())); F.append(dict(mercado="los cuatro por día", n=len(b), bruto=b.mean(), t_bruto=K.t(b), costo=c.mean(), neto=(b - c).mean(), t_neto=K.t(b - c), p_causa=p, bruto_dias_sin=v[w == 0].mean()))
    T = pd.DataFrame(F).round(4); T.to_csv(AQ / "OTROS_ANOS.csv", index=False); print(T.to_string())


if __name__ == "__main__": main()
