"""Matriz de hechos × condiciones en 16 futuros. Uso: matriz.py <matrices> armar <salida.npz> | pares <salida.npz>. Los z por par que imprime cuentan varias veces el mismo día: para elegir, `cuales.py`."""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan.
import sys, time
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226"), str(AQ.parent / "un_costo_varias_causas_20261228")]
import base as B
import medir as U
HORAS = (570, 600, 720, 840); HECHOS = ("hoy", "ayer", "45 min", "tendencia", "fuera de ayer"); PISO = (.3, .25, .1, .8, 0.)
CLASES = ("INDICES", "METALES", "ENERGIA", "BONOS", "DIVISAS"); DE = {s: i for i, g in enumerate((("ES", "NQ", "YM", "RTY", "EMD", "NKD"), B.METALES, B.ENERGIA, B.BONOS, B.DIVISAS)) for s in g}
COND = (*HECHOS, "grupo", "bonos", "euro", "volumen", "VIX alto", "VIX saltó", "ayer ida y vuelta", "ayer amplio", "hoy amplio", "lejos de lo operado")
CORTES = {"pares": lambda y: y % 2 == 0, "impares": lambda y: y % 2 == 1, "hasta 2018": lambda y: y < 2019}


def tercio(M, x): q = np.isfinite(x); y = pd.Series(np.where(q, x, np.nan)); r = y.rolling(250, min_periods=80).rank(pct=True).to_numpy(); return np.where(r > 2 / 3, 1., np.where(r < 1 / 3, -1., 0.))          # el puesto de hoy se conoce a la hora de decidir


def armar(d, fuera):
    D = U.cargar(d); P = U.previos(D); hoy = {(s, m): (M.p(m) - P[s]["ay"]) / M.u for s, M in D.items() for m in HORAS}; L = []
    for s, M in D.items():
        dia = P[s]["dia"]; h, l = M.rango(570, 960); ph, pl = M.ayer(h), M.ayer(l); ten = M.ayer(M.ventana(dia, 20, "sum", 15, corre=0)); v = U.vix(M); vs = v - M.ayer(v); ida = tercio(M, M.ayer(-np.abs(P[s]["c"] - M.p(570)) / np.maximum(h - l, 1e-9))); ra = tercio(M, M.ayer((h - l) / M.u)); H, Lo, C = (np.asarray(z[:, :900 - B.M0 - 60], float) for z in (M.H, M.L, M.C)); CV = np.asarray(M.V, float).cumsum(1); ex = lambda o, m: U.llevar(M, D[o], hoy[(o, m)])
        for q, m in enumerate(HORAS):
            w = m - B.M0; p = M.p(m); x = hoy[(s, m)]; gr = np.nanmean([ex(o, m) for o in DE if DE[o] == DE[s] and o != s], 0); hh, ll = np.fmax.reduce(H[:, :w], 1), np.fmin.reduce(Lo[:, :w], 1); T = np.isfinite(C[:, :w]); a0 = ((np.abs((H[:, :w] + Lo[:, :w] + C[:, :w]) / 3 - p[:, None]) <= .10 * M.u[:, None]) & T).sum(1) / np.maximum(T.sum(1), 1); V = CV[:, w - 1]; rel = V / M.ventana(np.where(V > 0, V, np.nan), 20, "median", 10); sg = lambda z, k: np.where(np.abs(np.nan_to_num(z)) > k, np.sign(np.nan_to_num(z)), 0.)
            F = np.array([x, M.ayer(dia), (p - M.p(m - 45)) / M.u, ten, np.where(p > ph, (p - ph) / M.u, np.where(p < pl, (p - pl) / M.u, 0.))]); S = np.array([sg(z, k) for z, k in zip(F, PISO)] + [sg(gr, .2), sg(ex("ES" if DE[s] == 3 else "ZN", m), .2), sg(ex("GC" if DE[s] == 4 else "6E", m), .2)])
            N = np.array([tercio(M, rel), np.where(v > 2 / 3, 1., np.where(v < 1 / 3, -1., 0.)), np.where(vs > .1, 1., np.where(vs < -.1, -1., 0.)), ida, ra, tercio(M, (hh - ll) / M.u), -tercio(M, a0)])
            r = (M.p(955) - M.p(m + 1)) / M.u; c = np.asarray(B.costo(s, np.full(len(p), m + 1), np.full(len(p), 955))[0], float) / M.u; ok = M.ok & np.isfinite(r) & np.isfinite(x) & np.isfinite(c); L.append(dict(F=F[:, ok].T, S=S[:, ok].T, N=N[:, ok].T, r=r[ok], c=c[ok], fecha=M.ses[ok], sym=np.full(ok.sum(), list(D).index(s)), clase=np.full(ok.sum(), DE[s]), hora=np.full(ok.sum(), q)))
    np.savez(fuera, **{k: np.concatenate([x[k] for x in L]) for k in L[0]}); print("filas", sum(len(x["r"]) for x in L))


def reglas(triples):
    """Cada regla es una lista de columnas (condición × 2 + sentido); solas, pares y tríos."""
    n = len(COND); solas = [(2 * a + i,) for a in range(n) for i in (0, 1)]; pares = [(2 * a + i, 2 * b + j) for a, b in combinations(range(n), 2) for i in (0, 1) for j in (0, 1)]; t = [(2 * a + i, 2 * b + j, 2 * c + k) for a, b, c in combinations(range(n), 3) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    return solas, pares, [t[i] for i in np.sort(np.random.default_rng(3).choice(len(t), triples, replace=False))] if triples else []


def celda(Z, h, c, q):
    """Un hecho en una clase y una hora: resultado a favor del hecho, tamaño del hecho y las 30 columnas sí/no."""
    k = (Z["clase"] == c) & (Z["hora"] == q) & (Z["S"][:, h] != 0); g = Z["S"][k, h]; A = np.concatenate([Z["S"][k] * g[:, None], Z["N"][k]], 1); A[:, h] = 0; X = np.stack([A > 0, A < 0], 2).reshape(len(A), -1).astype(np.float32); o = np.argsort(Z["fecha"][k], kind="stable")
    return dict(r=(Z["r"][k] * g)[o].astype(np.float32), c=Z["c"][k][o].astype(np.float32), f=Z["fecha"][k][o], s=Z["sym"][k][o], t=np.abs(Z["F"][k, h])[o], X=X[o])


def pares(Z, gemelos=40):
    """¿La potencia de un par en unos años anticipa la de otros? Contra sorteos que dan vuelta días enteros, iguales para todos los mercados: conservan que se muevan juntos."""
    I = np.array([(2 * a, 2 * b) for a, b in combinations(range(len(COND)), 2)]); K = [(h, c, q) for h in range(len(HECHOS)) for c in range(len(CLASES)) for q in range(len(HORAS))]; W = {k: celda(Z, *k) for k in K}
    def efecto(w, X, m):
        r, X = w["r"][m], X[m]; r = r - r.mean(); P = {(i, j): X[:, I[:, 0] + i] * X[:, I[:, 1] + j] for i in (0, 1) for j in (0, 1)}; n = {k: v.sum(0) for k, v in P.items()}; s = {k: r @ v for k, v in P.items()}; sd = r.std()
        with np.errstate(all="ignore"): u = {k: s[k] / n[k] for k in P}; chico = np.minimum.reduce(list(n.values())) < 25; e = sd * np.sqrt(sum(1 / v for v in n.values())); pot = (u[0, 0] - u[1, 0] - u[0, 1] + u[1, 1]) / e; sola = ((r @ X[:, ::2]) / X[:, ::2].sum(0) - (r @ X[:, 1::2]) / X[:, 1::2].sum(0)) / (sd * np.sqrt(1 / X[:, ::2].sum(0) + 1 / X[:, 1::2].sum(0))); juntos = u[0, 0] / (sd / np.sqrt(n[0, 0])); return np.where(chico, np.nan, pot), sola, np.where(chico, np.nan, juntos)
    def examen(g):
        rng = np.random.default_rng(g); R = {}
        u = np.unique(Z["fecha"]); mon = rng.choice(np.float32([-1, 1]), len(u)) if g else np.ones(len(u), np.float32); V = {k: {**w, "r": w["r"] * mon[np.searchsorted(u, w["f"])]} for k, w in W.items()}
        for n, f in CORTES.items():
            a, b = zip(*[(efecto(V[k], W[k]["X"], f(W[k]["f"] // 10000)), efecto(V[k], W[k]["X"], ~f(W[k]["f"] // 10000))) for k in K])
            for i, v in enumerate(("potencia del par", "condición sola", "los dos a favor")): x, y = np.array([z[i] for z in a]), np.array([z[i] for z in b]); o = np.isfinite(x) & np.isfinite(y); R[(v, n)] = np.corrcoef(x[o], y[o])[0, 1]; x, y = (np.nanmean(z.reshape(len(HECHOS), -1, z.shape[1]), 1) for z in (x, y)); o = np.isfinite(x) & np.isfinite(y); R[(v + ", promedio de mercados", n)] = np.corrcoef(x[o], y[o])[0, 1]
        return R
    with ThreadPoolExecutor(4) as ex: E = pd.DataFrame(list(ex.map(examen, range(gemelos + 1))))
    for v in dict.fromkeys(c[0] for c in E): x = E[[c for c in E if c[0] == v]].to_numpy(); r = x.mean(1); print(f"{v:44} real {r[0]:+.3f} cortes {np.round(x[0], 3)} | azar 95 % {np.quantile(r[1:], .95):+.3f} | le gana a {(r[1:] < r[0]).mean():.0%}")
    e = [efecto(W[k], W[k]["X"], slice(None)) for k in K]; L = []
    for h, hn in enumerate(HECHOS):
        j = [i for i, k in enumerate(K) if k[0] == h]; pot, jun = (np.array([e[i][z] for i in j]) for z in (0, 2)); ju = np.array([e[i][1] for i in j])
        for z, (a, b) in enumerate(combinations(range(len(COND)), 2)): v = pot[:, z]; v = v[np.isfinite(v)]; L += [dict(hecho=hn, a=COND[a], b=COND[b], celdas=len(v), potencia=v.sum() / np.sqrt(len(v)), del_mismo_signo=(np.sign(v) == np.sign(v.sum())).mean(), a_sola=np.nansum(ju[:, a]) / np.sqrt(len(ju)), b_sola=np.nansum(ju[:, b]) / np.sqrt(len(ju)), juntos=np.nansum(jun[:, z]) / np.sqrt(len(v)))] if len(v) >= 8 else []
    L = pd.DataFrame(L); L = L.iloc[np.argsort(-L.potencia.abs())]; print(L.head(22).round(2).to_string(index=False))
    S = pd.DataFrame([dict(hecho=HECHOS[h], condicion=COND[a], z=np.nansum([e[i][1][a] for i, k in enumerate(K) if k[0] == h]) / np.sqrt(20), **{CLASES[c]: np.nansum([e[i][1][a] for i, k in enumerate(K) if k[:2] == (h, c)]) / 2 for c in range(5)}) for h in range(len(HECHOS)) for a in range(len(COND)) if a != h]); S = S.iloc[np.argsort(-S.z.abs())]; print(S.head(16).round(1).to_string(index=False))


if __name__ == "__main__":
    t0 = time.time(); pd.set_option("display.width", 220); m = sys.argv[2]
    if m == "armar": armar(Path(sys.argv[1]), sys.argv[3])
    else: pares({k: v for k, v in np.load(sys.argv[3]).items()})
    print(round(time.time() - t0), "s")
