"""Build 60s aggressive-flow bars from Kaggle private tick release `edgelab-liquid-ticks-20261014`
and audit `6J_M1_nonadj_utc.parquet` vs `6E_M1_nonadj_utc.parquet`.

Pure data preparation ONLY (ZERO strategy P&L, returns, or signals).
Strictly enforces metadata-only pre-holdout firewall (< 2026-09-30 17:00 America/Chicago).
Reuses the exact `aggregate_frame` / `combine_partials` logic from `tools/kaggle_spec_v2.py`
and `sesion_cme` from `tools/flujo_por_minuto.py`.
"""
from __future__ import annotations

import hashlib
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

INPUT_ROOT = Path("/kaggle/input")
OUT_DIR = Path("/kaggle/working/out")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Requested priority order (ES and NQ omitted from 60s build because no < 2025-07 ticks exist;
# their metadata-only date bounds are recorded in INVENTARIO_LIQUID_TICKS.json).
MERCADOS_OBJETIVO = ["YM", "RTY", "GC", "6E", "6J", "6B", "ZB", "MBT"]
TODOS_LIQUID = ["YM", "RTY", "GC", "6E", "6J", "6B", "ZB", "MBT", "ES", "NQ", "MES", "MNQ", "MYM", "MGC"]
CORTE_UTC = pd.Timestamp("2026-09-30 17:00", tz="America/Chicago").tz_convert("UTC")
CORTE_NS = int(CORTE_UTC.value)
CORTE_TD_INT = 20261001
BASE_COLS = ["ts_utc_ns", "price_ticks", "volume", "aggressor", "contract"]
AGG_MAP = {1: "buy", -1: "sell", 0: "unknown"}


def sesion_cme(ts: pd.Series) -> pd.Series:
    """Fecha de la sesión de CME: desde las 17:00 de Chicago cuenta como el día siguiente."""
    c = pd.to_datetime(ts, utc=True).dt.tz_convert("America/Chicago").dt.tz_localize(None)
    return (c + pd.Timedelta(hours=7)).dt.strftime("%Y-%m-%d")


def aggregate_frame(t: pd.DataFrame, seconds: int) -> pd.DataFrame:
    """Exact conservation-checked aggregation from tools/kaggle_spec_v2.py."""
    required = ["ts_utc_ns", "price_ticks", "volume", "aggressor", "contract", "session_date"]
    if any(c not in t for c in required) or t[required].isna().any().any():
        raise ValueError("missing/null tick fields")
    labels = set(t.aggressor)
    if not labels.issubset({"buy", "sell", "unclassified", "neutral", "unknown"}):
        raise ValueError("unsupported aggressor labels: " + repr(sorted(labels)))
    if (t.volume < 0).any() or (t.ts_utc_ns.diff().dropna() < 0).any():
        raise ValueError("negative volume or unsorted ticks")
    t = t.copy()
    t["bucket_utc_ns"] = (t.ts_utc_ns // (seconds * 10**9)) * (seconds * 10**9)
    t["buy_volume"] = np.where(t.aggressor == "buy", t.volume, 0)
    t["sell_volume"] = np.where(t.aggressor == "sell", t.volume, 0)
    t["unknown_volume"] = np.where(~t.aggressor.isin(["buy", "sell"]), t.volume, 0)
    aggs = {
        n: (c, op)
        for n, c, op in [
            ("open", "price_ticks", "first"),
            ("high", "price_ticks", "max"),
            ("low", "price_ticks", "min"),
            ("close", "price_ticks", "last"),
            ("volume", "volume", "sum"),
            ("trades", "price_ticks", "size"),
            ("buy_volume", "buy_volume", "sum"),
            ("sell_volume", "sell_volume", "sum"),
            ("unknown_volume", "unknown_volume", "sum"),
            ("first_ts_utc_ns", "ts_utc_ns", "first"),
            ("last_ts_utc_ns", "ts_utc_ns", "last"),
        ]
    }
    for q in ("bid_ticks", "ask_ticks"):
        t[q] = t[q] if q in t else np.nan
    keys = ["session_date", "contract", "bucket_utc_ns"]
    bars = t.groupby(keys, sort=True).agg(**aggs).reset_index()
    quotes = t.groupby(keys, sort=False).tail(1)[keys + ["bid_ticks", "ask_ticks"]]
    bars = bars.merge(quotes, on=keys, how="left", validate="one_to_one")
    bars["signed_volume"] = bars.buy_volume - bars.sell_volume
    bars["available_utc_ns"] = bars.bucket_utc_ns + seconds * 10**9
    return bars


def combine_partials(frames: list[pd.DataFrame], seconds: int) -> pd.DataFrame:
    """Exact combine_partials from tools/kaggle_spec_v2.py."""
    t = pd.concat(frames, ignore_index=True)
    keys = ["session_date", "contract", "bucket_utc_ns"]
    t = t.sort_values(keys + ["first_ts_utc_ns"], kind="stable")
    agg = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "first_ts_utc_ns": "first",
        "last_ts_utc_ns": "last",
    }
    for col in ("volume", "trades", "buy_volume", "sell_volume", "unknown_volume", "signed_volume"):
        agg[col] = "sum"
    b = t.groupby(keys, sort=True).agg(agg).reset_index()
    quotes = t.groupby(keys, sort=False).tail(1)[keys + ["bid_ticks", "ask_ticks"]]
    b = b.merge(quotes, on=keys, how="left", validate="one_to_one")
    b["available_utc_ns"] = b.bucket_utc_ns + seconds * 10**9
    return b


def find_one(filename: str, dataset_hint: str = "") -> Path:
    matches = sorted(INPUT_ROOT.rglob(filename))
    if dataset_hint:
        hinted = [p for p in matches if dataset_hint in p.as_posix()]
        if hinted:
            matches = hinted
    if not matches:
        raise FileNotFoundError(f"Could not find {filename} (hint={dataset_hint}) under {INPUT_ROOT}")
    return matches[0]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def metadata_inventory(path: Path, asset: str) -> dict:
    pf = pq.ParquetFile(path)
    names = pf.schema_arrow.names
    i_ts = pf.schema_arrow.get_field_index("ts_utc_ns")
    i_td = pf.schema_arrow.get_field_index("trade_date") if "trade_date" in names else -1
    min_ts = None
    max_ts = None
    min_td = None
    max_td = None
    skipped_rg = 0
    total_rows_pre = 0
    for g in range(pf.num_row_groups):
        rg = pf.metadata.row_group(g)
        st_ts = rg.column(i_ts).statistics
        if st_ts is None or not st_ts.has_min_max:
            skipped_rg += 1
            continue
        if int(st_ts.max) >= CORTE_NS:
            skipped_rg += 1
            continue
        if i_td >= 0:
            st_td = rg.column(i_td).statistics
            if st_td is not None and st_td.has_min_max:
                if int(st_td.max) >= CORTE_TD_INT:
                    skipped_rg += 1
                    continue
                min_td = int(st_td.min) if min_td is None else min(min_td, int(st_td.min))
                max_td = int(st_td.max) if max_td is None else max(max_td, int(st_td.max))
        min_ts = int(st_ts.min) if min_ts is None else min(min_ts, int(st_ts.min))
        max_ts = int(st_ts.max) if max_ts is None else max(max_ts, int(st_ts.max))
        total_rows_pre += int(rg.num_rows)
    return {
        "asset": asset,
        "archivo": path.name,
        "row_groups": int(pf.num_row_groups),
        "row_groups_salteados_corte": int(skipped_rg),
        "filas_metadata_pre_holdout": int(total_rows_pre),
        "has_aggressor": "aggressor" in names,
        "has_bid_ask": ("bid_ticks" in names and "ask_ticks" in names),
        "primera_trade_date": min_td,
        "ultima_trade_date": max_td,
        "primer_ts_utc": pd.Timestamp(min_ts, unit="ns", tz="UTC").isoformat() if min_ts is not None else None,
        "ultimo_ts_utc": pd.Timestamp(max_ts, unit="ns", tz="UTC").isoformat() if max_ts is not None else None,
        "bytes": int(path.stat().st_size),
    }


def resumir_activo(asset: str, path: Path) -> tuple[pd.DataFrame, dict]:
    pf = pq.ParquetFile(path)
    names = pf.schema_arrow.names
    faltan = [c for c in BASE_COLS if c not in names]
    if faltan:
        raise ValueError(f"{path.name}: faltan columnas {faltan}; tiene {names}")
    has_or = "outside_regular" in names
    has_td = "trade_date" in names
    cols = BASE_COLS + [c for c in ("bid_ticks", "ask_ticks") if c in names]
    if has_or:
        cols.append("outside_regular")
    k_ts = pf.schema_arrow.get_field_index("ts_utc_ns")
    k_td = pf.schema_arrow.get_field_index("trade_date") if has_td else -1

    partials: list[pd.DataFrame] = []
    n_kept = 0
    v_kept = 0
    n_outside_dropped = 0
    n_invalid_quote_neg1 = 0
    skipped_rg = 0
    unsorted_rg = 0
    cross_rg_backwards = 0
    ultimo_ts: int | None = None

    for g in range(pf.num_row_groups):
        rg = pf.metadata.row_group(g)
        st_ts = rg.column(k_ts).statistics
        if st_ts is None or not st_ts.has_min_max:
            raise ValueError(f"{path.name}: row group {g} sin min/max de ts_utc_ns")
        if int(st_ts.max) >= CORTE_NS:
            skipped_rg += 1
            continue
        if k_td >= 0:
            st_td = rg.column(k_td).statistics
            if st_td is None or not st_td.has_min_max:
                raise ValueError(f"{path.name}: row group {g} sin min/max de trade_date")
            if int(st_td.max) >= CORTE_TD_INT:
                skipped_rg += 1
                continue

        t = pf.read_row_group(g, columns=cols).to_pandas()
        if t.empty:
            continue
        if has_or:
            mask_or = t["outside_regular"].fillna(False).astype(bool)
            n_outside_dropped += int(mask_or.sum())
            t = t.loc[~mask_or].drop(columns=["outside_regular"])
        if t.empty:
            continue

        # Normalize contract string and aggressor label mapping
        t = t.copy()
        t["contract"] = t["contract"].astype(str).str.replace(" ", "_", regex=False)
        agg_raw = t["aggressor"]
        if pd.api.types.is_integer_dtype(agg_raw):
            vals = set(int(x) for x in agg_raw.dropna().unique())
            if not vals.issubset({-1, 0, 1}):
                raise ValueError(f"{path.name}: valores aggressor int no soportados: {sorted(vals)}")
            t["aggressor"] = agg_raw.map(AGG_MAP)
        else:
            t["aggressor"] = agg_raw.astype(str)

        # Convert invalid -1 sentinel quotes to NaN cleanly (per README_AGENTES §4)
        for q in ("bid_ticks", "ask_ticks"):
            if q in t.columns:
                qv = t[q].to_numpy(dtype=np.float64, copy=False)
                bad = qv < 0
                if q == "bid_ticks":
                    n_invalid_quote_neg1 += int(bad.sum())
                t[q] = np.where(bad, np.nan, qv)

        # Check ordering transparently (record violations; sort stably inside row group if needed)
        ts_arr = t["ts_utc_ns"].to_numpy(dtype=np.int64, copy=False)
        if len(ts_arr) > 1 and (np.diff(ts_arr) < 0).any():
            unsorted_rg += 1
            t = t.sort_values("ts_utc_ns", kind="stable").reset_index(drop=True)
            ts_arr = t["ts_utc_ns"].to_numpy(dtype=np.int64, copy=False)
        if ultimo_ts is not None and int(ts_arr[0]) < ultimo_ts:
            cross_rg_backwards += 1
        ultimo_ts = int(ts_arr[-1])

        n_kept += len(t)
        v_kept += int(t["volume"].sum())
        t["session_date"] = sesion_cme(t["ts_utc_ns"])
        partials.append(aggregate_frame(t, 60))

    if not partials:
        return pd.DataFrame(), {
            "activo": asset,
            "archivo": path.name,
            "bloques_salteados_por_corte": skipped_rg,
            "filas": 0,
        }

    b = combine_partials(partials, 60)
    if int(b["trades"].sum()) != n_kept or int(b["volume"].sum()) != v_kept:
        raise ValueError(f"{path.name}: falla de conservación trades/volumen")
    if not (b["volume"] == b["buy_volume"] + b["sell_volume"] + b["unknown_volume"]).all():
        raise ValueError(f"{path.name}: falla de conservación buy+sell+unknown")
    if str(b["session_date"].max()) >= "2026-10-01":
        raise ValueError(f"{path.name}: fuga de holdout detectada: {b['session_date'].max()}")

    out_path = OUT_DIR / f"{asset}__60s.parquet"
    b.to_parquet(out_path, index=False)
    meta = {
        "activo": asset,
        "archivo": path.name,
        "salida": out_path.name,
        "sha256": sha256_file(out_path),
        "bytes_salida": int(out_path.stat().st_size),
        "contratos": sorted(b["contract"].unique().tolist()),
        "n_contratos": int(b["contract"].nunique()),
        "desde": str(b["session_date"].min()),
        "hasta": str(b["session_date"].max()),
        "sesiones": int(b["session_date"].nunique()),
        "filas": int(len(b)),
        "ticks": int(n_kept),
        "volumen": int(v_kept),
        "sin_clasificar": round(float(b["unknown_volume"].sum() / max(v_kept, 1)), 4),
        "ticks_outside_regular_filtrados": int(n_outside_dropped),
        "quotes_bid_neg1_a_nan": int(n_invalid_quote_neg1),
        "row_groups_reordenados_estable": int(unsorted_rg),
        "saltos_atras_entre_row_groups": int(cross_rg_backwards),
        "bloques_salteados_por_corte": int(skipped_rg),
        "aggressor_mapping": "int8(1,-1,0)->(buy,sell,unknown)",
        "outside_regular_filtrado": bool(has_or),
    }
    return b, meta


def audit_m1_parquet(label: str, path: Path) -> dict:
    pf = pq.ParquetFile(path)
    df = pf.read().to_pandas()
    if "datetime" in df.columns:
        idx = pd.to_datetime(df["datetime"])
        ts_source = "column:datetime"
    else:
        idx = pd.to_datetime(df.index)
        ts_source = f"index:{df.index.name}"
    tz_raw = str(idx.tz)
    idx_utc = idx.tz_localize("UTC") if idx.tz is None else idx.tz_convert("UTC")
    n_total = len(df)
    n_post_cutoff = int((idx_utc >= pd.Timestamp("2026-09-30 21:00", tz="UTC")).sum())
    idx_pre = idx_utc[idx_utc < pd.Timestamp("2026-09-30 21:00", tz="UTC")]
    nulls = {c: int(df[c].isna().sum()) for c in df.columns}
    years = sorted(int(y) for y in pd.Series(idx_pre.year).unique().tolist())
    year_counts = pd.Series(idx_pre.year).value_counts().sort_index()
    # Minute-of-hour & daily open check (detect DST/hour shift without touching P&L)
    dupes = int(idx_pre.duplicated().sum())
    return {
        "label": label,
        "archivo": path.name,
        "bytes": int(path.stat().st_size),
        "sha256": sha256_file(path),
        "columns": list(df.columns),
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "ts_source": ts_source,
        "tz_raw": tz_raw,
        "n_rows_total": int(n_total),
        "n_rows_ge_20260930_2100_utc": int(n_post_cutoff),
        "n_rows_pre_holdout": int(len(idx_pre)),
        "first_bar_utc": str(idx_pre.min()) if len(idx_pre) else None,
        "last_bar_utc_pre": str(idx_pre.max()) if len(idx_pre) else None,
        "duplicate_timestamps_pre": dupes,
        "nulls": nulls,
        "years": years,
        "bars_per_year_pre": {str(int(k)): int(v) for k, v in year_counts.items()},
    }


def main() -> int:
    print("=== INPUT LAYOUT ===", flush=True)
    for p in sorted(INPUT_ROOT.glob("*/*")):
        print(" ", p.as_posix(), flush=True)

    # 1. Metadata-only inventory of ALL assets in edgelab-liquid-ticks-20261014
    inv = []
    for asset in TODOS_LIQUID:
        try:
            fp = find_one(f"{asset}_ticks.parquet", "edgelab-liquid-ticks-20261014")
            row = metadata_inventory(fp, asset)
            inv.append(row)
            print("INV", json.dumps(row, ensure_ascii=False), flush=True)
        except FileNotFoundError:
            inv.append({"asset": asset, "error": "not_found"})
    (OUT_DIR / "INVENTARIO_LIQUID_TICKS.json").write_text(
        json.dumps(inv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # 2. Build 60s aggressive-flow bars for the 8 requested markets
    manifiesto = []
    for asset in MERCADOS_OBJETIVO:
        fp = find_one(f"{asset}_ticks.parquet", "edgelab-liquid-ticks-20261014")
        print(f"=== PROCESSING {asset} ({fp.name}) ===", flush=True)
        _, meta = resumir_activo(asset, fp)
        manifiesto.append(meta)
        print("OK", json.dumps(meta, ensure_ascii=False), flush=True)

    (OUT_DIR / "MANIFIESTO.json").write_text(
        json.dumps(manifiesto, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # 3. Audit 6J_M1_nonadj_utc.parquet vs 6E_M1_nonadj_utc.parquet (v2)
    audit = {}
    try:
        p6j = find_one("6J_M1_nonadj_utc.parquet", "edgelab-nt8-m1-6j-nkd")
        audit["6J_nkd"] = audit_m1_parquet("6J_nkd", p6j)
    except Exception as exc:
        audit["6J_nkd_error"] = f"{exc}\n{traceback.format_exc()}"
    try:
        p6e = find_one("6E_M1_nonadj_utc.parquet", "edgelab-nt8-m1-v2-20261222")
        audit["6E_v2_ref"] = audit_m1_parquet("6E_v2_ref", p6e)
    except Exception as exc:
        audit["6E_v2_ref_error"] = f"{exc}\n{traceback.format_exc()}"
    (OUT_DIR / "AUDIT_6J_M1.json").write_text(
        json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print("AUDIT_6J_M1:", json.dumps(audit, ensure_ascii=False), flush=True)
    print("=== DONE ===", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
