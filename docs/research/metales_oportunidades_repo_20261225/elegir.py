"""Años pares: mide las 116 variantes, su placebo y la mejor de 116 al azar. Escribe ELECCION.csv."""
from base import *

MET = ("GC", "SI", "HG"); par = lambda d: d[(d.ses // 10000) % 2 == 0]


def todas(tarde=0):
    V = lista(); R = {k: pd.concat([f(fut(s), tarde) for s in MET], ignore_index=True) for k, f in V.items()}
    for b in ("SI", "HG"):
        for g in (1, -1):
            for h in (1, 3, 5): R[f"H|GC/{b}|{'converge' if g > 0 else 'sigue'}|{h}"] = razon(fut("GC"), fut(b), h, g, tarde)
    return R


VENT = {"noche": NOC, "dia": DIA_, "sesion": (H("18:31"), H("15:55"))}


def ventana_de(k):
    q = k.split("|")
    if q[0] == "C": a, b = q[1].split("-"); return H(a), H(b), 1
    if q[0] == "E": return H("21:31"), H(q[2]), 1
    if q[0] == "G": return H("18:31"), H("15:55"), int(q[2])
    return (*VENT[next(x for x in q if x in VENT)], 1)


def azar(k, d, rng, B):
    """t neto de B copias con la misma ventana, el mismo lado y la misma cantidad por metal, en días al azar (en A y H se sortea el lado)."""
    if k[0] in "AH":
        g, c, s = d.bruto.to_numpy(), d.costo.to_numpy(), d.ses.to_numpy(); o = d.otro.to_numpy() if "otro" in d else -g; f = lambda: (np.where(rng.random(len(g)) < .5, g, o) - c, s)
    else:
        a, b, h = ventana_de(k); L = []
        for m in MET:
            p = fut(m); g, c = ventana(p, a, b, h); v = np.isfinite(g) & ((p.ses // 10000) % 2 == 0); L.append((g[v], c[v], p.ses[v], d.lado[d.sym == m].to_numpy()))
        def f():
            X = [(l * g[i] - c[i], s[i]) for g, c, s, l in L if len(l) for i in [rng.choice(len(g), len(l), replace=len(l) > len(g))]]; return np.concatenate([x[0] for x in X]), np.concatenate([x[1] for x in X])
    out = []
    for _ in range(B): x, s = f(); _, i = np.unique(s, return_inverse=True); y = np.bincount(i, x) / np.bincount(i); out.append((y.mean(), y.mean() / y.std() * len(y) ** .5))
    return np.array(out)


if __name__ == "__main__":
    R = todas(); print(len(R), "variantes"); rng = np.random.default_rng(3); F, T = [], []
    for k, d in R.items():
        d = par(d).dropna(subset=["bruto", "costo"]); r = fila(k, d)
        if "t" in r: z = azar(k, d, rng, 200); r["placebo"] = round(z[:, 0].mean(), 4); r["p"] = round((z[:, 1] >= r["t"]).mean(), 3); T.append(z[:, 1])
        F.append(r)
    F = pd.DataFrame(F).sort_values("t", ascending=False); F.to_csv(AQUI / "ELECCION.csv", index=False); M = np.max(T, 0); print(F.head(40).to_string(index=False)); print("mejor de N al azar: mediana, 90 %, 95 %", np.round(np.quantile(M, [.5, .9, .95]), 2)); print("p corregido de la mejor", (M >= F.t.max()).mean())
    print(F.assign(f=F.regla.str[0]).groupby("f").agg(n=("t", "size"), mejor=("t", "max"), bruto_medio=("bruto", "mean"), t_b_max=("t_b", "max")))
