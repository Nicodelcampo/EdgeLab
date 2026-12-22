"""Rebalanceo de fin de mes: comprar en la sesión lo que quedó rezagado en el mes (acciones contra bonos), y tramo largo de bonos con noche."""
# K68: excluye — vía base.Mk.limpia y cortes de contigüidad en el acumulado del mes.
from base import *
import json, itertools
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques, bh_fdr
MK = {s: Mk(s) for s in ["ZN","ZB","ES","NQ"]}; MESES = np.unique(MK["ES"].ses // 100)
def mtd(M):
    p = M.px("15:55"); r = np.r_[np.nan, p[1:] / p[:-1] - 1]; r[~M.contigua | M.empalme] = np.nan; return pd.Series(r, M.ses)
d = pd.DataFrame(dict(a=mtd(MK["ES"]), b=mtd(MK["ZN"]))).dropna(how="all"); g = (d.a.fillna(0) - d.b.fillna(0)).groupby(d.index // 100).cumsum()
k = d.groupby(d.index // 100).cumcount() + 1; esc = (g / k ** .5).rolling(250, min_periods=60).std().shift(1) * k ** .5; Z = g / esc
def z_previo(M):
    gg = Z.reindex(M.ses).to_numpy(); v = np.r_[np.nan, gg[:-1]]; v[~M.contigua] = np.nan; v[M.ses // 100 != np.r_[0, M.ses[:-1]] // 100] = np.nan; return v
V = {s: z_previo(M) for s, M in MK.items()}
def pata(s, dias, th, a, b, stop=None, lados=(1,)):
    M = MK[s]; v = V[s] * (1 if s[0] == "Z" else -1); R = []         # v > 0: este activo quedó rezagado -> comprar
    for l in lados:
        r = M.tramo(a, b, stop, l); e = dias(M) & (l * v > th) & np.isfinite(r); R.append(pd.DataFrame(dict(f=M.ses[e], s=s, l=l, b=r[e], c=(M.c / M.u / (stop or 1))[e])))
    F = pd.concat(R); F["n"] = F.b - F.c; return F
def res(F, grupos=1):
    if len(F) < 20: return dict(dias=len(F), p=1.0)
    x = F.groupby("f")[["b","n"]].mean(); m = x.n.groupby(x.index // 100).sum().reindex(MESES, fill_value=0.0); v = m.to_numpy(); s_ = lambda q: round(q.mean() / q.std(ddof=1) * 12 ** .5, 2); an = x.n.groupby(x.index // 10000).sum()
    return dict(dias=len(x), dm=round(len(x) / len(MESES), 2), bruto=round(F.b.mean(), 3), costo=round(F.c.mean(), 3), neto=round(F.n.mean(), 3), sh=s_(v), sh22=s_(m[m.index > 202200].to_numpy()), sin3=s_(np.sort(v)[:-3]), p=round(bootstrap_p_mensual(v, seed=1), 4), anios=f"{(an > 0).sum()}/{len(an)}", **{q: round(F[F.s == q].n.mean(), 3) for q in F.s.unique()})
if __name__ == "__main__":
    P = {}
    for (gn, gs), (dn, dd), th in itertools.product({"BONOS": ["ZN","ZB"], "INDICES": ["ES","NQ"], "LAS4": ["ZN","ZB","ES","NQ"]}.items(), {"T-3..1": (1,3), "T-5..1": (1,5), "T-7..1": (1,7), "resto(>7)": (8,30)}.items(), (0, 0.5, 1.0)):
        dias = lambda M: (M.fin >= dd[0]) & (M.fin <= dd[1]) & (M.ini > 2)
        for vn, (a, b) in {"FULL": ("18:30","15:55"), "NY": ("08:20","15:00")}.items():
            P[f"{gn} compra rezagado {dn} z>{th} {vn}"] = res(pd.concat([pata(s, dias, th, a, b) for s in gs]))
            if gn != "LAS4": P[f"{gn} vende ganador {dn} z>{th} {vn}"] = res(pd.concat([pata(s, dias, th, a, b, None, (-1,)) for s in gs]))
    T = pd.DataFrame(P).T; T["q"] = bh_fdr(T.p.astype(float).tolist())[1]; pd.set_option("display.width", 250); print(T.to_string())
    # tramo largo en bonos: entra 15:55 de T-(e) y sale 15:00 de T-(x); exige sesiones contiguas y sin empalme
    print("\nBONOS con noche"); Q = {}
    for e, x in itertools.product((8,7,6,5,4,3), (3,2,1)):
        if e <= x: continue
        for hx in ("13:00","15:00"):
            F = []
            for s in ("ZN","ZB"):
                M = MK[s]; po, pi = M.px("15:55"), M.px(hx); mal = ~M.contigua | M.empalme; L = e - x; i = np.flatnonzero(M.fin == e); i = i[i + L < len(M.ses)]
                i = np.array([j for j in i if M.fin[j + L] == x and not mal[j + 1:j + L + 1].any() and np.isfinite(po[j]) and np.isfinite(pi[j + L]) and M.u[j] > 0]); F.append(pd.DataFrame(dict(f=M.ses[i], s=s, b=(pi[i + L] - po[i]) / M.u[i], c=M.c / M.u[i])))
            F = pd.concat(F); F["n"] = F.b - F.c; Q[f"entra T-{e} 15:55 sale T-{x} {hx}"] = res(F)
    # control: mismo largo (4 noches) desde otras posiciones
    print(pd.DataFrame(Q).T.to_string()); (D / "reb.json").write_text(json.dumps({**P, **Q}, indent=1, default=str), encoding="utf-8"); print("variantes", len(P) + len(Q))
