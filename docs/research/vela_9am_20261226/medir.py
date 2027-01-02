"""«9AM CR Model» (barrida del extremo de la vela 08:00-09:00 NY y vuelta) en ES, NQ, YM, RTY y EMD, sólo DESC. Uso: medir.py MATRICES SALIDA.pkl

Entradas: D cierre M1 de vuelta en el rango; A cierre sobre el máximo de la última vela contraria; B límite en la apertura de esa vela después de A; C cierre que invierte un hueco M1.
Stop detrás del extremo de la barrida; si una vela toca stop y objetivo cuenta el stop; una operación por día, manda la primera barrida; salida a los 120 minutos."""
# K68: ajusta — matrices de momentum_con_motivo_20261226/base.py; la sesión del empalme y la siguiente no se operan.
import itertools, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "momentum_con_motivo_20261226"))
import base as B
MERC = (*B.INDICES, "EMD"); M0 = B.M0


@njit(cache=True)
def simular(O, H, L, C, u, ok, a, ventana, ent, obj, tope, fuera, inv):
    """a = inicio de la vela rango (columna); ent 0 D, 1 A, 2 B, 3 C; obj 0 extremo opuesto, 1 mitad, >1 múltiplo de R; inv: sigue la ruptura en lugar de volver."""
    S = []
    for i in range(len(u)):
        if not ok[i]: continue
        hi = -1e18; lo = 1e18; n = 0
        for j in range(a, a + 60):
            if H[i, j] == H[i, j]: hi = max(hi, H[i, j]); lo = min(lo, L[i, j]); n += 1
        if n < 45 or hi <= lo: continue
        b = a + 60; g = 0.0; js = -1
        for j in range(b, b + ventana):
            if not H[i, j] == H[i, j]: continue
            up, dn = H[i, j] > hi, L[i, j] < lo
            if up and dn: break
            if up or dn: g = -1.0 if up else 1.0; js = j; break
        if g == 0: continue
        if inv:                                                       # control: sigue la ruptura, stop en la mitad del rango
            e = js + 1
            if not O[i, e] == O[i, e]: continue
            g = -g; pe = O[i, e]; st = (hi + lo) / 2; ex = st
        else:
            ex = L[i, js] if g > 0 else H[i, js]; vh = vo = np.nan; e = -1; pe = st = np.nan; z = np.nan
            for j in range(max(b - 30, a), js + 1):                       # última vela contraria antes y durante la barrida
                if O[i, j] == O[i, j] and g * (C[i, j] - O[i, j]) < 0: vh = H[i, j] if g > 0 else L[i, j]; vo = O[i, j]
            lim = np.nan; vence = -1
            for j in range(js, min(js + fuera, b + ventana)):
                if not C[i, j] == C[i, j]: continue
                if lim == lim:
                    if j > vence or g * ((L[i, j] if g > 0 else H[i, j]) - ex) < 0: break
                    if g * ((L[i, j] if g > 0 else H[i, j]) - lim) <= 0: pe = min(O[i, j], lim) if g > 0 else max(O[i, j], lim); e = j; break
                    continue
                x = L[i, j] if g > 0 else H[i, j]; ex = min(ex, x) if g > 0 else max(ex, x); listo = False
                if ent == 0: listo = C[i, j] > lo if g > 0 else C[i, j] < hi
                elif ent <= 2: listo = vh == vh and g * (C[i, j] - vh) > 0
                else:
                    if g > 0 and L[i, j - 2] > H[i, j]: z = L[i, j - 2]
                    if g < 0 and H[i, j - 2] < L[i, j]: z = H[i, j - 2]
                    listo = z == z and g * (C[i, j] - z) > 0
                if listo and ent != 2:
                    e = j + 1; pe = O[i, e]
                    if not pe == pe: e = -1
                    break
                if listo: lim = vo; vence = j + 30; continue
                if g * (C[i, j] - O[i, j]) < 0: vh = H[i, j] if g > 0 else L[i, j]; vo = O[i, j]
            if e < 0: continue
            st = ex - g * 0.01 * u[i]
        r = g * (pe - st)
        if r <= 0.005 * u[i]: continue
        tp = (hi if g > 0 else lo) if obj == 0 else (hi + lo) / 2 if obj == 1 else pe + g * obj * r
        if g * (tp - pe) <= 0: continue
        px = np.nan; jx = -1
        for j in range(e, min(e + tope, O.shape[1])):
            if not O[i, j] == O[i, j]: continue
            if g * ((L[i, j] if g > 0 else H[i, j]) - st) <= 0: px = st if j == e or g * (O[i, j] - st) > 0 else O[i, j]; jx = j; break
            if (j > e or ent != 2) and g * ((H[i, j] if g > 0 else L[i, j]) - tp) >= 0: px = tp; jx = j; break
            px = C[i, j]; jx = j
        S.append((i, e, jx, g, pe, px, r, hi - lo, ex, g * (tp - pe) / r))
    return S


def nivel_mayor(M, T):
    """La barrida también tomó el extremo de ayer o el de la noche, o cayó dentro de un hueco H1 a favor de las últimas 48 horas."""
    hi, lo = M.rango(M0, B.m("16:59")); hn, ln = M.rango(M0, 480); i = T.i.to_numpy(); g = T.lado.to_numpy(); ex = T.ex.to_numpy(); ay = np.where(g > 0, M.ayer(lo)[i], M.ayer(hi)[i]); no = np.where(g > 0, ln[i], hn[i]); q = (g * (ex - ay) < 0) & (g * (T.pe - ay) > 0) | (g * (ex - no) <= 0)
    n, k = M.H.shape[0], 23; Hh = np.full((n, k), np.nan); Lh = Hh.copy()
    for z in range(k): a, b = M.rango(M0 + 60 * z, M0 + 60 * z + 60); Hh[:, z], Lh[:, z] = a, b
    fh, fl = Hh.ravel(), Lh.ravel(); dentro = np.zeros(len(T), bool)
    for r, (d, s, e) in enumerate(zip(i, g, ex)):
        f = d * k + 14                                                # última vela H1 cerrada antes de las 08:00
        for w in range(max(2, f - 46), f):
            z1, z2 = (fh[w - 2], fl[w]) if s > 0 else (fh[w], fl[w - 2])
            if z2 > z1 and z1 <= e <= z2: dentro[r] = True; break
    return q | dentro


def una(x):
    s, d = x; M = B.Mkt(s, Path(d)); X = [np.asarray(getattr(M, k), np.float64) for k in "OHLC"]; c = M.p(960); m20 = M.ayer(c) - M.ventana(c, 20, "mean"); L = []
    for hora, ent, obj, inv in [*itertools.product((420, 480, 540), range(4), (0.0, 1.0, 2.0, 3.0), (False,)), *((h, 0, 0.0 + 3.0, True) for h in (420, 480, 540))]:
        S = simular(*X, M.u, M.ok, hora - M0, 120, ent, obj, 120, 30, inv)
        if not S: continue
        T = pd.DataFrame(S, columns=["i", "e", "jx", "lado", "pe", "px", "r", "rango", "ex", "rr"]); T = T.assign(sym=s, fecha=M.ses[T.i], hora=hora, ent="DABC"[ent], obj=obj, inv=inv, u=M.u[T.i]); k, _ = B.costo(s, T.e.to_numpy() + M0, T.jx.to_numpy() + M0)
        T["bruto"] = T.lado * (T.px - T.pe) / T.r; T["costo"] = k / T.r; T["hoy_pts"] = k / T.u
        T["nivel"] = nivel_mayor(M, T) if hora == 480 and not inv else False; T["sesgo"] = T.lado * m20[T.i] > 0; L.append(T)
    return pd.concat(L)


def res(T):
    n = T.bruto - T.costo; f = T.fecha; return pd.Series(dict(n=len(T), acierto=(T.bruto > 0).mean(), rr=T.rr.median(), bruto=T.bruto.mean(), t_b=B.t_dia(T.bruto, f), costo=T.costo.mean(), neto=n.mean(), t_n=B.t_dia(n, f), de20=n[f > 20200000].mean(), t_20=B.t_dia(n[f > 20200000], f[f > 20200000]), b_atr=(T.bruto * T.r / T.u).mean()))


if __name__ == "__main__":
    with Pool(4) as p: T = pd.concat(p.map(una, [(s, sys.argv[1]) for s in MERC], chunksize=1), ignore_index=True)
    T.to_pickle(sys.argv[2]); pd.set_option("display.width", 220); f = dict(float_format="%.3f"); Q = T[(T.sym == "NQ") & (T.hora == 480) & ~T.inv]
    print("NQ, vela 08-09, objetivo: 0 extremo opuesto, 1 mitad, 2R, 3R"); print(Q.groupby(["ent", "obj"]).apply(res).to_string(**f)); print("\nLos cinco índices"); print(T[(T.hora == 480) & ~T.inv].groupby(["ent", "obj"]).apply(res).to_string(**f))
    q = T[(T.obj == 0) & ~T.inv]; print("\nOtra hora (extremo opuesto)"); print(pd.concat({k: d.groupby(["ent", "hora"]).apply(res) for k, d in (("NQ", q[q.sym == "NQ"]), ("todos", q))}).to_string(**f))
    print("\nNivel mayor y sesgo, vela 08-09, extremo opuesto"); q = q[q.hora == 480]
    for nom in ("nivel", "sesgo"): print(pd.concat({k: d.groupby(["ent", nom]).apply(res) for k, d in (("NQ", q[q.sym == "NQ"]), ("todos", q))}).to_string(**f))
    q2 = q[q.nivel & q.sesgo]; print("con las dos"); print(pd.concat({k: d.groupby("ent").apply(res) for k, d in (("NQ", q2[q2.sym == "NQ"]), ("todos", q2))}).to_string(**f)); print("\nSeguir la ruptura en lugar de volver"); print(T[T.inv].groupby(["sym", "hora"]).apply(res).to_string(**f))
