"""K68: ajusta — mismas matrices que medir.py. Mirada posterior de TODOS_A_LA_VEZ: cuántas clases, aviso, plazo, clase operada, y por año. Uso: indagar.py MATRICES GOLPES -> INDAGAR.csv"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ)]
import medir as Y
B = Y.B


def grupos(D, tipos, clases, vent):
    """Primer momento de la sesión con golpes en `clases` clases dentro de `vent` minutos: una fila por mercado golpeado."""
    P = []
    for s in D:
        for t in tipos:
            j = getattr(D[s], t); i = np.flatnonzero(j >= 0); P.append(pd.DataFrame(dict(s=s, i=i, j=j[i], g=D[s].g[i, j[i]], ses=D[s].M.ses[i], c=Y.CLASE[s])))
    A = pd.concat(P).sort_values(["ses", "j"], kind="stable"); R = []
    for _, x in A.groupby("ses"):
        for r in x.itertuples():
            w = x[(x.j <= r.j) & (x.j >= r.j - vent)]
            if w.c.nunique() >= clases: R.append(w.drop_duplicates("s", keep="last").assign(t=r.j)); break
    return pd.concat(R)


def op(D, R, plazo):
    F = []
    for s, x in R.groupby("s"): e = x.t.to_numpy() + B.M0 + 1; q = e < 900; F.append(B.operar(D[s].M, x.i.to_numpy()[q], e[q], np.minimum(e + plazo, 955)[q], x.g.to_numpy()[q], 1.0, 1))
    return pd.concat(F, ignore_index=True)


if __name__ == "__main__":
    D = Y.cargar(*map(Path, sys.argv[1:3])); F = []; base = None
    for tn, tipos in (("sin aviso", ("sin",)), ("en horario", ("con",)), ("cualquiera", ("sin", "con"))):
        for c in (2, 3, 4):
            for v in (10, 30):
                R = grupos(D, tipos, c, v)
                for p in (60, 180, 400):
                    T = op(D, R, p); r = B.medir(T); F.append(dict(golpe=tn, clases=c, ventana=v, plazo=p, **{a: r.get(a, np.nan) for a in ("n", "dias", "bruto", "t_b", "costo", "neto", "t_n", "pre18", "de18", "de20", "merc")}))
                    if (tn, c, v, p) == ("sin aviso", 3, 10, 180): base = T
    F = pd.DataFrame(F); F.round(4).to_csv(AQ / "INDAGAR.csv", index=False); print(B.tabla(F.to_dict("records"))); T = base; T["neto"] = T.bruto - T.costo; T["c"] = T.sym.map(Y.CLASE); print(T.groupby("c").agg(n=("neto", "size"), neto=("neto", "mean")).T.round(3)); print(T.groupby(T.fecha // 10000).agg(d=("fecha", "nunique"), neto=("neto", "mean")).T.round(2).to_string())
    x = T.groupby("fecha").neto.sum().sort_values(); print("total", round(x.sum(), 1), "sin 5 mejores días", round(x[:-5].sum(), 1), list(x.index[-5:]), "sin 5 peores", round(x[5:].sum(), 1))
