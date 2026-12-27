"""Las explicaciones contra los picos en ORO_MADRUGADA. Uso: explicar.py <matrices>."""
# K68: ajusta — matrices con el salto de contrato quitado.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "metales_noche_picos_20261226"), str(AQ.parent / "rangos_volumen_20261227")]
import noche as N, eventos as V
FIN = N.m("16:30") - N.M0; t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 15 else np.nan


def tabla(P):
    f, j, l = N.madrugada(P); T = N.ops(P, f, j, l, FIN, .75); q = N.picos(P.h15, P.l15, P.u, P.cad, f, np.nan_to_num(T.ent.to_numpy()), T.pe.to_numpy(), l, 8, .25); pe = T.pe.to_numpy(); u = P.u[f]; T["fila"] = f; T["l"] = l
    T["picos"] = q[:, 5]; T["velas_delante"] = q[:, 8]; T["velas_detras"] = q[:, 3]; T["picos_detras"] = q[:, 0]; T["nodo"] = [V.perfil(P.C, np.where(np.isfinite(P.C), P.V, 0.), P.u, a, b) for a, b in zip(f, pe)]
    for k in (1, 3, 5, 20):
        hi, lo, c0 = P.prev(P.dH, k, max), P.prev(P.dL, k, min), np.full(len(P.cl), np.nan); c0[k + 1:] = P.cl[:-k - 1]; ok = np.array([i > k and P.cont[i - k:i + 1].all() for i in range(len(P.cl))]); c0[~ok] = np.nan
        T[f"lugar_{k}d"] = np.where(l > 0, hi[f] - pe, pe - lo[f]) / u; T[f"previo_{k}d"] = l * (np.r_[np.nan, P.cl[:-1]][f] - c0[f]) / u; T[f"rango_{k}d"] = (hi[f] - lo[f]) / u
    T["asia"] = l * (P.F[f, np.maximum(j - 4, 0)] - P.F[f, 60]) / u; return T[np.isfinite(T.bruto) & T.picos.notna()].reset_index(drop=True)


if __name__ == "__main__":
    pd.set_option("display.width", 230); P = N.futuro("GC", Path(sys.argv[1])); T = tabla(P); A = T.picos > T.picos.median(); y = T.neto; X = [c for c in T if c.startswith(("lugar", "previo", "rango", "velas", "picos_d", "nodo", "asia"))]; L = []; print(len(T), "operaciones; con", y[A].mean().round(3), "sin", y[~A].mean().round(3))
    R = lambda v: v.rank(pct=True) - .5; pk = R(T.picos)
    for c in X:
        v = T[c]; ok = v.notna(); r = R(v).where(ok); w = r[ok]; te = pd.qcut(v.rank(method="first"), 3, labels=False); b = np.linalg.lstsq(np.c_[np.ones(ok.sum()), pk[ok], w], y[ok], rcond=None)[0]; e = y[ok] - np.c_[np.ones(ok.sum()), pk[ok], w] @ b; H = np.linalg.inv(np.c_[np.ones(ok.sum()), pk[ok], w].T @ np.c_[np.ones(ok.sum()), pk[ok], w]) * e.var(); de = [y[A & (te == k)].mean() - y[~A & (te == k)].mean() for k in range(3)]
        L.append(dict(explicacion=c, corr_picos=T.picos[ok].rank().corr(v[ok].rank()), bajo=y[te == 0].mean(), medio=y[te == 1].mean(), alto=y[te == 2].mean(), sola_t=np.corrcoef(w, y[ok])[0, 1] * ok.sum() ** .5, junta_t=b[2] / H[2, 2] ** .5, picos_junto_t=b[1] / H[1, 1] ** .5, picos_en_bajo=de[0], en_medio=de[1], en_alto=de[2]))
    L = pd.DataFrame(L); L.round(4).to_csv(AQ / "EXPLICACIONES.csv", index=False); print(L.round(2).to_string(index=False)); print("\npicos solos, t de la recta:", round(np.corrcoef(pk, y)[0, 1] * len(y) ** .5, 2))
    d5 = T.lugar_5d; print("\n¿Está en el extremo de 5 días, o adentro pero sin picos?")
    for n, q in (("fuera del rango de 5 días", d5 <= 0), ("adentro, extremo a menos de 0,25", (d5 > 0) & (d5 <= .25)), ("adentro, extremo más lejos", d5 > .25)): print(f"  {n:34s} ops {q.sum():4d} neto {y[q].mean():+.3f} (t {t(y[q]):.1f}) | con picos {(q & A).sum():3d} {y[q & A].mean():+.3f} (t {t(y[q & A]):.1f}) | sin {(q & ~A).sum():3d} {y[q & ~A].mean():+.3f} (t {t(y[q & ~A]):.1f})")
    print("\nLado, stops y costo")
    for n, q in (("compras", T.l > 0), ("ventas", T.l < 0), ("salió por stop", T.bruto <= -.74), ("no salió por stop", T.bruto > -.74)): print(f"  {n:18s} con {(q & A).sum():3d} {y[q & A].mean():+.3f} | sin {(q & ~A).sum():3d} {y[q & ~A].mean():+.3f}")
    print("  costo con", (T.bruto - y)[A].mean().round(3), "sin", (T.bruto - y)[~A].mean().round(3)); f = T.fila.to_numpy(); u = P.u[f]; C = {h: T.l * (P.F[f, N.m(h) - N.M0] - T.pe) / u for h in ("03:00", "05:00", "08:20", "09:30", "11:00", "13:30", "16:30")}; print("\nAvance acumulado sin stop:\n", pd.DataFrame({n: {h: v[q].mean() for h, v in C.items()} for n, q in (("con picos", A), ("sin picos", ~A))}).T.round(3).to_string())
