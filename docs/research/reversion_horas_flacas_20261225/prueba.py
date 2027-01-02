"""Una lectura de N1 y N2 en años PARES. Guarda las operaciones en el temporal y T4_PRUEBA.csv."""
from base import *
def general(p, K=.5, tope=.4, atraso=1, alto=False, sal="vuelve", vmax=None):
    """Primera señal de la sesión con franja esperada flaca (o cargada, si alto)."""
    L = []
    for R in range(-330, 841, 30):
        a = (R - M0) // 30; w = np.nanmean(p.vr[:, a:a + 4], 1)
        if not ((w > 1.5) if alto else (w < tope)).any(): continue
        d = golpe(p, R, 90, K, sal if isinstance(sal, str) else R + sal, atraso); L.append(d[(d.flaca > 1.5) if alto else (d.flaca < tope)].assign(R=R))
    return pd.concat(L).sort_values(["ses", "me"]).drop_duplicates("ses")
def n2(p, K=.2, atraso=1, R=-60, sal="vuelve", T=150): return golpe(p, R, T, K, sal, atraso)
def extra(d):
    n = dia(d.g - d.c, d.ses).sort_values(); return dict(sin10=round(n.iloc[:-10].mean(), 4), neto_x15=round(dia(d.g - d.c - d.sp * .5, d.ses).mean(), 4), neto_x2=round(dia(d.g - 2 * d.c, d.ses).mean(), 4))
if __name__ == "__main__":
    A = {}; f = TMP / "ops.pkl"
    for k, fn in dict(N1=general, N1_tarde=lambda p: general(p, atraso=2), N1_placebo=lambda p: general(p, alto=True), N2=n2, N2_tarde=lambda p: n2(p, atraso=2), N2_placebo=lambda p: n2(p, R=575, sal=905)).items():
        A[k] = pd.concat([fn(panel(s)) for s in (FUT if k[:2] == "N1" else CLASE["indices"])]); A[k]["clase"] = A[k].sym.map(DE); print(k, len(A[k]), flush=True)
    pd.to_pickle(A, f); F = []
    for an, r in (("impares", 1), ("PARES", 0)):
        for k, d in A.items():
            d = d[(d.ses // 10000) % 2 == r]
            for n, x in ([("todos", d), ("SIN METALES", d[d.clase != "metales"])] if k[:2] == "N1" else [("indices", d)]): F.append(fila(x, anios_=an, regla=k, corte=n) | extra(x))
            if k in ("N1", "N2"):
                for n, x in d.groupby("clase" if k == "N1" else "sym"): F.append(fila(x, anios_=an, regla=k, corte=n) | extra(x))
    F = pd.DataFrame(F); F.to_csv(AQUI / "T4_PRUEBA.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); print(F.to_string(index=False))
