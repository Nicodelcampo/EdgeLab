"""(4) Ruptura NY de BTC y ETH (serie congelada) junto al ORB de índices, y control de la única pata nueva con bruto: DAX 09:00 de Fráncfort."""
from motor import *
rng = np.random.default_rng(11); sh = lambda v: np.mean(v) / np.std(v, ddof=1) * 12 ** .5; E = pd.read_pickle(TMP / "elegidas.pkl"); OP = pd.read_pickle(TMP / "clases.pkl")
c = pd.read_csv(RAIZ / "docs/research/opus_nuevo_cripto_20261222/SERIE_RUPTURA_NY_DESC.csv"); c["fecha"] = c.fecha.str.replace("-", "").astype(int); c = c[[a5_bloque(f) == "DESC" for f in c.fecha]].set_index("fecha").neto
d = elegir(OP["DAX 09:00 a 16:55"], OP["DAX 09:00 a 16:55"].ctx >= 0); d = d[d.fecha >= 20180101]; dia = lambda o: o.groupby("fecha").R.sum()
nq, c4, tres = dia(E[E.sym == "NQ"]), dia(E[E.sym.isin(["NQ", "ES", "YM", "RTY"])]), dia(E[E.sym.isin(["NQ", "ES"])]); dx = dia(d)
def par(na, a, nb, b, desde):
    M = meses_desc(desde); A, B = (x[x.index // 100 >= desde].groupby(x.index[x.index // 100 >= desde] // 100).sum().reindex(M, fill_value=0.) for x in (a, b)); z = pd.concat([a[a != 0], b[b != 0]], axis=1, join="inner"); z = z[z.index // 100 >= desde]; a_, b_ = A / A.std(), B / B.std(); f = {}
    ix = rng.integers(0, len(M), (4000, len(M))); sb = lambda v: v.to_numpy()[ix].mean(1) / v.to_numpy()[ix].std(1, ddof=1)
    for w in (1, .5): s = a_ + w * b_; f[f"sh_{w}"] = round(sh(s), 2); f[f"p_{w}"] = round((sb(s) <= sb(a_)).mean(), 3)
    s = a_ + .5 * b_; yy = s.groupby(np.array(M) // 100).sum(); mdd = lambda s: ((s.cumsum() - s.cumsum().cummax()).min() / s.std()).round(2)
    return dict(a=na, b=nb, meses=len(M), sh_a=round(sh(A), 2), sh_b=round(sh(B), 2), corr_mes=round(np.corrcoef(A, B)[0, 1], 2), dias_ambos=len(z), corr_dia_ambos=round(z.corr().iloc[0, 1], 2), **f, sin3_a=round(sh(A.sort_values()[:-3]), 2), sin3=round(sh(s.sort_values()[:-3]), 2), anios=f"{(yy > 0).sum()}/{len(yy)}", mdd_a=mdd(A), mdd=mdd(s))
T = pd.DataFrame([par("NQ", nq, "BTC+ETH", c, 202001), par("NQ+ES", tres, "BTC+ETH", c, 202001), par("4 índices", c4, "BTC+ETH", c, 202001), par("NQ", nq, "DAX 09:00", dx, 201801)]); print(T.to_string(index=False)); T.to_csv("junta.csv", index=False)
M = meses_desc(202001); print("ops NQ/mes", (E[(E.sym == "NQ") & (E.fecha > 20200000)]).shape[0] / len(M), "días cripto/mes", (c != 0).sum() / len(M))
l = E[(E.sym == "NQ")].groupby("fecha").s.first(); z = c[c != 0]; print("días cripto con NQ largo/corto/sin señal", (l.reindex(z.index) == 1).sum(), (l.reindex(z.index) == -1).sum(), l.reindex(z.index).isna().sum(), "media pb", [round(z[l.reindex(z.index).fillna(0) == k].mean() * 1e4, 1) for k in (1, -1, 0)])
q = d.assign(y=d.fecha // 10000).groupby("y").agg(n=("R", "size"), bruto=("bruto", "mean"), R=("R", "mean")).round(3); print(q.T.to_string()); pb = (d.st / .4).mean(); print("DAX costo 1,5 pts en pb", (1.5 / d.px).mean() * 1e4)
for k in (1, 2, 3): r = d.bruto - d.px * k * 1e-4 / d.st; o = d.assign(R=r); print("costo", k, "pb", {a: resumen(o, 201801)[a] for a in ("neto", "t_dia", "sh", "sin3", "par", "impar", "anios")})
# placebo DAX: mismo minuto, lado y stop en ATR, en otro día DESC al azar a menos de 60 sesiones; la salida por VWAP es la de ese otro día
A, dias = sesiones("DAX", "Europe/Berlin"); fe = dias.strftime("%Y%m%d").astype(int).to_numpy(); atr = contexto(A, dias, 900, 1375, "propia")[0]; pos = {f: i for i, f in enumerate(fe)}; ok = np.array([f >= 20180101 and f <= 20260929 and a5_bloque(int(f)) == "DESC" for f in fe]) & np.isfinite(A[:, 1360:1375, 3]).any(1) & np.isfinite(atr); I = np.flatnonzero(ok); lv = {i: dia5(A[i], 900, 96)[3] for i in I}; M = meses_desc(201801); R = []
for _ in range(40):
    b = [];
    for f, m, s, k in zip(d.fecha, d.m, d.s, d.st):
        i = np.searchsorted(I, pos[f]) + int(rng.integers(5, 60)) * rng.choice([-1, 1]); i = I[i % len(I)]
        if np.isfinite(A[i, m, 3]): b.append(salir(A[i], m, s, .4 * atr[i], lv[i], 900, 1375)[0] / (.4 * atr[i]))
    R.append(np.mean(b))
print("DAX placebo bruto medio", round(np.mean(R), 4), "desvío", round(np.std(R), 4), "máx", round(max(R), 4), "real", round(d.bruto.mean(), 4))
