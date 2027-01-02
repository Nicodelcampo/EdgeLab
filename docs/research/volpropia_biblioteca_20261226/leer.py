"""Paso 2: un resultado por día (promedio de los mercados del grupo), volatilidad propia alta contra el resto, años pares contra impares, y el mismo conteo con las rachas de volatilidad corridas de fecha. Uso: python leer.py <carpeta_temporal> <salida.csv> [corridas]"""
import pickle, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
G = dict(indices=("ES","NQ","YM","RTY","EMD"), metales=("GC","SI","HG"), energia=("CL","NG"), tasas=("ZN","ZB"), divisas=("6E","6B")); MIN = 20
D = {m: pickle.load(open(f"{sys.argv[1]}/{m}.pkl", "rb")) for g in G.values() for m in g}
ses = np.unique(np.concatenate([d["ses"] for d in D.values()])); ix = {m: np.searchsorted(ses, d["ses"]) for m, d in D.items()}; ano = ses // 10000; par = ano % 2 == 0; d20 = ano >= 2020
def llevar(m, x): r = np.full(len(ses), np.nan); r[ix[m]] = x; return r
C = {}
for g, ms in G.items():
    for k in sorted({k for m in ms for k in D[m]["R"]}):
        q = [m for m in ms if k in D[m]["R"]]; C[(g, *k)] = (q, np.array([llevar(m, D[m]["R"][k]) for m in q]), np.array([llevar(m, D[m]["c"]) for m in q]))
def est(x, s=None):
    x = x[s] if s is not None else x; x = x[np.isfinite(x)]; n = len(x)
    return n, (x.mean() if n else np.nan), (x.mean() / x.std(ddof=1) * n**.5 if n > 9 and x.std() > 0 else np.nan)
def dia(R, F, val): return np.nanmean(np.where(F == val, R, np.nan), axis=0)
def fila(R, c, F):
    N = R - c; a, b = dia(N, F, 1), dia(N, F, 0); f = {}
    for n, s in (("par", par), ("impar", ~par)):
        f[f"n_{n}"], f[f"alta_{n}"], f[f"t_{n}"] = est(a, s); f[f"resto_{n}"] = est(b, s)[1]
    return f, a, b
def pasa(f, h): return f[f"n_{h}"] >= MIN and f[f"alta_{h}"] > 0 and f[f"t_{h}"] >= 1 and f[f"resto_{h}"] <= 0
def cuenta(X):
    r = {}
    for g in ("todo", "indices", "fuera"):
        Y = [f for k, f in X.items() if (g == "todo" or (k[0] == "indices") == (g == "indices")) and min(f["n_par"], f["n_impar"]) >= MIN]
        ep, ei = [f for f in Y if pasa(f, "par")], [f for f in Y if pasa(f, "impar")]
        r[g] = dict(celdas=len(Y), pos_alta=np.mean([(f["alta_par"] * f["n_par"] + f["alta_impar"] * f["n_impar"]) > 0 for f in Y]), elige_par=len(ep), media_en_impar=np.mean([f["alta_impar"] for f in ep]) if ep else np.nan, elige_impar=len(ei), media_en_par=np.mean([f["alta_par"] for f in ei]) if ei else np.nan,
          sobreviven=sum(pasa(f, "impar") for f in ep), positivas_ambas=sum(f["alta_par"] > 0 and f["alta_impar"] > 0 and f["resto_par"] <= 0 and f["resto_impar"] <= 0 for f in Y), corr=np.corrcoef([f["alta_par"] for f in Y], [f["alta_impar"] for f in Y])[0, 1])
    return r
FL = {m: llevar(m, d["alta"]) for m, d in D.items()}; X, T = {}, []
for k, (q, R, c) in C.items():
    F = np.array([FL[m] for m in q]); f, a, b = fila(R, c, F); X[k] = f; al = est(a); re = est(b); br = est(dia(R, F, 1)); sin = np.sort(a[np.isfinite(a)])[:-10] if al[0] > 30 else np.array([np.nan])
    T.append(dict(grupo=k[0], senal=k[1], entra=k[2], sale=k[3], mercados=len(q), n_alta=al[0], bruto_alta=br[1], neto_alta=al[1], t_alta=al[2], n_resto=re[0], neto_resto=re[1], t_resto=re[2], antes20=est(a, ~d20)[1], desde20=est(a, d20)[1], t_desde20=est(a, d20)[2], sin10=sin.mean(), doble_costo=est(dia(R - 2 * c, F, 1))[1], **f, pasa_par=pasa(f, "par"), pasa_impar=pasa(f, "impar")))
T = pd.DataFrame(T); T["ambas"] = T.pasa_par & T.pasa_impar; T["valida"] = T[["n_par", "n_impar"]].min(axis=1) >= MIN
rng = np.random.default_rng(7); K = int(sys.argv[3]) if len(sys.argv) > 3 else 100; Z = []; ZT = {k: [] for k in C}
for _ in range(K):
    s = int(rng.integers(250, len(ses) - 250)); FF = {}
    for m, x in FL.items(): i = np.flatnonzero(np.isfinite(x)); y = x.copy(); y[i] = np.roll(x[i], s % len(i)); FF[m] = y
    XX = {}
    for k, (q, R, c) in C.items(): XX[k], a, _b = fila(R, c, np.array([FF[m] for m in q])); ZT[k].append(est(a)[1])
    Z.append(cuenta(XX))
T["p_corrida"] = [np.mean(np.array(ZT[tuple(k)]) >= n) for k, n in zip(T[["grupo", "senal", "entra", "sale"]].itertuples(index=False, name=None), T.neto_alta)]
pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_rows", 200)
print("celdas", len(T), "con", MIN, "días por mitad", T.valida.sum(), "señales", T.senal.nunique()); real = cuenta(X)
for g in real:
    print("==", g); print(pd.DataFrame({"real": real[g], "corrida_media": {c: np.nanmean([z[g][c] for z in Z]) for c in real[g]}, "p95": {c: np.nanpercentile([z[g][c] for z in Z], 95) for c in real[g]}, "p": {c: np.mean([z[g][c] >= real[g][c] for z in Z]) for c in real[g]}}).round(3))
V = T[T.valida]; print(V.groupby("grupo").apply(lambda x: pd.Series(dict(celdas=len(x), senales=x.senal.nunique(), alta_mediana=x.neto_alta.median(), alta_p90=x.neto_alta.quantile(.9), alta_pos=(x.neto_alta > 0).mean(), resto_mediana=x.neto_resto.median(), resto_pos=(x.neto_resto > 0).mean(), de_no_a_si=((x.neto_alta > 0) & (x.neto_resto <= 0)).sum(), de_si_a_no=((x.neto_alta <= 0) & (x.neto_resto > 0)).sum(), t2=(x.t_alta > 2).sum(), ambas=x.ambas.sum()))).round(3))
c = "grupo senal entra sale mercados n_alta bruto_alta neto_alta t_alta n_resto neto_resto alta_par alta_impar antes20 desde20 t_desde20 sin10 doble_costo p_corrida".split()
print("AMBAS\n", T[T.ambas].sort_values("t_alta", ascending=False)[c].round(3).to_string(index=False)); print("MEJORES FUERA\n", V[V.grupo != "indices"].sort_values("t_alta", ascending=False)[c].head(14).round(3).to_string(index=False)); print("MEJORES INDICES\n", V[V.grupo == "indices"].sort_values("t_alta", ascending=False)[c].head(8).round(3).to_string(index=False))
T.round(4).to_csv(sys.argv[2], index=False)
