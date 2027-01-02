"""Vuelta del fix de Tokio en días de pago. Uso: yen2.py prueba (2021-2026, única lectura) | remate (todo)"""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
pd.set_option("display.width", 230); pd.set_option("display.max_colwidth", 75); out = []


def pagos(p, dias=(5, 10, 15, 20, 25), ultimo=True, corr=0):
    """Días de pago: si caen en fin de semana, el viernes anterior. corr = hábiles corridos (placebo)."""
    F = set()
    for q in pd.period_range(p.q[0], p.q[-1], freq="M"):
        for f in [pd.Timestamp(q.year, q.month, k) for k in dias] + ([q.to_timestamp("M").normalize()] if ultimo else []):
            f = f - pd.Timedelta(days=max(0, f.dayofweek - 4)); F.add(f + corr * pd.offsets.BDay(1) if corr else f)
    return np.array([x in F for x in p.q])


def costo(p, x, esc="base"):
    i = np.searchsorted(p.ses, x.ses); px = p.px(480, 60)[i]; return x.assign(c=costos.friccion_rt_puntos("6J", esc) * px * np.where(p.sym == "usdjpy", px, p.px(480, 60)[i]) / p.u[i])


def reg(p, a=2000, b=2026, k=None, at=0, ent=(9, 55), sal=120, esc="base", lado=-1):
    e = p.hora("Asia/Tokyo", *ent); s = p.hora(*sal) if isinstance(sal, tuple) else sal; k = pagos(p) if k is None else k; an = p.ses // 10000; return costo(p, op(p, e, s, np.where(k & (an >= a) & (an <= b), lado, 0), at), esc)


if __name__ == "__main__":
    p = panel("usdjpy"); no = ~pagos(p)
    if sys.argv[1] == "prueba":
        out += [med(reg(p, 2021), "PRUEBA 2021-2026: días de pago, vender USDJPY 09:55 Tokio a 02:00 NY"), med(reg(p, 2021, at=1), "  1 min tarde"), med(reg(p, 2021, at=5), "  5 min tarde"), med(reg(p, 2021, k=no), "  los demás días"), med(reg(p, 2021, esc="adverso"), "  costo adverso"),
                med(reg(p, 2021, ent=(8, 0), sal=("Asia/Tokyo", 9, 55), lado=1), "  descriptivo: comprar 08:00 a 09:55")] + [med(reg(p, y, y), f"  {y}") for y in range(2021, 2027)]
    else:
        d = reg(p); out += [med(d, "todo 2000-2026"), med(reg(p, at=1), "  1 min tarde"), med(reg(p, at=5), "  5 min tarde"), med(reg(p, esc="adverso"), "  costo adverso"), med(d.assign(c=2 * d.c), "  costo doble"), med(reg(p, k=no), "  los demás días")]
        for c in (-2, -1, 1, 2): out.append(med(reg(p, k=pagos(p, corr=c) & no), f"  placebo: {c:+d} hábil"))
        for n, a in (("5", (5,)), ("10", (10,)), ("15", (15,)), ("20", (20,)), ("25", (25,))): out.append(med(reg(p, k=pagos(p, a, False)), f"  sólo día {n}"))
        out.append(med(reg(p, k=pagos(p, (), True)), "  sólo último hábil"))
        for e in ((9, 0), (9, 30), (10, 0), (10, 30), (11, 30), (12, 30)): out.append(med(reg(p, ent=e), f"  entrada {e[0]:02d}:{e[1]:02d} Tokio"))
        for n, s in (("11:00 Tokio", ("Asia/Tokyo", 11, 0)), ("15:00 Tokio", ("Asia/Tokyo", 15, 0)), ("03:00 NY", 180), ("08:15 NY", 495), ("11:00 NY", 660), ("16:50 NY", 1010)): out.append(med(reg(p, sal=s), f"  salida {n}"))
        for a, b in ((2000, 2006), (2007, 2012), (2013, 2017), (2018, 2020), (2021, 2026)): out.append(med(reg(p, a, b), f"  {a}-{b}"))
        d.assign(neto=d.g - d.c).rename(columns=dict(ses="fecha", g="bruto", c="costo"))[["fecha", "bruto", "costo", "neto"]].round(4).to_csv(AQUI / "SERIE_YEN_PAGOS.csv", index=False)
    T = pd.DataFrame(out); T.to_csv(AQUI / f"T10_YEN_{sys.argv[1]}.csv", index=False); print(T.to_string(index=False))
