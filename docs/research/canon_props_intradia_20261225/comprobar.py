"""La capa de rotación tiene que dar lo mismo que el motor ya auditado, camino por camino, y los casos de lápiz y papel."""
import sys, numpy as np; sys.path[:0] = ["/home/user/EdgeLab", __file__.rsplit("/", 1)[0]]
from rotacion import *; from tools.lucid_plan import _cartera
rng = np.random.default_rng(1); L = 900; P = rng.normal(12, 260, L); LO = np.minimum(P, 0) - np.abs(rng.normal(0, 90, L)); PP = np.stack([P, P]); LL = np.stack([LO, LO]); mal = 0; tot = 0; vivas = 0
for (obj, mll, dll, dm, cap, pr), n in ((((3000., 2000., 1200., 150., 2000., 95.)), 1.), ((1250., 1000., 600., 100., 1000., 54.), 1.), ((9000., 4500., 0., 250., 3000., 214.), 2.)):
    for mev in (2, 5, 10):
        for pol in (False, True):
            for s in range(60):
                a = _cartera(P * n, LO * n, 1, s, 504, obj, mll, dll, dm, cap, .4, pr, mev, pol)
                pl = np.stack([lflex(obj, mll, dll, dm, cap, pr, dmin=0)] * 10); u = np.ones(10) * n
                b = rotar(indices(1, 504, L, s), PP, LL, pl, np.zeros(10, np.int64), u, u, 1e9, 1., 1, 1, mev, 0, 1e18, int(pol), 0., 0., 0., -1, 0, 0)[0]
                tot += 1; vivas += a[3][0] >= 0; mal += not (abs(a[0][0] - b[0]) < 1e-6 and abs(a[1][0] - b[1]) < 1e-6 and a[4][0] == b[3] and a[5][0] == b[5] and a[6][0] == b[6])
print("caminos comparados con _cartera", tot, "distintos", mal, "con pase a real", vivas)
def det(x, nom, lo=None, H=504, **k):
    p = np.full((2, 5), float(x)); l = np.minimum(p, 0) if lo is None else np.full((2, 5), float(lo)); pl = PLANES[nom][None].copy(); a = dict(bolsillo=PLANES[nom][18], reinv=0., cada=1, pordia=1, maxeva=1, pausa=0, tope_mes=1e18, retiro=0, resto=0., freno=0., negado=0., cierre=-1, vuelve=0, blando=0); a.update(k)
    return rotar(np.zeros((1, H), np.int64), p, l, pl, np.zeros(1, np.int64), np.ones(1), np.ones(1), **a)[0]
r = det(100, "Lucid Flex 25K"); print("Flex 25K +100/día (K28): esperado 5 retiros de 500 x 0,9 menos 54,2 =", 2250 - 54.2, "->", r[1], "retiros", r[6])
r = det(-100, "Lucid Flex 25K"); print("Flex 25K -100/día: esperado -54,2 ->", r[1])
r = det(250, "MFFU Rapid EOD 25K", H=14); print("Rapid EOD 25K +250/día: pasa día 6; colchón 1.100 + 500 = 1.600 -> día 7 de fondeada (1.750): cobra 650 x 0,9 - 97 = 488", r)
r = det(250, "Topstep Challenge 1.5K", H=40); print("Challenge 1.5K +250/día: 6+6 días, 1.500-99 =", 1401, "->", r[1], "día", r[7])
PLANES["Topstep Challenge 500"][C["vence"]] = 0; z = rng.normal(0, 20, (1, 4000)); z = np.vstack([z - z.mean()] * 2); r = rotar(indices(4000, 3000, 4000, 5), z, np.minimum(z, 0), np.stack([PLANES["Topstep Challenge 500"] * 1]), np.zeros(1, np.int64), np.ones(1), np.ones(1), 49., 0., 1, 1, 1, 0, 1e18, 0, 0., 0., 0., -1, 0, 0)
print("Challenge 500 sin ventaja y sin costo: teoría (200/700)^2 =", round((2/7)**2, 4), "(el salto diario se pasa del borde a favor y en contra) ->", (r[:, 6] > 0).mean())
