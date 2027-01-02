"""K68: ajusta — matrices de base.py; se entra y se sale en la misma sesión. Tres reglas con motivo en RTY, YM y ES a las 10:31. Uso: medir.py MATRICES [--antes]; con --antes cuenta avisos y prueba que no usa futuro, sin mirar ganancias. Sólo DESC. RECORRIDO: motivo"""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent


def _mod(n, r): s = spec_from_file_location(n, AQ.parent / r); m = module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m


B = _mod("base_mom", "momentum_con_motivo_20261226/base.py"); U = _mod("un_contrato", "momentum_un_contrato_20261230/medir.py")
from edgelab.sdk import causa as K, en_cuenta as EC, senales as S  # noqa: E402
from edgelab.sdk.tanda import exigir_subido, primeras_del_dia, usa_futuro  # noqa: E402
MIRA, ENTRA, SALE = 630, 631, 955; ORDEN = ("RTY", "YM", "ES")


def mueve(M): return (M.p(MIRA) - M.ayer(M.p(960))) / M.u


def en(M, X): return pd.Series(mueve(X), X.ses).reindex(M.ses).to_numpy()


def pedido(M, otros):
    """Lo que los otros mercados piden del índice hoy, con la relación de las 60 sesiones previas."""
    x = np.column_stack([en(M, X) for X in otros]); y = mueve(M); r = np.full(len(y), np.nan); v = np.isfinite(x).all(1) & np.isfinite(y)
    for i in range(60, len(y)):
        q = v[i - 60:i]
        if v[i] and q.sum() >= 45: a = np.c_[np.ones(q.sum()), x[i - 60:i][q]]; b = np.linalg.solve(a.T @ a + np.diag([0, .5, .5, .5]), a.T @ y[i - 60:i][q]); r[i] = b[1:] @ x[i]
    return r


def lider(M, X):
    r = pedido(M, [X[k] for k in ("ZN", "CL", "6E")]); a = pd.Series(np.abs(r)); g = np.sign(r); q = (a > a.rolling(250, min_periods=120).quantile(.6).shift()).to_numpy(); atras = g * mueve(M) < .5 * a.to_numpy()
    return np.where(q & atras, g, 0.), np.where(q & ~atras, g, 0.)


def rotacion(M, X): y, n = mueve(M), en(M, X["NQ"]); f = np.abs(n) > .15; return np.where(f & (y * n < 0), np.sign(y), 0.), np.where(f & (y * n > 0), np.sign(y), 0.)


def abierta(ses): m, d = ses // 100 % 100, ses % 100; return ~(((m % 3 == 0) & (d >= 15)) | ((m % 3 == 1) & (d <= 24)))


def recompras(M, X): y = mueve(M); g = np.where(abierta(M.ses), 1., -1.); return np.where(y <= -.3, g, 0.), np.where(y >= .3, g, 0.)


REGLAS = {"LIDER": (lider, ORDEN, (.5, .5)), "ROTACION": (rotacion, ("RTY", "YM"), (.5, .5)), "RECOMPRAS": (recompras, ("YM", "ES"), (2., .5))}; TODOS = (*ORDEN, "NQ", "ZN", "CL", "6E")


def antes(X):
    F = []
    for r, (f, ms, _) in REGLAS.items():
        if "--sin-futuro" in sys.argv: print(r, {s: K.alcanza(X[s].ses[X[s].ok & (f(X[s], X)[0] != 0)], X[s].ses[X[s].ok], s, "10:31-15:55")["dias_mes"] for s in ms}); continue
        for s in ms: M = X[s]; w = f(M, X)[0]; F.append(dict(regla=r, mercado=s, **K.alcanza(M.ses[M.ok & (w != 0)], M.ses[M.ok], s, "10:31-15:55"), cambian=usa_futuro(lambda: f(M, X)[0], [X[k] for k in TODOS], M.ses, MIRA, 12)))
        t = np.concatenate([X[s].ses[X[s].ok & (f(X[s], X)[0] != 0)] for s in ms]); F.append(dict(regla=r, mercado="juntos", **K.alcanza(t, X["ES"].ses[X["ES"].ok], ms[-1], "10:31-15:55")))
    print(pd.DataFrame(F).to_string())


def p_tiempo(L):
    """p de correr los avisos en el tiempo, los mercados juntos: conserva cuántos hay y cómo se agrupan."""
    n = max(len(w) for w, _ in L); a = []
    for k in range(0, n):
        if k and not 26 <= k < n - 26: continue
        x = np.concatenate([(lambda z, R: np.where(z > 0, R[0], np.where(z < 0, R[1], np.nan)))(np.roll(w, k), R) for w, R in L]); a.append(np.nanmean(x))
    return (1 + (np.array(a[1:]) >= a[0]).sum()) / len(a)


def principal(d, solo):
    X = {s: B.Mkt(s, d) for s in TODOS}
    if solo: return antes(X)
    exigir_subido(AQ)
    Q = {s: S.cargar_con_pasado(s) for s in ORDEN}; QD = {s: S.cargar_con_pasado(s, ("DESC",)) for s in ORDEN}; T, F = [], []
    for r, (f, _, stops) in REGLAS.items():
        for s in ORDEN:
            M = X[s]; w = f(M, X); n = np.arange(len(M.ses)); Z = S.SENALES["CONTEXTO_RUPTURA"].funcion(Q[s])
            for c, v in ((1, w[0]), (0, w[1])):
                for g, st in ((1., stops[0]), (-1., stops[1])): o = B.operar(M, n, ENTRA, SALE, np.where(v == g, g, 0.), st, np.full(len(n), c)); i = np.searchsorted(M.ses, o.fecha.to_numpy()); T.append(o.assign(regla=r, contexto=Z["valida"][i] & (Z["lados"][i, int(g < 0)] > 0)))
    T = pd.concat(T, ignore_index=True); T["neto"] = T.bruto - T.costo; T.to_pickle(d / "obligados3.pkl"); mejor = {}
    def fila(que, x, p=np.nan):
        if len(x) < 30: F.append(dict(que=que, ops=len(x))); return
        v = x.fecha < 20180101; z = x.groupby("fecha").neto.sum().sort_values().index[-10:]; F.append(dict(que=que, ops=len(x), dias_mes=x.fecha.nunique() / 153, compras=(x.lado > 0).mean(), bruto=x.bruto.mean(), costo=x.costo.mean(), neto=x.neto.mean(), t=B.t_dia(x.neto, x.fecha), antes18=x.neto[v].mean(), desde18=x.neto[~v].mean(), desde22=x.neto[x.fecha >= 20220101].mean(), sin_10=x.neto[~x.fecha.isin(z)].mean(), p_tiempo=p))
    for r, (f, ms, stops) in REGLAS.items():
        x = T[(T.regla == r) & T.sym.isin(ms)]; e, k = x[x.clase == 1], x[x.clase == 0]; L = []
        for s in ms: M = X[s]; n = np.arange(len(M.ses)); L.append((f(M, X)[0], [B.operar(M, n, ENTRA, SALE, np.full(len(n), g), st).set_index("fecha").bruto.reindex(M.ses).to_numpy() for g, st in ((1., stops[0]), (-1., stops[1]))]))
        fila(r, e, p_tiempo(L)); fila("  control", k)
        if r != "RECOMPRAS": fila(r + " con contexto", e[e.contexto]); fila("  control con contexto", k[k.contexto]); fila("  sin contexto", e[~e.contexto])
        for s in ms: fila(f"  {s}", e[e.sym == s])
        fila("  compras", e[e.lado > 0]); fila("  ventas", e[e.lado < 0])
        if r == "RECOMPRAS": y = T[(T.regla == r) & (T.sym == "RTY") & (T.clase == 1)]; fila("  RTY, compras", y[y.lado > 0]); fila("  RTY, ventas", y[y.lado < 0])
        for n, z in ((r, e), (r + " con contexto", e[e.contexto]))[:1 if r == "RECOMPRAS" else 2]: j = EC.juzgar(U.dolares(X, QD, primeras_del_dia(z, ORDEN)), EC.conservacion()["otra"]) or {}; mejor[n] = {q: j.get(q) for q in ("dias_mes", "bruto_usd", "costo_usd", "neto_usd", "t", "corr_orb", "con_orb_neto", "veredicto")}
    F = pd.DataFrame(F).round(4); F.to_csv(AQ / "TABLA.csv", index=False); C = pd.DataFrame(mejor).T; C.to_csv(AQ / "CUENTA.csv"); pd.set_option("display.width", 300); print(F.round(3).to_string()); print(C.to_string())


if __name__ == "__main__": principal(Path(sys.argv[1]), "--antes" in sys.argv)
