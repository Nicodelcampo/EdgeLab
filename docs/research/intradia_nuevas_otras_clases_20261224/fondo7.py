"""Segunda vuelta de la idea 7: movimiento entre la liquidación y el cierre de ayer. Anatomía por mercado, lado, hora de salida, umbral y ventana de control."""
import sys
from base import *
W = sys.argv[1]; LQ = {"CL": "14:30", "NG": "14:30", "GC": "13:30", "SI": "13:25", "HG": "13:00", "ZN": "15:00", "ZB": "15:00", "6E": "15:00", "6B": "15:00"}
P = {s: Panel(W, s) for s in FUT}; MS = meses_de(P.values()); G5 = list(LQ)[:5]
def sg(x, u): return np.where(np.abs(x) > u, np.sign(x), 0.0)
def sen(z, a, b, u): return sg(z.prev(z.zs(z.mv(a, b))), u)
def fila(nom, L):
    q = resumen(pd.concat(L), MS); print(f"{nom:34s}", " ".join(f"{a}={q[a]}" for a in ("n", "opm", "bruto", "neto", "t_b", "t", "sh", "anios", "sin3", "a17", "a18", "par", "imp") if a in q), flush=True)
print("-- por mercado, 18:30-12:55, u0.8"); 
for s in FUT: fila(s, [P[s].mide(sen(P[s], LQ[s], "16:55", .8), "18:30", "12:55")])
print("-- por lado (5 materias primas)")
for l in (1, -1): fila(f"lado {l}", [P[s].mide(np.where(sen(P[s], LQ[s], "16:55", .8) == l, l, 0), "18:30", "12:55") for s in G5])
fila("siempre largo", [P[s].mide(np.ones(len(P[s].f)), "18:30", "12:55") for s in G5])
print("-- salida")
for x in ("20:00", "22:00", "02:00", "04:00", "08:00", "10:00", "12:55", "14:25", "16:30"): fila(x, [P[s].mide(sen(P[s], LQ[s], "16:55", .8), "18:30", x) for s in G5])
print("-- entrada, salida 12:55")
for e in ("18:05", "19:00", "20:00", "22:00", "02:00", "03:00", "04:00", "08:00"): fila(e, [P[s].mide(sen(P[s], LQ[s], "16:55", .8), e, "12:55") for s in G5])
print("-- umbral")
for u in (0., .4, .8, 1.2, 1.6, 2., 2.5): fila(str(u), [P[s].mide(sen(P[s], LQ[s], "16:55", u), "18:30", "12:55") for s in G5])
print("-- ventana de la señal (control: otras ventanas de ayer)")
for a, b in (("18:00", "03:00"), ("03:00", "08:00"), ("08:00", "10:30"), ("10:00", "13:00"), ("11:30", "14:30"), ("13:00", "15:00"), ("14:30", "15:30"), ("15:00", "16:55"), ("15:30", "16:55"), ("16:00", "16:55")): fila(f"{a}-{b}", [P[s].mide(sen(P[s], a, b, .8), "18:30", "12:55") for s in G5])
