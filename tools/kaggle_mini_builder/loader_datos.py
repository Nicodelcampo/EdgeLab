"""Cargador de datos DESC-only + generador de nulos por sesión para el Mini-Builder Kaggle.

Reglas duras:
  - Jamás toca meses `REP`, `HOLDOUT`, `EMBARGO` ni fechas >= 2026-10-01.
  - Los nulos preservan el calendario y la estructura intradía (sign-flip por sesión, EXP-004b).
  - Las series `cross_asset` se alinean únicamente con `ffill` causal (jamás `bfill`).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .bloques_base import DatosMercado

ROOT = Path(__file__).resolve().parents[2]
HOLDOUT_TECHO = pd.Timestamp("2026-10-01")

FRICCION_FALLBACK = {
    "NQ": 0.90,
    "MNQ": 0.90,
    "ES": 0.65,
    "MES": 0.65,
    "YM": 2.50,
    "RTY": 0.55,
    "GC": 0.45,
    "CL": 0.045,
    "6E": 0.00018,
    "6J": 0.00000191,
    "ZB": 0.0625,
}


def _a5_bloque_fn():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from edgelab.holdout import a5_bloque  # noqa: PLC0415

    return a5_bloque


def _estandarizar_df(df: pd.DataFrame, ts_col: str | None = None) -> pd.DataFrame:
    out = df.copy()
    cols_lower = {c.lower(): c for c in out.columns}
    if ts_col and ts_col in out.columns:
        c_ts = ts_col
    else:
        c_ts = next((cols_lower[k] for k in ("timestamp", "datetime", "date", "time", "ts") if k in cols_lower), None)
    if c_ts is None:
        if isinstance(out.index, pd.DatetimeIndex):
            out = out.reset_index().rename(columns={out.index.name or "index": "timestamp"})
            c_ts = "timestamp"
        else:
            raise ValueError(f"No se encontró columna de tiempo en {list(out.columns)}")

    ren = {c_ts: "timestamp"}
    for std, cands in (
        ("open", ("open", "o")),
        ("high", ("high", "h")),
        ("low", ("low", "l")),
        ("close", ("close", "c")),
        ("volume", ("volume", "vol", "v")),
    ):
        encontrada = next((cols_lower[k] for k in cands if k in cols_lower), None)
        if encontrada is not None:
            ren[encontrada] = std
    out = out.rename(columns=ren)
    for req in ("timestamp", "open", "high", "low", "close"):
        if req not in out.columns:
            raise ValueError(f"Falta columna requerida {req!r} en {list(out.columns)}")
    if "volume" not in out.columns:
        out["volume"] = 0.0

    out["timestamp"] = pd.to_datetime(out["timestamp"], errors="coerce")
    if getattr(out["timestamp"].dt, "tz", None) is not None:
        out["timestamp"] = out["timestamp"].dt.tz_localize(None)
    out = out.dropna(subset=["timestamp"]).sort_values("timestamp").reset_index(drop=True)
    return out[["timestamp", "open", "high", "low", "close", "volume"]]


def filtrar_solo_desc(df: pd.DataFrame, ts_col: str | None = None) -> pd.DataFrame:
    """Conserva ÚNICAMENTE filas cuyo día pertenece a `DESC` de A5 y es < 2026-10-01."""
    clean = _estandarizar_df(df, ts_col=ts_col)
    clean = clean[clean["timestamp"] < HOLDOUT_TECHO]
    if clean.empty:
        return clean
    a5_bloque = _a5_bloque_fn()
    yyyymmdd = clean["timestamp"].dt.strftime("%Y%m%d").astype(int).to_numpy()
    mask = np.fromiter((a5_bloque(int(d)) == "DESC" for d in yyyymmdd), dtype=bool, count=len(yyyymmdd))
    return clean.loc[mask].reset_index(drop=True)


def resample_ohlcv(df: pd.DataFrame, freq: str = "1h", ts_col: str | None = None) -> pd.DataFrame:
    """Re-muestrea barras OHLCV a `freq` sin crear filas vacías."""
    clean = _estandarizar_df(df, ts_col=ts_col)
    if clean.empty:
        return clean
    g = (
        clean.set_index("timestamp")
        .resample(freq)
        .agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
        .dropna(subset=["open", "high", "low", "close"])
        .reset_index()
    )
    return g


def construir_datos_desde_df(
    df: pd.DataFrame,
    cross_dfs: dict[str, pd.DataFrame] | None = None,
    freq: str | None = "1h",
    solo_desc: bool = True,
) -> DatosMercado:
    """Construye `DatosMercado` alineado, opcionalmente re-muestreado y filtrado solo a `DESC`."""
    base = filtrar_solo_desc(df) if solo_desc else _estandarizar_df(df)
    if freq:
        base = resample_ohlcv(base, freq=freq)
    if base.empty:
        raise ValueError("Sin barras válidas tras filtrar DESC / resample")

    ts = pd.DatetimeIndex(base["timestamp"])
    cross_aligned: dict[str, np.ndarray] = {}
    for k, cdf in (cross_dfs or {}).items():
        c_clean = filtrar_solo_desc(cdf) if solo_desc else _estandarizar_df(cdf)
        if freq:
            c_clean = resample_ohlcv(c_clean, freq=freq)
        if c_clean.empty:
            continue
        # Alineación estrictamente causal: solo ffill (jamás bfill)
        s = c_clean.set_index("timestamp")["close"].reindex(ts, method="ffill")
        cross_aligned[k] = s.to_numpy(dtype=np.float64)

    return DatosMercado(
        timestamps=ts,
        open=base["open"].to_numpy(dtype=np.float64),
        high=base["high"].to_numpy(dtype=np.float64),
        low=base["low"].to_numpy(dtype=np.float64),
        close=base["close"].to_numpy(dtype=np.float64),
        volume=base["volume"].to_numpy(dtype=np.float64),
        cross_asset=cross_aligned,
    )


def generar_nulos_retornos_barras(
    retornos_brutos_T: np.ndarray,
    timestamps: pd.DatetimeIndex,
    n_nulos: int = 5,
    seed: int = 20261203,
) -> np.ndarray:
    """Genera `n_nulos` series nulas por sign-flip diario (preserva calendario y vol intradía, EXP-004b)."""
    r = np.nan_to_num(np.asarray(retornos_brutos_T, dtype=np.float32).reshape(-1), nan=0.0, posinf=0.0, neginf=0.0)
    T = len(r)
    if T == 0 or n_nulos <= 0:
        return np.zeros((max(n_nulos, 0), T), dtype=np.float32)

    fechas = pd.DatetimeIndex(timestamps).normalize().asi8
    _, inv = np.unique(fechas, return_inverse=True)
    n_dias = int(inv.max()) + 1
    rng = np.random.default_rng(int(seed))
    signos_dia = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=(int(n_nulos), n_dias))
    signos_bar = signos_dia[:, inv]
    return (signos_bar * r[None, :]).astype(np.float32)


def friccion_canonica(inst: str) -> float:
    """Devuelve la fricción round-trip canónica en puntos del instrumento."""
    clave = str(inst).upper().strip()
    try:
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from edgelab import costos  # noqa: PLC0415

        return float(costos.friccion_rt_puntos(clave))
    except Exception:  # noqa: BLE001
        return float(FRICCION_FALLBACK.get(clave, 0.0))


def cargar_desde_edgelab_data(
    inst: str,
    start: str = "2012-02-01",
    end: str = "2026-09-29",
    freq: str = "1h",
    cross_insts: dict[str, str] | None = None,
) -> tuple[DatosMercado, float]:
    """Carga barras M1 vía `edgelab_data` (Kaggle o local), recorta solo `DESC` y arma `DatosMercado`."""
    for cand in (Path("/kaggle/input/edgelab-data-catalog"), ROOT / "docs" / "data_catalog"):
        if cand.exists() and str(cand) not in sys.path:
            sys.path.insert(0, str(cand))
    import edgelab_data as ed  # type: ignore # noqa: PLC0415

    df_m1 = ed.load_m1(inst, start, end)
    cross_dfs: dict[str, pd.DataFrame] = {}
    for alias, c_inst in (cross_insts or {}).items():
        try:
            cross_dfs[alias] = ed.load_m1(c_inst, start, end)
        except Exception:  # noqa: BLE001
            continue
    datos = construir_datos_desde_df(df_m1, cross_dfs=cross_dfs, freq=freq, solo_desc=True)
    return datos, friccion_canonica(inst)
