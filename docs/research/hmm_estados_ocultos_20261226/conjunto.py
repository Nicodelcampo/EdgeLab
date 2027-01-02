"""Prueba E: un estado oculto de miedo, crédito, tendencia y precio juntos, como freno de las estrategias de índices guardadas. Uso: conjunto.py"""
# K68: excluye — series de estados de edgelab/sinapsis (sólo pares contiguos) y operaciones ya medidas.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import hmm as Z
from edgelab.sinapsis import neuronas as NE
CORTES = (2013, 2016, 2019, 2022, 2025, 2028); JUEGOS = dict(corto=["vix", "SPY_20", "rango"], todo=["vix", "vix9d_vix", "HYG_IEF_5", "SPY_20", "EWG_20", "rango", "cambio3"])


def datos():
    z = np.load(sorted(Path("data/sinapsis").glob("memoria_*.npz"))[-1], allow_pickle=True); f = z["clase"] == "INDICES"; Y = pd.DataFrame(z["Y"][f]).groupby(z["campana"][f]).mean(); ses = z["ses"]
    E, _ = NE._externas(Path("data")); t = pd.to_datetime(ses.astype(str)).to_numpy(); k = np.searchsorted(E.index.to_numpy(), t, side="left") - 1; X = pd.DataFrame(E.to_numpy()[np.maximum(k, 0)], index=ses, columns=E.columns)          # último cierre anterior a la sesión
    P = NE._mercado("ES")[1].reindex(ses); X["rango"], X["cambio3"] = NE.puesto(P["rango"]), NE.puesto(P["cambio3"]); return ses, X, Y.mean().to_numpy(), Y.notna().sum().to_numpy()


def corre(x):
    ses, X, y, juego, K, giro = x; q = np.isfinite(y); W = np.roll(X[JUEGOS[juego]].fillna(0).to_numpy(float), giro, 0); f, g = np.full(len(y), np.nan), np.zeros(len(y))
    for h, s in zip(CORTES[:-1], CORTES[1:]):
        en, te = ses < h * 10000 - 8800, (ses >= h * 10000) & (ses < s * 10000); e = W[en].mean(0), W[en].std(0) + 1e-9; V = (W - e[0]) / e[1]; r = np.arange(len(V)) == 0
        if K > 0: U = Z.filtrar(V, r, *Z.ajustar(V[en], r[en], K, 3)[:4])[0]
        elif K == 0: U = np.c_[np.ones(len(V)), V]
        else: U = np.eye(3)[np.digitize(V[:, 0], np.quantile(V[en, 0], [1 / 3, 2 / 3]))]          # VIX solo, en tercios
        a = en & q; m = y[a].mean(); w = np.linalg.lstsq(U[a].T @ U[a] + np.eye(U.shape[1]) * 20, U[a].T @ (y[a] - m), rcond=None)[0]; f[te] = U[te] @ w; g[te] = np.digitize(f[te], np.quantile(U[a] @ w, [1 / 3, 2 / 3])) if K >= 0 else U[te] @ np.argsort(np.argsort(w))          # tres valores posibles: se ordenan
    o = q & np.isfinite(f); an = ses // 10000; b = lambda c: y[o & c & (g == 2)].mean() - y[o & c & (g == 0)].mean(); t = np.ones(len(y), bool)
    return juego, K, giro, np.corrcoef(f[o], y[o])[0, 1], b(t), y[o & (g == 2)].mean(), y[o & (g == 0)].mean(), b(an < 2020), b(an >= 2020), (g[o] == 2).mean()


if __name__ == "__main__":
    ses, X, y, n = datos(); y = np.where(n >= 3, y, np.nan); G = (0, *range(140, len(ses) - 140, 77)); T = [(ses, X, y, j, K, g) for j in JUEGOS for K in (-1, 0, 2, 3, 4, 5) if not (K < 0 and j == "todo") for g in G]
    with Pool(4) as p: R = pd.DataFrame(p.map(corre, T, chunksize=4), columns="juego K giro corr brecha bueno malo brecha_pre20 brecha_de20 dias_buenos".split())
    print("días", int(np.isfinite(y).sum()), "gemelos", len(G) - 1); L = []
    for (j, K), g in R.groupby(["juego", "K"]): a, b = g[g.giro == 0].iloc[0], g[g.giro != 0]; L.append(dict(medidas=j, modelo={-1: "VIX en tercios", 0: "regresión"}.get(K, f"HMM {K}")) | a.drop(["juego", "K", "giro"]).to_dict() | dict(gemelos_95=b.brecha.quantile(.95), le_gana=(b.brecha < a.brecha).mean()))
    print(pd.DataFrame(L).to_string(index=False, float_format="%.3f"))
