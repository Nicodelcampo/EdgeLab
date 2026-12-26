"""Microestructura por minuto desde ticks saneados. El valor del minuto m usa sólo ticks anteriores a su comienzo. Positivo = alcista, salvo los sin signo (u_). Uso: rasgos_tick.py <SYM> <salida.npz>
K68: excluye — `edgelab.sdk.ticks` saca la sesión de roll y la siguiente."""
import sys

import numba as nb
import numpy as np
import pandas as pd

from edgelab.sdk import ticks

N, INI = 1380, 480          # minutos desde las 18:00; se mide desde las 02:00
CAJA = {"NQ": 8, "ES": 2}   # ticks por escalón de la huella


@nb.njit(cache=True)
def ordenes(t, p, v, g):
    """Una orden = ticks seguidos con la misma hora y agresor. Devuelve fin, tamaño, signo y ticks de precio que barrió."""
    n = len(t); f = np.empty(n, np.int64); z = np.empty(n, np.int64); s = np.empty(n, np.int8); w = np.empty(n, np.int64); k = -1; a = 0
    for i in range(n):
        if i == 0 or t[i] != t[i - 1] or g[i] != g[i - 1]: k += 1; z[k] = 0; s[k] = g[i]; a = p[i]
        z[k] += v[i]; f[k] = i; w[k] = abs(p[i] - a)
    return f[:k + 1], z[:k + 1], s[:k + 1], w[:k + 1]


@nb.njit(cache=True)
def huella(p, v, g, ini, caja, W, desde, N):
    """Por minuto, en los W minutos previos: ventas agresivas frenadas en el cuarto de abajo menos compras frenadas en el de arriba (sobre el volumen), y escalones con desequilibrio 1,5 a 1 apilados de a tres, compra menos venta."""
    A = np.full(N, np.nan); S = np.full(N, np.nan); B = np.zeros(20000); Q = np.zeros(20000)
    for m in range(desde, N):
        a, b = ini[max(0, m - W)], ini[m]
        if b - a < 50: continue
        lo = p[a:b].min(); hi = p[a:b].max(); n = (hi - lo) // caja + 1
        if n < 4 or n >= 20000: continue
        B[:n] = 0; Q[:n] = 0
        for i in range(a, b):
            j = (p[i] - lo) // caja
            if g[i] > 0: B[j] += v[i]
            elif g[i] < 0: Q[j] += v[i]
        q = max(1, n // 4); tot = B[:n].sum() + Q[:n].sum(); A[m] = (Q[:q].sum() - B[n - q:n].sum()) / tot; piso = tot / n * .3; c = r = 0; x = 0
        for j in range(1, n):
            c = c + 1 if B[j] > 1.5 * Q[j - 1] and B[j] > piso else 0; r = r + 1 if Q[j - 1] > 1.5 * B[j] and Q[j - 1] > piso else 0
            if c == 3: x += 1
            if r == 3: x -= 1
        S[m] = x
    return A, S


@nb.njit(cache=True)
def poc(p, v, ini, caja, desde, N):
    R = np.full(N, np.nan); lo = p.min(); H = np.zeros((p.max() - lo) // caja + 1); k = 0; mejor = 0
    for m in range(1, N):
        while k < ini[m]:
            j = (p[k] - lo) // caja; H[j] += v[k]
            if H[j] > H[mejor]: mejor = j
            k += 1
        if m >= desde and k > 0: R[m] = p[k - 1] - (lo + mejor * caja + caja / 2)
    return R


def sesion(X, caja, grande, barre=3):
    t, p, v, g = X["t"], X["p"], X["v"], X["g"].astype(np.int64); t0 = pd.Timestamp(t[len(t) // 2], unit="ns", tz="UTC").tz_convert("America/New_York"); t0 = ((t0 + pd.Timedelta("6h")).normalize() - pd.Timedelta("6h")).value; mi = np.clip((t - t0) // 60_000_000_000, 0, N - 1); ini = np.searchsorted(mi, np.arange(N + 1)); suma = lambda x, q=mi: np.bincount(q, x, N)[:N]
    f, z, s, w = ordenes(t, p, v, g); mo = mi[f]; V = suma(v.astype(float)); d = suma((v * g).astype(float)); bg = suma(np.where(z >= grande, z * s, 0).astype(float), mo); ch = suma(np.where(z == 1, s, 0).astype(float), mo); ba = suma(np.where(w >= barre, s, 0).astype(float), mo); nb_ = suma((w >= barre).astype(float), mo); no = np.bincount(mo, minlength=N)[:N].astype(float); ac = suma(np.r_[0, s[1:].astype(float) * s[:-1]], mo)
    b, a = pd.Series(X["b"]).ffill().to_numpy(), pd.Series(X["a"]).ffill().to_numpy(); q = np.nan_to_num(np.sign(np.diff(b, prepend=b[0])) + np.sign(np.diff(a, prepend=a[0]))); of = suma(q); nq = suma(np.abs(q)); sp = suma(np.nan_to_num(a - b)); nt = np.bincount(mi, minlength=N)[:N].astype(float)
    C = pd.Series(np.where(ini[1:] > ini[:-1], p[np.maximum(ini[1:] - 1, 0)], np.nan)).ffill().bfill().to_numpy(float); dp = np.diff(C, prepend=C[0]); c0 = lambda x: np.r_[0, np.cumsum(x)]; K = {k: c0(x) for k, x in dict(V=V, d=d, bg=bg, ch=ch, ba=ba, nb=nb_, no=no, ac=ac, of=of, nq=nq, sp=sp, nt=nt, dd=d * d, dx=d * dp, pa=np.abs(dp), up=np.where(d > 0, d * dp, 0), u2=np.where(d > 0, d * d, 0), dn=np.where(d < 0, d * dp, 0), d2=np.where(d < 0, d * d, 0)).items()}; j = np.arange(N); F = {}
    def ven(k, W): return K[k][j] - K[k][np.maximum(j - W, 0)]
    div = lambda x, y: np.where(y > 0, x / np.where(y > 0, y, 1), 0.); mov = lambda W: C[np.maximum(j - 1, 0)] - C[np.maximum(j - 1 - W, 0)]; beta = div(ven("dx", 240), ven("dd", 240))
    for W in (5, 15, 60, 1380):
        n = {1380: "ses"}.get(W, f"{W}m"); F[f"precio_{n}"] = mov(W); F[f"flujo_{n}"] = div(ven("d", W), ven("V", W)); F[f"grandes_{n}"] = div(ven("bg", W), ven("V", W)); F[f"grandes_menos_chicas_{n}"] = div(ven("bg", W) - ven("ch", W), ven("V", W)); F[f"barridas_{n}"] = div(ven("ba", W), ven("nb", W) + 5); F[f"puntas_{n}"] = div(ven("of", W), ven("nq", W))
        if W < 1380: F[f"no_explicado_{n}"] = mov(W) - beta * ven("d", W); F[f"eficiencia_{n}"] = div(mov(W), ven("pa", W))
    cd = np.cumsum(d)
    for W in (15, 60):
        A, S = huella(p, v, g, ini, caja, W, INI, N); F[f"absorcion_{W}m"], F[f"apilados_{W}m"] = A, S; F[f"impacto_asimetrico_{W}m"] = div(div(ven("up", W), ven("u2", W)) - div(ven("dn", W), ven("d2", W)), np.abs(beta)); pos = lambda x: (lambda r: ((x - r.min()) / (r.max() - r.min()).replace(0, np.nan)).shift(1).to_numpy())(pd.Series(x).rolling(W, min_periods=5)); F[f"divergencia_{W}m"] = pos(cd) - pos(C)
    F["lejos_del_poc"] = poc(p, v, ini, caja, INI, N); rel = lambda k, y, a_, b_: div(div(ven(k, a_), ven(y, a_)), div(ven(k, b_), ven(y, b_)))
    F["u_toxicidad"] = div(np.r_[0, np.cumsum(np.abs(d))][j] - np.r_[0, np.cumsum(np.abs(d))][np.maximum(j - 30, 0)], ven("V", 30)); F["u_intensidad"] = div(ven("no", 5) / 5, ven("no", 60) / 60); F["u_persistencia_signo"] = div(ven("ac", 15), ven("no", 15)); F["u_spread"] = rel("sp", "nt", 5, 60); F["u_tamano_orden"] = rel("V", "no", 15, 240); F["u_impacto"] = div(div(ven("dx", 60), ven("dd", 60)), beta)
    R = np.stack([F[k] for k in F]).astype(np.float32); R[:, :INI] = np.nan; return list(F), R, np.quantile(z, .98)


if __name__ == "__main__":
    L, ses, g = [], [], 10.
    for s, X, _ in ticks.leer(sys.argv[1]): nom, R, sig = sesion(X, CAJA[sys.argv[1]], max(g, 2)); g = sig; L.append(R); ses.append(s)          # «grande» sale de la sesión anterior
    np.savez(sys.argv[2], ses=ses, nombres=nom, X=np.stack(L)); print(len(ses), len(nom), "grande hoy", g)
