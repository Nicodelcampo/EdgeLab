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


_HOLDOUT_HABILITADO: str | None = None


def habilitar_holdout_registrado(familia: str, cid: str) -> None:
    """Permite leer el bloque HOLDOUT A5 sólo después de registrar la apertura única de la familia en el libro de aperturas
    (`holdout_ventanas.registrar_apertura`). Sin registro, `filtrar_bloque_a5(..., "HOLDOUT")` falla."""
    global _HOLDOUT_HABILITADO
    from edgelab.research import holdout_ventanas as HV
    if not any(r["cid"] == cid for r in HV.aperturas_vigentes(familia)):
        raise PermissionError(f"{familia}/{cid}: apertura no registrada; no se lee el HOLDOUT")
    _HOLDOUT_HABILITADO = f"{familia}/{cid}"


def filtrar_bloque_a5(df: pd.DataFrame, bloque: str = "DESC", ts_col: str | None = None) -> pd.DataFrame:
    """Conserva únicamente filas cuyo día pertenece a `bloque` ('DESC' o 'REP'; 'HOLDOUT' sólo con apertura registrada) de A5 y
    < 2026-10-01."""
    if bloque == "HOLDOUT" and _HOLDOUT_HABILITADO is None:
        raise PermissionError("HOLDOUT A5 sin apertura registrada (habilitar_holdout_registrado)")
    if bloque not in ("DESC", "REP", "HOLDOUT"):
        raise ValueError(f"Bloque A5 no permitido: {bloque!r} (solo 'DESC' o 'REP')")
    clean = _estandarizar_df(df, ts_col=ts_col)
    clean = clean[clean["timestamp"] < HOLDOUT_TECHO]
    if clean.empty:
        return clean
    a5_bloque = _a5_bloque_fn()
    yyyymmdd = clean["timestamp"].dt.strftime("%Y%m%d").astype(int).to_numpy()
    uniq, inv = np.unique(yyyymmdd, return_inverse=True)        # una llamada por día, no por fila (M1: millones de filas)
    mask = np.array([a5_bloque(int(d)) == bloque for d in uniq], dtype=bool)[inv]
    return clean.loc[mask].reset_index(drop=True)


def filtrar_solo_desc(df: pd.DataFrame, ts_col: str | None = None) -> pd.DataFrame:
    """Conserva ÚNICAMENTE filas cuyo día pertenece a `DESC` de A5 y es < 2026-10-01."""
    return filtrar_bloque_a5(df, bloque="DESC", ts_col=ts_col)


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
    bloque_a5: str | None = None,
) -> DatosMercado:
    """Construye `DatosMercado` alineado, re-muestreado y filtrado a `bloque_a5` ('DESC'/'REP') o `solo_desc`."""
    blq = bloque_a5 if bloque_a5 is not None else ("DESC" if solo_desc else None)
    base = filtrar_bloque_a5(df, bloque=blq) if blq else _estandarizar_df(df)
    if freq:
        base = resample_ohlcv(base, freq=freq)
    if base.empty:
        raise ValueError(f"Sin barras válidas tras filtrar {blq or 'TODO'} / resample")

    ts = pd.DatetimeIndex(base["timestamp"])
    cross_aligned: dict[str, np.ndarray] = {}
    for k, cdf in (cross_dfs or {}).items():
        c_clean = filtrar_bloque_a5(cdf, bloque=blq) if blq else _estandarizar_df(cdf)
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
    n_nulos: int = 20,
    seed: int = 20261203,
    bloque_dias: int = 1,
) -> np.ndarray:
    """Genera `n_nulos` series nulas por sign-flip de bloques de `bloque_dias` sesiones (EXP-004b)."""
    r = np.nan_to_num(np.asarray(retornos_brutos_T, dtype=np.float32).reshape(-1), nan=0.0, posinf=0.0, neginf=0.0)
    T = len(r)
    if T == 0 or n_nulos <= 0:
        return np.zeros((max(n_nulos, 0), T), dtype=np.float32)

    fechas = pd.DatetimeIndex(timestamps).normalize().asi8
    _, inv = np.unique(fechas, return_inverse=True)
    b = max(int(bloque_dias), 1)
    bloques = inv // b
    n_bloques = int(bloques.max()) + 1
    rng = np.random.default_rng(int(seed))
    signos_blq = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=(int(n_nulos), n_bloques))
    signos_bar = signos_blq[:, bloques]
    return (signos_bar * r[None, :]).astype(np.float32)


def generar_nulos_con_tendencia(
    retornos_brutos_T: np.ndarray,
    timestamps: pd.DatetimeIndex,
    n_nulos: int = 20,
    seed: int = 20261203,
    bloque_dias: int = 1,
) -> np.ndarray:
    """Genera `n_nulos` series nulas por desplazamiento circular en días preservando drift, estacionalidad intradía y bloques."""
    r = np.nan_to_num(np.asarray(retornos_brutos_T, dtype=np.float32).reshape(-1), nan=0.0, posinf=0.0, neginf=0.0)
    T = len(r)
    if T == 0 or n_nulos <= 0:
        return np.zeros((max(n_nulos, 0), T), dtype=np.float32)

    ts = pd.DatetimeIndex(timestamps)
    fechas = ts.normalize().asi8
    _, dia_idx = np.unique(fechas, return_inverse=True)
    D = int(dia_idx.max()) + 1
    rng = np.random.default_rng(int(seed))

    if D < 4:
        shifts = rng.integers(1, max(T, 2), size=int(n_nulos))
        return np.vstack([np.roll(r, int(s)) for s in shifts]).astype(np.float32)

    minutos = ts.hour.to_numpy(dtype=np.int32) * 60 + ts.minute.to_numpy(dtype=np.int32)
    _, hora_idx = np.unique(minutos, return_inverse=True)
    H = int(hora_idx.max()) + 1
    mat = np.full((D, H), np.nan, dtype=np.float32)
    mat[dia_idx, hora_idx] = r

    min_shift = max(20, 4 * max(int(bloque_dias), 1))
    if D <= 2 * min_shift:
        min_shift = max(1, D // 4)
    hi_shift = max(min_shift + 1, D - min_shift)
    shifts = rng.integers(min_shift, hi_shift, size=int(n_nulos))

    out = np.empty((int(n_nulos), T), dtype=np.float32)
    for i, s in enumerate(shifts):
        mat_rot = np.roll(mat, int(s), axis=0)
        vals = mat_rot[dia_idx, hora_idx]
        out[i] = np.where(np.isnan(vals), np.float32(0.0), vals)
    return out


def generar_precio_nulo_bloques_dias(
    datos: DatosMercado,
    seed: int = 20261204,
    bloque_dias: int = 5,
) -> DatosMercado:
    """Construye una serie OHLCV sintética permutando bloques de `bloque_dias` días completos (conserva vol intradía, destruye >1 día)."""
    n = datos.n
    if n < 4:
        return datos
    fechas = datos.timestamps.normalize().asi8
    _, dia_idx = np.unique(fechas, return_inverse=True)
    b = max(int(bloque_dias), 1)
    bloques_id = dia_idx // b
    n_blq = int(bloques_id.max()) + 1
    grupos = [np.flatnonzero(bloques_id == k) for k in range(n_blq)]
    grupos = [g for g in grupos if len(g) > 0]

    rng = np.random.default_rng(int(seed))
    partes = []
    acum = 0
    while acum < n:
        g = grupos[int(rng.integers(0, len(grupos)))]
        partes.append(g)
        acum += len(g)
    idx_perm = np.concatenate(partes)[:n]

    o_src = np.maximum(datos.open[idx_perm], 1e-6)
    h_ratio = np.maximum(datos.high[idx_perm] / o_src, 1.0)
    l_ratio = np.clip(datos.low[idx_perm] / o_src, 1e-6, 1.0)
    c_ratio = np.maximum(datos.close[idx_perm] / o_src, 1e-6)

    o_new = np.empty(n, dtype=np.float64)
    c_new = np.empty(n, dtype=np.float64)
    o_new[0] = float(datos.open[0])
    c_new[0] = o_new[0] * c_ratio[0]
    for t in range(1, n):
        # Dentro del mismo día/bloque preservamos el ratio open_t / close_{t-1} original; entre bloques pegamos sin gap
        same_blk = (idx_perm[t] == idx_perm[t - 1] + 1) and (idx_perm[t - 1] + 1 < n)
        gap = (datos.open[idx_perm[t]] / max(datos.close[idx_perm[t - 1]], 1e-6)) if same_blk else 1.0
        o_new[t] = c_new[t - 1] * gap
        c_new[t] = o_new[t] * c_ratio[t]
    h_new = o_new * h_ratio
    l_new = o_new * l_ratio
    vol_new = datos.volume[idx_perm].copy()
    cross_new = {k: v[idx_perm].copy() for k, v in datos.cross_asset.items()}

    return DatosMercado(
        timestamps=datos.timestamps[:n],
        open=o_new,
        high=h_new,
        low=l_new,
        close=c_new,
        volume=vol_new,
        cross_asset=cross_new,
    )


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


def _file_m1_ohlcv_rapido(path: Path, minute_session_fn) -> pd.DataFrame:
    """Agrega ticks parquet a M1 OHLCV leyendo SOLO `ts_utc_ns`, `price_ticks`, `volume` (evita bug `aggressor.dictionary`)."""
    import pyarrow.parquet as pq  # noqa: PLC0415

    pf = pq.ParquetFile(path)
    min_ns = 60_000_000_000
    rows = []
    for i in range(pf.num_row_groups):
        t = pf.read_row_group(i, columns=["ts_utc_ns", "price_ticks", "volume"])
        ts = t.column("ts_utc_ns").to_numpy()
        n = len(ts)
        if not n:
            continue
        px = t.column("price_ticks").to_numpy()
        vol = t.column("volume").to_numpy().astype(np.int64)
        minute = (ts // min_ns) * min_ns
        st = np.r_[0, np.flatnonzero(minute[1:] != minute[:-1]) + 1]
        en = np.r_[st[1:], n]
        rows.append(
            pd.DataFrame(
                {
                    "minute": minute[st],
                    "open": px[st],
                    "high": np.maximum.reduceat(px, st),
                    "low": np.minimum.reduceat(px, st),
                    "close": px[en - 1],
                    "volume": np.add.reduceat(vol, st),
                }
            )
        )
    if not rows:
        return pd.DataFrame()
    m = pd.concat(rows, ignore_index=True)
    m = (
        m.groupby("minute", sort=True)
        .agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum"))
        .reset_index()
    )
    m.insert(0, "session_date", minute_session_fn(m["minute"].to_numpy()))
    return m


def _cargar_m1_en_puntos(ed, inst: str, start: str, end: str) -> pd.DataFrame:
    """Carga M1 vía RESOLVER de `edgelab_data`, convierte `price_ticks * tick_size` a puntos y `minute` a `timestamp`."""
    ed.check_inputs((inst, start, end))
    s = ed.resolve_sources(inst, start, end, include_rejected=False)
    s = s[s.source_note != "falta"]
    if s.empty:
        return pd.DataFrame()
    tick_size = float(ed.RESOLVER["instruments"][inst]["tick_size"])
    out = []
    for (ds, fl), g in s.groupby(["dataset", "file"]):
        try:
            m = ed._m1_cached(ds, fl)
        except AttributeError:
            m = _file_m1_ohlcv_rapido(ed._path(ds, fl), ed._minute_session_date)
        if not m.empty:
            out.append(m[m.session_date.isin(set(g.date))])
    if not out:
        return pd.DataFrame()
    m1 = pd.concat(out, ignore_index=True).sort_values(["session_date", "minute"], kind="stable").reset_index(drop=True)
    m1["timestamp"] = pd.to_datetime(m1["minute"], unit="ns")
    for col in ("open", "high", "low", "close"):
        m1[col] = m1[col].astype(np.float64) * tick_size
    return m1[["timestamp", "open", "high", "low", "close", "volume"]]


def cargar_desde_edgelab_data(
    inst: str,
    start: str = "2012-02-01",
    end: str = "2026-09-29",
    freq: str = "1h",
    cross_insts: dict[str, str] | None = None,
) -> tuple[DatosMercado, float]:
    """Carga barras M1 vía `edgelab_data` (Kaggle o local), recorta solo `DESC` y arma `DatosMercado` en puntos."""
    import os  # noqa: PLC0415

    cands = [Path("/kaggle/input/edgelab-data-catalog"), ROOT / "docs" / "data_catalog"]
    k_in = Path("/kaggle/input")
    if k_in.exists():
        cands = [p.parent for p in sorted(k_in.glob("**/edgelab_data.py"))] + cands
    for cand in cands:
        if cand.exists() and str(cand) not in sys.path:
            sys.path.insert(0, str(cand))
    if k_in.exists() and "EDGELAB_DATA_ROOTS" not in os.environ:
        raices = [str(k_in)] + [str(c.parent) for c in cands if c.exists() and c.parent != k_in]
        os.environ["EDGELAB_DATA_ROOTS"] = os.pathsep.join(dict.fromkeys(raices))
    import edgelab_data as ed  # type: ignore # noqa: PLC0415

    df_m1 = _cargar_m1_en_puntos(ed, inst, start, end)
    cross_dfs: dict[str, pd.DataFrame] = {}
    for alias, c_inst in (cross_insts or {}).items():
        try:
            cdf = _cargar_m1_en_puntos(ed, c_inst, start, end)
            if not cdf.empty:
                cross_dfs[alias] = cdf
        except Exception:  # noqa: BLE001
            continue
    datos = construir_datos_desde_df(df_m1, cross_dfs=cross_dfs, freq=freq, solo_desc=True)
    return datos, friccion_canonica(inst)


HERMANO_M1NT8 = {"NQ": "ES", "ES": "NQ", "YM": "ES", "RTY": "ES", "GC": "SI", "SI": "GC", "CL": "NG", "NG": "CL", "6E": "6B", "6B": "6E", "ZB": "ZN", "ZN": "ZB"}


def _ajustar_roll(df: pd.DataFrame, t0: np.ndarray, simbolo: str, modo: str) -> pd.DataFrame:
    """K68 (2026-12-09): el continuo de NT8 trae el salto de cada roll como si fuera precio. Back-adjust con `roll_nt8` (modo
    `suma`: puntos exactos, que es lo que usan los stops por ATR y el R) sobre la serie entera antes de cortar."""
    from edgelab.metasimu.roll_nt8 import CALENDARIO, ajustar, detectar_rolls  # noqa: PLC0415

    if simbolo not in CALENDARIO:
        return df
    D = pd.DataFrame({"o": df["open"].to_numpy(float), "h": df["high"].to_numpy(float), "l": df["low"].to_numpy(float),
                      "c": df["close"].to_numpy(float)}, index=pd.to_datetime(t0, unit="ns"))
    A = ajustar(D, detectar_rolls(D, simbolo), modo=modo)
    out = df.copy()
    for a, b in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close")):
        out[b] = A[a].to_numpy()
    return out


def _leer_parquet_m1nt8(simbolo: str, start: str, end: str, entrada: str | Path = "/kaggle/input",
                        ajuste_roll: str | None = None) -> pd.DataFrame:
    """Lee `{simbolo}_M1_nonadj_utc.parquet`, corta en frontera holdout y convierte UTC -> America/New_York.
    K68: ajusta el roll por defecto (`ajuste_roll=None` → «suma»); `"ninguno"` reproduce las cifras viejas (sólo sensibilidad)."""
    ajuste_roll = "suma" if ajuste_roll is None else ajuste_roll
    import pyarrow.parquet as pq  # noqa: PLC0415

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from edgelab.holdout import HOLDOUT_APERTURA_UTC_NS  # noqa: PLC0415

    raiz = Path(entrada)
    fs = sorted(raiz.glob(f"**/{simbolo}_M1_nonadj_utc.parquet"))
    if not fs:
        raise FileNotFoundError(f"No se encontró {simbolo}_M1_nonadj_utc.parquet en {raiz}")
    df = pq.read_table(fs[0]).to_pandas()
    if "ts_utc_ns" in df.columns:
        t0 = df["ts_utc_ns"].to_numpy(dtype=np.int64)
    else:
        col_dt = "datetime" if "datetime" in df.columns else ("timestamp" if "timestamp" in df.columns else None)
        serie_dt = df[col_dt] if col_dt is not None else df.index
        idx_utc = pd.DatetimeIndex(pd.to_datetime(serie_dt, utc=True))
        if hasattr(idx_utc, "as_unit"):
            idx_utc = idx_utc.as_unit("ns")
        t0 = idx_utc.asi8.astype(np.int64)
    ok = t0 < HOLDOUT_APERTURA_UTC_NS
    df = df.loc[ok].copy()
    if ajuste_roll != "ninguno":
        df = _ajustar_roll(df, t0[ok], simbolo, ajuste_roll)
    ny = pd.to_datetime(t0[ok], unit="ns", utc=True).tz_convert("America/New_York").tz_localize(None)
    df["timestamp"] = ny
    t_ini = pd.Timestamp(start)
    t_fin = pd.Timestamp(end) + pd.Timedelta(days=1)
    df = df[(df["timestamp"] >= t_ini) & (df["timestamp"] < t_fin)]
    return df[["timestamp", "open", "high", "low", "close", "volume"]].reset_index(drop=True)


def cargar_desde_m1nt8(
    simbolo: str,
    start: str = "2008-01-02",
    end: str = "2025-07-31",
    freq: str = "1h",
    entrada: str | Path = "/kaggle/input",
    cargar_cross: bool = True,
    bloque_a5: str = "DESC",
    ajuste_roll: str | None = None,
) -> tuple[DatosMercado, float]:
    """Carga 17 años de M1 NT8 (solo `bloque_a5` 'DESC' o 'REP') + `ZB` y `HERMANO` del dataset `edgelab-nt8-m1-futuros`.
    K68: roll ajustado por defecto (ver `_leer_parquet_m1nt8`)."""
    sym = simbolo.upper().strip()
    df_main = _leer_parquet_m1nt8(sym, start, end, entrada=entrada, ajuste_roll=ajuste_roll)
    cross_dfs: dict[str, pd.DataFrame] = {}
    if cargar_cross:
        for alias, c_sym in (("ZB", "ZB"), ("HERMANO", HERMANO_M1NT8.get(sym, ""))):
            if not c_sym or c_sym == sym:
                continue
            try:
                cross_dfs[alias] = _leer_parquet_m1nt8(c_sym, start, end, entrada=entrada, ajuste_roll=ajuste_roll)
            except Exception:  # noqa: BLE001
                continue
    datos = construir_datos_desde_df(df_main, cross_dfs=cross_dfs, freq=freq, bloque_a5=bloque_a5)
    return datos, friccion_canonica(sym)
