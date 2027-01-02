"""Capa de rotación de cuentas sobre `edgelab.propfirm.cuenta._sim_cuenta` (no es otro simulador: toda regla de cuenta la decide esa función).

Cómo se usa el motor como oráculo: con N=1 y un solo bloque, `_sim_cuenta` recorre días seguidos desde un arranque sorteado. Se elige la semilla que
da el arranque buscado y se busca por mitades el primer día en que aparece un evento (romper, pasar o cobrar). Como el motor deja la cuenta en cero
después de cada evento, encadenar eventos equivale a la corrida larga (lo prueba `verificar`). Acá sólo se decide cuándo se compra, con qué plata, cuántas a la vez
y qué se hace con los cobros. Cuentas compradas el mismo día sobre la misma estrategia caen y cobran juntas."""
from __future__ import annotations

import numpy as np
from numba import njit

from edgelab.propfirm.cuenta import _sim_cuenta

INF = 1e9
# saldo, precio, obj1, obj2, dia, total, movil, min_dias, devuelve, tope_dia, consist, r_max, r_cada, reparto, comision de retiro
CAMPOS = "saldo precio obj1 obj2 dia total movil min_dias devuelve tope_dia consist r_max r_cada reparto".split()


@njit(cache=False)
def semillas(L):
    """Una semilla por cada arranque posible 0..L-1 de np.random.randint(L)."""
    s = np.full(L, -1, np.int64); faltan = L; k = 0
    while faltan > 0:
        np.random.seed(k); j = np.random.randint(L)
        if s[j] < 0: s[j] = k; faltan -= 1
        k += 1
    return s


@njit(cache=False)
def _corre(p, lo, h, seed, q, fondeada, r_min, plano):
    if fondeada: return _sim_cuenta(p, lo, 1, h, h, -1.0, 0.0, q[4], q[5], q[6] > 0, 0, 0.0, False, 0.0, q[10], plano, r_min, q[11], int(q[12]), q[13], 1.0, seed)
    return _sim_cuenta(p, lo, 1, h, h, q[2], q[3], q[4], q[5], q[6] > 0, int(q[7]), 0.0, False, q[9], q[10], plano, INF, INF, 1, 0.0, 1.0, seed)


@njit(cache=False)
def evento(p, lo, s, seed, q, fondeada, r_min, plano):
    """(tipo, día, monto): 0 nada, 1 rompe, 2 pasa o cobra. Fondeada: el día s ya terminó, opera desde s+1."""
    T = len(p); H = T - s
    if fondeada: gp, gl = p[s], lo[s]; p[s] = 0.0; lo[s] = 0.0
    c = 4 if fondeada else 3; a, b = 0, H; tipo, monto = 0, 0.0; x = _corre(p, lo, H, seed, q, fondeada, r_min, plano)
    if x[0, 2] >= 2 or x[0, c] >= 1:
        h = 16
        while h < b:
            x = _corre(p, lo, h, seed, q, fondeada, r_min, plano)
            if x[0, 2] >= 2 or x[0, c] >= 1: b = h
            else: a = h; h *= 2
        while b - a > 1:
            m = (a + b) // 2; x = _corre(p, lo, m, seed, q, fondeada, r_min, plano)
            if x[0, 2] >= 2 or x[0, c] >= 1: b = m
            else: a = m
        x = _corre(p, lo, b, seed, q, fondeada, r_min, plano)
        if x[0, c] >= 1: tipo = 2; monto = x[0, 1]
        else: tipo = 1
    if fondeada: p[s] = gp; lo[s] = gl
    return tipo, s + b - 1, monto


@njit(cache=False)
def rotar(P, LO, tipos, Q, kE, kF, r_min, plano, bolsa, gap, pausa, tope_mes, reinv, crece, demora, lag, niega, cierra, U, sem, mes):
    """P, LO: (tipo, camino, día) a tamaño 1. tipos: tipo de cada lugar de cuenta (en orden de compra). Q[tipo]: reglas. bolsa: plata inicial.
    gap: días entre las compras iniciales. pausa: días de espera tras romper. tope_mes: compras máximas por mes (0 = sin tope). reinv: fracción de lo cobrado que se
    puede usar para comprar. crece: 1 = un lugar más por cada cobro, empezando con uno. niega: fracción de cobros negados. cierra: día en que la firma cierra (0 = no).
    Salida: neto a la mitad, neto al final, peor bolsillo, compradas, fondeadas, cobros, día del primer cobro, gastado, cobrado, quemadas."""
    N, T = P.shape[1], P.shape[2]; K = len(tipos); nt = P.shape[0]; out = np.zeros((N, 10))
    for n in range(N):
        pe = np.empty((nt, T)); le = np.empty((nt, T)); pf = np.empty((nt, T)); lf = np.empty((nt, T))
        for t in range(nt):
            pe[t] = P[t, n] * kE[t]; le[t] = LO[t, n] * kE[t]; pf[t] = P[t, n] * kF[t]; lf[t] = LO[t, n] * kF[t]
        mE = np.full((nt, T, 3), -1.0); mF = np.full((nt, T, 3), -1.0)
        est = np.zeros(K, np.int64); ev = np.zeros(K, np.int64); dv = np.full(K, T + 5, np.int64); mv = np.zeros(K); prim = np.ones(K, np.bool_); libre = np.zeros(K, np.int64)
        entra = np.zeros(T + 60); usable = bolsa; caja = 0.0; peor = 0.0; cupo = 1 if crece else K; comp = np.zeros(T // mes + 2, np.int64); nu = 0; out[n, 6] = -1
        for k in range(K): libre[k] = k * gap
        for d in range(T):
            if entra[d] > 0: caja += entra[d]; usable += reinv * entra[d]
            for k in range(min(cupo, K)):                                                # compras a la mañana
                t = tipos[k]; q = Q[t]
                if est[k] == 0 and libre[k] <= d and usable >= q[1] and (tope_mes == 0 or comp[d // mes] < tope_mes) and not (cierra and d >= cierra):
                    usable -= q[1]; caja -= q[1]; out[n, 3] += 1; out[n, 7] += q[1]; comp[d // mes] += 1; est[k] = 1; prim[k] = True
                    if mE[t, d, 0] < 0: mE[t, d, 0], mE[t, d, 1], mE[t, d, 2] = evento(pe[t], le[t], d, sem[d], q, False, r_min[t], plano[t] * kE[t])
                    ev[k] = int(mE[t, d, 0]); dv[k] = int(mE[t, d, 1]) if ev[k] else T + 5
            peor = min(peor, caja)
            for k in range(K):                                                          # eventos al cierre
                if est[k] == 0: continue
                t = tipos[k]; q = Q[t]
                if cierra and d == cierra: est[k] = 0; libre[k] = T + 5; continue
                if dv[k] != d: continue
                sig = -1
                if ev[k] == 1: est[k] = 0; libre[k] = d + 1 + pausa; out[n, 9] += 1; dv[k] = T + 5; continue
                if est[k] == 1: est[k] = 2; out[n, 4] += 1; sig = d + demora
                else:
                    niego = U[n, nu % U.shape[1]] < niega; nu += 1; sig = d
                    if not niego:
                        x = mv[k] * q[0] + (q[1] if (q[8] > 0 and prim[k]) else 0.0); prim[k] = False; entra[min(d + 1 + lag, T + 59)] += x; out[n, 5] += 1; out[n, 8] += x; cupo += 1 if crece else 0
                        if out[n, 6] < 0: out[n, 6] = d + 1
                if sig < T - 1:
                    if mF[t, sig, 0] < 0: mF[t, sig, 0], mF[t, sig, 1], mF[t, sig, 2] = evento(pf[t], lf[t], sig, sem[sig], q, True, r_min[t], plano[t] * kF[t])
                    ev[k] = int(mF[t, sig, 0]); dv[k] = int(mF[t, sig, 1]) if ev[k] else T + 5; mv[k] = mF[t, sig, 2]
                else: dv[k] = T + 5
            if d == T // 2 - 1: out[n, 0] = caja
        for d in range(T, T + 60): caja += entra[d]
        out[n, 1] = caja; out[n, 2] = -peor
    return out


def reglas(x: dict) -> np.ndarray: return np.array([float(x[c]) for c in CAMPOS])


def caminos(g, l, N, T, bloque=10, seed=5):
    """Caminos por bloques de días. Mismo sorteo para todos los niveles y riesgos."""
    r = np.random.default_rng(seed); j = r.integers(0, len(g), (N, T // bloque + 1)); i = ((j[:, :, None] + np.arange(bloque)) % len(g)).reshape(N, -1)[:, :T]
    return g[i], l[i]


def nivel(g, l, f):
    """Ventaja reducida a la fracción f: se resta la misma cantidad cada día operado, también al mínimo."""
    g, l = np.asarray(g, float), np.asarray(l, float); a = (g != 0) | (l != 0); mu = g[a].mean(); G = np.where(a, g - (1 - f) * mu, 0.0); return G, np.minimum(np.where(a, np.minimum(l - (1 - f) * mu, 0.0), 0.0), np.minimum(G, 0.0))


def resumen(x, por_mes, T):
    s = x[:, 1]; a = x[:, 0]; c = x[:, 6] > 0; gm = x[:, 7].mean()
    return dict(neto12=round(a.mean()), med12=round(np.median(a)), neto24=round(s.mean()), med24=round(np.median(s)), pierde12=round((a < 0).mean(), 2), pierde24=round((s < 0).mean(), 2), peor10_24=round(np.quantile(s, .10)), bolsillo_medio=round(x[:, 2].mean()), bolsillo_p90=round(np.quantile(x[:, 2], .9)),
                compradas=round(x[:, 3].mean(), 1), quemadas=round(x[:, 9].mean(), 1), cobran=round((x[:, 5] > 0).mean(), 2), cobros=round(x[:, 5].mean(), 1), mes_primer_cobro=round(float(np.median(x[c, 6])) / por_mes, 1) if c.any() else None, cobrado_por_usd=round(x[:, 8].mean() / gm, 2) if gm else None)


def verificar():
    """La cadena de eventos tiene que dar exactamente lo mismo que `_sim_cuenta` corrido de largo sobre los mismos caminos."""
    r = np.random.default_rng(1); T = 504; sem = semillas(T); peor = 0.0
    for plan in ([1e5, 580, .10, .05, .05, .10, 0, 4, 1, INF, INF, INF, 10, .8], [1e5, 749, .10, 0, .04, .08, 0, 3, 1, .4, INF, .05, 1, .8], [1e5, 580, .10, 0, .03, .10, 1, 0, 0, INF, .5, INF, 10, .9]):
        q = np.array(plan, float)
        for z in range(60):
            p = r.normal(.0008, .011, T); lo = np.minimum(p, 0) - np.abs(r.normal(0, .004, T))
            a = _sim_cuenta(p, lo, 1, T, T, q[2], q[3], q[4], q[5], q[6] > 0, int(q[7]), q[1], q[8] > 0, q[9], q[10], 0.0, .01, q[11], int(q[12]), q[13], q[0], int(sem[0]))
            b = rotar(p[None, None], lo[None, None], np.zeros(1, np.int64), q[None], np.ones(1), np.ones(1), np.full(1, .01), np.zeros(1), 1e9, 0, 0, 0, 0.0, 0, 0, 0, 0.0, 0, np.ones((1, 9)), sem, 21)
            extra = q[1] if a[0, 2] > b[0, 3] else 0.0                                   # el motor recompra aunque rompa el último día; la capa ya no
            peor = max(peor, abs(a[0, 1] + extra - b[0, 1])); assert a[0, 3] == b[0, 4] and a[0, 4] == b[0, 5], (plan[1], z, a, b)
    return peor


if __name__ == "__main__": print("mayor diferencia en USD contra _sim_cuenta:", verificar())
