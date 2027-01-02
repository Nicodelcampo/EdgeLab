"""Zona LuxImb + valle entre dos campanas de volumen (DISENO.md). Todo se escribe para la zona de arriba (compra); la de abajo usa los precios con el signo cambiado.

K68: excluye — los tramos de velas se cortan en cada cambio de contrato y en cada hueco de sesiones."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR.parents[2]))
from edgelab import costos  # noqa: E402
from edgelab.research.lux_imb_series import detect_series  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8  # noqa: E402
from edgelab.sdk.senales import PASADO  # noqa: E402

VECES, TS, XS = 4., (20, 60), (.25, .5)
VIDA, AMIN, COSTOS_MIN, STOP_MIN, ESPERA, TOPE = 1500, .6, 10., 4., 240, 20000
ALTOS, NS, RS = (0., .5), (60, 240, 960), (.10, .25)
STOPS = ("estruct", "area", "D.25", "D.5", "D1"); TPS = ("zona", "mitad", "poc", "Q", "zona_lejos", "x1.5", "1R", "2R", "3R", "nada"); ENTRADAS = ("A", "B1", "B2")
NIV = ("pf", "valf", "vahf", "valle", "pn", "valn", "vahn")


def velas(sym):
    """Velas de todo lo anterior al sellado, con tramo (sin cruzar contratos ni huecos), sesión, minuto desde las 18:00 y bloque."""
    S, D = sesiones_y_velas_nt8(sym, PASADO); f = D.f.to_numpy(); k = np.searchsorted(S.index.to_numpy(), f)
    corte = ~S.contigua.to_numpy(bool) | S.empalme.to_numpy(bool); corte[0] = True; tramo = np.cumsum(corte)[k]
    m = D.m.to_numpy(); m = np.where(m >= 1080, m - 1080, m + 360); x = {c: D[c].to_numpy(float) for c in "ohlcv"}; ok = np.all([np.isfinite(x[c]) for c in "ohlc"], 0) & (x["l"] > 0)
    return {**{c: x[c][ok] for c in x}, "tramo": tramo[ok], "ses": k[ok], "min": m[ok], "fecha": f[ok].astype(np.int64), "t": pd.DatetimeIndex(D.t).tz_localize("America/New_York", ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").tz_localize(None).to_numpy().astype("datetime64[ns]").astype(np.int64)[ok], "desc": (S.blq.to_numpy(str) == "DESC")[k][ok], "atr": S.atr.to_numpy(float)[k][ok]}


def agrupar(B, tf):
    """Velas de `tf` minutos dentro de cada sesión, a partir de las de un minuto."""
    if tf == 1: return B
    g = B["ses"].astype(np.int64) * 10000 + B["min"] // tf; a = np.flatnonzero(np.r_[True, g[1:] != g[:-1]]); z = np.r_[a[1:], len(g)] - 1
    X = {k: v[a] for k, v in B.items() if isinstance(v, np.ndarray)}; X.update(h=np.maximum.reduceat(B["h"], a), l=np.minimum.reduceat(B["l"], a), c=B["c"][z], v=np.add.reduceat(B["v"], a), min=B["min"][a] // tf * tf, tf=tf); return X


def zonas(B, lado, semilla=None):
    """Zonas de arriba en precios con signo: vela en que se conocen, piso y techo. Con `semilla`, corridas al azar hacia lejos del precio."""
    z = detect_series(B["o"], B["h"], B["l"], B["c"]); i = z["i_prev"] + 1; q = (z["direction"] == -lado) & (B["tramo"][i] == B["tramo"][i - 1]); i = i[q]
    a, b = (z["bottom"][q], z["top"][q]) if lado > 0 else (-z["top"][q], -z["bottom"][q])
    if semilla is not None:
        d = np.random.default_rng(semilla).uniform(.02, .15, len(i)) * B["atr"][i]; d = np.where(np.isfinite(d), d, 0); a, b = a + d, b + d
    return i.astype(np.int64), a, b


@njit(cache=True)
def _muertes(i, b, h, fin, vida):
    n = len(i); m = np.empty(n, np.int64)
    for z in range(n):
        e = min(i[z] + vida, fin[i[z]]); m[z] = e + 1
        for j in range(i[z] + 1, e + 1):
            if h[j] >= b[z]: m[z] = j; break
    return m


@njit(cache=True)
def _armados(i, a, muere, h, l, c, dmin, amin, r):
    out = []
    for z in range(len(i)):
        P = l[i[z]]; ip = i[z]; Q = -1e18; iq = -1; listo = False
        for j in range(i[z] + 1, muere[z]):
            if l[j] < P: P = l[j]; ip = j; Q = -1e18; listo = False; continue
            if h[j] > Q: Q = h[j]; iq = j; listo = True
            D = Q - P
            if listo and D >= dmin and D >= amin * (a[z] - P) and c[j] <= Q - r * D and c[j] < a[z]: out.append((z, ip, iq, j)); listo = False
    return out


@njit(cache=True)
def _perfil(l, h, v, j, ini, lo, hi, N, tope, tick):
    """Hacia atrás desde j hasta juntar N velas enteras en [lo, hi]. Devuelve el perfil suavizado, o vacío si no se juntan."""
    alto = hi - lo; K = int(min(100, max(20, round(alto / tick)))); p = np.zeros(K); paso = alto / K; n = 0; k = j; piso = max(ini, j - tope)
    while k >= piso:
        x0, x1 = l[k] - tick / 2, h[k] + tick / 2
        if l[k] >= lo and h[k] <= hi: n += 1
        a0, a1 = max(x0, lo), min(x1, hi)
        if a1 > a0:
            d = v[k] / (x1 - x0); q0 = int((a0 - lo) / paso); q1 = min(K - 1, int((a1 - lo) / paso))
            for q in range(q0, q1 + 1): p[q] += d * max(0., min(a1, lo + (q + 1) * paso) - max(a0, lo + q * paso))
        if n >= N: break
        k -= 1
    if n < N: return np.zeros(0), k
    return _suave(p), k


@njit(cache=True)
def _suave(p):
    K = len(p); sd = .025 * K; w = int(3 * sd) + 1; s = np.zeros(K)
    for q in range(K):
        t = 0.; g = 0.
        for u in range(max(0, q - w), min(K, q + w + 1)): e = np.exp(-.5 * ((u - q) / sd) ** 2); t += e * p[u]; g += e
        s[q] = t / g
    return s


@njit(cache=True)
def _campanas(s, lo, alto):
    """Niveles (pf, valf, vahf, valle, pn, valn, vahn) de las dos campanas de más volumen; la lejana es la de abajo. NaN si no hay dos."""
    K = len(s); R = np.full(7, np.nan); pk = []
    for q in range(K):
        if s[q] > 0 and (q == 0 or s[q] > s[q - 1]) and (q == K - 1 or s[q] >= s[q + 1]): pk.append(q)
    while len(pk) > 1:                                           # junta el par peor separado hasta que todos sean campanas distintas
        peor = -1; mal = 0.
        for u in range(len(pk) - 1):
            a, b = pk[u], pk[u + 1]; mn = s[a:b + 1].min(); f = mn / min(s[a], s[b]); x = (2. + f) if (b - a) <= .1 * K else (1. + f if f > .9 else 0.)
            if x > mal: mal = x; peor = u
        if peor < 0: break
        pk.pop(peor if s[pk[peor]] < s[pk[peor + 1]] else peor + 1)
    if len(pk) < 2: return R
    b = [0]
    for u in range(len(pk) - 1): b.append(pk[u] + int(s[pk[u]:pk[u + 1] + 1].argmin()))
    b.append(K); vol = np.array([s[b[u]:b[u + 1]].sum() for u in range(len(pk))]); o = np.argsort(-vol)[:2]; f, n = min(o[0], o[1]), max(o[0], o[1]); paso = alto / K
    for w, u in ((0, f), (4, n)):
        x0 = x1 = pk[u]; t = s[x0]
        while t < .7 * vol[u]:
            ab = s[x0 - 1] if x0 > b[u] else -1.; ar = s[x1 + 1] if x1 < b[u + 1] - 1 else -1.
            if ab < 0 and ar < 0: break
            if ar >= ab: x1 += 1; t += ar
            else: x0 -= 1; t += ab
        R[w] = lo + (pk[u] + .5) * paso; R[w + 1] = lo + x0 * paso; R[w + 2] = lo + (x1 + 1) * paso
    R[3] = lo + (pk[f] + int(s[pk[f]:pk[n] + 1].argmin()) + .5) * paso
    return R


@njit(cache=True)
def _salidas(k, e, enlim, st, tp, o, h, l, c, fin, tick, stmin, bruto, riesgo):
    """Bruto en precio de cada (stop, objetivo) y riesgo de cada stop. `fin` es la última vela en que se puede salir, en su apertura."""
    n = fin - k + 1; T = 1 << 40
    for a in range(5):
        rk = max(e - st[a], stmin); riesgo[a] = rk; s = e - rk; ts = T; ps = 0.
        for j in range(k, fin):
            if l[j] <= s + 1e-12: ts = j; ps = s if (j == k and enlim) else min(s, o[j]); break
        for b in range(10):
            x = tp[b] if b < 6 else (e + (b - 5) * rk if b < 9 else 1e18)
            if not x > e + tick / 2: bruto[a, b] = np.nan; continue
            r = o[fin] - e
            if ts < T: r = ps - e
            for j in range(k + 1 if enlim else k, min(fin, ts)):
                if h[j] >= x + tick - 1e-12: r = x - e; break
            bruto[a, b] = r


@njit(cache=True)
def _operar(iq, j, Q, P, a, b, R, o, h, l, c, finses, corte, tick, stmin, espera, valle):
    """Para un armado: (vela, precio) de A, B1 y B2, bruto [3,5,10] y riesgo [3,5]."""
    kk = np.full(3, -1, np.int64); pe = np.full(3, np.nan); G = np.full((3, 5, 10), np.nan); K = np.full((3, 5), np.nan); D = Q - P; ult = min(finses[j], corte[j]); lim = min(j + espera, ult)
    toco = np.zeros(2, np.bool_); minimo = 1e18; hechoA = valle >= c[j]; listoB = np.zeros(2, np.bool_); nivel = (R[2], R[0]); rq = False
    for q in range(iq + 1, j + 1):
        for w in range(2): toco[w] |= l[q] <= nivel[w]
        minimo = min(minimo, l[q])
    for q in range(j + 1, lim + 1):
        if q >= finses[j]: break
        if not hechoA and not rq and l[q] <= valle - tick + 1e-12: kk[0] = q; pe[0] = valle; hechoA = True
        if h[q] >= a: break
        if h[q] > Q: rq = True
        minimo = min(minimo, l[q])
        for w in range(2):
            if toco[w] and not listoB[w] and c[q] > R[6] and q + 1 <= lim and q + 1 < finses[j] and o[q + 1] < a:
                listoB[w] = True; kk[1 + w] = q + 1; pe[1 + w] = o[q + 1]; e = pe[1 + w]; dz = a - e
                st = np.array([minimo - tick, R[1] - tick, e - .25 * D, e - .5 * D, e - D]); tp = np.array([a, e + .5 * dz, R[4], Q, b, e + 1.5 * dz])
                _salidas(q + 1, e, False, st, tp, o, h, l, c, finses[j], tick, stmin, G[1 + w], K[1 + w])
            toco[w] |= l[q] <= nivel[w]
        if hechoA and listoB.all(): break
    if kk[0] >= 0:
        e = valle; dz = a - e; st = np.array([R[1] - tick, P - tick, e - .25 * D, e - .5 * D, e - D]); tp = np.array([a, e + .5 * dz, R[4], Q, b, e + 1.5 * dz])
        _salidas(kk[0], e, True, st, tp, o, h, l, c, finses[j], tick, stmin, G[0], K[0])
    return kk, pe, G, K


@njit(cache=True)
def _todo(A, za, zb, o, h, l, c, v, ini, finses, corte, tick, stmin, alto, N, tope, espera, azar):
    n = len(A); niv = np.full((n, 7), np.nan); kk = np.full((n, 3), -1, np.int64); pe = np.full((n, 3), np.nan); G = np.full((n, 3, 5, 10), np.nan, np.float32); K = np.full((n, 3, 5), np.nan, np.float32); at = np.full(n, -1, np.int64)
    for q in range(n):
        z, ip, iq, j = A[q]; P, Q = l[ip], h[iq]; D = Q - P; lo, hi = P - alto * D, Q + alto * D
        s, i0 = _perfil(l, h, v, j, ini[j], lo, hi, N, tope, tick)
        if len(s) == 0: at[q] = -2; continue
        at[q] = j - i0; R = _campanas(s, lo, hi - lo)
        if np.isnan(R[0]): continue
        niv[q] = R; va = R[3] if azar[q] < 0 else R[0] + azar[q] * (R[4] - R[0]); va = np.ceil(va / tick) * tick
        x = _operar(iq, j, Q, P, za[z], zb[z], R, o, h, l, c, finses, corte, tick, stmin, espera, va); kk[q] = x[0]; pe[q] = x[1]; G[q] = x[2]; K[q] = x[3]
    return niv, kk, pe, G, K, at


@njit(cache=True)
def _densos(A, za, zb, o, h, l, c, finses, corte, tick, stmin, espera, T, x, veces):
    """Entrada C: las últimas T velas tienen `veces` la densidad (velas por distancia) de la ida y la vuelta, y el precio sigue a más de x·D de la zona."""
    n = len(A); kk = np.full(n, -1, np.int64); pe = np.full(n, np.nan); G = np.full((n, 5, 10), np.nan, np.float32); K = np.full((n, 5), np.nan, np.float32); g = np.empty((5, 10)); r = np.empty(5)
    for w in range(n):
        z, ip, iq, j = A[w]; P, Q = l[ip], h[iq]; D = Q - P; a = za[z]; fin = finses[j]; lim = min(j + espera, min(fin, corte[j])); R = 1e18; iR = iq
        for q in range(iq, j + 1):
            if l[q] < R: R = l[q]; iR = q
        for q in range(j + 1, lim):
            if h[q] >= a or h[q] > Q: break
            u = q - T + 1
            if u > j + 1 and l[u - 1] < R: R = l[u - 1]; iR = u - 1
            if u <= j: continue
            mx = h[u:q + 1].max(); mn = l[u:q + 1].min(); ref = (iR - ip + 1) / (D + Q - R)
            if T / max(mx - mn, tick) >= veces * ref and a - c[q] >= x * D and q + 1 < fin and o[q + 1] < a:
                e = o[q + 1]; dz = a - e; st = np.array([mn - tick, P - tick, e - .25 * D, e - .5 * D, e - D]); tp = np.array([a, e + .5 * dz, -1e18, Q, zb[z], e + 1.5 * dz])
                _salidas(q + 1, e, False, st, tp, o, h, l, c, fin, tick, stmin, g, r); kk[w] = q + 1; pe[w] = e; G[w] = g; K[w] = r; break
    return kk, pe, G, K


def bordes(B):
    n = len(B["c"]); t, s, m = B["tramo"], B["ses"], B["min"]; ini = np.maximum.accumulate(np.where(np.r_[True, t[1:] != t[:-1]], np.arange(n), 0)); r = np.arange(n)
    ft = np.minimum.accumulate(np.where(np.r_[t[1:] != t[:-1], True], r, n)[::-1])[::-1]
    def primera(lim):                                             # primera vela de la sesión con minuto >= lim; si no hay, la última de la sesión
        fs = np.minimum.accumulate(np.where(np.r_[s[1:] != s[:-1], True], r, n)[::-1])[::-1]; q = np.minimum.accumulate(np.where(m >= lim, r, n)[::-1])[::-1]; return np.minimum(q, fs)
    return ini, ft, primera(360 + 955 - 955 % B.get("tf", 1)), primera(360 + 930) - 1


def armados(B, lado, tick, fr, r, semilla=None):
    """Armados sin repetir: por cada Q y según toque o no la zona, la zona más cercana. Devuelve (filas, zona_piso, zona_techo, rasgos, velas con signo)."""
    s = 1. if lado > 0 else -1.; o, c = s * B["o"], s * B["c"]; h, l = (B["h"], B["l"]) if lado > 0 else (-B["l"], -B["h"]); ini, ft, fin, corte = bordes(B)
    i, a, b = zonas(B, lado, semilla); mu = _muertes(i, b, h, ft, VIDA); A = np.array(_armados(i, a, mu, h, l, c, COSTOS_MIN * fr, AMIN, r), np.int64).reshape(-1, 4)
    z, ip, iq, j = A.T; ok = B["desc"][j] & (j <= corte[j]) & (j < fin[j]); A = A[ok]; z, ip, iq, j = A.T; toca = h[iq] >= a[z]
    w = pd.DataFrame(dict(iq=iq, t=toca, d=np.abs(a[z] - h[iq]), n=np.arange(len(A)))).sort_values(["iq", "t", "d", "n"]).drop_duplicates(["iq", "t"]).n.to_numpy(); A = A[np.sort(w)]
    z, ip, iq, j = A.T; D = h[iq] - l[ip]; cant = _cuantas(j, a[z], D, i, a, mu, VIDA)
    F = pd.DataFrame(dict(lado=lado, toca=h[iq] >= a[z], j=j, fecha=B["fecha"][j], hora=B["min"][j], edad=j - i[z], v_lejos=ip - i[z], v_pierna=iq - ip, v_aleja=j - iq, acerca=D / (a[z] - l[ip]), aleja=(h[iq] - c[j]) / D, juntas10=cant[:, 0], juntas25=cant[:, 1],
                          D=D, piso=a[z], techo=b[z], P=l[ip], Q=h[iq], atr=B["atr"][j]))
    return A, a, b, F, (o, h, l, c), (ini, fin, corte)


@njit(cache=True)
def _cuantas(j, za, D, i, a, mu, vida):
    out = np.zeros((len(j), 2), np.int64)
    for q in range(len(j)):
        z = np.searchsorted(i, j[q]) - 1                            # conocidas antes de la vela de confirmación
        while z >= 0 and i[z] >= j[q] - vida:
            if mu[z] > j[q]:
                x = abs(a[z] - za[q]) / D[q]; out[q, 0] += x <= .10; out[q, 1] += x <= .25
            z -= 1
    return out


def correr(sym, B=None, tick=None, fr=None, azar=False, zona_falsa=None, defs=None):
    """{(alto, N, r): (rasgos, bruto [n,3,5,10], riesgo [n,3,5])} con las dos direcciones juntas."""
    B = velas(sym) if B is None else B; tick = tick or costos.tick_size(sym); fr = fr or costos.friccion_rt_puntos(sym); X = {}
    for r in RS:
        for lado in (1, -1):
            Z = None
            for alto in ALTOS:
                for N in NS:
                    if defs and (alto, N, r) not in defs: continue
                    if Z is None: Z = armados(B, lado, tick, fr, r, zona_falsa)
                    A, a, b, F, (o, h, l, c), (ini, fin, corte) = Z; u = np.random.default_rng(7).uniform(.05, .95, len(A)) if azar else np.full(len(A), -1.)
                    y = _todo(A, a, b, o, h, l, c, B["v"], ini, fin, corte, tick, STOP_MIN * fr, alto, N, TOPE, ESPERA, u)
                    G = F.assign(**{k: y[0][:, q] for q, k in enumerate(NIV)}, **{f"k{e}": y[1][:, q] for q, e in enumerate(ENTRADAS)}, **{f"e{e}": y[2][:, q] for q, e in enumerate(ENTRADAS)}, atras=y[5]); X.setdefault((alto, N, r), []).append((G, y[3], y[4]))
    return {k: (pd.concat([w[0] for w in v], ignore_index=True), np.concatenate([w[1] for w in v]), np.concatenate([w[2] for w in v])) for k, v in X.items()}


def correr_c(sym, B=None, tick=None, fr=None, zona_falsa=None):
    """{(T, x, r): (rasgos, bruto [n,5,10], riesgo [n,5])} de la entrada por densidad."""
    B = velas(sym) if B is None else B; tick = tick or costos.tick_size(sym); fr = fr or costos.friccion_rt_puntos(sym); X = {}
    for r in RS:
        for lado in (1, -1):
            A, a, b, F, (o, h, l, c), (ini, fin, corte) = armados(B, lado, tick, fr, r, zona_falsa)
            for T in TS:
                for x in XS: k, e, G, K = _densos(A, a, b, o, h, l, c, fin, corte, tick, STOP_MIN * fr, ESPERA, T, x, VECES); X.setdefault((T, x, r), []).append((F.assign(kC=k, eC=e), G, K))
    return {k: (pd.concat([w[0] for w in v], ignore_index=True), np.concatenate([w[1] for w in v]), np.concatenate([w[2] for w in v])) for k, v in X.items()}
