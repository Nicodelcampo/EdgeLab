"""¿La posición del precio frente a lo operado agrega algo a la ganancia abierta, y sirve al entrar? Uso: entrada.py <matrices> <carpeta local de operaciones>."""
# K68: ajusta — diferencias de precio dentro de la misma sesión.
import sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
sys.path.insert(0, str(Path(__file__).resolve().parent)); import medir as X
B = X.B; REG = ("T", "R", "Z", "N", "V", "FRANKLIN")


def cerca(M, P, V, i, h):
    """Parte del volumen y del tiempo operados a ±0,10 ATR del precio, desde las 18:00 hasta el minuto h, en las sesiones i."""
    w = slice(0, h - B.M0); C = P[i, w]; k = np.abs(C - M.p(h)[i][:, None]) <= .10 * M.u[i][:, None]; v = V[i, w]; return (v * k).sum(1) / np.maximum(v.sum(1), 1), k.sum(1) / np.maximum(np.isfinite(C).sum(1), 1)


if __name__ == "__main__":
    M = B.Mkt("NQ", Path(sys.argv[1])); V = np.asarray(M.V, float); P = (np.asarray(M.H, float) + M.L + M.C) / 3; todo = np.arange(len(M.ses)); Z1, Z2 = [], []; k = costos.friccion_rt_usd("MNQ", "base") / 2
    for r in REG:
        T = pd.read_pickle(Path(sys.argv[2]) / f"{r}_NQ.pkl"); T = T[T.fecha == T.sale]; i = np.searchsorted(M.ses, T.fecha); q = i < len(M.ses); T, i = T[q], i[q]; q = (M.ses[i] == T.fecha.to_numpy()) & M.ok[i] & (i > 130); T, i = T[q], i[q]
        a, z = ((T[c].dt.hour * 60 + T[c].dt.minute).to_numpy() for c in ("t_in", "t_out")); g = T.lado.to_numpy(); u = M.u[i]; tot = (T.bruto.to_numpy() - k) / u
        for h in (690, 720, 750, 780):
            v = (a >= 570) & (a < h) & (z > h); j = i[v]; ab = g[v] * (M.p(h)[j] - np.asarray(M.F[j, a[v] - B.M0 - 1], float)) / u[v]; A, A0 = cerca(M, P, V, todo, h); ok = np.ones(len(todo), bool)
            Z1.append(pd.DataFrame(dict(regla=r, fecha=M.ses[j], falta=T.bruto.to_numpy()[v] / u[v] - ab, gan=pd.Series(ab).rank(pct=True).to_numpy(), A=X.tercio(A, ok)[j], A0=X.tercio(A0, ok)[j])))
        s = np.zeros((len(i), 2))
        for h in np.unique(a):
            if h < 570 or h > 940: continue
            v = np.flatnonzero(a == h); A = cerca(M, P, V, todo, int(h))
            for c in (0, 1): s[v, c] = X.tercio(A[c], np.ones(len(todo), bool))[i[v]]
        Z2.append(pd.DataFrame(dict(regla=r, fecha=M.ses[i], neto=tot, A=s[:, 0], A0=s[:, 1], y=M.ses[i] // 10000))[(a >= 570) & (a <= 940)])
    A, E = pd.concat(Z1), pd.concat(Z2); A["g3"] = pd.cut(A.gan, [0, 1 / 3, 2 / 3, 1], labels=["pierde", "media", "gana"]); pd.set_option("display.width", 200); nm = {-1: "vacío", 0: "medio", 1: "pegado"}
    for m in ("A", "A0"): print(f"\n== lo que falta, {m}, por ganancia abierta (T aparte)"); print(pd.concat({n: x.groupby(["g3", m]).falta.agg(lambda y: round(y.mean(), 3)).unstack().rename(columns=nm) for n, x in (("T", A[A.regla == "T"]), ("todas", A))}).to_string())
    F = []
    for r, x in [*E.groupby("regla", sort=False), ("juntas", E)]:
        for m in ("A", "A0"):
            v, p = x[x[m] < 0], x[x[m] > 0]; F.append(dict(regla=r, med=m, n_vacio=len(v), vacio=v.neto.mean(), medio=x[x[m] == 0].neto.mean(), n_pegado=len(p), pegado=p.neto.mean(), t_dif=(v.neto.mean() - p.neto.mean()) / np.hypot(v.neto.mean() / B.t_dia(v.neto, v.fecha), p.neto.mean() / B.t_dia(p.neto, p.fecha)) if min(len(v), len(p)) > 20 else np.nan, dif_pre20=v[v.y < 2020].neto.mean() - p[p.y < 2020].neto.mean(), dif_20=v[v.y >= 2020].neto.mean() - p[p.y >= 2020].neto.mean()))
    print("\n== al entrar, neto por operación en ATR"); print(pd.DataFrame(F).round(3).to_string(index=False))
