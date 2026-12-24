"""Familia «lo que pasa después de la liquidación sigue mañana»: NG+CL+GC+SI juntas, vecinos de umbral, costo adverso, salto del domingo y correlación entre patas."""
import sys
from base import *
from fondo7 import P, MS, LQ, sen, fila, sg
C4 = ("NG", "CL", "GC", "SI"); E, X = "18:30", "14:25"
print("== familia"); 
for u in (.6, .8, 1., 1.2, 1.6): fila(f"4 juntas u{u}", [P[s].mide(sen(P[s], LQ[s], "16:55", u), E, X) for s in C4]); fila(f"  gas u{u}", [P["NG"].mide(sen(P["NG"], LQ["NG"], "16:55", u), E, X)])
for n, mk in (("NG+CL", ("NG", "CL")), ("GC+SI", ("GC", "SI")), ("sin NG", ("CL", "GC", "SI"))): fila(n + " u0.8", [P[s].mide(sen(P[s], LQ[s], "16:55", .8), E, X) for s in mk])
for n, mk in (("2.ª mitad 2018+ NG+CL+GC", ("NG", "CL", "GC")),): fila(n, [P[s].mide(np.where(P[s].f >= 20180000, sen(P[s], LQ[s], "16:55", .8), 0), E, X) for s in mk])
A = pd.DataFrame({s: (lambda d: d.groupby(d.f).R.sum())(P[s].mide(sen(P[s], LQ[s], "16:55", .8), E, X)) for s in C4}).fillna(0); m = A.groupby(A.index // 100).sum(); print(m.corr().round(2).to_string())
print("== salto del domingo (señal con cierre previo), 9 mercados")
for u in (.3, .4, .5, .7):
    for e in ("18:30", "03:00", "09:00"): fila(f"en contra u{u} {e}", [z.mide(np.where(z.cont & (z.dow == 0), -sg((z.o[:, 0] - z.prev(z.ccrudo)) / z.atr, u), 0.), e, X) for z in (P[s] for s in FUT)])
for s in FUT: z = P[s]; fila(f"  {s} u0.4", [z.mide(np.where(z.cont & (z.dow == 0), -sg((z.o[:, 0] - z.prev(z.ccrudo)) / z.atr, .4), 0.), "09:00", X)])
z = P["CL"]; g = np.where(z.cont & (z.dow == 0), -sg((z.o[:, 0] - z.prev(z.ccrudo)) / z.atr, .4), 0.); d = z.mide(g, "09:00", X); print(d.sort_values("R").iloc[[0, 1, -3, -2, -1]][["f", "R"]].to_string())
