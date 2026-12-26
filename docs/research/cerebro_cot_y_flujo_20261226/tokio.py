"""Pista: el S&P y el Dow se mueven con la apertura de Tokio y oro, plata y yen van al revés el resto del día. Vecinos, controles y años. Sólo DESC. Uso: tokio.py
K68: excluye — hereda las sesiones limpias de `cruces.uno`."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from edgelab.costos import friccion_rt_puntos
from edgelab.sdk import senales as Q
from edgelab.sdk.senales import minuto_en_zona

OR, DE = ("ES", "YM", "NQ", "RTY", "NKD"), ("GC", "SI", "6J", "HG", "6E", "6B", "ZN", "ZB", "CL", "ES", "NQ")
COSTO = dict(GC="MGC", SI="SI", HG="HG", CL="MCL", ES="MES", NQ="MNQ")


def datos(s):
    M = Q.cargar_con_pasado(s, ("DESC",)); u = M.S.atr.to_numpy(float); ok = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; desc = M.bloque == "DESC"; P = {k: np.where(ok, M.primera(M.O, k, 5) / u, np.nan) for k in (*range(-355, 0, 15), *range(0, 960, 60), 180, 500, 570, 955)}
    tk = minuto_en_zona(M, "09:00", "Asia/Tokyo"); fila = np.arange(len(u)); j = [M.col(int(k)) for k in tk]; ab = lambda d: np.array([next((x for x in M.O[i, max(0, c + d):c + d + 6] if np.isfinite(x)), np.nan) if c + d >= 0 else np.nan for i, c in zip(fila, j)]) / np.where(ok, u, np.nan)
    P |= {("tk", d): ab(d) for d in (-30, 0, 15, 30, 60, 90, 120)}; return s, pd.DataFrame(P, index=M.ses), pd.Series(desc, M.ses), pd.Series(friccion_rt_puntos(COSTO.get(s, s), "base") / u, M.ses), tk


def t(x): x = x.dropna(); return f"{x.mean():+.3f} (t {x.mean() / x.std() * len(x) ** .5:+.1f}, n {len(x)})"


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: B = {r[0]: r[1:] for r in ex.map(datos, dict.fromkeys(OR + DE))}
    sd = lambda x: x / x.shift(1).rolling(250, min_periods=60).std()
    def senal(o, a, b): return sd(B[o][0][b] - B[o][0][a])
    def res(d, a, b): return (B[d][0][b] - B[d][0][a]).where(B[d][1])
    def regla(z, d, a, b, u=.7): x = res(d, a, b); g = -np.sign(z.reindex(x.index)).where(z.reindex(x.index).abs() > u) * x; return g - B[d][2].reindex(x.index)
    def canasta(z, a, b, ds=("GC", "SI", "6J"), u=.7): return pd.concat([regla(z, d, a, b, u) for d in ds], axis=1).mean(axis=1)
    ix = lambda a, b, os=("ES", "YM"): pd.concat([senal(o, a, b) for o in os], axis=1).mean(axis=1)
    print("horas que Tokio abre (minuto NY):", np.unique(B["ES"][3]))
    print("NETO, señal S&P+Dow, canasta oro+plata+yen, salida 15:55")
    for a in (-355, -295, -265, -250, -235, -220, -205): print(f"  desde {(1440 + a) // 60}:{(1440 + a) % 60:02d}", {f"{(1440 + b) // 60}:{(1440 + b) % 60:02d}": t(canasta(ix(a, b), b, 955)) for b in (-235, -205, -175, -145, -115, -55) if b > a})
    print("Por reloj de Tokio (apertura 09:00):", {(a, b): t(canasta(ix(("tk", a), ("tk", b)), ("tk", b), 955)) for a, b in ((-30, 0), (0, 15), (0, 30), (0, 60), (0, 90), (0, 120), (-30, 60))})
    z = ix(-235, -175); print("salidas:", {f"{b // 60:02d}:{b % 60:02d}": t(canasta(z, -175, b)) for b in (0, 180, 300, 500, 570, 720, 840, 955)}); print("umbral:", {u: t(canasta(z, -175, 955, u=u)) for u in (0, .3, .5, .7, 1, 1.5, 2)})
    print("origen:", {o: t(canasta(senal(o, -235, -175), -175, 955)) for o in OR}); print("destino:", {d: t(regla(z, d, -175, 955)) for d in DE})
    propio = sd(pd.concat([B[d][0][-175] - B[d][0][-235] for d in ("GC", "SI", "6J")], axis=1).mean(axis=1)); print("control, a favor del propio movimiento de la canasta:", t(-canasta(propio, -175, 955)), "| en contra:", t(canasta(propio, -175, 955)))
    c = canasta(z, -175, 955).dropna(); y = c.index // 10000; print("por año", c.groupby(y).agg(["size", "mean", "sum"]).round(3).T.to_string()); print("pares", t(c[y % 2 == 0]), "impares", t(c[y % 2 == 1]), "desde 2020", t(c[y >= 2020]), "sin 10 mejores", t(c.sort_values()[:-10]))
    s = np.sign(z.reindex(c.index)); print("índice sube (vende)", t(c[s > 0]), "índice baja (compra)", t(c[s < 0])); A = z; g = np.random.default_rng(1)
    f = [canasta(pd.Series(np.roll(A.to_numpy(), int(k)), A.index), -175, 955).dropna() for k in g.integers(20, len(A) - 20, 300)]; v = np.array([x.mean() for x in f]); print("azar (calendario corrido): media", v.mean().round(4), "p", (v >= c.mean()).mean())
