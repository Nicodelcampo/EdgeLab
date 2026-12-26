"""La única pista de `puntaje.py`: mismas operaciones de la base, tamaño 0,5 a 1,5 según un puntaje (ayer, noche, empuje). Controles y cuentas de régimen."""
from puntaje import *


def main():
    D = {y: pd.read_pickle(TMP / f"dias_{y}.pkl").fe.to_numpy() for y in ("NQ", "ES", "YM", "RTY")}; g = np.random.default_rng(11); rk = lambda x: x.rolling(201, min_periods=60).rank(pct=True)
    def arma(sym):
        T, Q, F = carga(sym); q = Q.copy(); q["ay"], q["ca"], q["no"] = T.c_ayer, T.c_calma, T.groupby("n").c_noche.transform(rk); q = q.astype(float).fillna(.5); q["emp"] = q[EMP].mean(axis=1).groupby(T.n).transform(rk).fillna(.5); return T, q, F
    def pun(q, c, v=251): return q[c].sum(axis=1).rolling(v, min_periods=60).rank(pct=True).fillna(.5).to_numpy()
    def pes(q, c, a=.5): return 1 - a + 2 * a * pun(q, c)
    C = ["ay", "no", "emp"]; X = {s: arma(s) for s in D}
    print("== misma regla de tamaño, sin tocar, por mercado y época: Sharpe base -> con tamaño; bruto simple -> ponderado; p de barajar pesos dentro del año")
    for s in D:
        T, q, _ = X[s]; w = pes(q, C); ctx = (T.ctx >= 2).to_numpy()
        for ini, fin in ((20180101, 20261001), (20080101, 20180101)):
            if s == "RTY" and ini < 20180101: continue
            M = Med(T, ini, fin, D[s]); i = M.toma(ctx[M.ix]); z = w[M.ix]; y = M.fe[i] // 10000; b, x = M.mes(i), M.mes(i, z); pl = []
            for _ in range(1000):
                u = z.copy(); v = z[i].copy()
                for k in np.unique(y): v[y == k] = g.permutation(v[y == k])
                u[i] = v; pl.append(sh(M.mes(i, u)))
            r = pd.Series(M.B[i]); te = pd.cut(pd.Series(z[i]).rank(pct=True), 3, labels=["bajo", "medio", "alto"]); print(s, ini // 10000, len(i), f"Sharpe {sh(b):.2f} -> {sh(x):.2f}; bruto {r.mean():.3f} -> {np.average(r, weights=z[i]):.3f}; p {(np.array(pl) >= sh(x)).mean():.3f}; bruto por tercio de puntaje", r.groupby(te.to_numpy()).mean().round(3).to_dict())
    T, q, F = X["NQ"]; ctx = (T.ctx >= 2).to_numpy(); M = Med(T, 20180101, 20261001, D["NQ"]); i = M.toma(ctx[M.ix]); b = M.mes(i)
    print("== meseta (NQ 2018+)", {f"{'+'.join(c)} ±{a} v{v}": round(sh(M.mes(i, (1 - a + 2 * a * pun(q, c, v))[M.ix])), 2) for c in (C, ["ay", "no"], ["ay", "emp"], ["no", "emp"]) for a in (.25, .5, .75) for v in (126, 251)})
    print("== el empuje, pieza por pieza", {e: round(sh(M.mes(i, pes(q, ["ay", "no", e])[M.ix])), 2) for e in EMP})
    # selección honesta: en una mitad de años se elige el rasgo (de todos, con signo) que mejor acompaña a ayer+noche; se mide en la otra
    G = {}
    for f in [f for f in F if f not in BIN] + ["ca"]:
        for sg in (1, -1): z = q[["ay", "no"]].sum(axis=1) + (q[f] if sg > 0 else 1 - q[f]); G[("+" if sg > 0 else "-") + f] = M.mes(i, (.5 + z.rolling(251, min_periods=60).rank(pct=True).fillna(.5).to_numpy())[M.ix])
    for nom, a, z in (("pares->impares", M.par, ~M.par), ("impares->pares", ~M.par, M.par)):
        r = sorted(G, key=lambda k: -sh(G[k][a])); m4 = sum(G[k] / G[k].std() for k in r[:4]); print("==", nom, "ayer+noche+1 rasgo:", [(k, round(sh(G[k][a]) - sh(b[a]), 2), round(sh(G[k][z]) - sh(b[z]), 2)) for k in r[:4]], "media de los 4: fuera", round(sh(m4[z]) - sh(b[z]), 2))
    v = np.array([sh(x) for x in G.values()]); print("== tamaño por ayer+noche+cualquier rasgo:", len(v), "variantes, Sharpe mediana", round(np.median(v), 2), "min", v.min().round(2), "max", v.max().round(2), "| sólo ayer+noche", round(sh(M.mes(i, pes(q, ["ay", "no"])[M.ix])), 2))
    # ficha de base y candidata
    w = pes(q, C)[M.ix]
    for nom, u in (("base", np.ones(len(M.R))), ("tamaño", w)):
        x = M.mes(i, u); r = M.R[i] * u[i] / u[i].mean(); y = pd.Series(r).groupby(M.fe[i] // 10000).mean(); s_ = np.sort(x)[:-3]; e = pd.Series(M.R[i] * u[i]).groupby(M.fe[i]).sum().cumsum(); print(nom, "n", len(i), "ops/mes", round(len(i) / len(x), 1), "R", r.mean().round(4), "t", round(tt(r), 2), "Sharpe", round(sh(x), 2), "sin 3 mejores meses", round(sh(s_), 2), "años +", f"{(y > 0).sum()}/{len(y)}", "caída R", round((e - e.cummax().clip(lower=0)).min(), 1), "R/mes", round(x.mean(), 2))
    d = M.mes(i, w); d = d * b.std() / d.std() - b; print("dif a igual riesgo R/mes", d.mean().round(3), "t", round(tt(d), 2), "corr con base", round(np.corrcoef(M.mes(i, w), b)[0, 1], 3))
    # régimen: cuánto del salto 2008-17 -> 2018+ es costo y cuánto bruto
    for s in ("NQ", "ES", "YM"):
        T, q, _ = X[s]; c = (T.ctx >= 2).to_numpy(); A, B = (Med(T, *e, D[s]) for e in ((20080101, 20180101), (20180101, 20261001))); a_, b_ = A.toma(c[A.ix]), B.toma(c[B.ix]); ba, bb = A.B[a_], B.B[b_]; ca, cb = ba - A.R[a_], bb - B.R[b_]
        print("régimen", s, f"neto {A.R[a_].mean():.3f} -> {B.R[b_].mean():.3f}; por costo {ca.mean() - cb.mean():.3f}; por bruto {bb.mean() - ba.mean():.3f} (t {(bb.mean() - ba.mean()) / (ba.var() / len(ba) + bb.var() / len(bb)) ** .5:.2f}); 2008-17 con el costo de hoy: {ba.mean() - cb.mean():.3f}, t {(ba.mean() - cb.mean()) / ba.std() * len(ba) ** .5:.2f}")
        for lim in (.03, .05, .08): j = np.r_[ca <= lim, cb <= lim]; r = np.r_[A.R[a_], B.R[b_]]; o = ca <= lim; print(f"   operar sólo si costo <= {lim} R: todas {j.sum()} neto {r[j].mean():.3f}; en 2008-17 {o.sum()} neto {A.R[a_][o].mean() if o.any() else float('nan'):.3f}")


if __name__ == "__main__": main()
