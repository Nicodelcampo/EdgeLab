"""Las doce reglas de IDEAS.md contra su control. Uso: medir.py MATRICES GOLPES [OPS.pkl] -> TABLA.csv"""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. RECORRIDO: motivo
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ)]
import golpes as G
B = G.B; M0, IDX, REPS = B.M0, ("ES", "NQ", "YM", "RTY"), 4000
CLASE = {**{s: 0 for s in (*IDX, "EMD", "NKD")}, **{s: 1 for s in B.METALES}, **{s: 2 for s in B.ENERGIA}, **{s: 3 for s in B.BONOS}, **{s: 4 for s in B.DIVISAS}}


class Dia:
    """Un mercado con sus golpes: `sin` y `con` son el primero sin aviso y el primero en cuarto de hora (columna, −1 si no hubo)."""
    def __init__(s, M, mv, vol, dom, h):
        s.M, s.mv, s.vol = M, mv, vol; s.g = np.sign(np.nan_to_num(mv)); av = dom % 15 <= 1; s.nuevo = h.copy(); s.nuevo[:, 1:] &= ~h[:, :-1]; s.sorp, s.prog = s.nuevo & ~av, s.nuevo & av; s.sin, s.con = primero(s.sorp), primero(s.prog); s.F = M.F; s.fila = pd.Series(np.arange(len(M.ses)), M.ses)


def primero(x): return np.where(x.any(1), x.argmax(1), -1)


def senales(D):
    L = []
    def f(k, c, s, i, j, g, ent=None, sal=None): L.append((k, c, s, np.asarray(i, int), np.asarray(j, int), np.asarray(g, float), ent, sal))
    def ev(s, tipo): j = getattr(D[s], tipo); i = np.flatnonzero(j >= 0); return i, j[i], D[s].g[i, j[i]]
    def otro(s, t, i, j):
        """Movimiento del mercado t en la misma ventana que el golpe de s; fila −1 si t no tuvo esa sesión."""
        k = D[t].fila.reindex(D[s].M.ses[i]).fillna(-1).to_numpy(int); return k, np.where(k >= 0, D[t].mv[k, j], np.nan)
    with np.errstate(invalid="ignore"):
        for s in D:
            d = D[s]; F = d.F; i, j, g = ev(s, "sin"); f(1, 1, s, i, j, g); f(1, 0, s, *ev(s, "con")); J = np.minimum(j + 30, F.shape[1] - 1); av = g * (F[i, J] - F[i, j]) > 0; v = d.vol[i, J]
            f(9, 1, s, i[av & (v > 3)], J[av & (v > 3)], g[av & (v > 3)]); q = av & (v < 1.5); f(9, 0, s, i[q], J[q], g[q])
            for a, b, c, x in zip(i, j, g, d.mv[i, j]):
                w = np.flatnonzero(d.nuevo[a, b + 5:b + 121]); base = F[a, b - 5]
                if len(w): z = b + 5 + w[0]; f(10, int(d.g[a, z] == c), s, [a], [z], [c])
                y = c * (F[a, b + 1:b + 31] - base); w = np.flatnonzero(y <= 0)
                if len(w): f(11, 1, s, [a], [b + 1 + w[0]], [-c])
                elif len(y) and y[-1] <= .5 * c * (F[a, b] - base): f(11, 0, s, [a], [b + 30], [-c])
        i, j, g = ev("ZN", "sin")
        for t in IDX: k, m = otro("ZN", t, i, j); q = (k >= 0) & (np.abs(m) < .1); f(2, 1, t, k[q], j[q], g[q]); q = (k >= 0) & (g * m >= .1); f(2, 0, t, k[q], j[q], g[q])
        for c, tipo in ((1, "sin"), (0, "con")):
            i, j, g = ev("CL", tipo)
            for t in B.BONOS: k, m = otro("CL", t, i, j); q = k >= 0; f(3, c, t, k[q], j[q], -g[q])
        i, j, g = ev("ES", "sin"); R = np.stack([otro("ES", t, i, j)[1] for t in ("ZN", "GC", "6J")]); hay = np.isfinite(R).all(0); ref = (R >= .1).sum(0); nada = hay & (np.abs(R) < .1).all(0)
        for t in IDX:
            k, m = otro("ES", t, i, j); q = (k >= 0) & (g < 0); f(4, 1, t, k[q & (ref >= 2)], j[q & (ref >= 2)], g[q & (ref >= 2)]); p = q & hay & (ref == 0); f(4, 0, t, k[p], j[p], g[p]); p = (k >= 0) & nada; f(5, 1, t, k[p], j[p], -g[p]); p = q & (ref >= 2); f(5, 0, t, k[p], j[p], -g[p])
        i, j, g = ev("6J", "sin")
        for t in IDX: k, m = otro("6J", t, i, j); q = k >= 0; f(6, 1, t, k[q & (g > 0)], j[q & (g > 0)], -g[q & (g > 0)]); f(6, 0, t, k[q & (g < 0)], j[q & (g < 0)], -g[q & (g < 0)])
        i, j, g = ev("GC", "sin"); k, m = otro("GC", "SI", i, j); q = (k >= 0) & (np.abs(m) < .1); f(7, 1, "SI", k[q], j[q], g[q]); q = (k >= 0) & (g * m >= .1); f(7, 0, "SI", k[q], j[q], g[q])
        for s in IDX:
            d = D[s]; i, j, g = ev(s, "sin"); p = d.M.p(570); q = j < 480 - M0; i, j, g = i[q], j[q], g[q]; q = g * (p[i] - d.F[i, j - 5]) > .5 * np.abs(d.F[i, j] - d.F[i, j - 5]); f(8, 1, s, i[q], j[q], g[q], 571, 955)
            x = (p - d.M.p(G.DESDE)) / d.M.u; w = np.flatnonzero(~d.nuevo[:, :480 - M0].any(1) & (np.abs(x) >= .15)); f(8, 0, s, w, w * 0, np.sign(x[w]), 571, 955)
        A = pd.concat([pd.DataFrame(dict(s=s, i=ev(s, "sin")[0], j=ev(s, "sin")[1], g=ev(s, "sin")[2], ses=D[s].M.ses[ev(s, "sin")[0]], c=CLASE[s])) for s in D]).sort_values(["ses", "j"], kind="stable")
        for _, x in A.groupby("ses"):
            hecho = False
            for r in x.itertuples():
                w = x[(x.j <= r.j) & (x.j >= r.j - 10)]
                if w.c.nunique() >= 3 and not hecho:
                    hecho = True
                    for e in w.itertuples(): f(12, 1, e.s, [e.i], [r.j], [e.g])
                elif w.c.nunique() == 1 and not hecho: f(12, 0, r.s, [r.i], [r.j], [r.g])
    return L


def operar(D, L):
    X = {}
    for k, c, s, i, j, g, ent, sal in L:
        e = j + M0 + 1 if ent is None else np.full(len(i), ent); X.setdefault((k, c, s), []).append((i, e, np.where(e < 955, np.minimum(e + 180, 955), e) if sal is None else np.full(len(i), sal), g))
    F = []
    for (k, c, s), v in X.items():
        i, e, x, g = (np.concatenate(w) for w in zip(*v)); q = np.r_[(e < 900)] if len(e) else np.zeros(0, bool); F.append(B.operar(D[s].M, i[q], e[q], x[q], g[q], 1.0, c).assign(regla=k))
    T = pd.concat(F, ignore_index=True); T["neto"] = T.bruto - T.costo; return T


def cargar(d, o):
    D = {}
    for s in B.TODOS:
        if not (o / f"{s}.npz").exists(): raise FileNotFoundError(s)
        z = np.load(o / f"{s}.npz"); D[s] = Dia(B.Mkt(s, d), *(z[k] for k in ("mv", "vol", "dom", "h")))
    return D


NOM = ["", "SIN_AVISO", "BONOS_A_BOLSA", "CRUDO_A_BONOS", "HUIDA", "SOLO_BOLSA", "SALTA_EL_YEN", "ORO_A_PLATA", "GOLPE_DE_NOCHE", "SIGUEN_OPERANDO", "SEGUNDO_GOLPE", "FALSA_ALARMA", "TODOS_A_LA_VEZ"]


def tabla(T):
    E = T[T.clase == 1]; ds = np.unique(E.fecha); C = np.random.default_rng(31).choice([-1., 1.], (REPS, len(ds))); Z, F = [], []
    for k, x in E.groupby("regla"):
        y = x.groupby("fecha").bruto.agg(["sum", "size"]); X = C[:, np.searchsorted(ds, y.index)] * y["sum"].to_numpy(); m = X.sum(1) / len(x); Z.append(X.sum(1) / np.sqrt(((X - m[:, None] * y["size"].to_numpy()) ** 2).sum(1)))
        r = B.medir(T[T.regla == k]); F.append(dict(regla=f"{k} {NOM[k]}", ops=r["n"], dias_mes=x.fecha.nunique() / 144, **{a: r[a] for a in ("bruto", "t_b", "costo", "neto", "t_n", "ctrl", "t_dif", "pre18", "de18", "merc")}))
    F = pd.DataFrame(F); lim = np.quantile(np.max(Z, 0), .95); me = F.merc.str.split("/", expand=True).astype(int); F["pasa"] = (F.bruto > F.costo) & (F.t_n >= 2.5) & (F.pre18 > 0) & (F.de18 > 0) & (F.bruto > F.ctrl) & (F.t_b > lim) & (me[0] * 2 > me[1]); return F, lim


if __name__ == "__main__":
    D = cargar(*map(Path, sys.argv[1:3])); T = operar(D, senales(D)); F, lim = tabla(T); F.round(4).to_csv(AQ / "TABLA.csv", index=False); print(f"mejor de {len(F)} al azar: t {lim:.2f}; costo estimado en {list(T[T.est].sym.unique())}"); print(B.tabla(F.to_dict("records")))
    if len(sys.argv) > 3: T.to_pickle(sys.argv[3])
