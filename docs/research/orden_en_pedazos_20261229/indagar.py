"""Revisión de la regla 11 después de verla: ¿es lo parejo o el tamaño y el lado del movimiento?, vecinos, otras reglas y años. Uso: indagar.py MATRICES CARPETA_GRUPO CARPETA_MODULOS -> INDAGAR.csv y ANIOS.csv"""
# K68: ajusta — matrices de base.py; las operaciones ya excluyen los empalmes. RECORRIDO: motivo
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import filtro as Z
from acompanada import CINCO, estado
from grupo import azar, causas_de, diferencia, tablas
P0, B = Z.P0, Z.B; C18 = 20180101


def medidas(M, X, atras=None):
    """Por operación: movimiento a favor (rangos), avance sobre recorrido, vela mayor, y sus cuantiles propios de esa hora; sólo velas cerradas antes de entrar."""
    k = pd.Series(np.arange(len(M.ses)), M.ses).reindex(X.fecha).to_numpy(); mi = X.m0.to_numpy() + B.M0; assert mi.min() >= 570 and mi.max() < 960, "m0 es la columna de la matriz, no el minuto"
    m = mi // 5 * 5; R = {n: np.full(len(X), np.nan) for n in ("mov", "er", "mayor", "g60", "e50", "e60", "e80", "v50", "v70")}
    for b in np.unique(m[m >= 585]):
        a = 570 if atras is None else int(b) - atras; q = m == b; i = k[q]; c = np.arange(b, a - 1, -5)[::-1] - B.M0 - 1; F = np.asarray(M.F[:, c], float); r = np.diff(F, axis=1); x = F[:, -1] - F[:, 0]; g = np.sign(np.nan_to_num(x))
        with np.errstate(all="ignore"): er = np.abs(x) / np.abs(r).sum(1); ma = (r * g[:, None]).max(1) / np.abs(x); t = np.abs(x) / M.u
        er, ma = (np.where(np.isfinite(v), v, np.nan) for v in (er, ma)); R["mov"][q] = x[i] / M.u[i]; R["er"][q] = er[i]; R["mayor"][q] = ma[i]; R["g60"][q] = (t > P0.corte(M, t, .6))[i]
        for h in (50, 60, 80): R[f"e{h}"][q] = (er > P0.corte(M, er, h / 100))[i]
        for h in (50, 70): R[f"v{h}"][q] = (ma < P0.corte(M, ma, h / 100))[i]
    R = pd.DataFrame(R); R["mov"] *= X.lado.to_numpy(); return R


def main(mat, D, todas):
    M = B.Mkt("NQ", mat); T = {n: x for n, s, _, x in tablas(D) if s == "NQ"}; X = pd.concat([T[n].assign(regla=n) for n in ("T", "ORB_NQ")], ignore_index=True); d, f, g = (X.b - X.costo).to_numpy(), X.fecha.to_numpy(), X.regla.to_numpy(); R = medidas(M, X); fav = (R.mov > 0).to_numpy(); s = lambda n: (R[n] == 1).to_numpy(); par = fav & s("g60") & s("e60") & s("v50"); F = []
    def fila(que, w, q=None, gr=g, dd=d, ff=f):
        q = np.ones(len(dd), bool) if q is None else q; r = dict(que=que)
        for et, z in (("", q), (" 18+", q & (ff >= C18)), (" antes", q & (ff < C18))):
            b, t = diferencia(dd[z], w[z], ff[z], gr[z]); r |= {"con" + et: int(w[z].sum()), "sin" + et: int((~w[z]).sum()), "neto_con" + et: dd[z & w].mean(), "neto_sin" + et: dd[z & ~w].mean(), "dif" + et: b, "t" + et: t}
        F.append(r)
    fila("regla 11", par)
    for n in ("T", "ORB_NQ"): fila(f"  sólo {n}", par, g == n)
    fila("a favor y grande contra el resto", fav & s("g60")); fila("ENTRE LAS QUE VAN A FAVOR Y GRANDE: parejo contra no parejo", par, fav & s("g60")); fila("entre las que van a favor: avance sobre recorrido alto", s("e60"), fav); fila("entre las que van a favor: vela mayor chica", s("v50"), fav)
    tr = pd.qcut(R.mov, 5, labels=False).fillna(9).astype(int).astype(str).to_numpy(); fila("igualando cuánto venía a favor (quintos)", par, gr=g.astype(object) + tr); hora = (X.m0 // 30).astype(str).to_numpy(); fila("igualando la media hora", par, gr=g.astype(object) + hora)
    ac = (np.array([np.where(g == n, 0, estado(X, T[n]) * X.lado.to_numpy()) for n in CINCO]) > 0).any(0); fila("igualando si va acompañada", par, gr=g.astype(object) + ac.astype(str)); fila("acompañada, igualando si llega parejo", ac, gr=g.astype(object) + par.astype(str))
    C = causas_de(D); C = C[C.regla.isin(["T", "ORB_NQ"])].drop_duplicates(["regla", "fecha"]).set_index(["regla", "fecha"]).puntaje; pu = C.reindex(pd.MultiIndex.from_arrays([g, f])).fillna(-1).astype(int).clip(3, 9).astype(str).to_numpy(); fila("igualando las causas del día", par, gr=g.astype(object) + pu)
    for h in (50, 60, 80):
        for v in (50, 70, None): fila(f"vecino: avance > {h}, vela < {v}", fav & s("g60") & s(f"e{h}") & (True if v is None else s(f"v{v}")))
    for m in (60, 90, 120, 240): w = medidas(M, X, m); fila(f"vecino: ventana de los últimos {m} minutos", ((w.mov > 0) & (w.g60 == 1) & (w.e60 == 1) & (w.v50 == 1)).to_numpy())
    W = {n: x for n, sy, _, x in tablas(todas) if sy == "NQ" and n not in ("T", "ORB_NQ")}
    for n, x in W.items():
        x = x[(x.m0 + B.M0 >= 585) & (x.m0 + B.M0 < 955) & (x.y0 >= 0)].reset_index(drop=True)
        if len(x) < 300: continue
        r = medidas(M, x); p = ((r.mov > 0) & (r.g60 == 1) & (r.e60 == 1) & (r.v50 == 1)).to_numpy(); fila(f"otra regla: {n}", p, gr=np.zeros(len(x)), dd=(x.b - x.costo).to_numpy(), ff=x.fecha.to_numpy())
    F = pd.DataFrame(F); F.round(4).to_csv(AQ / "INDAGAR.csv", index=False); print(F[[c for c in F if not c.startswith("sin ")]].round(3).to_string())
    for et, z in (("todo", f > 0), ("18+", f >= C18)): print("p al repartir la etiqueta dentro de cada regla y año", et, round((1 + (azar(d[z], par[z], f[z], g[z], 1000) >= diferencia(d[z], par[z], f[z], g[z])[0]).sum()) / 1001, 4))
    A = pd.DataFrame(dict(y=f // 10000, p=par, d=d)).pivot_table(index="y", columns="p", values="d", aggfunc=["mean", "size"]).round(3); A.columns = ["neto_resto", "neto_parejo", "n_resto", "n_parejo"]; A.to_csv(AQ / "ANIOS.csv"); print(A.T.to_string())


if __name__ == "__main__": main(*map(Path, sys.argv[1:4]))
