"""Las once reglas de IDEAS.md. Uso: medir.py MATRICES [OPS.pkl] -> TABLA.csv y FONDO.csv"""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. RECORRIDO: motivo
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B
M0, IDX, REPS, HIST = B.M0, ("ES", "NQ", "YM", "RTY"), 4000, 250
LIQ = {"CL": 870, "NG": 870, "GC": 810, "SI": 805, "HG": 780}
NOM = ["", "MANANA", "CON_PLAZO", "DE_NOCHE", "EUROPA_TERMINA", "CANASTA", "VARIOS_DIAS", "SE_DEVUELVE", "AGUANTA_EL_MEDIODIA", "EN_MARCHA", "HASTA_LA_LIQUIDACION"]


def abre(s): return 500 if s in (*B.BONOS, *B.METALES) else 540 if s in B.ENERGIA else 180 if s in B.DIVISAS else 570


def corte(M, x, q):
    """Cuantil q de x en las 250 sesiones con dato previas (mínimo 120), sin la de hoy."""
    return pd.Series(np.where(M.ok | np.isfinite(x), x, np.nan)).rolling(HIST, min_periods=120).quantile(q).shift().to_numpy()


def ventana(M, a, b):
    """Qué fue el movimiento entre los minutos a y b (cierres anteriores a b): lado, grande, parejo, salto."""
    k = np.arange(b, a - 1, -5)[::-1] - M0 - 1; F = np.asarray(M.F[:, k], float); r = np.diff(F, axis=1); x = F[:, -1] - F[:, 0]; g = np.sign(np.nan_to_num(x))
    with np.errstate(all="ignore"): er = np.abs(x) / np.abs(r).sum(1); mayor = (r * g[:, None]).max(1) / np.abs(x); t = np.abs(x) / M.u
    er, mayor, t = (np.where(np.isfinite(v), v, np.nan) for v in (er, mayor, t)); grande = t > corte(M, t, .6); return g, grande, grande & (er > corte(M, er, .6)) & (mayor < corte(M, mayor, .5)), grande & (mayor > corte(M, mayor, .6)), x


def senales(K):
    L = []; can = {}
    def f(r, s, w, g, a, b, c, corre=0):
        M = K[s]; i = np.flatnonzero(w); g = np.broadcast_to(g, len(w))[i]; a = np.broadcast_to(a, len(w))[i]
        if corre: q = i + 1 < len(M.ses); i, g, a = i[q] + 1, g[q], a[q]; q = M.cont[i]; i, g, a = i[q], g[q], a[q]
        L.append((r, s, i, a, np.broadcast_to(b, len(i)) if np.ndim(b) == 0 else b[np.flatnonzero(w)], g, c))
    for s in K:
        M, o = K[s], abre(s)
        for r, a, b, e, z, sg in ((1, o, 690, 690, 955, 1), (2, o, 840, 840, 955, 1), (3, -355, 565, 571, 955, 1), (4, 180, 690, 690, 955, -1)):
            g, G, P, J, x = ventana(M, a, b); f(r, s, P, sg * g, e, z, 1); f(r, s, J, sg * g, e, z, 0)
            if r == 1:
                v = g * (M.p(690) - M.p(810)); q = P & np.isfinite(v); f(8, s, q & (v < np.abs(x) / 3), g, 810, 955, 1); f(8, s, q & (v >= np.abs(x) / 3), g, 810, 955, 0)
                if s in IDX: can[s] = pd.DataFrame(dict(p=g * P, n=g * (G & ~P)), M.ses)
        g, G, P, J, _ = ventana(M, o, 955)
        for c, w in ((1, P), (0, J)): f(6, s, w, g, o + 1, 955, c, 1); f(7, s, w, -g, -330, 500, c, 1)
        W = [(m, ventana(M, m - 90, m)) for m in range(630, 841, 30)]
        for c, k in ((1, 2), (0, 3)): A = np.stack([w[k] for _, w in W], 1); j = A.argmax(1); m = np.array([x for x, _ in W])[j]; f(9, s, A.any(1), np.stack([w[0] for _, w in W], 1)[np.arange(len(j)), j], m, np.minimum(m + 180, 955), c)
        if s in LIQ: g, G, P, J, _ = ventana(M, o, LIQ[s] - 60); f(10, s, P, g, LIQ[s] - 60, LIQ[s], 1); f(10, s, J, g, LIQ[s] - 60, LIQ[s], 0)
    p, n = (pd.DataFrame({s: d[c] for s, d in can.items()}).fillna(0) for c in ("p", "n")); a, b = p.sum(axis=1), n.sum(axis=1)
    for s in IDX: x, y = a.reindex(K[s].ses).to_numpy(), b.reindex(K[s].ses).to_numpy(); f(5, s, np.abs(x) >= 3, np.sign(x), 690, 955, 1); f(5, s, (np.abs(y) >= 3) & (np.abs(x) < 3), np.sign(y), 690, 955, 0)
    return L


def operar(K, L):
    T = pd.concat([B.operar(K[s], i, a, b, g, 1.0, c).assign(regla=r) for r, s, i, a, b, g, c in L if len(i)], ignore_index=True); T["neto"] = T.bruto - T.costo; return T


def juzgar(T):
    E = T[T.clase == 1]; ds = np.unique(E.fecha); C = np.random.default_rng(31).choice([-1., 1.], (REPS, len(ds))); Z, F = [], []
    for k, x in E.groupby("regla"):
        y = x.groupby("fecha").bruto.agg(["sum", "size"]); X = C[:, np.searchsorted(ds, y.index)] * y["sum"].to_numpy(); v = X.sum(1) / len(x); Z.append(X.sum(1) / np.sqrt(((X - v[:, None] * y["size"].to_numpy()) ** 2).sum(1))); r = B.medir(T[T.regla == k])
        F.append(dict(regla=f"{k} {NOM[k]}", ops=len(x), dias_mes=x.fecha.nunique() / 144, **{a: r[a] for a in ("bruto", "t_b", "costo", "neto", "t_n", "ctrl", "t_dif", "pre18", "de18", "de20", "merc")}))
    F = pd.DataFrame(F); lim = np.quantile(np.max(Z, 0), .95); me = F.merc.str.split("/", expand=True).astype(int); F["pasa"] = (F.bruto > F.costo) & (F.t_n >= 2.5) & (F.pre18 > 0) & (F.de18 > 0) & (F.bruto > F.ctrl) & (F.t_b > lim) & (me[0] * 2 > me[1]); return F, lim


if __name__ == "__main__":
    K = {s: B.Mkt(s, Path(sys.argv[1])) for s in B.TODOS}; T = operar(K, senales(K)); F, lim = juzgar(T); F.round(4).to_csv(AQ / "TABLA.csv", index=False); print(f"mejor de {len(F)} al azar: t {lim:.2f}"); print(F.round(3).to_string())
    S = T[T.regla.isin([1, 2, 3, 6, 9, 10])]; Q = S.assign(clase_m=S.sym.map(lambda s: "índices" if s in (*IDX, "EMD", "NKD") else "metales" if s in B.METALES else "energía" if s in B.ENERGIA else "bonos" if s in B.BONOS else "divisas")).groupby(["clase_m", "regla", "clase"]).agg(ops=("bruto", "size"), bruto=("bruto", "mean"), neto=("neto", "mean")).unstack("clase"); Q.columns = [f"{a}_{'parejo' if b else 'salto'}" for a, b in Q.columns]; Q.round(4).to_csv(AQ / "FONDO.csv"); print(Q.round(3).to_string())
    if len(sys.argv) > 2: T.to_pickle(sys.argv[2])
