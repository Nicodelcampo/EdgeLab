"""Idea 7, malla por mercado: fin de la señal × entrada × salida (NG, CL, GC, SI) y anatomía del gas."""
import sys
from base import *
from fondo7 import P, MS, LQ, sen, fila, resumen
for s in ("NG", "CL", "GC", "SI"):
    z = P[s]; print("==", s)
    for b in ("15:00", "15:30", "16:00", "16:30", "16:55"):
        for e, x in (("18:30", "10:00"), ("18:30", "14:25"), ("08:00", "10:00"), ("08:00", "14:25")): 
            if s in("NG","CL") or e=="18:30": fila(f"fin {b} {e}-{x}", [z.mide(sen(z, LQ[s], b, .8), e, x)])
z = P["NG"]; b = sen(z, "14:30", "16:55", .8); mes = z.fd.month.to_numpy(); print("== gas, 14:30-16:55, 18:30-14:25")
for n, q in (("invierno nov-mar", np.isin(mes, [11, 12, 1, 2, 3])), ("abr-oct", ~np.isin(mes, [11, 12, 1, 2, 3])), ("largo", b > 0), ("corto", b < 0), ("lunes", z.dow == 0), ("mar-mie", np.isin(z.dow, [1, 2])), ("jueves (EIA)", z.dow == 3), ("viernes", z.dow == 4),
             ("2008-13", z.f < 20140000), ("2014-19", (z.f > 20140000) & (z.f < 20200000)), ("2020-26", z.f > 20200000)): fila(n, [z.mide(np.where(q, b, 0), "18:30", "14:25")])
for n in (1, 2): fila(f"señal de hace {n+1} días", [z.mide(np.r_[np.zeros(n), b[:-n]], "18:30", "14:25")])
print("tramos del gas, bruto:"); 
for a, c in (("18:30", "20:00"), ("20:00", "02:00"), ("02:00", "06:00"), ("06:00", "08:00"), ("08:00", "09:00"), ("09:00", "10:00"), ("10:00", "12:00"), ("12:00", "14:25"), ("14:30", "16:30")): fila(f"{a}-{c}", [z.mide(b, a, c)])
