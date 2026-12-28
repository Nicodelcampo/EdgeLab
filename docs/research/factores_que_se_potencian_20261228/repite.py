"""Qué rasgos de una regla en unos años anticipan que se repita en otros. Uso: repite.py <matrices> <matriz.npz> [azar]. Escribe REPITE.csv y RASGOS.csv."""
# K68: ajusta — usa la matriz de `matriz.py`, sin salto de contrato ni sesiones de empalme.
import sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import matriz as MA
NH, NC, NQ = len(MA.HECHOS), len(MA.CLASES), len(MA.HORAS); SO, PA, TR = MA.reglas(600); TODAS = SO + PA + TR
RASGOS = ("bruto/costo", "t", "crece con el tamaño", "hora vecina", "mercados a favor", "otras clases", "cada condición ayuda", "dos mitades", "sin 5 mejores días")


def medir(w, m, azar):
    """Bruto a favor del hecho por regla, con error por día, en las filas `m`; el azar da vuelta el resultado de días enteros."""
    r, X, f, s, big = w["r"][m], w["X"][m], w["f"][m], w["s"][m], w["t"][m] > np.median(w["t"][m]); y = f // 10000
    if azar: u, i = np.unique(f, return_inverse=True); r = r * np.random.default_rng(f[0]).choice([-1, 1], len(u))[i].astype(np.float32)
    P = np.ones((len(r), len(TODAS)), np.float32)
    for k in range(3): i = [j for j, t in enumerate(TODAS) if len(t) > k]; P[:, i] *= X[:, [TODAS[j][k] for j in i]]
    G = P * r[:, None]; c0 = np.flatnonzero(np.r_[True, f[1:] != f[:-1]]); G_d = np.add.reduceat(G, c0, 0); n = P.sum(0); dias = (np.add.reduceat(P, c0, 0) > 0).sum(0); S = G.sum(0); med = lambda q: G[q].sum(0) / np.maximum(P[q].sum(0), 1); ya = np.unique(y); mit = np.isin(y, ya[::2])
    with np.errstate(all="ignore"): return dict(b=S / n, t=S / np.sqrt((G_d ** 2).sum(0)), n=n, dias=dias, meses=np.full(len(n), len(np.unique(f)) / 21), costo=(P * w["c"][m][:, None]).sum(0) / n, dosis=med(big) - med(~big), merc=np.array([med(s == k) for k in np.unique(s)]), m1=med(mit), m2=med(~mit), alto=np.partition(G_d, -5, 0)[-5:].sum(0) / n, bajo=np.partition(G_d, 4, 0)[:5].sum(0) / n, base=np.full(len(n), r.mean()))


def tabla(W, f, azar):
    """Una fila por regla con sus rasgos en los años usados y lo que dio en los otros. El sentido (seguir o devolver) se elige con los años usados."""
    K = [(h, c, q) for h in range(NH) for c in range(NC) for q in range(NQ)]
    with ThreadPoolExecutor(4) as ex: R = dict(zip(K, ex.map(lambda k: (medir(W[k], f(W[k]["f"] // 10000), azar), medir(W[k], ~f(W[k]["f"] // 10000), azar)), K)))
    L = []; ns = len(SO)
    for h, c, q in K:
        a, z = R[h, c, q]; g = np.sign(a["b"]); vec = np.mean([R[h, c, p][0]["b"] for p in (q - 1, q + 1) if 0 <= p < NQ], 0); otras = np.nanmean([R[h, o, q][0]["b"] for o in range(NC) if o != c], 0); sola = a["b"][:ns] - a["base"][0]; ayuda = np.array([min(g[j] * sola[SO.index((k,))] for k in t) for j, t in enumerate(TODAS)]); top = np.where(g > 0, a["alto"], -a["bajo"])
        L.append(pd.DataFrame({"hecho": h, "clase": c, "hora": q, "regla": np.arange(len(TODAS)), "largo": [len(t) for t in TODAS], "g": g, "dias": a["dias"], "dias_f": z["dias"], "mes": a["dias"] / a["meses"], "bruto": g * a["b"], "costo": a["costo"], "neto": g * a["b"] - a["costo"], "f_bruto": g * z["b"], "f_neto": g * z["b"] - z["costo"], "f_t": g * z["t"], "bruto/costo": g * a["b"] / a["costo"], "t": g * a["t"], "crece con el tamaño": g * a["dosis"], "hora vecina": g * vec, "mercados a favor": (g * a["merc"] > 0).mean(0), "otras clases": g * otras, "cada condición ayuda": ayuda, "dos mitades": np.minimum(g * a["m1"], g * a["m2"]), "sin 5 mejores días": g * a["b"] - top}))
    T = pd.concat(L, ignore_index=True); return T[(T.dias >= 80) & (T.dias_f >= 40)].replace([np.inf, -np.inf], np.nan).dropna()


def puntaje(E, P):
    """Regresión con contracción de lo que quedó afuera sobre los puestos de los rasgos; aprende en E y puntúa P."""
    r = lambda T: np.stack([T[k].rank(pct=True).to_numpy() * 2 - 1 for k in RASGOS], 1); X, y = r(E), E.f_bruto.to_numpy(); m = X.mean(0); C = (X - m).T @ (X - m); w = np.linalg.solve(C + np.eye(len(RASGOS)) * np.trace(C) / len(RASGOS) * .05, (X - m).T @ (y - y.mean())); return r(P) @ w, w


if __name__ == "__main__":
    t0 = time.time(); pd.set_option("display.width", 220); Z = {k: v for k, v in np.load(sys.argv[2]).items()}; azar = len(sys.argv) > 3; W = {(h, c, q): MA.celda(Z, h, c, q) for h in range(NH) for c in range(NC) for q in range(NQ)}; F, RA = [], []
    for corte, f in MA.CORTES.items():
        T = tabla(W, f, azar); cand = T[(T.neto > 0) & (T.t > 1.5)]; print(f"\n{corte}: {len(T)} reglas, {len(cand)} ganan neto con t > 1,5; afuera: bruto {cand.bruto.mean():.3f} -> {cand.f_bruto.mean():+.3f} (conserva {cand.f_bruto.sum() / cand.bruto.sum():.0%}), neto positivo {(cand.f_neto > 0).mean():.0%}, neto con t bruto > 1 {((cand.f_neto > 0) & (cand.f_t > 1)).mean():.0%}")
        for k in RASGOS:
            q = cand[k].rank(pct=True); a, b = cand[q > .8], cand[q <= .2]; RA.append(dict(corte=corte, rasgo=k, corr=cand[k].corr(cand.f_bruto, method="pearson") if len(cand) > 50 else np.nan, conserva_alto=a.f_bruto.sum() / a.bruto.sum(), conserva_bajo=b.f_bruto.sum() / b.bruto.sum(), neto_alto=a.f_neto.mean(), neto_bajo=b.f_neto.mean()))
        for c in range(NC):
            P, E = cand[cand.clase == c], cand[cand.clase != c]
            if len(P) < 60: continue
            s, w = puntaje(E, P); n = max(15, len(P) // 10); van = {"todas": np.arange(len(P)), "por t": np.argsort(-P.t.to_numpy())[:n], "por bruto/costo": np.argsort(-P["bruto/costo"].to_numpy())[:n], "por rasgos": np.argsort(-s)[:n], "peores por rasgos": np.argsort(s)[:n]}
            F += [dict(corte=corte, clase=MA.CLASES[c], elige=k, n=len(i), antes=P.bruto.iloc[i].mean(), afuera=P.f_bruto.iloc[i].mean(), neto=P.f_neto.iloc[i].mean(), gana=(P.f_neto.iloc[i] > 0).mean()) for k, i in van.items()]
        RA[-1]["pesos"] = "" ; print("pesos:", dict(zip(RASGOS, np.round(puntaje(cand, cand)[1], 3))))
    F, RA = pd.DataFrame(F), pd.DataFrame(RA).drop(columns="pesos"); G = F.groupby(["elige", "corte"]).agg(antes=("antes", "mean"), afuera=("afuera", "mean"), neto=("neto", "mean"), gana=("gana", "mean")).reset_index(); G["conserva"] = G.afuera / G.antes; print("\n", G.round(3).to_string(index=False)); print("\n", F.pivot_table(index="clase", columns="elige", values="neto").round(3).to_string()); Q = RA.groupby("rasgo").mean(numeric_only=True).assign(peor_corte=RA.groupby("rasgo")["corr"].min()).sort_values("corr", ascending=False); print("\n", Q.round(3).to_string())
    if not azar: G.round(4).to_csv(AQ / "REPITE.csv", index=False); RA.round(4).to_csv(AQ / "RASGOS.csv", index=False)
    print(round(time.time() - t0), "s")
