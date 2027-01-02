"""Prueba F: estados ocultos con flujo de órdenes por minuto. Uso: flujo.py (datos privados en data/flujo_60s, sólo DESC)."""
# K68: excluye — todo se mide dentro de una sesión y un solo contrato (el de más volumen de esa fecha); no cruza cambios de contrato.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import hmm as Z
from edgelab import costos
from edgelab.holdout import a5_bloque
SYM = ("6B", "6E", "6J", "GC", "RTY", "YM", "ZB", "MBT"); HOR = (5, 15, 60); NB = 475          # 08:00 a 15:55


def cargar(s):
    d = pd.read_parquet(f"data/flujo_60s/{s}__60s.parquet", columns=["session_date", "contract", "bucket_utc_ns", "open", "high", "low", "close", "volume", "signed_volume"]); f = d.session_date.astype(str).str.replace("-", "").str[:8].astype(int)
    d = d[f.map({x: x < 20261001 and a5_bloque(int(x)) == "DESC" for x in f.unique()})].copy(); d["s"] = f[d.index]; v = d.groupby(["s", "contract"]).volume.sum().reset_index().sort_values("volume").drop_duplicates("s", keep="last")
    d = d.merge(v[["s", "contract"]], on=["s", "contract"]); t = pd.to_datetime(d.bucket_utc_ns, utc=True).dt.tz_convert("America/New_York"); d["m"] = t.dt.hour * 60 + t.dt.minute - 480; d = d[(d.m >= 0) & (d.m < NB)]
    p = lambda c: d.pivot_table(index="s", columns="m", values=c, aggfunc="last").reindex(columns=range(NB)); C, O_, V, F = p("close"), p("open"), p("volume").fillna(0), p("signed_volume").fillna(0); b = C.notna().mean(axis=1) > .7; return C[b].ffill(axis=1).bfill(axis=1), O_[b], V[b].to_numpy(float), F[b].to_numpy(float)


TICK = {"6B": 1e-4, "6E": 5e-5, "6J": 5e-7, "GC": .1, "RTY": .1, "YM": 1., "ZB": 1 / 32, "MBT": 5.}          # los precios del archivo están en ticks


def trabajo(x):
    """modo: hmm3 y hmm5 (retorno, desbalance, volumen), precio5 (sin desbalance) y regresion (las mismas tres medidas, sin estados)."""
    s, modo = x; C, O_, V, F = cargar(s); ses = C.index.to_numpy(); C, A = C.to_numpy(float), O_.bfill(axis=1).to_numpy(float); n = len(C); u = np.mean(C[:int(n * .3)].max(1) - C[:int(n * .3)].min(1)); L = []
    k = float(costos.friccion_rt_puntos(s, "base")) / TICK[s] / u; ini = lambda i: np.tile(np.arange(NB) == 0, i); R = np.diff(C, axis=1, prepend=C[:, :1])
    for a, b in ((.4, .6), (.6, .8), (.8, 1.)):          # aprende con todo lo anterior y mide el tramo siguiente
        en, te = np.arange(int(n * a)), np.arange(int(n * a), int(n * b)); X = np.stack([np.clip(R / (R[en].std() + 1e-12), -8, 8), np.where(V > 0, F / np.maximum(V, 1), 0), np.log1p(V)], 2); X = np.clip((X - X[en].mean(0)) / (X[en].std(0) + 1e-6), -8, 8)
        if modo == "precio5": X = X[..., [0, 2]]
        d = X.shape[2]
        if modo == "regresion": Pe, Pt = X[en], X[te]
        else: q = Z.ajustar(X[en].reshape(-1, d), ini(len(en)), int(modo[-1]), 3, 60, d - 1, 1e-5)[:4]; Pe, Pt = (Z.filtrar(X[i].reshape(-1, d), ini(len(i)), *q)[0].reshape(len(i), NB, -1) for i in (en, te))
        for h in HOR:
            for tarde in (0, 1):
                Y = np.full((n, NB), np.nan); f = 1 + tarde; Y[:, :NB - h - f] = (A[:, h + f:] - A[:, f:NB - h]) / u; v = np.isfinite(Y[en]); m = np.nanmean(Y[en]); U = Pe[v]; w = np.linalg.solve(U.T @ U + np.eye(U.shape[1]) * 500, U.T @ (Y[en][v] - m)); fe, ft = Pe @ w, Pt @ w
                for parte in (.9, .98):
                    lim = np.quantile(np.abs(fe[v]), parte)
                    for g in (0, 5, 9, 14, 19):
                        q_ = np.roll(ft, g, 0); on = (np.abs(q_) >= lim) & np.isfinite(Y[te]); I, J = [], []
                        for i in range(len(te)):
                            j = -999
                            for z in np.flatnonzero(on[i]):
                                if z >= j + h: I.append(i); J.append(z); j = z
                        L.append(pd.DataFrame(dict(sym=s, modo=modo, h=h, tarde=tarde, fuerza=parte, g=g, fecha=ses[te][I] if I else np.array([], int), bruto=np.sign(q_[I, J]) * Y[te][I, J] if I else np.array([]), costo=k)))
    return pd.concat(L)


if __name__ == "__main__":
    with Pool(4) as p: S = pd.concat(p.map(trabajo, [(s, m) for m in ("hmm5", "hmm3", "precio5", "regresion") for s in SYM], chunksize=1))
    L = []
    for c, g in S.groupby(["modo", "h", "fuerza", "tarde"]):
        a = g[g.g == 0]; e = (a.bruto - a.bruto.mean()).groupby(a.fecha).sum(); q = g[g.g != 0].groupby("g").bruto.mean(); b = a.groupby("sym")[["bruto", "costo"]].mean(); r = b.bruto / b.costo; L.append(dict(zip(("modo", "minutos", "fuerza", "tarde"), c)) | dict(n=len(a), bruto=a.bruto.mean(), t=a.bruto.mean() / np.sqrt((e ** 2).sum()) * len(a), costo=a.costo.mean(), neto=(a.bruto - a.costo).mean(), placebo_max=q.max(), mercados_mas=f"{(b.bruto > 0).sum()}/{len(b)}", cubren=int((r > 1).sum()), mejor=f"{r.idxmax()} {b.bruto[r.idxmax()]:+.4f}/{b.costo[r.idxmax()]:.4f}"))
    print(pd.DataFrame(L).to_string(index=False, float_format="%.4f"))
