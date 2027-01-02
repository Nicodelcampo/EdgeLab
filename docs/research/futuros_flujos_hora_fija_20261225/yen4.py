"""Remate de la pista: comprar yenes (6J) en el fix de Tokio, 09:55, los días 25 y último hábil del mes; salida 02:00 NY. Uso: yen4.py | yen4.py cruces"""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
from yen2 import pagos, reg
pd.set_option("display.width", 230); pd.set_option("display.max_colwidth", 70); out = []; p = panel("usdjpy"); an = p.ses // 10000; K = pagos(p, (25,), True); otros = ~pagos(p)
if len(sys.argv) == 1:
    d = reg(p, k=K); out += [med(d, "PISTA: 25 y último hábil, 09:55 Tokio a 02:00 NY"), med(reg(p, k=K, at=1), "  1 min tarde"), med(reg(p, k=K, at=2), "  2 min tarde"), med(reg(p, k=K, at=5), "  5 min tarde"), med(reg(p, k=K, at=10), "  10 min tarde"), med(reg(p, k=K, esc="adverso"), "  costo adverso"),
        med(reg(p, k=K, at=1, esc="adverso"), "  1 min tarde y costo adverso"), med(d.assign(c=2 * d.c), "  costo doble"), med(reg(p, k=otros), "  placebo: días sin pago")]
    for c in (-4, -3, -2, -1, 1, 2, 3, 4): out.append(med(reg(p, k=pagos(p, (25,), True, c) & otros), f"  placebo: {c:+d} hábil"))
    for n, q in (("impares hasta 2019 (donde se eligen los dos días)", (an % 2 == 1) & (an <= 2019)), ("pares hasta 2020", (an % 2 == 0) & (an <= 2020)), ("2021-2025", an >= 2021), ("2000-2006", an <= 2006), ("2007-2012", (an > 2006) & (an <= 2012)), ("2013-2020", (an > 2012) & (an <= 2020))): out += [med(reg(p, k=K & q), f"  {n}"), med(reg(p, k=K & q, at=1), "      1 min tarde")]
    for e in ((8, 0), (9, 0), (9, 30), (9, 50), (9, 54), (10, 0), (10, 30), (11, 30)): out.append(med(reg(p, k=K, ent=e), f"  entrada {e[0]:02d}:{e[1]:02d}"))
    for n, s in (("10:30 Tokio", ("Asia/Tokyo", 10, 30)), ("11:30 Tokio", ("Asia/Tokyo", 11, 30)), ("13:00 Tokio", ("Asia/Tokyo", 13, 0)), ("15:00 Tokio", ("Asia/Tokyo", 15, 0)), ("03:00 NY", 180), ("06:00 NY", 360), ("08:15 NY", 495), ("11:00 NY", 660), ("16:50 NY", 1010)): out.append(med(reg(p, k=K, sal=s), f"  salida {n}"))
    out.append(med(reg(p, k=K, ent=(8, 0), sal=("Asia/Tokyo", 9, 55), lado=1), "  antes: comprar USDJPY 08:00 a 09:55"))
    hab = pd.Series(p.q.dayofweek);
    for w, n in enumerate(("lunes", "martes", "miércoles", "jueves", "viernes")): out.append(med(reg(p, k=K & (hab == w).to_numpy()), f"  {n}"))
    out += [med(reg(p, k=K & np.isin(p.q.month, [3, 6, 9, 12])), "  meses de cierre de trimestre"), med(reg(p, k=K & ~np.isin(p.q.month, [3, 6, 9, 12])), "  los demás meses")]
    # nulo de selección: elegir en impares los 2 mejores de 6 tipos de día y medir en pares y 2021+, con días de pago corridos al azar
    # en dólares de un 6J y peor recorrido
    e = p.px(p.hora("Asia/Tokyo", 9, 55)); x = p.px(120); ini = np.where(np.isfinite(p.hora("Asia/Tokyo", 9, 55)), p.hora("Asia/Tokyo", 9, 55), 0).astype(int) - M0; peor = np.array([np.nanmax(np.r_[p.P[i, ini[i]:120 - M0], np.nan]) if np.isfinite(e[i]) else np.nan for i in range(p.n)])
    usd = 12.5e6 * (1 / x - 1 / e) - costos.friccion_rt_usd("6J"); mae = 12.5e6 * (1 / peor - 1 / e) - costos.friccion_rt_usd("6J"); br = usd + costos.friccion_rt_usd("6J"); k = K & np.isfinite(usd) & np.isfinite(p.u)
    S = pd.DataFrame(dict(fecha=p.ses, bruto=br, neto=usd, minimo=np.minimum(mae, usd), atr=(e - x) / p.u))[k]; S.round(3).to_csv(AQUI / "SERIE_YEN_25_Y_ULTIMO.csv", index=False)
    for a in (2000, 2019): s = S[S.fecha > a * 10000]; print(f"USD por 6J desde {a}: ops {len(s)} bruto {s.bruto.mean():.0f} neto {s.neto.mean():.0f} desvío {s.neto.std():.0f} peor {s.neto.min():.0f} peor recorrido {s.minimo.min():.0f} aciertos {(s.neto > 0).mean():.2f}")
    m = S.neto.groupby(S.fecha // 100).sum(); print("Sharpe mensual anualizado", round(m.mean() / m.std() * 12 ** .5, 2), "meses", len(m), "ops por mes", round(len(S) / len(np.unique(p.ses // 100)), 2), "sin los 3 mejores meses, neto por op", round((S.neto.sum() - m.nlargest(3).sum()) / len(S), 1))
    O = pd.read_csv("/home/user/EdgeLab/docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv").set_index("fecha").neto; j = pd.concat([S.set_index("fecha").neto, O], axis=1).dropna(); print("con ORB: días en común", len(j), "correlación", round(j.corr().iloc[0, 1], 2))
else:
    for s, f in (("eurjpy", 1), ("eurusd", 0), ("gbpusd", 0), ("audusd", 0), ("usdchf", 0), ("6E", 0), ("GC", 0), ("ES", 0)):
        q = panel(s); k = pagos(q, (25,), True); no = ~pagos(q); fix = q.hora("Asia/Tokyo", 9, 55)
        for n, kk in (("25 y último", k), ("sin pago", no)): out.append(med(op(q, fix, 120, np.where(kk, -1 if s in ("eurjpy", "usdchf") else 1, 0)), f"{s} {'vender' if s in ('eurjpy', 'usdchf') else 'comprar'} | {n}"))
T = pd.DataFrame(out); T.to_csv(AQUI / f"T12_YEN_{'cruces' if len(sys.argv) > 1 else 'remate'}.csv", index=False); print(T.to_string(index=False))
