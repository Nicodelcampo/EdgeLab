"""K68: excluye — la sesión del empalme y la siguiente; las medias van sobre precios sin escalones. Partes 1 y 2 de IDEAS.md: qué condición de O trabaja y siete causas, en ES, NQ, YM y RTY; sólo DESC. Uso: causas_o.py CARPETA_MODULOS CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "grupo_rupturas_20261228")]
from grupo import CORTE, diferencia, tablas  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402
from edgelab.sdk.filtros import corrimiento  # noqa: E402

CAUSAS = ("VENDIERON", "CIERRE_VENDEDOR", "DIA_CALMO", "VIX_BAJA", "TENDENCIA_LARGA", "TODOS", "NO_ESTIRADO")


def noches(s, k):
    """Una fila por noche: resultado neto 18:05 a 9:30 en rangos medios y lo que se sabía al cierre de la víspera."""
    M = S.cargar_con_pasado(s, ("DESC",)); a = S.ancho_sesion(M); e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; ci = M.ultimo(960); c = pd.Series(ci - corrimiento(M)); m20 = c.rolling(20).mean(); h, l = M.rango(570, 960); R = pd.Series(h - l); med = R.shift(1).rolling(20).mean(); hs, ls = M.rango(S.M0, 1019); T = pd.Series(hs - ls); v = S._vix_sobre_media(M)
    d = dict(sobre=c > m20, sube=m20 > m20.shift(6), quieto_ayer=(T <= 1.5 * T.shift(1).rolling(20).mean()).shift(1, fill_value=False), VENDIERON=ci < M.primera(M.O, 570, 5), CIERRE_VENDEDOR=ci < M.ultimo(930), DIA_CALMO=R < med, VIX_BAJA=v < 1, TENDENCIA_LARGA=c > c.rolling(200).mean(), NO_ESTIRADO=(c - m20) < 1.5 * a); hay = np.isfinite(ci) & np.isfinite(m20.shift(6)) & np.isfinite(v) & np.isfinite(c.rolling(200).mean())
    X = pd.DataFrame({q: M.previo(np.asarray(w, float)) for q, w in d.items()}); X["lunes"] = pd.to_datetime(M.ses.astype(str)).dayofweek == 0; X["fecha"], X["regla"], X["i"] = M.ses, s, np.arange(len(M.ses)); en, sa = M.primera(M.O, -355, 10), M.primera(M.O, 570, 5); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; fr = costos.friccion_rt_usd(k, "base") / (costos.tick_value_usd(k) / costos.tick_size(k)); X["bruto"] = (sa - en) / a; X["d"] = X.bruto - fr * en / hoy / a
    return X[M.pedidas() & ~e & (M.previo(hay) == 1) & np.isfinite(X.d) & (M.ses >= 20100601)]


def supera(d, w, f, g, b, n=1000):
    """Parte de los repartos al azar de la etiqueta, dentro de cada índice y año, que igualan `b`. Igual que `grupo.azar`, sin rehacer lo que el reparto no cambia."""
    r = np.random.default_rng(3); k = pd.factorize(pd.Series(g).astype(str) + (f // 10000).astype(str))[0]; orden = np.lexsort((np.arange(len(k)), k)); y = pd.Series(d); y = (y - y.groupby(g).transform("mean")).to_numpy(); v = pd.Series(w.astype(float)); q = ((v - v.groupby(g).transform("mean")) ** 2).sum(); y = y[orden]
    return np.mean([y @ w[np.lexsort((r.random(len(k)), k))] / q >= b for _ in range(n)])


def fila(que, z, w):
    F = dict(que=que)
    for et, q in (("", z.fecha >= CORTE), ("_antes", z.fecha < CORTE)):
        y, u = z[q], w[q]; b, t = diferencia(y.d.to_numpy(), u, y.fecha.to_numpy(), y.regla.to_numpy()); F |= {f"n{et}": int(u.sum()), f"con{et}": y.d[u].mean(), f"sin{et}": y.d[~u].mean(), f"dif{et}": b, f"t{et}": t, f"p{et}": supera(y.d.to_numpy(), u, y.fecha.to_numpy(), y.regla.to_numpy(), b)}
    return F


def main(todas, local):
    X = pd.concat([noches(s, k) for s, k in (("ES", "MES"), ("NQ", "MNQ"), ("YM", "MYM"), ("RTY", "M2K"))], ignore_index=True); b = lambda n: X[n].to_numpy() == 1
    g = X.assign(q=b("sobre") & b("sube")).groupby("fecha").q; X["TODOS"] = (g.transform("sum") == g.transform("size")).astype(float); sen = b("sobre") & b("sube") & b("quieto_ayer") & ~X.lunes.to_numpy(); X["sen"] = sen; X["puntaje"] = X[list(CAUSAS)].sum(axis=1)
    o = next(x for n, s, M, x in tablas(todas) if n == "O"); q = X[X.regla == "NQ"]; f = set(o.fecha); print("igual que el módulo:", (q.sen == q.fecha.isin(f)).mean().round(4), "noches", int(q.sen.sum()), int(q.fecha.isin(f).sum()))
    P = {"O entera": sen, "sin exigir sobre la media": b("sube") & b("quieto_ayer") & ~X.lunes, "sin exigir que la media suba": b("sobre") & b("quieto_ayer") & ~X.lunes, "sin exigir calma ayer": b("sobre") & b("sube") & ~X.lunes, "también el domingo": b("sobre") & b("sube") & b("quieto_ayer"), "sólo sobre la media": b("sobre"), "sólo la media sube": b("sube"), "sólo calma ayer": b("quieto_ayer"), "sólo no domingo": ~X.lunes}
    A = pd.DataFrame([fila(n, X, np.asarray(w, bool)) for n, w in P.items()]); A.round(4).to_csv(AQUI / "CONDICIONES.csv", index=False); print(A.round(3).to_string())
    Y = X[X.sen].reset_index(drop=True); B = []
    for ms, Z in (("cuatro", Y), ("NQ", Y[Y.regla == "NQ"])): B += [fila(f"{ms}: {n}", Z, Z[n].to_numpy() == 1) for n in CAUSAS] + [fila(f"{ms}: 4 causas o más", Z, Z.puntaje.to_numpy() >= 4)]
    N = X[~X.sen]; B += [fila(f"fuera de O: {n}", N, N[n].to_numpy() == 1) for n in CAUSAS]; B = pd.DataFrame(B); B.round(4).to_csv(AQUI / "CAUSAS.csv", index=False); print(B.round(3).to_string()); print(Y[Y.fecha >= CORTE].groupby("puntaje").d.agg(["count", "mean"]).round(3).T.to_string()); X.to_pickle(Path(local) / "O_NOCHES.pkl")


if __name__ == "__main__": main(Path(sys.argv[1]), sys.argv[2])
