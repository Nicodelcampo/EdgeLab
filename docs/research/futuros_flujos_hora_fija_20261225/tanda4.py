"""Vuelta final. Familia 5 en su reserva (años pares) y preguntas nuevas sobre el fin de mes en divisas. Uso: tanda4.py bonos | divisas"""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
from tanda3 import finmes
pd.set_option("display.width", 230); pd.set_option("display.max_colwidth", 80)
out = []
if sys.argv[1] == "bonos":
    foto = lambda p: np.where(p.ses >= 20210114, 960, 900); B = ["ZN", "ZB"]
    for nom, R in (("impares (elección)", 1), ("PARES (reserva)", 0)):
        par = lambda p: p.ses // 10000 % 2 == R
        f = lambda e, x, l, at=0: pd.concat([op(p, e(p), x(p), np.where(par(p), l(p), 0), at) for p in map(panel, B)])
        ult, med_ = lambda p: habil_desde_fin(p) == 1, lambda p: (habil_desde_fin(p) > 6) & (habil_desde_inicio(p) > 3)
        out += [med(f(lambda p: 510, foto, ult), f"{nom}: último hábil, comprar 08:30 a la foto"), med(f(lambda p: 510, foto, ult, 1), "  1 min tarde"), med(f(lambda p: 510, foto, med_), "  placebo: días del medio"),
                med(f(lambda p: foto(p) - 60, foto, ult), f"{nom}: hora previa a la foto"), med(f(lambda p: foto(p) - 60, foto, med_), "  placebo: días del medio"),
                med(f(lambda p: np.where(p.ses >= 20210114, 840, 900), lambda p: np.where(p.ses >= 20210114, 900, 959), ult), "  control: hora previa a la foto EQUIVOCADA (15:00 desde 2021, 16:00 antes)"),
                med(f(lambda p: -355, lambda p: 900, lambda p: -1 * (habil_desde_inicio(p) == 1)), f"{nom}: primer hábil, vender 18:05 a 15:00"), med(f(lambda p: -355, lambda p: 900, lambda p: -1 * med_(p)), "  placebo: días del medio")]
else:
    N = ["audusd", "nzdusd", "usdcad", "usdchf", "eurusd", "gbpusd", "usdsek", "usdnok"]; lim = {**{s: 2015 for s in N[:4]}, "eurusd": 2005, "gbpusd": 2005, "usdsek": 9999, "usdnok": 9999}
    def sig_previa(p):                                                 # señal con la que cerró el mes anterior (última sesión DESC de ese mes, si fue su último hábil)
        a = acciones_mes(); d = pd.DataFrame(dict(a=a.to_numpy(), ses=a.index)); d["mes"] = d.ses // 100; u = d.groupby("mes").last(); q = p.q - pd.offsets.MonthBegin(1) * 1
        ant = ((p.q.to_period("M") - 1).strftime("%Y%m")).astype(int); v = u.a.reindex(ant).to_numpy(); f = u.ses.reindex(ant).to_numpy(); ult = np.array([x.strftime("%Y%m%d") for x in (p.q.to_period("M") - 1).to_timestamp("M").normalize() + pd.offsets.BDay(1) - pd.offsets.BDay(1)]).astype(int)
        return np.where(f == ult, np.where(np.abs(v) > 1, np.sign(v), 0), 0) * firma_usd(p.sym)
    def dia1(p, e=-355, x=660): return op(p, e, x, np.where(habil_desde_inicio(p) == 1, -sig_previa(p), 0))
    def junta(f, S=N, nuevo=True, desde=0): return pd.concat([x[(x.ses // 10000 <= (lim[s] if nuevo and s in lim else 9999)) & (x.ses // 10000 >= desde)] for s in S for x in [f(panel(s))]])
    out += [med(junta(dia1), "primer hábil, devolver el fix: 18:05 a 11:00, sin usar"), med(junta(dia1, nuevo=False, desde=2014), "  8 pares desde 2014"), med(junta(dia1, ["6E", "6B"], False), "  6E y 6B"), med(junta(dia1, ["6E", "6B"], False, 2014), "  6E y 6B desde 2014")]
    y = lambda p, **k: finmes(p, lado=-1, **k)                          # yen al revés (Donnelly): si toca vender dólares, comprar USDJPY
    out += [med(junta(lambda p: finmes(p, lado=1), ["usdjpy"], False), "yen: USDJPY con la misma regla que las demás (vender dólar)"), med(junta(y, ["usdjpy"], False), "yen al revés: comprar USDJPY"), med(junta(y, ["usdjpy"], False, 2014), "  desde 2014")]
    for nom, k in (("tramo 18:05 a 07:00", dict(ent=-355, sal=420)), ("tramo 07:00 a 11:00", dict(ent=420)), ("vuelta 11:00 a 15:55", dict(ent=660, sal=955, lado=-1)), ("vuelta 11:05 a 16:50", dict(ent=665, sal=1010, lado=-1))):
        for S, g in ((N, "8 pares"), (["6E", "6B"], "6E y 6B")): out.append(med(junta(lambda p: finmes(p, **k), S, False, 2014), f"desde 2014, {nom}, {g}"))
    for u in (0., .5, 2., 3.): out.append(med(junta(lambda p: finmes(p, u=u)), f"vecina: acciones más de {u} rangos, sin usar"))
    for e, x in ((120, 660), (-355, 600), (-355, 690), (480, 660)): out.append(med(junta(lambda p: finmes(p, ent=e, sal=x)), f"vecina: {e // 60 % 24:02d}:{e % 60:02d} a {x // 60}:{x % 60:02d}, sin usar"))
    for k in (2, 3, 4, 6): out.append(med(junta(lambda p: finmes(p, dia=k)), f"vecina: {k} hábiles desde el final, sin usar"))
    d = junta(finmes); a = pd.Series(acciones_mes()).reindex(d.ses).to_numpy(); out += [med(d[a > 0], "acciones subieron, sin usar"), med(d[a < 0], "acciones bajaron, sin usar"), med(d.assign(c=2 * d.c), "costo doble, sin usar")]
T = pd.DataFrame(out); T.to_csv(AQUI / f"T4_{sys.argv[1]}.csv", index=False); print(T.to_string(index=False))
