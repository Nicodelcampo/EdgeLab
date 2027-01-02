"""Remate de la razón oro/plata: vecinas, patas, superposición, calendario corrido, dólares, correlaciones. Todos los años DESC (ya vistos)."""
from probar import *

G, S = fut("GC"), fut("SI"); Q = np.intersect1d(G.ses, S.ses); IG, IS = np.searchsorted(G.ses, Q), np.searchsorted(S.ses, Q); AN = Q // 10000
C10 = pd.Series((G.cont[IG] & S.cont[IS]).astype(int))
W = {}


def z(n=10, vent=60, x=None):
    d = pd.Series(G.r[IG] - S.r[IS]) if x is None else x; s = d.rolling(n).sum(); return (s / s.rolling(vent, min_periods=30).std().shift(1)).shift(1).to_numpy()


def pyc(h, t=0, x="15:55"):
    if (h, t, x) not in W: W[h, t, x] = [v[i] for p, i in ((G, IG), (S, IS)) for v in ventana(p, H("18:31"), H(x), h, t)]
    return W[h, t, x]


def corre(zz, th=1.5, h=5, t=0, filtro=True, solo=False):
    """solo=True: una posición por vez."""
    g, cg, s, cs = pyc(h, t); k = (np.abs(zz) > th) & np.isfinite(g - s) & G.cont[IG] & S.cont[IS] & filtro; i = np.flatnonzero(k)
    if solo:
        q, u = [], -1
        for j in i:
            if j > u: q.append(j); u = j + h - 1
        i = np.array(q, int)
    l = np.sign(zz[i]); return pd.DataFrame(dict(sym="r", ses=Q[i], i=i, lado=l, oro=l * g[i], plata=-l * s[i], bruto=l * (g[i] - s[i]), costo=cg[i] + cs[i]))


if __name__ == "__main__":
    F = []
    def pone(n, d): F.append(dict(fila(n, d), t_mes=mes(d), adv=round((d.bruto - 2 * d.costo).mean(), 3), oro=round(d.oro.mean(), 3), plata=round(d.plata.mean(), 3)))
    b = z(); B = corre(b); pone("base", B); pone("una por vez", corre(b, solo=True)); pone("base, 1 min tarde", corre(b, t=1)); pone("base, 30 min tarde", corre(b, t=30))
    vieja = corre(z(x=pd.Series(G.r_mala[IG] - S.r_mala[IS]))); q = B.ses.isin(vieja.ses); pone("señales que ya se veían con el error", B[q]); pone("señales nuevas al corregir", B[~q]); pone("nuevas, pares", B[~q & (B.ses // 10000 % 2 == 0)]); pone("nuevas, impares", B[~q & (B.ses // 10000 % 2 == 1)])
    pone("sólo 10 sesiones seguidas", corre(b, filtro=C10.rolling(10).sum().to_numpy() == 10))
    pone("a favor del oro", B[B.lado > 0]); pone("a favor de la plata", B[B.lado < 0])
    for n, a, c in (("2008-2013", 0, 20140101), ("2014-2018", 20140101, 20190101), ("2019-2026", 20190101, 99999999), ("2019-2024", 20190101, 20250101)): pone(n, B[(B.ses >= a) & (B.ses < c)])
    for n in (5, 10, 15, 20):
        for th in (1., 1.5, 2.):
            for h in (3, 5, 8): pone(f"vecina n{n} th{th} h{h}", corre(z(n), th, h))
    F = pd.DataFrame(F).drop(columns=["regla.1", "r"], errors="ignore"); F.to_csv(AQUI / "REMATE.csv", index=False); print(F.to_string(index=False))
    rng = np.random.default_rng(7); f = lambda v, solo: (lambda d: (d.bruto - d.costo).mean())(corre(v, solo=solo)); K = rng.integers(70, len(b) - 70, 1000)
    for solo in (False, True): a = np.array([f(np.roll(np.nan_to_num(b), k), solo) for k in K]); x = f(b, solo); print("calendario corrido", solo, "real", round(x, 3), "media", round(a.mean(), 3), "p", (a >= x).mean())
    U = corre(b, solo=True); U["neto"] = U.bruto - U.costo; i = U.i.to_numpy(); n = np.maximum(1, np.round(S.u[IS[i]] * 1000 / (G.u[IG[i]] * 10))); U["mgc"] = n
    U["usd"] = U.oro * G.u[IG[i]] * 10 * n + U.plata * S.u[IS[i]] * 1000 - pyc(5)[1][i] * G.u[IG[i]] * 10 * n - pyc(5)[3][i] * S.u[IS[i]] * 1000
    print(U.groupby(U.ses // 10000).agg(n=("neto", "size"), atr=("neto", "sum"), usd=("usd", "sum"), mgc=("mgc", "mean")).round(2).to_string()); m = len({q // 100 for q in Q[60:]}); print("ops/mes", len(B) / m, len(U) / m, "meses", m)
    for a, e in ((0, 99999999), (20190101, 99999999), (20190101, 20250101)): v = U[(U.ses >= a) & (U.ses < e)]; c = v.usd.cumsum(); print(a, e, "USD", round(v.usd.sum()), "por op", round(v.usd.mean()), "peor op", round(v.usd.min()), "caída", round((c - c.cummax().clip(lower=0)).min()), "caída ATR", round((v.neto.cumsum() - v.neto.cumsum().cummax().clip(lower=0)).min(), 2))
    dia_ = {}
    for _, o in U.iterrows():                                                # marca diaria a las 15:55 dentro de la tenencia
        j = np.arange(int(o.i), int(o.i) + 5); v = [o.lado * (ventana(G, H("18:31"), H("15:55"), h)[0][IG[int(o.i)]] - ventana(S, H("18:31"), H("15:55"), h)[0][IS[int(o.i)]]) for h in range(1, 6)]
        for q, y in zip(Q[j], np.diff(np.r_[0, v]) - np.r_[o.costo, 0, 0, 0, 0]): dia_[int(q)] = y
    D = pd.Series(dia_, name="neto_atr").rename_axis("sesion"); D.round(4).to_csv(AQUI / "SERIE_RAZON_ORO_PLATA.csv"); c = D.cumsum(); print("caída con marca diaria, ATR", round((c - c.cummax()).min(), 2), "suma", round(c.iloc[-1], 1), "peor día", round(D.min(), 2))
    o = pd.read_csv(RAIZ / "docs/research/orb_contexto_nq_rep_20261223/OPS.csv.gz"); o = o[(o.bloque == "DESC") & (o.clase == "EVENTO")].groupby("fecha").R.sum(); r = pd.read_csv(RAIZ / "docs/research/futuros_flujos_hora_fija_20261225/R2_SERIE_METALES_NOCHE.csv"); print(r.columns.tolist())
    cf = r.columns[0]; r.index = r[cf].astype(str).str.replace("-", "").str[:8].astype(int); r = r[[x for x in r.columns if "neto" in x.lower()][:1]].iloc[:, 0].groupby(level=0).sum()
    for nn, y in (("ORB", o), ("reapertura", r)): q = [x for x in Q if y.index.min() <= x <= y.index.max()]; a, e = D.reindex(q).fillna(0), y.reindex(q).fillna(0); w = pd.concat([D, y], axis=1, join="inner"); print(nn, "corr todos los días", round(a.corr(e), 3), "días en común", len(w), round(w.corr().iloc[0, 1], 3))
