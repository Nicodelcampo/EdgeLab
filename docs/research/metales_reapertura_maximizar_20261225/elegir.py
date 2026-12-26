"""Elección en GC, SI y HG (todos los años DESC). Escribe ELECCION.csv y AZAR.csv."""
from motor import *
MET = ("GC", "SI", "HG"); FUT = {s: futuro(s) for s in MET + ("6E", "ES")}
V = {}                                                                          # nombre -> tabla de operaciones con columna n = neto ponderado
J = lambda ms=MET, **k: pd.concat([ops(FUT[s], **k) for s in ms], ignore_index=True)
def pon(n, d, w=None): d = d.copy(); w = np.ones(len(d)) if w is None else np.asarray(w, float); d["n"], d["b"], d["w"] = (d.g - d.c) * w, d.g * w, w; V[n] = d; return d
B = pon("base", J())
for k in (.1, .15, .25, .3, .4, .5, .6): pon(f"E umbral {k}", J(k=k))
for k in (.5, .75, 1., 1.25, 1.5): pon(f"E umbral franja {k}", J(k=k, unidad="franja"))
for k in (.2, .3):
    for a, b, n in ((6, 30, "18:06-18:30"), (6, 60, "18:06-19:00"), (30, 120, "18:30-20:00")): pon(f"E ventana {n} u{k}", J(k=k, ini=a, fin=b))
for k in (.2, .3, .4): pon(f"E ref 16:59 u{k}", J(k=k, ref="1659")); pon(f"E límite u{k}", J(k=k, modo="limite"))
for n, ks in (("mitades 0.2/0.4", (.2, .4)), ("tercios 0.2/0.3/0.4", (.2, .3, .4))):
    for m in ("mercado", "limite"): d = pd.concat([J(k=k, modo=m) for k in ks], ignore_index=True); pon(f"E {n} {m}", d, np.full(len(d), 1 / len(ks)))
for g in ("vela", "retro", "vuelve"):
    for k in (.2, .3): pon(f"E giro {g} u{k}", J(k=k, giro=g))
for s, n in ((240, "22:00"), (360, "00:00"), (540, "03:00"), (860, "08:20")): pon(f"S {n}", J(sal=s))
for o in (.5, 1., "mas"): pon(f"S objetivo {o}", J(objetivo=o)); pon(f"S objetivo {o} u0.3", J(objetivo=o, k=.3))
for s in (.3, .5, .8, 1.2): pon(f"S stop {s}", J(stop=s))
pon("S stop 0.5 objetivo 1", J(stop=.5, objetivo=1.))
# contexto
for k in (.2, .3):
    A = anota(J(k=k), FUT, MET); A.to_pickle(TMP / f"ctx{k}.pkl"); e = "" if k == .2 else " u0.3"
    F = {"solo (otros <0.1)": A.comp < .1, "acompañado (otros >=0.1)": A.comp >= .1, "solo (otros <0.05)": A.comp < .05, "solo (otros <0.15)": A.comp < .15, "euro no acompaña": A.eur < .05, "euro acompaña": A.eur >= .05, "ES quieto": A.es < .1, "ES movido": A.es >= .1,
         "volumen bajo": A.vol < 1.5, "volumen alto": A.vol >= 1.5, "volumen muy alto": A.vol >= 3, "víspera chica": A.previo_r < 1, "víspera grande": A.previo_r >= 1, "golpe a favor de la víspera": A.previo_d > 0, "golpe contra la víspera": A.previo_d < 0,
         "golpe a favor de 16-17": A.tarde > 0, "golpe contra 16-17": A.tarde < 0, "domingo": A.dom, "lunes a jueves": ~A.dom.astype(bool), "sin noche Fed": ~A.fed.astype(bool), "rápido <18:20": A.j < 20, "lento >=18:20": A.j >= 20, "compras": A.lado > 0, "ventas": A.lado < 0,
         "solo y euro quieto": (A.comp < .1) & (A.eur < .05)}
    for n, m in F.items(): pon(f"C {n}{e}", A[np.asarray(m, bool)])
# relativo: apartamiento contra la media de los otros
def rel(ms):
    R = {}
    for s in ms:
        X = {}
        for q in ms:
            p = FUT[q]; z = (p.F - p.F[:, [5]]) / p.u[:, None]; X[q] = pd.DataFrame(z, index=p.ses).reindex(FUT[s].ses).to_numpy()
        R[s] = X[s] - np.nanmean(np.stack([X[q] for q in ms if q != s]), 0) if len(ms) > 2 else X[s] - X[[q for q in ms if q != s][0]]
    return R
for k in (.2, .3):
    R = rel(MET); pon(f"R apartado de los otros u{k}", pd.concat([ops(FUT[s], k=k, x=R[s]) for s in MET], ignore_index=True))
    R = rel(("GC", "SI")); P2 = [ops(FUT[s], k=k, x=R[s]) for s in ("GC", "SI")]; c = set(P2[0].ses) & set(P2[1].ses); d = pd.concat([x[x.ses.isin(c)] for x in P2], ignore_index=True); pon(f"R par oro-plata u{k}", d, np.full(len(d), .5)); pon(f"R sólo plata, contra oro u{k}", P2[1])
# tamaño
pon("T peso por golpe en ruidos", B, np.clip(B.golpef / B.golpef.expanding(20).median().shift(1).fillna(1), .5, 2)); pon("T sin cobre", B[B.sym != "HG"]); pon("T sólo plata", B[B.sym == "SI"]); pon("T un riesgo por noche", B, 1 / B.groupby("ses").g.transform("size"))
if __name__ == "__main__":
    MES = len({x // 100 for s in MET for x in FUT[s].ses}); cal = np.unique(np.concatenate([d.ses for d in V.values()])); S = {n: d.groupby("ses").n.sum().reindex(cal).fillna(0).to_numpy() for n, d in V.items()}; G = {n: d.groupby("ses").b.sum().reindex(cal).fillna(0).to_numpy() for n, d in V.items()}
    b = S["base"]; v19 = cal >= 20190101; R = []
    for n, d in V.items():
        x = S[n]; o = x != 0; z = x - b; f = np.cumsum(x); m = [(d[d.sym == s].n.sum() - V["base"][V["base"].sym == s].n.sum()) / MES for s in MET]
        R.append(dict(variante=n, ops=len(d), noches=int(o.sum()), bruto_op=d.g.mean(), neto_op=np.average(d.g - d.c, weights=d.w), t=tt(x[o]), neto_mes=x.sum() / MES, neto_mes_h18=x[~v19].sum() / (MES * .62), neto_mes_19=x[v19].sum() / (MES * .38), caida=(np.maximum.accumulate(f) - f).max(), dif_mes=z.sum() / MES, t_dif=tt(z[(x != 0) | (b != 0)]), dif_h18=z[~v19].sum() / MES, dif_19=z[v19].sum() / MES, metales_mejor=sum(q > 0 for q in m)))
    R = pd.DataFrame(R).round(3); R.to_csv(AQUI / "ELECCION.csv", index=False); print("meses", MES, "N", len(R)); print(R.to_string(index=False))
    rng = np.random.default_rng(7); A = np.stack([S[n] for n in V]); Gm = np.stack([G[n] for n in V]); C = Gm - A; Z = A - b; mz, mt, md = [], [], []
    ac = A != 0; nz = Z != 0
    def ts(X, k): m = X.sum(1) / k; return m / np.sqrt(np.maximum((X ** 2).sum(1) / k - m ** 2, 1e-12)) * np.sqrt(k)
    for _ in range(1000):
        s = rng.choice([-1, 1], len(cal)); X = Gm * s - C; mt.append(np.nanmax(ts(X, np.maximum(ac.sum(1), 6)))); md.append(np.nanmax(ts((Z * s)[1:], np.maximum(nz.sum(1)[1:], 6)))); mz.append((Z * s).sum(1).max() / MES)
    q = pd.DataFrame([dict(que="mejor t neta, signo al azar", mediana=np.median(mt), p95=np.quantile(mt, .95), observada=np.nanmax(ts(A, np.maximum(ac.sum(1), 6)))), dict(que="mejor t de la diferencia", mediana=np.median(md), p95=np.quantile(md, .95), observada=np.nanmax(ts(Z[1:], np.maximum(nz.sum(1)[1:], 6)))), dict(que="mejor diferencia ATR/mes", mediana=np.median(mz), p95=np.quantile(mz, .95), observada=Z.sum(1).max() / MES)]).round(3); q.to_csv(AQUI / "AZAR.csv", index=False); print(q.to_string(index=False))
