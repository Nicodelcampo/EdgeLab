"""Zonas LuxAlgo (OG/VI/FVG) y aglomeraciones HFT: toques a profundidad parametrizable, controles y resultados en ATR diario previo.
Todo lo que se decide usa sólo velas <= la de conocimiento; toques y salidas sólo velas posteriores."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
sys.path[:0] = ["E:/EdgeLab-sistema", "E:/EdgeLab-turnos/flujo_20261222/indicadores"]
from mtf import resample
from edgelab.research.lux_imb_series import detect_series

MIN = 60_000_000_000
PROF = (0.0, 0.125, 0.25, 0.5, 0.75)
TFS = (1, 5, 15, 60)
FAM = {0: "OG", 1: "VI", 2: "FVG"}
MET = ("r15", "r30", "r60", "rC", "mfe", "mae", "x1R", "x2R", "xATR")


def detectar(b, geometria="body"):
    """OG/VI (con paridad) + FVG sobre velas `b`. Devuelve arrays i (vela que la hace conocida), fam, d, top, bot."""
    z = detect_series(b["o"], b["h"], b["l"], b["c"], og_geometry=geometria)
    i, f, d, top, bot = z["i_prev"] + 1, z["family"], z["direction"], z["top"], z["bottom"]
    h, l, c, o = b["h"], b["l"], b["c"], b["o"]
    n = len(c)
    og = np.zeros(n, bool); og[1:] = (l[1:] > h[:-1]) | (h[1:] < l[:-1])
    for s in (1, -1):
        m = np.zeros(n, bool)
        if s > 0: m[2:] = (l[2:] > h[:-2]) & (c[1:-1] > h[:-2])
        else:     m[2:] = (h[2:] < l[:-2]) & (c[1:-1] < l[:-2])
        m[1:] &= ~(og[1:] | og[:-1])
        k = np.flatnonzero(m)
        i = np.r_[i, k]; f = np.r_[f, np.full(len(k), 2)]; d = np.r_[d, np.full(len(k), s)]
        top = np.r_[top, l[k] if s > 0 else l[k - 2]]; bot = np.r_[bot, h[k - 2] if s > 0 else h[k]]
    # sólo zonas formadas dentro de una misma sesión (sin huecos entre sesiones ni empalmes)
    back = np.where(f == 2, 2, 1)
    ok = (i >= back) & (b["session"][i] == b["session"][np.maximum(i - back, 0)]) & (top > bot)
    o_ = np.lexsort((d[ok], f[ok], i[ok]))
    return {k: a[ok][o_] for k, a in dict(i=i, fam=f, d=d, top=top, bot=bot).items()}


@njit(cache=True)
def _salida(h, l, c, j, e, d, fill, stop, tp):
    for k in range(j, e + 1):
        adv = l[k] if d > 0 else h[k]
        if d * (adv - stop) <= 0: return d * (stop - fill)
        fav = h[k] if d > 0 else l[k]
        if k > j and d * (fav - tp) >= 0: return d * (tp - fill)
    return d * (c[e] - fill)


@njit(cache=True)
def kernel(t, o, h, l, c, fin, a, d, p, prox, distal, atr, vida_ns, tick, corte):
    """Por evento: velas del 1.er y 2.º toque del nivel p (después de a) y métricas/atr. corte[j] = True si no se admite entrar."""
    n = len(a)
    J = np.full((n, 2), -1)
    R = np.full((n, 2, 9), np.nan)
    for q in range(n):
        i = a[q] + 1; s = d[q]; lim = p[q]
        if i >= len(t) or not atr[q] > 0 or not (s * (c[a[q]] - lim) > 0 or abs(lim) >= 1e8): continue
        e = fin[a[q]]; tmax = t[a[q]] + vida_ns
        armado = True
        nt = 0
        while i <= e and t[i] <= tmax and nt < 2:
            ext = l[i] if s > 0 else h[i]
            if armado:
                if s * (ext - lim) <= 0:
                    armado = False
                    j = i
                    if not corte[j]:
                        J[q, nt] = j
                        fill = o[j] if s * (o[j] - lim) < 0 else lim
                        A = atr[q]
                        for m, H in enumerate((15, 30, 60)):
                            k = np.searchsorted(t, t[j] + H * 60_000_000_000, side="right") - 1
                            k = max(j, min(k, e))
                            R[q, nt, m] = s * (c[k] - fill) / A
                        R[q, nt, 3] = s * (c[e] - fill) / A
                        k60 = max(j, min(np.searchsorted(t, t[j] + 3600_000_000_000, side="right") - 1, e))
                        mfe = 0.0; mae = 0.0
                        for k in range(j, k60 + 1):
                            fav = h[k] if s > 0 else l[k]
                            adv = l[k] if s > 0 else h[k]
                            if k > j: mfe = max(mfe, s * (fav - fill))
                            mae = max(mae, -s * (adv - fill))
                        R[q, nt, 4] = mfe / A; R[q, nt, 5] = mae / A
                        stop = distal[q] - s * tick
                        risk = s * (fill - stop)
                        if risk > 0:
                            R[q, nt, 6] = _salida(h, l, c, j, e, s, fill, stop, fill + s * risk) / A
                            R[q, nt, 7] = _salida(h, l, c, j, e, s, fill, stop, fill + s * 2 * risk) / A
                        R[q, nt, 8] = _salida(h, l, c, j, e, s, fill, fill - s * 0.1 * A, fill + s * 0.1 * A) / A
                    nt += 1
            else:
                otro = l[i] if s > 0 else h[i]
                if s * (otro - prox[q]) > 0: armado = True
            i += 1
    return J, R


def fin_sesion(ses, minuto):
    """Para cada vela: índice de la última vela operable de su sesión (antes de las 16:40 NY); corte = no entrar (16:00-18:00)."""
    n = len(ses); ok = (minuto < 16 * 60 + 40) | (minuto >= 17 * 60)
    last = pd.Series(np.where(ok, np.arange(n), -1)).groupby(ses).transform("max").to_numpy()
    return last.astype(np.int64), (minuto >= 16 * 60) & (minuto < 18 * 60)


def otro_dia(dias, ini, fin_d, minuto_sesion, a, rng, ventana=20):
    """Índice de la vela a la misma hora en otra sesión cercana (+-ventana sesiones) del mismo conjunto; -1 si no hay."""
    nd = len(dias)
    di = np.searchsorted(ini, a, "right") - 1
    off = rng.integers(1, ventana + 1, len(a)) * rng.choice([-1, 1], len(a))
    dj = di + off
    dj = np.where((dj < 0) | (dj >= nd), di - off, dj)
    dj = np.clip(dj, 0, nd - 1)
    ms = minuto_sesion
    glob = np.repeat(np.arange(nd), fin_d - ini) * 2000 + ms
    k = np.searchsorted(glob, dj * 2000 + ms[a])
    k = np.minimum(k, len(ms) - 1)
    ok = (dj != di) & (np.abs(glob[k] - (dj * 2000 + ms[a])) <= 15)
    return np.where(ok, k, -1)


class Serie:
    """Velas base (t = apertura en ns, hora NY) con ATR diario previo por vela."""
    def __init__(self, t, o, h, l, c, ses, minuto, atr, paso_ns=MIN):
        self.t, self.o, self.h, self.l, self.c, self.ses, self.atr = t, o, h, l, c, ses, atr
        self.paso = paso_ns
        self.fin, self.corte = fin_sesion(ses, minuto)
        u, ini = np.unique(ses, return_index=True)
        self.dias, self.ini, self.fin_d = u, ini, np.r_[ini[1:], len(ses)]
        self.ms = (minuto - 17 * 60) % 1440          # minuto desde las 17:00 NY

    def run(self, a, d, p, prox, distal, vida_ns, tick, atr=None):
        a = np.asarray(a, np.int64)
        return kernel(self.t, self.o, self.h, self.l, self.c, self.fin, a, np.asarray(d, np.int64), np.asarray(p, float),
                      np.asarray(prox, float), np.asarray(distal, float), self.atr[a] if atr is None else atr, int(vida_ns), tick, self.corte)


def evaluar(S, a, d, top, bot, profs, vida_ns, tick, seed=1):
    """Zonas (conocidas en `a`, lado d: +1 soporte) -> DataFrame largo de toques reales (R), desplazados (D), otro día (O) y hora (H)."""
    rng = np.random.default_rng(seed)
    a = np.asarray(a, np.int64); d = np.asarray(d, np.int64)
    top, bot = np.asarray(top, float), np.asarray(bot, float)
    h = top - bot; A = S.atr[a]; prox = np.where(d > 0, top, bot); distal = np.where(d > 0, bot, top)
    b = otro_dia(S.dias, S.ini, S.fin_d, S.ms, a, rng)
    bb = np.maximum(b, 0); Ab = S.atr[bb]
    out = []

    def add(grupo, J, R, src, prof, minuto_a):
        for nt in (0, 1):
            m = J[:, nt] >= 0
            if not m.any(): continue
            df = pd.DataFrame(R[m, nt], columns=MET)
            df["grupo"] = grupo; df["prof"] = prof; df["toque"] = nt + 1; df["ev"] = src[m]
            df["edad"] = (S.t[J[m, nt]] - S.t[minuto_a[m]]) / MIN
            df["dia"] = S.ses[J[m, nt]]
            df["atrx"] = S.atr[J[m, nt]]
            out.append(df)
    ev = np.arange(len(a))
    for prof in profs:
        p = prox - d * prof * h
        J, R = S.run(a, d, p, prox, distal, vida_ns, tick)
        add("R", J, R, ev, prof, a)
        # desplazado: mismo ancho, otra altura; un par simétrico (más cerca y más lejos del precio)
        room = d * (S.c[a] - p)
        with np.errstate(invalid="ignore"):
            delta = np.minimum(rng.uniform(.5, 1.5, len(a)) * np.fmax(h, .05 * A), .9 * room)
        for s in (1, -1):
            ds = np.where(delta > 0, s * d * delta, np.nan)
            J2, R2 = S.run(a, d, p + ds, prox + ds, distal + ds, vida_ns, tick)
            add("D", J2, R2, ev, prof, a)
        # otro día, igual distancia en ATR
        with np.errstate(invalid="ignore", divide="ignore"):
            esc = Ab / A
            po = S.c[bb] - d * room * esc
        hh = h * esc
        po = np.where((b >= 0) & np.isfinite(po), po, np.nan)
        J3, R3 = S.run(bb, d, po, po + d * prof * hh, po - d * (1 - prof) * hh, vida_ns, tick)
        add("O", J3, R3, ev, prof, bb)
        # misma hora del toque real y mismo lado, otro día, a mercado
        j = J[:, 0]; m = j > 0
        if m.any():
            k = otro_dia(S.dias, S.ini, S.fin_d, S.ms, j[m] - 1, rng)
            kk = np.maximum(k, 0)
            px = np.where(k >= 0, S.o[np.minimum(kk + 1, len(S.o) - 1)], np.nan)
            # nivel "siempre tocado" (|p - c| enorme): entra a la apertura de la vela siguiente
            lim = np.where(k >= 0, d[m] * 1e9, np.nan)
            J4, R4 = S.run(kk, d[m], lim, prox[m], px - d[m] * np.fmax(h[m], tick) * S.atr[kk] / A[m], vida_ns, tick)
            J4[:, 1] = -1
            add("H", J4, R4, ev[m], prof, kk)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def lux(S, tfs=TFS, profs=PROF, vida_min=500, tick=0.25, geometria="body", seed=1):
    """(eventos, toques) de zonas Lux detectadas en cada marco sobre la serie base M1."""
    base = dict(end_ns=S.t + MIN, o=S.o, h=S.h, l=S.l, c=S.c, v=np.zeros(len(S.t)), session=S.ses)
    ev, tq = [], []
    for tf in tfs:
        b = resample(base, tf)
        z = detectar(b, geometria)
        a = b["known_idx"][z["i"]]; d = z["d"]
        ok = np.isfinite(S.atr[a]) & (S.ses[a] == b["session"][z["i"]])
        a, d, top, bot, fam = a[ok], d[ok], z["top"][ok], z["bot"][ok], z["fam"][ok]
        A = S.atr[a]
        pre = np.maximum(a - 2 * tf, 0); pre60 = np.maximum(pre - 60, 0)
        tend = np.sign(S.c[pre] - S.c[pre60]) * d
        lo30 = pd.Series(S.l).rolling(30, min_periods=1).min().to_numpy(); hi30 = pd.Series(S.h).rolling(30, min_periods=1).max().to_numpy()
        imp = np.where(d > 0, S.c[a] - lo30[a], hi30[a] - S.c[a]) / A
        e = pd.DataFrame(dict(tf=tf, fam=fam, d=d, a=a, top=top, bot=bot, ancho=(top - bot) / A, tend=tend, imp=imp, dia=S.ses[a]))
        t = evaluar(S, a, d, top, bot, profs, vida_min * MIN, tick, seed=seed + tf)
        n0 = sum(len(x) for x in ev)
        if len(t): t["ev"] += n0; tq.append(t)
        ev.append(e)
    return pd.concat(ev, ignore_index=True), pd.concat(tq, ignore_index=True)


def sumas(T, claves):
    """Sumas por día (para SE agrupado por fecha): claves + grupo + dia -> n y sumas de cada métrica (y de su neto/atr)."""
    v = list(MET)
    g = T.groupby(claves + ["grupo", "dia"], observed=True, sort=False)
    s = g[v + ["costo"]].sum(min_count=1)
    nn = g[v].count().add_prefix("n_")
    return pd.concat([s, nn], axis=1).reset_index()


def resumen(D, claves, met, neto=False):
    """D = sumas por día. Media de reales, de cada control y diferencia real-control con t agrupado por día."""
    filas = []
    for key, g in D.groupby(claves, observed=True):
        fila = dict(zip(claves, key if isinstance(key, tuple) else (key,)))
        infl = {}
        for gr, gg in g.groupby("grupo"):
            x = gg.groupby("dia")[[met, "n_" + met]].sum()
            N = x["n_" + met].sum()
            if N < 30: continue
            mu = x[met].sum() / N
            infl[gr] = (x[met] - mu * x["n_" + met]) / N
            fila["n_" + gr] = int(N); fila["m_" + gr] = mu
            if neto:
                y = gg["costo"].sum() / gg["n_r15"].sum(); fila["neto_" + gr] = mu - y
        if "R" not in infl: continue
        fila["t_R"] = fila["m_R"] / np.sqrt((infl["R"] ** 2).sum())
        for gr in "DOH":
            if gr in infl:
                u = infl["R"].sub(infl[gr], fill_value=0)
                fila["dif_" + gr] = fila["m_R"] - fila["m_" + gr]; fila["t_" + gr] = fila["dif_" + gr] / np.sqrt((u ** 2).sum())
        filas.append(fila)
    return pd.DataFrame(filas)
