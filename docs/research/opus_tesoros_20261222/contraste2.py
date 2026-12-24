"""Mercados no usados al elegir (YM, RTY), canasta de 4, costo adverso, peor sesión, y T-2 de bonos sin subasta con vecinos."""
# K68: excluye — vía base.Mk.limpia.
from reb import *
P = {}; I = ("ES","NQ","YM","RTY")
for s in ("YM","RTY"): MK[s] = Mk(s); V[s] = z_previo(MK[s])
F7 = lambda M: (M.fin <= 7) & (M.ini > 2)
def J(ss, dias=F7, th=1.0, a="18:30", b="15:55", stop=None): return pd.concat([pata(s, dias, th, a, b, stop) for s in ss])
for s in I: P[f"{s}"] = res(J([s]))
for th in (0.5, 0.75, 1.0, 1.25):
    for h in (5, 7, 12): P[f"4 índices z>{th} T-{h}..1"] = res(J(I, lambda M: (M.fin <= h) & (M.ini > 2), th))
P["4 índices 03:00-15:55"] = res(J(I, a="03:00")); P["4 índices stop1.5"] = res(J(I, stop=1.5)); P["4 índices resto del mes"] = res(J(I, lambda M: (M.fin > 7) & (M.ini > 2)))
F = J(I); F["n"] = F.b - 2 * F.c; P["4 índices costo x2"] = res(F); F = J(("ES","NQ")); F["n"] = F.b - 2 * F.c; P["ES+NQ costo x2"] = res(F)
print(pd.DataFrame(P).T.to_string())
F = J(I); x = F.groupby("f").n.mean(); print("peor sesión", x.min().round(2), "p05", x.quantile(.05).round(2), "acierto", (x > 0).mean().round(2))
al = J(I, lambda M: np.ones(len(M.ses), bool), -99).groupby("f").n.mean(); pos = al.index.isin(x.index); a_ = al.to_numpy(); rng = np.random.default_rng(3); pl = np.array([a_[np.roll(pos, int(q))].mean() for q in rng.integers(10, len(a_) - 10, 2000)]); print("placebo corrimiento 4 índices", a_[pos].mean().round(3), pl.mean().round(3), round((1 + (pl >= a_[pos].mean()).sum()) / 2001, 4))
# placebo de fin de mes corrido: misma regla con la ventana de 7 sesiones terminada k hábiles antes
for q in (3, 5, 7, 9, 11): P[f"ventana T-{q+7}..T-{q+1}"] = r = res(J(I, lambda M: (M.fin > q) & (M.fin <= q + 7) & (M.ini > 2))); print("ventana corrida", q, r["dias"], r["neto"], r["sh"], r["p"])
Q = {}; c = calendario(); A = set(c[~c.tips & ~c.frn].a); todos = set(c.a)
B = lambda dias, a="08:20", b="13:00": pd.concat([(lambda M, r: pd.DataFrame(dict(f=M.ses, s=s, b=r, c=M.c / M.u))[dias(M) & np.isfinite(r)])(MK[s], MK[s].tramo(a, b)) for s in ("ZN","ZB")]).assign(n=lambda t: t.b - t.c)
for f in (1, 2, 3, 4, 5):
    for nm, S in (("cupón", A), ("cualquiera", todos)):
        Q[f"T-{f} sin {nm}"] = res(B(lambda M: (M.fin == f) & ~np.isin(M.ses, list(S)))); Q[f"T-{f} con {nm}"] = res(B(lambda M: (M.fin == f) & np.isin(M.ses, list(S))))
for a, b in (("18:30","13:00"),("18:30","15:00"),("03:00","13:00"),("09:00","13:00"),("08:20","15:00"),("08:20","15:55")): Q[f"T-2 sin cupón {a}-{b}"] = res(B(lambda M: (M.fin == 2) & ~np.isin(M.ses, list(A)), a, b))
Q["todo día sin cupón"] = res(B(lambda M: ~np.isin(M.ses, list(A)) & (M.fin > 5)))
print(pd.DataFrame(Q).T.to_string()); (D / "contraste2.json").write_text(json.dumps({**P, **Q}, indent=1, default=str), encoding="utf-8"); print("variantes", len(P) + len(Q))
