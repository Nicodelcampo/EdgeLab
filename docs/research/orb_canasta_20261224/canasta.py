"""(1b) Canasta a igual riesgo contra NQ solo, con placebo de contexto corrido, y (2) qué índice operar. DESC 2018+."""
from motor import *
import pickle, itertools
S = pd.read_pickle(TMP / "senales.pkl"); S = S[S.fecha >= 20180101]; P = pickle.load(open(TMP / "panel.pkl", "rb")); D0 = 201801; M = meses_desc(D0); rng = np.random.default_rng(7)
IX = ["NQ", "ES", "YM", "RTY", "EMD"]; K = {s: costo(s) for s in IX}; Ka = {s: costo(s, "adverso") for s in IX}
neto = lambda o: o.assign(R=o.bruto - o.sym.map(K) / o.st, adv=o.bruto - o.sym.map(Ka) / o.st)
S = neto(S); E = elegir(S, nctx(S) >= 2); sh = lambda v: v.mean() / v.std() * 12 ** .5
mes = lambda o, col="R": o.groupby(o.fecha // 100)[col].sum().reindex(M, fill_value=0.)
nq = mes(E[E.sym == "NQ"]); ix = rng.integers(0, len(M), (4000, len(M)))
def contra(v, b=nq):                                     # diferencia a igual volatilidad, bootstrap de meses
    v, b = v.to_numpy(), b.to_numpy(); a, c = v[ix], b[ix]; d = sh(v) - sh(b); q = (a.mean(1) / a.std(1) - c.mean(1) / c.std(1)) * 12 ** .5; return round(d, 2), round((q <= 0).mean(), 3), round(np.corrcoef(v, b)[0, 1], 2)
def fila(nom, o, T):
    r = resumen(o, D0); d, p, c = contra(mes(o)); T.append(dict(var=nom, **r, adv_sh=round(sh(mes(o, "adv")), 2), dSh=d, p_boot=p, corr_NQ=c))
T = []; subs = [("NQ",), ("NQ", "ES"), ("NQ", "YM"), ("NQ", "RTY"), ("NQ", "EMD"), ("NQ", "ES", "YM"), ("NQ", "ES", "YM", "RTY"), tuple(IX), ("ES", "YM", "RTY"), ("ES", "YM", "RTY", "EMD")]
for q in subs: fila("+".join(q), E[E.sym.isin(q)], T)
W = E[E.sym.isin(IX[:4])].copy(); w = np.where(W.sym == "NQ", 3, 1)
for c in ("bruto", "R", "adv"): W[c] = W[c] * w / 2
fila("NQx3+ES+YM+RTY (en R/2)", W, T)
# --- (2) selección. Fuerza = avance desde las 9:30 a favor de la señal, en ATR, al cierre anterior a la entrada
C4 = IX[:4]; F = {k: (pd.DataFrame(v[0][:, 3]).ffill().to_numpy()[:, 0], pd.Series(v[0][930:935, 0]).bfill().iloc[0], v[1]) for k, v in P.items()}
def fz(s, f, m, l): q = F.get((s, f)); return np.nan if q is None else l * (q[0][m - 1] - q[1]) / q[2]
def nota(o):
    Z = np.array([[fz(s, f, m, l) for s in C4] for f, m, l in zip(o.fecha, o.m, o.s)]); yo = np.array([C4.index(s) for s in o.sym]); own = Z[np.arange(len(o)), yo]; return own >= np.nanmax(Z, 1), own <= np.nanmin(Z, 1), (Z > 0).sum(1) - (own > 0)
E4 = E[E.sym.isin(C4)].copy(); E4["mejor"], E4["peor"], E4["favor"] = nota(E4)
B = S[S.sym.isin(C4)]                                     # rupturas de los cuatro, con o sin contexto: cuántos otros ya rompieron para el mismo lado
r1 = {(a, b): list(zip(g.m, g.s, g.sym)) for (a, b), g in B.groupby(["fecha", "n"])}
E4["rotos"] = [len({q[2] for q in r1[f, n] if q[0] < m and q[1] == l and q[2] != s}) for f, n, m, l, s in zip(E4.fecha, E4.n, E4.m, E4.s, E4.sym)]
orden = {"NQ": 0, "ES": 1, "YM": 2, "RTY": 3}; Q = E4.assign(o=E4.sym.map(orden)).sort_values(["fecha", "m", "o"]); pr = Q.groupby("fecha").first()
fila("primero en romper (todas sus ops)", E4[E4.sym.to_numpy() == pr.sym.reindex(E4.fecha).to_numpy()], T); fila("primera op del día", E4.loc[Q.groupby("fecha").head(1).index], T)
def en(s, f, m, l):
    x, atr = P[s, f]; m = int(m)
    if not np.isfinite(x[m, 3]): return None
    lv = dia5(x, 930, 78)[3]; st = .4 * atr; g, r = salir(x, m, l, st, lv, 930, 1315); return (s, f, 0, m, r, l, st, x[m, 0], g / st)
col = ["sym", "fecha", "n", "m", "fin", "s", "st", "px", "bruto"]; arma = lambda L: neto(pd.DataFrame([q for q in L if q], columns=col)); pr = pr.reset_index()
todos = {(s, i): en(s, int(q.fecha), q.m, q.s) if (s, int(q.fecha)) in P else None for i, q in pr.iterrows() for s in C4}
def pick(fn): return arma([todos[fn(i, q), i] for i, q in pr.iterrows()])
zf = [[fz(s, int(q.fecha), int(q.m), q.s) for s in C4] for _, q in pr.iterrows()]; print('días sin fuerza (hueco de datos a las 9:30):', [int(pr.fecha[i]) for i, z in enumerate(zf) if np.isnan(z).all()], sum(np.isnan(z).any() for z in zf)); zf = [z if not np.isnan(z).all() else [0.] * 4 for z in zf]
fila("1ra señal del grupo, opera el más fuerte", pick(lambda i, q: C4[int(np.nanargmax(zf[i]))]), T); fila("1ra señal del grupo, opera el más débil", pick(lambda i, q: C4[int(np.nanargmin(zf[i]))]), T)
for s in C4: fila(f"1ra señal del grupo, siempre {s}", pick(lambda i, q: s), T)
fila("ops sólo si es el más fuerte de 4", E4[E4.mejor], T); fila("ops sólo si es el más débil de 4", E4[E4.peor], T)
N = E4[E4.sym == "NQ"]
for nom, m in (("NQ si es el más fuerte", N.mejor), ("NQ si no es el más fuerte", ~N.mejor), ("NQ con 3 a favor", N.favor == 3), ("NQ con menos de 3 a favor", N.favor < 3), ("NQ si nadie rompió antes", N.rotos == 0), ("NQ si 1+ rompió antes", N.rotos > 0), ("NQ si 2+ rompieron antes", N.rotos > 1)): fila(nom, N[m], T)
T = pd.DataFrame(T); print(T.to_string(index=False)); T.to_csv("canasta.csv", index=False)
D = E.groupby(["fecha", "sym"]).R.sum().unstack(); print("\ncorrelación diaria (días en que ambos operan)\n", D.corr().round(2)); print("mensual\n", D.fillna(0).groupby(D.index // 100).sum().corr().round(2)); print("días con señal", D.notna().sum().to_dict(), "días NQ", D.NQ.notna().sum(), "días sin NQ con otro", (D[C4].notna().any(axis=1) & D.NQ.isna()).sum())
x = D[D.NQ.isna()][["ES", "YM", "RTY"]].sum(axis=1); print("suma ES+YM+RTY en días sin NQ: media", x.mean().round(3), "n", len(x), "t", (x.mean() / x.std() * len(x) ** .5).round(2))
print("mismo lado que NQ el mismo día:", {s: round((lambda a, b: (a.reindex(b.index) == b).mean())(E[E.sym == "NQ"].groupby("fecha").s.first(), E[(E.sym == s) & E.fecha.isin(D.index[D.NQ.notna()])].groupby("fecha").s.first()), 2) for s in IX[1:]})
# placebo: índice al azar y contexto corrido entre los días DESC
az = [];
for _ in range(500): c = rng.integers(0, 4, len(pr)); az.append(sh(mes(pick(lambda i, q: C4[c[i]]))))
print("índice al azar: Sharpe medio", round(np.mean(az), 2), "p95", round(np.quantile(az, .95), 2))
X = {s: S[S.sym == s] for s in C4}; CT = {s: pd.DataFrame({"d": sorted(X[s].fecha.unique())}).merge(X[s].drop_duplicates("fecha")[["fecha", "ayer", "calma", "noche"]], left_on="d", right_on="fecha") for s in C4}; pl = {q: [] for q in (("NQ",), tuple(C4), ("ES", "YM", "RTY"))}
for _ in range(400):
    k = rng.uniform(.01, .99); pt = {}
    for s in C4:
        c = CT[s]; kk = max(5, int(k * len(c))); j = np.roll(np.arange(len(c)), kk); mp = pd.DataFrame(dict(ayer=c.ayer.to_numpy()[j], calma=c.calma.to_numpy()[j], noche=c.noche.to_numpy()[j]), index=c.d); y = X[s].copy()
        for a in mp: y[a] = mp[a].reindex(y.fecha).to_numpy()
        pt[s] = mes(elegir(y, nctx(y) >= 2))
    for q in pl: pl[q].append(sh(sum(pt[s] for s in q)))
for q, v in pl.items(): print("contexto corrido", q, "real", round(sh(mes(E[E.sym.isin(q)])), 2), "medio", round(np.mean(v), 2), "p95", round(np.quantile(v, .95), 2), "p", (np.array(v) >= sh(mes(E[E.sym.isin(q)]))).mean())
E.to_pickle(TMP / "elegidas.pkl")
