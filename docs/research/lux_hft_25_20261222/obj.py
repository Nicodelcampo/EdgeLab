"""El 25 % como OBJETIVO. Motor común: entradas E1-E4 hacia una zona viva, salidas límite, controles C1-C3. Sólo DESC."""
import numpy as np, pandas as pd
from numba import njit

FRAC_O1 = np.array([0.0, 0.125, 0.25, 0.5, 1.0])
FRAC_O2 = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
ENTRADAS = ("E1", "E2_025", "E2_050", "E3_025", "E3_050", "E4")
STOPS = ("x1", "x05", "ext", "sin")
OBJ = ("t0", "t12", "t25", "t50", "t100")

@njit(cache=True)
def primer_toque(h, l, a, d, prox, vida, finses):
    """Primera vela > a que alcanza el borde (o fin de vida/sesión, exclusivo)."""
    out = np.empty(len(a), np.int64)
    for q in range(len(a)):
        i = a[q] + 1; e = min(a[q] + vida, finses[a[q]])
        while i <= e:
            if (d[q] > 0 and l[i] <= prox[q]) or (d[q] < 0 and h[i] >= prox[q]): break
            i += 1
        out[q] = i
    return out

@njit(cache=True)
def mas_cercana(n, a, d, prox, tt):
    """Por vela: borde más alto de los soportes vivos sin tocar y más bajo de las resistencias."""
    sop = np.full(n, -np.inf); res = np.full(n, np.inf)
    for q in range(len(a)):
        for i in range(a[q], min(tt[q], n)):
            if d[q] > 0: sop[i] = max(sop[i], prox[q])
            else: res[i] = min(res[i], prox[q])
    return sop, res

@njit(cache=True)
def entradas(o, h, l, c, min5, a, d, prox, tt, atr):
    """Vela de entrada para E1, E2(.25,.5), E3(.25,.5). -1 si no hay."""
    n = len(c); out = np.full((len(a), 5), -1)
    for q in range(len(a)):
        s = d[q]; P = prox[q]; A = atr[q]
        if not A > 0: continue
        if s * (c[a[q]] - P) > 0 and a[q] + 1 < n: out[q, 0] = a[q] + 1
        lejos = 0.0
        for i in range(a[q] + 1, min(tt[q], n - 1)):
            lejos = max(lejos, s * ((h[i] if s > 0 else l[i]) - P))
            if not min5[i] or i - 19 <= 0: continue
            giro = s * (c[i] - o[i - 4]) < 0
            if not giro: continue
            ext3 = np.min(l[i - 19:i - 4]) if s > 0 else np.max(h[i - 19:i - 4])
            rompe = s * (c[i] - ext3) < 0
            for m, x in enumerate((0.25, 0.5)):
                if lejos >= x * A:
                    if out[q, 1 + m] < 0: out[q, 1 + m] = i + 1
                    if rompe and out[q, 3 + m] < 0: out[q, 3 + m] = i + 1
            if out[q, 3] >= 0 and out[q, 4] >= 0: break
    return out

@njit(cache=True)
def operar(o, h, l, c, fin, ie, s, dist, distx, tick):
    """Desde la apertura de ie, lado s. dist[q,k] distancia al objetivo k; distx[q] distancia del stop de extremo.
    Devuelve (n,5,4,3): bruto en puntos, llegó, minutos (velas) hasta la salida."""
    R = np.full((len(ie), 5, 4, 3), np.nan)
    for q in range(len(ie)):
        i = ie[q]
        if i < 0: continue
        e = fin[i]
        if e < i: continue
        px = o[i]; sd = s[q]
        hecho = np.zeros((5, 4), np.bool_); faltan = 0
        for k in range(5):
            if not dist[q, k] > tick * 0.5:
                for j in range(4): hecho[k, j] = True
            else: faltan += 4
        for b in range(i, e + 1):
            if faltan == 0: break
            adv = sd * ((l[b] if sd > 0 else h[b]) - px)
            fav = sd * ((h[b] if sd > 0 else l[b]) - px)
            gap = sd * (o[b] - px)
            for k in range(5):
                D = dist[q, k]
                for j in range(4):
                    if hecho[k, j]: continue
                    st = D if j == 0 else (0.5 * D if j == 1 else (distx[q] if j == 2 else 1e18))
                    st = max(st, tick)
                    if adv <= -st:
                        R[q, k, j, 0] = min(-st, gap); R[q, k, j, 1] = 0.0
                    elif fav >= D + tick * 0.999:
                        R[q, k, j, 0] = D; R[q, k, j, 1] = 1.0
                    else: continue
                    R[q, k, j, 2] = b - i + 1; hecho[k, j] = True; faltan -= 1
        for k in range(5):
            for j in range(4):
                if not hecho[k, j]:
                    R[q, k, j, 0] = sd * (c[e] - px); R[q, k, j, 1] = 0.0; R[q, k, j, 2] = e - i + 1
    return R

class Barras:
    """M1 (índice = apertura, hora NY). ses = fecha operativa; atr = ATR diario previo por vela."""
    def __init__(self, t, o, h, l, c, ses, minuto, atr):
        self.t, self.o, self.h, self.l, self.c = (np.ascontiguousarray(x) for x in (t, o, h, l, c))
        self.ses, self.m, self.atr = np.ascontiguousarray(ses), np.ascontiguousarray(minuto), np.ascontiguousarray(atr)
        n = len(ses); idx = np.arange(n)
        u, ini = np.unique(ses, return_index=True); self.dias, self.ini = u, ini
        fin_ses = np.r_[ini[1:], n] - 1
        di = np.searchsorted(u, ses); self.di = di
        self.finses = fin_ses[di]
        ok = (minuto < 15 * 60 + 55) | (minuto >= 18 * 60)        # la vela 15:54 cierra a las 15:55
        self.fin = pd.Series(np.where(ok, idx, -1)).groupby(ses).transform("max").to_numpy().astype(np.int64)
        self.puede = (minuto >= 18 * 60) | (minuto <= 15 * 60 + 50)
        self.min5 = minuto % 5 == 4
        self.ms = (minuto - 18 * 60) % 1440
        self.clave = di * 2000 + self.ms
        self.atr_dia = atr[ini]

    def otro(self, i, rng):
        """Vela a la misma hora en otra sesión con ATR entre 0,8 y 1,25 veces (+-60 sesiones); -1 si no hay."""
        nd = len(self.dias); di = self.di[i]; ms = self.ms[i]; A = self.atr[i]
        res = np.full(len(i), -1)
        for intento in range(6):
            falta = np.flatnonzero(res < 0)
            if not len(falta): break
            dj = di[falta] + rng.integers(1, 61, len(falta)) * rng.choice([-1, 1], len(falta))
            dj = np.clip(dj, 0, nd - 1)
            with np.errstate(invalid="ignore", divide="ignore"):
                r = self.atr_dia[dj] / A[falta]
            k = np.minimum(np.searchsorted(self.clave, dj * 2000 + ms[falta]), len(self.clave) - 1)
            ok = (dj != di[falta]) & (r >= .8) & (r <= 1.25) & (np.abs(self.clave[k] - (dj * 2000 + ms[falta])) <= 10)
            res[falta[ok]] = k[ok]
        return res

def correr(B, a, d, prox, width, vida, tick, fr, fracs, todas=None, falso=True, seed=5):
    """a/d/prox/width = zonas MUESTREADAS; todas = (a,d,prox,width) de todas las zonas de la fuente (E4 y C3).
    Devuelve DataFrame por operación: grupo, ent, obj, stop, dia (del evento), lado, bruto, costo, hit, mins (bruto y costo en ATR)."""
    rng = np.random.default_rng(seed)
    a = np.asarray(a, np.int64); d = np.asarray(d, np.int64); prox = np.asarray(prox, float); width = np.asarray(width, float)
    T = tuple(np.asarray(x) for x in (todas if todas is not None else (a, d, prox, width)))
    ta, td, tp, tw = T[0].astype(np.int64), T[1].astype(np.int64), T[2].astype(float), T[3].astype(float)
    ttT = primer_toque(B.h, B.l, ta, td, tp, vida, B.finses)
    out = []

    def lote(nombre, ie, zd, zp, zw, evid, dia_ev, a_, solo=None):
        """Real, C1 y C2 para un conjunto de entradas hacia zonas (zd, zp, zw)."""
        ok = (ie >= 0)
        ok[ok] = B.puede[ie[ok]] & (B.ses[ie[ok]] == B.ses[a_[ok]]) & np.isfinite(B.atr[ie[ok]])
        if not ok.any(): return None
        evid = np.arange(len(ok)) if evid is None else evid
        ie, zd, zp, zw, a_, dia_ev, evid = ie[ok], zd[ok], zp[ok], zw[ok], a_[ok], dia_ev[ok], evid[ok]
        px = B.o[ie]; s = -zd
        tgt = zp[:, None] - zd[:, None] * zw[:, None] * fracs[None, :]
        dist = s[:, None] * (tgt - px[:, None])
        dist = np.where(dist > 0, np.round(dist / tick) * tick, np.nan)
        hi = np.array([B.h[x:y].max() for x, y in zip(a_, ie)]); lo = np.array([B.l[x:y].min() for x, y in zip(a_, ie)])
        distx = np.fmax(np.where(zd > 0, hi - px, px - lo), 0) + tick
        A = B.atr[ie]
        sets = [("R", ie, s, dist, distx)]
        k = B.otro(ie, rng); esc = np.where(k >= 0, B.atr[np.maximum(k, 0)] / A, np.nan)
        sets.append(("C1", k, s, dist * esc[:, None], distx * esc))
        sets.append(("C2", ie, -s, dist, distx))
        for g, i_, s_, di_, dx_ in sets:
            if solo and g not in solo: continue
            R = operar(B.o, B.h, B.l, B.c, B.fin, i_.astype(np.int64), s_.astype(np.int64), np.asarray(di_, float), np.asarray(dx_, float), tick)
            At = B.atr[np.maximum(i_, 0)]
            m, kk, jj = np.nonzero(np.isfinite(R[..., 0]))
            out.append(pd.DataFrame(dict(grupo=g, ent=nombre, ev=evid[m].astype(np.int64), obj=kk.astype(np.int8), stop=jj.astype(np.int8), dia=dia_ev[m].astype(np.int32),
                                         lado=s_[m].astype(np.int8), bruto=(R[m, kk, jj, 0] / At[m]).astype(np.float32),
                                         costo=(fr / At[m]).astype(np.float32), hit=R[m, kk, jj, 1].astype(np.float32),
                                         mins=R[m, kk, jj, 2].astype(np.float32))))

    # zonas falsas (C3): otro día, misma distancia y ancho en ATR
    if falso:
        sop, res = mas_cercana(len(B.c), ta, td, tp, ttT)
        kf = B.otro(a, rng); okf = kf >= 0; kk = np.maximum(kf, 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            esc = B.atr[kk] / B.atr[a]
        fp = np.where(okf, B.c[kk] - d * d * (B.c[a] - prox) * d * esc, np.nan)
        fp = np.round(fp / tick) * tick; fw = np.maximum(np.round(width * esc / tick) * tick, tick)

    def c3(nombre, ie, zd, zp, zw, a_, dia_ev):
        ok = ie > 0
        i1 = np.maximum(ie - 1, 0)
        libre = np.where(zd > 0, sop[i1] < zp - zw, res[i1] > zp + zw)   # sin zona viva entre el precio y el nivel falso
        ok &= libre
        if not ok.any(): return
        antes = len(out)
        lote(nombre, np.where(ok, ie, -1), zd, zp, zw, None, dia_ev, a_, solo=("R",))
        if len(out) > antes: out[-1]["grupo"] = "C3"

    tt = primer_toque(B.h, B.l, a, d, prox, vida, B.finses)
    EN = entradas(B.o, B.h, B.l, B.c, B.min5, a, d, prox, tt, B.atr[a])
    dia = B.ses[a]
    if falso:
        ttf = primer_toque(B.h, B.l, kk, d, np.nan_to_num(fp, nan=-1.0), vida, B.finses)
        ENf = entradas(B.o, B.h, B.l, B.c, B.min5, kk, d, fp, ttf, np.where(okf, B.atr[kk], np.nan))
    for m, nombre in enumerate(ENTRADAS[:5]):
        lote(nombre, EN[:, m], d, prox, width, None, dia, a)
        if falso: c3(nombre, ENf[:, m], d, fp, fw, kk, dia)

    # E4: 09:30, zona sin tocar más cercana del lado que marque el primer cierre de 5 min
    i930 = np.flatnonzero(B.m == 570); i930 = i930[(i930 + 6 < len(B.c))]
    i930 = i930[(B.m[i930 + 5] == 575) & np.isfinite(B.atr[i930])]
    E = []
    orden = np.argsort(ta, kind="mergesort"); sa = ta[orden]
    for i in i930:
        lado = np.sign(B.c[i + 4] - B.o[i])
        if lado == 0: continue
        zd = -int(lado)                       # sube -> zona de arriba (resistencia, zd=-1)
        ini = B.ini[B.di[i]]
        q = orden[np.searchsorted(sa, ini):np.searchsorted(sa, i)]
        if not len(q): continue
        m = (td[q] == zd) & (ttT[q] > i + 4) & (ta[q] + vida > i + 4)
        q = q[m]
        if not len(q): continue
        dist = zd * (B.o[i] - tp[q]); m = (dist > 0) & (dist < .5 * B.atr[i]) & (zd * (B.o[i + 5] - tp[q]) > 0)
        if not m.any(): continue
        q = q[m]; z = q[np.argmin(zd * (B.o[i] - tp[q]))]
        E.append((i + 5, zd, tp[z], tw[z], i))
    if E:
        E = np.array(E, float)
        ie, zd, zp, zw, a_ = E[:, 0].astype(np.int64), E[:, 1].astype(np.int64), E[:, 2], E[:, 3], E[:, 4].astype(np.int64)
        lote("E4", ie, zd, zp, zw, None, B.ses[a_], a_)
        if falso:
            k = B.otro(a_, rng); okk = k >= 0; k2 = np.maximum(k, 0)
            esc = B.atr[k2] / B.atr[a_]
            zpf = np.where(okk, np.round((B.o[k2] - zd * zd * (B.o[a_] - zp) * zd * esc) / tick) * tick, np.nan)
            lado_f = np.sign(B.c[np.minimum(k2 + 4, len(B.c) - 1)] - B.o[k2])
            ief = np.where(okk & (lado_f == -zd) & np.isfinite(zpf), k2 + 5, -1)
            c3("E4", np.minimum(ief, len(B.c) - 1), zd, zpf, np.maximum(np.round(zw * esc / tick) * tick, tick), k2, B.ses[a_])
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()

def sumar(T):
    """Sumas por día: celda (fuente, ent, obj, stop, per, grupo, dia)."""
    T["neto"] = T.bruto - T.costo
    T["h30"] = (T.hit * (T.mins <= 30)).astype(np.float32); T["thit"] = T.mins.where(T.hit > 0, 0)
    g = T.groupby(["fuente", "ent", "obj", "stop", "per", "grupo", "dia"], observed=True, sort=False)
    s = g[["bruto", "neto", "hit", "h30", "thit"]].sum(); s["n"] = g.size()
    return s.reset_index()

def pares(T):
    """neto(25 %) - neto(otro objetivo) en las MISMAS operaciones reales, sumado por día."""
    R = T[T.grupo == "R"]
    w = R.set_index(["fuente", "ent", "stop", "per", "dia", "ev", "obj"]).neto.unstack("obj")
    out = []
    for o_ in (0, 1, 3, 4):
        if o_ not in w or 2 not in w: continue
        x = (w[2] - w[o_]).dropna().rename("dif").reset_index()
        g = x.groupby(["fuente", "ent", "stop", "per", "dia"], observed=True).dif.agg(["sum", "size"]).reset_index(); g["contra"] = o_
        out.append(g)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()
