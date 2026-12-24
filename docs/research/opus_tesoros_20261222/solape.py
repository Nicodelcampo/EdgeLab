"""Solape del candidato con caída fuerte de la víspera (F-CAIDA-FUERTE-SESION) e IBS10; BH con el conteo completo."""
# K68: excluye — vía base.Mk.limpia.
from reb import *
I = ("ES","NQ","YM","RTY")
for s in ("YM","RTY"): MK[s] = Mk(s); V[s] = z_previo(MK[s])
r = d.a; q = r.abs().rolling(250, min_periods=60).quantile(.67).shift(1); caida = (r < 0) & (r.abs() > q)
def pre(M, x): y = np.r_[0.0, x.reindex(M.ses).fillna(False).to_numpy(float)[:-1]]; y[~M.contigua] = 0; return y > 0
F7 = lambda M: (M.fin <= 7) & (M.ini > 2); J = lambda dias, th=1.0: pd.concat([pata(s, dias, th, "18:30", "15:55") for s in I])
P = {"candidato": res(J(F7)), "víspera sin caída fuerte": res(J(lambda M: F7(M) & ~pre(M, caida))), "víspera con caída fuerte": res(J(lambda M: F7(M) & pre(M, caida))), "caída fuerte, todo el mes": res(J(lambda M: pre(M, caida), -99)), "caída fuerte sin candidato": res(J(lambda M: pre(M, caida) & ~((M.fin <= 7) & (V[M.sym] < -1)), -99))}
print(pd.DataFrame(P).T.to_string()); mm = lambda F: (lambda x: x.groupby(x.index // 100).sum().reindex(MESES, fill_value=0))(F.groupby("f").n.mean())
def ibs(M):
    i, j = 180, 257; ok = np.isfinite(M.H[:, i:j]).any(1); h, l = np.full(len(M.ses), np.nan), np.full(len(M.ses), np.nan); h[ok], l[ok] = np.nanmax(M.H[ok, i:j], 1), np.nanmin(M.L[ok, i:j], 1); y = np.r_[np.nan, ((M.px("15:55") - l) / (h - l))[:-1]]; y[~M.contigua] = np.nan; return y <= .10
c = mm(J(F7)); print("corr mensual con caída fuerte", round(c.corr(mm(J(lambda M: pre(M, caida), -99))), 2), "con IBS10", round(c.corr(mm(J(ibs, -99))), 2))
O = [json.loads((D / f).read_text(encoding="utf-8")) for f in ("eom_vecinos.json","reb.json")]; ps = [float(v["p"]) for o in O for v in o.values()]; n0 = 980 + 1404
print("reglas netas antes de elegir", len(ps), "q sólo reglas", round(min(bh_fdr(ps)[1]), 3), "q con las", n0, "celdas del mapa como p=1:", round(min(bh_fdr(ps + [1.0] * n0)[1]), 3))
