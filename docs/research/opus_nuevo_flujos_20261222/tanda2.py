"""Tanda 2: seguir las cuatro pistas de la tanda 1 con su control (otros dias, otras horas, otros mercados)."""
import json, sys, numpy as np, pandas as pd
from base import *
R = {}; N = 0
SH = lambda p, h: np.array([_l(int(f), h) for f in p.ses])
from base import _loc
_l = lambda f, h: _loc(f, "Asia/Shanghai", h)
def reg(nom, D, cuenta=1):
    global N; N += cuenta; R[nom] = mide(D); return R[nom]
def mov(p, a, b, k=0.): r = (p.px(b) - p.px(a)) / p.u; return np.where(np.abs(r) > k, np.sign(r), 0)
def J(syms, fn): return pd.concat([ops(panel(s), *fn(panel(s))[:3], **(fn(panel(s))[3] if len(fn(panel(s))) > 3 else {})) for s in syms])
# b) viernes largo por activo; los otros dias son control
for nom, sy in (("GC", ["GC"]), ("METALES", ["GC", "SI", "HG"]), ("MET+CL", ["GC", "SI", "HG", "CL"]), ("CL+NG", ["CL", "NG"]), ("FX", ["6E", "6B", "6J"]), ("BONOS", ["ZN", "ZB"]), ("IND", ["ES", "NQ", "YM", "RTY"])):
    for v, (a, b) in dict(ses=("18:30", "16:30"), noche=("18:30", "08:20"), dia=("08:20", "16:30")).items():
        for d in range(5): reg(f"b|{nom}|{v}|d{d}", J(sy, lambda p: (p.dow == d, a, b)), 1 if d == 4 else 0)
# c) seguir la sesion de Shanghai (cierre 15:00 CST) en metales y crudo; control: otras horas de corte
for nom, sy in (("GC", ["GC"]), ("SI", ["SI"]), ("HG", ["HG"]), ("CL", ["CL"]), ("GC+SI", ["GC", "SI"]), ("GC+SI+HG", ["GC", "SI", "HG"])):
    for k in (0., .15, .25, .35):
        for cor in ("13:00", "14:00", "15:00", "16:00", "17:00"):
            for sal in ("08:20", "09:25", "11:00", "13:25", "16:30"): reg(f"c|{nom}|k{k}|{cor}|{sal}", J(sy, lambda p: (mov(p, "19:00", SH(p, cor), k), SH(p, cor) + 5, sal)))
# f) posicion en el mes, corto en metales
from edgelab.research import catalogo_condiciones as CC
def fin(p):
    memo, z = {}, np.zeros(p.n, int)
    for i, f in enumerate(p.ses):
        k = (f // 10000, f // 100 % 100); h = memo.setdefault(k, [d.year * 10000 + d.month * 100 + d.day for d in CC._habiles_del_mes(*k)]); z[i] = len(h) - int(np.searchsorted(h, f))
    return z
for a in range(1, 19, 1): reg(f"f|GC+SI+HG|fin{a}", J(["GC", "SI", "HG"], lambda p: (-(fin(p) == a).astype(float), "18:30", "16:30")), 1 if a < 4 else 0)
# a) crudo: movimiento de 30 min que termina a cada hora, seguir hasta 14:25
for h in range(8 * 60 + 30, 13 * 60 + 31, 30):
    for k in (.15, .25): reg(f"a|CL|{h//60:02d}:{h%60:02d}|k{k}", J(["CL"], lambda p: (mov(p, h - 30, h, k), h + 5, "14:25")), 0)
for k in (.15, .2, .25, .3): 
    for sal in ("12:30", "13:25", "14:25", "16:30"): reg(f"a|CL|platts|k{k}|{sal}", J(["CL"], lambda p: (mov(p, lon(p, "16:00"), lon(p, "16:30"), k), lon(p, "16:30") + 5, sal)))
con = [k for k in R if "p" in R[k]]
json.dump(dict(variantes=N, medidas=R), open(A / "TANDA2.json", "w"), indent=1); T = pd.DataFrame(R).T; pd.set_option("display.width", 250, "display.max_rows", 400, "display.max_columns", 30)
C = ["n", "dm", "bruto", "costo", "neto", "t_b", "sh", "sh22", "no3", "p", "anios", "merc"]; print("variantes", N)
for x in "bfa": print(T[T.index.str.startswith(x + "|")][C].to_string())
c = T[T.index.str.startswith("c|")][C]; print(c.sort_values("sh", ascending=False).head(25).to_string()); print(c[c.index.str.contains("k0.25") & c.index.str.contains("09:25|16:30")].to_string())
