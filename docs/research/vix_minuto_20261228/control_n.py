"""K68: intrasesión — reglas que salen el mismo día. ¿Lo de N y T es el VIX o el precio que ya venía a favor? Uso: control_n.py VIX.parquet CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import vix_minuto as X
from edgelab.sdk import senales as S


def main():
    az = np.random.default_rng(5); G = []
    for n, s, M, x in X.tablas(Path(sys.argv[2])):
        if n not in ("N", "T"): continue
        Q = X.cargar_vix(sys.argv[1], M.ses); C = pd.DataFrame(M.C).ffill(axis=1, limit=5).to_numpy(); i, m = x.i.to_numpy(int), x.m0.to_numpy(int); L = x.lado.to_numpy(); r = (x.b - x.costo).to_numpy(); y = x.fecha.to_numpy() // 10000; z = -L * (Q[i, m - 1] - Q[i, X.W(569)]); p = L * (C[i, m - 1] - M.O[i, X.W(570)]) / x.a.to_numpy(); q = np.isfinite(z) & (z != 0) & np.isfinite(r) & np.isfinite(p) & (m > X.W(575)); r, z, p, y = r[q], z[q], p[q], y[q]; c = z > 0
        d, t = X.dif(r, p > 0); G.append(dict(regla=n, que="precio a favor desde las 9:30, en vez del VIX", n=len(r), dif=d, t=t, p=X.sorteo(r, p > 0, y, az)))
        g = pd.qcut(p, 3, labels=False); d, t = X.dif(r, c); G.append(dict(regla=n, que="VIX, sorteado dentro del mismo tercio de precio a favor", n=len(r), dif=d, t=t, p=X.sorteo(r, c, g, az)))
        for nom, w in (("mitad 1", np.arange(len(r)) < len(r) // 2), ("mitad 2", np.arange(len(r)) >= len(r) // 2)): d, t = X.dif(r[w], c[w]); G.append(dict(regla=n, que="VIX, " + nom, n=int(w.sum()), dif=d, t=t, p=X.sorteo(r[w], c[w], y[w], az)))
        for u in (.1, .2, .3): w = np.abs(z) >= u; d, t = X.dif(r[w], c[w]); G.append(dict(regla=n, que=f"VIX se movió {u} o más", n=int(w.sum()), dif=d, t=t, p=X.sorteo(r[w], c[w], y[w], az)))
        k = lambda v: (v.mean() / v.std() * len(v) ** .5); G.append(dict(regla=n, que="todas / sólo con el VIX a favor: t", n=len(r), dif=k(r), t=k(r[c]), p=np.nan))
    G = pd.DataFrame(G); G.round(4).to_csv(X.AQUI / "CONTROL_N.csv", index=False); pd.set_option("display.width", 200, "display.max_colwidth", 80); print(G.round(3).to_string())


if __name__ == "__main__": main()
