"""Las 20 familias (lógica por clase de mercado) y cuánto se parecen a las que nacen de otra razón. Sólo DESC. Uso: familias.py
K68: excluye — una operación no se abre si dentro del tope cae un cambio de contrato."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import generar as G

CLASES = {"índices": G.US4, "metales": ("GC", "SI", "HG"), "energía": ("CL", "NG"), "bonos": ("ZN", "ZB"), "divisas": ("6E", "6B")}
LOGICAS = {"comprar la caída": (False, False), "vender la suba": (True, False), "comprar la suba": (True, True), "vender la caída": (False, True)}      # (señal en el espejo, seguir)
HASTA_REBOTE = {"vender la caída hasta que rebote": (False, True), "comprar la suba hasta que afloje": (True, True)}      # agregadas después de mirar las primeras 20
RAZONES = {"opciones": ("SKEW25", "PCR30", "PRIMA_QQQ"), "Fed": ("PRE_FOMC", "TESTIMONIO", "SIGUE_FED"), "calendario": ("TERCER_VIERNES", "TESOROS_FIN_MES"), "rupturas": ("ORB_NQ", "RUPTURA_PREVIA"), "oro y metales": ("ORO_MADRUGADA", "METALES_02", "METALES_03")}
BASE = ["o", "h", "l", "c", "pc", "aj", "salto", "u", "v", "ent", "sal", "hay", "cabe", "desc", "vix", "k", "x"]


def espejo(t):
    """El mismo mercado dado vuelta: una suba se ve como una caída y comprar es vender. El costo y la unidad no cambian."""
    z = t[BASE].copy()
    for k in ("o", "c", "pc", "aj", "ent", "sal"): z[k] = -t[k]
    z["h"], z["l"], z["x"] = -t.l, -t.h, 1 - t.x; z = G._rasgos(z)
    for n in (5, 7, 10): z[f"min{n}"] = np.where(z.aj <= z.aj.rolling(n).min(), z.c, -np.inf)
    return z


def familia(a):
    clase, logica, T = a; esp, seguir = {**LOGICAS, **HASTA_REBOTE}[logica]; N = {s: t.copy() for s, t in T.items()}; E = {s: espejo(t) for s, t in T.items()}
    vista, opera = (E if esp else N), (E if esp != seguir else N); q = {s: t.assign(x=(1 - t.x) if logica in HASTA_REBOTE else 0.0) if seguir else t for s, t in opera.items()}; q = G.preparar(q); vista = G.preparar(vista)
    act = {s: (vista[s][0], q[s][1]) for s in q}; D, O = {}, []
    for f, (fn, ps) in G.FORMAS.items():
        for c, cx in G.CONTEXTOS.items():
            for p in ps: d, o = G.correr(q, {s: (fn(t, p) & cx(t)).to_numpy(bool) for s, (t, _) in act.items()}); D[f, c, p] = d; O.append(o)
    D = pd.DataFrame(D); return clase, logica, D.mean(axis=1).where(D.notna().any(axis=1)), np.concatenate(O), float((np.array([G.sh(D[k].dropna()) for k in D]) > 0).mean())


def main():
    pd.set_option("display.width", 230, "display.max_rows", 200, "display.max_columns", 30); syms = [s for c in CLASES.values() for s in c]
    with ProcessPoolExecutor(3) as ex: T = dict(ex.map(G.futuro, syms))
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(familia, [(c, l, {s: T[s] for s in m}) for c, m in CLASES.items() for l in (*LOGICAS, *HASTA_REBOTE)] + [(s, "vender la caída hasta que rebote", {s: T[s]}) for s in CLASES["metales"]]))
    D = pd.DataFrame({f"{l} · {c}": d for c, l, d, _, _ in R}); O = {f"{l} · {c}": o for c, l, _, o, _ in R}; pos = {f"{l} · {c}": p for c, l, _, _, p in R}; f = D.index.to_numpy()
    filas = [dict(familia=k, reglas_que_ganan=pos[k], bruto_costo=O[k][:, 1].mean() / O[k][:, 2].mean(), neto=(O[k][:, 1] - O[k][:, 2]).mean(), sharpe=G.sh(D[k].dropna()), **{n.split(" → ")[1]: G.sh(D[k][b(f)].dropna()) for n, (_, b) in G.CORTES.items()}) for k in D]
    Z = pd.DataFrame(filas); print(Z.round(2).to_string(index=False)); Z.round(4).to_csv(Path(__file__).parent / "FAMILIAS.csv", index=False, lineterminator="\n")
    nuevas = [k for k in D if k.split(" · ")[0] in HASTA_REBOTE]; N = D[nuevas].fillna(0); D = D.drop(columns=nuevas); ref = "comprar la caída · índices"; X = D.fillna(0); q = "vender la caída hasta que rebote · metales"; print("metales con índices, por mes:", round(pd.concat([X[ref], N[q]], axis=1).groupby(f // 100).sum().corr().iloc[0, 1], 2)); print(N[q].groupby(f // 10000).sum().round(1).to_dict())
    for n, (a, b) in G.CORTES.items():
        A = X[a(f)]; w = 1 / A.std(); ks = [k for k in D if (lambda o: o[:, 1].mean() > 1.5 * o[:, 2].mean())(O[k][a(O[k][:, 0])]) and G.sh(A[k]) > .3]; B = X[b(f)]; print(f"{n}: entran {ks} | afuera {G.sh(G.canasta(B, ks, w)) if ks else 0:.2f} contra {G.sh(B[ref]):.2f} de la caída en índices; apuestas {G.apuestas(B, ks):.1f}")
    H = {}
    for g, ids in RAZONES.items():
        L = []
        for i in ids: e = pd.read_csv(G.ROOT / "docs" / "estrategias" / f"{i}.csv.gz"); L.append(e.groupby("sesion").R_bruto.sum().rename(i))
        d = pd.concat(L, axis=1).reindex(f).fillna(0); H[g] = (d / d.std()).mean(axis=1)
    H = pd.DataFrame(H); H["caída en índices"] = X[ref]; m = H.groupby(H.index // 100).sum(); print("\ncorrelación por mes"); print(m.corr().round(2).to_string()); print("por día"); print(H.corr().round(2).to_string())
    print("apuestas equivalentes de las 6 familias: por día", round(G.apuestas(H, list(H)), 1), "| por mes", round(G.apuestas(m, list(H)), 1)); m.corr().round(3).to_csv(Path(__file__).parent / "PARECIDO.csv", lineterminator="\n")
    n = 6; r = (m.corr().to_numpy().sum() - n) / (n * (n - 1)); print("Sharpe de una canasta de 6 familias si cada una vale:", {s: round(s * (n / (1 + (n - 1) * r)) ** .5, 2) for s in (.1, .2, .3, .4)})


if __name__ == "__main__": main()
