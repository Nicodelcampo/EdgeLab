"""K68: excluye — operaciones sin empalmes. Partes A, B y C de IDEAS.md sobre ORB_NQ, T, Som, Franklin, RQ5 y ES5N; sólo DESC. Los cambios de salida y entrada salen de `edgelab.sdk.variantes`.
RECORRIDO: la posición de grupo se calcula minuto a minuto con lo que cada regla ya hizo al cierre del minuto anterior. Uso: grupo.py CARPETA_LOCAL A|B|C"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / x) for x in ("optimizar_intradia_20261228", "mejorar_todas_20261227", "combinaciones_intradia_20261227")]
from base import tablas  # noqa: E402
from manejo import FIN, entradas, grilla_a  # noqa: E402
from medir import tabla as causas_de  # noqa: E402
from puntaje import t_dia  # noqa: E402
from stop_rz import peor_y_final  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.sdk import en_cuenta as E, senales as S, variantes as V  # noqa: E402

OCHO = ("ORB_NQ", "T", "SOM", "FRANKLIN", "RQ5", "FRANKLIN_ES", "RQ5_ES", "ES5N_ES"); CINCO = OCHO[:5]; CORTE = 20180101


def linea(d, f):
    a, b = f >= CORTE, f < CORTE; return dict(ops=int(a.sum()), neto=d[a].mean(), t=t_dia(d[a], f[a]), antes=d[b].mean(), t_antes=t_dia(d[b], f[b]))


def diferencia(d, w, f, g=None):
    """Media con la etiqueta menos sin ella, con media propia por regla, y su t agrupado por día."""
    z = pd.DataFrame(dict(d=d, w=w.astype(float), f=f, g=0 if g is None else g)).dropna(); z[["d", "w"]] -= z.groupby("g")[["d", "w"]].transform("mean"); q = (z.w ** 2).sum()
    if q < 5: return np.nan, np.nan
    b = (z.d * z.w).sum() / q; e = ((z.d - b * z.w) * z.w).groupby(z.f).sum(); return b, b / ((e ** 2).sum() ** .5 / q)


def azar(d, w, f, g, n=1000):
    """Diferencia al repartir la etiqueta dentro de cada regla y año."""
    r = np.random.default_rng(3); k = pd.factorize(pd.Series(g).astype(str) + (f // 10000).astype(str))[0]; orden = np.lexsort((np.arange(len(k)), k)); G = pd.Series(g).to_numpy(); X = []
    for _ in range(n): s = np.lexsort((r.random(len(k)), k)); v = np.empty(len(k), bool); v[orden] = w[s]; X.append(diferencia(d, v, f, G)[0])
    return np.array(X)


def parte_a(T, D):
    F = []; g, ve = grilla_a(); K = causas_de(D)
    for n, s, M, x in T:
        if n not in ("RQ5", "RQ5_ES", "ES5N_ES"): continue
        d, f = (x.b - x.costo).to_numpy(), x.fecha.to_numpy(); F.append(dict(regla=n, que="de fábrica", bruto=x.b[f >= CORTE].mean(), costo=x.costo[f >= CORTE].mean(), **linea(d, f)))
        z = K[K.regla == n].dropna(subset=["puntaje"]); y, w, h = (z.R - z.costoR).to_numpy(), (z.puntaje >= 7).to_numpy(), z.fecha.to_numpy(); a = h >= CORTE; dif = diferencia(y[a], w[a], h[a]); p = (azar(y[a], w[a], h[a], np.zeros(a.sum())) >= dif[0]).mean(); F += [dict(regla=n, que="7 causas o más", **linea(y[w], h[w]), dif=dif[0], t_dif=dif[1], p=p), dict(regla=n, que="menos de 7", **linea(y[~w], h[~w]))]
        A = V.con_salidas(M, x, g, FIN) - x.costo.to_numpy()[:, None]; _, vb, B = entradas(M, x)
        for q, Z, v, nom in (("mejor salida, año afuera", A, ve, g), ("mejor entrada, año afuera", B, vb, _)): r, _d = V.elegir_afuera(Z, f, v); F.append(dict(regla=n, que=f"{q}: {nom[r['elegida']]}", dentro=r["dentro"], afuera=r["afuera"], t_afuera=r.get("t_afuera", r.get("t")), previo=r["previo"]))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "A_RQ5_ES5N.csv", index=False); print(F.round(3).to_string())


def votos(M, L):
    """Suma de lados abiertos al cierre de cada minuto. Una regla con dos operaciones del mismo lado cuenta un voto."""
    W = np.zeros(M.C.shape, np.int8)
    for x in L:
        w = np.zeros(M.C.shape, np.int8)
        for i, a, b, l in x[["i", "m0", "y0", "lado"]].itertuples(index=False): w[int(i), int(a):int(b)] += int(l)
        W += np.sign(w)
    return W


def grupo(M, W, k, a, unidad):
    """Posición de un contrato: el lado de los votos si suman `k` o más, desde la apertura del minuto siguiente; plana 15:55. Devuelve por sesión neto y peor momento, en `unidad` por punto, y el costo ya restado."""
    c = V.ultimo_conocido(M); o = np.where(np.isfinite(M.O), M.O, np.c_[c[:, :1], c[:, :-1]]); hi, lo = np.where(np.isfinite(M.H), M.H, o), np.where(np.isfinite(M.L), M.L, o); p = np.zeros(W.shape); p[:, 1:] = np.where(np.abs(W[:, :-1]) >= k, np.sign(W[:, :-1]), 0); p[:, FIN:] = 0
    sig = np.c_[o[:, 1:], c[:, -1:]]; r = np.nan_to_num(p * (sig - o)); medio = np.abs(np.diff(p, axis=1, prepend=0)) * a[:, None] / 2; eq = np.cumsum(r - medio, 1); peor = np.nan_to_num(np.where(p > 0, lo - o, np.where(p < 0, o - hi, 0))); m = np.minimum((np.c_[np.zeros(len(p)), eq[:, :-1]] - medio + peor).min(1), 0)
    return p, r, eq[:, -1] * unidad, m * unidad, medio.sum(1) * unidad


def resumen(d, ses):
    z = d[ses >= CORTE]; v = d[ses < CORTE]; e = np.cumsum(z); q = z[z != 0]; return dict(dias_mes=(z != 0).mean() * 21, usd_mes=z.mean() * 21, sharpe=z.mean() / z.std() * 252 ** .5, t=q.mean() / q.std() * len(q) ** .5, caida=(np.maximum.accumulate(np.r_[0, e])[1:] - e).max(), peor_dia=z.min(), antes_sharpe=v.mean() / v.std() * 252 ** .5)


def cuenta(d, m, ses, queda=.5):
    queda = E.lo_que_queda(queda); a = ses >= CORTE; x, y = d[a], m[a]; h = x != 0; q = np.where(h, x[h].mean() * (1 - queda), 0.0); j = E.cuenta(x - q, y - q); return dict(cuenta_mitad=j["neto"], pierde=j["pierde"])


def parte_b(T):
    X = {n: x for n, s, M, x in T}; M = next(M for n, s, M, x in T if n == "T"); q = M.pedidas(); ses = M.ses[q]; ci = pd.Series(M.ultimo(960)).ffill().to_numpy(); u = ci[q][-1] / ci * 2; cst = costos.friccion_rt_usd("MNQ", "base") / u; F, D = [], {}
    def sola(n, stop=0.0):
        U, P = peor_y_final(M, X[n], stop); f = X[n].fecha; return pd.Series(U).groupby(f).sum().reindex(ses, fill_value=0.0).to_numpy(), -pd.Series(P).groupby(f).sum().reindex(ses, fill_value=0.0).to_numpy()
    for n in CINCO: D[n] = sola(n)
    D["las cinco sumadas"] = tuple(sum(D[n][j] for n in CINCO) for j in (0, 1)); W = votos(M, [X[n] for n in CINCO]); R = {}
    for k in (1, 2, 3): p, r, d, m, c = grupo(M, W, k, cst, u); D[f"grupo, {k} votos o más"] = (d[q], m[q]); R[k] = (p, r)
    RZ = [sola("R", .4), sola("Z", .4)]; rz = tuple(sum(v[j] for v in RZ) for j in (0, 1)); D["T+R+Z"] = tuple(D["T"][j] + rz[j] for j in (0, 1))
    for k in (1, 2, 3): D[f"grupo {k} + R+Z"] = tuple(D[f"grupo, {k} votos o más"][j] + rz[j] for j in (0, 1))
    for n, (d, m) in D.items(): F.append(dict(que=n, **resumen(d, ses), **cuenta(d, m, ses)))
    F = pd.DataFrame(F); F.round(3).to_csv(AQUI / "B_GRUPO.csv", index=False); print(F.round(2).to_string()); a = S.ancho_sesion(M); p, r = R[1]; w = np.zeros(W.shape); w[:, 1:] = np.abs(W[:, :-1]); w[:, FIN:] = 0; G = []
    for et, s in (("desde 2018", q & (M.ses >= CORTE)), ("antes", q & (M.ses < CORTE))):
        for k in (1, 2, 3, 4, 5): z = (w[s] == k); x = (r[s] * z).sum(1) / a[s]; h = z.sum(1); b = h > 0; mu = np.nansum(x) / h.sum(); e = (np.nan_to_num(x) - mu * h)[b]; G.append(dict(etapa=et, votos=k, horas=h.sum() / 60, dias=int(b.sum()), rangos_por_hora=mu * 60, t=mu * h.sum() / (e ** 2).sum() ** .5))
    G = pd.DataFrame(G); G.round(4).to_csv(AQUI / "B_POR_VOTOS.csv", index=False); print(G.round(4).to_string()); pd.to_pickle({n: (ses, *v) for n, v in D.items()}, Path(sys.argv[1]) / "GRUPO.pkl")


def parte_c(T):
    L = [(n, s, M, x.assign(regla=n)) for n, s, M, x in T if n in OCHO]; Z = []
    for n, s, M, x in L:
        otras = pd.concat([y for m, r, _, y in L if r == s and m != n]); por = dict(list(otras.groupby("i"))); C = V.ultimo_conocido(M); fallo, acomp, nuevo = np.zeros(len(x), bool), np.zeros(len(x), bool), x.b.to_numpy(float).copy(); toca = np.zeros(len(x), bool)
        for j, (i, a, y, l, e, u, b) in enumerate(x[["i", "m0", "y0", "lado", "e", "a", "b"]].itertuples(index=False)):
            o = por.get(i)
            if o is None: continue
            fallo[j] = ((o.lado == l) & (o.y0 < a) & (o.b < 0)).any(); acomp[j] = ((o.lado == l) & (o.m0 < a) & (o.y0 >= a)).any(); c = o.m0[(o.lado == -l) & (o.m0 > a) & (o.m0 < y)]
            if len(c): k = int(c.min()); toca[j] = True; px = M.O[int(i), k + 1] if np.isfinite(M.O[int(i), k + 1]) else C[int(i), k]; nuevo[j] = l * (px - e) / u if k + 1 < y else b
        Z.append(x.assign(d=x.b - x.costo, fallo=fallo, acomp=acomp, toca=toca, cambio=nuevo - x.b))
    Z = pd.concat(Z, ignore_index=True); F = []; f = Z.fecha.to_numpy(); d = Z.d.to_numpy(); g = Z.regla.to_numpy()
    for e, q in (("desde 2018", f >= CORTE), ("antes", f < CORTE)):
        for c in ("fallo", "acomp"):
            w = Z[c].to_numpy(); b, t = diferencia(d[q], w[q], f[q], g[q]); nulo = azar(d[q], w[q], f[q], g[q]); s = -1 if c == "fallo" else 1; F.append(dict(etapa=e, regla="TODAS", que=c, con=int(w[q].sum()), sin=int((~w[q]).sum()), neto_con=d[q & w].mean(), neto_sin=d[q & ~w].mean(), dif=b, t=t, p=(s * nulo >= s * b).mean()))
            for n in OCHO: k = q & (g == n); b, t = diferencia(d[k], w[k], f[k]) if w[k].sum() > 9 else (np.nan, np.nan); F.append(dict(etapa=e, regla=n, que=c, con=int(w[k].sum()), sin=int((~w[k]).sum()), neto_con=d[k & w].mean(), neto_sin=d[k & ~w].mean(), dif=b, t=t))
        for n in ("TODAS", *OCHO): k = q & Z.toca & ((g == n) | (n == "TODAS")); F.append(dict(etapa=e, regla=n, que="contradicha: salir", con=int(k.sum()), dif=Z.cambio[k].mean(), t=t_dia(Z.cambio[k], Z.fecha[k]) if k.sum() > 9 else np.nan))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "C_ENTRE_REGLAS.csv", index=False); print(F.round(3).to_string())


if __name__ == "__main__":
    D = Path(sys.argv[1]); T = tablas(D); {"A": lambda: parte_a(T, D), "B": lambda: parte_b(T), "C": lambda: parte_c(T)}[sys.argv[2]]()
