#!/usr/bin/env python3
"""¿La noche de ES y NQ gana sólo después de un cierre con venta apurada? Sólo DESC. 2 mercados x 3 ventanas x 2 interruptores = 12 variantes.

Venta apurada: volumen firmado 15:15-16:15 NY, (volumen de minutos que suben - de los que bajan) / total, en el 20 % más vendedor de las 252 sesiones
previas. Segundo interruptor: además, dispersión del dato en 60 sesiones por encima de su mediana de 756. Largo desde las 18:05; ventanas 18:05-03:00,
02:00-03:00 y 18:05-09:25. Contra qué: las demás noches, y las noches tras una caída de precio igual de rara en la misma hora (¿el volumen agrega algo?)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI.parents[2]))
from edgelab import costos  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8  # noqa: E402

V = {"1805_0300": (1085, 180), "0200_0300": (120, 180), "1805_0925": (1085, 565)}
filas = []; rng = np.random.default_rng(7)
for s in ("ES", "NQ"):
    S, D = sesiones_y_velas_nt8(s, ("DESC",)); c = costos.friccion_rt_puntos(s, "base")
    x = D[(D.m > 915) & (D.m <= 975)]; sg = np.sign(x.c - x.o) * x.v; g = x.assign(sv=sg).groupby("f"); rsv = (g.sv.sum() / g.v.sum())[g.size() >= 55]; caida = (g.c.last() - g.o.first()) / S.atr.reindex(rsv.index)
    q = lambda y, n=252, p=.2: y < y.shift(1).rolling(n, min_periods=120).quantile(p)
    disp = rsv.rolling(60, min_periods=40).std(); A = pd.DataFrame(dict(rsv=q(rsv), caida=q(caida), disp=disp > disp.shift(1).rolling(756, min_periods=250).median())); f = S.index.to_numpy(); sig = pd.Series(f[1:], f[:-1])
    emp, bid = S.empalme, S.bid
    for v, (a, b) in V.items():
        p = lambda m: D[D.m == m].set_index("f").o if m == 1085 else D[D.m == m].set_index("f").c       # 18:05 entra en la apertura del minuto; el resto, al cierre de la vela
        r = ((p(b) - p(a) - c) / S.atr); d = sig.reindex(A.index).dropna().astype(int); d = d[[bid[i] == bid[j] and not emp[j] for i, j in d.items()]]
        T = A.loc[d.index].assign(r=r.reindex(d.values).to_numpy(), k=(c / S.atr).reindex(d.values).to_numpy(), f=d.values).dropna().astype(dict(rsv=bool, caida=bool, disp=bool))
        for nom, m in (("venta", T.rsv), ("venta_y_dispersion", T.rsv & T.disp)):
            y, z, h = T.r[m], T.r[~T.rsv], T.r[T.caida & ~T.rsv]; al = np.array([rng.choice(T.r.to_numpy(), len(y), replace=False).mean() for _ in range(3000)]); w = lambda u: round(float(u.mean()), 4)
            filas.append(dict(s=s, ventana=v, interruptor=nom, n=len(y), bruto=round(float((T.r + T.k)[m].mean()), 4), neto=w(y), t=round(float(y.mean() / y.std() * len(y) ** .5), 2), otras_noches=w(z), solo_caida_precio=w(h), n_caida=len(h),
                              p_contra_al_azar=round(float((al >= y.mean()).mean()), 3), hasta_2017=w(y[T.f[m] < 20180101]), desde_2018=w(y[T.f[m] >= 20180101]), n_desde_2018=int((T.f[m] >= 20180101).sum())))
T = pd.DataFrame(filas); print(T.to_string()); T.to_csv(AQUI / "TABLA.csv", index=False)
