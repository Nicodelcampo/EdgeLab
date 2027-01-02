"""Metales de noche (18:00 a 08:20 NY): rupturas, picos, salidas en picos y filtros. Uso: noche.py <matrices> <salida>. Matrices de `momentum_con_motivo_20261226/base.py`. Sólo DESC."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226"), str(AQ.parents[2])]
import base as B
from edgelab.sdk import fichas as F, senales as Q
M0, m = Q.M0, Q.minuto; FUT = {"GC": "MGC", "SI": "SIL", "HG": "MHG"}


class Panel:
    """O H L C por sesión y minuto, u, fecha, ok y cadena de 5 sesiones previas seguidas."""
    def __init__(s, sym, O, H, L, C, V, u, ses, ok, cont, costo):
        s.sym, s.O, s.H, s.L, s.C, s.V, s.u, s.ses, s.ok, s.costo = sym, *(np.asarray(z, float) for z in (O, H, L, C, V)), u, ses, ok, costo; s.cont = cont; n = len(ses); s.F = pd.DataFrame(s.C).ffill(axis=1).to_numpy()
        w = s.O.shape[1] // 15 * 15; r = lambda x, f: f(np.where(np.isfinite(x[:, :w]), x[:, :w], -np.inf if f is np.max else np.inf).reshape(n, -1, 15), axis=2)
        s.h15, s.l15 = r(s.H, np.max), r(s.L, np.min); s.cad = np.array([i >= 5 and cont[i - 4:i + 1].all() for i in range(n)])
        with np.errstate(all="ignore"): s.dH, s.dL = np.nanmax(s.H, 1), np.nanmin(s.L, 1)
        s.cl = s.F[:, -1]
    def prev(s, x, k, f):
        y = np.full(len(x), np.nan)
        for i in range(k, len(x)):
            if s.cont[i - k + 1:i + 1].all(): y[i] = f(x[i - k:i])
        return y


def futuro(sym, d):
    M = B.Mkt(sym, d); c = FUT[sym]; return Panel(sym, M.O, M.H, M.L, M.C, M.V, M.u, M.ses, M.ok & np.isfinite(M.u), M.cont, lambda a, b: np.asarray(F.costo_puntos(c, "base", a, b), float))


@njit(cache=True)
def primera(O, i, a, b):
    for j in range(a, min(b, O.shape[1])):
        if np.isfinite(O[i, j]): return j
    return -1


@njit(cache=True)
def cruces(H, L, C, A, D, n, fin, cierra):
    """Primer cruce de A (arriba) o D (abajo) en [n, fin). Tiene que estar adentro antes. Una vela que cruza los dos no opera."""
    r = np.zeros((len(H), 2), np.int64)
    for i in range(len(H)):
        p = np.nan
        for j in range(max(0, n - 60), n):
            if np.isfinite(C[i, j]): p = C[i, j]
        a = A[i] if p <= A[i] else np.inf; d = D[i] if p >= D[i] else -np.inf
        for j in range(n, fin):
            if not np.isfinite(C[i, j]): continue
            x = (C[i, j] > a) if cierra else (H[i, j] > a); y = (C[i, j] < d) if cierra else (L[i, j] < d)
            if x and y: break
            if x or y: r[i, 0] = 1 if x else -1; r[i, 1] = j; break
    return r


@njit(cache=True)
def salir(O, H, L, C, u, fila, j0, lado, fin, st, ob, estira, sigue):
    """Entra en la primera apertura desde j0 (hasta 5 minutos). Devuelve bruto en ATR, entrada, salida, precio de entrada."""
    r = np.full((len(fila), 4), np.nan)
    for k in range(len(fila)):
        i = fila[k]; g = lado[k]; e = primera(O, i, j0[k], j0[k] + 5)
        if e < 0 or e >= fin: continue
        pe = O[i, e]; S = pe - g * st[k] * u[i]; T = pe + g * ob[k] * u[i]; x = np.nan; q = -1; ul = np.nan; ju = -1
        for j in range(e, min(fin + 5, O.shape[1])):
            if not np.isfinite(O[i, j]): continue
            if j >= fin: x = O[i, j]; q = j; break
            if j > e and np.isfinite(S) and g * (O[i, j] - S) <= 0: x = O[i, j]; q = j; break
            if np.isfinite(S) and ((g > 0 and L[i, j] <= S) or (g < 0 and H[i, j] >= S)): x = S; q = j; break
            if np.isfinite(T) and j > e and ((g > 0 and H[i, j] > T) or (g < 0 and L[i, j] < T)): x = T; q = j; break
            if estira > 0 and j >= e + 5 and np.isfinite(C[i, j - 5]) and g * (C[i, j] - C[i, j - 5]) >= estira * u[i]:
                z = primera(O, i, j + 1, j + 6)
                if z > 0: x = O[i, z]; q = z; break
            if sigue > 0 and j % 15 == 14:
                z = j // 15 - sigue
                if 15 * z >= e and z >= sigue:
                    v = np.inf; ok = True
                    for w in range(z - sigue, z + sigue + 1):
                        y = np.inf
                        for a in range(15 * w, 15 * w + 15):
                            c = L[i, a] if g > 0 else -H[i, a]
                            if np.isfinite(c): y = min(y, c)
                        if w == z: v0 = y
                        else: v = min(v, y)
                    if np.isfinite(v0) and v0 < v and (not np.isfinite(S) or g * (g * v0 - S) > 0): S = g * v0
            ul = C[i, j]; ju = j
        if q < 0 and ju >= 0: x = ul; q = ju
        if q >= 0: r[k, 0] = g * (x - pe) / u[i]; r[k, 1] = e; r[k, 2] = q; r[k, 3] = pe
    return r


@njit(cache=True)
def picos(h, l, u, cad, fila, ent, pe, lado, k, lim):
    """Velas de 15 minutos cerradas antes de entrar, 5 sesiones previas y la de hoy. Hacia el stop y hacia adelante: suma de prominencias, la mayor, cuántos, velas que pasaron, distancia al más cercano."""
    out = np.full((len(fila), 10), np.nan); nb = h.shape[1]
    for t in range(len(fila)):
        i = fila[t]
        if not cad[i] or not np.isfinite(pe[t]): continue
        X0 = np.empty(6 * nb); Y0 = np.empty(6 * nb); q = 0
        for s in range(i - 5, i + 1):
            for z in range(nb if s < i else int(ent[t]) // 15):
                if np.isfinite(h[s, z]) and np.isfinite(l[s, z]): X0[q] = h[s, z]; Y0[q] = l[s, z]; q += 1
        a = u[i]
        for w in range(2):
            g = -lado[t] if w == 0 else lado[t]; X = X0 if g > 0 else -Y0; Y = Y0 if g > 0 else -X0; e0 = pe[t] * g; su = 0.; ma = 0.; cu = 0; pa = 0; di = np.nan
            for z in range(q):
                if X[z] >= e0 and Y[z] <= e0 + lim * a: pa += 1
                if z < k or z + k >= q: continue
                x = X[z]
                if not (e0 < x <= e0 + 2 * a): continue
                ok = True
                for y in range(1, k + 1):
                    if X[z - y] >= x or X[z + y] > x: ok = False; break
                if not ok: continue
                dd = (x - e0) / a
                if not dd >= di: di = dd
                if dd <= lim: pr = (x - max(Y[max(0, z - 3 * k):z + 1].min(), Y[z:min(q, z + 3 * k + 1)].min())) / a; su += pr; ma = max(ma, pr); cu += 1
            out[t, 5 * w:5 * w + 5] = np.array([su, ma, cu, pa, di])
    return out


def golpe(P, k, fin=m("20:00") - M0):
    """Primer golpe de k ATR contra el precio de 18:05. Devuelve fila, minuto de la vela, lado en contra."""
    n = len(P.u); e = np.array([primera(P.O, i, 5, 10) for i in range(n)]); p = np.where(e >= 0, P.O[np.arange(n), np.maximum(e, 0)], np.nan); r = cruces(P.H, P.L, P.C, p + k * P.u, p - k * P.u, 6, fin, False); f = np.flatnonzero((r[:, 0] != 0) & P.ok); return f, r[f, 1], -r[f, 0]


def madrugada(P):
    """ORO_MADRUGADA, la parte de la noche: si de 19:00 a 15:00 de Shanghái se movió más de 0,3 ATR, a favor."""
    j = Q.minuto_en_zona(P, "15:00", "Asia/Shanghai") - M0; n = len(P.u); g = lambda a: np.array([P.F[i, max(a[i] - 1, 0)] for i in range(n)]); x = (g(j) - g(np.full(n, 61))) / P.u; f = np.flatnonzero((np.abs(x) > .3) & P.ok); return f, j[f] + 4, np.sign(x[f]).astype(int)


def niveles(P):
    w = lambda a, b: (np.nanmax(P.H[:, a - M0:b - M0], 1), np.nanmin(P.L[:, a - M0:b - M0], 1)); h = m("20:00"); D = {}
    with np.errstate(all="ignore"):
        for nom, a, b, fines in (("18 a 19", -360, -300, (120, 500)), ("18 a 20", -360, h, (120, 500)), ("Asia 20 a 02", h, 120, (500,))):
            for fin in fines: D[f"{nom}, sale {fin // 60:02d}:{fin % 60:02d}"] = (*w(a, b), b - M0, fin - M0)
        for nom, k in (("ayer", 1), ("5 sesiones", 5), ("20 sesiones", 20)):
            A, L = P.prev(P.dH, k, np.nanmax), P.prev(P.dL, k, np.nanmin)
            for n, fin in ((-355, 120), (120, 500)): D[f"{nom}, desde {'18:05' if n < 0 else '02:00'}"] = (A, L, n - M0, fin - M0)
    return D


def ops(P, f, j, lado, fin, st=np.nan, ob=np.nan, estira=0., sigue=0, tarde=0):
    v = lambda x: np.broadcast_to(np.asarray(x, float), len(f)).copy(); r = salir(P.O, P.H, P.L, P.C, P.u, f, j + 1 + tarde, np.asarray(lado, np.int64), fin, v(st), v(ob), float(estira), int(sigue)); ok = np.isfinite(r[:, 0])
    T = pd.DataFrame(dict(sym=P.sym, fila=f, fecha=P.ses[f], j=j, lado=lado, bruto=r[:, 0], ent=r[:, 1], sal=r[:, 2], pe=r[:, 3])); T["costo"] = np.nan; T.loc[ok, "costo"] = P.costo(r[ok, 1] + M0, r[ok, 2] + M0) / P.u[f[ok]]; T["neto"] = T.bruto - T.costo; return T


def res(T, nom, fam):
    T = T[np.isfinite(T.neto)]; d = T.groupby("fecha")[["bruto", "neto"]].mean(); t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 20 else np.nan; y = d.index // 10000; im, pa = d.neto[y % 2 == 1], d.neto[y % 2 == 0]
    return dict(familia=fam, var=nom, ops=len(T), dias=len(d), bruto=d.bruto.mean(), t_b=t(d.bruto), neto=d.neto.mean(), t_n=t(d.neto), impar=im.mean(), t_i=t(im), par=pa.mean(), t_p=t(pa), de20=d.neto[y >= 2020].mean(), **{s: T.neto[T.sym == s].mean() for s in T.sym.unique()})


def reglas(Ps):
    """{nombre: (función que da operaciones con las opciones de salida)}"""
    R = {}
    def pon(nom, g, fin, st):
        L = [(P, *g(P)) for P in Ps]; R[nom] = lambda L=L, fin=fin, st=st, **k: pd.concat([ops(P, f, j, l, fin, **{"st": st, **k}) for P, f, j, l in L], ignore_index=True)
    for k in (.2, .3): pon(f"REAPERTURA {k}", lambda P, k=k: golpe(P, k), 480, np.nan)
    pon("MADRUGADA a 08:20", lambda P: madrugada(P) if P.sym == "GC" else (np.zeros(0, int),) * 3, 860, .5)
    for nom in niveles(Ps[0]):
        for ci in (False, True):
            for s, sn in ((1, "a favor"), (-1, "en contra")):
                def g(P, nom=nom, ci=ci, s=s):
                    A, L, n, fin = niveles(P)[nom]; r = cruces(P.H, P.L, P.C, A, L, n, fin - 15, ci); f = np.flatnonzero((r[:, 0] != 0) & P.ok); return f, r[f, 1], s * r[f, 0]
                pon(f"RUPTURA {nom}, {'cierra' if ci else 'toca'}, {sn}", g, niveles(Ps[0])[nom][3], .5)
    return R


def filtros(Ps, T, otros, cual):
    """Condiciones conocidas al entrar, por operación. Los cortes forzados se sacan de las operaciones que se pasan."""
    C, P = {}, {p.sym: p for p in Ps}; rng = np.random.default_rng(5); n = len(T); por = lambda f: np.concatenate([np.atleast_1d(f(P[s], g)) for s, g in T.groupby("sym", sort=False)]); idx = np.concatenate([g.index for _, g in T.groupby("sym", sort=False)]); inv = np.argsort(idx); X = lambda f: por(f)[inv]
    def corta(nom, v, dos=True):
        w = v + rng.random(n) * 1e-9; a, c, b = np.nanquantile(w, [1 / 3, .5, 2 / 3]); f = np.isfinite(v); C[f"{nom}: 33 bajo"] = f & (w <= a); C[f"{nom}: 33 medio"] = f & (w > a) & (w <= b); C[f"{nom}: 33 alto"] = f & (w > b)
        if dos: C[f"{nom}: 50 bajo"] = f & (w <= c); C[f"{nom}: 50 alto"] = f & (w > c)
    for k in (2, 4, 8):
        for lim in (.25, .5):
            q = np.vstack([picos(P[s].h15, P[s].l15, P[s].u, P[s].cad, g.fila.to_numpy(), np.nan_to_num(g.ent.to_numpy()), g.pe.to_numpy(), g.lado.to_numpy(), k, lim) for s, g in T.groupby("sym", sort=False)])[inv]
            for w, wn in ((0, "hacia el stop"), (1, "hacia adelante")):
                for c, cn in ((0, "suma"), (2, "cuantos")): corta(f"picos {wn} {cn} k{k} {lim}", q[:, 5 * w + c])
                if k == 2: corta(f"velas {wn} {lim}", q[:, 5 * w + 3])
    lado = T.lado.to_numpy(); ay = lambda p, x: np.r_[np.nan, x[:-1]]; ret = {s: {k: np.where(np.arange(len(p.cl)) > k, (np.r_[np.nan, p.cl[:-1]] - np.r_[np.full(k + 1, np.nan), p.cl[:-k - 1]]) / p.u, np.nan) for k in (1, 5, 20)} for s, p in P.items()}
    corta("rango de ayer", X(lambda p, g: (ay(p, p.dH - p.dL) / p.u)[g.fila])); corta("minuto de entrada", T.ent.to_numpy(float))
    corta("volumen del golpe", X(lambda p, g: np.array([np.nansum(p.V[i, max(0, j - 4):j + 1]) / (np.nanmean(p.V[max(0, i - 20):i, :120]) * 5 + 1e-9) for i, j in zip(g.fila, g.j)])))
    corta("velocidad de 5 min", X(lambda p, g: np.array([abs(p.F[i, j] - p.F[i, max(0, j - 5)]) / p.u[i] for i, j in zip(g.fila, g.j)])))
    corta("costo", T.costo.to_numpy()); 
    for k in (1, 5, 20): v = X(lambda p, g: ret[p.sym][k][g.fila]) * lado; corta(f"movimiento de {k} sesiones a favor", v)
    if len(P) > 1:
        for k in (5, 20):
            tab = pd.DataFrame({s: pd.Series(ret[s][k], index=P[s].ses) for s in P}).rank(axis=1); full = tab.notna().sum(axis=1) == len(P); z = np.array([tab.at[d, s] if full.get(d, False) else np.nan for d, s in zip(T.fecha, T.sym)])
            for a, an in ((1, "el más débil"), (len(P), "el más fuerte")):
                for g, gn in ((1, "comprar"), (-1, "vender")): C[f"{an} de {k} sesiones, {gn}"] = (z == a) & (lado == g)
    for s, (p, sg) in otros.items():
        pos = {d: i for i, d in enumerate(p.ses)}; v = np.array([sg * l * (p.F[pos[d], max(0, j)] - p.F[pos[d], 6]) / p.u[pos[d]] if d in pos else np.nan for d, j, l in zip(T.fecha, T.j, lado)]); corta(f"{s} en la ventana, a favor", v)
    wd = pd.to_datetime(T.fecha.astype(str)).dt.dayofweek.to_numpy()
    for i, x in enumerate(("lunes", "martes", "miércoles", "jueves", "viernes")): C[f"sesión del {x}"] = wd == i
    C["comprar"] = lado == 1; C["vender"] = lado == -1; return C


def azar(T, C, rng, vueltas=300):
    """z de cada filtro contra sacar al azar la misma cantidad dentro del metal; y el máximo |z| que da el azar sobre toda la lista."""
    ok = np.isfinite(T.neto.to_numpy()); r = T.neto.to_numpy()[ok]; s = T.sym.to_numpy()[ok]; r = r - pd.Series(r).groupby(s).transform("mean").to_numpy(); N = [k for k, q in C.items() if (q & ok).sum() >= 40]
    if not N: return {}, np.nan
    A = np.stack([C[k][ok] for k in N]).astype(float); k = A.sum(1); esc = r.std() * np.sqrt(k * (1 - k / len(r))) + 1e-12; z = A @ r / esc; mx = []
    for _ in range(vueltas):
        q = r.copy()
        for u in np.unique(s): w = np.flatnonzero(s == u); q[w] = r[w[rng.permutation(len(w))]]
        mx.append(np.abs(A @ q / esc).max())
    return dict(zip(N, z)), float(np.median(mx)), float(np.quantile(mx, .95))


if __name__ == "__main__":
    import time
    d, sal = Path(sys.argv[1]), Path(sys.argv[2]); t0 = time.time(); Ps = [futuro(s, d) for s in FUT]; rng = np.random.default_rng(3); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    otros = {n: (futuro_x, sg) for n, futuro_x, sg in [(a, Panel(s, *(lambda M: (M.O, M.H, M.L, M.C, M.V, M.u, M.ses, M.ok, M.cont))(B.Mkt(s, d)), None), g) for a, s, g in (("euro", "6E", 1), ("bolsa", "ES", 1), ("bonos", "ZN", 1))]}
    R = reglas(Ps); S = []
    for nom, g in R.items():
        S.append(res(g(), nom, "regla")); x = res(g(tarde=1), nom, "regla"); S[-1]["neto_1min"] = x["neto"]
    A = pd.DataFrame(S); print("reglas", len(A), round(time.time() - t0)); print(A.drop(columns="familia").round(3).to_string(index=False)); E = []
    elige = ["REAPERTURA 0.2", "REAPERTURA 0.3", "MADRUGADA a 08:20"] + A[A["var"].str.startswith("RUPTURA")].sort_values("t_i", ascending=False)["var"].head(3).tolist()
    for nom in elige:
        g = R[nom]; T = g(); b = np.vstack([picos(p.h15, p.l15, p.u, p.cad, q.fila.to_numpy(), np.nan_to_num(q.ent.to_numpy()), q.pe.to_numpy(), q.lado.to_numpy(), 4, .5) for p in Ps for q in [T[T.sym == p.sym]] if len(q)])
        for v, kw in (("estirón 0,1", dict(estira=.1)), ("estirón 0,2", dict(estira=.2)), ("estirón 0,3", dict(estira=.3)), ("sigue picos k2", dict(sigue=2)), ("sigue picos k4", dict(sigue=4)), ("stop 0,3", dict(st=.3)), ("stop 0,8", dict(st=.8)), ("objetivo 0,3", dict(ob=.3)), ("objetivo 0,6", dict(ob=.6))): S.append(res(g(**kw), f"{nom} | {v}", "salida"))
        for v, col in (("cobra en el pico previo", 9), ("stop detrás del pico", 4)):
            X = []; i = 0
            for p in Ps:
                q = T[T.sym == p.sym]; z = b[i:i + len(q), col]; i += len(q)
                if len(q): z = np.where(z >= .08, z, np.nan) if col == 9 else np.where((z > .1) & (z < 1), z + .03, .5); X.append(ops(p, q.fila.to_numpy(), q.j.to_numpy(), q.lado.to_numpy(), {"REAP": 480, "MADR": 860}.get(nom[:4], niveles(Ps[0])[nom[8:].rsplit(", ", 2)[0]][3] if nom[:4] == "RUPT" else 0), **({"ob": z} if col == 9 else {"st": z})))
            S.append(res(pd.concat(X), f"{nom} | {v}", "salida"))
        C = filtros(Ps, T, otros, nom); im = (T.fecha // 10000 % 2 == 1).to_numpy(); zz, md, p95 = azar(T, C, rng); zi, _, _ = azar(T[im].reset_index(drop=True), {k: q[im] for k, q in C.items()}, rng, 1); zp, _, _ = azar(T[~im].reset_index(drop=True), {k: q[~im] for k, q in C.items()}, rng, 1); print(f"\n== {nom}: {len(C)} filtros; |z| máximo por azar: mediana {md:.2f}, 95% {p95:.2f}")
        for k in zz: E.append(dict(**res(T[C[k]], f"{nom} | {k}", "filtro"), z=zz[k], z_i=zi.get(k, np.nan), z_p=zp.get(k, np.nan), azar95=p95))
        X = pd.DataFrame(E); X = X[X["var"].str.startswith(nom + " |")]; print(X.reindex(X.z.abs().sort_values(ascending=False).index)[["var", "ops", "bruto", "neto", "t_n", "impar", "par", "de20", "z", "z_i", "z_p"]].head(14).round(3).to_string(index=False))
        w = X.dropna(subset=["z_i", "z_p"]); print("relación entre años impares y pares de los z:", round(np.corrcoef(w.z_i, w.z_p)[0, 1], 2))
    Z = pd.concat([pd.DataFrame(S), pd.DataFrame(E)]); Z.round(4).to_csv(sal, index=False); print("\n== salidas"); print(Z[Z.familia == "salida"][["var", "ops", "bruto", "neto", "t_n", "impar", "par", "de20"]].round(3).to_string(index=False)); print("variantes", len(Z), "seg", round(time.time() - t0))
