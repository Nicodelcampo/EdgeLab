"""¿El movimiento previo de un mercado anticipa las horas siguientes de otro? 15 futuros, 20 años, sólo DESC. Misma grilla que `flujo.py`, con precio. Uso: cruces.py <carpeta>.
K68: excluye — entra y sale en la misma sesión; no usa la sesión con empalme, la siguiente ni la que sigue a un hueco."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.costos import friccion_rt_puntos
from edgelab.sdk import senales as Q

MK = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC", "SI": "SI", "HG": "HG", "CL": "MCL", "NG": "NG", "ZN": "ZN", "ZB": "ZB", "6E": "6E", "6B": "6B", "6J": "6J", "NKD": "NKD"}
HORAS = (-180, 180, 500, 570, 600, 630, 720, 840, 900); VENTANAS = (30, 60, 180, 9999); SALIDAS = (60, 180, 9999); CIERRE = 955          # minutos de Nueva York; −180 = 21:00


def uno(s: str):
    M = Q.cargar_con_pasado(s, ("DESC",)); u = M.S.atr.to_numpy(float); ok = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; desc = M.bloque == "DESC"; c = friccion_rt_puntos(MK[s], "base"); S, R = {}, {}
    pas = lambda x: pd.DataFrame(x).shift(1).rolling(250, min_periods=60).std().to_numpy()[:, 0]
    for h in HORAS:
        e = M.primera(M.O, h, 5)
        for w in VENTANAS:
            a = max(-360, h - w)
            if w != 9999 and a == -360: continue
            x = np.where(ok, (M.ultimo(h, a) - M.primera(M.O, a, 5)) / u, np.nan); S[h, w] = x / pas(x)          # en desvíos de ese mismo tramo, sólo con pasado
        for z in SALIDAS:
            if z != 9999 and h + z >= CIERRE: continue
            R[h, z] = (np.where(ok & desc, (M.primera(M.O, min(h + z, CIERRE), 5) - e) / u, np.nan), np.where(ok & desc, c / u, np.nan))
    return s, M.ses, S, R


def tstat(S, X):
    d = np.where(np.abs(S) > .7, np.sign(S), np.nan) * X; n = np.isfinite(d).sum(0); mu = np.nanmean(d, 0); return mu, mu / np.nanstd(d, 0, ddof=1) * np.sqrt(n), n


def corridas(a): g, A, X = a; return tstat(np.roll(A, g, 0), X)[1]


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: B = {}; [B.__setitem__(r[0], r[1:]) for r in ex.map(uno, MK)]
    todas = np.unique(np.concatenate([b[0] for b in B.values()])); en = lambda s, x: (lambda y: (y.__setitem__(np.searchsorted(todas, B[s][0]), x), y)[1])(np.full(len(todas), np.nan, np.float32))
    P, A, X, K = [], [], [], []
    for o in MK:
        for (h, w), x in B[o][1].items():
            a = en(o, x)
            for t in MK:
                for (h2, z), (r, k) in B[t][2].items():
                    if h2 == h: P.append((o, h, w, t, z)); A.append(a); X.append(en(t, r)); K.append(np.nanmean(k))
    A, X = np.stack(A, 1), np.stack(X, 1); f = np.isfinite(X).any(1); A, X, y = A[f], X[f], todas[f] // 10000; mu, t, n = tstat(A, X); T = pd.DataFrame(P, columns="origen hora ventana mercado salida".split()).assign(ops=n, bruto=mu, t=t, costo=K)
    for q, z in dict(h2013=y < 2014, a2014_19=(y > 2013) & (y < 2020), d2020=y >= 2020).items(): T[q] = tstat(A[z], X[z])[0]
    T["neto"] = T.bruto.abs() - T.costo; ok = (T.ops >= 200).to_numpy(); Y = np.array([corridas((g, A, X)) for g in np.random.default_rng(3).choice(np.arange(60, len(A) - 60), 12, replace=False)]); prop = (T.origen == T.mercado).to_numpy(); pd.set_option("display.width", 230)
    print("sesiones", len(A), "celdas", ok.sum())
    for nom, q in {"propio": prop & ok, "de otro mercado": ~prop & ok}.items():
        a = T.t[q].abs(); mx = np.nanmax(np.abs(Y[:, q]), 1); print(f"{nom}: {q.sum()} celdas; |t|>3 {(a > 3).mean():.4f} (corridas {np.nanmean(np.abs(Y[:, q]) > 3):.4f}); t máx {a.max():.2f} (corridas mediana {np.median(mx):.2f}, máx {mx.max():.2f}); bruto mayor al costo {(T.neto[q] > 0).mean():.3f}")
        sg = np.sign(T.bruto); z = T[q & (T.neto > 0) & (sg * T.h2013 > 0) & (sg * T.a2014_19 > 0) & (sg * T.d2020 > 0)]; print(z.reindex(z.t.abs().sort_values(ascending=False).index).head(22).round(3).to_string(index=False))
        z = T[q & (sg * T.d2020 > 2 * T.costo) & (T.t.abs() > 2.5)]; print("  desde 2020 el doble del costo:", len(z))
    T.round(5).to_csv(Path(sys.argv[1]) / "CRUCES.csv", index=False, lineterminator="\n")
