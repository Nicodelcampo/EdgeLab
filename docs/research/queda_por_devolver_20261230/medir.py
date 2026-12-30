"""K68: ajusta — matrices de base.py; entra y sale en la misma sesión. RECORRIDO: el stop se mira antes que la meta en cada vela. Cuánto queda por devolver a la hora de entrar. Uso: medir.py MATRICES [--cuenta | --stop1]. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
from edgelab.sdk import causa as K, senales as Q
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
IDX = ("ES", "NQ", "YM", "RTY"); m = Q.minuto; ENT, SAL = m("09:31"), m("15:55"); STOP = 50.            # sin stop, como las reglas originales; con --stop1, un rango


def activa(S, nombre, **p):
    s = Q.SENALES[nombre]; q = s.funcion(S, **{**(s.parametros or {}), **p}); return np.where(q["activa"] & q["valida"], q["lado"], 0.), q["valida"]


@njit(cache=True)
def camino(O, H, L, C, i, e, s, g, st, meta, lim, hasta):
    """(entrada, salida, columna de entrada, columna de salida). `lim`: precio de la orden (vacío = a mercado). Tiene que pasar de largo del límite, y en la vela en que se llena sólo se mira el stop."""
    pe = np.nan; a = -1
    for j in range(e, min(hasta, s)):
        if O[i, j] != O[i, j]: continue
        if lim != lim:
            if j > e + 5: return np.nan, np.nan, -1, -1
            pe = O[i, j]; a = j; break
        if (g > 0 and L[i, j] < lim) or (g < 0 and H[i, j] > lim): pe = min(lim, O[i, j]) if g > 0 else max(lim, O[i, j]); a = j; break
    if a < 0: return np.nan, np.nan, -1, -1
    sp = pe - g * st; u = pe; k = a
    for j in range(a, min(s + 6, O.shape[1])):
        if O[i, j] != O[i, j]: continue
        if j >= s: return pe, O[i, j], a, j
        if j > a and g * (O[i, j] - sp) <= 0: return pe, O[i, j], a, j
        if (g > 0 and L[i, j] <= sp) or (g < 0 and H[i, j] >= sp): return pe, sp, a, j
        if meta == meta and (j > a or lim != lim) and ((g > 0 and H[i, j] > meta) or (g < 0 and L[i, j] < meta)): return pe, meta, a, j
        u = C[i, j]; k = j
    return pe, u, a, k


def operar(M, lado, meta=None, limite=0.):
    n = len(M.ses); R = np.full((n, 4), np.nan); px = M.p(ENT)
    for i in np.flatnonzero(M.ok & (lado != 0) & np.isfinite(px)):
        g, u = lado[i], M.u[i]; t = np.nan if meta is None else meta[i]
        if g * (t - px[i]) <= 0: t = np.nan          # ya está más allá: la meta no aplica
        R[i] = camino(M.O, M.H, M.L, M.C, i, ENT - Q.M0, SAL - Q.M0, g, STOP * u, t, px[i] - g * limite * u if limite else np.nan, m("12:00") - Q.M0)
    v = np.isfinite(R[:, 0]); c, _ = B.costo(M.sym, np.where(v, R[:, 2] + Q.M0, 600), np.where(v, R[:, 3] + Q.M0, 600))
    return np.where(v, lado * (R[:, 1] - R[:, 0]) / M.u, np.nan), np.where(v, c / M.u, np.nan), R


def senales(sym, dir_):
    """{familia: (M, lado, válida, de dónde salió el empujón, hasta dónde llegó)}, con lo sabido antes de las 09:31."""
    M = B.Mkt(sym, dir_); S = Q.cargar_con_pasado(sym); assert (S.ses == M.ses).all(); D = {}
    a, z = M.ayer(M.p(m("09:31"))), M.ayer(M.p(m("15:55")))
    if sym in IDX:
        l, v = activa(S, "DEVUELVE"); D["CIERRE"] = (l, v, M.ayer(M.p(m("15:30"))), M.ayer(M.p(m("15:50"))))
        x = [activa(S, k) for k in ("REVERSION_DE_DIA", "IBS10", "PANICO")]; D["SOBREVENTA"] = (np.max([y[0] for y in x], 0), np.all([y[1] for y in x], 0), a, z)
        J, E = B.Mkt("NKD", dir_), B.Mkt("ES", dir_); f = lambda N: pd.Series(N.p(m("02:00")) / N.p(-300) - 1, N.ses).replace(0., np.nan)
        g = (f(J) - f(E)).reindex(M.ses); h = g.abs().dropna(); q = (h > h.shift(1).rolling(250, min_periods=125).quantile(2 / 3)).reindex(M.ses, fill_value=False).to_numpy(); p2 = M.p(m("02:00"))
        D["JAPON"] = (np.where(q, np.sign(g), 0.), g.notna().to_numpy(), p2 * (1 + g.to_numpy()), p2)
    else:
        l, v = activa(S, "AYER_AL_REVES"); w, y = activa(S, "VOLATILIDAD_PROPIA"); D["ENERGIA"] = (l * (w != 0), v & y, a, z)
    return M, D


def fila(x, **k):
    d = x.groupby("fecha").neto.mean(); a = d.index // 10000; return dict(**k, n=len(x), dias=len(d), bruto=x.bruto.mean(), neto=x.neto.mean(), t_neto=K.t(d), pre20=d[a < 2020].mean(), de20_22=d[(a >= 2020) & (a < 2023)].mean(), de23=d[a >= 2023].mean())


def principal(args):
    global STOP
    STOP = 1. if "--stop1" in args else 50.; nom = "TABLA_STOP1.csv" if "--stop1" in args else "TABLA.csv"; d = Path(args[0]); L, CT = [], []
    for s in (*IDX, "CL", "NG"):
        M, D = senales(s, d)
        for fam, (l, v, a, z) in D.items():
            px = M.p(ENT); emp = (a - z); dev = np.where(l != 0, (px - z) / emp, np.nan); bien = l * emp > 0; dev = np.where(bien, dev, np.nan)
            if "--cuenta" in args:
                for k, q in (("todas", l != 0), ("QUEDA", dev < .5)): print(s, fam, k, K.alcanza(M.ses[M.ok & q], M.ses[M.ok], s, "09:32-15:55"))
                continue
            b, c, _ = operar(M, l); bp, cp, _ = operar(M, l, limite=.15); bm, cm, _ = operar(M, l, meta=np.where(bien, a, np.nan)); q = np.isfinite(b)
            L.append(pd.DataFrame(dict(fecha=M.ses, sym=s, fam=fam, lado=l, u=M.u, dev=dev, tam=np.abs(emp) / M.u, bruto=b, costo=c, neto=b - c, pac=np.where(np.isfinite(bp), bp - cp, 0.), lleno=np.isfinite(bp), meta=bm - cm))[q])
            w = np.where((l == 0) & v & np.isfinite(emp), np.sign(emp), 0.); b, c, _ = operar(M, w); q = np.isfinite(b); CT.append(pd.DataFrame(dict(fecha=M.ses, sym=s, fam=fam, dev=(px - z) / emp, bruto=b, neto=b - c))[q])
    if not L: return
    T, CT = pd.concat(L, ignore_index=True), pd.concat(CT, ignore_index=True); T.to_pickle(d / "queda.pkl"); CT.to_pickle(d / "queda_ct.pkl"); F = []; az = np.random.default_rng(30)
    for f, x in [("LAS CUATRO", T), *T.groupby("fam")]:
        F.append(fila(x, fam=f, cual="original"))
        for c in (.5, .3, .7): F += [fila(x[x.dev < c], fam=f, cual=f"QUEDA {c}"), fila(x[x.dev >= c], fam=f, cual=f"sacadas {c}")]
        y = CT if f == "LAS CUATRO" else CT[CT.fam == f]; F += [fila(y[y.dev < .5], fam=f, cual="sin señal, queda"), fila(y[y.dev >= .5], fam=f, cual="sin señal, ya devuelto")]
        e = x[x.dev.notna()].copy(); e["clase"] = (e.dev < .5).astype(int); r = dict(fam=f, p_queda=K.p_causa(e, az))
        for k in ("pac", "meta"): g = (x[k] - x.neto).groupby(x.fecha).mean(); r |= {f"{k}_neto": x[k].mean(), f"{k}_dif": g.mean(), f"{k}_t": K.t(g)}
        print({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()}, "llenas", round(x.lleno.mean(), 2))
    F = pd.DataFrame(F).round(4); F.to_csv(AQ / nom, index=False); print(F.round(3).to_string())


if __name__ == "__main__": principal(sys.argv[1:])
