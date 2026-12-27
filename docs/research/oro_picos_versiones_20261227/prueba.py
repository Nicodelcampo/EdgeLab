"""Pruebas 1 y 2: cuántas versiones separan, cuánto se parecen, y qué lugar ocupa el oro. Uso: prueba.py <tabla.pkl>."""
# K68: no aplica — usa la tabla de `versiones.py`, ya ajustada.
import sys
import numpy as np, pandas as pd
from pathlib import Path
import versiones as V
AQ = V.AQ; rng = np.random.default_rng(11); t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 15 else np.nan


def mitad(q):
    """Mitad de arriba por puntaje, dentro de lo que se le pasa."""
    k = q.rank(pct=True, method="average"); return np.where(q.isna(), np.nan, np.where(k > .5, 1., -1.))


if __name__ == "__main__":
    T = pd.read_pickle(sys.argv[1]); T["neto"] = T.bruto - T.costo; pd.set_option("display.width", 230); pd.set_option("display.max_rows", 200); A = T[(T.sym == "GC") & (T.mom == "Asia") & (T.sigue == 1)].reset_index(drop=True); y = A.neto.to_numpy(float); C = [f"{v}|{L}" for v in V.VER for L in (*V.LIM, "control")]; W = np.stack([mitad(A[c]) for c in C]); ref = W[C.index("giro 15m k8|0.25")]; im = (A.dia // 10000 % 2 == 1).to_numpy()
    def dif(w, y): a, b = w == 1, w == -1; return y[a].mean() - y[b].mean()
    L = []
    for c, w in zip(C, W):
        k = np.isfinite(w) & np.isfinite(ref); a, b = y[w == 1], y[w == -1]; d = k & (w != ref); L.append(dict(version=c.split("|")[0], dist=c.split("|")[1], ops=int(np.isfinite(w).sum()), hay=a.mean(), t_hay=t(a), no_hay=b.mean(), dif=a.mean() - b.mean(), t=(a.mean() - b.mean()) / (a.var() / len(a) + b.var() / len(b)) ** .5, impar=dif(w[im], y[im]), par=dif(w[~im], y[~im]), parecido=np.corrcoef(w[k], ref[k])[0, 1], difieren=int(d.sum()), en_difieren=y[d & (w == 1)].mean() - y[d & (w == -1)].mean()))
    L = pd.DataFrame(L); L.round(4).to_csv(AQ / "VERSIONES.csv", index=False); print("ORO_MADRUGADA: neto con picos y sin picos, a 0,25 ATR"); print(L[L.dist == "0.25"].drop(columns="dist").round(3).to_string(index=False))
    for g in ("0.15", "0.25", "0.5", "control"): z = L[L.dist == g]; print(g, "versiones a favor", (z.dif > 0).sum(), "de", len(z), "media", round(z.dif.mean(), 3), "con t>2:", (z.t > 2).sum())
    R = np.nan_to_num(W); n1 = (W == 1).sum(1, keepdims=True); n0 = (W == -1).sum(1, keepdims=True); M = np.where(W == 1, 1 / n1, np.where(W == -1, -1 / n0, 0.)); Y = np.stack([rng.permutation(y) for _ in range(5000)], 1)
    for g in ("0.15", "0.25", "0.5", "todas", "control"):
        q = np.array([(c.endswith("|" + g)) if g != "todas" else not c.endswith("control") for c in C]); o = (M[q] @ y); z = (M[q] @ Y); print(f"promedio de {q.sum()} versiones a {g}: {o.mean():+.3f}, p {np.mean(z.mean(0) >= o.mean()):.4f} | la mejor {o.max():+.3f}, p {np.mean(z.max(0) >= o.max()):.4f}")
    q = [C.index(f"{v}|0.25") for v in V.VER]; r = pd.DataFrame(W[q].T, columns=V.VER).corr(); e = np.linalg.eigvalsh(r.fillna(0)); print("parecido medio entre versiones", round((r.values.sum() - len(r)) / (len(r) ** 2 - len(r)), 2), "| versiones realmente distintas ≈", round(e.sum() ** 2 / (e ** 2).sum(), 1))
    # ¿quién aporta algo propio? el resto, sin la original
    con = np.nanmean(np.where(np.array([c.endswith("|0.25") for c in C])[:, None], W, np.nan), 0); A["con"] = con; print("\nConsenso (promedio de las 22 a 0,25), por cuartos:"); k = pd.qcut(pd.Series(con).rank(method="first"), 4, labels=["pocas", "2", "3", "casi todas"]); print(A.groupby(k).neto.agg(["size", "mean", t]).round(3).to_string())
    # 2: oro contra los otros
    S = []
    for (s, mo, sg), x in T.groupby(["sym", "mom", "sigue"]):
        if sg != 1 or len(x) < 150: continue
        w = np.stack([mitad(x[f"{v}|0.25"].reset_index(drop=True)) for v in V.VER]); c = np.nanmean(w, 0); h = c > np.nanmedian(c); n = x.neto.to_numpy(); b = x.bruto.to_numpy(); d = np.where(h, 1, -1); S.append(dict(sym=s, mom=mo, ops=len(x), dif=b[h].mean() - b[~h].mean(), t=(b[h].mean() - b[~h].mean()) / (b[h].var() / h.sum() + b[~h].var() / (~h).sum()) ** .5, neto_hay=n[h].mean(), t_hay=t(n[h]), neto_no=n[~h].mean()))
    S = pd.DataFrame(S); S.round(4).to_csv(AQ / "MERCADOS.csv", index=False); print("\nt de la diferencia (consenso), siguiendo el movimiento"); p = S.pivot(index="sym", columns="mom", values="t")[list(V.MOM)]; p["media"] = p.mean(1); print(p.sort_values("media", ascending=False).round(1).to_string()); print("\nDiferencia bruta en ATR"); p = S.pivot(index="sym", columns="mom", values="dif")[list(V.MOM)]; p["media"] = p.mean(1); print(p.sort_values("media", ascending=False).round(3).to_string())
