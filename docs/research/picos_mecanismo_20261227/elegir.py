"""Grilla, elección en impares y lectura en pares; umbrales comunes, propios y por activo; controles. Uso: elegir.py <salida de sistema.py>."""
# K68: no aplica — usa operaciones ya calculadas.
import sys, itertools
import numpy as np, pandas as pd
import fenomeno as E
from amplitud import ts
MESES = None


def primera(q): return q.drop_duplicates(["sym", "dia"])


def fila(x, c, meses):
    im = x.dia // 10000 % 2 == 1; d = x.groupby("dia")[c].sum(); rec = x[x.dia >= 20200101]; return dict(ops=len(x), por_mes=len(x) / meses, dias_mes=x.dia.nunique() / meses, neto=x[c].mean(), t=ts(x, c), impar=x[c][im].mean(), t_imp=ts(x[im], c), par=x[c][~im].mean(), t_par=ts(x[~im], c), desde2020=rec[c].mean(), t_2020=ts(rec, c), sharpe=d.sum() / meses * 12 / (np.sqrt((d ** 2).sum() / meses * 12)))


def corte(Q, a, m, p): return Q[(Q.trabp <= a) & (Q.mov >= 1 - m) & (Q.amp >= 1 - p)]


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200); Q = pd.read_parquet(sys.argv[1]).dropna(subset=["n0.5"]).sort_values(["sym", "dia", "h"]); Q = Q[Q.h.between(0, 8)]; c0 = Q.groupby("sym").costo.mean(); BAR = sorted(c0[c0 <= .05].index); print("activos por costo:", BAR); Q = Q[Q.sym.isin(BAR)]; me = (Q.dia // 100).nunique(); print("meses", me); R = []
    for a, m, p in itertools.product((.25, .33, .5), (.5, .33), (.5, .33)):
        x = primera(corte(Q, a, m, p))
        for k in ("0.3", "0.5", "0.75", "9.0"): R.append(dict(trab=a, mov=m, amp=p, stop=k, **fila(x, f"n{k}", me)))
    R = pd.DataFrame(R); R.round(4).to_csv(E.AQ / "SISTEMA.csv", index=False); print(R.sort_values("t_imp", ascending=False).head(12).round(3).to_string(index=False)); print("a favor", (R.neto > 0).mean().round(3), "impar", (R.impar > 0).mean().round(3), "par", (R.par > 0).mean().round(3), "medianas", R[["neto", "t", "impar", "par", "por_mes"]].median().round(3).to_dict(), "corr impar-par", R[["t_imp", "t_par"]].corr().iloc[0, 1].round(2))
    b = R.loc[R.t_imp.idxmax()]; a, m, p, k = b.trab, b.mov, b.amp, f"n{b.stop}"; x = primera(corte(Q, a, m, p)); print("\nelegida en impares:", a, m, p, b.stop); F = [("elegida", x, k), ("5 minutos tarde (stop 0,5)", x, "tarde"), ("en contra (stop 0,5)", x, "contra"), ("destrabado", primera(Q[(Q.trabp > 1 - a) & (Q.mov >= 1 - m) & (Q.amp >= 1 - p)]), k), ("trabado, se mueve solo", primera(Q[(Q.trabp <= a) & (Q.mov >= 1 - m) & (Q.amp < p)]), k), ("trabado, noche quieta", primera(Q[(Q.trabp <= a) & (Q.mov < m) & (Q.amp >= 1 - p)]), k), ("sin filtros", primera(Q), k), ("doble corte con zona", primera(corte(Q, a, m, p)[lambda z: z.zona >= .5]), k)]
    r15 = Q.rango15; F.append(("umbral común en ATR", primera(Q[(r15 <= r15.quantile(a)) & (Q.noche.abs() >= Q.noche.abs().quantile(1 - m)) & (Q.amp >= 1 - p)]), k)); Z = []; im = Q.dia // 10000 % 2 == 1
    for s in BAR:
        q = Q[Q.sym == s]; j = im[q.index]; Z.append(max((primera(corte(q, *v)) for v in itertools.product((.25, .33, .5), (.5, .33), (.5, .33))), key=lambda y: np.nan_to_num(ts(y[im[y.index]], k), nan=-9)))
    F.append(("cada activo elige en impares", pd.concat(Z), k)); print(pd.DataFrame([dict(caso=n, **fila(y, c, me)) for n, y, c in F]).round(3).to_string(index=False)); y = x.assign(v=x[k], im=x.dia // 10000 % 2 == 1); print(y.groupby("sym").apply(lambda z: pd.Series(dict(ops=len(z), neto=z.v.mean(), t=E.t(z.v), impar=z.v[z.im].mean(), par=z.v[~z.im].mean(), desde2020=z.v[z.dia > 20200101].mean())), include_groups=False).round(3).to_string()); an = y.groupby(y.dia // 10000).v.agg(["size", "sum"]).round(2); print(an.T.to_string()); print("años a favor", (an["sum"] > 0).sum(), "de", len(an))
