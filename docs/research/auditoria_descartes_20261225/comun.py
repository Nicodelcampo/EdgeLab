"""Piezas comunes de la auditoría de descartes: datos DESC, unidad por tramo, ejecución minuto a minuto, placebo de igual exposición y tabla.
Hora = inicio de la vela; se decide con cierres anteriores al minuto t y se entra en la apertura de t. Precios de la víspera llevados al contrato de hoy."""
# K68: ajusta — los niveles de la víspera se corren con el salto de empalme de la tabla de sesiones; toda operación abre y cierra en la misma sesión.
import numpy as np, pandas as pd
from numba import njit
from edgelab import costos
from edgelab.sdk import senales as Q
from edgelab.sdk.datos import media_previa
MIC = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K", GC="MGC"); IND = ("NQ", "ES", "YM", "RTY")


def abrir(m, minimo=5):
    """Mercado DESC + `u` (rango medio de hasta 20 sesiones previas del mismo tramo, con `minimo`) y `off` (ajuste de empalme)."""
    M = Q.cargar(m); S = M.S; M.off = (S.c - S.c_crudo).to_numpy(float); c = S.c.to_numpy(float); cp = np.r_[np.nan, c[:-1]]; h, l = S.h.to_numpy(float), S.l.to_numpy(float)
    ok = M.contigua & np.isfinite(cp); tr = np.where(ok, np.fmax(h, cp) - np.fmin(l, cp), h - l)
    M.u20 = S.atr.to_numpy(float); M.u = media_previa(tr, M.contigua, 20, minimo); M.nivel = lambda x: M.previo(np.asarray(x, float) + M.off) - M.off
    M.fr = costos.friccion_rt_puntos(MIC[m]); M.frm = costos.friccion_rt_puntos(m); M.o930 = M.primera(M.O, 570, 5); M.c16 = M.ultimo(960, 900); return M


@njit(cache=True)
def ejec(O, H, L, C, d, e0, s, sd, od, fin, lim):
    """Por operación: día, columna de entrada, lado, distancia de stop y objetivo en puntos (0 = sin), columna de salida; lim>0: orden límite en ese precio."""
    n = len(d); g = np.full(n, np.nan); q = np.full(n, -1)
    for i in range(n):
        a = d[i]; p = np.nan; e = -1
        for j in range(e0[i], fin[i] if lim[i] > 0 else min(e0[i] + 5, fin[i])):
            if O[a, j] != O[a, j]: continue
            if lim[i] > 0:
                if s[i] > 0 and L[a, j] < lim[i] - 1e-9: p = min(O[a, j], lim[i]); e = j; break
                if s[i] < 0 and H[a, j] > lim[i] + 1e-9: p = max(O[a, j], lim[i]); e = j; break
            else: p = O[a, j]; e = j; break
        if e < 0: continue
        st = p - s[i] * sd[i]; ob = p + s[i] * od[i]; x = np.nan; ul = p; k = e
        for j in range(e, fin[i]):
            if O[a, j] != O[a, j]: continue
            k = j
            if sd[i] > 0:
                if j > e and s[i] * (O[a, j] - st) <= 1e-9: x = O[a, j]; break
                if (L[a, j] <= st + 1e-9 if s[i] > 0 else H[a, j] >= st - 1e-9): x = st; break
            if od[i] > 0 and (j > e or lim[i] <= 0):
                if (H[a, j] > ob + 1e-9 if s[i] > 0 else L[a, j] < ob - 1e-9): x = ob; break
            ul = C[a, j]
        g[i] = s[i] * ((x if x == x else ul) - p); q[i] = k
    return g, q


def ops(M, m, d, minuto, lado, stop=0., obj=0., fin=955, lim=None, stop_px=None, obj_px=None, K=25, semilla=7):
    """Tabla de operaciones en ATR. `minuto`: apertura de la vela de entrada. stop/obj en puntos, o en precio (stop_px, obj_px) contra la apertura de entrada.
    pl: media de K sesiones al azar de la misma época con igual minuto, lado, stop y objetivo en ATR y salida."""
    d = np.asarray(d, np.int64); n = len(d); A = lambda x: np.broadcast_to(np.asarray(x, float), n).copy(); e = (np.broadcast_to(minuto, n) + 360).astype(np.int64); s = A(lado); sd, od = A(stop), A(obj); f = (np.broadcast_to(fin, n) + 360).astype(np.int64)
    li = np.zeros(n) if lim is None else A(lim); ref = np.array([next((x for x in M.O[a, j:j + 5] if x == x), np.nan) for a, j in zip(d, e)]) if lim is None else li
    if stop_px is not None: sd = s * (ref - A(stop_px))
    if obj_px is not None: od = s * (A(obj_px) - ref)
    u = M.u[d]; ok = (u > 0) & (s != 0) & np.isfinite(ref) & np.isfinite(sd) & np.isfinite(od) & ((stop_px is None) | (sd > 0)) & ((obj_px is None) | (od > 0))
    d, e, s, sd, od, f, li, u = (x[ok] for x in (d, e, s, sd, od, f, li, u)); g, q = ejec(M.O, M.H, M.L, M.C, d, e, s, sd, od, f, li)
    R = pd.DataFrame(dict(ses=M.ses[d], mer=m, ent=e - 360, lado=s, u=u, sd=sd / u, g=g / u, n=(g - M.fr) / u, nm=(g - M.frm) / u, sale=q - 360)); r = np.random.default_rng(semilla); nuevo = M.ses >= 20200101; pl = np.full((K, len(d)), np.nan)
    bol = [np.flatnonzero((nuevo == b) & (M.u > 0)) for b in (False, True)]
    if lim is None:
        for k in range(K):
            z = np.array([bol[int(b)][r.integers(len(bol[int(b)]))] for b in nuevo[d]], np.int64) if len(d) else d
            if len(d): pl[k] = ejec(M.O, M.H, M.L, M.C, z, e, s, sd / u * M.u[z], od / u * M.u[z], f, li)[0] / M.u[z]
        R["pl"] = np.nanmean(pl, 0) if len(d) else np.nan
    else: R["pl"] = np.nan
    return R[np.isfinite(R.g)]


def tc(x, ses):
    """media por operación y t agrupado por día."""
    x = np.asarray(x, float); k = np.isfinite(x); x, ses = x[k], np.asarray(ses)[k]
    if len(x) < 15: return np.nan, np.nan
    mu = x.mean(); s = pd.Series(x - mu).groupby(ses).sum(); return mu, mu * len(x) / np.sqrt((s ** 2).sum())


ORB = pd.read_csv("docs/estrategias/ORB_NQ.csv.gz").groupby("sesion").R_bruto.sum()


def fila(nombre, R, sesiones):
    """Una línea: ops/mes, bruto, neto micro y t; por época; pares e impares (todo y 2020+); exceso sobre el placebo; correlación diaria con ORB_NQ (días 2018+)."""
    R = pd.concat(R) if isinstance(R, list) else R; y = R.ses // 10000; B = y >= 2020; p = y % 2 == 0; z = dict(idea=nombre, n=len(R), mes=len(R) / (sesiones / 21)); T = lambda k, c="n": tc(R[c][k], R.ses[k]); tod = y > 0
    z["br"] = R.g.mean(); z["net"], z["t"] = T(tod)
    for q, k in (("h19", ~B), ("d20", B)): z["n_" + q] = int(k.sum()); z["br_" + q] = R.g[k].mean(); z["net_" + q], z["t_" + q] = T(k)
    z["par"], z["t_par"] = T(p); z["imp"], z["t_imp"] = T(~p); z["par20"], z["t_par20"] = T(p & B); z["imp20"], z["t_imp20"] = T(~p & B)
    x = R.assign(x=R.g - R.pl); z["exc"], z["t_exc"] = tc(x.x, x.ses); z["exc20"], z["t_exc20"] = tc(x.x[B], x.ses[B])
    a = R.groupby("ses").n.sum(); a = a[a.index >= 20180101]; ix = a.index.union(ORB.index); z["cORB"] = np.corrcoef(a.reindex(ix).fillna(0), ORB.reindex(ix).fillna(0))[0, 1] if len(a) > 30 else np.nan; return z


COL = "idea mes n br net t n_h19 br_h19 net_h19 t_h19 n_d20 br_d20 net_d20 t_d20 par t_par imp t_imp par20 t_par20 imp20 t_imp20 exc t_exc exc20 t_exc20 cORB".split()


def mostrar(F, csv=None):
    D = pd.DataFrame(F)[COL]; pd.set_option("display.width", 330, "display.max_columns", 40, "display.max_rows", 500, "display.max_colwidth", 44)
    t = [c for c in D if c.startswith("t") or c in ("mes",)]; X = D.copy()
    for c in X.columns[1:]: X[c] = X[c].round(1 if c in t else 2 if c == "cORB" else 3)
    print(X.to_string(index=False), flush=True)
    if csv: X.to_csv(csv, index=False)
    return D
