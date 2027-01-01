"""Kit autocontenido para corridas en la nube (Colab / Kaggle) y local.

Sin dependencias externas fuera de stdlib + numpy + pandas (+ pyarrow opcional al leer parquet).
Puede subirse solo a `/content/edgelab_cloud_kit.py` desde `tools/colab_runner.py`.
"""
from __future__ import annotations

import gc
import hashlib
import math
import subprocess
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
HOLDOUT_UTC = pd.Timestamp("2026-09-30T22:00:00Z")
HOLDOUT_UTC_NS = int(HOLDOUT_UTC.value)
_A5_CACHE: dict[int, dict[int, str]] = {}


def a5_meses(anio: int) -> dict[int, str]:
    """Mapa mes (1..12) -> {'DESC','REP','HOLDOUT'} idéntico al sello A5 de EdgeLab."""
    anio_i = int(anio)
    if anio_i not in _A5_CACHE:
        sem = int.from_bytes(
            hashlib.sha256(f"{A5_SEMILLA}:{anio_i}".encode("utf-8")).digest()[:8],
            "little",
        )
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out: dict[int, str] = {}
        i = 0
        for nombre, k in A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[anio_i] = out
    return _A5_CACHE[anio_i]


def is_desc_ymd(ymd: int, min_ymd: int = 20060101, max_ymd: int = 20260930) -> bool:
    """True únicamente si AAAAMMDD pertenece a DESC A5 y es < 2026-10-01."""
    yi = int(ymd)
    if yi < min_ymd or yi > min(max_ymd, 20260930):
        return False
    return a5_meses(yi // 10000)[(yi // 100) % 100] == "DESC"


def is_desc_dt(dt: pd.Timestamp, min_date: str = "2006-01-01") -> bool:
    ts = pd.Timestamp(dt)
    if ts.tzinfo is not None:
        ts = ts.tz_convert("UTC").tz_localize(None)
    if ts >= pd.Timestamp("2026-10-01") or ts < pd.Timestamp(min_date):
        return False
    return a5_meses(ts.year)[ts.month] == "DESC"


def assert_only_desc(ymds: list[int] | np.ndarray, *, min_ymd: int = 20060101) -> None:
    """Falla duro si aparece cualquier fecha fuera de DESC A5 o >= 2026-10-01."""
    for y in ymds:
        if not is_desc_ymd(int(y), min_ymd=min_ymd):
            raise AssertionError(f"Fuga A5 detectada: fecha no-DESC o >= HOLDOUT ({y})")


def descargar_kaggle_archivo(slug: str, fname: str, out_dir: Path | str, *, unzip: bool = True) -> Path:
    """Descarga un archivo de un dataset privado de Kaggle vía CLI y descomprime si viene en .zip."""
    od = Path(out_dir)
    od.mkdir(parents=True, exist_ok=True)
    target = od / fname
    if target.exists() and target.stat().st_size > 0:
        return target
    subprocess.run(
        ["kaggle", "datasets", "download", "-d", slug, "-f", fname, "-p", str(od), "--force"],
        check=True,
    )
    zf = od / f"{fname}.zip"
    if unzip and zf.exists():
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(od)
        zf.unlink()
    if target.exists():
        return target
    hits = list(od.rglob(fname))
    if hits:
        return hits[0]
    raise FileNotFoundError(f"No se encontró {fname} tras bajar {slug} en {od}")


def normalizar_m1_ohlc(df: pd.DataFrame, *, holdout_utc: pd.Timestamp | None = None) -> pd.DataFrame:
    """Normaliza OHLC M1 (bid/ask mid o open/high/low/close) a UTC, dedup y corte estricto < HOLDOUT."""
    cols = {c.lower(): c for c in df.columns}
    tcol = next(
        (cols[k] for k in ("time_utc_ns", "ts_utc_ns", "time_utc", "datetime", "timestamp", "time") if k in cols),
        None,
    )
    if tcol is not None:
        raw_t = df[tcol]
        idx = pd.DatetimeIndex(pd.to_datetime(raw_t, unit="ns" if "ns" in tcol else None, utc=True))
    else:
        idx = pd.DatetimeIndex(df.index)
        idx = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")

    def _mid(b: str, a: str, fb: str) -> np.ndarray:
        if b in cols and a in cols:
            return 0.5 * (df[cols[b]].to_numpy(np.float64) + df[cols[a]].to_numpy(np.float64))
        return df[cols[fb]].to_numpy(np.float64)

    out = pd.DataFrame(
        {
            "open": _mid("bid_open", "ask_open", "open"),
            "high": _mid("bid_high", "ask_high", "high") if ("high" in cols or "bid_high" in cols) else _mid("bid_open", "ask_open", "open"),
            "low": _mid("bid_low", "ask_low", "low") if ("low" in cols or "bid_low" in cols) else _mid("bid_open", "ask_open", "open"),
            "close": _mid("bid_close", "ask_close", "close"),
        },
        index=idx,
    )
    if holdout_utc is None:
        holdout_utc = HOLDOUT_UTC
    out = out.loc[out.index < holdout_utc]
    out = out[~out.index.duplicated(keep="last")].sort_index()
    out = out[(out["open"] > 0) & (out["close"] > 0) & np.isfinite(out["open"]) & np.isfinite(out["close"])]
    return out


def cargar_m1_dukascopy(fuentes: list[tuple[str, str]], work_dir: Path | str, *, limpiar_archivo: bool = True) -> pd.DataFrame:
    """Descarga y cose varias fuentes parquet M1 (preferencia: las últimas pisan solapes) < HOLDOUT."""
    partes = []
    wd = Path(work_dir)
    for i, (slug, fname) in enumerate(fuentes):
        sub_dir = wd / f"src_{i}"
        fp = descargar_kaggle_archivo(slug, fname, sub_dir)
        partes.append(normalizar_m1_ohlc(pd.read_parquet(fp)))
        if limpiar_archivo:
            fp.unlink(missing_ok=True)
        gc.collect()
    if not partes:
        return pd.DataFrame(columns=["open", "high", "low", "close"])
    todo = pd.concat(partes)
    todo = todo[~todo.index.duplicated(keep="last")].sort_index()
    return todo.loc[todo.index < HOLDOUT_UTC]


def welch(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Diferencia de medias y t de Welch entre x e y."""
    xa = np.asarray(x, dtype=np.float64)
    ya = np.asarray(y, dtype=np.float64)
    xa = xa[np.isfinite(xa)]
    ya = ya[np.isfinite(ya)]
    if xa.size < 2 or ya.size < 2:
        return 0.0, 0.0
    diff = float(xa.mean() - ya.mean())
    se = math.sqrt(float(xa.var(ddof=1)) / xa.size + float(ya.var(ddof=1)) / ya.size)
    return diff, (diff / se if se > 0 else 0.0)


def p_desde_t_normal(t_val: float, *, two_sided: bool = True) -> float:
    """Aproximación normal limpia con math.erfc (cero dependencia de scipy)."""
    z = abs(float(t_val))
    p_one = 0.5 * math.erfc(z / math.sqrt(2.0))
    return min(1.0, 2.0 * p_one) if two_sided else p_one


def bh_fdr_desde_t(t_vals: list[float] | np.ndarray, *, two_sided: bool = True) -> list[float]:
    """Valores q de Benjamini-Hochberg a partir de una lista de estadísticos t."""
    arr = [float(x) if (x is not None and math.isfinite(float(x))) else 0.0 for x in t_vals]
    m = len(arr)
    if m == 0:
        return []
    pvals = [p_desde_t_normal(t, two_sided=two_sided) for t in arr]
    order = sorted(range(m), key=lambda i: pvals[i])
    q_raw = [0.0] * m
    prev = 1.0
    for rank_rev in range(m - 1, -1, -1):
        idx = order[rank_rev]
        rank = rank_rev + 1
        val = min(prev, pvals[idx] * m / rank)
        q_raw[idx] = val
        prev = val
    return [round(q, 6) for q in q_raw]


def resumen_operaciones(rows: list[dict[str, Any]], meta: dict[str, Any] | None = None, *, split_year: int = 2022) -> dict[str, Any] | None:
    """Resumen estándar de una lista de operaciones con net_bps, net2x_bps, gross_bps, entry_date."""
    if not rows:
        return None
    df = pd.DataFrame(rows)
    n = len(df)
    nb = df["net_bps"].to_numpy(np.float64)
    n2 = df["net2x_bps"].to_numpy(np.float64) if "net2x_bps" in df.columns else nb
    gb = df["gross_bps"].to_numpy(np.float64) if "gross_bps" in df.columns else nb
    mu = float(nb.mean())
    sd = float(nb.std(ddof=1)) if n > 1 else 0.0
    t_net = mu / (sd / math.sqrt(n)) if sd > 0 else 0.0
    ex5 = float(np.sort(nb)[:-5].mean()) if n > 5 else mu
    wr = float((nb > 0).mean())
    pos = float(nb[nb > 0].sum())
    neg = float(-nb[nb < 0].sum())
    pf = (pos / neg) if neg > 0 else (99.0 if pos > 0 else 0.0)
    yrs = pd.to_datetime(df["entry_date"]).dt.year.to_numpy()
    m_ea = yrs < split_year
    m_ev = (yrs % 2) == 0

    def _sm(m: np.ndarray) -> float | None:
        return round(float(nb[m].mean()), 2) if m.any() else None

    out = dict(meta or {})
    out.update(
        {
            "n": int(n),
            "wr_pct": round(wr * 100.0, 2),
            "pf": round(pf, 3),
            "gross_bps": round(float(gb.mean()), 2),
            "net_bps": round(mu, 2),
            "net2x_bps": round(float(n2.mean()), 2),
            "t_net": round(t_net, 3),
            "ex5_bps": round(ex5, 2),
            "ea_net": _sm(m_ea),
            "la_net": _sm(~m_ea),
            "ev_net": _sm(m_ev),
            "od_net": _sm(~m_ev),
        }
    )
    return out


def chequear_meseta(valores: list[float]) -> dict[str, Any]:
    """Evalúa si un conjunto de variantes vecinas forma meseta positiva o pico aislado."""
    clean = [float(v) for v in valores if v is not None and math.isfinite(float(v))]
    if not clean:
        return {"n": 0, "frac_pos": 0.0, "mediana": None, "es_meseta": False}
    frac_pos = sum(1 for v in clean if v > 0) / len(clean)
    med = float(np.median(clean))
    return {
        "n": len(clean),
        "frac_pos": round(frac_pos, 3),
        "mediana": round(med, 3),
        "es_meseta": bool(len(clean) >= 3 and frac_pos >= 0.7 and med > 0),
    }
