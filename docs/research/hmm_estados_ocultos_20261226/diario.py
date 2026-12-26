"""Pruebas A (volatilidad), B (dirección diaria) y D (freno de estrategias guardadas). Uso: diario.py MATRICES"""
# K68: ajusta — matrices de momentum_con_motivo_20261226/base.py (corrimiento del contrato quitado; sesión del empalme sin operar).
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path[:0] = [str(AQUI), str(AQUI.parent / "momentum_con_motivo_20261226")]
import base as B, hmm as Z
CORTES = (2010, 2013, 2016, 2019, 2022, 2025, 2028); TRAMOS = dict(noche=("18:05", "09:25"), dia=("09:31", "15:55"), sesion=("18:05", "16:50"))
CLASE = {s: n for n, L in dict(indices=(*B.INDICES, "EMD", "NKD"), metales=B.METALES, energia=B.ENERGIA, bonos=B.BONOS, divisas=B.DIVISAS).items() for s in L}


def datos(s):
    """Por sesión: X (retorno y rango de ESA sesión, ya cerrada) y lo que hizo la SIGUIENTE en cada tramo."""
    M = B.Mkt(s, Path(sys.argv[1])); c = M.p(B.m("16:59")); hi, lo = M.rango(B.m("18:01"), B.m("16:59")); r = (c - M.ayer(c)) / M.u; lr = np.log(np.maximum(hi - lo, 1e-9) / M.u); u250 = M.ventana(hi - lo, 250, "mean", 100, 1); v = np.log(np.maximum(hi - lo, 1e-9) / u250); v[~(v > -3)] = np.nan; r[~(np.abs(r) < 15)] = np.nan          # feriados sin rango: no son un estado
    X = np.c_[r, v]; T = {}; n = len(c); sig = np.r_[M.cont[1:], False] & np.r_[M.ok[1:], False]
    for t, (a, b) in TRAMOS.items():
        D = B.operar(M, np.flatnonzero(M.ok), B.m(a), B.m(b), 1., 50.); i = np.searchsorted(M.ses, D.fecha); g, k = np.full(n, np.nan), np.full(n, np.nan); g[i], k[i] = D.bruto, D.costo; T[t] = (np.where(sig, np.r_[g[1:], np.nan], np.nan), np.where(sig, np.r_[k[1:], np.nan], np.nan))
    return s, dict(X=X, vale=np.isfinite(X).all(1), ok=M.ok, cont=M.cont, ses=M.ses, T=T, lr=lr, vsig=np.where(sig, np.r_[v[1:], np.nan], np.nan), har=np.c_[v, *[M.ventana(v, k, "mean", k, 0) for k in (5, 20)]])


def aprende(L, K, hasta):
    """Ajusta con las sesiones DESC previas al corte de una o más series. Devuelve parámetros, escala incluida."""
    X, ini = [], []
    for d in L:
        q = d["ok"] & d["vale"] & (d["ses"] < hasta * 10000); i = np.flatnonzero(q); X.append(d["X"][i]); ini.append(np.r_[True, (np.diff(i) > 1) | ~d["cont"][i[1:]]])
    X = np.concatenate(X); e = (X.mean(0), X.std(0)); return e, Z.ajustar((X - e[0]) / e[1], np.concatenate(ini), K)[:4]


def estado(d, e, p):
    """Probabilidad filtrada en todas las sesiones (los precios entran sólo como pasado)."""
    P = np.full((len(d["X"]), len(p[0])), np.nan); i = np.flatnonzero(d["vale"]); P[i] = Z.filtrar((d["X"][i] - e[0]) / e[1], np.r_[True, np.diff(i) > 20], *p)[0]; return P


def casillas(d, lim):
    a, b = np.digitize(d["X"][:, 0], lim[0]), np.digitize(d["X"][:, 1], lim[1]); return np.where(d["vale"][:, None], np.eye(9)[a * 3 + b], np.nan)


def valor(P, y, q):
    """Cuánto vale cada estado en el entrenamiento (media pesada, encogida hacia la media general con 100 días)."""
    q = q & np.isfinite(y) & np.isfinite(P).all(1); w = P[q]; m = y[q].mean(); return m + (w * (y[q] - m)[:, None]).sum(0) / (w.sum(0) + 100)


def trabajo(x):
    D, modo, K, quien = x; S = []; V = []
    for h, sig in zip(CORTES[:-1], CORTES[1:]):
        hay = [s for s in quien if (D[s]["ok"] & D[s]["vale"] & (D[s]["ses"] < h * 10000 - 8800)).sum() >= 250]; L = [D[s] for s in hay]          # sin 250 sesiones previas no se usa
        if not L: continue
        if modo == "hmm": e, p = aprende(L, K, h); PP = [estado(d, e, p) for d in L]
        else: J = np.concatenate([d["X"][d["ok"] & d["vale"] & (d["ses"] < h * 10000)] for d in L]); lim = [np.quantile(J[:, j], [1 / 3, 2 / 3]) for j in (0, 1)]; PP = [casillas(d, lim) for d in L]
        a = [d["ses"] < h * 10000 - 9000 + 200 for d in L]; o = [(d["ses"] >= h * 10000) & (d["ses"] < sig * 10000) for d in L]          # entrenamiento hasta noviembre previo: sin borde compartido
        for t in TRAMOS:
            w = valor(np.concatenate(PP), np.concatenate([d["T"][t][0] for d in L]), np.concatenate(a))
            for s, d, P, oo in zip(hay, L, PP, o):
                for corre in (0, 137, 251, 389, 523, 701, 853, 1009, 1201):
                    f = np.roll(P, corre, 0) @ w if corre else P @ w; y, c = d["T"][t]; i = np.flatnonzero(oo & np.isfinite(y) & np.isfinite(f)); lado = np.where(np.abs(f[i]) > c[i], np.sign(f[i]), 0); S.append(pd.DataFrame(dict(sym=s, fecha=d["ses"][i], tramo=t, corre=corre, lado=lado, bruto=lado * y[i], costo=np.abs(lado) * c[i], largo=y[i] * (lado != 0), f=f[i], y=y[i])))
        for s, d, P, oo, aa in zip(hay, L, PP, o, a):
            y = d["vsig"]; w = valor(P, y, aa); Hh = np.c_[np.ones(len(y)), d["har"]]; q = aa & np.isfinite(y) & np.isfinite(Hh).all(1); b = np.linalg.lstsq(Hh[q], y[q], rcond=None)[0]; i = oo & d["ok"] & np.isfinite(y) & np.isfinite(Hh).all(1) & np.isfinite(P).all(1); W = np.c_[Hh, P[:, :-1]]; bb = np.linalg.lstsq(W[q & np.isfinite(P).all(1)], y[q & np.isfinite(P).all(1)], rcond=None)[0]; V.append(pd.DataFrame(dict(y=y[i], hmm=(P @ w)[i], har=(Hh @ b)[i], ambos=(W @ bb)[i], m=y[q].mean())))
    return modo, K, "clase" if len(quien) > 1 else "propio", pd.concat(S), pd.concat(V)


def nota0(W, Y, ses, medir):
    v = []
    for m in (ses // 10000 % 2 == 0, ses // 10000 % 2 == 1, ses < 20190000): a, b = medir(Y[:, m], W[m]), medir(Y[:, ~m], W[~m]); o = np.isfinite(a) & np.isfinite(b); v.append(np.corrcoef(a[o], b[o])[0, 1])
    return np.mean(v)


def freno(D):
    """D: ¿el estado del S&P separa los días buenos y malos de las estrategias guardadas, en años no vistos?"""
    z = np.load(sorted(Path("data/sinapsis").glob("memoria_*.npz"))[-1], allow_pickle=True); from edgelab.sinapsis.red import medir
    Y, ses, cl = z["Y"], z["ses"], z["clase"]; d = D["ES"]; i = np.searchsorted(d["ses"], ses); j = np.clip(i - 1, 0, None); L = []
    def nota(U, f):
        r = []
        for g in (0, *range(150, 3000, 95)):
            W = np.roll(U, g, 0); v = []
            for m in (ses // 10000 % 2 == 0, ses // 10000 % 2 == 1, ses < 20190000): a, b = medir(Y[f][:, m], W[m]), medir(Y[f][:, ~m], W[~m]); o = np.isfinite(a) & np.isfinite(b); v.append(np.corrcoef(a[o], b[o])[0, 1])
            r.append(np.mean(v))
        return r[0], np.quantile(r[1:], .95), (np.array(r[1:]) < r[0]).mean()
    E = {}
    for K in (2, 3, 4):
        P = np.full((len(d["X"]), K), np.nan)
        for h, s in zip((2008, *CORTES[:-1]), CORTES): e, p = aprende([d], K, h); q = estado(d, e, p); o = (d["ses"] < s * 10000) & ((d["ses"] >= h * 10000) | (h == 2008)); P[o] = q[o]
        E[f"HMM {K}"] = np.eye(K)[np.nan_to_num(P[j]).argmax(1)]
    v = pd.Series(d["har"][:, 1]); q = v.rolling(750, min_periods=100).rank(pct=True).to_numpy()[j]; E["volatilidad de 5 días en tercios"] = np.eye(3)[np.digitize(np.nan_to_num(q, nan=.5), [1 / 3, 2 / 3])]
    from edgelab.sinapsis import neuronas as NE; Q, fam = NE.cargar(Path(".")); E["mejor estado suelto de la red (elegido mirando todo)"] = None; mejor = []
    for c in Q.columns:
        u = Q[c].reindex(ses).fillna(0).to_numpy(float)
        if .1 < u.mean() < .9: mejor.append((nota0(np.c_[1 - u, u], Y, ses, medir), c, u))
    mejor.sort(key=lambda t: -t[0]); print("mejores estados sueltos:", [(round(a, 3), c) for a, c, _ in mejor[:8]], "mediana", round(np.median([a for a, *_ in mejor]), 3)); E["mejor estado suelto de la red (elegido mirando todo)"] = np.c_[1 - mejor[0][2], mejor[0][2]]
    for n, U in E.items(): L += [dict(estados=n, grupo=g, correlacion=a, gemelos_95=b, le_gana_a=c) for g, f in (("todas", cl != ""), ("índices", cl == "INDICES")) for a, b, c in (nota(U, f),)]
    return pd.DataFrame(L)


if __name__ == "__main__":
    pd.set_option("display.width", 220); F = dict(float_format="%.3f")
    with Pool(4) as p:
        D = dict(p.map(datos, [s for s in B.TODOS])); T = [(D, "hmm", K, (s,)) for K in (2, 3, 4) for s in D] + [(D, "casillas", 9, (s,)) for s in D]
        for c in dict.fromkeys(CLASE.values()): q = tuple(s for s in D if CLASE[s] == c); T += [(D, "hmm", K, q) for K in (2, 3, 4)] + [(D, "casillas", 9, q)]
        T = [({s: D[s] for s in x[3]}, *x[1:]) for x in T]; R = p.map(trabajo, T, chunksize=1)
    S = pd.concat([r[3].assign(modo=r[0], K=r[1], quien=r[2]) for r in R]); V = pd.concat([r[4].assign(modo=r[0], K=r[1], quien=r[2]) for r in R])
    print("A. Volatilidad de mañana: R2 fuera de muestra"); print(V.groupby(["modo", "K", "quien"]).apply(lambda g: pd.Series({c: 1 - ((g.y - g[c]) ** 2).sum() / ((g.y - g.m) ** 2).sum() for c in ("hmm", "har", "ambos")})).to_string(**F)); L = []
    for k, g in S.groupby(["modo", "K", "quien", "tramo"]):
        a = g[(g.corre == 0) & (g.lado != 0)]; pl = g[(g.corre != 0) & (g.lado != 0)].groupby("corre").bruto.mean(); n = a.bruto - a.costo; L.append(dict(zip(("modo", "K", "quien", "tramo"), k)) | dict(n=len(a), corta=(a.lado < 0).mean(), bruto=a.bruto.mean(), t=B.t_dia(a.bruto, a.fecha), neto=n.mean(), t_n=B.t_dia(n, a.fecha), siempre_largo=a.largo.mean(), placebo=pl.mean(), placebo_max=pl.max(), corr=np.corrcoef(g.f[g.corre == 0], g.y[g.corre == 0])[0, 1], de20=n[a.fecha >= 20200000].mean()))
    print("\nB. Dirección diaria, walk-forward 2010-2026"); print(pd.DataFrame(L).to_string(index=False, **F)); print("\nD. Freno"); print(freno(D).to_string(index=False, **F))
