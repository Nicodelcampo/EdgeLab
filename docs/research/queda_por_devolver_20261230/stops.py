"""K68: ajusta — matrices de base.py; entra 09:31 y sale 15:55. Cuánto cuesta un stop de 2, 1 o 0,5 rangos a las cuatro que devuelven, y cuánto queda sin los diez mejores días. Uso: stops.py MATRICES, después de medir.py. Sólo DESC."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import salida  # noqa: E402
B = salida.B


def principal(d):
    A = pd.read_pickle(d / "queda.pkl"); F = []; K = {s: B.Mkt(s, d) for s in A.sym.unique()}
    for st in (50., 2., 1., .5):
        L = []
        for s, x in A.groupby("sym"): T = B.operar(K[s], np.searchsorted(K[s].ses, x.fecha.to_numpy()), np.full(len(x), 571), np.full(len(x), 955), x.lado.to_numpy(), st); L.append(T.assign(fam=x.fam.to_numpy()[T.index]))
        T = pd.concat(L); T["neto"] = T.bruto - T.costo
        for f, y in T.groupby("fam"): z = y.groupby("fecha").neto.sum().nlargest(10).index; F.append(dict(familia=f, stop="sin stop" if st == 50 else st, ops=len(y), neto=y.neto.mean(), t=B.t_dia(y.neto, y.fecha), neto_sin_10_dias=y.neto[~y.fecha.isin(z)].mean()))
    F = pd.DataFrame(F).round(4); F.to_csv(AQ / "TABLA_STOPS.csv", index=False); print(F.to_string())


if __name__ == "__main__": principal(Path(sys.argv[1]))
