"""K68: excluye — la sesión del empalme y la siguiente. Parte B de IDEAS.md: segunda ruptura de la tarde y quiebre fallido hacia abajo; sólo DESC.
RECORRIDO: stop y salida por `variantes.camino`; las señales usan minutos ya cerrados. Uso: nuevas.py CARPETA_GRUPO"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "grupo_rupturas_20261228")]
from grupo import CORTE, linea, tablas  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.sdk import en_cuenta as E, senales as S, variantes as V  # noqa: E402

c = lambda m: m - S.M0; STOP, FIN = .3, 955 - S.M0


def cerrar(M, s, F):
    """Entra en la apertura del minuto; devuelve bruto y neto en rangos medios con el costo de hoy."""
    C = V.ultimo_conocido(M); a, e = S.ancho_sesion(M), M.empalme.copy(); e[1:] |= M.empalme[:-1]; ci = M.ultimo(960); hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; k = E.contrato(s); fr = costos.friccion_rt_usd(k, "base") / (costos.tick_value_usd(k) / costos.tick_size(k)); R = []
    for i, m, l, g in F:
        p = M.O[i, m]
        if e[i] or not M.pedidas()[i] or not np.isfinite(p + a[i]): continue
        b = V.camino(M.H, M.L, M.O, i, m, FIN, float(l), p, a[i], STOP, 0.0, l * (C[i, FIN - 1] - p) / a[i]); b = b if np.isfinite(b) else l * (C[i, FIN - 1] - p) / a[i]; R.append((M.ses[i], s, l, g, b, b - fr * p / hoy / a[i]))
    return pd.DataFrame(R, columns=["fecha", "mercado", "lado", "senal", "bruto", "neto"])


def tarde(M, ops):
    """Primera vez, 12:30 a 15:00, que un minuto cierra más allá del extremo de 9:30-12:30. `senal`: el grupo ya cerró una perdedora y va perdiendo."""
    h, l = M.rango(570, 750); w = ops[ops.y0.between(0, c(750) - 1)]; w = w.assign(n=w.b - w.costo); z = w.groupby("i").n.agg(["sum", "min"]); mal = set(z.index[(z["sum"] < 0) & (z["min"] < 0)]); F = []
    for i in np.flatnonzero(np.isfinite(h) & M.pedidas()):
        x = M.C[i, c(750):c(900)]; t = np.flatnonzero((x > h[i]) | (x < l[i]))
        if len(t): F.append((i, c(750) + t[0] + 1, 1 if x[t[0]] > h[i] else -1, i in mal))
    return F


def fallido(M):
    """Cierra fuera del rango 9:30-10:00 entre 10:00 y 12:00 y vuelve a cerrar pasando su mitad antes de las 13:00. `senal`: quiebre hacia abajo, se compra."""
    h, l = M.rango(570, 600); F = []
    for i in np.flatnonzero(np.isfinite(h) & M.pedidas()):
        x = M.C[i, c(600):c(780)]; mi = (h[i] + l[i]) / 2
        for q, lado in ((x < l[i], 1), (x > h[i], -1)):
            t = np.flatnonzero(q[:120])
            if not len(t): continue
            v = np.flatnonzero(lado * (x[t[0]:] - mi) > 0)
            if len(v): F.append((i, c(600) + t[0] + v[0] + 1, lado, lado > 0))
    return F


def main(D):
    T = {n: (M, x) for n, s, M, x in tablas(D)}; M = T["T"][0]; ops = pd.concat([T[n][1] for n in ("T", "R", "Z", "ORB_NQ")]); G = pd.read_pickle(D / "GRUPO.pkl"); g = pd.Series(G["T+R+Z"][1] + G["ORB_NQ"][1], index=G["T"][0]); B = {"segunda ruptura de la tarde": cerrar(M, "NQ", tarde(M, ops)), "quiebre fallido": pd.concat([cerrar(S.cargar_con_pasado(s, ("DESC",)), s, fallido(S.cargar_con_pasado(s, ("DESC",)))) for s in ("NQ", "ES", "YM", "RTY")])}; F = []
    for n, x in B.items():
        for q, y in ((True, x[x.senal]), (False, x[~x.senal])):
            for m in ("todos", *(x.mercado.unique() if x.mercado.nunique() > 1 else ())):
                z = y if m == "todos" else y[y.mercado == m]; f = z.fecha.to_numpy(); a = z[z.fecha >= CORTE]; v = g.reindex(a.fecha).to_numpy(); F.append(dict(regla=n, que="señal" if q else "control", mercado=m, bruto=a.bruto.mean(), **linea(z.neto.to_numpy(), f), dias_mes=a.fecha.nunique() / 60, dia_malo=a.neto[v < 0].mean(), dia_bueno=a.neto[v >= 0].mean()))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "NUEVAS.csv", index=False); print(F.round(3).to_string()); pd.to_pickle(B, D / "NUEVAS.pkl")


if __name__ == "__main__": main(Path(sys.argv[1]))
