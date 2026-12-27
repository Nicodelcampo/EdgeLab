"""Rotación de cuentas prop de futuros: qué comprar, cuándo y cuándo cobrar, con las reglas de cada plan como datos.
Es el motor de `docs/research/canon_props_intradia_20261225/rotacion.py` (igual, camino por camino, a `tools/lucid_plan._cartera`), traído al núcleo para que lo use
cualquier corrida; `tests/propfirm/test_en_cuenta.py` exige que las dos copias den lo mismo. La lectura de una regla en la cuenta va por `edgelab/sdk/en_cuenta.py`."""
import numpy as np
from numba import njit
COL = "obj mll traba dll dura cons_e dmin dg diamin frac cap1 cap2 rmin colchon ciclo maxpag reparto cons_f precio activ mensual maxfon maxeva firma tipo vence corta".split()
C = {k: i for i, k in enumerate(COL)}
def plan(**k):
    b = dict(obj=3000, mll=2000, traba=100, dll=0, dura=0, cons_e=1, dmin=0, dg=0, diamin=0, frac=1, cap1=1e9, cap2=1e9, rmin=500, colchon=0, ciclo=0, maxpag=1e9, reparto=.9, cons_f=1e9, precio=0, activ=0, mensual=0, maxfon=5, maxeva=10, firma=0, tipo=0, vence=0, corta=0)
    assert not set(k) - set(b); b.update(k); return np.array([float(b[c]) for c in COL])
LF = dict(dg=5, frac=.5, cons_e=.4, dmin=3, maxpag=5, corta=1, firma=0)
def lflex(obj, mll, dll, diamin, cap, pr, **k): return plan(obj=obj, mll=mll, dll=dll, diamin=diamin, cap1=cap, cap2=cap, precio=pr, **{**LF, **k})
PLANES = {
 "Lucid Flex 25K": lflex(1250, 1000, 600, 100, 1000, 54.2), "Lucid Flex 50K": lflex(3000, 2000, 1200, 150, 2000, 89.9),
 "Lucid Flex 100K": lflex(6000, 3000, 1800, 200, 2500, 155.0), "Lucid Flex 150K": lflex(9000, 4500, 2700, 250, 3000, 232.9),
 "Lucid Pro 25K": plan(obj=1250, mll=1000, cap1=1000, cap2=1500, colchon=1100, ciclo=250, cons_f=.4, maxpag=5, corta=1, precio=81.2),
 "Lucid Pro 50K": plan(obj=3000, mll=2000, dll=1200, cap1=2000, cap2=2500, colchon=2100, ciclo=500, cons_f=.4, maxpag=5, corta=1, precio=126),
 "Lucid Daily 50K": plan(obj=3000, mll=2000, dll=1200, cons_e=.4, dmin=3, colchon=2100, precio=122),   # con pérdida al cierre en las dos etapas: precio de lista, el agregado no está leído
 "MFFU Rapid EOD 25K": plan(obj=1500, mll=1000, cons_e=.3, dmin=4, colchon=1100, ciclo=250, precio=97, maxfon=3, firma=1),
 "MFFU Rapid EOD 50K": plan(obj=3000, mll=2000, cons_e=.3, dmin=4, colchon=2100, ciclo=500, precio=165, maxfon=3, firma=1),
 "MFFU Builder 50K": plan(obj=3000, mll=2000, dll=1000, dmin=1, colchon=2100, ciclo=500, cons_f=.5, cap1=2000, cap2=2000, maxpag=5, reparto=.8, precio=107, maxfon=1, firma=1),
 "Topstep Combine 50K": plan(obj=3000, mll=2000, traba=0, dll=1000, cons_e=.55, dmin=2, dg=5, diamin=150, frac=.5, cap1=2000, cap2=2000, rmin=125, precio=85, mensual=85, firma=2),
 "Topstep Challenge 500": plan(obj=500, mll=200, tipo=1, precio=49, firma=2, reparto=1, vence=63), "Topstep Challenge 1.5K": plan(obj=1500, mll=500, tipo=1, precio=99, firma=2, reparto=1, vence=63),
 "Topstep Challenge 3K": plan(obj=3000, mll=1000, tipo=1, precio=199, firma=2, reparto=1, vence=63), "Topstep Challenge 6K": plan(obj=6000, mll=2000, tipo=1, precio=399, firma=2, reparto=1, vence=63),
 "Topstep Challenge 9K": plan(obj=9000, mll=3000, tipo=1, precio=599, firma=2, reparto=1, vence=63),
 "FTMO Futures Growth 50K": plan(obj=3000, mll=2000, cons_e=.4, dmin=3, frac=.5, cap1=2500, cap2=2500, rmin=20, cons_f=.4, precio=119, mensual=119, maxfon=3, firma=3),
 "Tradeify Select Flex 50K": plan(obj=3000, mll=2000, cons_e=.4, dmin=3, dg=5, diamin=150, frac=.5, cap1=2500, cap2=2500, rmin=250, precio=165, firma=4)}
@njit(cache=True)
def indices(N, H, L, seed):
    """Bloques de 5 días seguidos, en el mismo orden de sorteo que `_cartera`."""
    np.random.seed(seed); J = np.empty((N, H), np.int64)
    for k in range(N):
        pos = np.random.randint(L)
        for d in range(H):
            if d % 5 == 0: pos = np.random.randint(L)
            J[k, d] = (pos + d % 5) % L
    return J
@njit(cache=True)
def rotar(J, P, LO, PL, serie, ne, nf, bolsillo, reinv, cada, pordia, maxeva, pausa, tope_mes, retiro, resto, freno, negado, cierre, vuelve, blando):
    """J [camino, día]; P, LO [serie, día] por micro; PL [lugar, regla]. retiro: 0 apenas se puede, 1 sólo al tope. resto: fracción de la pérdida
    máxima que se deja arriba del piso. freno: por debajo de esa fracción de la distancia al piso se opera la mitad. blando: días iniciales con las series de respaldo (última mitad de P)."""
    N, H = J.shape; S = len(PL); M = len(P) // 2; R = np.zeros((N, 11))
    for k in range(N):
        est = np.zeros(S, np.int64); bal = np.zeros(S); piso = np.zeros(S); maxc = np.zeros(S); mayor = np.zeros(S); dok = np.zeros(S, np.int64); c0 = np.zeros(S); npg = np.zeros(S, np.int64); edad = np.zeros(S, np.int64); gan = np.zeros(S)
        gast = 0.0; cob = 0.0; mn = 0.0; ult = -9999; quem = -9999; mes = 0.0; prim = -1.0; veda = np.full(8, -1); cobrada = np.zeros(S, np.int64); h = (k * 7919 + 13) % 104729
        for d in range(H):
            if d % 21 == 0: mes = 0.0
            if cierre >= 0 and d >= cierre: break
            j = J[k, d]; off = M if d < blando else 0; corta = np.zeros(8, np.int64)
            for i in range(S):
                if est[i] != 1 and est[i] != 3: continue
                q = PL[i]; mll = q[1]; n = ne[i] if est[i] == 1 else nf[i]
                if freno > 0 and n > 1 and bal[i] - piso[i] < freno * mll: n = n // 2
                p = P[serie[i] + off, j] * n; lo = LO[serie[i] + off, j] * n
                if q[3] > 0 and lo <= -q[3]:
                    if q[4] > 0: lo = -1e9
                    else: p = -q[3]; lo = -q[3]
                edad[i] += 1
                if bal[i] + lo <= piso[i]: est[i] = 0; quem = d; R[k, 4] += 1; continue
                bal[i] += p
                if q[24] == 1:                                    # premio fijo: dos rondas, pérdida fija
                    if bal[i] >= q[0]:
                        if est[i] == 1: est[i] = 2
                        else:
                            est[i] = 0; R[k, 6] += 1; R[k, 9] += 1; h = (h * 1103 + 12345) % 104729
                            if h >= negado * 104729: cob += q[0] * q[16]; prim = d if prim < 0 else prim
                    elif q[25] > 0 and edad[i] >= q[25]: est[i] = 0; quem = d; R[k, 4] += 1
                    continue
                maxc[i] = max(maxc[i], bal[i]); piso[i] = max(piso[i], min(maxc[i] - mll, q[2]))
                if est[i] == 1:
                    mayor[i] = max(mayor[i], p); dok[i] += p != 0
                    if bal[i] >= q[0] and mayor[i] / bal[i] <= q[5] and dok[i] >= q[6]: est[i] = 2
                    elif q[20] > 0 and edad[i] % 21 == 0:
                        if bolsillo - gast + reinv * cob >= q[20]: gast += q[20]; mes += q[20]
                        else: est[i] = 0; quem = d; R[k, 4] += 1
                    continue
                dok[i] += p >= q[8]; gan[i] = max(gan[i], p); cic = bal[i] - c0[i]; cap = q[10] if npg[i] == 0 else q[11]
                monto = min(cap, q[9] * bal[i], bal[i] - q[13], bal[i] - piso[i] - resto * mll if resto > 0 else 1e18)
                if dok[i] >= q[7] and cic > 0 and cic >= q[14] and monto >= q[12] and (retiro == 0 or monto >= min(cap, 2 * mll)) and gan[i] <= q[17] * cic + 1e-9:
                    h = (h * 1103 + 12345) % 104729; bal[i] -= monto; npg[i] += 1; piso[i] = max(piso[i], q[2]); c0[i] = bal[i]; dok[i] = 0; gan[i] = 0.0; R[k, 6] += 1
                    if cobrada[i] == 0: cobrada[i] = 1; R[k, 9] += 1
                    if h >= negado * 104729: cob += q[16] * monto; prim = d if prim < 0 else prim
                    if npg[i] >= q[15]:
                        if q[26] > 0: corta[int(q[23])] = 1
                        else: est[i] = 0
            for g in range(8):
                if corta[g]:
                    R[k, 8] += 1; veda[g] = d + vuelve if vuelve > 0 else 10**6
                    for i in range(S):
                        if int(PL[i, 23]) == g:
                            if est[i] == 1 and bal[i] - piso[i] >= 0.5 * PL[i, 1]: cob += PL[i, 18]
                            est[i] = 0
            for i in range(S):
                if est[i] == 2:
                    q = PL[i]; a = 0
                    for x in range(S): a += est[x] == 3 and PL[x, 23] == q[23] and PL[x, 24] == q[24]
                    if a < q[21] and bolsillo - gast + reinv * cob >= q[19]:
                        gast += q[19]; est[i] = 3; R[k, 5] += 1; bal[i] = 0.0; piso[i] = -q[1]; maxc[i] = 0.0; dok[i] = 0; c0[i] = 0.0; npg[i] = 0; gan[i] = 0.0; edad[i] = 0; cobrada[i] = 0
            if d - ult >= cada and d - quem >= pausa:
                hechas = 0
                for i in range(S):
                    if hechas >= pordia: break
                    if est[i] != 0: continue
                    q = PL[i]; e = 0; te = 0; tot = 0
                    for x in range(S):
                        te += est[x] == 1 or est[x] == 2
                        if PL[x, 23] == q[23]: e += est[x] == 1 or est[x] == 2; tot += est[x] != 0
                    if te >= maxeva or e >= q[22] or tot >= 10 or veda[int(q[23])] >= d: continue
                    if bolsillo - gast + reinv * cob < q[18] or mes + q[18] > tope_mes: continue
                    est[i] = 1; edad[i] = 0; bal[i] = 0.0; piso[i] = -q[1]; maxc[i] = 0.0; mayor[i] = 0.0; dok[i] = 0; gast += q[18]; mes += q[18]; R[k, 3] += 1; ult = d; hechas += 1
            mn = min(mn, cob - gast)
            if d == 251: R[k, 0] = cob - gast
        R[k, 1] = cob - gast; R[k, 2] = mn; R[k, 7] = prim; R[k, 10] = gast
        if d < 251: R[k, 0] = R[k, 1]
    return R          # neto12, neto24, peor_caja, compradas, quemadas, fondeadas, retiros, día_primer_cobro, cortes, cuentas_que_cobran, gastado
