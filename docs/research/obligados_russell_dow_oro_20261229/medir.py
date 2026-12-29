"""K68: ajusta — matrices de base.py; entra y sale en la misma rueda. Quién tiene que cerrar durante horas en Russell, Dow y oro. Uso: medir.py MATRICES -> TABLA.csv y REPLICAS.csv. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import causa as K, cot
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
IDEAS = {"1 CORTOS Russell": ("RTY", "cortos"), "2 CORTOS Dow": ("YM", "cortos"), "3 LARGOS oro": ("GC", "largos"), "4 DEUDA Russell": ("RTY", "deuda"), "5 EFECTIVO oro": ("GC", "efectivo"), "6 REFUGIO oro": ("GC", "refugio")}
REPLICAS = {**{f"1 en {s}": (s, "cortos") for s in ("ES", "NQ", "EMD")}, **{f"3 en {s}": (s, "largos") for s in ("SI", "HG", "CL", "NG")}}


def movida(M): return (M.p(600) - M.ayer(M.p(960))) / M.u


def en(M, N, x):
    """La serie `x` del mercado N en las fechas de M."""
    return pd.Series(x, N.ses).reindex(M.ses).to_numpy(float)


def carga(M):
    """Lugar (0 a 1) de la posición de los especuladores entre sus 156 informes, con el último ya público antes de la sesión (hasta 7 días)."""
    x = cot.neto(M.sym, "especulador"); r = cot.publica_desde(x.rolling(156, min_periods=104).rank(pct=True)).dropna(); z = pd.DataFrame(dict(f=r.index.as_unit("ns"), r=r.to_numpy()))
    return pd.merge_asof(pd.DataFrame(dict(f=pd.DatetimeIndex(M.fecha).as_unit("ns"))), z, on="f", tolerance=pd.Timedelta(days=7), allow_exact_matches=False).r.to_numpy(float)


def senal(M, que, dir_):
    """(lado, clase): clase 1 con la causa, 0 control; NaN si no hay señal."""
    x = movida(M); c = np.full(len(x), np.nan)
    if que in ("cortos", "largos"):
        g = 1 if que == "cortos" else -1; w = carga(M); q = g * x > .4; lo, hi = w <= 1 / 3, w >= 2 / 3; c[q & (lo if g > 0 else hi)] = 1; c[q & (hi if g > 0 else lo)] = 0; return np.full(len(x), float(g)), c
    es = en(M, N := B.Mkt("ES", dir_), movida(N))
    if que == "deuda": zn = en(M, N := B.Mkt("ZN", dir_), movida(N)); q = x < es; c[q & (zn < -.4)] = 1; c[q & (zn > -.1)] = 0; return np.full(len(x), -1.), c
    g = 1. if que == "refugio" else -1.; q = g * x > .2; c[q & (es < -.75)] = 1; c[q & (es > -.1)] = 0; return np.full(len(x), g), c


def correr(M, que, dir_):
    lado, c = senal(M, que, dir_); i = np.flatnonzero(M.ok & np.isfinite(c)); x = B.operar(M, i, 601, 955, lado[i], .5, c[i].astype(int)); f = pd.Series(np.arange(len(M.ses)), M.ses).reindex(x.fecha).to_numpy(int)
    return x.assign(neto=x.bruto - x.costo, tam=np.abs(movida(M)[f]), y=x.fecha // 10000)


def tabla(I, dir_, az):
    F, L = [], {}
    for k, (s, que) in I.items():
        M = B.Mkt(s, dir_); x = correr(M, que, dir_); L[k] = x[x.clase == 1]; F.append(dict(idea=k, **K.resumen(x, s, "10:01-15:55", M.ses[M.ok], az)))
    return pd.DataFrame(F), L


def main():
    dir_ = Path(sys.argv[1]); az = np.random.default_rng(29); T, L = tabla(IDEAS, dir_, az); T["tope_azar_t"] = K.tope_azar([e.bruto for e in L.values()], az)
    R, LR = tabla(REPLICAS, dir_, az); T.round(4).to_csv(AQ / "TABLA.csv", index=False); R.round(4).to_csv(AQ / "REPLICAS.csv", index=False); print(T.round(3).T.to_string()); print(R.round(3).T.to_string()); pd.to_pickle({**L, **LR}, dir_ / "obligados_rdo.pkl")
    # nada de futuro: cambiar todo precio desde las 10:00 no cambia ninguna señal
    d = 0
    for s, que in IDEAS.values():
        M = B.Mkt(s, dir_); a = senal(M, que, dir_)[1]; F = np.array(M.F); F[:, 600 - B.M0:] *= 1.5; M.F = F; ay = np.asarray(B.Mkt(s, dir_).p(960)); v = M.p; M.p = lambda h: ay if h == 960 else v(h); d += int((~np.isclose(a, senal(M, que, dir_)[1], equal_nan=True)).sum())
    print("señales distintas al alterar los precios de hoy desde las 10:00:", d)


if __name__ == "__main__": main()
