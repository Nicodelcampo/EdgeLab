"""Segunda pasada de elección: vecinos de lo que quedó (umbral 0,25 a 0,35; víspera grande; el euro no acompaña; límite; salida). Escribe ELECCION_2.csv."""
from elegir import *
N0 = len(V); CT = {}
def ctx(k, **q):
    c = (k, tuple(sorted(q.items())))
    if c not in CT: CT[c] = anota(J(k=k, **q), FUT, MET)
    return CT[c]
W = {"base": B}
def add(n, d): W[n] = pon(n, d)
for k in (.25, .35): add(f"umbral {k}", J(k=k))
add("límite u0.25", J(k=.25, modo="limite"))
for k in (.2, .25, .3, .35):
    A = ctx(k)
    for v in (.7, .85, 1., 1.15, 1.3): add(f"u{k} víspera>{v}", A[A.previo_r >= v])
    for e in (0., .05, .1, .15): add(f"u{k} euro<{e}", A[A.eur < e])
    add(f"u{k} víspera>1 y euro<0.1", A[(A.previo_r >= 1) & (A.eur < .1)])
for k in (.2, .25, .3): A = ctx(k, modo="limite"); add(f"límite u{k} víspera>1", A[A.previo_r >= 1]); add(f"límite u{k} euro<0.1", A[A.eur < .1])
for s, n in ((360, "00:00"), (540, "03:00"), (860, "08:20")): A = ctx(.3, sal=s); add(f"u0.3 salida {n}", A); add(f"u0.3 víspera>1 salida {n}", A[A.previo_r >= 1])
for s in (.5, .8): add(f"u0.3 stop {s}", J(k=.3, stop=s))
if __name__ == "__main__":
    ms = np.unique(np.concatenate([FUT[s].ses // 100 for s in MET])); R = []
    for n, d in W.items():
        x = d.groupby("ses").n.sum(); m = d.n.groupby(d.ses // 100).sum().reindex(ms).fillna(0); f = x.cumsum(); y = d.n.groupby(d.ses // 10000).sum()
        R.append(dict(variante=n, ops=len(d), noches=len(x), neto_op=d.n.mean(), t=tt(x), neto_mes=m.mean(), sharpe=m.mean() / m.std() * 12 ** .5, sh_h18=m[ms < 201900].mean() / m[ms < 201900].std() * 12 ** .5, sh_19=m[ms > 201900].mean() / m[ms > 201900].std() * 12 ** .5, caida=(f.cummax() - f).max(), **{s: d[d.sym == s].n.mean() for s in MET}, anios=f"{(y > 0).sum()}/{len(y)}", sin10=x.sort_values().iloc[:-10].mean()))
    R = pd.DataFrame(R).round(3); R.to_csv(AQUI / "ELECCION_2.csv", index=False); print("N total", len(V)); print(R.to_string(index=False))
