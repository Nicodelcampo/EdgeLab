"""Remate de la familia 12 (último hábil contra el mes, índices de EE. UU.) y de fin de mes en divisas: lados, atraso, vecinas, costo doble, épocas, aporte sin los 10 mejores días, correlación con ORB."""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
pd.set_option("display.width", 230); I = ["ES", "NQ", "YM", "RTY"]; out = []


def mesprevio(p):
    r = pd.Series(np.where(p.mala, 0, p.mv(-355, 1000)), p.ses).fillna(0); a = r.groupby(r.index // 100).cumsum(); return a.groupby(a.index // 100).shift(1).to_numpy()


def reg(u=2., ent=570, sal=955, dia=1, at=0, S=I, lado=0, medio=False):
    D = []
    for s in S:
        p = panel(s); a = mesprevio(p); k = ((habil_desde_fin(p) > 5) & (habil_desde_inicio(p) > 5)) if medio else habil_desde_fin(p) == dia; l = -np.where(np.abs(a) > u, np.sign(np.nan_to_num(a)), 0)
        if lado: l = np.where(l == lado, l, 0)
        D.append(op(p, ent, sal, np.where(k, l, 0), at))
    return pd.concat(D)


d = reg(); out += [med(d, "índices, último hábil contra el mes > 2, 09:30-15:55"), med(reg(at=1), "  1 min tarde"), med(reg(medio=True), "  placebo"), med(d.assign(c=2 * d.c), "  costo doble"), med(reg(lado=-1), "  sólo ventas (mes subió)"), med(reg(lado=-1, medio=True), "  placebo de las ventas"),
    med(reg(lado=1), "  sólo compras (mes bajó)"), med(reg(lado=1, medio=True), "  placebo de las compras")]
for a, b in ((2006, 2012), (2013, 2019), (2020, 2026)): out.append(med(d[(d.ses // 10000 >= a) & (d.ses // 10000 <= b)], f"  {a}-{b}"))
for u in (0, 1, 1.5, 3): out.append(med(reg(u=u), f"  vecina: umbral {u}"))
for e, x in ((570, 900), (600, 955), (720, 955), (840, 955), (900, 955), (930, 959), (-355, 570)): out.append(med(reg(ent=e, sal=x), f"  vecina: {e // 60 % 24:02d}:{e % 60:02d} a {x // 60}:{x % 60:02d}"))
for k in (2, 3, 4, 5): out.append(med(reg(dia=k), f"  vecina: hábil {k} desde el final"))
O = pd.read_csv("/home/user/EdgeLab/docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv").set_index("fecha").neto; x = (d.g - d.c).groupby(d.ses).mean(); j = pd.concat([x, O], axis=1).dropna(); print("días en común con ORB", len(j), "correlación en esos días", round(j.corr().iloc[0, 1], 2))
T = pd.DataFrame(out); T.to_csv(AQUI / "T8_REMATE_12.csv", index=False); print(T.to_string(index=False))
