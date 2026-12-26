"""Bloques C, D y F de LECTURA.md y vecinos posteriores (marcados V).  python medir2.py <carpeta_temporal>"""
from comun import *
F = []; pd.set_option("display.width", 330, "display.max_columns", 60, "display.max_rows", 200)
def add(b, v, k, W, V, act, B=300): r, s = mide(W, V, act, B); F.append(dict(bloque=b, variante=v, canasta=k, **r)); return s
ini = lambda P, a: P[k0, np.broadcast_to(a, ND) // 4]
EL = E4.reshape(ND, 6, N)
for an, (a, b) in {"09 NY→17 NY": (9 + OFF, 17 + OFF), "00→24 UTC": (0, 24)}.items():
    for ks in (1., 2.):
        V = rompe(a, b, ks); act3 = ACT["COMBO"]
        for k, P in PD.items(): W = ini(P, a); add("C ruptura a favor", f"{an} k{ks:.0f}", k, W, V, ACT[k]); add("C control: en contra", f"{an} k{ks:.0f}", k, -W, V, ACT[k], 0)
        el = ini(EL, a) & (sum(np.abs(ini(P, a)) for P in PD.values()) == 0); U = el / np.maximum(el.sum(1, keepdims=True), 1); Z = dict(V); r1, s1 = mide(U * .5, V, act3, 0); r2, s2 = mide(-U * .5, V, act3, 0); F += [dict(bloque="C control: sin señal", variante=f"{an} k{ks:.0f}", canasta=c, **r) for c, r in (("comprar", r1), ("vender", r2))]
for kd in (.25, .5):
    X = {}; hE = {}; b0 = O[:, 0]
    for q, l in (("L", 1), ("S", -1)):
        lim = b0 * (1 - l * kd * SD); t = np.stack([(LO[:, h] < lim * (1 - 1e-4)) if l > 0 else (HI[:, h] > lim * (1 + 1e-4)) for h in range(23)], 1); X[q] = np.where(t.any(1), l * (C[:, 23] / lim - 1), np.nan); hE[q] = t.argmax(1)
    V = arma(X["L"], X["S"], hE, {"L": 24, "S": 24})
    for k, P in PD.items(): add("D límite", f"a {kd} desvíos", k, P[:, 0], V, ACT[k])
V = tramo(0, 24)          # vecinos posteriores de «coinciden»
S0 = {k: P[:, 0] for k, P in PD.items()}; g = {k: np.sign(v) for k, v in S0.items()}; todos = ACT["COMBO"] & ACT["FC84"] & ACT["OFI"]
for n, ks in {"COMBO y OFI": ("COMBO", "OFI"), "FC84 y OFI": ("FC84", "OFI"), "COMBO y FC84": ("COMBO", "FC84")}.items(): m = g[ks[0]] == g[ks[1]]; add("V coinciden dos", n, "mezcla", np.where(m, (S0[ks[0]] + S0[ks[1]]) / 2, 0), V, todos)
X = np.where((g["COMBO"] == g["FC84"]) & (g["FC84"] == g["OFI"]), sum(S0.values()) / 3, 0); add("V coinciden", "las tres, repetida", "mezcla", X, V, todos)
add("V coinciden", "las tres, entra 01 UTC", "mezcla", X, tramo(1, 24), todos); add("V coinciden", "las tres, 00-12", "mezcla", X, tramo(0, 12), todos); add("V coinciden", "suma de las tres 00-24", "mezcla", sum(S0.values()) / 3, V, todos)
r = (X * V["L"])[todos]; c = pd.Series(r.sum(0) * 100, COL).sort_values(); print("aporte bruto por moneda de «las tres», %:", c.tail(6).round(1).to_dict(), c.head(4).round(1).to_dict(), "total", round(c.sum(), 1))
_, s = mide(X, V, todos, 0); print("por año %", (s.groupby(s.index.year).sum() * 100).round(1).to_dict()); s.to_csv(CA / "coinciden.csv")
for m in c.tail(2).index: Y = X.copy(); Y[:, COL.index(m)] = 0; add("V coinciden", f"las tres sin {m}", "mezcla", Y, V, todos)
Y = X.copy(); Y[:, [COL.index(m) for m in c.tail(2).index]] = 0; add("V coinciden", "las tres sin las 2 mejores", "mezcla", Y, V, todos)
# OFI con cobertura completa: cierres de 4 h (la vela de 1 h falta en 21 % del peso)
c4 = d4["C"].to_numpy(); ap = np.vstack([np.full((1, N), np.nan), c4[:-1]])[::6]; ci = c4[5::6]; rr = ci / ap - 1; ok = np.isfinite(rr); fr = FUN * 2 / 3; V4 = dict(L=np.where(ok, rr - fr, 0), S=np.where(ok, -rr + fr, 0), OL=ok * 1., OS=ok * 1., FL=np.where(ok, -fr, 0), FS=np.where(ok, fr, 0)); add("V cobertura", "OFI 00-24 con velas de 4 h", "OFI", S0["OFI"], V4, ACT["OFI"])
T = pd.DataFrame(F); print(T.drop(columns=["neto_par", "neto_impar"]).to_string()); T.to_csv(AQUI / "TABLA2.csv", index=False)
