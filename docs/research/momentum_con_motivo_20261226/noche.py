"""NOCHE_ATRAPADA_FRESCA a fondo: vecinas en EE. UU. y afuera por separado, stop, salida, demora, placebo de fechas, años y tamaño por fuerza. Uso: noche.py MATRICES NUEVAS_MATRICES"""
# K68: ajusta — trabaja sobre las matrices de base.py; los índices de afuera son contado, sin cambio de contrato.
import itertools, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B, reglas as R, segunda as S
AFUERA = ("DAX", "CAC", "FTSE", "SMI", "ASX", "NIKKEI", "EMD"); FA, FB = Path(sys.argv[1]), Path(sys.argv[2]); COSTO = B.costo; SPREAD = dict(DAX=.012, CAC=.0119, FTSE=.0122, SMI=.0368, ASX=.0211, NIKKEI=.0157)      # DAX sin dato propio: se usa el del CAC


def regla(M, noche=0.3, hasta="12:00", tope=0.3, stop=0.5, sal="15:55", demora=0, fechas=None, nivel="apertura"):
    cp = M.ayer(M.p(960)); d = (M.p(570) - cp) / M.u; niv = M.p(B.m("18:06")) if nivel == "apertura" else cp; niv = np.where(np.isfinite(niv), niv, np.asarray(M.F[:, 0:240], float)[np.arange(len(niv)), np.isfinite(M.F[:, 0:240]).argmax(1)]) if nivel == "apertura" and M.sym in SPREAD else niv; ay = S.ayer(M); L = []
    for g in (1, -1):
        w = np.asarray((M.H if g > 0 else M.L)[:, 570 - B.M0:B.m(hasta) - B.M0], float); T = g * (w - niv[:, None]) > 0; t = np.where(T.any(1), 570 + T.argmax(1), -9999); q = (t > 570) & (-g * d >= noche) & np.isfinite(ay)
        i = np.flatnonzero(q); f = g * ay[i] <= tope; e = t[i] + 1 + demora; j = i if fechas is None else np.clip(i + fechas.integers(-125, 126, len(i)), 0, len(t) - 1); X = B.operar(M, j, e, B.m(sal), g, stop, f.astype(int)); X["fuerza"] = np.abs(d)[np.searchsorted(M.ses, X.fecha)]; X["min"] = X.ent; L.append(X)
    X = pd.concat(L)
    if M.sym in SPREAD: X["costo"] = SPREAD[M.sym]
    return X


def una(x):
    s, k = x; B.costo = COSTO if s not in SPREAD else (lambda sym, a, b: (np.zeros(np.shape(a)), True)); M = R.Mkt(s, FB if s in SPREAD else FA); g = np.random.default_rng(5); return [(c, regla(M, **c)) for c in k], [regla(M, fechas=g).query("clase==1").bruto.agg(["sum", "size"]).tolist() for _ in range(60)]


if __name__ == "__main__":
    C = [{}] + [dict(noche=a, hasta=b, tope=c) for a, b, c in itertools.product((0.2, 0.3, 0.4, 0.5), ("10:30", "11:00", "12:00", "14:00"), (0.0, 0.3, 0.6, 9.0))] + [dict(stop=x) for x in (0.25, 0.35, 0.75, 1.0, 3.0)] + [dict(sal=x) for x in ("12:30", "13:30", "14:30", "15:30")] + [dict(demora=x) for x in (2, 5, 15)] + [dict(nivel="cierre")]
    MK = [*B.INDICES, *AFUERA]
    with Pool(4) as p: Z = p.map(una, [(s, C) for s in MK], chunksize=1)
    def junta(k, S_): return pd.concat([z[0][k][1] for z, s in zip(Z, MK) if s in S_], ignore_index=True)
    pd.set_option("display.width", 260); G = dict(EEUU=B.INDICES, AFUERA=AFUERA, TODOS=tuple(MK)); F = []
    for k, c in enumerate(C):
        r = dict(c=str(c)[1:-1] or "BASE")
        for n, S_ in G.items(): T = junta(k, S_); E = T[T.clase == 1]; r.update({f"n_{n}": len(E), f"b_{n}": E.bruto.mean(), f"t_{n}": B.t_dia(E.bruto, E.fecha)})
        E = junta(k, MK); E = E[E.clase == 1]; r["neto"] = (E.bruto - E.costo).mean(); r["neto_t"] = B.t_dia(E.bruto - E.costo, E.fecha); F.append(r)
    F = pd.DataFrame(F); V = F.iloc[1:65]; print(F.iloc[[0, *range(65, len(F))]].to_string(index=False, float_format="%.3f")); print("\nVecinas (64): bruto EE. UU. y afuera por noche y tope, promedio sobre hora"); V = V.assign(noche=[C[k]["noche"] for k in V.index], tope=[C[k]["tope"] for k in V.index], hasta=[C[k]["hasta"] for k in V.index])
    print(pd.concat({k: V.pivot_table(index="noche", columns="tope", values=k) for k in ("b_EEUU", "b_AFUERA", "neto")}, axis=1).to_string(float_format="%.3f")); print(V.groupby("hasta")[["b_EEUU", "b_AFUERA", "neto", "n_TODOS"]].mean().to_string(float_format="%.3f")); print("bruto positivo EE. UU. y afuera:", ((V.b_EEUU > 0) & (V.b_AFUERA > 0)).mean(), "neto>0", (V.neto > 0).mean(), "correlación entre las dos grillas", round(np.corrcoef(V.b_EEUU, V.b_AFUERA)[0, 1], 2))
    T = junta(0, MK); E = T[T.clase == 1].copy(); E["neto"] = E.bruto - E.costo; E["y"] = E.fecha // 10000; E["af"] = ~E.sym.isin(B.INDICES)
    pl = {n: np.array([[z[1][r] for z, s in zip(Z, MK) if s in S_] for r in range(60)]).sum(1) for n, S_ in G.items()}; print("\nplacebo de fechas:", {n: (round((q := v[:, 0] / v[:, 1]).mean(), 3), round(q.max(), 3)) for n, v in pl.items()})
    print("\npor año (neto medio, n)"); print(E.pivot_table(index="y", columns="af", values="neto", aggfunc=["mean", "size"]).T.to_string(float_format="%.2f")); f = lambda g: pd.Series(dict(n=len(g), bruto=g.bruto.mean(), t=B.t_dia(g.bruto, g.fecha), neto=g.neto.mean(), gana=(g.neto > 0).mean()))
    print(E.groupby("sym").apply(f).to_string(float_format="%.3f")); print(E.groupby(["af", "lado"]).apply(f).to_string(float_format="%.3f")); print(E.groupby(pd.cut(E.fuerza, [.3, .4, .55, .8, 9])).apply(f).to_string(float_format="%.3f")); print(E.groupby(pd.cut(E["min"], [570, 585, 630, 720])).apply(f).to_string(float_format="%.3f"))
    d = E.groupby("fecha").neto.sum(); print("días", len(d), "sin los 10 mejores", round(d.sort_values().iloc[:-10].sum() / len(E), 4), "sin 2025", round(E.neto[E.y != 2025].mean(), 4), "peor día", round(d.min(), 2)); E.to_pickle(str(FB) + "_noche.pkl")
