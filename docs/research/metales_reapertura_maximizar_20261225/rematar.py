"""Remate de la base y V1 en futuros: costo doble, atraso, años, ORB, USD por micro y cuentas Lucid. Uso: rematar.py <canon.npz>."""
from probar import *
F3 = ["GC", "SI", "HG"]; P = {s: futuro(s) for s in F3}; VIS = lambda d: np.array([P[s].rango[i - 1] / P[s].u[i] if i > 0 and P[s].sig[i] and not P[s].emp[i] else np.nan for s, i in zip(d.sym, d.i)])
def tabla(k, vis, **q): d = pd.concat([ops(P[s], k=k, **q) for s in F3], ignore_index=True); return d[VIS(d) >= 1].reset_index(drop=True) if vis else d
CAL = np.unique(np.concatenate([P[s].ses // 100 for s in F3])); MES = len(CAL); M19 = (CAL >= 201900).sum()
def res(n, d, cx=1.):
    d = d.assign(n=d.g - cx * d.c); x = d.groupby("ses").n.mean(); r = d[d.ses >= 20190101]; z = r.groupby("ses").n.mean(); y = d.groupby(d.ses // 10000).n.sum(); f = d.groupby("ses").n.sum().cumsum()
    return dict(caso=n, ops=len(d), ops_mes=len(d) / MES, bruto=d.groupby("ses").g.mean().mean(), neto=x.mean(), t=tt(x), sin10=x.sort_values().iloc[:-10].mean(), neto19=z.mean(), t19=tt(z), sin10_19=z.sort_values().iloc[:-10].mean(), anios=f"{(y > 0).sum()}/{len(y)}", caida_atr=(f.cummax().clip(lower=0) - f).max())
D = {"base": tabla(.2, 0), "V1": tabla(.3, 1)}; R = []
for n, k, v in (("base", .2, 0), ("V1", .3, 1)):
    R += [res(n, D[n]), res(n + " costo x1,5", D[n], 1.5), res(n + " costo doble", D[n], 2)] + [res(f"{n} {a - 1} min tarde", tabla(k, v, atraso=a)) for a in (2, 6, 16)] + [res(n + " límite", tabla(k, v, modo="limite"))]
    for s in F3: R.append(res(f"{n} {s}", D[n][D[n].sym == s])); R.append(res(f"{n} {s} costo x1,5", D[n][D[n].sym == s], 1.5))
R = pd.DataFrame(R).round(3); R.to_csv(AQUI / "REMATE.csv", index=False); print(R.to_string(index=False))
Y = pd.DataFrame({n: (d.g - d.c).groupby(d.ses // 10000).sum() for n, d in D.items()}).fillna(0).round(2); Y["ops_V1"] = D["V1"].groupby(D["V1"].ses // 10000).size(); Y.to_csv(AQUI / "ANIOS.csv"); print(Y.T.to_string())
def usd(d, hoy):
    """USD por un micro. hoy=True: mismo movimiento relativo al último precio de julio de 2026."""
    F = []
    for r in d.itertuples():
        p = P[r.sym]; e = (np.nanmedian(p.O[-1]) / r.ent if hoy else 1) * USD[r.sym]; c = r.c * r.u * USD[r.sym]; a, b = p.L[r.i, r.me:r.ms], p.H[r.i, r.me:r.ms]; m = np.nanmin(np.r_[0, a - r.ent if r.lado > 0 else r.ent - b]); F.append((r.ses, r.sym, r.g * r.u * e, r.g * r.u * e - c, m * e - c))
    return pd.DataFrame(F, columns="fecha sym bruto neto minimo".split())
print("ATR hoy en USD por micro:", {s: round(P[s].u[-1] * USD[s]) for s in F3}, "precio", {s: np.nanmedian(P[s].O[-1]) for s in F3}); O = pd.read_csv(RAIZ / "docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv").set_index("fecha").neto; U = {}; T = []
for n, d in D.items():
    for hoy in (0, 1):
        u = usd(d, hoy); U[n, hoy] = u; u = u[u.fecha >= 20190101]
        for s, x in [(s, u[u.sym == s]) for s in F3] + [("MGC+MHG", u[u.sym != "SI"]), ("los tres", u)]:
            z = x.groupby("fecha")[["neto", "minimo"]].sum(); f = z.neto.cumsum(); m = z.neto.groupby(z.index // 100).sum().reindex(CAL[CAL >= 201900]).fillna(0)
            T.append(dict(regla=n, precios="de hoy" if hoy else "de entonces", que=s, ops=len(x), ops_mes=len(x) / M19, usd_op=x.neto.mean(), t=tt(z.neto), desvio=z.neto.std(), peor_noche=z.neto.min(), peor_min=z.minimo.min(), caida=(f.cummax().clip(lower=0) - f).max(), usd_anio=m.mean() * 12, vol_anio=m.std() * 12 ** .5, corr_orb=z.neto.reindex(O.index).fillna(0).corr(O)))
T = pd.DataFrame(T).round(2); T.to_csv(AQUI / "USD_2019.csv", index=False); print(T.to_string(index=False)); u = U["V1", 0].groupby("fecha")[["bruto", "neto", "minimo"]].sum().round(2); u.to_csv(AQUI / "SERIE_V1_USD.csv")
# cuentas, con la capa del canon
Z = dict(np.load(sys.argv[1])); cal = Z["cal"]; COM = {"b": ("base", ("GC", "HG")), "v": ("V1", ("GC", "HG")), "g": ("V1", ("GC",)), "s": ("V1", F3), "p": ("V1", ("SI",))}
for k, (n, ms) in COM.items(): x = U[n, 1]; x = x[x.sym.isin(ms)].groupby("fecha")[["neto", "minimo"]].sum().reindex(cal).fillna(0); Z[k + "_p"], Z[k + "_lo"] = x.neto.to_numpy(), np.minimum(x.minimo.to_numpy(), 0)
np.savez(TMP / "canon_m1.npz", **Z); sys.path.insert(0, str(RAIZ / "docs/research/canon_props_intradia_20261225")); sys.argv = ["correr.py", str(TMP / "canon_m1.npz"), "nada"]
import correr as C
N = {"T+R+Z": "TRZ", "TRZ + base MGC+MHG": "TRZb", "TRZ + V1 MGC": "TRZg", "TRZ + V1 MGC+MHG": "TRZv", "TRZ + V1 SIL": "TRZp", "TRZ + V1 los tres": "TRZs", "V1 MGC+MHG sola": "v", "V1 los tres sola": "s"}; C.CES.clear(); C.CES.update(N); C.NOM[:] = list(N); C.SER.update({k: C.series(v, v) for k, v in C.NIV.items()}); W = []
for pl, bo in (("Lucid Flex 50K", 500), ("Lucid Flex 100K", 850), ("Lucid Flex 150K", 1250)):
    for c in N:
        r = {v: C.resumen(C.corre(dict(plan=pl, ces=c, k=1, bols=bo, pordia=10), v)) for v in ("medida", "mitad", "cero")}; W.append(dict(plan=pl, bolsillo=bo, canasta=c, **{f"{a}_{v}": round(r[v][b], 2 if b[0] == "P" else 0) for v in r for a, b in (("neto12", "neto12"), ("pierde", "P_perder12"))}))
W = pd.DataFrame(W); W.to_csv(AQUI / "CUENTAS.csv", index=False); print(W.to_string(index=False))
