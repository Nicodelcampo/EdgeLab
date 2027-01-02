"""Último control: el puntaje como corte dentro de la base, y su pendiente juntando mercados por día."""
from tamano import *
D = {y: pd.read_pickle(TMP / f"dias_{y}.pkl").fe.to_numpy() for y in ("NQ", "ES", "YM", "RTY")}; rk = lambda x: x.rolling(201, min_periods=60).rank(pct=True); X = {}
for s in D:
    T, Q, F = carga(s); q = Q.astype(float).fillna(.5); q["ay"], q["ca"], q["no"] = T.c_ayer.fillna(.5), T.c_calma.fillna(.5), T.groupby("n").c_noche.transform(rk).fillna(.5); q["emp"] = q[EMP].mean(axis=1).groupby(T.n).transform(rk).fillna(.5); X[s] = T, q
P = lambda q, c: q[c].sum(axis=1).rolling(251, min_periods=60).rank(pct=True).fillna(.5).to_numpy()
CC = {"ay+no+emp": ["ay", "no", "emp"], "ay+no": ["ay", "no"], "ay+ca+no": ["ay", "ca", "no"]}; g = np.random.default_rng(5)
T, q = X["NQ"]; ctx = (T.ctx >= 2).to_numpy(); M = Med(T, 20180101, 20261001, D["NQ"]); i0 = M.toma(ctx[M.ix]); b = M.mes(i0)
for k, c in CC.items():
    p = P(q, c); u = pd.Series(p[M.ix][i0]).rank(pct=True).to_numpy(); print(k, "cuantiles del puntaje dentro de la base", np.quantile(p[M.ix][i0], [.25, .33, .5]).round(2))
    for t in (.4, .5, .6, .7, .8):
        i = M.toma((ctx & (p > t))[M.ix]); x = M.mes(i); d = x * b.std() / x.std() - b; y = pd.Series(M.R[i]).groupby(M.fe[i] // 10000).mean(); pl = [sh(M.mes(np.sort(g.choice(i0, len(i), replace=False)))) for _ in range(500)]
        print(f"  corte >{t}: n {len(i)} ops/mes {len(i) / 60:.1f} R {M.R[i].mean():.3f} Sharpe {sh(x):.2f} pares {sh(x[M.par]):.2f} impares {sh(x[~M.par]):.2f} dif_igual {d.mean():+.3f} t {tt(d):.2f} años {(y > 0).sum()}/{len(y)} p azar misma cantidad {(np.array(pl) >= sh(x)).mean():.3f}")
def dia(ms, ini, fin, c):
    L = []
    for s in ms:
        T, q = X[s]; M = Med(T, ini, fin, D[s]); i = M.toma((T.ctx >= 2).to_numpy()[M.ix]); z = P(q, c)[M.ix][i]; y = pd.Series(M.fe[i] // 10000); B = pd.Series(np.clip(M.B[i], -1, 5)); z = pd.Series(z)
        L.append(pd.DataFrame(dict(fe=M.fe[i], a=(z - z.groupby(y).transform("mean")) * (B - B.groupby(y).transform("mean")), v=(z - z.groupby(y).transform("mean")) ** 2)))
    L = pd.concat(L); a = L.groupby("fe").a.sum(); return f"pendiente {a.sum() / L.v.sum():+.3f} R de punta a punta, t por día {tt(a):.2f}"
for k, c in CC.items():
    for n, m, i, f in (("NQ 2018+ (la eligió)", ["NQ"], 20180101, 20261001), ("NQ 2008-17", ["NQ"], 20080101, 20180101), ("ES+YM+RTY 2018+", ["ES", "YM", "RTY"], 20180101, 20261001), ("NQ+ES+YM 2008-17", ["NQ", "ES", "YM"], 20080101, 20180101)): print(k, n, dia(m, i, f, c))
