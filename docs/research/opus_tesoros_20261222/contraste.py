"""Contraste de las dos pistas: INDICES compran lo rezagado al final del mes, y T-2 de bonos sin subasta."""
# K68: excluye — vía base.Mk.limpia.
from reb import *
from edgelab import noticias
E, N = MK["ES"], MK["NQ"]
def ibs10(M):
    """IBS de la víspera 09:30-15:55 <= 0,10 (precios del caché de 5 min)."""
    i, j = (570 + 330) // 5, (955 + 330) // 5; ok = np.isfinite(M.H[:, i:j]).any(1); h, l = np.full(len(M.ses), np.nan), np.full(len(M.ses), np.nan); h[ok], l[ok] = np.nanmax(M.H[ok, i:j], 1), np.nanmin(M.L[ok, i:j], 1)
    x = (M.px("15:55") - l) / (h - l); y = np.r_[np.nan, x[:-1]]; y[~M.contigua] = np.nan; return y
IB = {s: ibs10(MK[s]) for s in ("ES","NQ")}; F7 = lambda M: (M.fin <= 7) & (M.ini > 2)
def junto(dias, th=1.0, a="18:30", b="15:55", stop=None): return pd.concat([pata(s, lambda M, s=s: dias(M, s), th, a, b, stop) for s in ("ES","NQ")])
P = {}; base = lambda M, s: F7(M)
P["base"] = res(junto(base)); P["sin IBS10"] = res(junto(lambda M, s: F7(M) & ~(IB[s] <= .10))); P["sólo IBS10"] = res(junto(lambda M, s: F7(M) & (IB[s] <= .10)))
for h in (3,4,5,6,8,9,10,12): P[f"T-{h}..1"] = res(junto(lambda M, s: (M.fin <= h) & (M.ini > 2)))
for t in (.6,.75,.9,1.1,1.25,1.5): P[f"z>{t}"] = res(junto(base, t))
for st in (.75, 1., 1.5): P[f"stop {st}"] = res(junto(base, stop=st))
for a, b in (("18:30","03:00"),("18:30","09:30"),("03:00","15:55"),("09:30","15:55"),("09:30","16:30"),("18:30","16:30")): P[f"{a}-{b}"] = res(junto(base, a=a, b=b))
# control 1: el rezago medido en ventana móvil de n sesiones contiguas, cerca y lejos del fin de mes
for n in (10, 15):
    dd = (d.a - d.b); W = {}
    for s in ("ES","NQ"):
        M = MK[s]; x = dd.reindex(M.ses).to_numpy(); r = pd.Series(x).rolling(n).sum().to_numpy(); r = r / pd.Series(r).rolling(250, min_periods=60).std().shift(1).to_numpy(); y = np.r_[np.nan, r[:-1]]; y[~M.contigua] = np.nan; W[s] = y
    G = V.copy(); V.update(W); P[f"móvil {n}s, T-7..1"] = res(junto(base)); P[f"móvil {n}s, resto"] = res(junto(lambda M, s: M.fin > 7)); V.update(G)
# control 2: sólo caída de ES en el mes
g2 = d.a.fillna(0).groupby(d.index // 100).cumsum(); z2 = g2 / ((g2 / k ** .5).rolling(250, min_periods=60).std().shift(1) * k ** .5); g3 = d.b.fillna(0).groupby(d.index // 100).cumsum(); z3 = g3 / ((g3 / k ** .5).rolling(250, min_periods=60).std().shift(1) * k ** .5); G = V.copy(); ZZ = Z
import reb
for nm, q in (("sólo acciones caen", z2), ("sólo bonos suben", -z3)):
    reb.Z = q; V.update({s: z_previo(MK[s]) for s in ("ES","NQ")}); P[nm] = res(junto(base)); P[nm + " resto"] = res(junto(lambda M, s: (M.fin > 7) & (M.ini > 2)))
reb.Z = ZZ; V.update(G)
print(pd.DataFrame(P).T.to_string())
F = junto(base); x = F.groupby("f").n.mean(); m = x.groupby(x.index // 100).sum(); print("meses con operación", len(m), "positivos", (m > 0).mean().round(2)); print(m.sort_values().round(2).iloc[[0,1,2,-3,-2,-1]].to_dict()); print(x.groupby(x.index // 10000).agg(["sum","count"]).T.round(2).to_string())
# correlación mensual con IBS10 por sesión
ib = pd.concat([pd.DataFrame(dict(f=M.ses, n=M.tramo("18:30","15:55") - M.c / M.u))[(IB[s] <= .10)] for s, M in (("ES",E),("NQ",N))]).dropna(); ib = ib.groupby("f").n.mean(); ib = ib.groupby(ib.index // 100).sum().reindex(MESES, fill_value=0); print("corr mensual con IBS10:", round(float(np.corrcoef(ib, m.reindex(MESES, fill_value=0))[0, 1]), 2))
# placebo: conservar cuántos días por mes, elegir otros días al azar del mismo año fuera de la señal; y corrimiento circular
al = junto(lambda M, s: np.ones(len(M.ses), bool), -99).groupby("f").n.mean(); pos = al.index.isin(x.index); rng = np.random.default_rng(3); a_ = al.to_numpy(); ob = a_[pos].mean(); pl = np.array([a_[np.roll(pos, int(q))].mean() for q in rng.integers(10, len(a_) - 10, 2000)]); print("placebo corrimiento: obs", ob.round(3), "media", pl.mean().round(3), "p", round((1 + (pl >= ob).sum()) / 2001, 4))
(D / "contraste_indices.json").write_text(json.dumps(P, indent=1, default=str), encoding="utf-8"); print("variantes", len(P))
