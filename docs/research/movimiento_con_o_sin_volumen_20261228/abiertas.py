"""Lo que falta ganar en operaciones ya abiertas según la aceptación del precio. Uso: abiertas.py <matrices> <carpeta local de operaciones>. Las operaciones no salen de la máquina."""
# RECORRIDO: sólo mide cuánto tiempo pasó cerca del precio; no cambia ninguna operación.
# K68: ajusta — diferencias de precio dentro de la misma sesión.
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import medir as X
B = X.B

if __name__ == "__main__":
    M = B.Mkt("NQ", Path(sys.argv[1])); todo = np.ones(len(M.ses), bool); F = []; V = np.asarray(M.V, float); S = []
    for r in ("T", "R", "Z", "N", "V", "FRANKLIN"):
        T = pd.read_pickle(Path(sys.argv[2]) / f"{r}_NQ.pkl"); T = T[(T.fecha == T.sale)]; i = np.searchsorted(M.ses, T.fecha); q = (i < len(M.ses)); T, i = T[q], i[q]; q = (M.ses[i] == T.fecha.to_numpy()) & M.ok[i]; T, i = T[q], i[q]; a, z = ((T[c].dt.hour * 60 + T[c].dt.minute).to_numpy() for c in ("t_in", "t_out"))
        for h in (690, 720, 750, 780):
            w = slice(0, h - B.M0); C = (np.asarray(M.H[:, w], float) + M.L[:, w] + M.C[:, w]) / 3; k = np.abs(C - M.p(h)[:, None]) <= .10 * M.u[:, None]; A = (V[:, w] * k).sum(1) / np.maximum(V[:, w].sum(1), 1); A0 = k.sum(1) / np.maximum(np.isfinite(C).sum(1), 1)
            v = (a >= 570) & (a < h) & (z > h); j = i[v]; g, u = T.lado.to_numpy()[v], M.u[j]; pe = np.asarray(M.F[j, a[v] - B.M0 - 1], float); falta = T.bruto.to_numpy()[v] / u - g * (M.p(h)[j] - pe) / u; f = dict(regla=r, hora=h, n=int(v.sum()), todas=np.nanmean(falta))
            for nm, x in (("A", A), ("A0", A0)):
                s = X.tercio(x, todo)[j]; S.append(pd.DataFrame(dict(regla=r, hora=h, med=nm, s=s, falta=falta, fecha=M.ses[j])))
                for e, l in ((-1, "baja"), (1, "alta")): y = falta[s == e]; f[f"{nm} {l}"] = np.nanmean(y) if len(y) > 15 else np.nan; f[f"t {nm} {l}"] = B.t_dia(pd.Series(y), pd.Series(M.ses[j][s == e])) if len(y) > 20 else np.nan
            F.append(f)
    F = pd.DataFrame(F); pd.set_option("display.width", 220); print(F.round(3).to_string(index=False)); print("lo que falta es negativo con A baja:", int((F["A baja"] < 0).sum()), "| con A alta:", int((F["A alta"] < 0).sum()), "| de", len(F))
