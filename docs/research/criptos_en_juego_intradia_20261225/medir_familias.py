"""Tanda 2: mide en ancho las familias de LECTURA.md en los meses de ELEGIR. Uso: medir_familias.py [ELEGIR|PROBAR|RECIENTE ...]"""
import sys
from zoneinfo import ZoneInfo

import numba as nb

from base import *  # noqa: F401,F403

NY = ZoneInfo("America/New_York")


def ancla(b, cual):
    """Índice de la vela que abre en el ancla de cada día."""
    if cual == "NY":
        d = pd.DatetimeIndex(pd.to_datetime(b.t, unit="s", utc=True)).tz_convert(NY)
        return np.flatnonzero((d.hour == 9) & (d.minute == 30))
    return np.flatnonzero(b.hora == cual)


@nb.njit
def _rompe(O, H, L, C, i0, k, fin_ent, fin, con_stop):
    """Rango de k velas desde i0; primera vela que CIERRA fuera; entra a la apertura siguiente; stop en el otro extremo; sale en fin."""
    hi = -1e18
    lo = 1e18
    for i in range(i0, i0 + k):
        if not np.isfinite(C[i]):
            return -1, 0, 0.0, 0
        hi = max(hi, H[i])
        lo = min(lo, L[i])
    for i in range(i0 + k, fin_ent):
        l = 1 if C[i] > hi else (-1 if C[i] < lo else 0)
        if l == 0:
            continue
        e = i + 1
        p = O[e]
        if not np.isfinite(p):
            return -1, 0, 0.0, 0
        s = lo if l > 0 else hi
        if con_stop:
            for j in range(e, fin):
                if (l > 0 and L[j] <= s) or (l < 0 and H[j] >= s):
                    x = min(s, O[j]) if l > 0 else max(s, O[j])
                    return e, l, x / p - 1, j
        if not np.isfinite(O[fin]):
            return -1, 0, 0.0, 0
        return e, l, O[fin] / p - 1, fin
    return -1, 0, 0.0, 0


def f1_en_juego(b, L):
    r1 = np.nanmean(np.where(b.rk <= 100, b.O[1:, :][np.r_[np.arange(b.N - 1), b.N - 2]] / b.O - 1, np.nan), 1) if b.N > 1 else None
    mc = np.r_[0, np.cumsum(np.nan_to_num(r1))]            # retorno acumulado de la lista (vela a vela)
    for a in (0, 8, "NY"):
        for k in (4, 8):
            for i0 in ancla(b, a):
                fin = i0 + 95
                if fin >= b.N or b.g[i0] not in L.solo or b.g[fin] != b.g[i0]:
                    continue
                rv = np.nansum(b.Q[i0:i0 + k], 0) / (b.vb[i0] * k / 96)
                ok = (b.rk[i0] <= 150)
                orden = np.argsort(-np.where(ok, np.nan_to_num(rv), -1))
                for quien, js in (("top5", orden[:5]), ("resto", orden[20:100:8])):
                    for j in js:
                        if not ok[j] or (quien == "top5" and rv[j] < 3):
                            continue
                        for sal, h in (("8h", 32 + k), ("24h", 95)):
                            for st in (True, False):
                                e, l, r, x = _rompe(b.O[:, j], b.H[:, j], b.L[:, j], b.C[:, j], i0, k, i0 + k + 32 - 1, i0 + h, st)
                                if e < 0:
                                    continue
                                bt = np.sign(b.O[e, b.btc] / b.O[i0, b.btc] - 1)
                                base = dict(t=b.t[e], s=b.sim[j], l=l, w=1.0, r=l * r, f=-l * (b.FC[x, j] - b.FC[e, j]),
                                            m=l * (np.exp(mc[x] - mc[e]) - 1), rk=b.rk[i0, j], btc=bt * l)
                                L.d.setdefault(f"F1 {quien} ancla{a} rango{k // 4}h sale{sal} {'stop' if st else 'sin'} "
                                               f"{'L' if l > 0 else 'C'}", []).append(base)


def f3_funding(b, L):
    nz = b.F != 0
    prev = pd.DataFrame(np.where(nz, b.F, np.nan)).ffill().values
    en = np.zeros_like(b.F)
    en[1:] = np.where(nz[:-1], b.F[:-1], 0)                # se entra 15 min después del cobro, con la tasa ya publicada
    for u in (3e-4, 8e-4, 15e-4):
        for nom, sg in (("alto", 1), ("bajo", -1)):
            s = ((en * sg) >= u).astype(float)
            for h in (8, 31, 95):
                L.agrega(b, f"F3 post {nom}>={u * 1e4:.0f}pb {h * 15 / 60:.0f}h", s, h)
            ant = np.zeros_like(s)
            ant[:-9] = np.where(nz[9:], np.where(prev[:-9] * sg >= u, 1, 0), 0)      # 2 h antes del cobro, con la tasa anterior
            L.agrega(b, f"F3 antes {nom}>={u * 1e4:.0f}pb sale tras cobro", ant, 9)
            L.agrega(b, f"F3 antes {nom}>={u * 1e4:.0f}pb sale antes cobro", ant, 8)


def rango_ant(b, k):
    hi = pd.DataFrame(b.H).rolling(k).max().shift(5).values   # rango que termina 4 velas antes de la última cerrada
    lo = pd.DataFrame(b.L).rolling(k).min().shift(5).values
    c = np.vstack([np.full((1, b.C.shape[1]), np.nan), b.C[:-1]])
    return c > hi, c < lo


def f4_amplitud(b, L):
    up, dn = rango_ant(b, 96)
    uni = b.rk <= 100
    n = np.maximum(uni.sum(1), 1)
    a = ((up & uni).sum(1) - (dn & uni).sum(1)) / n
    r4 = atras(b, 4)
    r4u = np.where(uni & np.isfinite(r4), r4, np.nan)
    hora = b.hora % 1 == 0
    for u in (0.2, 0.4):
        for nom, sg in (("suben", 1), ("bajan", -1)):
            x = (a * sg >= u) & (np.r_[0, a[:-1]] * sg < u)       # cruce del umbral, cualquier vela
            for quien in ("lideres", "rezagadas", "todas"):
                s = np.zeros_like(b.C)
                for i in np.flatnonzero(x):
                    v = r4u[i] * sg
                    o = np.argsort(np.where(np.isfinite(v), v, np.nan))
                    k = int(np.isfinite(v).sum())
                    if k < 20:
                        continue
                    o = o[:k]
                    s[i, o[-k // 5:] if quien == "lideres" else (o[:k // 5] if quien == "rezagadas" else o)] = 1
                for h in (16, 48):
                    L.agrega(b, f"F4 {nom}>={u:.0%} {quien} {h // 4}h", s, h)


def quintiles(v, uni, q=0.2):
    """+1 los más altos, -1 los más bajos de cada fila."""
    v = pd.DataFrame(np.where(uni, v, np.nan))
    p = v.rank(axis=1, pct=True).values
    n = np.isfinite(v.values).sum(1)[:, None]
    return np.where(n < 20, 0, np.where(p > 1 - q, 1, np.where(p <= q, -1, 0)))


def f5_hora(b, L):
    fin = ((b.dia + 3) % 7) >= 5
    for lb in (8, 32, 95):
        r = atras(b, lb)
        for hh in (0, 8, 14, 21):
            i = b.hora == hh
            s = np.zeros_like(b.C)
            s[i] = quintiles(r[i], b.rk[i] <= 100)
            for h in (16, 32):
                for nom, k in (("semana", ~fin), ("finde", fin)):
                    L.agrega(b, f"F5 impulso{lb // 4}h a las{hh} {h // 4}h {nom}", s * k[:, None], h, tope=100)


def f6_nuevos(b, L, nac):
    s0 = {h: np.zeros_like(b.C) for h in (4, 16, 96, 288)}
    dias14 = np.zeros_like(b.C)
    for j, s in enumerate(b.sim):
        if s not in nac or not (b.t[0] <= nac[s] <= b.t[-1]):
            continue
        i0 = int((nac[s] - b.t[0]) // 900)
        for h in s0:
            if i0 + h < b.N:
                s0[h][i0 + h, j] = 1
        for d in range(1, 15):
            if i0 + 96 * d < b.N:
                dias14[i0 + 96 * d, j] = 1
        fin = i0 + 16 + 95
        if fin < b.N and b.g[i0] in L.solo and b.g[fin] == b.g[i0]:
            e, l, r, x = _rompe(b.O[:, j], b.H[:, j], b.L[:, j], b.C[:, j], i0, 16, i0 + 47, i0 + 95, True)
            if e > 0:
                L.d.setdefault(f"F6 ruptura primeras 4h {'L' if l > 0 else 'C'}", []).append(dict(
                    t=b.t[e], s=s, l=l, w=1.0, r=l * r, f=-l * (b.FC[x, j] - b.FC[e, j]), m=0.0, rk=np.nan, btc=0))
    rk = b.rk
    b.rk = np.ones_like(rk)                                 # la lista por volumen no incluye recién nacidos
    guarda = b.O.copy()
    for h, s in s0.items():
        L.agrega(b, f"F6 comprar en hora{h // 4} 24h", s, 95)
    L.agrega(b, "F6 comprar cada dia 1-14, 24h", dias14, 95)
    b.rk, b.O = rk, guarda


def f7_reversion(b, L):
    hora = b.hora % 1 == 0
    r1 = {k: atras(b, k) for k in (1, 4, 16)}
    for k in (1, 4, 16):
        rv = suma(b.Q, k) / (b.vb * k / 96)
        paso = (np.arange(b.N) % 4 == 0) if k < 16 else (b.hora % 4 == 0)
        for tier, u in (("20-60", (b.rk > 20) & (b.rk <= 60)), ("60-150", (b.rk > 60) & (b.rk <= 150))):
            s = np.zeros_like(b.C)
            s[paso] = -quintiles(r1[k][paso], u[paso], 0.1)
            for fil, m in (("todas", True), ("vol raro", rv >= 3), ("vol bajo", rv < 1)):
                for h in (4, 16, 32):
                    L.agrega(b, f"F7 reversion{k * 15}min puesto{tier} {fil} {h // 4}h", s * m, h)


def f8_agresion(b, L):
    for k in (4, 16):
        q, tq, r = suma(b.Q, k), suma(b.T, k), atras(b, k)
        with np.errstate(all="ignore"):
            imb = 2 * tq / q - 1
            z = r / (b.sb * np.sqrt(k / 96))
        paso = b.hora % (k // 4) == 0
        for tier, u in (("1-40", b.rk <= 40), ("40-150", (b.rk > 40) & (b.rk <= 150))):
            uu = u & np.isfinite(imb) & np.isfinite(z)
            I, Z = np.where(uu, imb, np.nan), np.where(uu, np.clip(z, -5, 5), np.nan)
            with np.errstate(all="ignore"):
                Ip = pd.DataFrame(I[paso]).rank(axis=1, pct=True).values - 0.5
                Zp = pd.DataFrame(Z[paso]).rank(axis=1, pct=True).values - 0.5
                be = np.nansum(Ip * Zp, 1) / np.nansum(Zp * Zp, 1)
            for nom, v in (("cruda", Ip), ("sin precio", Ip - be[:, None] * Zp)):
                s = np.zeros_like(b.C)
                s[paso] = quintiles(v, uu[paso], 0.2 if tier == "1-40" else 0.1)
                for h in (16, 32):
                    L.agrega(b, f"F8 agresion{k // 4}h {nom} puesto{tier} {h // 4}h", s, h)


def f9_euforia(b, L):
    paso = (b.hora % 1 == 0)[:, None]
    for k in (4, 32):
        r = atras(b, k)
        with np.errstate(all="ignore"):
            z = r / (b.sb * np.sqrt(k / 96))
        rv = suma(b.Q, k) / (b.vb * k / 96)
        for u in (3, 5):
            for nom, sg in (("sube", 1), ("cae", -1)):
                ev = paso & (z * sg >= u) & (rv >= 3)
                for tier, m in (("1-40", b.rk <= 40), ("40-150", (b.rk > 40) & (b.rk <= 150))):
                    for h in (16, 32, 95):
                        L.agrega(b, f"F9 seguir {nom}>={u}d en {k // 4}h puesto{tier} {h * 15 // 60 + (h == 95)}h", sg * (ev & m).astype(float), h)


def main(solo, nombre):
    import json
    ind = json.loads((TMP / "indice.json").read_text())
    L = Libro(solo)
    q = diario()
    pri = q[~q.fuera].groupby("s", observed=True).d.min()
    # nace en el mes i si su primer archivo es de ese mes: se toma la primera vela real
    nac = {}
    mesd = pd.to_datetime(pri, unit="D").dt.strftime("%Y-%m")
    for s, d in pri.items():
        if ind.get(s) and ind[s][0] == mesd[s] and ind[s][0] > "2020-08":
            nac[s] = int(d) * 86400
    for b in bloques(set(solo)):
        for s in list(nac):
            j = np.flatnonzero(b.sim == s)
            if len(j) and b.t[0] <= nac[s] <= b.t[-1]:
                p = np.flatnonzero(np.isfinite(b.C[:, j[0]]))
                if len(p):
                    nac[s] = int(b.t[p[0]])
        f1_en_juego(b, L), f3_funding(b, L), f4_amplitud(b, L), f5_hora(b, L)
        f6_nuevos(b, L, nac), f7_reversion(b, L), f8_agresion(b, L), f9_euforia(b, L)
        print(b.mes[0], b.mes[-1], b.O.shape, flush=True)
    for k, v in L.d.items():
        if isinstance(v[0], dict):
            L.d[k] = [pd.DataFrame(v)]
    import pickle
    pickle.dump({k: pd.concat(v, ignore_index=True) for k, v in L.d.items() if not k.startswith(("F7", "F8", "F5"))},
                open(TMP / f"ops_{nombre}.pkl", "wb"))
    R = L.resumen()
    R.to_csv(AQUI / f"VARIANTES_{nombre}.csv", index=False, float_format="%.3f")
    print(len(R), "variantes")


if __name__ == "__main__":
    s = sys.argv[1:] or ["ELEGIR"]
    main(s, "_".join(s))
