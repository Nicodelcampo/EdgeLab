"""Yen alrededor del fix de Tokio (familia 2, las dos filas que faltaban) y días de pago japoneses en 2000-2015, años que no usó gotobi_usdjpy_20261217. Uso: yen.py impar|par"""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
pd.set_option("display.width", 220); R = 1 if sys.argv[1] == "impar" else 0; p = panel("usdjpy"); HASTA = 2020; par = (p.ses // 10000 % 2 == R) & (p.ses // 10000 <= HASTA)
tok = lambda h=9, m=55: p.hora("Asia/Tokyo", h, m)
d = p.q.day; hab = np.zeros(p.n, bool)                                 # día 5, 10, 15, 20, 25 y último; si cae fin de semana, el viernes anterior
for i, q in enumerate(p.q):
    fechas = [pd.Timestamp(q.year, q.month, k) for k in (5, 10, 15, 20, 25)] + [q + pd.offsets.MonthEnd(0)]; hab[i] = any((f - pd.Timedelta(days=max(0, f.dayofweek - 4))) == q for f in fechas)
costo = lambda x: x.assign(c=1.9636e-6 * 100 ** 2 * 1.2 / p.u[np.searchsorted(p.ses, x.ses)] * (p.px(480, 60)[np.searchsorted(p.ses, x.ses)] / 110) ** 2)      # costo de 6J pasado a yenes por dólar
out = []
for nom, e, x, l in (("comprar USDJPY 18:05 NY a fix 09:55", np.full(p.n, -355.), tok(), 1), ("comprar USDJPY 08:00 a 09:55 Tokio", tok(8, 0), tok(), 1), ("vender USDJPY 09:55 Tokio a 02:00 NY", tok(), np.full(p.n, 120.), -1), ("vender USDJPY Londres 16:00 a 16:50", p.hora("Europe/London", 16), np.full(p.n, 1010.), -1)):
    for q, k in (("todos", par), ("días de pago", par & hab), ("resto", par & ~hab), ("rango > 0,9 % del precio", par & (p.u / p.px(-355, 30) > .009))): out.append(med(costo(op(p, e, x, np.where(k, l, 0))), f"{nom} | {q}"))
T = pd.DataFrame(out); T.to_csv(AQUI / f"T9_YEN_{sys.argv[1]}.csv", index=False); print(T.to_string(index=False))
