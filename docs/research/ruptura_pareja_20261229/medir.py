"""Las ocho rupturas de IDEAS.md. Uso: medir.py MATRICES TRES.pkl -> TABLA.csv, MERCADOS.csv y APARTE.csv (TRES.pkl: operaciones locales de T, ORB_NQ y RUPTURA_PREVIA)"""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. RECORRIDO: motivo
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B
M0, IDX, REPS = B.M0, ("NQ", "ES", "YM", "RTY"), 4000
NOM = ["", "DIA_TARDE", "MEDIODIA", "AYER", "SEMANA", "NOCHE", "SEGUNDO_INTENTO", "EUROPA", "EUROPA_LARGA"]


def corte(x, q): return pd.Series(np.where(np.isfinite(x), x, np.nan)).rolling(250, min_periods=120).quantile(q).shift().to_numpy()


def parejo(M, a, b):
    """Lado del movimiento de a hasta b si fue grande y parejo para su historia; 0 si no. Sólo cierres anteriores a b."""
    k = np.arange(b, a - 1, -5)[::-1] - M0 - 1; F = np.asarray(M.F[:, k], float); x = F[:, -1] - F[:, 0]
    with np.errstate(all="ignore"): er = np.abs(x) / np.abs(np.diff(F, axis=1)).sum(1); t = np.abs(x) / M.u
    return np.where((t > corte(t, .6)) & (er > corte(er, .6)), np.sign(np.nan_to_num(x)), 0.0)


def ruptura(M, hi, lo, a, b, desde, vuelve=False):
    """Primer cierre de 5 minutos fuera de [lo, hi] entre a y b, viniendo de adentro. Con `vuelve`, sólo si antes (desde 10:30) ya había salido para ese lado y vuelto."""
    n = len(M.ses); ent, g, p, hecho = np.zeros(n, int), np.zeros(n), np.zeros(n), np.zeros(n, bool); T = range(a, b + 1, 5); ini = 630 if vuelve else a; salio = {1: np.zeros(n, bool), -1: np.zeros(n, bool)}; dentro = {1: np.zeros(n, bool), -1: np.zeros(n, bool)}
    for t in range(ini, b + 1, 5):
        c, ant = M.p(t), M.p(t - 5)
        with np.errstate(invalid="ignore"): sal = {1: (c > hi) & (ant <= hi), -1: (c < lo) & (ant >= lo)}; ad = (c <= hi) & (c >= lo)
        if t in T:
            w = None
            for s in (1, -1):
                q = sal[s] & ~hecho & (dentro[s] if vuelve else True)
                if q.any(): w = parejo(M, desde, t) if w is None else w; ent[q], g[q], p[q] = t, s, w[q] == s; hecho |= q
        for s in (1, -1): dentro[s] |= salio[s] & ad; salio[s] |= sal[s]
    i = np.flatnonzero(hecho); return i, ent[i], g[i], p[i]


def niveles(M):
    r = lambda a, b: M.rango(a, b); H, L = r(570, 960); h5, l5 = M.ventana(H, 5, "max"), M.ventana(L, 5, "min"); asia = r(-360, 180)
    return {1: (*r(570, 720), 720, 870, 570), 2: (*r(690, 780), 780, 870, 570), 3: (M.ayer(H), M.ayer(L), 660, 870, 570), 4: (h5, l5, 660, 870, 570), 5: (*r(-360, 570), 660, 870, 570), 6: (*r(570, 630), 660, 870, 570), 7: (*asia, 210, 420, 180), 8: (*asia, 210, 420, 180)}


def operar(K):
    X = []
    for s, M in K.items():
        for k, v in niveles(M).items(): i, e, g, p = ruptura(M, *v, vuelve=k == 6); X.append(B.operar(M, i, e, 565 if k == 7 else 955, g, .4, p.astype(int)).assign(regla=k))
    T = pd.concat(X, ignore_index=True); T["neto"] = T.bruto - T.costo; return T


def tabla(T):
    E = T[T.clase == 1]; ds = np.unique(E.fecha); C = np.random.default_rng(31).choice([-1., 1.], (REPS, len(ds))); Z, F = [], []
    for k, x in E.groupby("regla"):
        y = x.groupby("fecha").bruto.agg(["sum", "size"]); X = C[:, np.searchsorted(ds, y.index)] * y["sum"].to_numpy(); v = X.sum(1) / len(x); Z.append(X.sum(1) / np.sqrt(((X - v[:, None] * y["size"].to_numpy()) ** 2).sum(1))); r = B.medir(T[T.regla == k])
        F.append(dict(regla=f"{k} {NOM[k]}", ops=len(x), dias_mes=x.fecha.nunique() / 144, **{a: r[a] for a in ("bruto", "t_b", "costo", "neto", "t_n", "ctrl", "t_dif", "pre18", "de18", "de20")}))
    F = pd.DataFrame(F); lim = np.quantile(np.max(Z, 0), .95); F["pasa"] = (F.bruto > F.costo) & (F.t_n >= 2.5) & (F.pre18 > 0) & (F.de18 > 0) & (F.bruto > F.ctrl) & (F.t_b > lim); return F, lim


if __name__ == "__main__":
    K = {s: B.Mkt(s, Path(sys.argv[1])) for s in IDX}; T = operar(K); N = T[T.sym == "NQ"]; F, lim = tabla(N); F.round(4).to_csv(AQ / "TABLA.csv", index=False); print(f"NQ; mejor de {len(F)} al azar: t {lim:.2f}"); print(F.round(3).to_string())
    G, _ = tabla(T); Q = T.pivot_table(index="regla", columns=["sym", "clase"], values="neto", aggfunc="mean"); Q.columns = [f"{a} {'parejo' if b else 'resto'}" for a, b in Q.columns]; Q["bruto_juntos"], Q["t_bruto"], Q["neto_juntos"], Q["t_neto"], Q["t_dif"] = G.bruto.to_numpy(), G.t_b.to_numpy(), G.neto.to_numpy(), G.t_n.to_numpy(), G.t_dif.to_numpy(); Q.round(4).to_csv(AQ / "MERCADOS.csv"); print(Q.round(3).to_string())
    W = pd.read_pickle(sys.argv[2]); O = pd.concat([W[n] for n in ("T", "ORB_NQ")]); A = []; por = {f: z[["m0", "y0", "lado"]].to_numpy() for f, z in O.groupby("fecha")}
    for k, x in N[N.clase == 1].groupby("regla"):
        ab = np.array([any(o[0] <= e - M0 and o[1] >= e - M0 and o[2] == g for o in por.get(f, ())) for f, e, g in zip(x.fecha, x.ent, x.lado)]); d = pd.Series(np.r_[(O.b - O.costo)], O.fecha.to_numpy()).groupby(level=0).sum(); z = x.groupby("fecha").neto.sum(); u = z.index.union(d.index)
        A.append(dict(regla=NOM[k], abiertas=ab.mean(), neto_abiertas=x.neto[ab].mean(), n_solas=int((~ab).sum()), neto_solas=x.neto[~ab].mean(), t_solas=B.t_dia(x.neto[~ab], x.fecha[~ab]), corr=np.corrcoef(z.reindex(u).fillna(0), d.reindex(u).fillna(0))[0, 1]))
    A = pd.DataFrame(A); A.round(4).to_csv(AQ / "APARTE.csv", index=False); print(A.round(3).to_string())
