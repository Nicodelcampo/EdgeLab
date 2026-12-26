"""Arma los archivos por minuto en la carpeta temporal y controla el reloj de los índices."""
import warnings; warnings.filterwarnings("ignore")
from R2_base import *

que = sys.argv[1]
if que == "fut":
    for s in F14:
        if not (N3 / f"vc_{s}.npz").exists(): v, r = volcum(s); completo.cache_clear(); print(s, len(v), round(r[660].median(), 2), flush=True)
else:
    for s in RUTA:
        L = local(s); m = np.nanmean(np.abs(np.diff(L.P, axis=1)) / L.P[:, :-1], 0) * 1e4; verano = (L.q // 100 % 100 >= 4) & (L.q // 100 % 100 <= 9)
        h = [np.nanmean(np.abs(np.diff(L.P[v][:, 60 * 6:60 * 23], axis=1)) / L.P[v][:, 60 * 6:60 * 23 - 1] * 1e4, 0) for v in (verano, ~verano)]
        print(s, L.n, L.q[0], L.q[-1], "minutos más movidos verano/invierno:", [[f"{(i + 361) // 60}:{(i + 361) % 60:02d}" for i in np.argsort(-x)[:4]] for x in h], "rango pb", round(np.nanmedian(L.u / L.P[:, L.a + 5]) * 1e4), "spread", np.round(np.nanmedian(L.S[:, L.a:L.z]), 2), flush=True)
