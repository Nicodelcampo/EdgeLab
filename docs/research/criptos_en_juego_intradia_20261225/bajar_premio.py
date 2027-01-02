"""Premio del perpetuo contra el índice (premiumIndexKlines 15 min): sirve para estimar la tasa de funding ANTES del cobro.
Uso: bajar_premio.py ELEGIR [PROBAR RECIENTE]. Guarda premio_{mes}.npz (tiempo x moneda, cierre de cada vela)."""
import datetime as dt
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, "/home/user/EdgeLab/docs/research/criptos_en_juego_intradia_20261225")
from bajar import DATOS, TMP, desc_del_mes, filas, traer
from base import diario, grupos, pd

q = diario()
q = q[q.rk <= 150].assign(mes=lambda v: pd.to_datetime(v.d, unit="D").dt.strftime("%Y%m"))
for mes, g in sorted(grupos().items()):
    sal = TMP / f"premio_{mes}.npz"
    if g not in sys.argv[1:] or sal.exists():
        continue
    a, m = int(mes[:4]), int(mes[4:])
    sim = sorted(q[q.mes == mes].s.astype(str).unique())
    t0 = int(dt.datetime(a, m, 1, tzinfo=dt.UTC).timestamp())
    n = ((dt.date(a + m // 12, m % 12 + 1, 1) - dt.date(a, m, 1)).days) * 96
    ok = np.zeros(n, bool)
    for d in desc_del_mes(a, m):
        ok[(d.day - 1) * 96:d.day * 96] = True

    def uno(s):
        p = np.full(n, np.nan, np.float32)
        b = traer(DATOS, f"/data/futures/um/monthly/premiumIndexKlines/{s}/15m/{s}-15m-{a}-{m:02d}.zip")
        if b is None or b == "ERROR":
            return p
        f = np.array([[x[0], x[4]] for x in filas(b)], float)
        i = ((f[:, 0] / 1000 - t0) / 900).round().astype(int)
        k = (i >= 0) & (i < n)
        p[i[k]] = f[k, 1]
        p[~ok] = np.nan
        return p

    with ThreadPoolExecutor(32) as ex:
        x = np.stack(list(ex.map(uno, sim)), 1)[ok]
    np.savez_compressed(sal, x=x, sim=np.array(sim), t=(t0 + 900 * np.arange(n))[ok])
    print(mes, len(sim), round(float(np.isfinite(x).mean()), 2), flush=True)
