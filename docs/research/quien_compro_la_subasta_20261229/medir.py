"""Las seis reglas de IDEAS.md. Uso: medir.py MATRICES -> TABLA.csv y MECANISMO.csv"""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. RECORRIDO: motivo
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B
IDX, BON, REPS, PREVIAS = ("ES", "NQ", "YM", "RTY"), ("ZN", "ZB"), 4000, 8
NOM = ["", "LLENOS_VENDEN", "VACIOS_COMPRAN", "SIGUE_DE_NOCHE", "COLA_LARGA", "LLEGA_A_LA_BOLSA", "TODAVIA_NO_CUBRIERON"]


def subastas():
    """Sorpresa de cada subasta contra las 8 previas del mismo plazo (sin la de hoy). Una por día: la de plazo más largo."""
    S = pd.read_csv(AQ / "SUBASTAS.csv", na_values=["null"]); S = S[(S.inflation_index_security != "Yes") & (S.floating_rate != "Yes") & (S.cash_management_bill_cmb != "Yes")]
    for k in ("high_yield", "avg_med_yield", "primary_dealer_accepted", "comp_accepted"): S[k] = pd.to_numeric(S[k], errors="coerce")
    S["plazo"] = S.original_security_term.str.extract(r"^(\d+)-Year").astype(float).replace({29: 30}); h = pd.to_datetime(S.closing_time_comp, format="%I:%M %p"); S["cierre"] = (h.dt.hour * 60 + h.dt.minute); S["fecha"] = S.auction_date.str.replace("-", "").astype(int); S = S[S.plazo.isin([2, 3, 5, 7, 10, 20, 30]) & S.cierre.notna()].sort_values(["fecha", "plazo"])
    S["parte"] = S.primary_dealer_accepted / S.comp_accepted; S["cola"] = S.high_yield - S.avg_med_yield
    for k in ("parte", "cola"): g = S.groupby("plazo")[k]; S["z_" + k] = (S[k] - g.transform(lambda x: x.shift().rolling(PREVIAS).mean())) / g.transform(lambda x: x.shift().rolling(PREVIAS).std())
    return S.replace([np.inf, -np.inf], np.nan).drop_duplicates("fecha", keep="last").reset_index(drop=True)


def senales(K, S):
    L = []
    for s in (*BON, *IDX):
        M = K[s]; k = pd.Series(np.arange(len(M.ses)), M.ses).reindex(S.fecha).to_numpy(float); q = np.isfinite(k); i, E = k[q].astype(int), S[q]; m = E.cierre.to_numpy(int) + 5; z, c = E.z_parte.to_numpy(), E.z_cola.to_numpy()
        f = lambda r, w, g, cl, fila=i, a=m, b=np.full(len(i), 955): L.append((r, s, fila[w], a[w], b[w], np.broadcast_to(np.asarray(g, float), len(i))[w], np.full(w.sum(), cl)))
        if s in IDX: l = (E.plazo >= 7).to_numpy(); f(5, l & (np.abs(z) >= 1), -np.sign(z), 1); f(5, l & (np.abs(z) < 1), -np.sign(z), 0); continue
        n = np.abs(z) < 1; f(1, z >= 1, -1, 1); f(1, n, -1, 0); f(2, z <= -1, 1, 1); f(2, n, 1, 0); f(4, np.abs(c) >= 1, -np.sign(c), 1); f(4, np.abs(c) < 1, -1, 0)
        j = np.minimum(i + 1, len(M.ses) - 1); v = M.cont[j] & (i + 1 < len(M.ses)); a, b = np.full(len(i), -330), np.full(len(i), 500); f(3, v & (np.abs(z) >= 1), -np.sign(z), 1, j, a, b); f(3, v & n, -np.sign(z), 0, j, a, b)
        x = np.array([M.F[u, y - B.M0 - 1] - M.F[u, y - 6 - B.M0] for u, y in zip(i, m)], float); f(6, (z >= 1) & (x >= 0), -1, 1); f(6, (z >= 1) & (x < 0), -1, 0)
    return L


if __name__ == "__main__":
    K = {s: B.Mkt(s, Path(sys.argv[1])) for s in (*BON, *IDX)}; S = subastas(); print("subastas con dato", S.z_parte.notna().sum(), S.fecha.min(), S.fecha.max(), S.groupby("plazo").parte.mean().round(2).to_dict()); L = senales(K, S)
    T = pd.concat([B.operar(K[s], i, a, b, g, 1.0, c).assign(regla=r) for r, s, i, a, b, g, c in L if len(i)], ignore_index=True); T["neto"] = T.bruto - T.costo; E = T[T.clase == 1]; ds = np.unique(E.fecha); C = np.random.default_rng(31).choice([-1., 1.], (REPS, len(ds))); Z, F = [], []
    for k, x in E.groupby("regla"):
        y = x.groupby("fecha").bruto.agg(["sum", "size"]); X = C[:, np.searchsorted(ds, y.index)] * y["sum"].to_numpy(); v = X.sum(1) / len(x); Z.append(X.sum(1) / np.sqrt(((X - v[:, None] * y["size"].to_numpy()) ** 2).sum(1))); r = B.medir(T[T.regla == k]); h = x.fecha < np.median(ds)
        F.append(dict(regla=f"{k} {NOM[k]}", ops=len(x), dias=x.fecha.nunique(), **{a: r[a] for a in ("bruto", "t_b", "costo", "neto", "t_n", "ctrl", "t_dif")}, mitad1=x.neto[h].mean(), mitad2=x.neto[~h].mean(), de20=r["de20"], merc=r["merc"]))
    F = pd.DataFrame(F); lim = np.quantile(np.max(Z, 0), .95); F["pasa"] = (F.bruto > F.costo) & (F.t_n >= 2.5) & (F.mitad1 > 0) & (F.mitad2 > 0) & (F.bruto > F.ctrl) & (F.t_b > lim); F.round(4).to_csv(AQ / "TABLA.csv", index=False); print(f"mejor de {len(F)} al azar: t {lim:.2f}"); print(F.round(3).to_string())
    Q = []                                                    # ¿el mercado reacciona al dato? movimiento (en rangos) según la sorpresa, por tramos alrededor del resultado
    for s in ("ZN", "ZB", "ES", "NQ"):
        M = K[s]; k = pd.Series(np.arange(len(M.ses)), M.ses).reindex(S.fecha).to_numpy(float); q = np.isfinite(k); i, E = k[q].astype(int), S[q]; ok = M.ok[i]; i, E = i[ok], E[ok]; at = lambda d: np.array([M.F[a, int(c) + d - B.M0 - 1] for a, c in zip(i, E.cierre)], float); fin = M.p(955)[i]
        for col in ("z_parte", "z_cola"):
            z = E[col].to_numpy()
            for n, (x, y) in {"-60 a 0": (at(-60), at(0)), "0 a +5": (at(0), at(5)), "+5 a +60": (at(5), at(60)), "+5 a 15:55": (at(5), fin)}.items():
                r = (y - x) / M.u[i]; w = np.isfinite(r) & np.isfinite(z); a, b = r[w & (z >= 1)], r[w & (z <= -1)]; Q.append(dict(mercado=s, dato=col, tramo=n, alta=a.mean(), n_alta=len(a), baja=b.mean(), n_baja=len(b), t=(a.mean() - b.mean()) / np.hypot(a.std() / len(a) ** .5, b.std() / len(b) ** .5)))
    Q = pd.DataFrame(Q); Q.round(4).to_csv(AQ / "MECANISMO.csv", index=False); print(Q.round(3).to_string())
