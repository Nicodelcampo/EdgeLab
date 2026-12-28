"""Pares de estados del cerebro que se potencian. Uso: cerebro_pares.py. Escribe CEREBRO_PARES.csv."""
# K68: excluye — lee la memoria de operaciones ya armadas y los estados de `sinapsis`, que descartan el empalme.
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sinapsis import memoria as ME, neuronas as NE, red as SI
AQ = Path(__file__).resolve().parent; RAIZ = AQ.parents[2]


def potencia(Y, Z, I, J, minimo=10):
    """z de la potencia de cada par por estrategia: con los dos − con uno − con otro + con ninguno."""
    f = np.isfinite(Y).astype(np.float32); y = np.nan_to_num(Y).astype(np.float32); Z = Z.astype(np.float32); P = Z[:, I] * Z[:, J]; n1, s1 = f @ Z, y @ Z; n11, s11 = f @ P, y @ P; N, S = f.sum(1, keepdims=True), y.sum(1, keepdims=True); n10, s10, n01, s01 = n1[:, I] - n11, s1[:, I] - s11, n1[:, J] - n11, s1[:, J] - s11; n00, s00 = N - n11 - n10 - n01, S - s11 - s10 - s01; ns = (n11, n10, n01, n00)
    with np.errstate(all="ignore"): v = s11 / n11 - s10 / n10 - s01 / n01 + s00 / n00; e = np.sqrt(sum(1 / n for n in ns)); return np.where(np.minimum.reduce(ns) >= minimo, v / e, np.nan)


def juntar(z, campana):
    """Promedio por campaña y después entre campañas, con su z (campañas como observaciones)."""
    u = pd.DataFrame(z).groupby(campana).mean().to_numpy(); n = np.isfinite(u).sum(0)
    with np.errstate(all="ignore"): m = np.nanmean(u, 0); return np.where(n >= 4, m, np.nan), np.where(n >= 4, m / np.nanstd(u, 0, ddof=1) * np.sqrt(n), np.nan), n


if __name__ == "__main__":
    t0 = time.time(); M, _, _ = ME.cargar(RAIZ); Zt, fam = NE.cargar(RAIZ); q = np.isin(M.ses, Zt.index); Y, ses = M.Y[:, q], M.ses[q]; Zt = Zt.loc[ses]; Z = Zt.to_numpy(np.float32); nom = np.array(list(Zt)); I, J = np.triu_indices(Z.shape[1], 1); R = np.corrcoef(Z.T); k = np.array([a[:-1] != b[:-1] for a, b in zip(nom[I], nom[J])]) & (np.abs(R[I, J]) < .5); I, J = I[k], J[k]; print(len(Y), "estrategias", len(nom), "estados", len(I), "pares", len(ses), "sesiones"); g0 = np.random.default_rng(5).choice(np.arange(60, len(Z) - 60), 24, replace=False)
    clases = {"INDICES": M.clase == "INDICES", "RESTO": M.clase != "INDICES"}
    def corr(a, b): o = np.isfinite(a) & np.isfinite(b); return np.corrcoef(a[o], b[o])[0, 1] if o.sum() > 50 else np.nan
    def examen(g):
        W = np.roll(Z, g, axis=0); out = {}
        for c, f in SI.CORTES.items():
            m = f(ses // 10000); a, b = potencia(Y[:, m], W[m], I, J), potencia(Y[:, ~m], W[~m], I, J)
            for n, h in clases.items(): out[(n, "cada estrategia", c)] = corr(a[h], b[h]); out[(n, "promedio de campañas", c)] = corr(juntar(a[h], M.campana[h])[0], juntar(b[h], M.campana[h])[0])
        return out
    with ThreadPoolExecutor(2) as ex: E = pd.DataFrame(list(ex.map(examen, (0, *g0))))
    for n in clases:
        for v in ("cada estrategia", "promedio de campañas"): x = E[[c for c in E if c[0] == n and c[1] == v]].to_numpy(); r = x.mean(1); print(f"{n:8} {v:22} real {r[0]:+.3f} por corte {np.round(x[0], 3)} | gemelos 95 % {np.quantile(r[1:], .95):+.3f}, máximo {r[1:].max():+.3f} | le gana a {(r[1:] < r[0]).mean():.0%}")
    z = potencia(Y, Z, I, J); L = []
    for n, h in clases.items(): a, t, c = juntar(z[h], M.campana[h]); L.append(pd.DataFrame(dict(clase=n, a=nom[I], b=nom[J], z_medio=a, t=t, campanas=c)))
    L = pd.concat(L).dropna(); L = L[L.campanas >= 6]; L = L.iloc[np.argsort(-np.abs(L.z_medio) * np.sqrt(L.campanas))]; L.head(200).round(3).to_csv(AQ / "CEREBRO_PARES.csv", index=False); print(L.head(16).round(2).to_string(index=False)); print(round(time.time() - t0), "s")
