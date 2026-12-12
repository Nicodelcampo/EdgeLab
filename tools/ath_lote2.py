#!/usr/bin/env python3
"""ATH-PLANTILLAS lote 2 (pre-registro docs/research/ath_plantillas_20261209/PREREGISTRO_LOTE2.md).

Motor genérico: cada regla genera operaciones (vela M1 de entrada, lado, precio, distancias de stop/objetivo, trailing, salida por hora,
unidad R) sobre el M1 de NT8 ajustado por roll (razón) en hora NY; un escáner común resuelve la salida (hueco → apertura en el stop;
stop y objetivo en la misma vela → stop; vela no permitida por A5 → cierre forzado al último cierre permitido). Costos canónicos.
Dos placebos por regla (300 réplicas): momento (misma hora del día en un día al azar del mismo año, mismo lado, misma geometría en %)
y dirección (mismo momento y salida, lado al azar).

  python tools/ath_lote2.py --bloque DESC [--reglas TT-NQ,GOLONG-NQ,...]

K68: ajusta — los precios vienen de ath_plantillas.cargar, que llama a roll_nt8.ajustar(detectar_rolls, modo="razon"); la lectura
cruda del M1 en `regla_atrexp` sólo toma las marcas de hora UTC, y la serie sin ajustar sólo entra en el costo (precio real).
"""
from __future__ import annotations

import argparse, json, sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import ath_plantillas as P  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import HOLDOUT_APERTURA_UTC_NS  # noqa: E402

OUT = P.OUT
REPS = 300
RNG = np.random.default_rng(20261210)


# ----------------------------------------------------------------------------------------------------------------- datos por símbolo
@lru_cache(maxsize=2)
def base(sym: str) -> dict:
    D, A, ses, blq = P.cargar(sym)
    t = A.index
    B = dict(sym=sym, t=t, o=A.o.to_numpy(float), h=A.h.to_numpy(float), l=A.l.to_numpy(float), c=A.c.to_numpy(float),
             ratio=(D.c.to_numpy(float) / A.c.to_numpy(float)), ses=np.asarray(ses), blq=blq, ok=np.isin(blq, P.PERMITIDOS),
             hm=np.asarray(t.hour * 60 + t.minute), wd=np.asarray(t.weekday), dia=np.asarray(t.normalize()), ns=t.asi8)
    S = pd.DataFrame(dict(h=B["h"], l=B["l"], c=B["c"], s=B["ses"])).groupby("s").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(S.h - S.l, np.maximum((S.h - S.c.shift()).abs(), (S.l - S.c.shift()).abs()))
    S["atr20"] = tr.rolling(20).mean().shift(1)                                  # sesiones completas previas
    S["atr14"] = tr.ewm(alpha=1 / 14, adjust=False).mean().shift(1)              # ATR14 de Wilder, previo
    B["S"] = S
    return B


def fric(sym: str, esc: str) -> float:
    return float(costos.friccion_rt_puntos(sym, esc))


# ------------------------------------------------------------------------------------------------------------------------- escáner
@njit(cache=True)
def _uno(h, l, o, c, ok, k0, lado, e, sl, tp, kx, act, dist):
    """Salida de una operación que entra al cierre de la vela k0. Códigos: 0 stop, 1 objetivo, 2 forzada A5, 3 hora, 4 fin de datos."""
    n = len(h)
    if kx >= 0 and kx <= k0:
        return c[k0], k0, 3
    best = e
    for k in range(k0 + 1, n):
        if not ok[k]:
            return c[k - 1], k - 1, 2
        if lado > 0:
            if sl == sl and l[k] <= sl:
                return min(sl, o[k]), k, 0
            if tp == tp and h[k] >= tp:
                return tp, k, 1
        else:
            if sl == sl and h[k] >= sl:
                return max(sl, o[k]), k, 0
            if tp == tp and l[k] <= tp:
                return tp, k, 1
        if kx >= 0 and k >= kx:
            return c[k], k, 3
        if act == act:                                                            # trailing: se activa con +act y sigue a dist
            if lado > 0:
                best = max(best, h[k])
                if best >= e * (1 + act):
                    ns = best - dist * e
                    if sl != sl or ns > sl:
                        sl = ns
            else:
                best = min(best, l[k])
                if best <= e * (1 - act):
                    ns = best + dist * e
                    if sl != sl or ns < sl:
                        sl = ns
    return c[n - 1], n - 1, 4


@njit(cache=True)
def _todas(h, l, o, c, ok, k0, lado, e, sld, tpd, kx, act, dist):
    m = len(k0); px = np.empty(m); ix = np.empty(m, np.int64); cod = np.empty(m, np.int64)
    for i in range(m):
        sl = e[i] - lado[i] * sld[i] if sld[i] == sld[i] else np.nan
        tp = e[i] + lado[i] * tpd[i] if tpd[i] == tpd[i] else np.nan
        px[i], ix[i], cod[i] = _uno(h, l, o, c, ok, k0[i], lado[i], e[i], sl, tp, kx[i], act[i], dist[i])
    return px, ix, cod


COLS = ("k0", "lado", "e", "sld", "tpd", "kx", "act", "dist", "unit")


def spec(**kw) -> pd.DataFrame:
    n = len(kw["k0"]); d = {}
    for k in COLS:
        v = kw.get(k, np.nan)
        d[k] = np.broadcast_to(np.asarray(v, float if k not in ("k0", "kx") else np.int64), (n,)).copy()
    return pd.DataFrame(d)


def escanear(B, X: pd.DataFrame):
    f = lambda k: X[k].to_numpy()  # noqa: E731
    return _todas(B["h"], B["l"], B["o"], B["c"], B["ok"], f("k0").astype(np.int64), f("lado").astype(float), f("e"), f("sld"),
                  f("tpd"), f("kx").astype(np.int64), f("act"), f("dist"))


def r_de(B, X, px, esc):
    bruto = X.lado.to_numpy() * (px - X.e.to_numpy()) / X.unit.to_numpy()
    if "fric_pct" in B:                                                              # cripto: costo en % del precio
        costo = B["fric_pct"][esc] * X.e.to_numpy() / X.unit.to_numpy()
    else:
        costo = fric(B["sym"], esc) / (X.unit.to_numpy() * B["ratio"][X.k0.to_numpy()])
    return bruto, bruto - costo


def sin_solape(B, X: pd.DataFrame) -> pd.DataFrame:
    """«Sólo sin posición»: se descartan entradas mientras la anterior sigue abierta."""
    X = X.sort_values("k0").reset_index(drop=True)
    _, ix, _ = escanear(B, X); keep = np.zeros(len(X), bool); fin = -1
    for i in range(len(X)):
        if X.k0[i] > fin:
            keep[i] = True; fin = ix[i]
    return X[keep].reset_index(drop=True)


# -------------------------------------------------------------------------------------------------------------------------- placebos
def placebo_momento(B, X, bloque):
    """Misma hora del día (y misma tenencia hasta la salida por hora) en un día al azar del mismo año y bloque; geometría en %."""
    t = B["t"]; ns = B["ns"]; dias = pd.DatetimeIndex(np.unique(B["dia"][B["blq"] == bloque]))
    por_anio = {y: dias[dias.year == y].asi8 for y in np.unique(dias.year)}
    T0 = t[X.k0.to_numpy()]; tod = (T0 - T0.normalize()).asi8; anio = T0.year.to_numpy()
    hold = np.where(X.kx.to_numpy() >= 0, ns[np.maximum(X.kx.to_numpy(), 0)] - ns[X.k0.to_numpy()], -1)
    e = X.e.to_numpy(); fr = {k: X[k].to_numpy() / e for k in ("sld", "tpd", "unit")}
    medias = []
    for _ in range(REPS):
        d = np.array([RNG.choice(por_anio[y]) if y in por_anio else -1 for y in anio])
        tgt = d + tod; k = np.searchsorted(ns, tgt); k = np.minimum(k, len(ns) - 1)
        okk = (d >= 0) & (ns[k] == tgt) & (B["blq"][k] == bloque)
        if not okk.any():
            continue
        kk = k[okk]; ee = B["c"][kk]
        kx = np.where(hold[okk] >= 0, np.searchsorted(ns, ns[kk] + hold[okk], side="right") - 1, -1)
        Y = spec(k0=kk, lado=X.lado.to_numpy()[okk], e=ee, sld=fr["sld"][okk] * ee, tpd=fr["tpd"][okk] * ee, kx=kx,
                 act=X.act.to_numpy()[okk], dist=X.dist.to_numpy()[okk], unit=fr["unit"][okk] * ee)
        px, _, _ = escanear(B, Y); medias.append(r_de(B, Y, px, "base")[1].mean())
    return np.array(medias)


def placebo_direccion(B, X):
    medias = []
    for _ in range(REPS):
        Y = X.copy(); Y["lado"] = RNG.choice([-1.0, 1.0], len(X))
        px, _, _ = escanear(B, Y); medias.append(r_de(B, Y, px, "base")[1].mean())
    return np.array(medias)


def evaluar(B, X, bloque, nombre):
    X = X[(B["blq"][X.k0.to_numpy()] == bloque)].reset_index(drop=True)
    px, ix, cod = escanear(B, X)
    out = {}
    for esc in ("base", "adverso"):
        b, r = r_de(B, X, px, esc); out[esc] = r
    ops = pd.DataFrame(dict(entrada=B["t"][X.k0.to_numpy()], salida=B["t"][ix], lado=X.lado, codigo=cod, R_bruto=b, R=out["base"],
                            R_adverso=out["adverso"]))
    pm = placebo_momento(B, X, bloque); pdir = placebo_direccion(B, X)
    res = P.resumen(ops, pm)
    res.update(placebo_direccion_media=float(pdir.mean()), p_vs_placebo_direccion=float((pdir >= ops.R.mean()).mean()),
               salidas=dict(zip(["stop", "objetivo", "forzada", "hora", "fin"], np.bincount(cod, minlength=5).tolist())))
    ops.to_csv(OUT / f"OPS_{nombre}_{bloque}.csv.gz", index=False)
    return res


# ---------------------------------------------------------------------------------------------------------------------------- reglas
def regla_tt(B, n_sma):
    """Domingo 18:05 → lunes 16:10 NY (cierre de vela): primer cierre M1 < SMA(n) diaria con la sesión en curso; salida martes 16:10."""
    S = B["S"]; c = B["c"]; ses = B["ses"]; t = B["t"]; wd = B["wd"]; hm = B["hm"]
    sc = S.c.to_numpy(); pos = pd.Index(S.index).get_indexer(ses)
    suma_prev = pd.Series(sc).rolling(n_sma - 1).sum().shift(1).to_numpy()         # n−1 cierres previos
    sma = (suma_prev[pos] + c) / n_sma
    abre = ((wd == 6) & (hm >= 18 * 60 + 4)) | ((wd == 0) & (hm < 16 * 60 + 9))      # vela que cierra en [dom 18:05, lun 16:10)
    sem = np.asarray((t + pd.Timedelta(hours=6)).to_period("W-SAT").start_time)       # semana que empieza el domingo
    cand = np.where(abre & (c < sma) & np.isfinite(sma))[0]
    k0 = pd.Series(cand).groupby(sem[cand]).first().to_numpy()
    T0 = t[k0]; martes = (T0 + pd.to_timedelta(np.where(T0.weekday == 6, 2, 1), "D")).normalize() + pd.Timedelta(hours=16, minutes=9)
    kx = np.searchsorted(B["ns"], martes.asi8, side="right") - 1
    unit = S.atr20.to_numpy()[pos[k0]]
    X = spec(k0=k0, lado=1.0, e=c[k0], kx=kx, unit=unit)
    return sin_solape(B, X[np.isfinite(X.unit)])


def regla_golong(B):
    """11:05–15:30 NY (cierre): la vela anterior hizo nuevo máximo de la sesión CME → compra al cierre; una por día; sale 15:30."""
    h = B["h"]; ses = B["ses"]; hm = B["hm"]; c = B["c"]
    hs = pd.Series(h); g = hs.groupby(ses)
    max_hasta_prev2 = g.cummax().groupby(ses).shift(2).to_numpy()                   # máximo de la sesión hasta k−2
    h_prev = g.shift(1).to_numpy()
    senal = (hm >= 11 * 60 + 4) & (hm <= 15 * 60 + 28) & (h_prev > max_hasta_prev2) & np.isfinite(max_hasta_prev2)
    cand = np.where(senal)[0]
    k0 = pd.Series(cand).groupby(ses[cand]).first().to_numpy()
    fin = (pd.DatetimeIndex(B["dia"][k0]) + pd.Timedelta(hours=15, minutes=29)).asi8
    kx = np.searchsorted(B["ns"], fin, side="right") - 1
    unit = B["S"].atr20.reindex(ses[k0]).to_numpy()
    X = spec(k0=k0, lado=1.0, e=c[k0], kx=kx, unit=unit)
    return X[np.isfinite(X.unit)].reset_index(drop=True)


def _rth_diario(B):
    hm = B["hm"]; rth = (hm >= 570) & (hm < 960) & (B["wd"] < 5)
    d = pd.DataFrame(dict(h=B["h"][rth], l=B["l"][rth], o=B["o"][rth], k=np.where(rth)[0], dia=B["dia"][rth]))
    return d.groupby("dia").agg(h=("h", "max"), l=("l", "min"), o=("o", "first"), k=("k", "first"))


def regla_frms(B):
    """Lunes 09:30 (primera vela M5): viernes máximo ≤ jueves máximo y apertura dentro del rango del viernes → venta al cierre 09:35;
    stop apertura + 0,1 ATR14, objetivo apertura − ATR14; cierre al cierre de la vela 16:00–16:05. Guarda: stop ≤ 50 puntos reales."""
    R = _rth_diario(B); idx = pd.DatetimeIndex(R.index)
    filas = []
    for i in range(2, len(R)):
        if idx[i].weekday() == 0 and idx[i - 1].weekday() == 4 and idx[i - 2].weekday() == 3:
            fri, thu, mon = R.iloc[i - 1], R.iloc[i - 2], R.iloc[i]
            if fri.h > fri.l and fri.h <= thu.h and fri.l < mon.o < fri.h:
                filas.append((int(mon.k), float(mon.o), idx[i]))
    out = []
    for k_ab, op, dia in filas:
        if B["hm"][k_ab] != 570:
            continue
        k0 = k_ab + 4
        if B["hm"][k0] != 574 or B["dia"][k0] != np.datetime64(dia):
            continue
        atr = B["S"].atr14.get(B["ses"][k_ab], np.nan)
        if not np.isfinite(atr) or atr <= 0:
            continue
        sd = 0.1 * atr
        if sd * B["ratio"][k0] > 50:                                                  # guarda del texto (stopDistance ≤ 100/2)
            continue
        e = B["c"][k0]; stop = op + sd; tgt = op - atr
        if not (tgt < e < stop):                                                      # la orden no sería válida
            continue
        kx = np.searchsorted(B["ns"], (pd.Timestamp(dia) + pd.Timedelta(hours=16, minutes=4)).value, side="right") - 1
        out.append((k0, e, stop - e, e - tgt, kx, sd))
    a = np.array(out)
    return spec(k0=a[:, 0].astype(np.int64), lado=-1.0, e=a[:, 1], sld=a[:, 2], tpd=a[:, 3], kx=a[:, 4].astype(np.int64), unit=a[:, 5])


def _velas(B, minutos, ancla_min=0):
    """Velas de `minutos` desde M1 (hora NY), ancladas a `ancla_min` minutos del día. Devuelve DataFrame con k_ult (índice M1 del cierre)."""
    t = B["t"]; off = pd.Timedelta(minutes=ancla_min)
    clave = ((t - off).floor(f"{minutos}min") + off).asi8
    d = pd.DataFrame(dict(o=B["o"], h=B["h"], l=B["l"], c=B["c"], k=np.arange(len(t)), g=clave))
    V = d.groupby("g").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), k_ult=("k", "last"), k_pri=("k", "first"))
    V.index = pd.DatetimeIndex(V.index)
    return V


def regla_furetest(B):
    V = _velas(B, 15)
    tr = np.maximum(V.h - V.l, np.maximum((V.h - V.c.shift()).abs(), (V.l - V.c.shift()).abs()))
    V["atr"] = tr.ewm(alpha=1 / 14, adjust=False).mean()
    V["dia"] = V.index.normalize(); V["m"] = V.index.hour * 60 + V.index.minute
    out = []
    for dia, g in V.groupby("dia"):
        A_ = g[(g.m >= 120) & (g.m < 360)]; B_ = g[(g.m >= 360) & (g.m < 600)]
        if len(A_) == 0 or len(B_) == 0 or B_.m.iloc[-1] != 585:
            continue
        ah, al, bh, bl, fu = A_.h.max(), A_.l.min(), B_.h.max(), B_.l.min(), B_.c.iloc[-1]
        if not bh > bl:
            continue
        mid = (bh + bl) / 2
        largo = bl < al and fu > ah; corto = bh > ah and fu < al
        if not (largo or corto):
            continue
        W = g[(g.m >= 600) & (g.m < 840)]
        toca = (W.h >= bl) & (W.l <= mid) if largo else (W.h >= mid) & (W.l <= bh)
        if not toca.any():
            continue
        r = W[toca].iloc[0]; sd = 4 * r.atr
        if not sd > 0:
            continue
        out.append((int(r.k_ult), 1.0 if largo else -1.0, r.c, sd))
    a = np.array(out)
    X = spec(k0=a[:, 0].astype(np.int64), lado=a[:, 1], e=a[:, 2], sld=a[:, 3], tpd=0.5 * a[:, 3], kx=-1, unit=a[:, 3])
    return sin_solape(B, X)


def regla_rsiema(B):
    V = _velas(B, 240, ancla_min=18 * 60)
    d = V.c.diff(); up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    V["rsi"] = 100 - 100 / (1 + up / dn); V["ema"] = V.c.ewm(span=200, adjust=False).mean()
    V = V.iloc[200:]
    h, l, o = B["h"], B["l"], B["o"]; out = []
    Vh, Vl, Vc, Vr, Ve, Vk = (V[x].to_numpy() for x in ("h", "l", "c", "rsi", "ema", "k_ult")); Vkp = V.k_pri.to_numpy()
    for i in range(len(V) - 1):
        lado = 1 if (Vr[i] < 30 and Vh[i] < Ve[i]) else (-1 if (Vr[i] > 70 and Vl[i] > Ve[i]) else 0)
        if lado == 0:
            continue
        off = 0.25 / B["ratio"][Vk[i]]; rng_ = Vh[i] - Vl[i]
        ent = Vh[i] + off if lado > 0 else Vl[i] - off
        sl = Vl[i] if lado > 0 else Vh[i]; tp = Vh[i] + rng_ if lado > 0 else Vl[i] - rng_
        if (lado > 0 and Vc[i] >= ent) or (lado < 0 and Vc[i] <= ent):
            out.append((Vk[i], lado, Vc[i], abs(Vc[i] - sl), abs(tp - Vc[i]))); continue
        for k in range(Vkp[i + 1], Vk[i + 1] + 1):
            if lado > 0 and h[k] >= ent:
                px = max(ent, o[k]); out.append((k, lado, px, px - sl, tp - px)); break
            if lado < 0 and l[k] <= ent:
                px = min(ent, o[k]); out.append((k, lado, px, sl - px, px - tp)); break
    a = np.array(out); a = a[(a[:, 3] > 0) & (a[:, 4] > 0)]
    X = spec(k0=a[:, 0].astype(np.int64), lado=a[:, 1], e=a[:, 2], sld=a[:, 3], tpd=a[:, 4], kx=-1, unit=a[:, 3])
    return sin_solape(B, X)


def regla_tjr(B):
    """Traducción literal de los `hold` de la plantilla, evaluados de arriba hacia abajo (cada uno ve los ya actualizados en esta vela
    y el valor anterior de los declarados después). currentTime = hora de cierre de la vela M5."""
    V = _velas(B, 5); hr = ((V.index + pd.Timedelta(minutes=5)).hour).to_numpy(); mi = ((V.index + pd.Timedelta(minutes=5)).minute).to_numpy()
    o, h, l, c, ku = (V[x].to_numpy() for x in ("o", "h", "l", "c", "k_ult"))
    awh = pd.Series(h).rolling(60).max().to_numpy(); awl = pd.Series(l).rolling(60).min().to_numpy()
    dia = (V.index + pd.Timedelta(minutes=5)).normalize().to_numpy()
    NA = 1000
    s = dict(aH=np.nan, aL=np.nan, swH=0, swL=0, bAA=NA, bBS=NA, bPS=0, bLE=np.nan, bLP=np.nan, bST=0, bEM=np.nan, bPM=np.nan,
             rAA=NA, rBS=NA, rPS=0, rLE=np.nan, rLP=np.nan, rST=0, rEM=np.nan, rPM=np.nan, brS=0, brD=0)
    out = []; hoy = None; hecho = False; lon_h = -np.inf; lon_l = np.inf
    for k in range(1, len(V)):
        H, M = hr[k], mi[k]
        if dia[k] != hoy:
            hoy = dia[k]; hecho = False
        fuera = H < 3 or H >= 8
        if H == 3 and M < 5:
            s["aH"], s["aL"] = awh[k - 1], awl[k - 1]
        if fuera or (H == 3 and M == 0):
            lon_h, lon_l = (-np.inf, np.inf) if fuera else (lon_h, lon_l)
        else:
            lon_h, lon_l = max(lon_h, h[k]), min(lon_l, l[k])
        aH, aL = s["aH"], s["aL"]
        if not np.isfinite(aH):
            continue
        pH = max(h[k - 1], h[k]); pL = min(l[k - 1], l[k]); pc, po = c[k - 1], o[k - 1]
        # sweeps
        if fuera:
            s["swH"] = 0
        elif h[k] > aH and s["swL"] == 0:
            s["swH"] = 1
        if fuera:
            s["swL"] = 0
        elif l[k] < aL and s["swH"] == 0:
            s["swL"] = 1
        for lado in ("b", "r"):
            sw = s["swH"] if lado == "b" else s["swL"]
            ini_E, ini_P = (aH, aL) if lado == "b" else (aL, aH)
            if lado == "b":
                cond_pb = lambda ref: pc < po and c[k] > o[k] and pL > ref and pc > ref  # noqa: E731
                cond_ex = lambda ref: pc > po and c[k] < o[k] and pH > ref and pc > ref  # noqa: E731
            else:
                cond_pb = lambda ref: pc > po and c[k] < o[k] and pH < ref and pc < ref  # noqa: E731
                cond_ex = lambda ref: pc < po and c[k] > o[k] and pL < ref and pc < ref  # noqa: E731
            AA, BS, PS, LE, LP, ST, EM, PM = (lado + x for x in ("AA", "BS", "PS", "LE", "LP", "ST", "EM", "PM"))
            reset = fuera or sw == 0
            pb_now = (not reset) and cond_pb(s[LP]) and s[ST] == 1
            # AnchorAge
            if reset:
                s[AA] = NA
            elif pb_now:
                s[AA] = s[BS] + 1
            else:
                s[AA] = s[AA] + 1
            # BarsSincePullback
            if reset:
                s[BS] = NA
            elif pb_now:
                s[BS] = 0
            else:
                s[BS] = s[BS] + 1
            # PullbackSeen
            if reset:
                s[PS] = 0
            elif pb_now:
                s[PS] = 1
            # LastExtreme
            pat_ex = pH if lado == "b" else pL
            if reset:
                s[LE] = ini_E
            elif cond_ex(s[LE]) and s[ST] != 1:
                s[LE] = pat_ex
            # LastPullback
            pat_pb = pL if lado == "b" else pH
            if reset:
                s[LP] = ini_P
            elif pb_now:
                s[LP] = pat_pb
            # StructureType
            if reset:
                s[ST] = 0
            elif cond_pb(s[PM]) and s[ST] == 1:
                s[ST] = 2
            elif cond_ex(s[EM]) and s[ST] != 1:
                s[ST] = 1
            # mirrors (valor anterior de LE/LP = el de esta vela, ya actualizados arriba)
            s[EM] = s[LE] if np.isfinite(s[LE]) else ini_E
            s[PM] = s[LP] if np.isfinite(s[LP]) else ini_P
        brk_b = s["swH"] == 1 and s["bPS"] == 1 and c[k] < s["bLP"] and s["bAA"] >= 4
        brk_r = s["swL"] == 1 and s["rPS"] == 1 and c[k] > s["rLP"] and s["rAA"] >= 4
        s["brS"] = 0 if fuera else s["brD"]
        if fuera:
            s["brD"] = 0
        elif 3 <= H < 7 and (brk_b or brk_r):
            s["brD"] = 1
        if 3 <= H < 7 and not hecho and s["brS"] == 0:
            if brk_b and aL <= c[k]:
                e = c[k]; sl = lon_h; tp = aL
                if sl > e > tp:
                    out.append((ku[k], -1.0, e, sl - e, e - tp, dia[k])); hecho = True
            elif brk_r and aH >= c[k]:
                e = c[k]; sl = lon_l; tp = aH
                if sl < e < tp:
                    out.append((ku[k], 1.0, e, e - sl, tp - e, dia[k])); hecho = True
    a = pd.DataFrame(out, columns=["k0", "lado", "e", "sld", "tpd", "dia"])
    kx = np.searchsorted(B["ns"], (pd.DatetimeIndex(a.dia) + pd.Timedelta(hours=7, minutes=59)).asi8, side="right") - 1
    X = spec(k0=a.k0.to_numpy(np.int64), lado=a.lado.to_numpy(), e=a.e.to_numpy(), sld=a.sld.to_numpy(), tpd=a.tpd.to_numpy(), kx=kx,
             unit=a.sld.to_numpy())
    return sin_solape(B, X)


@njit(cache=True)
def _donch(c, h, l, o, ok, up2, lo2, mid, inb, lado, fsl):
    n = len(c); ents = np.empty(n, np.int64); ne = 0; pos = False; f = 0.005; reset = True; e = 0.0; sl = 0.0; tp = 0.0; best = 0.0
    for k in range(n):
        if pos:
            if not ok[k]:
                pos = False
            elif lado > 0:
                if l[k] <= sl or h[k] >= tp:
                    pos = False
                else:
                    best = max(best, h[k])
                    if best >= e * (1 + f):
                        sl = max(sl, best - 0.2 * f * e)
            else:
                if h[k] >= sl or l[k] <= tp:
                    pos = False
                else:
                    best = min(best, l[k])
                    if best <= e * (1 - f):
                        sl = min(sl, best + 0.2 * f * e)
        if pos:
            reset = False
        elif (lado > 0 and c[k] < mid[k]) or (lado < 0 and c[k] > mid[k]):
            reset = True
        if (not pos) and reset and ok[k] and inb[k] and up2[k] == up2[k] and fsl[k] == fsl[k]:
            if (lado > 0 and c[k] > up2[k]) or (lado < 0 and c[k] < lo2[k]):
                pos = True; reset = False; e = c[k]; best = e; f = fsl[k]
                sl = e * (1 - f * lado); tp = e * (1 + 2 * f * lado); ents[ne] = k; ne += 1
    return ents[:ne]


def regla_donch(B, bloque, fsl=None, canal: int = 175):
    t = B["t"]; hk = t.floor("h").asi8
    Hh = pd.Series(B["h"]).groupby(hk).max(); Hl = pd.Series(B["l"]).groupby(hk).min()
    up = Hh.rolling(canal).max(); lo = Hl.rolling(canal).min()
    pos = Hh.index.get_indexer(hk)                                                     # vela H1 en formación = [0]
    upv, lov = up.to_numpy(), lo.to_numpy()
    sh = lambda arr, j: np.where(pos - j >= 0, arr[np.maximum(pos - j, 0)], np.nan)  # noqa: E731
    up2, lo2 = sh(upv, 2), sh(lov, 2); mid = (sh(upv, 1) + sh(lov, 1)) / 2
    inb = B["blq"] == bloque; out = []
    fsl = np.full(len(B["c"]), 0.005) if fsl is None else fsl
    for lado in (1, -1):
        k = _donch(B["c"], B["h"], B["l"], B["o"], B["ok"], up2, lo2, mid, inb, lado, fsl)
        e = B["c"][k]; fk = fsl[k]
        out.append(spec(k0=k, lado=float(lado), e=e, sld=fk * e, tpd=2 * fk * e, kx=-1, act=fk, dist=0.2 * fk, unit=fk * e))
    return pd.concat(out, ignore_index=True).sort_values("k0").reset_index(drop=True)


def regla_atrexp(B):
    sym = B["sym"]
    raw = pd.read_parquet(P.DATOS / f"{sym}_M1_nonadj_utc.parquet", columns=["close"])
    tu = pd.DatetimeIndex(raw.index).tz_localize(None) if pd.DatetimeIndex(raw.index).tz is not None else pd.DatetimeIndex(raw.index)
    tu = tu.astype("datetime64[ns]"); tu = tu[tu.asi8 < HOLDOUT_APERTURA_UTC_NS]
    assert len(tu) == len(B["c"]), "desalineado UTC/NY"
    d = pd.DataFrame(dict(o=B["o"], h=B["h"], l=B["l"], c=B["c"], k=np.arange(len(tu))), index=tu.floor("h"))
    H = d.groupby(level=0).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), k=("k", "last"))
    tr = np.maximum(H.h - H.l, np.maximum((H.h - H.c.shift()).abs(), (H.l - H.c.shift()).abs()))
    thr = 2.5 * tr.rolling(120).mean().shift(1); rg = H.h - H.l
    lg = (rg > thr) & (H.c > H.o) & ((H.h - H.c) * 100 <= rg * 20)
    sh_ = (rg > thr) & (H.c < H.o) & ((H.c - H.l) * 100 <= rg * 20)
    lado = np.where(lg, 1.0, np.where(sh_, -1.0, 0.0)); i = np.where(lado != 0)[0]
    e = H.c.to_numpy()[i]
    return spec(k0=H.k.to_numpy()[i], lado=lado[i], e=e, sld=0.01 * e, tpd=0.02 * e, kx=-1, unit=0.01 * e)


REGLAS = {
    "TT-NQ": ("NQ", lambda B, b: regla_tt(B, 9)), "TT-YM": ("YM", lambda B, b: regla_tt(B, 25)),
    "GOLONG-NQ": ("NQ", lambda B, b: regla_golong(B)), "FRMS-NQ": ("NQ", lambda B, b: regla_frms(B)),
    "RSIEMA-NQ": ("NQ", lambda B, b: regla_rsiema(B)), "TJR-NQ": ("NQ", lambda B, b: regla_tjr(B)),
    "FURETEST-ES": ("ES", lambda B, b: regla_furetest(B)),
    "DONCH-GC": ("GC", regla_donch), "ATREXP-GC": ("GC", lambda B, b: regla_atrexp(B)),
}
IBS = {"IBS-ES": ("ES", 0.20), "IBS-YM": ("YM", 0.20), "IBS10-ES": ("ES", 0.10), "IBS10-YM": ("YM", 0.10), "IBS10-RTY": ("RTY", 0.10),
       "IBS10-NQ": ("NQ", 0.10), "IBS10-GC": ("GC", 0.10), "IBS10-6E": ("6E", 0.10),
       **{f"IBSD-{s}-{x}": (s, 0.10, sal, "completo") for s in ("NQ", "ES", "YM", "GC", "6E") for x, sal in (("X90", 0.90), ("X1D", -1.0))}}


def correr_ibs(nombre, bloque):
    sym, umbral, *ex = IBS[nombre]
    ops, plac = P.correr_ibs(bloque, sym=sym, umbral=umbral, **(dict(salida=ex[0], dia=ex[1]) if ex else {}))
    res = P.resumen(ops, plac)
    pdir = np.array([(RNG.choice([-1.0, 1.0], len(ops)) * ops.R_bruto - (ops.R_bruto - ops.R)).mean() for _ in range(REPS)])
    res.update(placebo_direccion_media=float(pdir.mean()), p_vs_placebo_direccion=float((pdir >= ops.R.mean()).mean()))
    ops.to_csv(OUT / f"OPS_{nombre}_{bloque}.csv.gz", index=False)
    return res, ops


def canasta(ops_por: dict, bloque) -> dict:
    """V2: promedio mensual de las series (suma de R por mes, 0 en meses del bloque sin operaciones)."""
    from edgelab.holdout import a5_meses
    meses = [pd.Period(f"{y}-{m:02d}") for y in range(2006, 2027) for m in range(1, 13)
             if a5_meses(y)[m] == bloque and pd.Period(f"{y}-{m:02d}") <= pd.Period("2026-09")]
    S = pd.DataFrame({k: v.groupby(pd.DatetimeIndex(v.entrada).to_period("M")).R.sum().reindex(meses, fill_value=0.0) for k, v in ops_por.items()})
    x = S.mean(axis=1).to_numpy(); boot = np.array([RNG.choice(x, len(x)).mean() for _ in range(2000)])
    return dict(meses=len(x), R_por_mes=float(x.mean()), IC90=[float(np.quantile(boot, .05)), float(np.quantile(boot, .95))],
                p_unilateral=float((boot <= 0).mean()), MDE=float(2.49 * boot.std(ddof=1)), meses_positivos=float((x > 0).mean()),
                sharpe_anual=float(x.mean() / x.std(ddof=1) * np.sqrt(12)), serie=dict(zip(map(str, meses), x.round(4).tolist())))


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--bloque", choices=P.PERMITIDOS, required=True); ap.add_argument("--reglas", default="")
    a = ap.parse_args()
    pedidas = [r for r in a.reglas.split(",") if r] or (list(IBS) + list(REGLAS) + ["CANASTA-IBS"])
    res = {}; ops_ibs = {}
    for nombre in [r for r in pedidas if r in IBS]:
        res[nombre], ops_ibs[nombre] = correr_ibs(nombre, a.bloque); print(nombre, res[nombre]["n"], round(res[nombre]["R_neto"], 3), flush=True)
    if "CANASTA-IBS" in pedidas:
        res["CANASTA-IBS"] = canasta({k: ops_ibs[k] for k in ("IBS10-NQ", "IBS-ES", "IBS-YM")}, a.bloque)
    for sym in ("NQ", "ES", "YM", "GC"):
        for nombre in [r for r in pedidas if r in REGLAS and REGLAS[r][0] == sym]:
            B = base(sym); X = REGLAS[nombre][1](B, a.bloque)
            res[nombre] = evaluar(B, X, a.bloque, nombre); print(nombre, res[nombre]["n"], round(res[nombre]["R_neto"], 3), flush=True)
    f = OUT / f"RESULTADO_LOTE2_{a.bloque}.json"
    viejo = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    viejo.update(res); f.write_text(json.dumps(viejo, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
