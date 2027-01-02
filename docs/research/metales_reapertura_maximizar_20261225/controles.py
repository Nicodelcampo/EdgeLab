"""Tres controles: filtros al azar contra la víspera; desglose de los metales viejos; error de la diferencia en cuentas. Uso: controles.py <carpeta OANDA> <canon.npz>."""
from probar import *
F3 = ["GC", "SI", "HG"]; P = {s: futuro(s) for s in F3}; rng = np.random.default_rng(5); R = []
d = pd.concat([ops(P[s], k=.3) for s in F3], ignore_index=True); b = pd.concat([ops(P[s]) for s in F3], ignore_index=True); v = np.array([P[s].rango[i - 1] / P[s].u[i] if i > 0 and P[s].sig[i] and not P[s].emp[i] else np.nan for s, i in zip(d.sym, d.i)]); x = (d.g - d.c).to_numpy(); k = v >= 1
obs = x[k].mean(); q, cod = np.unique(d.ses, return_inverse=True); f = k.mean()
az = np.array([[x[(rng.random(len(q)) < f)[cod]].mean() for _ in range(167)] for _ in range(400)]); R.append(dict(control="u0,3: neto por operación con víspera >= 1", valor=obs, azar_uno=az.mean(), p_uno=(az >= obs).mean(), mejor_de_167_mediana=np.median(az.max(1)), mejor_de_167_p95=np.quantile(az.max(1), .95), p_familia=(az.max(1) >= obs).mean()))
print(pd.DataFrame(R).round(3).to_string(index=False)); pd.DataFrame(R).round(3).to_csv(AQUI / "AZAR_FILTRO.csv", index=False)
T = sys.argv[1]
for s in ("XAUUSD", "XAGUSD", "XCUUSD"):
    g = grupos({s: oanda(s, T)}, [s], euro=False)["V1"]; print(s, "base", len(g[0]), round(g[0].g.mean(), 3), "V1", len(g[1]), round(g[1].g.mean(), 3), g[1].ses.min() if len(g[1]) else "", g[1].g.round(2).tolist())
u = pd.concat([grupos({s: oanda(s, T)}, [s], euro=False)["V1"][1] for s in ("XPTUSD", "XPDUSD", "XAUUSD", "XAGUSD", "XCUUSD")]); w = u.groupby("ses").g.mean(); print("V1 en los cinco de OANDA (sumado después):", len(u), round(w.mean(), 3), round(tt(w), 2))
sys.path.insert(0, str(RAIZ / "docs/research/canon_props_intradia_20261225")); sys.argv = ["correr.py", str(TMP / "canon_m1.npz"), "nada"]
import correr as C
N = {"T+R+Z": "TRZ", "g": "TRZg", "v": "TRZv", "p": "TRZp", "s": "TRZs"}; C.CES.clear(); C.CES.update(N); C.NOM[:] = list(N); C.SER.update({k: C.series(a, a) for k, a in C.NIV.items()}); W = []
for sem in (11, 23, 37, 41, 59, 73):
    C.J = C.indices(1200, 504, C.L, sem)
    for pl, bo in (("Lucid Flex 50K", 500), ("Lucid Flex 100K", 850), ("Lucid Flex 150K", 1250)):
        z = {c: C.corre(dict(plan=pl, ces=c, k=1, bols=bo, pordia=10), "mitad")[:, 0] for c in N}; W += [dict(plan=pl, c=c, neto=z[c].mean(), pierde=(z[c] < 0).mean(), dif=(z[c] - z["T+R+Z"]).mean()) for c in N]
W = pd.DataFrame(W).groupby(["plan", "c"]).agg(neto=("neto", "mean"), pierde=("pierde", "mean"), dif=("dif", "mean"), dif_entre_semillas=("dif", "std")).round(2).reset_index(); W.to_csv(AQUI / "CUENTAS_MITAD_6_SEMILLAS.csv", index=False); print(W.to_string(index=False)); Z = C.Z; t = Z["T_p"] + Z["R_p"] + Z["Z_p"]; print("corr V1 con T+R+Z", np.corrcoef(Z["s_p"], t)[0, 1].round(3), "calendario", Z["cal"][[0, -1]], len(Z["cal"]))
