"""Qué pares se potencian en todos los mercados a la vez, contra el mejor par de 200 sorteos por día. Uso: cuales.py <matriz.npz>. Escribe CUALES.csv."""
# K68: ajusta — usa la matriz de `matriz.py`, sin salto de contrato ni sesiones de empalme.
import sys, time
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import matriz as MA
Z = {k: v for k, v in np.load(sys.argv[1]).items()}; t0 = time.time(); u = np.unique(Z["fecha"]); G = 200; mon = np.random.default_rng(4).choice(np.float32([-1, 1]), (G + 1, len(u))); mon[0] = 1; PA = list(combinations(range(len(MA.COND)), 2)); an = u // 10000; ALC = {"todos": range(5), "indices": (0,), "resto": range(1, 5)}


def uno(h):
    """Un hecho: contraste de cada par por día, juntando horas y clases a partes iguales por operación; error por día."""
    out = []
    for nom, cl in ALC.items():
        L = [MA.celda(Z, h, c, q) for c in cl for q in range(4)]; r = np.concatenate([w["r"] - w["r"].mean() for w in L]); X = np.concatenate([w["X"] for w in L]); i = np.searchsorted(u, np.concatenate([w["f"] for w in L])); c = np.concatenate([w["c"] for w in L]); r0 = np.concatenate([w["r"] for w in L])
        for a, b in PA:
            if h in (a, b): continue
            k = [X[:, 2 * a + x] * X[:, 2 * b + y] for x, y in ((0, 0), (1, 0), (0, 1), (1, 1))]; n = [v.sum() for v in k]
            if min(n) < 300: continue
            w = k[0] / n[0] - k[1] / n[1] - k[2] / n[2] + k[3] / n[3]; d = np.bincount(i, w * r, len(u)); z = mon @ d / np.sqrt((d ** 2).sum()); m = k[0] > 0; j = np.bincount(i[m], r0[m], len(u)); f = lambda q: r0[m & q].mean(); y = an[i]
            out.append((dict(donde=nom, hecho=MA.HECHOS[h], a=MA.COND[a], b=MA.COND[b], ops=int(n[0]), los_dos=f(True), solo_a=r0[(X[:, 2 * a] > 0) & (k[0] == 0)].mean(), solo_b=r0[(X[:, 2 * b] > 0) & (k[0] == 0)].mean(), ninguno=r0[k[3] > 0].mean(), costo=c[m].mean(), t_potencia=z[0], t_los_dos=j.sum() / np.sqrt((j ** 2).sum()), pares=f(y % 2 == 0), impares=f(y % 2 == 1), de20=f(y >= 2020)), z))
    return out


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: R = [x for v in ex.map(uno, range(5)) for x in v]
    T = pd.DataFrame([a for a, _ in R]); S = np.abs(np.array([z for _, z in R], np.float32)); pd.set_option("display.width", 250)
    for nom in ALC:
        k = (T.donde == nom).to_numpy(); mx = S[k].max(0); T.loc[k, "p_familia"] = [(mx[1:] >= v).mean() for v in S[k, 0]]; print(nom, "pares", k.sum(), "| mayor t real", round(float(mx[0]), 2), "| azar 95 %", round(float(np.quantile(mx[1:], .95)), 2), "| cuántos pasan |t|>2:", int((S[k, 0] > 2).sum()), "azar", round(float((S[k][:, 1:] > 2).sum(0).mean()), 1), "95 %", np.quantile((S[k][:, 1:] > 2).sum(0), .95))
        x = T[k].iloc[np.argsort(-S[k, 0])].head(12); print(x.drop(columns="donde").round(3).to_string(index=False))
    T.iloc[np.argsort(-S[:, 0])].head(300).round(4).to_csv(AQ / "CUALES.csv", index=False); print(round(time.time() - t0), "s")
