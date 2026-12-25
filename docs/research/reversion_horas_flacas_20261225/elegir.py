"""Elección en años impares. Escribe T1_ELECCION.csv, T2_MECANISMO.csv."""
from base import *
IMP = lambda d: d[(d.ses // 10000) % 2 == 1]
FR = dict(REAP=(-355, 115, [120, "vuelve"]), ASIA_LON=(-60, 150, [210, "vuelve"]), MEDIO=(720, 90, [840, 955]))
POST = dict(metales=(815, 75), energia=(875, 75), bonos=(905, 75), indices=(962, 15), divisas=(905, 75)); KS = [(.1, 0), (.2, 0), (.3, 0), (.5, 0), (1, 1), (2, 1)]
def franjas(c):
    f = dict(FR); r, t = POST[c]; f["POST"] = (r, t, [995, (r + t + 995) // 2])
    if c == "divisas": f.pop("REAP")
    return f
if __name__ == "__main__":
    F, G = [], {}
    for c, l in CLASE.items():
        for n, (R, T, S) in franjas(c).items():
            for K, sg in KS:
                for isal, sal in enumerate(S):
                    d = IMP(pd.concat([golpe(panel(s), R, T, K, sal, sigma=bool(sg)) for s in l])); G[c, n, K, sg, isal] = d
                    dur = (sal - R) if not isinstance(sal, str) else {"REAP": 475, "ASIA_LON": 270}[n]; pl = IMP(pd.concat([golpe(panel(s), 575, T, K, min(575 + dur, 955), sigma=bool(sg)) for s in l])); q = fila(pl)
                    m = [round(tt(dia((x.g - x.c), x.ses))[0], 3) for _, x in d.groupby("sym")]; F.append(fila(d, clase=c, franja=n, K=K, sigma=sg, sal=sal, flaca=round(d.flaca.mean(), 2)) | dict(por_mercado=m, pl_bruto=q["bruto"], pl_tb=q["tb"], pl_neto=q["neto"]))
                if n == "REAP": x = golpe; d = G[c, n, K, sg, 0]; F.append(fila(d[d.dow == 0], clase=c, franja="DOMINGO", K=K, sigma=sg, sal=120)); G[c, "DOMINGO", K, sg, 0] = d[d.dow == 0]
    from pandas.tseries.holiday import USFederalHolidayCalendar as U
    h = U().holidays("2006-01-01", "2026-09-30", return_name=True); h = h[~h.str.contains("Columbus|Veterans|New Year|Christmas")]; gr = h[h.str.contains("Thanksgiving")].index + pd.Timedelta(days=1); FE = set(int(x.strftime("%Y%m%d")) for x in h.index.append(gr))
    for c, l in CLASE.items():
        for K, sg in KS:
            d = IMP(pd.concat([golpe(panel(s), 480, 180, K, 775, sigma=bool(sg)) for s in l])); d = d[d.ses.isin(FE)]
            if len(d) > 10: F.append(fila(d, clase=c, franja="FERIADO", K=K, sigma=sg, sal=775)); G[c, "FERIADO", K, sg, 0] = d
    T = pd.DataFrame(F); T.to_csv(AQUI / "T1_ELECCION.csv", index=False); pd.set_option("display.width", 260); pd.set_option("display.max_columns", 30)
    print(len(T), "filas"); print(T.sort_values("tn", ascending=False).head(32).to_string(index=False)); print(T.sort_values("tb", ascending=False).head(12)[["clase", "franja", "K", "sigma", "sal", "dias", "bruto", "tb", "neto", "costo"]].to_string(index=False))
    print(T.groupby(["clase", "franja"])[["bruto", "tb", "neto", "tn", "costo", "flaca", "pl_bruto"]].mean().round(3).to_string())
    # mejor de N con el lado sorteado por día (mismo signo para todas las filas de un día)
    rng = np.random.default_rng(1); dias = np.unique(np.concatenate([d.ses.unique() for d in G.values()])); L = []
    A = [(np.searchsorted(dias, x.index), x.to_numpy(), -cc.to_numpy()) for d in G.values() for x, cc in [(dia(d.g, d.ses), dia(d.c, d.ses))] if len(x) > 30]
    for _ in range(300):
        s = rng.choice([-1, 1], len(dias)); L.append([max(tt(s[i] * g)[1] for i, g, c in A), max(tt(s[i] * g + c)[1] for i, g, c in A)])
    L = np.array(L); print("azar: mejor t bruto mediana/95", np.percentile(L[:, 0], [50, 95]).round(2), "| t neto", np.percentile(L[:, 1], [50, 95]).round(2))
