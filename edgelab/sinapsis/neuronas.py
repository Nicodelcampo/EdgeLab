"""Neuronas: los estados del mercado que ya se conocen a las 18:00 de Nueva York, antes de que abra la sesión.

Cada serie se lleva a su puesto contra el último año (sólo con pasado, entre -1 y 1) y da dos neuronas: `+` dispara en el cuarto más alto y `-` en el más
bajo. El calendario dispara tal cual. Las series externas usan el último cierre con fecha estrictamente anterior a la sesión. Sólo sesiones DESC de A5.
K68: excluye. Los cambios de un día al otro usan la tabla de sesiones ya ajustada y sólo pares contiguos."""
from __future__ import annotations

import hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

CLASES = {"INDICES": ("ES", "NQ", "YM", "RTY", "EMD"), "METALES": ("GC", "SI", "HG"), "ENERGIA": ("CL", "NG"), "BONOS": ("ZN", "ZB"), "DIVISAS": ("6E", "6B")}


def puesto(x: pd.Series, n: int = 252, minimo: int = 60) -> pd.Series:
    """Puesto de cada dato entre los últimos `n`, llevado a [-1, 1]. Sólo mira atrás."""
    return x.rolling(n, min_periods=minimo).rank(pct=True) * 2 - 1


def _mercado(sym: str) -> tuple[str, pd.DataFrame]:
    from edgelab.sdk import senales as Q
    M = Q.cargar(sym); S = M.S; r = (S.h - S.l).to_numpy(float); u = np.full(len(r), np.nan); corte = np.maximum.accumulate(np.where(~M.contigua, np.arange(len(r)), 0))
    for i in range(1, len(r)):
        w = r[max(corte[i], i - 20):i]; w = w[np.isfinite(w)]
        if len(w) >= 10: u[i] = w.mean()
    D = {"ses": M.ses}
    c, h, l = (S[k].to_numpy(float) for k in "chl"); d1 = np.r_[np.nan, np.diff(c)]; d1[~M.contigua] = np.nan
    f = {"cambio": d1 / u, "ibs": (c - l) / np.where(h > l, h - l, np.nan), "rango": r / u}
    s3 = pd.Series(d1).rolling(3, min_periods=3).sum().to_numpy() / u; f["cambio3"] = s3
    for k, v in f.items(): D[k] = M.previo(v)
    return sym, pd.DataFrame(D).set_index("ses")


def _externas(raiz: Path) -> tuple[pd.DataFrame, dict[str, str]]:
    """Series diarias al cierre de cada fecha, ya en puestos, y la familia de cada una."""
    corte = pd.Timestamp("2026-10-01"); V = pd.read_parquet(raiz / "m1nt8" / "cboe_volatility_daily.parquet"); V.index = pd.to_datetime(V.index).tz_localize(None); V = V[V.index < corte].sort_index()

    def etf(k: str) -> pd.Series:
        d = pd.read_parquet(raiz / "macro_risk_premia" / f"{k}.parquet")["val"].astype(float); d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
        d = d.sort_index(); return d[d.index < corte].dropna()
    P = pd.DataFrame({p.stem: etf(p.stem) for p in sorted((raiz / "macro_risk_premia").glob("*.parquet"))}); X: dict[str, pd.Series] = {}; F: dict[str, str] = {}
    def pon(fam: str, n: str, s: pd.Series) -> None:
        X[n] = puesto(s.dropna()); F[n] = fam
    v = V["vix_close"]; pon("MIEDO", "vix", v); pon("MIEDO", "vix_salto", v / v.shift(1)); pon("MIEDO", "vix_sobre_media", v / v.rolling(10).mean()); pon("MIEDO", "vix9d_vix", V["vix9d_close"] / v)
    pon("MIEDO", "vix_cierra_alto", (v - V["vix_low"]) / (V["vix_high"] - V["vix_low"]).replace(0, np.nan)); pon("MIEDO", "vxn_vix", V["vxn_close"] / v); pon("MIEDO", "gvz", V["gvz_close"]); pon("MIEDO", "gvz_salto", V["gvz_close"] / V["gvz_close"].shift(1))
    if "IDX_VIX3M" in P: pon("MIEDO", "vix_vix3m", (v / P["IDX_VIX3M"]))
    sub = lambda a, b, n: (P[a].pct_change(n, fill_method=None) - P[b].pct_change(n, fill_method=None))
    for a, b in (("HYG", "IEF"), ("LQD", "IEF"), ("XLF", "SPY"), ("HYG", "SPY"), ("XLK", "SPY"), ("XLE", "SPY"), ("IYR", "SPY")):
        if a in P and b in P:
            for n in (1, 5): pon("CREDITO", f"{a}_{b}_{n}", sub(a, b, n))
    for a in ("TLT", "IEF", "UUP", "FXY", "TIP"):
        for n in (1, 5): pon("TASAS_DOLAR", f"{a}_{n}", P[a].pct_change(n, fill_method=None))
    if {"IDX_TNX", "IDX_IRX"} <= set(P): pon("TASAS_DOLAR", "pendiente", P["IDX_TNX"] - P["IDX_IRX"])
    for a in ("SPY", "GLD", "USO", "TLT", "FXE", "DBC", "EWJ", "EWG"):
        for n in (20, 60, 200): pon("TENDENCIA", f"{a}_{n}", P[a].pct_change(n, fill_method=None))
    return pd.DataFrame(X).sort_index(), F


def _calendario(ses: np.ndarray) -> pd.DataFrame:
    from edgelab.calendario_fomc import anuncios
    q = pd.DatetimeIndex(pd.to_datetime(ses.astype(str))); m = q.to_period("M").start_time
    habil = np.array([np.busday_count(a.date(), b.date()) for a, b in zip(m, q)]); falta = np.array([np.busday_count(a.date(), b.date()) for a, b in zip(q, q.to_period("M").end_time + pd.Timedelta(days=1))])
    D = {"primeros_dias": habil < 3, "ultimos_dias": falta <= 2, "mitad": (habil >= 8) & (habil <= 12), "vencimiento": (q.day >= 13) & (q.day <= 21) & ((q.day + 4 - q.dayofweek) // 7 == (14 + 4 - q.dayofweek) // 7),
         "fed": np.isin(ses, list(anuncios()))} | {f"dia_{n}": q.dayofweek == k for k, n in enumerate(("lunes", "martes", "miercoles", "jueves", "viernes"))}
    return pd.DataFrame({k: np.where(np.asarray(v), 1.0, 0.0) for k, v in D.items()}, index=ses)


def construir(raiz: Path, procesos: int = 3) -> tuple[pd.DataFrame, dict[str, str]]:
    """Neuronas por sesión (1 = dispara, 0 = no, o falta el dato) y la familia de razones de cada una."""
    with ProcessPoolExecutor(procesos) as ex: B = dict(ex.map(_mercado, [m for ms in CLASES.values() for m in ms]))
    ses = np.unique(np.concatenate([b.index.to_numpy() for b in B.values()])); t = pd.to_datetime(ses.astype(str)).to_numpy(); E, fam = _externas(raiz)
    k = np.searchsorted(E.index.to_numpy(), t, side="left") - 1; viejo = (t - E.index.to_numpy()[np.maximum(k, 0)]) / np.timedelta64(1, "D") > 5
    X = pd.DataFrame(E.to_numpy()[np.maximum(k, 0)], index=ses, columns=E.columns); X[(k < 0) | viejo] = np.nan; X = X.copy()
    for c, ms in CLASES.items():
        for f in ("cambio", "cambio3", "ibs", "rango"): X[f"{c}.{f}"] = puesto(pd.concat([B[m][f].reindex(ses) for m in ms], axis=1).mean(axis=1)); fam[f"{c}.{f}"] = "PRECIO"
    C = _calendario(ses); Z = pd.concat([(X > .5).astype(np.float32).add_suffix("+"), (X < -.5).astype(np.float32).add_suffix("-"), C.astype(np.float32)], axis=1)
    return Z, {n: fam.get(n[:-1], "CALENDARIO") if n[-1] in "+-" else "CALENDARIO" for n in Z}


def cargar(raiz: Path) -> tuple[pd.DataFrame, dict[str, str]]:
    """`construir`, guardado hasta que cambien los datos de mercado o este código."""
    fs = [Path(__file__), *(f for d in ("m1nt8", "macro_risk_premia") for f in sorted((raiz / "data" / d).glob("*.parquet")))]
    h = hashlib.sha256("".join(f"{f.name}:{f.stat().st_size}:{int(f.stat().st_mtime)}\n" for f in fs[1:]).encode() + fs[0].read_bytes()).hexdigest()[:16]; c = raiz / "data/sinapsis" / f"neuronas_{h}.pkl"
    if c.exists(): return pd.read_pickle(c)
    r = construir(raiz / "data"); c.parent.mkdir(parents=True, exist_ok=True)
    for v in c.parent.glob("neuronas_*.pkl"): v.unlink()
    pd.to_pickle(r, c); return r
