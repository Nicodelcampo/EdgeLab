"""¿Por qué el bruto rehecho no es 0,043? Reloj corrido un minuto, sesión previa no contigua, mitades originales. Y la vara por operación (error agrupado por día)."""
from medir import *


def grupo(x, s):
    m = x.mean(); q = (x - m).groupby(s).sum(); return round(m, 4), round(m / ((q ** 2).sum() ** .5 / len(x)), 2)


if __name__ == "__main__":
    ns = original(); X = {i: cuatro(ns, i) for i in ("GC", "SI", "HG", "CL")}; A = pd.concat(X.values(), ignore_index=True); f = lambda o: grupo(o.g.reset_index(drop=True), o.ses.reset_index(drop=True))
    d = np.unique(np.concatenate([fut("GC").ses // 100, fut("HG").ses // 100])); K = pd.date_range("2006-01-01", "2026-09-30"); K = (K.year * 10000 + K.month * 100 + K.day).to_numpy(); ym = np.unique([k // 100 for k in K if a5_bloque(int(k)) == "DESC"]); EX = {int(q) for y in np.unique(ym // 100) for j, q in enumerate(ym[ym // 100 == y]) if (3 * j + y) % 7 < 3}
    A["ex"] = [int(s) // 100 in EX for s in A.ses]; C = A[A.n == 4]; print("4 condiciones por mitad original", C.groupby("ex").g.agg(["size", "mean"]).round(4).to_dict()); print("0 a 2", A[A.n <= 2].groupby("ex").g.mean().round(4).to_dict()); print("por mercado y mitad", C.groupby(["sym", "ex"]).g.mean().unstack().round(3).to_dict())
    cont = {s: dict(zip(fut(s).ses, fut(s).cont)) for s in X}; c = np.array([cont[s].get(x, False) for s, x in zip(C.sym, C.ses)]); print("sesión previa contigua", f(C[c]), "no contigua", f(C[~c]), (~c).sum())
    print("por año", C.groupby(C.ses // 10000).g.agg(["size", "mean", "sum"]).round(3).T.to_string())
    for tz in (1, -1):
        n2 = original(); a0 = n2["_A"]; n2["_A"] = lambda i, a0=a0, tz=tz: (lambda a: np.concatenate([a[:, tz:], np.full((len(a), tz, 5), np.nan, "f4")], 1) if tz > 0 else np.concatenate([np.full((len(a), -tz, 5), np.nan, "f4"), a[:, :tz]], 1))(a0(i)); y = pd.concat([cuatro(n2, i) for i in ("GC", "SI", "HG", "CL")], ignore_index=True); print("reloj corrido", tz, f(y[y.n == 4]))
    print("\npor operación, sin 2025-26: bruto, neto real, neto a precio de hoy, costo doble (t agrupado por día)"); V = C[C.ses < 20250101]
    for n, o in [("GC+SI+HG", V[V.sym != "CL"])] + [(s, V[V.sym == s]) for s in X] + [("GC+SI+HG 2025-26", C[(C.ses >= 20250101) & (C.sym != "CL")])]:
        o = o.reset_index(drop=True); k = o.cp / o.u; h = k * o.px / o.hoy; y = (o.g - h).groupby(o.ses // 10000).mean(); print(n, len(o), grupo(o.g, o.ses), grupo(o.g - k, o.ses), grupo(o.g - h, o.ses), grupo(o.g - 2 * h, o.ses), f"años {(y > 0).sum()}/{len(y)}")
    for r in SEIS: o = V[(V.sym != "CL") & (V.regla == r)].reset_index(drop=True); print(r, len(o), grupo(o.g, o.ses), grupo(o.g - o.cp / o.u * o.px / o.hoy, o.ses))
    M = V[V.sym != "CL"]; B_ = A[(A.sym != "CL") & (A.n <= 2) & (A.ses < 20250101)]; print("placebo 0 a 2, por operación", grupo(B_.g.reset_index(drop=True), B_.ses.reset_index(drop=True)))
