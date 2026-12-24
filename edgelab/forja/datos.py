"""Velas de 5 minutos por sesión CME [sesión, 276, OHLCV] desde los parquet M1. Nada desde 2026-09-30 22:00 UTC.

K68: intrasesión — precios sin ajustar; ninguna operación cruza la reapertura de las 18:00 de Nueva York. Dos límites: la ventana ASIA (19:00 a 01:30)
puede contener el empalme de NT8 (22:00–23:00) y meter ese salto en una ganancia las noches de cambio de contrato; y los niveles y factores de ayer
pueden quedar corridos en esas fechas.
"""
from __future__ import annotations

import functools
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import HOLDOUT_APERTURA_UTC_NS, mascara_a5_desc

CLASES = {"IDX": ("ES", "NQ", "YM", "RTY", "EMD", "NKD"), "MET": ("GC", "SI", "HG"), "ENE": ("CL", "NG"), "BON": ("ZN", "ZB"), "FX": ("6E", "6B", "6J")}
MERCADOS = tuple(m for c in CLASES.values() for m in c)
CLASE = {m: c for c, ms in CLASES.items() for m in ms}
NB = 276


def _armar(ruta: Path) -> tuple[np.ndarray, np.ndarray]:
    import pyarrow.parquet as pq

    fin = HOLDOUT_APERTURA_UTC_NS // 60_000_000_000; ini = pd.Timestamp("2007-06-01").value // 60_000_000_000; T, V = [], []
    for lote in pq.ParquetFile(ruta).iter_batches(1_000_000):
        d = lote.to_pandas().reset_index(); d.columns = [str(c).lower() for c in d.columns]
        s = d[next(c for c in d if str(d[c].dtype).startswith("datetime"))]; s = s.dt.tz_convert("UTC").dt.tz_localize(None) if s.dt.tz is not None else s
        m = s.to_numpy().astype("datetime64[m]").astype("int64"); k = (m >= ini) & (m < fin)     # el parquet m1nt8 rotula cada vela por su INICIO (la de 09:30 trae el volumen de la apertura)
        if k.any(): T.append(m[k]); V.append(d.loc[k, ["open", "high", "low", "close", "volume"]].to_numpy("float32"))
    m, v = np.concatenate(T), np.concatenate(V); h, inv = np.unique(m // 60, return_inverse=True); u = pd.DatetimeIndex((h * 3600).astype("datetime64[s]"))
    ny = (u.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) - u).total_seconds().to_numpy() // 60
    loc = m + ny[inv].astype("int64") + 360; dia, b = loc // 1440, loc % 1440; ok = b < 1380; dia, b, v = dia[ok], b[ok], v[ok]
    o = np.argsort(dia * 1440 + b, kind="stable"); dia, b, v = dia[o], b[o], v[o]
    S, r = np.unique(dia, return_inverse=True); llena = np.bincount(r) >= 400; q = llena[r]; r = (np.cumsum(llena) - 1)[r[q]]; b5, v = b[q] // 5, v[q]
    c = r * NB + b5; g, p = np.unique(c, return_index=True); A = np.full((int(llena.sum()) * NB, 5), np.nan, "float32"); f = np.r_[p[1:], len(c)] - 1
    A[g, 0], A[g, 3] = v[p, 0], v[f, 3]; A[g, 1], A[g, 2] = np.maximum.reduceat(v[:, 1], p), np.minimum.reduceat(v[:, 2], p); A[g, 4] = np.add.reduceat(v[:, 4], p)
    ses = pd.DatetimeIndex((S[llena] * 86400).astype("datetime64[s]")).strftime("%Y%m%d").astype(int).to_numpy(); return ses, A.reshape(-1, NB, 5)


def presentes(origen) -> tuple[str, ...]:
    """Mercados que tienen velas en esa carpeta: no todos los depósitos traen los mismos."""
    return tuple(m for m in MERCADOS if (Path(origen) / f"{m}_M1_nonadj_utc.parquet").exists())


def velas(m: str, origen: Path, cache: Path) -> tuple[np.ndarray, np.ndarray]:
    f = Path(cache) / f"{m}_inicio.npz"     # otro nombre: los cachés viejos quedaron un minuto adelantados
    if not f.exists():
        ses, A = _armar(Path(origen) / f"{m}_M1_nonadj_utc.parquet"); f.parent.mkdir(parents=True, exist_ok=True); np.savez(f, ses=ses, A=A)
    z = np.load(f); return z["ses"], z["A"]


@functools.lru_cache(None)
def _calendario() -> tuple[np.ndarray, np.ndarray]:
    cal = pd.date_range("2006-01-01", "2026-09-30"); k = (cal.year * 10000 + cal.month * 100 + cal.day).to_numpy(); desc = mascara_a5_desc(k)
    ym = np.unique(k[desc] // 100); ex = [int(q) for y in np.unique(ym // 100) for i, q in enumerate(ym[ym // 100 == y]) if (3 * i + y) % 7 < 3]
    return k, np.where(desc & (k >= 20080101), np.where(np.isin(k // 100, ex), 2, 1), 0)


def particion(ses: np.ndarray) -> np.ndarray:
    """0 = no se mide, 1 = taller, 2 = examen. Sólo meses DESC desde 2008; un tercio de los meses de cada año queda de examen."""
    k, p = _calendario(); ses = np.asarray(ses); i = np.minimum(np.searchsorted(k, ses), len(k) - 1); return np.where(k[i] == ses, p[i], 0)


def vix(origen: Path):
    """(fechas, [cierre, cierre / media de 10]). Se usa siempre el cierre de una fecha anterior a la sesión."""
    f = Path(origen) / "cboe_volatility_daily.parquet"
    if not f.exists(): return None
    d = pd.read_parquet(f).reset_index()[["date", "vix_close"]].dropna(); k = pd.to_datetime(d["date"]).dt.strftime("%Y%m%d").astype(int).to_numpy(); d = d[k < 20261001]; k = k[k < 20261001]; o = np.argsort(k); v = d["vix_close"].to_numpy(float)[o]
    return k[o], np.stack([v, v / pd.Series(v).rolling(10).mean().to_numpy()])
