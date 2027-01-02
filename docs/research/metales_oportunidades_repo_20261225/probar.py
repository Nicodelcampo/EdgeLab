"""Una lectura de lo congelado: años impares de futuros y platino y paladio de OANDA. Escribe PRUEBA.csv."""
from elegir2 import *

impar = lambda d: d[(d.ses // 10000) % 2 == 1].dropna(subset=["bruto", "costo"])


def mes(d, c="neto"):
    y = d.assign(neto=d.bruto - d.costo); m = y.groupby(y.ses // 100)[c].agg(["sum", "size"]); u = y[c].mean(); e = m["sum"] - u * m["size"]; return round(u / ((e ** 2).sum() ** .5 / m["size"].sum()), 2)


def dif(d):
    """Con contexto menos sin contexto, bruto por operación, error agrupado por día."""
    x = (d.ctx >= 2).astype(float).to_numpy(); X = np.c_[np.ones(len(x)), x]; b = np.linalg.lstsq(X, d.bruto, rcond=None)[0]; e = d.bruto.to_numpy() - X @ b; _, g = np.unique(d.ses, return_inverse=True); S = np.zeros((g.max() + 1, 2)); np.add.at(S, g, X * e[:, None]); I = np.linalg.inv(X.T @ X); v = I @ S.T @ S @ I
    return dict(bruto_con=round(d.bruto[x > 0].mean(), 4), bruto_sin=round(d.bruto[x == 0].mean(), 4), dif=round(b[1], 4), t_dif=round(b[1] / v[1, 1] ** .5, 2))


if __name__ == "__main__":
    F = []; k = "H|GC/SI|sigue|5"; G, S = fut("GC"), fut("SI")
    def pone(n, d, **e): F.append(dict(fila(n, d), t_mes=mes(d) if len(d) > 14 else None, meses=d.ses.floordiv(100).nunique(), **e))
    for n, t in (("impares", 0), ("impares, 1 min tarde", 1)):
        d = impar(razon(G, S, 5, -1, t)); pone(f"{k} {n}", d); pone(f"{k} {n}, costo de hoy", con_hoy(k, d))
    X, D = oanda("XPTUSD"), oanda("XPDUSD"); L = [razon(a, b, 5, -1).dropna() for a, b in ((X, G), (D, G), (X, D))]
    for d in L: pone("razón sigue 5, bruto (GC con costo)", d.assign(costo=0.))
    pone("razón sigue 5, las tres juntas", pd.concat(L).assign(costo=0.))
    r = "A|orb30|15:55|ctx>=2"
    for t in (0, 1):
        o = pd.concat([orb(s, 30, "15:55", t) for s in MET]); i = impar(o); c = i[i.ctx >= 2]; z = azar(r, c, np.random.default_rng(1), 500); f = fila("", c); pone(f"{r} impares, tarde {t}", c, p=(z[:, 1] >= f["t"]).mean(), **dif(i)); pone(f"{r} impares, tarde {t}, costo de hoy", con_hoy(r, c))
        if not t:
            print("pares", dif(par(o)))
            for s in MET: print(s, "impares", dif(i[i.sym == s]))
            print(i.groupby("ctx").bruto.agg(["size", "mean"]))
    q = pd.concat([orb(s, 30, "15:55") for s in ("XPTUSD", "XPDUSD")]); pone("orb30 platino+paladio, bruto", q[q.ctx >= 2], **dif(q)); print(q.groupby("ctx").bruto.agg(["size", "mean"]))
    F = pd.DataFrame(F); F.to_csv(AQUI / "PRUEBA.csv", index=False); print(F.to_string(index=False))
