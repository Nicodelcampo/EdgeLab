"""Segunda vuelta de DISENO.md: deriva pura y selector juzgado en años que no usó. Uso: fiable.py SYM carpeta | fiable.py juntar carpeta.

K68: excluye — ver motor.velas."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor as M  # noqa: E402

RASGOS = ["edad", "v_lejos", "v_pierna", "v_aleja", "acerca", "aleja", "juntas10", "juntas25", "hora", "D_atr", "costo_R", "falta", "espera", "toca", "lado", "indice"]
HORAS = (5, 15, 30, 60, 120)


def una(sym, dest):
    B1 = M.velas(sym); fr = M.costos.friccion_rt_puntos(sym); out = []
    for tf in (1, 5, 15):
        B = M.agrupar(B1, tf); d = (0., 240 if tf == 1 else 60, .1); fin = M.bordes(B)[2]
        for caso, sem in (("real", None), ("falsa", 11)):
            F, G, K = M.correr(sym, B, zona_falsa=sem, defs=[d])[d]; Fc, Gc, Kc = M.correr_c(sym, B, zona_falsa=sem)[(60 if tf == 1 else 20, .25, .1)]
            for e, f, g, k in [(e, F, G[:, i], K[:, i]) for i, e in enumerate(M.ENTRADAS)] + [("C", Fc, Gc, Kc)]:
                q = (f[f"k{e}"] >= 0).to_numpy(); f = f[q]; r = k[q, 4].astype(float); kk = f[f"k{e}"].to_numpy(); pe = f[f"e{e}"].to_numpy(); x = f[["toca", "fecha", "hora", "edad", "v_lejos", "v_pierna", "v_aleja", "acerca", "aleja", "juntas10", "juntas25", "lado"]].copy()
                for h in HORAS: n = max(1, h // tf); x[f"m{h}"] = (f.lado.to_numpy() * B["o"][np.minimum(kk + n, fin[kk])] - pe) / fr
                out.append(x.assign(D_atr=(f.D / f.atr).to_numpy(), costo_R=fr / r, falta=(f.piso.to_numpy() - pe) / f.D.to_numpy(), espera=kk - f.j.to_numpy(), indice=sym in ("ES", "NQ", "YM", "RTY", "EMD", "NKD"), zona=g[q, 4, 0] / r, nada=g[q, 4, 9] / r, sym=sym, caso=caso, entrada=e, tf=tf))
    pd.concat(out).to_parquet(dest / f"f_{sym}.parquet")


def t_dias(v, dia):
    m = v.mean(); s = pd.Series(np.asarray(v - m)).groupby(np.asarray(dia)).sum(); return m / (np.sqrt((s ** 2).sum()) / len(v))


def selector(x, y, pen=200.):
    """Predicción de cada fila hecha sin su grupo de años. Los cortes de los rasgos también salen sólo del entrenamiento."""
    a = x.fecha.to_numpy() // 10000; g = np.searchsorted(np.quantile(a, [.2, .4, .6, .8]), a); p = np.full(len(x), np.nan)
    for f in np.unique(g):
        e, u = g != f, g == f; E, U = [], []
        for c in RASGOS:
            v = x[c].to_numpy(float); v = np.where(np.isfinite(v), v, 0); b = np.unique(np.quantile(v[e], [.2, .4, .6, .8])); w = np.searchsorted(b, v)
            for n in range(len(b) + 1): m = (w[e] == n).mean(); E.append((w[e] == n) - m); U.append((w[u] == n) - m)
        E, U = np.array(E).T, np.array(U).T; m = y[e].mean(); p[u] = m + U @ np.linalg.solve(E.T @ E + pen * np.eye(E.shape[1]), E.T @ (y[e] - m))
    return p, g


if __name__ == "__main__":
    dest = Path(sys.argv[2]); aca = Path(__file__).resolve().parent
    if sys.argv[1] != "juntar": una(sys.argv[1], dest); raise SystemExit
    T = pd.concat([pd.read_parquet(p) for p in sorted(dest.glob("f_*.parquet"))], ignore_index=True); T = T[np.isfinite(T.zona) & np.isfinite(T.nada)]; T["mes"] = T.fecha // 100; meses = T.mes.nunique(); A, S = [], []
    for (tf, e, caso), x in T.groupby(["tf", "entrada", "caso"]):
        A.append(dict(tf=tf, entrada=e, caso=caso, n=len(x), **{f"m{h}": x[f"m{h}"].mean() for h in HORAS}, **{f"t{h}": t_dias(x[f"m{h}"].to_numpy(), x.fecha) for h in HORAS}, costo_R=x.costo_R.mean(), neto_zona=(x.zona - x.costo_R).mean(), neto_nada=(x.nada - x.costo_R).mean()))
        for tp in ("zona", "nada"):
            y = np.clip((x[tp] - x.costo_R).to_numpy(float), -3, 5); p, g = selector(x, y); v = (x[tp] - x.costo_R).to_numpy(float)
            for parte in (.2, .1):
                q = np.zeros(len(x), bool)
                for f in np.unique(g): u = g == f; q[u] = p[u] >= np.quantile(p[u], 1 - parte)
                s = pd.Series(v[q]); r = x.fecha.to_numpy()[q] >= 20200101; por = s.groupby(x.sym.to_numpy()[q]).mean()
                S.append(dict(tf=tf, entrada=e, caso=caso, tp=tp, parte=parte, n=int(q.sum()), ops_mes=q.sum() / meses, neto_todo=v.mean(), neto=v[q].mean(), bruto=x[tp].to_numpy()[q].mean(), t=t_dias(v[q], x.fecha.to_numpy()[q]), neto20=v[q][r].mean(), grupos_pos=int((s.groupby(g[q]).mean() > 0).sum()), mercados_pos=f"{int((por > 0).sum())}/{len(por)}"))
    A, S = pd.DataFrame(A).round(3), pd.DataFrame(S).round(4); A.to_csv(aca / "DERIVA.csv", index=False, lineterminator="\n"); S.to_csv(aca / "SELECTOR.csv", index=False, lineterminator="\n"); print(A.to_string()); print(S.sort_values(["caso", "t"], ascending=[False, False]).to_string())
