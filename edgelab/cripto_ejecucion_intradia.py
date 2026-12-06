"""Calibracion intradia 15m de ejecucion Post-Only (atraviesa) + fallback TWAP-Taker.

Descarga y cachea barras de 15 minutos (< CORTE_TS, estrictamente meses DESC y REP)
para 15 perpetuos liquidos Binance USDT-M y mide empiricamente en ventanas de
15m, 30m, 60m y 4h:
- Tasa de llenado maker (`maker_fill_rate`)
- Seleccion adversa intradia (`adverse_bps_1h`)
- Deslizamiento del fallback (`chase_bps`)
- Costo round-trip esperado por venue (Binance BNB, Hyperliquid, Lighter).
"""
from __future__ import annotations

import concurrent.futures
import io
import sys
import zipfile
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_pit_v2 import CORTE_TS, VIS, _get  # noqa: E402
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402

CALIB_DIR = ROOT / "data/crypto_binance_15m_calib"
CALIB_DIR.mkdir(parents=True, exist_ok=True)

CALIB_SYMS: tuple[str, ...] = (
    "BTCUSDT",
    "ETHUSDT",
    "SOLUSDT",
    "BNBUSDT",
    "XRPUSDT",
    "DOGEUSDT",
    "ADAUSDT",
    "AVAXUSDT",
    "LINKUSDT",
    "DOTUSDT",
    "LTCUSDT",
    "BCHUSDT",
    "UNIUSDT",
    "NEARUSDT",
    "SUIUSDT",
)

VENTANAS_15M: dict[str, int] = {
    "15m": 1,
    "30m": 2,
    "60m": 4,
    "4h": 16,
}


def meses_calib_permitidos(y0: int = 2024, y1: int = 2025) -> list[str]:
    """Devuelve YYYY-MM dentro de [y0..y1] cuyo bloque A5 es estrictamente DESC o REP."""
    out: list[str] = []
    for y in range(y0, y1 + 1):
        for m in range(1, 13):
            if a5_bloque(y * 10000 + m * 100 + 15) in ("DESC", "REP"):
                out.append(f"{y:04d}-{m:02d}")
    return out


def _dl_one_15m(args: tuple[str, str]) -> tuple[str, pd.DataFrame | None]:
    sym, ym = args
    b = _get(f"{VIS}/data/futures/um/monthly/klines/{sym}/15m/{sym}-15m-{ym}.zip", timeout=15)
    if b is None:
        return sym, None
    try:
        zf = zipfile.ZipFile(io.BytesIO(b))
        raw = pd.read_csv(zf.open(zf.namelist()[0]), header=None)
        if not str(raw.iloc[0, 0]).isdigit():
            raw = raw.iloc[1:].reset_index(drop=True)
        df = pd.DataFrame({
            "t": pd.to_numeric(raw.iloc[:, 0], errors="coerce"),
            "open": pd.to_numeric(raw.iloc[:, 1], errors="coerce"),
            "high": pd.to_numeric(raw.iloc[:, 2], errors="coerce"),
            "low": pd.to_numeric(raw.iloc[:, 3], errors="coerce"),
            "close": pd.to_numeric(raw.iloc[:, 4], errors="coerce"),
            "quote_volume": pd.to_numeric(raw.iloc[:, 7], errors="coerce"),
        }).dropna()
        return sym, df
    except Exception:
        return sym, None


def _filtrar_custodia_15m(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    idx_naive = pd.to_datetime(df.index, utc=True).tz_localize(None)
    if hasattr(idx_naive, "as_unit"):
        idx_naive = idx_naive.as_unit("ns")
    df = df.copy()
    df.index = idx_naive
    assert int(df.index.max().strftime("%Y%m%d")) < HOLDOUT_PRIMERA_SESION_INT, "Custodia 15m violada!"
    days_int = df.index.strftime("%Y%m%d").astype(int)
    ok_day = {d: (a5_bloque(int(d)) in ("DESC", "REP")) for d in days_int.unique()}
    mask = days_int.map(ok_day).to_numpy(dtype=bool)
    return df.loc[mask]


def cargar_klines_15m_calib(
    syms: Iterable[str] = CALIB_SYMS,
    meses: list[str] | None = None,
) -> dict[str, pd.DataFrame]:
    """Descarga/carga barras 15m estrictamente en meses DESC/REP (< CORTE_TS)."""
    syms_l = list(syms)
    ms = meses if meses is not None else meses_calib_permitidos(2024, 2025)
    for ym in ms:
        y, m = map(int, ym.split("-"))
        assert a5_bloque(y * 10000 + m * 100 + 15) in ("DESC", "REP"), f"Mes prohibido en 15m: {ym}"

    out: dict[str, pd.DataFrame] = {}
    todo: list[tuple[str, str]] = []
    for sym in syms_l:
        pq = CALIB_DIR / f"{sym}_15m.parquet"
        if pq.exists():
            df = _filtrar_custodia_15m(pd.read_parquet(pq))
            if len(df):
                out[sym] = df
            continue
        for ym in ms:
            todo.append((sym, ym))

    if todo:
        print(f"  Descargando {len(todo)} archivos mensuales klines/15m DESC+REP (32 hilos)...", flush=True)
        acc: dict[str, list[pd.DataFrame]] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
            for sym, part in ex.map(_dl_one_15m, todo):
                if part is not None and len(part):
                    acc.setdefault(sym, []).append(part)
        for sym in syms_l:
            pq = CALIB_DIR / f"{sym}_15m.parquet"
            if pq.exists():
                continue
            parts = acc.get(sym, [])
            if not parts:
                pd.DataFrame(columns=["open", "high", "low", "close", "quote_volume"]).to_parquet(pq)
                continue
            k = pd.concat(parts, ignore_index=True).drop_duplicates("t").sort_values("t")
            k["dt"] = pd.to_datetime(k["t"].astype("int64"), unit="ms", utc=True).dt.tz_localize(None)
            k = k[k["dt"] < CORTE_TS.tz_localize(None)].drop_duplicates("dt").set_index("dt")
            k = _filtrar_custodia_15m(k[["open", "high", "low", "close", "quote_volume"]])
            k.to_parquet(pq)
            if len(k):
                out[sym] = k
    return out


def auditar_fills_postonly_15m(
    bars_15m: dict[str, pd.DataFrame],
    ventanas: dict[str, int] | None = None,
    tick_thresh: float = 0.0005,
) -> dict[str, dict]:
    """Mide fill rate, seleccion adversa a 1h y chase del fallback TWAP en 15m/30m/60m/4h."""
    vmap = VENTANAS_15M if ventanas is None else ventanas
    max_w = max(vmap.values())
    acum: dict[str, dict[str, list[float]]] = {
        vn: {"filled": [], "adv": [], "chase": []} for vn in vmap
    }

    n_dias_sym = 0
    for _sym, df in sorted(bars_15m.items()):
        if df.empty:
            continue
        df_c = _filtrar_custodia_15m(df)
        for _d, grp in df_c.groupby(df_c.index.normalize()):
            grp = grp.sort_index()
            if len(grp) < max(4, max_w):
                continue
            # Exige que la primera barra arranque en 00:00 UTC
            if grp.index[0].hour != 0 or grp.index[0].minute != 0:
                continue
            o0 = float(grp["open"].iloc[0])
            if o0 <= 0.0 or not np.isfinite(o0):
                continue
            hi = grp["high"].to_numpy(dtype=float)
            lo = grp["low"].to_numpy(dtype=float)
            cl = grp["close"].to_numpy(dtype=float)
            c_1h = cl[min(3, len(cl) - 1)]
            n_dias_sym += 1

            lim_buy = o0 * (1.0 - tick_thresh)
            lim_sell = o0 * (1.0 + tick_thresh)

            for vn, w in vmap.items():
                # Compra (+1): atraviesa hacia abajo
                hb = np.flatnonzero(lo[:w] < lim_buy)
                if hb.size:
                    acum[vn]["filled"].append(1.0)
                    j = int(hb[0])
                    c_ref = cl[max(j, min(3, len(cl) - 1))]
                    # Perdida por seleccion adversa si sigue cayendo tras fill
                    acum[vn]["adv"].append((lim_buy - c_ref) / lim_buy * 10_000.0)
                else:
                    acum[vn]["filled"].append(0.0)
                    acum[vn]["chase"].append((cl[w - 1] - o0) / o0 * 10_000.0)

                # Venta (-1): atraviesa hacia arriba
                hs = np.flatnonzero(hi[:w] > lim_sell)
                if hs.size:
                    acum[vn]["filled"].append(1.0)
                    j = int(hs[0])
                    c_ref = cl[max(j, min(3, len(cl) - 1))]
                    acum[vn]["adv"].append((c_ref - lim_sell) / lim_sell * 10_000.0)
                else:
                    acum[vn]["filled"].append(0.0)
                    acum[vn]["chase"].append((o0 - cl[w - 1]) / o0 * 10_000.0)

    res: dict[str, dict] = {"_meta": {"n_simbolos": len(bars_15m), "n_dias_simbolo": n_dias_sym}}
    for vn in vmap:
        f_arr = np.asarray(acum[vn]["filled"], dtype=float)
        a_arr = np.asarray(acum[vn]["adv"], dtype=float)
        c_arr = np.asarray(acum[vn]["chase"], dtype=float)
        p_fill = float(f_arr.mean()) if f_arr.size else 0.0
        adv_raw = float(a_arr.mean()) if a_arr.size else 0.0
        adv_pos = max(0.0, adv_raw)
        chase_raw = float(c_arr.mean()) if c_arr.size else 0.0
        chase_pos = max(0.0, chase_raw)

        # Costo RT esperado (2 * 1-way) en los 3 venues principales
        def _rt(maker_bps: float, taker_bps: float, half_sp_bps: float) -> float:
            c_maker = maker_bps + adv_pos
            c_fall = taker_bps + half_sp_bps + chase_pos
            return round(2.0 * (p_fill * c_maker + (1.0 - p_fill) * c_fall), 2)

        res[vn] = {
            "n_ordenes": int(f_arr.size),
            "maker_fill_rate": round(p_fill, 4),
            "adverse_bps_1h_raw": round(adv_raw, 2),
            "adverse_bps_conservador": round(adv_pos, 2),
            "chase_bps_raw": round(chase_raw, 2),
            "chase_bps_conservador": round(chase_pos, 2),
            "rt_binance_bnb_bps": _rt(1.5, 3.75, 1.5),
            "rt_hyperliquid_bps": _rt(1.5, 4.5, 1.75),
            "rt_lighter_bps": _rt(0.0, 0.0, 2.0),
        }
    return res


def auditar_repeg_postonly_15m(
    bars_15m: dict[str, pd.DataFrame],
    caps_bps: tuple[float, ...] = (10.0, 15.0, 25.0),
    tick_thresh: float = 0.0005,
    horas_inicio: tuple[int, ...] = (0,),
) -> dict[str, dict]:
    """Audita protocolo Re-Peg Dinamico cada 15m en ventana 60m (4 barras) con tope de chase."""
    acum: dict[float, dict[str, list[float]]] = {
        float(c): {"filled": [], "early_cut": [], "maker_cost_slip": [], "adv": [], "chase": []}
        for c in caps_bps
    }
    horas_set = {int(h) % 24 for h in horas_inicio}
    n_ventanas = 0
    for _sym, df in sorted(bars_15m.items()):
        if df.empty:
            continue
        df_c = _filtrar_custodia_15m(df).sort_index()
        idx_c = df_c.index
        op_all = df_c["open"].to_numpy(dtype=float)
        hi_all = df_c["high"].to_numpy(dtype=float)
        lo_all = df_c["low"].to_numpy(dtype=float)
        cl_all = df_c["close"].to_numpy(dtype=float)
        starts = np.where(np.isin(idx_c.hour, list(horas_set)) & (idx_c.minute == 0))[0]
        for i0 in starts:
            if i0 + 3 >= len(idx_c):
                continue
            if (idx_c[i0 + 3] - idx_c[i0]) != pd.Timedelta(minutes=45):
                continue
            op = op_all[i0 : i0 + 4]
            hi = hi_all[i0 : i0 + 4]
            lo = lo_all[i0 : i0 + 4]
            cl = cl_all[i0 : i0 + 4]
            if op[0] <= 0.0 or not np.isfinite(op[0]):
                continue
            n_ventanas += 1
            o0 = op[0]
            c_end = cl[3]

            for cap in caps_bps:
                cap_f = float(cap)
                for side in (1.0, -1.0):
                    filled = False
                    early_cut = False
                    for j in range(4):
                        drift_open_bps = side * (op[j] - o0) / o0 * 10_000.0
                        if j > 0 and drift_open_bps > cap_f:
                            acum[cap_f]["filled"].append(0.0)
                            acum[cap_f]["early_cut"].append(1.0)
                            acum[cap_f]["chase"].append(drift_open_bps)
                            early_cut = True
                            break
                        lim = op[j] * (1.0 - side * tick_thresh)
                        hit = (lo[j] < lim) if side > 0 else (hi[j] > lim)
                        if hit:
                            acum[cap_f]["filled"].append(1.0)
                            acum[cap_f]["early_cut"].append(0.0)
                            drift_fill_bps = side * (lim - o0) / o0 * 10_000.0
                            adv_bps = side * (lim - c_end) / lim * 10_000.0
                            acum[cap_f]["maker_cost_slip"].append(drift_fill_bps)
                            acum[cap_f]["adv"].append(adv_bps)
                            filled = True
                            break
                    if not filled and not early_cut:
                        acum[cap_f]["filled"].append(0.0)
                        acum[cap_f]["early_cut"].append(0.0)
                        acum[cap_f]["chase"].append(side * (c_end - o0) / o0 * 10_000.0)

    out: dict[str, dict] = {
        "_meta": {
            "n_simbolos": len(bars_15m),
            "n_dias_simbolo": n_ventanas,
            "n_ventanas": n_ventanas,
            "horas_inicio": sorted(horas_set),
        }
    }
    for cap in caps_bps:
        cap_f = float(cap)
        key = f"repeg_60m_cap_{int(cap_f)}bps"
        f_arr = np.asarray(acum[cap_f]["filled"], dtype=float)
        ec_arr = np.asarray(acum[cap_f]["early_cut"], dtype=float)
        ms_arr = np.asarray(acum[cap_f]["maker_cost_slip"], dtype=float)
        a_arr = np.asarray(acum[cap_f]["adv"], dtype=float)
        c_arr = np.asarray(acum[cap_f]["chase"], dtype=float)
        p_fill = float(f_arr.mean()) if f_arr.size else 0.0
        p_cut = float(ec_arr.mean()) if ec_arr.size else 0.0
        drift_m = float(ms_arr.mean()) if ms_arr.size else 0.0
        adv_m = float(a_arr.mean()) if a_arr.size else 0.0
        chase_m = float(c_arr.mean()) if c_arr.size else 0.0
        maker_eff = max(0.0, drift_m + adv_m)
        chase_eff = max(0.0, chase_m)

        def _rt_rp(maker_bps: float, taker_bps: float, half_sp_bps: float) -> float:
            c1 = p_fill * (maker_bps + maker_eff) + (1.0 - p_fill) * (taker_bps + half_sp_bps + chase_eff)
            return round(2.0 * c1, 2)

        out[key] = {
            "n_ordenes": int(f_arr.size),
            "maker_fill_rate": round(p_fill, 4),
            "pct_cut_early": round(p_cut, 4),
            "drift_maker_bps": round(drift_m, 2),
            "adverse_bps_1h": round(adv_m, 2),
            "chase_fallback_bps": round(chase_m, 2),
            "rt_binance_bnb_bps": _rt_rp(1.5, 3.75, 1.5),
            "rt_hyperliquid_bps": _rt_rp(1.5, 4.5, 1.75),
            "rt_lighter_bps": _rt_rp(0.0, 0.0, 2.0),
        }
    return out

