"""K68: excluye — ver `estado.py`. La única prueba del agregado de IDEAS.md: caída de 9:30 a 10:00 con el estado O en 2006 a mayo de 2010, y qué deja vendiéndola; sólo DESC. Uso: apertura.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI)]
from estado import con_y_sin, mercado  # noqa: E402

EPOCAS = (("2006 a mayo de 2010, sin usar", 20060101, 20100601), ("junio de 2010 a 2017", 20100601, 20180101), ("desde 2018", 20180101, 20990101))


def main():
    I = {s: mercado(s, 20060101) for s in ("ES", "NQ", "YM", "EMD", "RTY")}; M, v, ok, _, _ = I["NQ"]; dia = M.ses[ok]; w = (v[ok] == 1).astype(float); B, C = {}, {}
    for s, (m, _, k, a, c) in I.items(): x = (m.primera(m.O, 600, 5) - m.primera(m.O, 570, 5)) / a; B[s] = pd.Series(x[k], index=m.ses[k]).reindex(dia).to_numpy(); C[s] = pd.Series((-x - c)[k], index=m.ses[k]).reindex(dia).to_numpy()
    F = []
    for et, a, b in EPOCAS:
        q = (dia >= a) & (dia < b); L = int(q.sum()); W = np.stack([np.roll(w[q], j) for j in range(20, L - 20)])
        for n, y in (("promedio", np.nanmean([B[s] for s in ("ES", "NQ", "YM", "EMD")], 0)), *B.items()):
            if np.isfinite(y[q]).sum() < 100: continue
            t, c, s, m = (float(z[0][0]) for z in con_y_sin(y[q][:, None], w[q])); A = con_y_sin(y[q][:, None], W)[0][:, 0]; z = (np.nanmean([C[k] for k in ("ES", "NQ", "YM", "EMD")], 0) if n == "promedio" else C[n])[q & (w == 1)]; z = z[np.isfinite(z)]; F.append(dict(epoca=et, mercado=n, dias_con=m, con=c, sin=s, dif=c - s, t=t, p=np.nanmean(A <= t), venta_neta=z.mean(), t_venta=z.mean() / z.std() * len(z) ** .5))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "APERTURA.csv", index=False); print(F.round(3).to_string())


if __name__ == "__main__": main()
