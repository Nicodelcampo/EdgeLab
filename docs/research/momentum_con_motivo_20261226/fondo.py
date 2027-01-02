"""CIERRE_ATRAPADO y ASIA_ATRAPADA a fondo: grilla de donde nació contra mercados nunca vistos, placebo de fechas, demora, años. Uso: fondo.py MATRICES NUEVAS TERCERA.pkl"""
# K68: ajusta — matrices de base.py; los índices de afuera y las divisas son contado, sin cambio de contrato.
import pickle, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); FA, FB, PK = sys.argv[1:4]; sys.argv = [sys.argv[0], FA]
import base as B, reglas as R, tercera as T3
SPREAD = dict(DAX=.012, CAC=.0119, FTSE=.0122, SMI=.0368, ASX=.0211, NIKKEI=.0157, STOXX=.0119, HANGSENG=.0211, CAC_V=.0119, FTSE_V=.0122, NIKKEI_V=.0157, ASX_V=.0211, DAX_V=.012, AUDUSD=.0143, USDCHF=.0146, GBPUSD=.0081); REAL = B.costo
FX = ("AUDUSD", "USDCHF", "GBPUSD"); AF = dict(CIERRE_ATRAPADO=(*[s for s in SPREAD if s not in FX], "EMD"), ASIA_ATRAPADA=FX)


def una(x):
    n, s, todo = x; B.costo = REAL if s not in SPREAD else (lambda y, a, b: (np.zeros(np.shape(a)), True)); M = R.Mkt(s, Path(FB if s in SPREAD else FA)); L = []
    if todo: L = [T3.V3[n][0](M, **c).assign(celda=k) for k, c in enumerate(T3.celdas(n))]
    T = T3.V3[n][0](M); T = T[T.clase == 1]; i = np.searchsorted(M.ses, T.fecha.to_numpy()); g = np.random.default_rng(9); bueno = np.flatnonzero(M.ok); k = np.searchsorted(bueno, i); sal = B.m("11:00") if n[0] == "A" else R.FIN
    q = [(z.bruto.sum(), len(z)) for _ in range(60) for z in (B.operar(M, bueno[np.clip(k + g.integers(-125, 126, len(i)), 0, len(bueno) - 1)], T.ent.to_numpy(int), sal, T.lado.to_numpy(), .5),)]
    d = [B.operar(M, i, T.ent.to_numpy(int) + a, sal, T.lado.to_numpy(), b).assign(v=f"demora {a} stop {b}") for a, b in ((0, .5), (3, .5), (10, .5), (0, .3), (0, 1.))]
    fix = lambda t: t.assign(costo=SPREAD[s]) if s in SPREAD else t
    return n, s, fix(pd.concat(L)) if L else None, np.array(q), fix(pd.concat(d))


def f(t): b = t.bruto - t.costo; return pd.Series(dict(n=len(t), dias=t.fecha.nunique(), bruto=t.bruto.mean(), t=B.t_dia(t.bruto, t.fecha), neto=b.mean(), t_n=B.t_dia(b, t.fecha), de20=b[t.fecha >= 20200000].mean(), pre20=b[t.fecha < 20200000].mean()))


if __name__ == "__main__":
    A = pickle.load(open(PK, "rb")); pd.set_option("display.width", 230); K = dict(float_format="%.3f")
    with Pool(4) as p: Z = p.map(una, [(n, s, True) for n in AF for s in AF[n]] + [(n, s, False) for n in AF for s in T3.V3[n][1]], chunksize=1)
    for n in AF:
        C = T3.celdas(n); N = pd.concat([z[2] for z in Z if z[0] == n and z[2] is not None], ignore_index=True); T = A[n]; F = []
        for k, c in enumerate(C):
            a, b = (x[(x.celda == k) & (x.clase == 1)] for x in (T, N)); F.append(dict(c=" ".join(map(str, c.values())) or "BASE", n_nace=len(a), nace=a.bruto.mean(), t_nace=B.t_dia(a.bruto, a.fecha), neto_nace=(a.bruto - a.costo).mean(), n_af=len(b), afuera=b.bruto.mean(), t_af=B.t_dia(b.bruto, b.fecha), neto_af=(b.bruto - b.costo).mean()))
        F = pd.DataFrame(F); print(f"\n===== {n}: correlación entre grillas {np.corrcoef(F.nace, F.afuera)[0, 1]:.2f}; bruto>0 en los dos {((F.nace > 0) & (F.afuera > 0)).mean():.0%}"); print(F.to_string(index=False, **K))
        Tn, Nn = (x[(x.celda == 0) & (x.clase == 1)] for x in (T, N)); U = pd.concat([Tn, Nn]); print(U.groupby("sym").apply(f).to_string(**K)); print("todo junto"); print(f(U).to_frame().T.to_string(**K)); print(U.assign(b=U.bruto - U.costo, g=np.where(U.sym.isin(T3.V3[n][1]), "nace", "afuera")).pivot_table(index="g", columns=U.fecha // 10000, values="b").to_string(float_format="%.2f"))
        for g, L in (("nace", T3.V3[n][1]), ("afuera", AF[n])): q = np.array([z[3] for z in Z if z[0] == n and z[1] in L]).sum(0); q = q[:, 0] / q[:, 1]; print("placebo", g, round(q.mean(), 4), "máx", round(q.max(), 4))
        print(pd.concat([z[4] for z in Z if z[0] == n]).groupby("v").apply(f).to_string(**K))
        fu = C.index(dict(tope=0.0, minimo=0.3, **({"desde": "15:00"} if n[0] == "C" else {"sal": "11:00"}))); V = pd.concat([x[(x.celda == fu) & (x.clase == 1)] for x in (T, N)]); d = (V.bruto - V.costo).groupby(V.fecha).sum().sort_values(); print("fuerte (tope 0; 0,3):"); print(f(V).to_frame().T.to_string(**K)); print("sin los 10 mejores días", round(d.iloc[:-10].sum() / len(V), 4), "años netos positivos", f"{((V.bruto - V.costo).groupby(V.fecha // 10000).sum() > 0).sum()}/{(V.fecha // 10000).nunique()}")
