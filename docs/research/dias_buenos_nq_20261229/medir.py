"""Partes A, B y C de IDEAS.md. Uso: medir.py MATRICES TRES.pkl -> DESCRIPCION.csv, AL_ENTRAR.csv, TABLA.csv (TRES.pkl: operaciones locales de T, ORB_NQ y RUPTURA_PREVIA)"""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. RECORRIDO: motivo
import sys
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ.parent / "momentum_con_motivo_20261226"))
import base as B  # noqa: E402
_s = spec_from_file_location("ruptura", AQ.parent / "ruptura_pareja_20261229" / "medir.py"); RP = module_from_spec(_s); _s.loader.exec_module(RP); corte, parejo = RP.corte, RP.parejo
OTROS, IND, M0, REPS = ("GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J", "NKD"), ("NQ", "ES", "YM", "RTY"), B.M0, 4000
NOM = ["", "MISMO_RATO", "MISMO_RATO_PAREJO", "RELACION", "REZAGADO", "TODOS_DESPIERTOS", "DOS_AVISOS", "DIA_RECONOCIDO", "NOCHE_SIGUIENTE"]


class Dia:
    """Lee un mercado en las fechas del Nasdaq. `mov(s, a, b)`: movimiento en rangos entre dos minutos; vacío si ese día no hubo mercado."""
    def __init__(s, K): s.K = K; s.ses = K["NQ"].ses; s.pos = {k: pd.Series(np.arange(len(M.ses)), M.ses).reindex(s.ses).to_numpy() for k, M in K.items()}
    def lleva(s, k, v): p = s.pos[k]; q = np.isfinite(p); r = np.full(len(p), np.nan); r[q] = np.asarray(v, float)[p[q].astype(int)]; return r
    @lru_cache(None)
    def mov(s, k, a, b): M = s.K[k]; return s.lleva(k, (M.p(b) - M.p(a)) / M.u)
    @lru_cache(None)
    def despierto(s, k, b): x = np.abs(s.mov(k, 570, b)); return np.where(np.isfinite(x), x > corte(x, .5), np.nan)
    @lru_cache(None)
    def parejo(s, k, b): return s.lleva(k, parejo(s.K[k], 570, b)) if b >= 585 else np.zeros(len(s.ses))
    @lru_cache(None)
    def relacion(s, k):
        M, N = s.K[k], s.K["NQ"]; x, y = s.lleva(k, (M.p(955) - M.p(570)) / M.u), (N.p(955) - N.p(570)) / N.u; return pd.Series(x).rolling(60, min_periods=40).corr(pd.Series(y)).shift().to_numpy()


def por_minuto(b, f):
    """f(minuto) da un vector por sesión; toma en cada sesión el del minuto que le toca, redondeado hacia abajo a cinco."""
    r = np.full(len(b), np.nan); c = np.where(np.isfinite(b), b // 5 * 5, -1).astype(int)
    for v in np.unique(c[c > 0]): q = c == v; r[q] = f(int(v))[q]
    return r


def operaciones(ruta, S):
    X = pd.concat([x.assign(regla=n) for n, x in pd.read_pickle(ruta).items() if n in ("T", "ORB_NQ")], ignore_index=True); X["ent"], X["sal"], X["neto"] = X.m0 + M0, X.y0 + M0, X.b - X.costo; assert X.ent.between(570, 959).all()
    X["k"] = pd.Series(np.arange(len(S.ses)), S.ses).reindex(X.fecha).to_numpy(); return X.sort_values(["fecha", "ent"]).reset_index(drop=True)


def al(X, f):
    """Mide por operación: f(minuto) -> vector por sesión."""
    r = np.full(len(X), np.nan); c = X.ent.to_numpy() // 5 * 5
    for v in np.unique(c): q = c == v; r[q] = f(int(v))[X.k.to_numpy()[q]]
    return r


def dif(x, w, f):
    a, b = x[w], x[~w]; se = lambda z, g: abs(z.mean() / B.t_dia(pd.Series(z).reset_index(drop=True), pd.Series(g).reset_index(drop=True))); d = a.mean() - b.mean(); return a.mean(), b.mean(), d / np.hypot(se(a, f[w]), se(b, f[~w]))


def descripcion(S, X):
    N = S.K["NQ"]; g = (X.neto >= .25).to_numpy(); f = X.fecha.to_numpy(); hi, lo = N.rango(570, 955); F = []
    def er(b): z = np.asarray(N.F[:, np.arange(b, 956, 5) - M0 - 1], float); return np.abs(z[:, -1] - z[:, 0]) / np.abs(np.diff(z, axis=1)).sum(1) if z.shape[1] > 3 else np.full(len(z), np.nan)
    V = {"NQ avance sobre recorrido después": al(X, er), "NQ rango 09:30-15:55": ((hi - lo) / N.u)[X.k]} | {f"{k} movimiento después (sin signo)": np.abs(al(X, lambda b, k=k: S.mov(k, b, 955))) for k in (*IND, "NKD", *OTROS[:-1])} | {f"{k} sigue el lado que traía": al(X, lambda b, k=k: np.sign(S.mov(k, 570, b)) * S.mov(k, b, 955)) for k in OTROS}
    for n, v in V.items(): q = np.isfinite(v); a, b, t = dif(v[q], g[q], f[q]); F.append(dict(medida=n, dias_buenos=a, el_resto=b, veces=a / b if abs(b) > .02 else np.nan, t=t))
    return pd.DataFrame(F)


def al_entrar(S, X):
    L = X.lado.to_numpy(); suma = lambda f: (lambda b: np.nansum([f(k, b) for k in OTROS], axis=0)); m = lambda k, a: al(X, lambda b: S.mov(k, a, b)); nq = m("NQ", 570)
    V = dict(DESPIERTOS=al(X, suma(S.despierto)), PAREJOS=al(X, suma(lambda k, b: np.abs(S.parejo(k, b)))), LIDERA=L * (nq - m("ES", 570)), BONO_QUIETO=-np.abs(m("ZN", 510)), DOLAR=-L * m("6E", 510), JUNTOS=np.min([L * m(k, 570) for k in IND], axis=0)); F = []
    for n, v in V.items():
        w = np.full(len(X), np.nan)
        for r in ("T", "ORB_NQ"): q = (X.regla == r).to_numpy(); z = pd.Series(v[q]); c = z.rolling(250, min_periods=60).median().shift().to_numpy(); w[q] = np.where(np.isfinite(c) & np.isfinite(v[q]), v[q] > c, np.nan)
        q = np.isfinite(w); d, f = X.neto.to_numpy(), X.fecha.to_numpy(); r = dict(medida=n, n=int(q.sum()))
        for e, z in (("", q), (" 18+", q & (f >= 20180101)), (" antes", q & (f < 20180101)), (" T", q & (X.regla == "T").to_numpy()), (" ORB", q & (X.regla == "ORB_NQ").to_numpy())): a, b, t = dif(d[z], w[z] == 1, f[z]); r |= {"alto" + e: a, "bajo" + e: b, "t" + e: t}
        F.append(r)
    return pd.DataFrame(F)


def reglas(S, X):
    n = len(S.ses); ent, lado, dos, dia, gan = np.full(n, np.nan), np.zeros(n), np.full(n, np.nan), np.zeros(n), np.zeros(n); N = S.K["NQ"]
    for k, x in X.groupby("k"):
        ent[k], lado[k] = x.ent.iloc[0], x.lado.iloc[0]; dia[k] = x.neto.sum(); T, R = x[x.regla == "T"], x[x.regla == "ORB_NQ"]
        c = [max(a.ent, b.ent) for a in T.itertuples() for b in R.itertuples() if a.lado == b.lado and max(a.ent, b.ent) < min(a.sal, b.sal)]; dos[k] = min(c) if c else np.nan
        for r in x[x.ent < 715].itertuples(): gan[k] = max(gan[k], r.b if r.sal < 720 else r.lado * (N.p(720)[k] - N.p(r.ent)[k]) / N.u[k])
    hay = np.isfinite(ent); e1 = np.where(hay, ent, 615); des = por_minuto(e1, lambda b: np.nansum([S.despierto(k, b) for k in OTROS], axis=0)); Y = []
    for s in OTROS:
        M, p = S.K[s], S.pos[s]; q = np.isfinite(p); m = por_minuto(e1, lambda b: S.mov(s, 570, b)); g = np.sign(np.nan_to_num(m)); par = por_minuto(e1, lambda b: S.parejo(s, b)); c = S.relacion(s); gc = lado * np.sign(np.nan_to_num(c)); d2 = np.where(np.isfinite(dos), dos, e1); g2 = np.sign(np.nan_to_num(por_minuto(d2, lambda b: S.mov(s, 570, b)))); g7 = np.sign(np.nan_to_num(S.mov(s, 570, 720))); g8 = np.sign(np.nan_to_num(S.mov(s, 570, 955)))
        for r, (z, b, l, w, sal) in {1: (q, e1, g, hay, 955), 2: (q & hay, e1, g, par == g, 955), 3: (q & hay & np.isfinite(c), e1, gc, np.abs(c) > .2, 955), 4: (q & hay & (np.abs(np.nan_to_num(c)) > .2), e1, gc, m * gc <= 0, 955), 5: (q, e1, g, hay & (des >= 6), 955), 6: (q & hay, d2, g2, np.isfinite(dos), 955), 7: (q, np.full(n, 719), g7, gan >= .25, 955)}.items():
            z = z & (l != 0) & (b < 940); Y.append(B.operar(M, p[z].astype(int), b[z].astype(int) + 1, sal, l[z], .4, w[z].astype(int)).assign(regla=r))
        z = np.flatnonzero(q & (g8 != 0)); f = p[z].astype(int) + 1; v = f < len(M.ses); z, f = z[v], f[v]; v = M.cont[f]; Y.append(B.operar(M, f[v], M0, 570, g8[z[v]], .4, (dia[z[v]] >= .25).astype(int)).assign(regla=8))
    Y = pd.concat(Y, ignore_index=True); Y["neto"] = Y.bruto - Y.costo; return Y


def tabla(Y):
    E = Y[Y.clase == 1]; ds = np.unique(E.fecha); C = np.random.default_rng(31).choice([-1., 1.], (REPS, len(ds))).astype(np.float32); Z, F = [], []
    for k, x in E.groupby("regla"):
        y = x.groupby("fecha").bruto.agg(["sum", "size"]); X = C[:, np.searchsorted(ds, y.index)] * y["sum"].to_numpy(np.float32); v = X.sum(1) / len(x); Z.append(X.sum(1) / np.sqrt(((X - v[:, None] * y["size"].to_numpy(np.float32)) ** 2).sum(1))); r = B.medir(Y[Y.regla == k]); r["mes"] = x.fecha.nunique() / max(1, len(np.unique(Y.fecha // 100)))
        F.append(dict(regla=f"{k} {NOM[k]}") | {a: r[a] for a in ("n", "mes", "bruto", "t_b", "costo", "neto", "t_n", "ctrl", "t_dif", "pre18", "de18", "merc")})
    F = pd.DataFrame(F); lim = np.quantile(np.max(Z, 0), .95); F["pasa"] = (F.bruto > F.costo) & (F.t_n >= 2.5) & (F.pre18 > 0) & (F.de18 > 0) & (F.bruto > F.ctrl) & (F.t_b > lim) & (F.merc.str.split("/").str[0].astype(int) > len(OTROS) / 2); return F, lim


if __name__ == "__main__":
    S = Dia({s: B.Mkt(s, Path(sys.argv[1])) for s in (*IND, *OTROS)}); X = operaciones(sys.argv[2], S)
    A = descripcion(S, X); A.round(4).to_csv(AQ / "DESCRIPCION.csv", index=False); print("días buenos", (X.neto >= .25).mean().round(3)); print(A.round(3).to_string()); E = al_entrar(S, X); E.round(4).to_csv(AQ / "AL_ENTRAR.csv", index=False); print(E.round(3).to_string())
    Y = reglas(S, X); F, lim = tabla(Y); F.round(4).to_csv(AQ / "TABLA.csv", index=False); print(f"mejor de {len(F)} al azar: t {lim:.2f}"); print(F.round(3).to_string()); Q = Y[Y.clase == 1].pivot_table(index="sym", columns="regla", values="bruto"); Q["costo"] = Y.groupby("sym").costo.mean(); Q.round(4).to_csv(AQ / "MERCADOS.csv"); print(Q.round(3).to_string())
