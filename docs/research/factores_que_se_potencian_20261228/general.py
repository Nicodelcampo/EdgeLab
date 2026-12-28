"""Elegir por conducta general o por casilla: cuánto se conserva afuera, contra 200 sorteos que dan vuelta días enteros en todos los mercados a la vez. Uso: general.py <matriz.npz>. Escribe GENERAL.csv."""
# K68: ajusta — usa la matriz de `matriz.py`, sin salto de contrato ni sesiones de empalme.
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import matriz as MA
import repite as RE
NH, NC, NQ, G = RE.NH, RE.NC, RE.NQ, 200


def por_dia(w, u):
    """Suma y cantidad por fecha de cada regla, sobre el calendario común `u`."""
    r, X, i = w["r"], w["X"], np.searchsorted(u, w["f"]); P = np.ones((len(r), len(RE.TODAS)), np.float32)
    for k in range(3): j = [z for z, t in enumerate(RE.TODAS) if len(t) > k]; P[:, j] *= X[:, [RE.TODAS[z][k] for z in j]]
    c0 = np.r_[0, np.flatnonzero(np.diff(i)) + 1]; S, n = np.zeros((2, len(u), len(RE.TODAS)), np.float32); S[i[c0]] = np.add.reduceat(P * r[:, None], c0, 0); n[i[c0]] = np.add.reduceat(P, c0, 0); return S, n, float(w["c"].mean())


def lado(S, n, m, moneda):
    """Promedio y t por regla en los días `m`: la primera fila es lo real, el resto los sorteos."""
    N = n[m].sum(0)
    with np.errstate(all="ignore"): s = moneda[:, m] @ S[m]; return s / N, s / np.sqrt((S[m] ** 2).sum(0)), (n[m] > 0).sum(0)


if __name__ == "__main__":
    t0 = time.time(); Z = {k: v for k, v in np.load(sys.argv[1]).items()}; u = np.unique(Z["fecha"]); K = [(h, c, q) for h in range(NH) for c in range(NC) for q in range(NQ)]; mon = np.random.default_rng(9).choice(np.float32([-1, 1]), (G + 1, len(u))); mon[0] = 1; pd.set_option("display.width", 200); F, A = [], []
    with ThreadPoolExecutor(4) as ex: C = dict(zip(K, ex.map(lambda k: por_dia(MA.celda(Z, *k), u), K)))
    niveles = {"casilla": lambda h, c, q: (h, c, q), "clase, todas las horas": lambda h, c, q: (h, c), "hora, todas las clases": lambda h, c, q: (h, q), "todo junto": lambda h, c, q: (h,)}; cos = np.mean([c[2] for c in C.values()])
    for nv, k in niveles.items():
        g = {}
        for x in K: g.setdefault(k(*x), []).append(x)
        for corte, f in MA.CORTES.items():
            m = f(u // 10000); num = {}; ent = {}
            for ks, v in g.items():
                S, n = (sum(C[x][i] for x in v) for i in (0, 1)); (b, t, d), (bf, _, df) = lado(S, n, m, mon), lado(S, n, ~m, mon); ok = (d >= 80) & (df >= 40); e = np.sign(b) * bf; ent[ks] = (b, bf, ok)
                for nom, q in (("t de 2 a 3", (np.abs(t) > 2) & (np.abs(t) <= 3)), ("t más de 3", np.abs(t) > 3), ("t > 2 y paga el costo", (np.abs(t) > 2) & (np.abs(b) > cos))): q = q & ok; z = np.array([np.where(q, np.abs(b), 0).sum(1), np.where(q, np.nan_to_num(e), 0).sum(1), q.sum(1)]); num[nom] = num.get(nom, 0) + z
            for nom, z in num.items(): F.append(dict(nivel=nv, elige=nom, corte=corte, z=z))
            if nv == "casilla":          # rasgo «otras clases»: el resto de los mercados, a la misma hora, va para el mismo lado
                r = 0
                for (h, c, q), (b, bf, ok) in ent.items():
                    o = np.nanmean([ent[h, j, q][0] for j in range(NC) if j != c], 0); p = ok & (np.abs(b) > cos); s = np.sign(b); si = p & (s * o > .01); no = p & (s * o < 0); r = r + np.array([np.where(si, np.abs(b), 0).sum(1), np.where(si, s * bf, 0).sum(1), np.where(no, np.abs(b), 0).sum(1), np.where(no, s * bf, 0).sum(1)])
                A.append(r)
    L = []
    for (nv, nom), x in pd.DataFrame(F).groupby(["nivel", "elige"], sort=False):
        z = np.stack(list(x.z)); con = np.nanmean(z[:, 1] / np.maximum(z[:, 0], 1e-9), 0); L.append(dict(nivel=nv, elige=nom, reglas=z[:, 2, 0].mean(), antes=(z[:, 0, 0] / np.maximum(z[:, 2, 0], 1)).mean(), afuera=(z[:, 1, 0] / np.maximum(z[:, 2, 0], 1)).mean(), conserva=con[0], peor_corte=(z[:, 1, 0] / np.maximum(z[:, 0, 0], 1e-9)).min(), azar_95=np.quantile(con[1:], .95), le_gana_a=(con[1:] < con[0]).mean(), reglas_azar=z[:, 2, 1:].mean()))
    L = pd.DataFrame(L); print(f"costo medio {cos:.3f}"); print(L.round(3).to_string(index=False)); a = np.stack(A); si, no = (a[:, 1] / a[:, 0]).mean(0), (a[:, 3] / a[:, 2]).mean(0); d = si - no; print(f"otras clases van igual: conserva {si[0]:.1%} (azar 95 % {np.quantile(si[1:], .95):.1%}); van al revés {no[0]:.1%}; diferencia {d[0]:.1%}, le gana a {(d[1:] < d[0]).mean():.0%} del azar")
    L = pd.concat([L, pd.DataFrame([dict(nivel="casilla", elige="otras clases igual", conserva=si[0], azar_95=np.quantile(si[1:], .95), le_gana_a=(si[1:] < si[0]).mean()), dict(nivel="casilla", elige="otras clases al revés", conserva=no[0], azar_95=np.quantile(no[1:], .95), le_gana_a=(no[1:] < no[0]).mean())])]); L.round(4).to_csv(AQ / "GENERAL.csv", index=False); print(round(time.time() - t0), "s")
