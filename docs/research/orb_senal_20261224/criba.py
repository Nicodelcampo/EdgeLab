"""Criba de rasgos como filtro sobre la regla base (2 de 3), NQ 2018+. Cortes con rango causal sobre las 200 señales anteriores del mismo largo.

Vara: diferencia mensual contra la base a igual desvío; máximo corregido barajando los rasgos (juntos) entre señales del mismo año;
elegir en años pares y medir en impares, y al revés; y el mismo filtro, sin tocar, en NQ 2008-2017 y en ES, YM y RTY."""
from senales import *
NO = {"fe", "n", "k", "m", "lado", "fin", "stp", "bruto", "costo", "R", "atr", "ayer", "calma", "nocheok", "ctx", "c_ayer", "c_calma", "c_noche"}
BIN = ["l_fuera_ayer", "l_fuera_noche", "t_opuesto", "m_0830", "m_1000", "m_1400", "m_grande", "m_nada"]
sh = lambda v: float(v.mean() / v.std(ddof=1) * 12 ** .5) if v.std() > 0 else 0.
tt = lambda v: float(v.mean() / v.std(ddof=1) * len(v) ** .5) if len(v) > 2 and v.std() > 0 else 0.


def carga(sym):
    T = pd.read_pickle(TMP / f"sen_{sym}.pkl"); T = T[T.fe >= 20070601].reset_index(drop=True); F = [c for c in T if c not in NO]
    r = {f: T.groupby("n")[f].transform(lambda x: x.rolling(201, min_periods=60).rank(pct=True)) for f in F if f not in BIN}
    return T, pd.DataFrame(r), F


def variantes(T, Q):
    V = {}
    for f in Q:
        q = Q[f].to_numpy()
        V[f"{f}>1/3"] = q > 1 / 3; V[f"{f}<2/3"] = q <= 2 / 3; V[f"{f}>1/2"] = q > .5; V[f"{f}<1/2"] = q <= .5
    for f in BIN: V[f"{f}=1"] = (T[f] == 1).to_numpy(); V[f"{f}=0"] = (T[f] == 0).to_numpy()
    for f, z in (("solo_largos", T.lado > 0), ("solo_cortos", T.lado < 0), ("solo_r15", T.n == 3), ("solo_r60", T.n == 12), ("hasta_11", T.k < 18), ("desde_11", T.k >= 18), ("hasta_12", T.k < 30)): V[f] = z.to_numpy()
    return V


class Med:
    def __init__(s, T, ini, fin, dias):
        s.T = T[(T.fe >= ini) & (T.fe < fin)].reset_index(drop=True); s.ix = np.flatnonzero((T.fe >= ini) & (T.fe < fin)); s.meses = np.array(sorted({int(f) // 100 for f in dias if ini <= f < fin}))
        s.im = np.searchsorted(s.meses, s.T.fe // 100); s.R, s.B = s.T.R.to_numpy(), s.T.bruto.to_numpy(); s.par = (s.meses // 100) % 2 == 0
        s.fe, s.m, s.fi = s.T.fe.to_numpy(), s.T.m.to_numpy(), s.T.fin.to_numpy()
    def toma(s, q):
        i = np.flatnonzero(q)
        return i if len(i) < 2 else i[~np.r_[False, (s.fe[i][1:] == s.fe[i][:-1]) & (s.m[i][1:] < s.fi[i][:-1])]]
    def mes(s, i, w=None): return np.bincount(s.im[i], s.R[i] if w is None else s.R[i] * w[i], len(s.meses))


def main():
    T, Q, F = carga("NQ"); D = {y: pd.read_pickle(TMP / f"dias_{y}.pkl").fe.to_numpy() for y in ("NQ", "ES", "YM", "RTY")}; V = variantes(T, Q); M = Med(T, 20180101, 20261001, D["NQ"]); ctx = (T.ctx >= 2).to_numpy()
    W = Med(T, 20080101, 20180101, D["NQ"]); O = {}
    for y in ("ES", "YM", "RTY"): t, q, _ = carga(y); O[y] = (t, variantes(t, q), Med(t, 20180101, 20261001, D[y]), Med(t, 20080101, 20180101, D[y]))
    b0 = M.toma(ctx[M.ix]); b = M.mes(b0); n0 = len(b0); print("base", n0, "R", round(M.R[b0].mean(), 4), "Sharpe", round(sh(b), 2), "pares", round(sh(b[M.par]), 2), "impares", round(sh(b[~M.par]), 2), "meses", len(b), "variantes", len(V), "rasgos", len(F))
    def difb(Me, c, v): i, j = Me.toma(c[Me.ix]), Me.toma((c & v)[Me.ix]); return (Me.B[j].mean() - Me.B[i].mean()) if len(j) > 30 else np.nan
    f = []; S = {}
    for k, v in V.items():
        i = M.toma((ctx & v)[M.ix])
        if len(i) < 180: continue
        x = M.mes(i); S[k] = x; d = x * b.std() / x.std() - b; e = M.T.iloc[i]; y = e.R.groupby(e.fe // 10000).mean()
        f.append(dict(v=k, n=len(i), ops_mes=len(i) / len(b), bruto=M.B[i].mean(), R=M.R[i].mean(), sh=sh(x), dsh=sh(x) - sh(b), t_igual=tt(d), sh_par=sh(x[M.par]), sh_imp=sh(x[~M.par]), anios=f"{(y > 0).sum()}/{len(y)}",
                      nq_viejo=difb(W, ctx, v), **{f"{a}_{e_}": difb(O[a][z], (O[a][0].ctx >= 2).to_numpy(), O[a][1][k]) for a in O for e_, z in (("18", 2), ("08", 3)) if (a, e_) != ("RTY", "08")}))
    f = pd.DataFrame(f); K = ["nq_viejo", "ES_18", "ES_08", "YM_18", "YM_08", "RTY_18"]; f["a_favor"] = (f[K] > 0).sum(axis=1).astype(str) + "/6"; f = f.sort_values("dsh", ascending=False); f.round(4).to_csv("criba.csv", index=False)
    pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300); print(f.head(30).round(3).to_string(index=False)); print("mejoran Sharpe:", (f.dsh > 0).sum(), "de", len(f))
    # selección cruzada
    for nom, a, z in (("pares->impares", M.par, ~M.par), ("impares->pares", ~M.par, M.par)):
        r = sorted(S, key=lambda k: -sh(S[k][a]))[:5]; print(nom, [(k, round(sh(S[k][a]) - sh(b[a]), 2), round(sh(S[k][z]) - sh(b[z]), 2)) for k in r])
    ra = pd.Series({k: sh(S[k][M.par]) for k in S}).rank().corr(pd.Series({k: sh(S[k][~M.par]) for k in S}).rank()); print("acuerdo de orden pares/impares", round(ra, 2))
    # máximo bajo azar: los rasgos de cada señal van, juntos, a otra señal del mismo año
    g = np.random.default_rng(7); Z = np.array([V[k][M.ix] for k in S]); c = ctx[M.ix]; an = M.fe // 10000; J = np.flatnonzero(c); mx = []; sol = np.zeros(len(S)); obs = np.array([sh(S[k]) for k in S]); mt = []
    gr = [J[an[J] == y] for y in np.unique(an)]; NP = 400
    for _ in range(NP):
        p = np.arange(len(c))
        for q in gr: p[q] = g.permutation(q)
        X = [M.mes(M.toma(c & z[p])) for z in Z]; s_ = np.array([sh(x) for x in X]); mx.append(s_.max()); sol += s_ >= obs; mt.append(max(tt(x * b.std() / x.std() - b) for x in X))
    mx = np.array(mx); to = f.set_index("v").t_igual; print("max Sharpe obs", round(obs.max(), 2), "azar p50/p95", np.quantile(mx, [.5, .95]).round(2), "p corregido", (mx >= obs.max()).mean()); print("max t obs", round(to.max(), 2), "azar p95", round(np.quantile(mt, .95), 2), "p corregido", (np.array(mt) >= to.max()).mean())
    print("p sueltos:", {k: round(p, 3) for k, p in sorted(zip(S, sol / NP), key=lambda q: q[1])[:14]})


if __name__ == "__main__": main()
