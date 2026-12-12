#!/usr/bin/env python3
"""LOTE9_INTRADIA en DESC: las estrategias intradía sin IBS del pre-registro docs/research/ideas_baratas_20261212/PREREGISTRO_LOTE9.md
(definición congelada `edgelab/generador_prior/lote9_intradia.py`, VERSION lote9_intradia_20261212). Corre en Kaggle, sólo con días
DESC de HOLDOUT-A5 filtrados en pyarrow antes de leer y un assert por sesión.

Reusa, sin cambiar parámetros: la fábrica de FundedSync por el kernel de `tools/m1_largo.py` (`_kernel_fs`, `_sesion`, `atr20`), las
configuraciones de fábrica de R y Z de `tools/neto_pistas.py`, el quiebre de T de `tools/t_regimen.py`, Franklin de
`edgelab/research/estrategias_scrapeadas.py`, el calendario FOMC limpio de `tools/pre_fomc_limpio_20261127.py` (sus constantes) y los
empalmes de `edgelab/metasimu/roll_nt8.py`. La fricción es la de cada micro (`costos.friccion_rt_puntos`, fijada en FRIC; un test la
compara).

K68: excluye — toda operación cuya sesión CME es la de un empalme (`roll_nt8.detectar_rolls`) se descarta, también en los placebos; las
dos lecturas que cruzan la reapertura (el cierre previo de la salida con el día y la madre de 24 h del pre-FOMC) usan sólo sesiones sin
empalme, y el ATR20 usa el rango de cada sesión, sin el cierre previo.

  python tools/lote9_intradia_desc.py correr ES.parquet YM.parquet NQ.parquet GC.parquet calendario.parquet SALIDA

Escribe SALIDA/RESULTADO_LOTE9_INTRADIA.json (resumen por estrategia y placebos) y SALIDA/OPS_LOTE9_INTRADIA.csv (una fila por operación).
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

VERSION = "lote9_intradia_desc_20261212"
DEFINICION = "lote9_intradia_20261212"
MICRO = {"ES": "MES", "YM": "MYM", "NQ": "MNQ", "GC": "MGC"}
FRIC = {"ES": 1.155, "YM": 7.49, "NQ": 1.9775, "GC": 0.692}      # costos.friccion_rt_puntos(MICRO[x]), puntos por viaje
DESDE, HASTA = 20080101, 20260930
Z_DESDE = "2018-01-01"
STOP_K = 0.25                                                      # catástrofe de R y Z: 0,25 × ATR20 con el MAE (neto_pistas)
SEMILLA = 20261212
Phi = lambda z: 0.5 * (1.0 + erf(z / sqrt(2.0)))


# ------------------------------------------------------------------ datos: sólo DESC
SESIONES = ROOT / "config/lote9_intradia_desc_sesiones.json"     # tramos DESC precalculados: Kaggle no recibe el módulo de la partición


def sesiones_desc_a5(desde=DESDE, hasta=HASTA) -> set[int]:
    from edgelab.holdout import a5_bloque
    out, d = set(), dt.date(desde // 10000, desde // 100 % 100, desde % 100)
    fin = dt.date(hasta // 10000, hasta // 100 % 100, hasta % 100)
    while d <= fin:
        if d.weekday() < 5:
            f = int(d.strftime("%Y%m%d"))
            if a5_bloque(f) == "DESC": out.add(f)
        d += dt.timedelta(days=1)
    return out


def sesiones_desc(ruta: Path = SESIONES) -> set[int]:
    """Días hábiles DESC de A5 entre DESDE y HASTA, desde el JSON generado con `sesiones --write` (un test lo compara con a5_bloque).
    Con otra `ruta` lee los tramos de otro bloque con el mismo formato (lote10_som_rep: REP)."""
    out = set()
    for a, b in json.loads(Path(ruta).read_text(encoding="utf-8"))["tramos"]:
        d, fin = dt.date(a // 10000, a // 100 % 100, a % 100), dt.date(b // 10000, b // 100 % 100, b % 100)
        while d <= fin:
            if d.weekday() < 5: out.add(int(d.strftime("%Y%m%d")))
            d += dt.timedelta(days=1)
    return out


def tramos(desc: set[int]) -> list[tuple[int, int]]:
    """Corridas de días hábiles DESC consecutivos (un fin de semana no corta la corrida)."""
    dias = sorted(desc); out = []
    for f in dias:
        d = dt.date(f // 10000, f // 100 % 100, f % 100); prev = d - dt.timedelta(days=1)
        while prev.weekday() >= 5: prev -= dt.timedelta(days=1)
        if out and out[-1][1] == int(prev.strftime("%Y%m%d")): out[-1][1] = f
        else: out.append([f, f])
    return [tuple(x) for x in out]


def _ny(f: int, horas: float) -> pd.Timestamp:
    """Instante UTC (sin zona) de las 00:00 NY de la fecha f más `horas`."""
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=horas)
    return d.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def sesion(idx: pd.DatetimeIndex) -> np.ndarray:
    """Sesión CME (YYYYMMDD) de un índice en hora de NY: desde las 18:00 es el día siguiente (= m1_largo._sesion)."""
    return np.asarray((idx + pd.Timedelta(hours=6)).strftime("%Y%m%d"), dtype=np.int64)


def leer_desc(path, desc: set[int]) -> pd.DataFrame:
    """M1 de NT8 con sólo las sesiones DESC: filtro en pyarrow antes de pasar a pandas (cada corrida desde las 18:00 NY del día hábil
    previo hasta las 18:00 NY de su último día) y assert de que ninguna vela de otra sesión pasó. Índice en hora de NY sin zona."""
    import pyarrow as pa
    import pyarrow.dataset as pds
    import pyarrow.parquet as pq
    sch = pq.read_schema(path); meta = json.loads((sch.metadata or {}).get(b"pandas", b"{}") or b"{}")
    idx = [c for c in meta.get("index_columns", []) if isinstance(c, str)]
    col = "datetime" if "datetime" in sch.names else (idx[0] if idx else None)
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in tramos(desc):
        ini = pa.scalar(_ny(a, -6).value, type=pa.timestamp("ns")).cast(typ)
        fin = pa.scalar(_ny(b, 18).value, type=pa.timestamp("ns")).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else (expr | e)
    cols = [c for c in (col, "open", "high", "low", "close", "volume") if c in sch.names]
    T = pds.dataset(path, format="parquet").to_table(filter=expr, columns=cols).to_pandas()
    t = pd.DatetimeIndex(T[col] if col in T.columns else T.index)
    if t.tz is not None: t = t.tz_convert("UTC").tz_localize(None)
    ny = t.astype("datetime64[ns]").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    D = pd.DataFrame(dict(o=T.open.to_numpy(float), h=T.high.to_numpy(float), l=T.low.to_numpy(float), c=T.close.to_numpy(float),
                          v=(T.volume.to_numpy(float) if "volume" in T else np.ones(len(T)))), index=ny)
    D = D[np.isin(sesion(D.index), np.fromiter(desc, np.int64))].sort_index()
    D = D[~D.index.duplicated(keep="last")]
    assert set(np.unique(sesion(D.index)).tolist()) <= desc, "una vela fuera de DESC pasó el filtro"
    return D


def sesiones_empalme(D: pd.DataFrame, inst: str) -> set[int]:
    from edgelab.metasimu.roll_nt8 import detectar_rolls
    r = detectar_rolls(D, inst)
    return set(sesion(pd.DatetimeIndex(r.index)).tolist()) if len(r) else set()


# ------------------------------------------------------------------ fábricas
def correr_fs(D: pd.DataFrame, mod: str, cfg: dict, tick: float | None = None) -> pd.DataFrame:
    """Un módulo de FundedSync con la conversión de neto_pistas._ops: entrada, salida, lado, pnl y MAE en puntos. `tick` (lote 10, V en
    otros mercados): el tick del mercado para el redondeo de la fábrica; sin él, el de NQ como siempre."""
    from m1_largo import _kernel_fs
    ns = _kernel_fs(0.0); F = ns["F"]; kw = {} if tick is None else dict(tick_size=float(tick))
    ms = F.build_multi_series(F.load_m1_data(ns["a_utc"](D), end="2026-10-01"), tz_input="UTC", **kw)
    x = F.correr_modulo(mod, ms, **cfg)
    if not len(x):
        return pd.DataFrame(columns=["ses", "t_in", "t_out", "side", "p_in", "p_out", "pnl", "mae", "entry_name", "exit_name"])
    a_ny = lambda s: pd.to_datetime(s, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    pp = pd.to_numeric(x.pnl_pts, errors="coerce"); pu = pd.to_numeric(x.pnl_usd, errors="coerce")
    pv = float((pu / pp).replace([np.inf, -np.inf], np.nan).dropna().median())
    ti = a_ny(x.entry_time_utc)
    return pd.DataFrame(dict(ses=sesion(pd.DatetimeIndex(ti)), t_in=ti.values, t_out=a_ny(x.exit_time_utc).values,
                             side=x.side.to_numpy(int), p_in=pd.to_numeric(x.entry_price).to_numpy(float),
                             p_out=pd.to_numeric(x.exit_price).to_numpy(float), pnl=pp.to_numpy(float),
                             mae=(pd.to_numeric(x.mae_usd, errors="coerce").abs() / pv).to_numpy(float),
                             entry_name=x.entry_name.astype(str).to_numpy(), exit_name=x.exit_name.astype(str).to_numpy()))


def riesgo_t(D: pd.DataFrame) -> pd.Series:
    """Riesgo inicial de T por fecha NY: clip(rango 09:30–09:45 × 1,25, 2, 100) (fundedsync_main._orb_t)."""
    from m1_largo import _kernel_fs
    r = _kernel_fs(0.0)["_orb_t"](D)
    r.index = np.asarray(pd.DatetimeIndex(r.index).strftime("%Y%m%d"), dtype=np.int64)
    return r


def ops_t(D, inst):
    o = correr_fs(D, "T", {}); fr = FRIC[inst]
    o["riesgo"] = riesgo_t(D).reindex(np.asarray(pd.DatetimeIndex(o.t_in).strftime("%Y%m%d"), dtype=np.int64)).to_numpy(float)
    o["bruto"] = o.pnl / o.riesgo; o["costo"] = fr / o.riesgo; o["R"] = o.bruto - o.costo
    return o


def ops_rz(D, inst, mod, extra=None):
    """R o Z de fábrica (con `extra`, la fábrica con esos campos cambiados: lo usa el lote 10 para apagar un filtro)."""
    from m1_largo import atr20
    from neto_pistas import FABRICA, _cfg
    o = correr_fs(D, mod, {**_cfg(mod, FABRICA[mod]), **(extra or {})}); fr = FRIC[inst]
    a = atr20(D); a.index = np.asarray(pd.DatetimeIndex(a.index).strftime("%Y%m%d"), dtype=np.int64)
    s = STOP_K * a.reindex(o.ses).to_numpy(float); res = np.where(o.mae.to_numpy(float) >= s, -s, o.pnl.to_numpy(float))
    o["riesgo"] = s; o["bruto"] = res / s; o["costo"] = fr / s; o["R"] = o.bruto - o.costo
    return o


# ------------------------------------------------------------------ precios por minuto
class Minutos:
    """Apertura y cierre de cada vela por (fecha NY, minuto del día)."""

    def __init__(self, D: pd.DataFrame):
        f = np.asarray(D.index.strftime("%Y%m%d"), dtype=np.int64); m = (D.index.hour * 60 + D.index.minute).to_numpy()
        self.o = pd.Series(D.o.to_numpy(float), index=pd.MultiIndex.from_arrays([f, m]))
        self.c = pd.Series(D.c.to_numpy(float), index=pd.MultiIndex.from_arrays([f, m]))
        self.o = self.o[~self.o.index.duplicated()]; self.c = self.c[~self.c.index.duplicated()]
        self.fechas = np.unique(f)
        rth = (m >= 570) & (m < 960); self.rth = np.unique(f[rth])

    def ap(self, f, m):
        return float(self.o.get((int(f), int(m)), np.nan))

    def ci(self, f, m):
        return float(self.c.get((int(f), int(m)), np.nan))

    def ultimo_cierre(self, f, m_hasta):
        """Cierre de la última vela de la fecha f con minuto ≤ m_hasta (desde las 09:30)."""
        try: s = self.c.loc[int(f)]
        except KeyError: return np.nan
        s = s[(s.index >= 570) & (s.index <= m_hasta)]
        return float(s.iloc[-1]) if len(s) else np.nan

    def dia_previo(self, f):
        """Fecha NY con RTH inmediatamente anterior a f, sólo si está cargada y a ≤ 4 días (si el día hábil previo no es DESC, no hay)."""
        a = self.rth[self.rth < f]
        if not len(a): return None
        d0 = dt.date(int(a[-1]) // 10000, int(a[-1]) // 100 % 100, int(a[-1]) % 100); d1 = dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100)
        return int(a[-1]) if (d1 - d0).days <= 4 else None

    def cierre_previo(self, f, m_hasta=959):
        g = self.dia_previo(f)
        return self.ultimo_cierre(g, m_hasta) if g is not None else np.nan


# ------------------------------------------------------------------ estrategia 4: salida a favor del día
def franklin_ops(D: pd.DataFrame) -> pd.DataFrame:
    """Franklin (celda 2R: 16:00 o 2R) con la fecha, lado, entrada y riesgo, re-simulado como en `estrategias_scrapeadas.franklin`."""
    from edgelab.research import estrategias_scrapeadas as E
    ctx = E.ctx_de_m1(D); F = E.franklin(ctx)
    return F[F.celda.map(lambda c: c[0] == "2R")].reset_index(drop=True) if len(F) else F


def salida_con_el_dia_franklin(D: pd.DataFrame, inst: str) -> pd.DataFrame:
    from edgelab.research import estrategias_scrapeadas as E
    ctx = E.ctx_de_m1(D); o, h, l, c = ctx["o"], ctx["h"], ctx["l"], ctx["c"]; m, f, _ = E._hora(ctx, "America/New_York")
    F = franklin_ops(D); P = Minutos(D); filas = []
    for r in F.itertuples():
        ix = np.flatnonzero(f == r.fecha); mm = m[ix]
        k = ix[mm == 599]; k1529 = ix[mm == 929]; k1530 = ix[mm == 930]
        if not (len(k) and len(k1529) and len(k1530)): continue
        k, k1529, k1530 = int(k[0]), int(k1529[0]), int(k1530[0]); p = float(c[k]); d = int(r.lado)
        b, mot = E._sim_velas(o, h, l, c, k + 1, p, d, r.riesgo, 2 * r.riesgo, None, k1529)
        if mot != 3: continue                                          # ya salió por stop u objetivo antes de las 15:30
        c_prev = P.cierre_previo(r.fecha)
        if not np.isfinite(c_prev): continue
        r1 = float(c[k1529]) / c_prev - 1.0
        nueva = d * (float(o[k1530]) - p) if d * r1 < 0 else r.bruto
        filas.append(dict(estrategia="FRANKLIN_T__SALIDA_CON_EL_DIA", inst=inst, madre="FRANKLIN", ses=int(r.fecha), side=d,
                          en_contra=bool(d * r1 < 0), riesgo=float(r.riesgo), bruto_fabrica=float(r.bruto) / r.riesgo,
                          bruto_nuevo=float(nueva) / r.riesgo, R=(float(nueva) - float(r.bruto)) / r.riesgo))
    return pd.DataFrame(filas)


def salida_con_el_dia_t(D: pd.DataFrame, T: pd.DataFrame, inst: str) -> pd.DataFrame:
    P = Minutos(D); filas = []
    for r in T.itertuples():
        ti, to = pd.Timestamp(r.t_in), pd.Timestamp(r.t_out); fny = int(ti.strftime("%Y%m%d"))
        if not (ti.hour * 60 + ti.minute < 930 and (to.hour * 60 + to.minute > 930 or to.normalize() > ti.normalize())): continue
        if not np.isfinite(r.riesgo) or r.riesgo <= 0: continue
        c1529 = P.ci(fny, 929); o1530 = P.ap(fny, 930)
        c_prev = P.cierre_previo(fny)
        if not (np.isfinite(c1529) and np.isfinite(o1530) and np.isfinite(c_prev)): continue
        r1 = c1529 / c_prev - 1.0; d = int(r.side)
        nueva = d * (o1530 - r.p_in) if d * r1 < 0 else r.pnl
        filas.append(dict(estrategia="FRANKLIN_T__SALIDA_CON_EL_DIA", inst=inst, madre="T", ses=int(r.ses), side=d,
                          en_contra=bool(d * r1 < 0), riesgo=float(r.riesgo), bruto_fabrica=float(r.pnl) / r.riesgo,
                          bruto_nuevo=float(nueva) / r.riesgo, R=(float(nueva) - float(r.pnl)) / r.riesgo))
    return pd.DataFrame(filas)


# ------------------------------------------------------------------ estrategia 5: mañana del día FOMC
def fomc_eventos(path_cal) -> pd.DataFrame:
    cal = pd.read_parquet(path_cal); cal.index = pd.to_datetime(cal.index).normalize()
    st = cal[cal["is_fomc_statement_day"] & (cal.index >= "2008-01-01") & (cal.index < "2026-10-01")].copy()
    st = st[~st.index.strftime("%Y-%m-%d").isin(EXCLUDE_UNSCHED)]
    sal = [1225 if d.strftime("%Y-%m-%d") in PRESS_1230 else (1410 if d < pd.Timestamp("2013-01-01") else 1355) for d in st.index]
    return pd.DataFrame(dict(fecha=np.asarray(st.index.strftime("%Y%m%d"), dtype=np.int64), salida=sal))


def pre_fomc(D: pd.DataFrame, inst: str, ev: pd.DataFrame, desc: set[int]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Intradía (09:30 → 5 min antes del comunicado) y madre de 24 h (misma hora del día hábil DESC previo → la del comunicado), ambas
    en unidades de ATR20 de la sesión (no tienen stop) y con un viaje de fricción del micro."""
    from m1_largo import atr20
    P = Minutos(D); a = atr20(D); a.index = np.asarray(pd.DatetimeIndex(a.index).strftime("%Y%m%d"), dtype=np.int64)
    fr = FRIC[inst]; intra, madre = [], []
    for e in ev.itertuples():
        if e.fecha not in desc: continue
        hh = e.salida // 100 * 60 + e.salida % 100; u = float(a.get(e.fecha, np.nan))
        if not (np.isfinite(u) and u > 0): continue
        p_in = P.ap(e.fecha, 570); p_out = P.ultimo_cierre(e.fecha, hh)
        if np.isfinite(p_in) and np.isfinite(p_out):
            intra.append(dict(estrategia="PRE_FOMC_INTRADIA", inst=inst, ses=int(e.fecha), side=1, riesgo=u,
                              bruto=(p_out - p_in) / u, costo=fr / u, R=(p_out - p_in - fr) / u))
        p0 = P.cierre_previo(e.fecha, hh)
        if np.isfinite(p0) and np.isfinite(p_out):
            madre.append(dict(estrategia="PRE_FOMC_24H_MADRE", inst=inst, ses=int(e.fecha), side=1, riesgo=u,
                              bruto=(p_out - p0) / u, costo=fr / u, R=(p_out - p0 - fr) / u))
    return pd.DataFrame(intra), pd.DataFrame(madre)


# Constantes del calendario limpio, copiadas de tools/pre_fomc_limpio_20261127.py (ese módulo lee datos locales al importarse sus
# dependencias); tests/test_lote9_intradia_desc.py exige que sean idénticas.
EXCLUDE_UNSCHED = {
    "2007-06-18", "2007-08-10", "2007-08-17", "2008-01-22", "2008-03-11", "2008-10-08", "2012-07-31", "2013-10-16", "2014-03-04",
    "2019-10-04", "2019-10-11", "2020-03-02", "2020-03-03", "2020-03-19", "2020-03-23", "2020-03-31", "2020-08-27", "2025-08-22",
}
PRESS_1230 = {"2011-04-27", "2011-06-22", "2011-11-02", "2012-01-25", "2012-04-25", "2012-06-20", "2012-09-13", "2012-12-12"}


# ------------------------------------------------------------------ placebos
def placebo_momento(O: pd.DataFrame, D: pd.DataFrame, dias: np.ndarray, rng) -> dict:
    """Cada operación, en otra sesión DESC del mismo mercado sin señal de la estrategia: mismo minuto de entrada y de salida, mismo lado y
    mismo riesgo. Bruto y neto en R."""
    if not len(O): return dict(n=0)
    P = Minutos(D); con = set(O.ses.tolist()); libres = np.array([x for x in dias if x not in con]); b, n = [], []
    if not len(libres): return dict(n=0)
    for r in O.itertuples():
        ti, to = pd.Timestamp(r.t_in), pd.Timestamp(r.t_out); f = int(rng.choice(libres))
        mi, mo = ti.hour * 60 + ti.minute, to.hour * 60 + to.minute
        if to.normalize() > ti.normalize(): continue
        pi, po = P.ap(f, mi), P.ap(f, mo)
        if not (np.isfinite(pi) and np.isfinite(po)) or not (r.riesgo > 0): continue
        x = r.side * (po - pi) / r.riesgo; b.append(x); n.append(x - r.costo)
    return dict(n=len(b), bruto=float(np.mean(b)) if b else None, R=float(np.mean(n)) if n else None)


def placebo_exposicion(O: pd.DataFrame, D: pd.DataFrame, dias: np.ndarray, riesgo_dia: pd.Series, fr: float) -> dict:
    """La franja de la estrategia (minuto mediano de entrada → de salida) comprada todos los días DESC, con el riesgo del día."""
    if not len(O): return dict(n=0)
    ti, to = pd.DatetimeIndex(O.t_in), pd.DatetimeIndex(O.t_out)
    mi, mo = int(np.median(ti.hour * 60 + ti.minute)), int(np.median(to.hour * 60 + to.minute))
    P = Minutos(D); b, n = [], []
    for f in dias:
        u = float(riesgo_dia.get(f, np.nan)); pi, po = P.ap(f, mi), P.ap(f, mo)
        if not (np.isfinite(u) and u > 0 and np.isfinite(pi) and np.isfinite(po)): continue
        b.append((po - pi) / u); n.append((po - pi - fr) / u)
    return dict(minuto_entrada=mi, minuto_salida=mo, n=len(b), bruto=float(np.mean(b)) if b else None, R=float(np.mean(n)) if n else None)


# ------------------------------------------------------------------ lectura
def meses_desc(desc: set[int], desde: str) -> list[str]:
    d0 = int(desde.replace("-", ""))
    return sorted({f"{f // 10000:04d}-{f // 100 % 100:02d}" for f in desc if f >= d0})


def resumen(O: pd.DataFrame, meses: list[str], col="R") -> dict:
    """Por operación y por mes (los meses DESC sin operaciones cuentan como cero)."""
    if O is None or not len(O): return dict(n=0)
    x = O[col].to_numpy(float); x = x[np.isfinite(x)]
    mes = pd.Series(O[col].to_numpy(float), index=[f"{s // 10000:04d}-{s // 100 % 100:02d}" for s in O.ses]).groupby(level=0).sum()
    mm = mes.reindex(meses).fillna(0.0).to_numpy(float)
    t_op = float(x.mean() / (x.std(ddof=1) / sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else None
    t_m = float(mm.mean() / (mm.std(ddof=1) / sqrt(len(mm)))) if len(mm) > 2 and mm.std(ddof=1) > 0 else None
    ee = float(mm.std(ddof=1) / sqrt(len(mm))) if len(mm) > 2 else None
    out = dict(n=int(len(x)), meses=len(meses), ops_mes=len(x) / max(len(meses), 1), R_op=float(x.mean()), t_op=t_op,
               R_mes=float(mm.mean()), t_mes=t_m, p_mes=(1 - Phi(t_m)) if t_m is not None else None,
               ic90_mes=[float(mm.mean() - 1.645 * ee), float(mm.mean() + 1.645 * ee)] if ee else None,
               meses_pos=float((mm > 0).mean()), peor_mes=float(mm.min()), mejor_mes=float(mm.max()),
               sin_mejor_mes=float((mm.sum() - mm.max()) / max(len(mm), 1)))
    if "bruto" in O and "costo" in O:
        out.update(bruto_op=float(O.bruto.mean()), costo_op=float(O.costo.mean()),
                   puerta_costo=bool(O.bruto.mean() >= 2 * O.costo.mean()))
    return out


def bh(ps: dict, q=0.10) -> list[str]:
    k = [x for x in ps if ps[x] is not None]; p = np.array([ps[x] for x in k]); o = np.argsort(p); m = len(p); ok = set()
    for i in range(m - 1, -1, -1):
        if p[o[i]] <= q * (i + 1) / m:
            ok = {k[j] for j in o[: i + 1]}; break
    return sorted(ok)


# ------------------------------------------------------------------ corrida
def correr(p_es, p_ym, p_nq, p_gc, p_cal, salida):
    t0 = time.time(); salida = Path(salida); salida.mkdir(parents=True, exist_ok=True)
    from t_regimen import QUIEBRE
    rng = np.random.default_rng(SEMILLA)
    desc = sesiones_desc(); rutas = dict(ES=p_es, YM=p_ym, NQ=p_nq, GC=p_gc)
    DD = {k: leer_desc(v, desc) for k, v in rutas.items()}
    EMP = {k: sesiones_empalme(D, k) for k, D in DD.items()}
    for k, D in DD.items(): print(f"[{time.time() - t0:6.0f}s] {k} {len(D)} velas DESC, {len(EMP[k])} empalmes", flush=True)
    dias = {k: np.array(sorted(set(sesion(D.index).tolist()) - EMP[k])) for k, D in DD.items()}
    ops, res, plac = [], {}, {}

    def limpiar(O, k, desde):
        O = O[(O.ses >= int(desde.replace("-", ""))) & ~O.ses.isin(EMP[k]) & np.isfinite(O.R) & (O.riesgo > 0)].copy()
        assert O.ses.isin(list(desc)).all(), "operación fuera de DESC"
        return O

    T, RZ = {}, {}
    for k in ("ES", "YM", "NQ"):
        T[k] = limpiar(ops_t(DD[k], k), k, QUIEBRE).assign(estrategia="T__ES_YM" if k != "NQ" else "T_NQ_MADRE", inst=k)
        print(f"[{time.time() - t0:6.0f}s] T {k} {len(T[k])}", flush=True)
    for k in ("ES", "YM"):
        RZ[("R", k)] = limpiar(ops_rz(DD[k], k, "R"), k, "2008-01-01").assign(estrategia="R_ATRPHASE__ES_YM", inst=k)
        print(f"[{time.time() - t0:6.0f}s] R {k} {len(RZ[('R', k)])}", flush=True)
    RZ[("Z", "ES")] = limpiar(ops_rz(DD["ES"], "ES", "Z"), "ES", Z_DESDE).assign(estrategia="Z_BANDA__ES", inst="ES")
    print(f"[{time.time() - t0:6.0f}s] Z ES {len(RZ[('Z', 'ES')])}", flush=True)

    m_t, m_r, m_z = meses_desc(desc, QUIEBRE), meses_desc(desc, "2008-01-01"), meses_desc(desc, Z_DESDE)
    canasta = {"T__ES_YM": (pd.concat([T["ES"], T["YM"]]), m_t, {k: T[k] for k in ("ES", "YM")}),
               "R_ATRPHASE__ES_YM": (pd.concat([RZ[("R", "ES")], RZ[("R", "YM")]]), m_r, {k: RZ[("R", k)] for k in ("ES", "YM")}),
               "Z_BANDA__ES": (RZ[("Z", "ES")], m_z, {"ES": RZ[("Z", "ES")]})}
    from m1_largo import atr20
    for nom, (O, meses, por) in canasta.items():
        res[nom] = dict(canasta=resumen(O, meses), por_mercado={k: resumen(v, meses) for k, v in por.items()})
        plac[nom] = {}
        for k, v in por.items():
            inv = v.assign(bruto=-v.bruto, R=-v.bruto - v.costo)
            if nom.startswith("T"): rd = riesgo_t(DD[k])
            else:
                a = atr20(DD[k]); a.index = np.asarray(pd.DatetimeIndex(a.index).strftime("%Y%m%d"), dtype=np.int64); rd = STOP_K * a
            d0 = int((QUIEBRE if nom.startswith("T") else (Z_DESDE if nom.startswith("Z") else "2008-01-01")).replace("-", ""))
            dd = dias[k][dias[k] >= d0]
            plac[nom][k] = dict(direccion=resumen(inv, meses), momento=placebo_momento(v, DD[k], dd, rng),
                                exposicion=placebo_exposicion(v, DD[k], dd, rd, FRIC[k]))
        ops.append(O)
    res["T_NQ_MADRE"] = dict(canasta=resumen(T["NQ"], m_t)); ops.append(T["NQ"])
    print(f"[{time.time() - t0:6.0f}s] T, R, Z listos", flush=True)

    S4 = []
    for k in ("NQ", "ES"):
        x = salida_con_el_dia_franklin(DD[k], k)
        if len(x): S4.append(x[~x.ses.isin(EMP[k])])
    x = salida_con_el_dia_t(DD["NQ"], T["NQ"], "NQ")
    if len(x): S4.append(x)
    S4 = pd.concat(S4) if S4 else pd.DataFrame(columns=["ses", "R"])
    assert S4.ses.isin(list(desc)).all()
    m_f = meses_desc(desc, "2008-01-01")
    res["FRANKLIN_T__SALIDA_CON_EL_DIA"] = dict(
        diferencia_pareada=resumen(S4, m_f), abiertas_1530=int(len(S4)), en_contra=int(S4.en_contra.sum()) if len(S4) else 0,
        por_madre={g: resumen(v, m_f) for g, v in S4.groupby(["madre", "inst"]).__iter__()} if len(S4) else {},
        dif_en_contra=float(S4[S4.en_contra].R.mean()) if len(S4) and S4.en_contra.any() else None)
    res["FRANKLIN_T__SALIDA_CON_EL_DIA"]["por_madre"] = {f"{a}_{b}": v for (a, b), v in res["FRANKLIN_T__SALIDA_CON_EL_DIA"]["por_madre"].items()}
    ops.append(S4.assign(estrategia="FRANKLIN_T__SALIDA_CON_EL_DIA"))
    print(f"[{time.time() - t0:6.0f}s] salida con el día: {len(S4)} abiertas a las 15:30", flush=True)

    ev = fomc_eventos(p_cal); I, M = [], []
    for k in ("ES", "NQ", "YM", "GC"):
        a, b = pre_fomc(DD[k], k, ev, desc - EMP[k]); I.append(a); M.append(b)
    I, M = pd.concat(I), pd.concat(M); m_p = meses_desc(desc, "2008-01-01")
    res["PRE_FOMC_INTRADIA"] = dict(canasta=resumen(I, m_p), madre_24h=resumen(M, m_p),
                                   por_mercado={k: resumen(v, m_p) for k, v in I.groupby("inst")},
                                   madre_por_mercado={k: resumen(v, m_p) for k, v in M.groupby("inst")},
                                   eventos=int(I.ses.nunique()))
    Ii = I.assign(bruto=-I.bruto, R=-I.bruto - I.costo)
    plac["PRE_FOMC_INTRADIA"] = dict(direccion=resumen(Ii, m_p))
    ops += [I, M]

    ps = {"T__ES_YM": res["T__ES_YM"]["canasta"].get("p_mes"), "R_ATRPHASE__ES_YM": res["R_ATRPHASE__ES_YM"]["canasta"].get("p_mes"),
          "Z_BANDA__ES": res["Z_BANDA__ES"]["canasta"].get("p_mes"),
          "FRANKLIN_T__SALIDA_CON_EL_DIA": res["FRANKLIN_T__SALIDA_CON_EL_DIA"]["diferencia_pareada"].get("p_mes"),
          "PRE_FOMC_INTRADIA": res["PRE_FOMC_INTRADIA"]["canasta"].get("p_mes")}
    out = dict(version=VERSION, definicion=DEFINICION, preregistro="docs/research/ideas_baratas_20261212/PREREGISTRO_LOTE9.md",
               friccion_puntos=FRIC, micros=MICRO, sesiones_desc=len(desc), empalmes={k: len(v) for k, v in EMP.items()},
               resultados=res, placebos=plac, p_mes=ps, nominadas_bh_q010=bh(ps),
               no_medidas=dict(C2VZ_GLOBEX__STOP_ANCHO="sólo forward en papel (pre-registro)",
                               FRANKLIN__EMD_COSTO_REAL="sin prueba; el spread de EMD sigue ESTIMADO en costos (K33), no hay fricción medida"),
               segundos=round(time.time() - t0))
    (salida / "RESULTADO_LOTE9_INTRADIA.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False))
    cols = ["estrategia", "inst", "ses", "side", "riesgo", "bruto", "costo", "R"]
    pd.concat([o.reindex(columns=cols + [c for c in ("madre", "en_contra", "bruto_fabrica", "bruto_nuevo") if c in o]) for o in ops]
              ).to_csv(salida / "OPS_LOTE9_INTRADIA.csv", index=False)
    print("listo", json.dumps(ps), flush=True)


EMBEBER = ["edgelab/instruments.py", "edgelab/research/estrategias_scrapeadas.py", "edgelab/metasimu/roll_nt8.py",
           *sorted(str(x.relative_to(ROOT)) for x in (ROOT / "edgelab/research/fundedsyncstack").glob("*.py")),
           "tools/m1_largo.py", "tools/neto_pistas.py", "tools/t_regimen.py", "tools/kaggle_grilla/fundedsync_main.py",
           "tools/lote9_intradia_desc.py", "config/lote9_intradia_desc_sesiones.json"]
ARCH = ("ES_M1_nonadj_utc.parquet", "YM_M1_nonadj_utc.parquet", "NQ_M1_nonadj_utc.parquet", "GC_M1_nonadj_utc.parquet",
        "us_market_events_calendar_2006_2026.parquet")


def kernel(commit: str) -> str:
    """Script de Kaggle (PREREGISTRO_LOTE9): baja el código del commit (tools/kaggle_leer_salida.armar) y, antes, carga como
    `edgelab.holdout` el módulo de la frontera (sólo constantes y funciones, sin datos), igual que tools/fundedsync_cadena.py,
    porque paridad_vendedor lo importa. Valida con puerta_kernel antes de devolverlo."""
    sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT))
    from kaggle_leer_salida import armar
    from edgelab.research.puerta_kernel import validar_script_kernel
    ruta = "edgelab/holdout.py"
    import hashlib
    sha = hashlib.sha256((ROOT / ruta).read_bytes()).hexdigest()
    pre = ("# EdgeLab lote intradía sin IBS, sólo DESC (docs/research/ideas_baratas_20261212/PREREGISTRO_LOTE9.md)\n"
           "import hashlib, sys, types, urllib.request\n"
           f"_src = urllib.request.urlopen('https://raw.githubusercontent.com/Nicodelcampo/EdgeLab/{commit}/{ruta}', timeout=60).read()\n"
           f"assert hashlib.sha256(_src).hexdigest() == '{sha}', 'frontera distinta'\n"
           "_m = types.ModuleType('edgelab.holdout'); sys.modules['edgelab.holdout'] = _m\n"
           f"exec(compile(_src.decode('utf-8'), {ruta!r}, 'exec'), _m.__dict__)\n")
    cmd = "tools/lote9_intradia_desc.py correr " + " ".join("{ENTRADA}/" + a for a in ARCH) + " {SALIDA}"
    txt = pre + armar(EMBEBER, cmd, ["RESULTADO_LOTE9_INTRADIA.json"], [], commit=commit)
    errs = validar_script_kernel(txt, require_canonical=True)
    if errs: raise SystemExit("puerta_kernel: " + "; ".join(errs))
    return txt

if __name__ == "__main__":
    if sys.argv[1] == "sesiones":
        tx = json.dumps(dict(desde=DESDE, hasta=HASTA, origen="edgelab.holdout.a5_bloque == DESC, días hábiles",
                             tramos=[list(t) for t in tramos(sesiones_desc_a5())]), indent=0)
        if "--write" in sys.argv: SESIONES.write_text(tx + "\n", encoding="utf-8")
        else: print(tx)
    elif sys.argv[1] == "correr":
        correr(*sys.argv[2:8])
    elif sys.argv[1] == "kernel":
        print(kernel(sys.argv[2]))
