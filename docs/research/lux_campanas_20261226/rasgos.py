"""Cortes por los rasgos de las notas, juntando los 16 mercados, en variantes fijadas antes (alto D, N 240, r 0,10; C: T 60, x 0,25; stop 1 D; objetivo zona y ninguno). Uso: rasgos.py juntar carpeta | rasgos.py SYM carpeta.

K68: excluye — ver motor.velas."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor as M  # noqa: E402

CORTES = dict(edad=[0, 60, 240, 600, 1501], v_lejos=[0, 15, 60, 240, 1501], v_pierna=[0, 10, 30, 100, 1501], v_aleja=[-1, 2, 5, 15, 1501], acerca=[0, .7, .8, .9, 9], aleja=[0, .15, .3, .5, 9], juntas10=[0, 1, 2, 4, 999], juntas25=[0, 1, 3, 6, 999],
              hora=[-1, 480, 810, 930, 1140, 1440], D_atr=[0, .1, .2, .4, 99], costo_R=[0, .03, .06, .1, 1], lado=[-2, 0, 2])


def una(sym, dest):
    B = M.velas(sym); fr = M.costos.friccion_rt_puntos(sym); out = []
    for caso, sem in (("real", None), ("falsa", 11)):
        F, G, K = M.correr(sym, B, zona_falsa=sem, defs=[(0., 240, .1)])[(0., 240, .1)]; Fc, Gc, Kc = M.correr_c(sym, B, zona_falsa=sem)[(60, .25, .1)]
        for e, f, g, k, kk in [(e, F, G[:, i], K[:, i], F[f"k{e}"]) for i, e in enumerate(M.ENTRADAS)] + [("C", Fc, Gc, Kc, Fc.kC)]:
            q = (kk >= 0).to_numpy(); r = k[q, 4].astype(float)
            for tp in (0, 9): out.append(f[q][["toca", "fecha", "hora", "edad", "v_lejos", "v_pierna", "v_aleja", "acerca", "aleja", "juntas10", "juntas25", "lado"]].assign(D_atr=(f.D / f.atr)[q], costo_R=fr / r, bruto=g[q, 4, tp] / r, sym=sym, caso=caso, entrada=e, tp=M.TPS[tp]))
    pd.concat(out).to_parquet(dest / f"r_{sym}.parquet")


def est(x):
    v = x.bruto - x.costo_R; m = v.mean(); s = (v - m).groupby(x.fecha).sum(); return dict(n=len(x), bruto=x.bruto.mean(), costo=x.costo_R.mean(), neto=m, t=m / (np.sqrt((s ** 2).sum()) / len(x)), neto20=v[x.fecha >= 20200101].mean(), pos=int((v.groupby(x.sym).mean() > 0).sum()))


if __name__ == "__main__":
    dest = Path(sys.argv[2])
    if sys.argv[1] != "juntar": una(sys.argv[1], dest); raise SystemExit
    T = pd.concat([pd.read_parquet(p) for p in sorted(dest.glob("r_*.parquet"))], ignore_index=True); T = T[np.isfinite(T.bruto)]; T["grupo"] = np.where(T.sym.isin(["ES", "NQ", "YM", "RTY", "EMD", "NKD"]), "indices", "resto"); L = []
    for (caso, e, tp), x in T.groupby(["caso", "entrada", "tp"]):
        for nom, q in [("todo", slice(None)), ("toca", x.toca), ("no_toca", ~x.toca), ("indices", x.grupo == "indices")]: y = x if nom == "todo" else x[q]; L.append(dict(caso=caso, entrada=e, tp=tp, rasgo=nom, corte="", **est(y)))
        for k, b in CORTES.items():
            for c, y in x.groupby(pd.cut(x[k], b), observed=True):
                if len(y) >= 200: L.append(dict(caso=caso, entrada=e, tp=tp, rasgo=k, corte=str(c), **est(y)))
    L = pd.DataFrame(L).round(4); L.to_csv(Path(__file__).resolve().parent / "RASGOS.csv", index=False, lineterminator="\n"); W = L.pivot_table(index=["entrada", "tp", "rasgo", "corte"], columns="caso", values=["n", "bruto", "neto", "t"]); print(L[L.rasgo.isin(["todo", "toca", "no_toca", "indices"])].to_string())
    for c in ("real", "falsa"): print(c, len(L[L.caso == c]), "cortes; neto > 0:", int((L[L.caso == c].neto > 0).sum()), "t > 2:", int((L[L.caso == c].t > 2).sum())); print(L[(L.caso == c)].sort_values("t", ascending=False).head(14).to_string())
