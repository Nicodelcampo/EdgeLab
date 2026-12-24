"""Tanda 3: contraste de la pista 'seguir en Londres y NY el movimiento de la sesion china de metales'."""
import json, numpy as np, pandas as pd
from base import *
R = {}; N = 0; SH = lambda p, h: np.array([_loc(int(f), "Asia/Shanghai", h) for f in p.ses]); from base import _loc
def r(p, a="19:00", b="15:00"): return (p.px(SH(p, b)) - p.px(a if a == "19:00" else SH(p, a))) / p.u
def sg(x, k, k2=99): return np.where((np.abs(x) > k) & (np.abs(x) <= k2), np.sign(x), 0)
def reg(n, D, c=1):
    global N; N += c; R[n] = mide(D); return D
E = lambda p: SH(p, "15:00") + 5
def J(sy, fn, sal="16:30", stop=None, filtro=None): return pd.concat([ops(panel(s), fn(panel(s)), E(panel(s)), sal, stop=stop, filtro=None if filtro is None else filtro(panel(s))) for s in sy])
for a, b in ((0, .1), (.1, .2), (.2, .3), (.3, .4), (.4, .6), (.6, 9)):
    for sy in ("GC", "SI", "HG"): reg(f"1dosis|{sy}|{a}-{b}", J([sy], lambda p: sg(r(p), a, b)), 0)
for sy, S in (("GC", ["GC"]), ("GC+SI+HG", ["GC", "SI", "HG"])):
    for k in (.2, .25, .3, .35, .4, .45):
        for st in (None, .5, .75, 1.):
            for sal in ("13:25", "16:30"): reg(f"2stop|{sy}|k{k}|s{st}|{sal}", J(S, lambda p: sg(r(p), k), sal, st))
for sy in ("GC", "SI", "HG"):
    for nm, l in (("largo", 1), ("corto", -1)): reg(f"3lado|{sy}|{nm}|k.3", J([sy], lambda p: np.where(sg(r(p), .3) == l, l, 0)), 0)
    reg(f"3china_abre|{sy}|k.3", J([sy], lambda p: sg(r(p, "09:00"), .3))); reg(f"3antes_china|{sy}|19-09CST|k.15", J([sy], lambda p: sg((p.px(SH(p, "09:00")) - p.px("19:00")) / p.u, .15)), 0)
# feriados largos de China (fechas publicas): 1-7 oct y semana de ano nuevo lunar
LNY = "20080206 20090125 20100213 20110202 20120122 20130209 20140130 20150218 20160207 20170127 20180215 20190204 20200124 20210211 20220131 20230121 20240209 20250128 20260216".split()
def feriado(p):
    z = ((p.ses // 100 % 100 == 10) & (p.ses % 100 <= 7))
    for x in LNY: d = (p.f - pd.Timestamp(x)).days.to_numpy(); z |= (d >= 0) & (d <= 7)
    return z
for k in (0., .2): 
    for nm, g in (("feriado", feriado), ("abierto", lambda p: ~feriado(p))): reg(f"4feriado|MET|k{k}|{nm}", J(["GC", "SI", "HG"], lambda p: sg(r(p), k), filtro=g), 0)
for sy in ("CL", "NG", "6E", "6B", "6J", "ZN", "ZB", "ES", "NQ", "YM", "RTY"): reg(f"5transfer|{sy}|k.3", J([sy], lambda p: sg(r(p), .3)))
# 6 reloj: mismo largo de ventana (8 h hasta 02:00/03:00) y misma tenencia (7 h), cortando a otras horas
for h in range(-2, 7):
    for sy in ("GC", "SI", "HG"): 
        p = panel(sy); x = (p.px(60 * h) - p.px(max(-300, 60 * h - 480))) / p.u; reg(f"6reloj|{sy}|{h:+03d}h|k.3|7h", ops(p, sg(x, .3), 60 * h + 5, 60 * h + 425), 0)
# 7 señal conjunta oro+plata, opero oro
for k in (.2, .25, .3, .35):
    p, q = panel("GC"), panel("SI"); x = pd.Series(r(q), q.ses).reindex(p.ses).to_numpy(); y = r(p); m = (x + y) / 2
    for st in (None, .75): reg(f"7conjunta|GC|k{k}|s{st}", ops(p, sg(m, k), E(p), "16:30", stop=st))
    reg(f"7acuerdo|GC|k{k}", ops(p, np.where(np.sign(x) == np.sign(y), sg(y, k), 0), E(p), "16:30")); reg(f"7desacuerdo_dolar|GC|k{k}", ops(p, sg(y, k), E(p), "16:30", filtro=np.sign(pd.Series(r(panel('6E')), panel('6E').ses).reindex(p.ses).to_numpy()) == -np.sign(y)))
json.dump(dict(variantes=N, medidas=R), open(A / "TANDA3.json", "w"), indent=1); T = pd.DataFrame(R).T; pd.set_option("display.width", 250, "display.max_rows", 400); print("variantes", N)
print(T[["n", "dm", "bruto", "costo", "neto", "t_b", "sh", "sh22", "no3", "p", "anios", "merc"]].to_string())
# 8 placebos de GC k.3 s.75: lado al azar y calendario corrido
p = panel("GC"); rng = np.random.default_rng(7)
for k, st in ((.3, None), (.3, .75), (.35, None), (.35, .75)):
    s = sg(r(p), k); o = ops(p, s, E(p), "16:30", stop=st); obs = (o.bruto - o.costo).mean(); a = [(lambda z: (z.bruto - z.costo).mean())(ops(p, s * rng.choice([-1, 1], p.n), E(p), "16:30", stop=st)) for _ in range(300)]; b = [(lambda z: (z.bruto - z.costo).mean())(ops(p, np.roll(s, int(j)), E(p), "16:30", stop=st)) for j in rng.integers(10, p.n - 10, 300)]
    ep = (o.bruto - o.costo).groupby(pd.cut(o.fecha // 10000, [2007, 2012, 2016, 2021, 2026])).agg(["mean", "size"]).round(3).to_dict(); print(k, st, round(obs, 4), "p lado azar", (1 + sum(np.array(a) >= obs)) / 301, "p calendario", (1 + sum(np.array(b) >= obs)) / 301, ep)
