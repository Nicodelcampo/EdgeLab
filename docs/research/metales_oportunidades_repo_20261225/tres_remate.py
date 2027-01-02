"""Remate de «vender tras tres caídas, 3 sesiones»: todo lo que no la eligió junto, una por vez, dólares por micro, correlaciones."""
from tres import *


def sola(d, p):
    """Una posición por vez en cada metal."""
    q, u = [], -1; pos = {x: i for i, x in enumerate(p.ses)}
    for k, s in enumerate(d.ses):
        if pos[s] > u: q.append(k); u = pos[s] + 2
    return d.iloc[q]


if __name__ == "__main__":
    M = [fut(s) for s in MET]; Pt = [oanda(s) for s in ("XPTUSD", "XPDUSD")]; Vj = [oanda(s) for s in FIN]; F = []; X = {p.s: baja(p, 3, 3).dropna() for p in M + Pt + Vj}
    for s in FIN: X[s] = X[s][X[s].ses <= FIN[s]]
    fuera = pd.concat([impar(X[s]) for s in MET] + [X[p.s] for p in Pt + Vj]); sup = fuera.assign(costo=np.where(fuera.sym.isin(MET), fuera.costo, .045)); c = ["regla", "ops", "dias", "bruto", "t_b", "neto", "t", "sin25_26", "sin10", "anios", "t_mes"]
    pone = lambda n, d: F.append(dict(fila(n, d), t_mes=mes(d)))
    pone("fuera de la elección, todo junto (0,045 supuesto sin futuro)", sup); pone("  lo mismo hasta 2018", sup[sup.ses < 20190101]); pone("  lo mismo 2019 en adelante", sup[sup.ses >= 20190101])
    U = pd.concat([sola(X[p.s], p) for p in M]); pone("futuros, una por vez, todos los años", U); pone("  impares", impar(U)); pone("  2019 en adelante", U[U.ses >= 20190101]); pone("  2019-2024", U[(U.ses >= 20190101) & (U.ses < 20250101)])
    Fd = pd.DataFrame(F)[c]; Fd.to_csv(AQUI / "TRES_REMATE.csv", index=False); print(Fd.to_string(index=False)); U["neto"] = U.bruto - U.costo; K = dict(GC=10, SI=1000, HG=2500); ms = len({q // 100 for q in fut("GC").ses})
    for p in M:
        d = U[(U.sym == p.s)].copy(); i = np.searchsorted(p.ses, d.ses); d["usd"] = d.neto * p.u[i] * K[p.s]; e = d[d.ses >= 20190101]; q = e.usd.cumsum(); print(MICRO[p.s], "ops/mes", round(len(d) / ms, 2), "desde 2019: ops", len(e), "USD", round(e.usd.sum()), "sin 25-26", round(e.usd[e.ses < 20250101].sum()), "por op", round(e.usd.mean()), "peor", round(e.usd.min()), "caída", round((q - q.cummax().clip(lower=0)).min()))
    print(U.groupby(U.ses // 10000).neto.agg(["size", "sum"]).round(2).T.to_string()); D = {}
    for p in M:                                                              # marca diaria a las 15:55, un ATR por metal
        G = [ventana(p, H("18:31"), H("15:55"), h)[0] for h in (1, 2, 3)]
        for _, o in U[U.sym == p.s].iterrows():
            i = int(np.searchsorted(p.ses, o.ses)); v = -np.array([g[i] for g in G])
            for j, y in enumerate(np.diff(np.r_[0, v]) - np.r_[o.costo, 0, 0]): D[int(p.ses[i + j])] = D.get(int(p.ses[i + j]), 0) + y
    D = pd.Series(D).sort_index().rename("neto_atr").rename_axis("sesion"); D.round(4).to_csv(AQUI / "SERIE_TRES_CAIDAS.csv"); q = D.cumsum(); print("marca diaria: suma", round(q.iloc[-1], 1), "caída", round((q - q.cummax()).min(), 1), "peor día", round(D.min(), 2))
    o = pd.read_csv(RAIZ / "docs/research/orb_contexto_nq_rep_20261223/OPS.csv.gz"); o = o[(o.bloque == "DESC") & (o.clase == "EVENTO")].groupby("fecha").R.sum(); r = pd.read_csv(RAIZ / "docs/research/futuros_flujos_hora_fija_20261225/R2_SERIE_METALES_NOCHE.csv").groupby("fecha").neto.sum()
    for n, y in (("ORB", o), ("reapertura", r)): S = [x for x in fut("GC").ses if y.index.min() <= x <= y.index.max()]; print(n, "corr", round(D.reindex(S).fillna(0).corr(y.reindex(S).fillna(0)), 3))
