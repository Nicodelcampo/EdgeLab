"""Rehace desde las velas crudas, sin el SDK, las operaciones DESC de TERCER_VIERNES (MNQ), y la prueba de la cuenta con un simulador aparte. Uso: medir.py y después verificar.py. K68: excluye — dentro de una sesión."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR)); import medir as Q  # noqa: E402

X = pd.read_csv(DIR / "DIAS.csv.gz", index_col=0); T = pd.read_csv(DIR / "PATAS.csv", index_col=0)


def velas(s):
    d = pd.read_parquet(Q.ROOT / f"data/m1nt8/{s}_M1_nonadj_utc.parquet", columns=["open", "low", "close"]); t = pd.DatetimeIndex(d.index).tz_localize("UTC").tz_convert("America/New_York"); d["m"] = t.hour * 60 + t.minute; d["f"] = t.year * 10000 + t.month * 100 + t.day; return d[d.f >= 20200101]


d = velas("NQ"); a, b = (d[d.m == m].set_index("f").open for m in (571, 660)); o = X.TERCER_VIERNES.dropna(); r = -(b - a) / a; ref = a[o.index[-1]]; usd = (r * ref * 2 - Q.costos.friccion_rt_usd("MNQ", "base")).reindex(o.index); print("tercer viernes:", len(o), "ops; media", round(float(usd.mean()), 1), "contra", round(float(o.mean()), 1), "USD; diferencia máxima", round(float((usd - o).abs().max()), 2), "| todas en tercer viernes o víspera:", all(15 <= x % 100 <= 21 for x in o.index))


def cuenta(p, l, J):
    """Lucid Flex 50K escrita de nuevo y simplificada: prueba (3.000, pérdida máxima 2.000 que sube con el cierre hasta el inicial, 50 % de consistencia), sin cobros. Devuelve cuántas pruebas se aprueban por año."""
    n = 0
    for f in J:
        b = piso = 0.0; piso = -2000.0; top = 0.0; dd = 0
        for j in f:
            if l[j] <= -1200: x = -1200.0; m = -1200.0
            else: x, m = p[j], l[j]
            if b + m <= piso: b = 0.0; piso = -2000.0; top = 0.0; dd = 0; continue
            b += x; top = max(top, x); dd += p[j] != 0; piso = max(piso, min(b - 2000.0, 100.0))
            if b >= 3000 and top <= .5 * b and dd >= 2: n += 1; break
    return n / len(J)


Z = X.fillna(0.0); g = np.random.default_rng(1); n = len(Z); J = ((g.integers(0, n, (1500, 26))[:, :, None] + np.arange(10)) % n).reshape(1500, -1)[:, :252]; q = X.ORB_NQ.notna().to_numpy(); orb = Z.ORB_NQ.to_numpy(); orb = orb - np.where(q, orb[q].mean() * (1 - .092 / .16), 0)
for nom, cols in (("ORB", []), ("ORB + tercer viernes", ["TERCER_VIERNES"]), ("ORB + previa a la mitad", ["RUPTURA_PREVIA"])):
    p = orb.copy()
    for c in cols: h = X[c].notna().to_numpy(); v = Z[c].to_numpy(); p = p + v - np.where(h, v[h].mean() - (T.usd_op[c] if c != "RUPTURA_PREVIA" else T.usd_op_desc[c] / 2) * T.ops[c] / h.sum(), 0)
    print(nom, "| aprueba la prueba en 12 meses, simulador aparte:", round(cuenta(p, np.minimum(p, 0) * 1.3, J), 3))
