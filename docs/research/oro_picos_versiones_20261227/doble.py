"""Doble pico: picos recientes y viejos en la misma zona. Uso: doble.py <tabla.pkl>."""
# K68: no aplica — usa la tabla de `versiones.py`, ya ajustada.
import sys
import numpy as np, pandas as pd
import versiones as V, prueba as Z
t = Z.t; RE, VI = "giro 15m k8|0.25", "de 6 a 15 sesiones|0.25"


def causal(q, minimo=60):
    """Arriba de la mediana de las operaciones anteriores."""
    q = pd.Series(np.asarray(q, float)); md = q.expanding(minimo).median().shift(1); return np.where(md.isna() | q.isna(), np.nan, (q > md).astype(float))


def dia(z, c="neto"): return z.groupby("dia")[c].mean()


if __name__ == "__main__":
    pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200); T = pd.read_pickle(sys.argv[1]).sort_values(["sym", "mom", "sigue", "dia"]).reset_index(drop=True); T["neto"] = (T.bruto - T.costo).astype(float); T["tarde"] = (T.tarde - T.costo).astype(float); T["im"] = T.dia // 10000 % 2 == 1; g = T.groupby(["sym", "mom", "sigue"], sort=False); a = np.concatenate([Z.mitad(x[RE].reset_index(drop=True)) for _, x in g]); v = np.concatenate([Z.mitad(x[VI].reset_index(drop=True)) for _, x in g]); T["dos"] = np.where(np.isnan(a) | np.isnan(v), np.nan, (a == 1) & (v == 1)); ac = np.concatenate([causal(x[RE]) for _, x in g]); vc = np.concatenate([causal(x[VI]) for _, x in g]); T["dosc"] = np.where(np.isnan(ac) | np.isnan(vc), np.nan, (ac == 1) & (vc == 1)); T["n"] = np.where(np.isnan(a) | np.isnan(v), np.nan, (a == 1).astype(float) + (v == 1))
    G = T[(T.sym == "GC") & (T.mom == "Asia") & (T.sigue == 1)].reset_index(drop=True); y = G.neto.to_numpy()
    for n, c in (("todo el período", "dos"), ("corte causal", "dosc")):
        z = G[G[c] == 1]; r = G[G[c] == 0]; print(f"oro, {n}: {len(z)} ops neto {z.neto.mean():+.3f} (t {t(z.neto):.1f}), resto {r.neto.mean():+.3f} ({len(r)}); impar {z.neto[z.im].mean():+.3f} par {z.neto[~z.im].mean():+.3f}; hasta 2015 {z.neto[z.dia < 20160101].mean():+.3f} desde 2016 {z.neto[z.dia > 20160101].mean():+.3f}; 5 min tarde {z.tarde.mean():+.3f}; compras {z.neto[z.g > 0].mean():+.3f} ventas {z.neto[z.g < 0].mean():+.3f}; sin las 10 mejores {np.sort(z.neto)[:-10].mean():+.3f}")
    yy = G[G.dos == 1].groupby(G.dia // 10000).neto.agg(["size", "sum"]).round(2); print("años a favor", (yy["sum"] > 0).sum(), "de", len(yy))
    o0 = V.VER.index("giro 15m k8"); W = np.stack([Z.mitad(G[f"{x}|0.25"]) for x in V.VER]); P = np.stack([(W[o0] == 1) & (W[i] == 1) for i in range(len(W)) if i != o0]); P = P[P.sum(1) >= 80].astype(float); rng = np.random.default_rng(7); esc = np.sqrt(P.sum(1)); k = (G.dos == 1).to_numpy(); dz = (y[k].mean() - y.mean()) * k.sum() ** .5; A = np.stack([rng.permutation(y) for _ in range(5000)]) - y.mean(); az = A @ P.T / esc; una = A[:, k].sum(1) / k.sum() ** .5
    print(f"parejas {len(P)}; ésta contra el azar p {np.mean(una >= dz):.4f}; contra la mejor pareja del azar p {np.mean(az.max(1) >= dz):.4f}; la mejor pareja real {(P @ y / P.sum(1)).max():+.3f}")
    R = []
    for c in ("dos", "dosc"):
        for mo in ("Asia", "18:00 a 03:00"):
            S = T[(T.mom == mo) & (T.sigue == 1) & T[c].notna()].copy(); S["d"] = S.bruto - S.groupby("sym").bruto.transform("mean")
            for n, q in (("14 sin oro (decide)", S.sym != "GC"), *[(k, S.grupo == k) for k in ("índices", "energía", "bonos", "divisas")], ("plata y cobre", S.sym.isin(["SI", "HG"])), *[(s, S.sym == s) for s in ("GC", "SI", "CL", "NQ", "ES", "6J")]):
                z = S[q]; h = z[z[c] == 1]; x = dia(h); ds = pd.concat([dia(h, "d"), dia(z[z[c] == 0], "d")]); w = z.assign(e=np.where(z[c] == 1, z.d, -z.d * (z[c] == 1).mean() / (z[c] == 0).mean())).groupby("dia").e.mean(); y1 = x.index // 10000 % 2 == 1; R.append(dict(corte="todo" if c == "dos" else "causal", tramo=mo, grupo=n, ops=len(h), dif=h.bruto.mean() - z.bruto[z[c] == 0].mean(), t_dif=t(w), neto=x.mean(), t=t(x), impar=x[y1].mean(), par=x[~y1].mean(), desde16=x[x.index > 20160101].mean(), tarde=h.tarde.mean(), resto=dia(z[z[c] == 0]).mean()))
    R = pd.DataFrame(R); R.round(4).to_csv(V.AQ / "DOBLE.csv", index=False); print(R[R.corte == "todo"].drop(columns="corte").round(3).to_string(index=False)); print("\ncon corte causal"); print(R[(R.corte == "causal")].drop(columns="corte").round(3).to_string(index=False))
    b = G.set_index("dia").neto; L = []
    for (mo, sg), x in T[(T.sym == "GC")].groupby(["mom", "sigue"], sort=False):
        h = x[x.dos == 1]; d = dia(h); L.append(dict(tramo=mo, lado="sigue" if sg == 1 else "contra", ops=len(h), neto=d.mean(), t=t(d), impar=h.neto[h.im].mean(), par=h.neto[~h.im].mean(), coinciden=h.dia.isin(b.index).mean(), corr=pd.concat([d, b], axis=1).fillna(0).corr().iloc[0, 1]))
    L = pd.DataFrame(L); L.round(4).to_csv(V.AQ / "ORO_DOBLE.csv", index=False); print("\nOro, doble pico en los otros momentos"); print(L.sort_values("t", ascending=False).round(3).to_string(index=False))
