#!/usr/bin/env python3
"""LOTE10: de qué pieza sale la ganancia bruta de T, R, Z, SOM y Franklin en NQ, y si V tiene curva estable en algún mercado. Sólo DESC
de HOLDOUT-A5 (pre-registro docs/research/mecanismos_trz_20261212/PREREGISTRO.md). Corre en Kaggle con el mismo filtro que el lote 9.

Piezas (todas en R brutas del riesgo inicial de cada operación, sobre las MISMAS operaciones de fábrica, misma entrada y mismo lado):
  FAB       la fábrica sin tocar
  CIERRE    misma entrada, mismo stop, sin objetivo ni salida técnica: sale al cierre de las 16:00 NY del día de entrada
  SINSTOP   misma entrada, sin stop: lado × (cierre 16:00 − entrada)
  LARGO     misma entrada y ventana, siempre comprado, sin stop (exposición de la ventana)
  OTRO_DIA  mismo minuto, mismo lado, mismo riesgo en otra sesión DESC a ±1–5 sesiones (fecha desplazada), sin stop hasta las 16:00
Pruebas por estrategia (diferencias, error agrupado por mes, p bilateral):
  SALIDA     FAB − CIERRE      ¿la salida de fábrica agrega sobre aguantar al cierre?
  STOP       CIERRE − SINSTOP  ¿el stop agrega?
  SENAL_DIA  SINSTOP − OTRO_DIA ¿el lado acierta el día, o cualquier día rinde igual?
  DIRECCION  SINSTOP − LARGO   ¿el lado agrega sobre estar comprado en esa ventana?
  FILTRO     pieza propia: T dirección del KNN o la sesión previa contra ruptura sola; R sin el filtro de VWAP; Z sin la eficiencia
             mínima; Franklin sin el lado del VWAP; SOM sin el trailing (FAB − SIN_TRAIL: misma entrada y stop inicial, sin trailing,
             cierre del viernes 15:55 como la fábrica; pareada)
V: VaultBreak de fábrica con stop 0,388 × ATR y objetivo 0,271 × ATR (las proporciones de NQ, ATR = mediana del ATR20 de la sesión CME
en las sesiones DESC de 2020, sin retornos) en los 14 futuros; una prueba por mercado sobre la serie mensual neta.

K68: excluye — toda operación cuya sesión CME es la de un empalme (`roll_nt8.detectar_rolls`) se descarta, también las del otro día del
placebo; las piezas cierran el mismo día de la entrada; SOM corre por tramo DESC contiguo (no cruza los meses no DESC) y su fábrica, que
puede quedar abierta de noche, se descarta si su salida cae en una sesión de empalme.

  python tools/lote10_mecanismos_desc.py correr <carpeta con los 14 parquet, o el parquet de NQ> SALIDA [piezas|v|todo]
Escribe SALIDA/RESULTADO_LOTE10_<parte>.json y SALIDA/OPS_LOTE10_<parte>.csv.gz.
"""
from __future__ import annotations

import json
import sys
import time
from math import sqrt
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

from edgelab.research.estrategias_scrapeadas import _sim_velas  # noqa: E402  (motor de barras existente, K28)
from lote9_intradia_desc import (FRIC, STOP_K, Phi, bh, correr_fs, leer_desc, ops_rz, ops_t, sesion, sesiones_desc,  # noqa: E402
                                 sesiones_empalme, tramos)

VERSION = "lote10_mecanismos_desc_20261212"
PREREGISTRO = "docs/research/mecanismos_trz_20261212/PREREGISTRO.md"
SEMILLA = 20261213
DESDE = {"T": 20210210, "R": 20080101, "Z": 20180101, "SOM": 20080101, "FRANKLIN": 20080101}   # T: quiebre de t_regimen
PRUEBAS = ("SALIDA", "STOP", "SENAL_DIA", "DIRECCION", "FILTRO")
FIN_DIA = 959                                                       # última vela de las 15:59 NY (cierre 16:00)
V_SL_K, V_TP_K, V_PV = 0.388, 0.271, 20.0                           # NQ: 0,388 × 258 ≈ 100 puntos = 2.000 USD con 20 USD/punto
# fricción por viaje en puntos (costos.friccion_rt_puntos); los marcados False son spreads ESTIMADOS (K33), declarados en el pre-registro
V_MERCADOS = {"ES": ("MES", 1.155, 0.25, True), "NQ": ("MNQ", 1.9775, 0.25, True), "YM": ("MYM", 7.49, 1.0, True),
              "RTY": ("RTY", 0.4436, 0.1, True), "GC": ("MGC", 0.692, 0.1, True), "6E": ("6E", 0.00020796, 5e-05, True),
              "6B": ("6B", 0.00038792, 0.0001, True), "EMD": ("EMD", 0.4378, 0.1, False), "ZN": ("ZN", 0.049495, 0.015625, False),
              "ZB": ("ZB", 0.09651, 0.03125, False), "SI": ("SI", 0.02092, 0.005, False), "HG": ("HG", 0.002184, 0.0005, False),
              "CL": ("CL", 0.03402, 0.01, False), "NG": ("NG", 0.0044, 0.001, False)}
ESTABLE = dict(q_bh=0.10, anios_pos_min=0.65, dd_meses_max=12.0, puerta_costo=2.0)


# ------------------------------------------------------------------ velas
class Velas:
    """Arreglos del M1 (índice = comienzo de la vela en hora de NY) con la fecha NY, el minuto y la última vela RTH de cada fecha."""

    def __init__(self, D: pd.DataFrame):
        self.ts = D.index.to_numpy("datetime64[ns]").astype(np.int64)
        self.o, self.h, self.l, self.c = (D[k].to_numpy(float) for k in ("o", "h", "l", "c"))
        self.f = np.asarray(D.index.strftime("%Y%m%d"), dtype=np.int64); self.m = (D.index.hour * 60 + D.index.minute).to_numpy()
        self.ses = sesion(D.index)
        rth = np.flatnonzero((self.m >= 570) & (self.m <= FIN_DIA))
        u = pd.Series(rth, index=self.f[rth]).groupby(level=0).max()
        self.ult = {int(k): int(v) for k, v in u.items() if self.m[v] == FIN_DIA}       # sólo días con la vela de las 15:59
        self.fechas = np.array(sorted(self.ult))
        k = pd.Series(np.arange(len(self.f)), index=self.f * 10000 + self.m); self.pos = k[~k.index.duplicated()]

    def i_de(self, t) -> int:
        return int(np.searchsorted(self.ts, pd.Timestamp(t).value, side="left"))


def piezas(V: Velas, O: pd.DataFrame, emp: set[int], rng) -> pd.DataFrame:
    """Agrega CIERRE, SINSTOP, LARGO y OTRO_DIA (brutas en R) a cada operación de O (columnas t_in, p_in, side, riesgo, FAB). Descarta la
    que entra después de las 15:59 o en un día sin vela de las 15:59; OTRO_DIA queda NaN si la otra sesión no tiene ese minuto."""
    filas = []
    pos = {int(x): j for j, x in enumerate(V.fechas)}
    for r in O.itertuples():
        if pd.isna(r.t_in): continue
        i0 = V.i_de(r.t_in)
        if i0 >= len(V.ts): continue
        f = int(V.f[i0]); u = V.ult.get(f)
        if u is None or u < i0 or not (r.riesgo > 0): continue
        d, p, R = int(r.side), float(r.p_in), float(r.riesgo)
        cierre = _sim_velas(V.o, V.h, V.l, V.c, i0, p, d, R, 0.0, None, u)[0] / R     # el motor de barras existente, sin objetivo
        sinstop = d * (V.c[u] - p) / R; largo = (V.c[u] - p) / R
        otro = np.nan; j = pos.get(f)
        if j is not None:
            s = int(rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])); k = j + s
            if 0 <= k < len(V.fechas) and int(V.fechas[k]) not in emp:
                g = int(V.fechas[k]); mi = int(V.m[i0]); ug = V.ult[g]
                ix = V.pos.get(g * 10000 + mi)
                if ix is not None and ix <= ug:
                    otro = d * (V.c[ug] - V.o[int(ix)]) / R
        filas.append(dict(idx=r.Index, i0=i0, f=f, CIERRE=cierre, SINSTOP=sinstop, LARGO=largo, OTRO_DIA=otro))
    P = pd.DataFrame(filas).set_index("idx") if filas else pd.DataFrame(columns=["i0", "f", "CIERRE", "SINSTOP", "LARGO", "OTRO_DIA"])
    return O.join(P, how="inner")


# ------------------------------------------------------------------ estadística
def _mes(f) -> np.ndarray:
    f = np.asarray(f, dtype=np.int64); return f // 100


def media_agrupada(x, f) -> dict:
    """Media por operación con error agrupado por mes (suma de residuos por mes), t y p bilateral."""
    x = np.asarray(x, float); f = np.asarray(f, np.int64); ok = np.isfinite(x); x, f = x[ok], f[ok]; n = len(x)
    if n < 3: return dict(n=int(n))
    m = float(x.mean()); g = pd.Series(x - m).groupby(_mes(f)).sum().to_numpy()
    se = float(sqrt((g ** 2).sum()) / n) if len(g) > 1 else np.nan
    t = m / se if se and se > 0 else np.nan
    return dict(n=int(n), meses=int(len(g)), media=m, ee=se, t=float(t), p=float(2 * (1 - Phi(abs(t)))) if np.isfinite(t) else None)


def diferencia_grupos(a, fa, b, fb) -> dict:
    A, B = media_agrupada(a, fa), media_agrupada(b, fb)
    if A.get("ee") is None or B.get("ee") is None or not np.isfinite(A.get("ee", np.nan)) or not np.isfinite(B.get("ee", np.nan)):
        return dict(n=int(min(A["n"], B["n"])), grupo=A, otro=B)
    d = A["media"] - B["media"]; se = sqrt(A["ee"] ** 2 + B["ee"] ** 2); t = d / se if se > 0 else np.nan
    return dict(n=int(min(A["n"], B["n"])), media=d, ee=se, t=float(t), p=float(2 * (1 - Phi(abs(t)))) if np.isfinite(t) else None,
                grupo=A, otro=B)


def resumen_piezas(P: pd.DataFrame, fric: float) -> dict:
    """Bruto y neto medio de cada pieza (el neto resta fricción / riesgo una vez por operación)."""
    out = {}
    for k in ("FAB", "CIERRE", "SINSTOP", "LARGO", "OTRO_DIA"):
        x = P[k].to_numpy(float); c = fric / P.riesgo.to_numpy(float)
        out[k] = dict(bruto=media_agrupada(x, P.f), neto=float(np.nanmean(x - c)), costo=float(np.mean(c)))
    return out


def pruebas_comunes(P: pd.DataFrame) -> dict:
    return dict(SALIDA=media_agrupada(P.FAB - P.CIERRE, P.f), STOP=media_agrupada(P.CIERRE - P.SINSTOP, P.f),
                SENAL_DIA=media_agrupada(P.SINSTOP - P.OTRO_DIA, P.f), DIRECCION=media_agrupada(P.SINSTOP - P.LARGO, P.f))


# ------------------------------------------------------------------ fábricas → operaciones con FAB
def _base(O: pd.DataFrame, desde: int, emp: set[int], desc: set[int]) -> pd.DataFrame:
    O = O.assign(bruto=pd.to_numeric(O.bruto, errors="coerce"), riesgo=pd.to_numeric(O.riesgo, errors="coerce"))
    O = O[(O.ses >= desde) & ~O.ses.isin(emp) & (O.riesgo > 0) & np.isfinite(O.bruto)].copy()
    assert O.ses.isin(list(desc)).all(), "operación fuera de DESC"
    return O.rename(columns={"bruto": "FAB"}).reset_index(drop=True)


def ops_t_nq(D, emp, desc):
    O = _base(ops_t(D, "NQ"), DESDE["T"], emp, desc)
    O["fuente"] = O.entry_name.str.split(":").str[1].fillna("")
    return O


def ops_rz_nq(D, mod, emp, desc, extra=None):
    return _base(ops_rz(D, "NQ", mod, extra), DESDE[mod], emp, desc)


def excluidas(O_fab: pd.DataFrame, O_sin: pd.DataFrame) -> pd.DataFrame:
    """Operaciones que aparecen sin el filtro y no con él (misma sesión y misma entrada)."""
    k = set(zip(O_fab.ses, pd.DatetimeIndex(O_fab.t_in).asi8))
    m = np.array([(s, t) not in k for s, t in zip(O_sin.ses, pd.DatetimeIndex(O_sin.t_in).asi8)], dtype=bool)
    return O_sin[m].reset_index(drop=True)


def franklin_todas(D: pd.DataFrame, V: Velas) -> pd.DataFrame:
    """Franklin (estrategias_scrapeadas.franklin, celda 2R) con la entrada explícita, y además los días que rompen Londres con el VWAP
    del otro lado (grupo «sin_vwap»), que la regla descarta. Misma simulación (stop en el extremo 09:30–10:00, objetivo 2R, 16:00)."""
    from edgelab.research import estrategias_scrapeadas as E
    ctx = E.ctx_de_m1(D); o, h, l, c = ctx["o"], ctx["h"], ctx["l"], ctx["c"]; m, f, _ = E._hora(ctx, "America/New_York")
    vw, lh, ll = E._sesgo_franklin(ctx); t_ini = pd.to_datetime(ctx["t"] - 60, unit="s", utc=True).tz_convert("America/New_York")
    t_ini = t_ini.tz_localize(None); filas = []
    for dia in np.unique(f):
        ix = np.flatnonzero(f == dia); mm = m[ix]
        rth = ix[(mm >= 570) & (mm < 960)]
        if len(rth) < 380 or m[rth[0]] > 574: continue
        k = ix[mm == 599]
        if not len(k): continue
        k = int(k[0]); p = float(c[k]); orr = rth[m[rth] < 600]
        if not (np.isfinite(lh[k]) and np.isfinite(vw[k])): continue
        d = 1 if p > lh[k] else -1 if p < ll[k] else 0
        if not d: continue
        grupo = "regla" if (d * (p - vw[k]) > 0) else "sin_vwap"
        st = float(l[orr].min()) if d == 1 else float(h[orr].max()); sl = d * (p - st)
        if not sl > 0: continue
        b, _ = E._sim_velas(o, h, l, c, k + 1, p, d, sl, 2 * sl, None, int(rth[-1]))
        filas.append(dict(ses=int(dia), t_in=t_ini[k + 1] if k + 1 < len(t_ini) else pd.NaT, p_in=p, side=d, riesgo=sl,
                          FAB=float(b) / sl, grupo=grupo))
    return pd.DataFrame(filas)


def som_tramo(D: pd.DataFrame, trail: bool) -> pd.DataFrame:
    """SOM «sin_finde» (close_weekend) de quantlab_mt5 en hora del servidor (NY + 7, como tools/som_transfer.py), sin spread (la fricción
    va aparte); sin trailing si trail=False (trail_start_r enorme)."""
    from dataclasses import replace
    from edgelab.research.quantlab_mt5 import correr_session_open_momentum
    from edgelab.research.quantlab_mt5.contracts import SessionOpenMomentumConfig
    t = (D.index + pd.Timedelta(hours=7)).tz_localize("UTC")
    df = pd.DataFrame(dict(time=t, ts_ns=np.asarray((t - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1ns"), dtype=np.int64),
                           open=D.o.values, high=D.h.values, low=D.l.values, close=D.c.values, volume=D.v.values))
    cfg = replace(SessionOpenMomentumConfig(), close_weekend=True, spread_price=0.0, **({} if trail else dict(trail_start_r=1e9)))
    T = correr_session_open_momentum(df, config=cfg, instrument="NQ")
    if not len(T): return pd.DataFrame(columns=["ses", "t_in", "t_out", "p_in", "side", "riesgo", "FAB"])
    ti = pd.to_datetime(T.entry_time_utc, unit="ns") - pd.Timedelta(hours=7)
    to = pd.to_datetime(T.exit_time_utc, unit="ns") - pd.Timedelta(hours=7)
    r = (T.entry_price - T.stop_price).abs().to_numpy(float)
    return pd.DataFrame(dict(ses=sesion(pd.DatetimeIndex(ti)), ses_out=sesion(pd.DatetimeIndex(to)), t_in=ti.values,
                             p_in=T.entry_price.to_numpy(float), side=T.side.to_numpy(int), riesgo=r,
                             FAB=T.pnl_pts.to_numpy(float) / r, salida=T.exit_name.astype(str).to_numpy()))


def som_sin_trail(V: Velas, P: pd.DataFrame) -> np.ndarray:
    """Cada entrada de SOM sin trailing: el stop inicial y el cierre del viernes en el cierre de la vela 15:54 NY (= apertura de las 15:55, close_weekend), en R. NaN si la vela del
    viernes 15:54 no está cargada (cae fuera del tramo DESC)."""
    out = np.full(len(P), np.nan)
    for j, r in enumerate(P.itertuples()):
        t = pd.Timestamp(r.t_in); vie = (t + pd.Timedelta(days=(4 - t.dayofweek) % 7)).normalize()
        u = V.pos.get(int(vie.strftime("%Y%m%d")) * 10000 + 954)
        if u is None or int(u) < int(r.i0): continue
        out[j] = _sim_velas(V.o, V.h, V.l, V.c, int(r.i0), float(r.p_in), int(r.side), float(r.riesgo), 0.0, None, int(u))[0] / float(r.riesgo)
    return out


def som_nq(D: pd.DataFrame, desc: set[int], emp: set[int], trail=True) -> pd.DataFrame:
    partes = []
    for a, b in tramos(desc):
        Dx = D[(sesion(D.index) >= a) & (sesion(D.index) <= b)]
        if len(Dx) > 2000: partes.append(som_tramo(Dx, trail))
    O = pd.concat(partes, ignore_index=True) if partes else pd.DataFrame(columns=["ses", "ses_out", "riesgo", "FAB"])
    O = O[(O.ses >= DESDE["SOM"]) & ~O.ses.isin(emp) & ~O.ses_out.isin(emp) & (O.riesgo > 0)].reset_index(drop=True)
    assert O.ses.isin(list(desc)).all() and O.ses_out.isin(list(desc)).all(), "SOM fuera de DESC"
    return O


# ------------------------------------------------------------------ V por mercado
def atr_ref_2020(D: pd.DataFrame) -> float:
    from m1_largo import atr20
    a = atr20(D); a = a[(a.index >= "2020-01-01") & (a.index < "2021-01-01")].dropna()
    return float(a.median())


def v_mercado(D: pd.DataFrame, inst: str, emp: set[int], desc: set[int]) -> tuple[pd.DataFrame, dict]:
    _, fric, tick, _ = V_MERCADOS[inst]; atr = atr_ref_2020(D)
    assert np.isfinite(atr) and atr > 0, f"{inst}: sin ATR20 de 2020 en DESC"
    sl, tp = V_SL_K * atr, V_TP_K * atr
    cfg = dict(profit_target_usd_per_contract=round(tp * V_PV, 6), stop_loss_usd_per_contract=round(sl * V_PV, 6))
    O = correr_fs(D, "V", cfg, tick=tick)
    O = O[~O.ses.isin(emp)].copy(); assert O.ses.isin(list(desc)).all(), "V fuera de DESC"
    O["riesgo"] = sl; O["bruto"] = O.pnl / sl; O["costo"] = fric / sl; O["R"] = O.bruto - O.costo
    return O, dict(atr_ref=atr, stop_pts=sl, objetivo_pts=tp, friccion_pts=fric, costo_medido=V_MERCADOS[inst][3])


def max_dd(x: np.ndarray) -> float:
    e = np.cumsum(x); return float((np.maximum.accumulate(np.r_[0.0, e])[1:] - e).max()) if len(x) else 0.0


def curva(O: pd.DataFrame, meses: list[int]) -> dict:
    """Serie mensual neta (meses DESC sin operaciones = 0): t y p unilateral, años positivos, caída máxima en R y en meses de media."""
    if not len(O): return dict(n=0)
    mm = O.groupby(_mes(O.ses)).R.sum().reindex(meses).fillna(0.0).to_numpy(float)
    n = len(mm); mu = float(mm.mean()); sd = float(mm.std(ddof=1)) if n > 2 else np.nan
    t = mu / (sd / sqrt(n)) if sd and sd > 0 else np.nan
    anio = pd.Series(mm, index=np.array(meses) // 100).groupby(level=0)
    an = anio.sum()[anio.size() >= 3]; dd = max_dd(mm)
    trim = pd.Series(mm, index=[(x // 100) * 10 + (x % 100 - 1) // 3 for x in meses]).groupby(level=0).sum()
    return dict(n=int(len(O)), meses=n, ops_mes=len(O) / max(n, 1), R_op=float(O.R.mean()), bruto_op=float(O.bruto.mean()),
                costo_op=float(O.costo.mean()), puerta_costo=bool(O.bruto.mean() >= ESTABLE["puerta_costo"] * O.costo.mean()),
                R_mes=mu, t_mes=float(t), p=float(1 - Phi(t)) if np.isfinite(t) else None, anios=int(len(an)),
                anios_pos=float((an > 0).mean()) if len(an) else None, trim_pos=float((trim > 0).mean()),
                dd_R=dd, dd_meses=float(dd / mu) if mu > 0 else None, R_total=float(mm.sum()))


def estable(c: dict, nominada: bool) -> bool:
    return bool(nominada and c.get("puerta_costo") and (c.get("anios_pos") or 0) >= ESTABLE["anios_pos_min"]
                and c.get("dd_meses") is not None and c["dd_meses"] <= ESTABLE["dd_meses_max"])


# ------------------------------------------------------------------ corrida
def correr(carpeta, salida, parte="todo"):
    """parte: «piezas» (NQ: T, R, Z, Franklin, SOM), «v» (V en los 14 mercados) o «todo». Dos kernels en paralelo en Kaggle."""
    t0 = time.time(); carpeta, salida = Path(carpeta), Path(salida); salida.mkdir(parents=True, exist_ok=True)
    carpeta = carpeta.parent if carpeta.is_file() else carpeta               # en Kaggle llega la ruta del parquet de NQ
    rng = np.random.default_rng(SEMILLA); desc = sesiones_desc(); res = dict(piezas={}, v={}); ops = []
    log = lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True)

    if parte in ("piezas", "todo"):
        D = leer_desc(carpeta / "NQ_M1_nonadj_utc.parquet", desc); emp = sesiones_empalme(D, "NQ"); V = Velas(D); fr = FRIC["NQ"]
        log(f"NQ {len(D)} velas DESC, {len(emp)} empalmes")

        def cerrar(nom, P, filtro):
            P = P[np.isfinite(P.FAB)]
            pr = pruebas_comunes(P); pr["FILTRO"] = filtro
            res["piezas"][nom] = dict(desde=DESDE[nom], n=int(len(P)),
                                      piezas=resumen_piezas(P, fr), pruebas=pr)
            ops.append(P.assign(estrategia=nom).reindex(columns=["estrategia", "ses", "f", "side", "riesgo", "FAB", "CIERRE", "SINSTOP",
                                                                 "LARGO", "OTRO_DIA", "grupo", "fuente"]))
            log(f"{nom} {len(P)} ops; " + ", ".join(f"{k} {v.get('media', float('nan')):+.3f}" for k, v in pr.items()))

        def paso_t():
            T = piezas(V, ops_t_nq(D, emp, desc), emp, rng)
            kn = T.fuente != "breakout"
            cerrar("T", T, dict(diferencia_grupos(T.FAB[kn], T.f[kn], T.FAB[~kn], T.f[~kn]), que="FAB: dirección KNN/sesión previa − ruptura sola",
                                por_fuente={k: media_agrupada(g.FAB, g.f) for k, g in T.groupby("fuente")}))

        def paso_rz(mod, extra, que):
            O = ops_rz_nq(D, mod, emp, desc); X = excluidas(O, ops_rz_nq(D, mod, emp, desc, extra))
            P = piezas(V, O, emp, rng)
            cerrar(mod, P, dict(diferencia_grupos(P.FAB, P.f, X.FAB, X.ses), que=f"FAB: con el filtro ({que}) − las que el filtro saca",
                                n_excluidas=int(len(X))))

        def paso_franklin():
            F = franklin_todas(D, V); F = F[(F.ses >= DESDE["FRANKLIN"]) & ~F.ses.isin(emp)].reset_index(drop=True)
            assert F.ses.isin(list(desc)).all()
            Fr, Fx = F[F.grupo == "regla"].reset_index(drop=True), F[F.grupo == "sin_vwap"]
            P = piezas(V, Fr, emp, rng)
            cerrar("FRANKLIN", P, dict(diferencia_grupos(P.FAB, P.f, Fx.FAB, Fx.ses), que="FAB: con el VWAP − rompe Londres con el VWAP en contra",
                                       n_excluidas=int(len(Fx))))

        def paso_som():
            P = piezas(V, som_nq(D, desc, emp), emp, rng); P["SIN_TRAIL"] = som_sin_trail(V, P)
            ok = np.isfinite(P.SIN_TRAIL)
            cerrar("SOM", P, dict(media_agrupada(P.FAB[ok] - P.SIN_TRAIL[ok], P.f[ok]),
                                  que="FAB − la misma entrada sin trailing hasta el viernes 15:55 (pareada)",
                                  noche=float((P.ses_out != P.ses).mean())))

        # T: dirección KNN/sesión previa contra la ruptura sola; R y Z: con el filtro contra lo que el filtro saca; Franklin: con el VWAP contra
        # rompe Londres con el VWAP en contra; SOM: con trailing contra sin trailing. Una estrategia que falla no corta las demás; queda anotada.
        for nom, fn in (("T", paso_t), ("R", lambda: paso_rz("R", dict(vwap_atr_mult=1e9), "VWAP 2,5 ATR")),
                        ("Z", lambda: paso_rz("Z", dict(min_efficiency_pct=0.0), "eficiencia ≥ 45 %")),
                        ("FRANKLIN", paso_franklin), ("SOM", paso_som)):
            try:
                fn()
            except Exception as e:
                res["piezas"][nom] = dict(error=f"{type(e).__name__}: {e}"[:300]); log(f"{nom} ERROR {e}")
        con = {e: v for e, v in res["piezas"].items() if "pruebas" in v}
        ps = {f"{e}__{k}": con[e]["pruebas"][k].get("p") for e in con for k in PRUEBAS if con[e]["pruebas"][k].get("n", 0) >= 30}
        res["piezas_bh"] = dict(p=ps, nominadas=bh(ps), fuera_por_n=[f"{e}__{k}" for e in con for k in PRUEBAS
                                                                     if con[e]["pruebas"][k].get("n", 0) < 30],
                                con_error=[e for e in res["piezas"] if e not in con])
        del D, V
    if parte in ("v", "todo"):
        meses = sorted({int(f) // 100 for f in desc if f >= 20080101})
        for inst in V_MERCADOS:
            ruta = carpeta / f"{inst}_M1_nonadj_utc.parquet"
            if not ruta.exists(): res["v"][inst] = dict(error="sin archivo"); continue
            try:
                Dm = leer_desc(ruta, desc); em = sesiones_empalme(Dm, inst)
                O, meta = v_mercado(Dm, inst, em, desc); O = O[O.ses >= 20080101]
                res["v"][inst] = dict(meta, empalmes=len(em), curva=curva(O, meses),
                                      por_lado={("compra" if k > 0 else "venta"): curva(g, meses) for k, g in O.groupby("side")})
                ops.append(O.assign(estrategia=f"V_{inst}").reindex(columns=["estrategia", "ses", "side", "riesgo", "bruto", "costo", "R"]))
                log(f"V {inst} {len(O)} ops, R/mes {res['v'][inst]['curva'].get('R_mes', float('nan')):+.3f}")
            except Exception as e:                                        # un mercado que falla no corta los demás; queda anotado
                res["v"][inst] = dict(error=f"{type(e).__name__}: {e}"[:300]); log(f"V {inst} ERROR {e}")
        pv = {k: v["curva"].get("p") for k, v in res["v"].items() if "curva" in v and v["curva"].get("n", 0) >= 30}
        nomv = bh(pv, ESTABLE["q_bh"])
        for k, v in res["v"].items():
            if "curva" in v: v["nominada_bh"] = k in nomv; v["estable"] = estable(v["curva"], k in nomv)
        res["v_bh"] = dict(p=pv, nominadas=nomv, estables=[k for k, v in res["v"].items() if v.get("estable")])
    out = dict(version=VERSION, preregistro=PREREGISTRO, parte=parte, sesiones_desc=len(desc), friccion_nq=FRIC["NQ"], criterio_estable=ESTABLE,
               resultados=res, segundos=round(time.time() - t0))
    (salida / f"RESULTADO_LOTE10_{parte}.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False))
    if ops: pd.concat(ops, ignore_index=True).to_csv(salida / f"OPS_LOTE10_{parte}.csv.gz", index=False)
    log("listo")


EMBEBER = ["edgelab/instruments.py", "edgelab/research/estrategias_scrapeadas.py", "edgelab/metasimu/roll_nt8.py",
           *sorted(str(x.relative_to(ROOT)) for x in (ROOT / "edgelab/research/fundedsyncstack").glob("*.py")),
           *sorted(str(x.relative_to(ROOT)) for x in (ROOT / "edgelab/research/quantlab_mt5").glob("*.py")),
           "tools/m1_largo.py", "tools/neto_pistas.py", "tools/t_regimen.py", "tools/kaggle_grilla/fundedsync_main.py",
           "tools/lote9_intradia_desc.py", "config/lote9_intradia_desc_sesiones.json", "tools/lote10_mecanismos_desc.py"]


def kernel(commit: str, parte: str = "todo") -> str:
    """Script de Kaggle: el mismo arranque que el lote 9 (frontera cargada desde el commit con su sha256, luego kaggle_leer_salida.armar)."""
    import hashlib
    from kaggle_leer_salida import armar
    from edgelab.research.puerta_kernel import validar_script_kernel
    ruta = "edgelab/holdout.py"; sha = hashlib.sha256((ROOT / ruta).read_bytes()).hexdigest()
    pre = (f"# EdgeLab lote 10, piezas de T, R, Z, SOM y Franklin y V por mercado, sólo DESC ({PREREGISTRO})\n"
           "import hashlib, sys, types, urllib.request\n"
           f"_src = urllib.request.urlopen('https://raw.githubusercontent.com/Nicodelcampo/EdgeLab/{commit}/{ruta}', timeout=60).read()\n"
           f"assert hashlib.sha256(_src).hexdigest() == '{sha}', 'frontera distinta'\n"
           "_m = types.ModuleType('edgelab.holdout'); sys.modules['edgelab.holdout'] = _m\n"
           f"exec(compile(_src.decode('utf-8'), {ruta!r}, 'exec'), _m.__dict__)\n")
    txt = pre + armar(EMBEBER, f"tools/lote10_mecanismos_desc.py correr {{ENTRADA}}/NQ_M1_nonadj_utc.parquet {{SALIDA}} {parte}", [f"RESULTADO_LOTE10_{parte}.json"], [],
                      commit=commit)
    errs = validar_script_kernel(txt, require_canonical=True)
    if errs: raise SystemExit("puerta_kernel: " + "; ".join(errs))
    return txt


if __name__ == "__main__":
    if sys.argv[1] == "correr":
        correr(*sys.argv[2:5])
    elif sys.argv[1] == "kernel":
        print(kernel(*sys.argv[2:4]))
