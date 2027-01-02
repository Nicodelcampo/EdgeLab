"""Contexto como puntaje continuo, con y sin rasgos de la ruptura; reemplaza al 2 de 3 o pesa el tamaño. NQ 2018+, DESC.

Todos los rangos son causales (200 señales previas). `sum` = suma de rangos; se opera si supera el cuantil móvil que deja pasar la fracción f."""
from criba import *
EMP = ["v_signo_rango", "t_deriva", "mov_dia", "o_lugar"]                 # empuje: elegidos por signo estable en la criba; por eso se cuentan como mirados


def main():
    T, Q, F = carga("NQ"); D = {y: pd.read_pickle(TMP / f"dias_{y}.pkl").fe.to_numpy() for y in ("NQ", "ES", "YM", "RTY")}
    def prepara(T, Q):
        rk = lambda x: x.rolling(201, min_periods=60).rank(pct=True); q = Q.copy()
        q["ay"], q["ca"], q["no"] = T.c_ayer, T.c_calma, T.groupby("n").c_noche.transform(rk); q["emp"] = q[EMP].mean(axis=1); q["emp"] = q.emp.groupby(T.n).transform(rk); return q.astype(float).fillna(.5)
    q = prepara(T, Q); M = Med(T, 20180101, 20261001, D["NQ"]); W = Med(T, 20080101, 20180101, D["NQ"]); ctx = (T.ctx >= 2).to_numpy(); b = M.mes(M.toma(ctx[M.ix])); P = {}; PES = {}
    corte = lambda s, f: (pd.Series(s).rolling(251, min_periods=60).rank(pct=True) > 1 - f).to_numpy()
    BA = {"ay+ca+no": ["ay", "ca", "no"], "ay+no": ["ay", "no"], "ay+no+emp": ["ay", "no", "emp"], "ay+ca+no+emp": ["ay", "ca", "no", "emp"], "no+emp": ["no", "emp"], "emp": ["emp"]}
    for k, c in BA.items():
        for f in (.3, .4, .45, .5, .6): P[f"{k} f{f}"] = corte(q[c].sum(axis=1), f)
        z = corte(q[c].sum(axis=1), 1.01); r = q[c].sum(axis=1).rolling(251, min_periods=60).rank(pct=True).fillna(.5).to_numpy(); PES[f"tamaño base x {k}"] = (ctx, .5 + r); PES[f"tamaño todo x {k}"] = (np.ones(len(T), bool), np.clip(2 * r - .6, 0, None))
    for x in F:
        if x in BIN: continue
        for sg in (1, -1): P[f"3ctx{'+' if sg > 0 else '-'}{x} f.45"] = corte(q[["ay", "ca", "no"]].sum(axis=1) + (q[x] if sg > 0 else 1 - q[x]), .45)
    a, c, n, e = T.ayer.to_numpy(), T.calma.to_numpy(), T.nocheok.to_numpy(), (q.emp > .5).to_numpy(); s4 = a.astype(int) + c + n + e
    P |= {"ayer y noche": a & n, "ayer o noche": a | n, "2 de 3 ayer,noche,empuje": a.astype(int) + n + e >= 2, "2 de 4": s4 >= 2, "3 de 4": s4 >= 3, "2 de 3 y no contra (emp>.25)": ctx & (q.emp > .25).to_numpy(), "2 de 3 o (1 y emp>.75)": ctx | ((T.ctx == 1).to_numpy() & (q.emp > .75).to_numpy()), "2 de 3 o (1 y emp>.9)": ctx | ((T.ctx == 1).to_numpy() & (q.emp > .9).to_numpy()), "ayer>.4 y noche>.05": (T.c_ayer > .4).to_numpy() & (T.c_noche > .05).to_numpy()}
    fil = []; S = {}
    for k, (v, w) in {**{k: (v, None) for k, v in P.items()}, **PES}.items():
        i = M.toma(v[M.ix]); w_ = None if w is None else w[M.ix]; x = M.mes(i, w_); S[k] = x; j = W.toma(v[W.ix]); ww = np.ones(len(j)) if w is None else w[W.ix][j]; d = x * b.std() / x.std() - b
        r = M.R[i] if w is None else M.R[i] * w_[i] / w_[i].mean(); fil.append(dict(v=k, n=len(i), R=r.mean(), sh=sh(x), dsh=sh(x) - sh(b), t_igual=tt(d), sh_par=sh(x[M.par]), sh_imp=sh(x[~M.par]), viejo_bruto=(W.B[j] * ww).sum() / ww.sum(), viejo_R=(W.R[j] * ww).sum() / ww.sum()))
    f = pd.DataFrame(fil).sort_values("sh", ascending=False); f.round(4).to_csv("puntaje.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    i = W.toma(ctx[W.ix]); print("base", round(sh(b), 2), "viejo bruto", W.B[i].mean().round(3), "neto", W.R[i].mean().round(3), "variantes", len(f)); print(f.head(16).round(3).to_string(index=False)); print(f[~f.v.str.startswith("3ctx")].round(3).to_string(index=False))
    for nom, a_, z in (("pares->impares", M.par, ~M.par), ("impares->pares", ~M.par, M.par)):
        r = sorted(S, key=lambda k: -sh(S[k][a_]))[:5]; print(nom, [(k, round(sh(S[k][a_]) - sh(b[a_]), 2), round(sh(S[k][z]) - sh(b[z]), 2)) for k in r])
    g = np.random.default_rng(3); DD = np.array([S[k] * b.std() / S[k].std() - b for k in S]); DD = DD[DD.std(1) > 1e-9]; t = lambda X: X.mean(1) / X.std(1, ddof=1) * X.shape[1] ** .5; mx = [t(DD * g.choice([-1, 1], DD.shape[1])).max() for _ in range(3000)]
    print("max t", round(t(DD).max(), 2), "p95 azar", round(np.quantile(mx, .95), 2), "p corregido", (np.array(mx) >= t(DD).max()).mean())
    # ridge: aprende con todas las señales de una mitad de años, elige en la otra con el mismo número de operaciones
    cols = ["ay", "ca", "no"] + [x for x in F if x not in BIN]; fe = M.fe; X = q[cols].to_numpy()[M.ix] - .5; y = M.B; yo = W.B; Xo = q[cols].to_numpy()[W.ix] - .5; ap = (fe // 10000) % 2 == 0
    def aj(X, y, l): m = y.mean(); y = np.clip(y, -1, 3); return np.linalg.solve(X.T @ X + l * np.eye(X.shape[1]), X.T @ (y - y.mean()))
    for cn, cc in (("todo", slice(None)), ("sólo ruptura", slice(3, None)), ("sólo contexto", slice(0, 3))):
        for l in (30, 100, 300, 1000):
            p = np.empty(len(y)); 
            for te in (ap, ~ap): p[te] = X[te][:, cc] @ aj(X[~te][:, cc], y[~te], l); p[te] = pd.Series(p[te]).rank(pct=True)
            x = M.mes(M.toma(p > .55)); p2 = Xo[:, cc] @ aj(X[:, cc], y, l); j = W.toma(p2 > np.quantile(p2, .55)); pv = Xo[:, cc] @ aj(X[:, cc], y, l)
            p3 = X[:, cc] @ aj(Xo[:, cc], yo, l); x3 = M.mes(M.toma(p3 > np.quantile(p3, .55))); xb = M.mes(M.toma(ctx[M.ix] & (p > np.quantile(p[ctx[M.ix]], 1 / 3))))
            print(f"ridge {cn} l{l}: cruzado Sharpe {sh(x):.2f} (pares {sh(x[M.par]):.2f}, impares {sh(x[~M.par]):.2f}); base sin el tercio peor {sh(xb):.2f}; aprende 2018+ y mide 2008-17 bruto {W.B[j].mean():.3f}; aprende 2008-17 y mide 2018+ {sh(x3):.2f}")


if __name__ == "__main__": main()
