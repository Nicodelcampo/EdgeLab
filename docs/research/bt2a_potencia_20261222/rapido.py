"""BigTrap2Absorption v1.1.1 (parámetros de fábrica salvo vela, percentil e historia) en numba: sólo las señales."""
import numpy as np
from numba import njit

@njit(cache=False)
def bt2a_rapido(px, vol, bid, ask, ses, tape, pct, minh, tk, look=500, nucleo=False):
    n = len(px); si, sd, rg = [], [], []; ring = np.empty(look); nr = 0; pos = 0; a0 = 0
    while a0 < n:
        a1 = a0
        while a1 < n and a1 - a0 < tape and ses[a1] == ses[a0]: a1 += 1
        residual = a1 - a0 < tape; lo = px[a0:a1].min(); hi = px[a0:a1].max(); m = hi - lo + 1; flujo = 0.0; tot = 0.0
        for k in range(a0, a1):
            s = 0
            if ask[k] > 0 and bid[k] > 0 and ask[k] >= bid[k]: s = 1 if px[k] >= ask[k] else (-1 if px[k] <= bid[k] else 0)
            if s == 0: s = -1 if (k > a0 and px[k] < px[k - 1]) else 1
            flujo += vol[k] * s; tot += vol[k]
        c = px[a1 - 1]; A = abs(flujo) / (1.0 + abs(float(c - px[a0])))
        if not residual: rg.append(hi - lo)
        ok = False
        if not residual and nr >= minh:
            z = np.sort(ring[:nr]); q = pct / 100.0 * (nr - 1); i = int(np.floor(q)); j = int(np.ceil(q)); ok = A >= (z[i] if i == j else z[i] + (z[j] - z[i]) * (q - i))
        if ok and flujo != 0 and m < 5000:
            C = np.zeros(m + 2); V = np.zeros(m + 2)                     # fila r = precio lo+r-1
            for k in range(a0, a1):
                s = 0
                if ask[k] > 0 and bid[k] > 0 and ask[k] >= bid[k]: s = 1 if px[k] >= ask[k] else (-1 if px[k] <= bid[k] else 0)
                if s == 0: s = -1 if (k > a0 and px[k] < px[k - 1]) else 1
                if s > 0: C[px[k] - lo + 1] += vol[k]
                else: V[px[k] - lo + 1] += vol[k]
            H = hi * tk; L = lo * tk; rng = H - L; mejor = -1.0; run = 0.0; nf = 0; tr = 0.0
            for r in range(1, m + 2):
                p = lo + r - 1; Q = False
                if r <= m and rng > 0:
                    if flujo > 0 and p > c and p * tk >= H - rng * 0.3: tr += C[r]
                    if flujo < 0 and p < c and p * tk <= L + rng * 0.3: tr += V[r]
                    if flujo > 0: Q = C[r] >= 1 and C[r] / max(V[r - 1], 1.0) >= 3.0 and p > c and p * tk >= H - rng * 0.3; x = C[r]
                    else: Q = V[r] >= 1 and V[r] / max(C[r + 1], 1.0) >= 3.0 and p < c and p * tk <= L + rng * 0.3; x = V[r]
                if Q: run += x; nf += 1
                else:
                    if nf >= 2 and run > mejor: mejor = run
                    run = 0.0; nf = 0
            if nucleo: mejor = tr
            if mejor >= 1.0 and mejor / max(tot, 1.0) >= 0.2: si.append(a1 - 1); sd.append(-1 if flujo > 0 else 1)
        if not residual:
            if nr < look: ring[nr] = A; nr += 1
            else: ring[pos] = A; pos = (pos + 1) % look
        a0 = a1
    return np.array(si, dtype=np.int64), np.array(sd, dtype=np.int64), np.array(rg, dtype=np.int64)
