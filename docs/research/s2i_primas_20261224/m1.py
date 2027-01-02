"""I1 cuenta bruto/costo por tramo, I2 canasta de coincidencias, I3 límite en tendencia."""
from senales import *
rng = np.random.default_rng(3); M = {s: P(s) for s in FUT}; mes = np.unique(np.concatenate([M[s].mes for s in ("ZN", "ES")])); mes = mes[mes >= 200800]
S = {(f, s): v for f in FAMS for s in FUT if (v := senal(M[s], f)) is not None}; SAL = []
VENT = dict(sesion=("18:05", "16:35"), noche=("18:05", "09:30"), dia=("09:30", "15:55"))
def fila(id_, X, plac=None):
    X = X[X.f >= 20080101]; r = dict(id=id_, **res(X, mes))
    if plac is not None: r["p_plac"] = round((1 + sum(v >= X.bruto.mean() for v in plac)) / (1 + len(plac)), 3)
    SAL.append(r)
def una(lados, t0, t1, id_, nreps=200, **k):
    """placebo: cada señal corrida en círculo dentro de su mercado, misma ventana."""
    A = {s: (M[s].ops(np.ones(M[s].n), t0, t1, **k), M[s].ops(-np.ones(M[s].n), t0, t1, **k)) for s in lados}; X = pd.concat([M[s].ops(lados[s], t0, t1, **k) for s in lados]); pl = []
    G = {}
    for s in lados:
        a, b = (pd.Series(x.bruto.to_numpy(), x.f).reindex(M[s].fe).to_numpy() for x in A[s]); G[s] = a, b
    for z in rng.uniform(.05, .95, nreps):
        n = v = 0
        for s in lados: L = np.roll(np.nan_to_num(lados[s]), int(z * M[s].n)); g = np.where(L > 0, G[s][0], np.where(L < 0, G[s][1], np.nan)); q = np.isfinite(g) & (M[s].fe >= 20080101); n += q.sum(); v += g[q].sum()
        pl.append(v / max(n, 1))
    fila(id_, X, pl); return X
# referencia swing: cierre 16:00 a cierre 16:00 con la señal de la víspera, sin costo
for f in FAMS:
    L = {s: S[f, s] for s in FUT if (f, s) in S}; tot = pd.concat([pd.DataFrame(dict(g=np.where(l != 0, l * M[s].r1, np.nan), F=q, f=M[s].fe)) for s, (l, q) in L.items()]).dropna(subset=["g"]); tot = tot[tot.f >= 20080101]
    print(f"swing {f}: {len(tot)} días-mercado, bruto {tot.g.mean():+.4f} R/día, t {(lambda d: d.mean() / d.std() * len(d) ** .5)(tot.groupby('f').g.mean()):.2f}")
    for v, (a, b) in VENT.items():
        una({s: l for s, (l, _) in L.items()}, a, b, f"I1|{f}|{v}|todos")
        if f != "ESTACION":
            Z = {}
            for s, (l, q) in L.items(): qq = pd.Series(np.where(l != 0, q, np.nan)).rolling(500, min_periods=100).rank(pct=True).to_numpy(); Z[s] = l * (qq >= .667)
            una(Z, a, b, f"I1|{f}|{v}|fuerte")
fin = lambda p: np.r_[(p.mes[1:] != p.mes[:-1]), True]
for umb in (2, 3):
    V = {}
    for s in FUT:
        v = sum((S[f, s][0] for f in FAMS if (f, s) in S), np.zeros(M[s].n))
        if any((f, s) in S for f in FAMS): V[s] = np.where(np.abs(v) >= umb, np.sign(v), 0)
    V = {s: v for s, v in V.items() if (v != 0).sum() > 30}
    for v in ("sesion", "dia"): una(V, *VENT[v], f"I2|{umb}+ coinciden|{v}")
CL_ = dict(bonos=("ZN", "ZB"), metales=("GC", "SI", "HG"), energia=("CL",), divisas=("6E", "6B"))
for c, L in CL_.items():
    for t0 in ("18:30", "08:20"):
        for k in (.25, .5): una({s: S["TENDENCIA_MVC1", s][0] for s in L}, t0, "15:55", f"I3|{c}|{t0}|lim{k}", lim=k, stop=1.0)
d = pd.DataFrame(SAL); d.to_csv(Path(__file__).parent / "I1_I3.csv", index=False); pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_colwidth", 60)
print(d.drop(columns=["merc", "dias", "a_17", "par", "imp"]).to_string())
