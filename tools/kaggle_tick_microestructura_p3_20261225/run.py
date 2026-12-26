#!/usr/bin/env python3
"""EdgeLab P3: Auditoria de spreads reales en ticks + 12 hipotesis de microestructura/OFI y limites pasivos.

FAMILIA = "P3_TICK_MICROESTRUCTURA_20261225"
MODULO = "P3_TICKS"
Estrictamente DESC en particion HOLDOUT-A5 (< 20261001). Solo dataset nicolasbuttaro/edgelab-liquid-ticks-20261014.
"""
from __future__ import annotations

import datetime as dt
import glob
import hashlib
import json
import math
import os
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

FAMILIA = "P3_TICK_MICROESTRUCTURA_20261225"
MODULO = "P3_TICKS"
HOLDOUT_PRIMERA_SESION = 20261001
DESDE = 20200101
HASTA = 20260731  # estrictamente < HOLDOUT_PRIMERA_SESION

_A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
_A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
_A5_CACHE: dict[int, dict[int, str]] = {}

_USANDO_EDGELAB_HOLDOUT = False
try:
    from edgelab.holdout import a5_bloque, HOLDOUT_PRIMERA_SESION_INT
    HOLDOUT_PRIMERA_SESION = int(HOLDOUT_PRIMERA_SESION_INT)
    _USANDO_EDGELAB_HOLDOUT = True
except Exception:
    def _a5_meses(anio: int) -> dict[int, str]:
        y = int(anio)
        if y in _A5_CACHE:
            return _A5_CACHE[y]
        sem = int.from_bytes(hashlib.sha256(f"{_A5_SEMILLA}:{y}".encode()).digest()[:8], "little")
        perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
        out: dict[int, str] = {}
        i = 0
        for nombre, k in _A5_REPARTO:
            for m in perm[i:i + k]:
                out[int(m)] = nombre
            i += k
        _A5_CACHE[y] = out
        return out

    def _dia_habil(td: int, paso: int) -> int:
        d = dt.date(td // 10000, td // 100 % 100, td % 100) + dt.timedelta(days=paso)
        while d.weekday() >= 5:
            d += dt.timedelta(days=paso)
        return int(d.strftime("%Y%m%d"))

    def a5_bloque(trade_date: int) -> str:
        td = int(trade_date)
        if td >= HOLDOUT_PRIMERA_SESION:
            return "TERMINAL"
        b = _a5_meses(td // 10000)[td // 100 % 100]
        if b != "HOLDOUT":
            for v in (_dia_habil(td, 1), _dia_habil(td, -1)):
                if v < HOLDOUT_PRIMERA_SESION and _a5_meses(v // 10000)[v // 100 % 100] == "HOLDOUT":
                    return "EMBARGO"
        return b

TICK_SIZE = {
    "NQ": 0.25,
    "ES": 0.25,
    "GC": 0.1,
    "MGC": 0.1,
    "6J": 0.0000005,
    "ZB": 0.03125,
}
KEY_NY_HOURS = (18, 19, 20, 2, 8, 9, 10, 13, 15)


def _es_desc_estricto(td: int) -> bool:
    if td >= HOLDOUT_PRIMERA_SESION or td < DESDE or td > HASTA:
        return False
    return a5_bloque(int(td)) == "DESC"


def _ns_a_ny_min(ts_ns: np.ndarray) -> np.ndarray:
    """Convierte timestamps UTC ns a minutos desde medianoche America/New_York (vectorizado por hora)."""
    if len(ts_ns) == 0:
        return np.zeros(0, dtype=np.int32)
    uh, inv = np.unique(ts_ns // 3_600_000_000_000, return_inverse=True)
    dt_ny = pd.DatetimeIndex(pd.to_datetime(uh * 3_600_000_000_000, unit="ns", utc=True)).tz_convert("America/New_York")
    h_ny = (dt_ny.hour * 60).to_numpy(dtype=np.int32)
    m_in_h = ((ts_ns % 3_600_000_000_000) // 60_000_000_000).astype(np.int32)
    return h_ny[inv] + m_in_h


def _resumen_spread_buckets(buckets: dict[int, list[np.ndarray]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for hr in sorted(buckets):
        if not buckets[hr]:
            continue
        arr = np.concatenate(buckets[hr])
        if len(arr) == 0:
            continue
        out[str(hr)] = {
            "n_ticks": int(len(arr)),
            "mean_t": round(float(arr.mean()), 3),
            "median_t": round(float(np.median(arr)), 3),
            "p90_t": round(float(np.percentile(arr, 90)), 3),
            "frac_le_1t": round(float((arr <= 1.0 + 1e-9).mean()), 4),
            "frac_le_2t": round(float((arr <= 2.0 + 1e-9).mean()), 4),
        }
    return out


def _resumen_trades(rows: list[dict[str, Any]], label: str, rng: np.random.Generator, n_perm: int = 200) -> dict[str, Any]:
    if not rows:
        return {"id": label, "n": 0, "mean_pts": 0.0, "mean_r": 0.0, "t": 0.0, "p_perm": 1.0, "wr": 0.0}
    df = pd.DataFrame(rows)
    # Agrupar por dia para evitar pseudo-replicacion
    day_r = df.groupby("td")["ret_norm"].sum().to_numpy(float)
    day_pts = df.groupby("td")["pts_net"].sum().to_numpy(float)
    n = len(df)
    nd = len(day_r)
    sd = float(day_r.std(ddof=1)) if nd > 1 else 0.0
    t_val = float(day_r.mean() / (sd / math.sqrt(nd))) if sd > 0 else 0.0
    obs = float(day_r.mean())
    if nd > 5:
        signs = rng.choice([-1.0, 1.0], size=(n_perm, nd))
        perm_means = (signs * day_r[None, :]).mean(axis=1)
        p_perm = float((np.abs(perm_means) >= abs(obs)).mean())
    else:
        p_perm = 1.0
    return {
        "id": label,
        "n_ops": int(n),
        "n_dias": int(nd),
        "mean_pts_net": round(float(df["pts_net"].mean()), 4),
        "mean_pts_gross": round(float(df["pts_gross"].mean()), 4),
        "mean_spread_pts": round(float(df["spr_pts"].mean()), 4),
        "mean_atr_r": round(float(df["ret_norm"].mean()), 4),
        "t_dia": round(t_val, 2),
        "p_perm_200": round(p_perm, 4),
        "wr": round(float((df["pts_net"] > 0).mean()), 3),
        "sum_pts_net": round(float(day_pts.sum()), 2),
    }


def _procesar_instrumento(inst: str, fp: str) -> dict[str, Any]:
    tk = TICK_SIZE[inst]
    pf = pq.ParquetFile(fp)
    cols_all = set(pf.schema_arrow.names)
    has_book = ("bid_ticks" in cols_all) and ("ask_ticks" in cols_all)
    if not has_book:
        return {"inst": inst, "has_book": False, "error": "sin columnas bid_ticks/ask_ticks"}

    i_td = pf.schema_arrow.get_field_index("trade_date")
    por_dia: dict[int, list[int]] = {}
    for g in range(pf.num_row_groups):
        st = pf.metadata.row_group(g).column(i_td).statistics
        if st is None:
            continue
        td_min, td_max = int(st.min), int(st.max)
        if td_max < DESDE or td_min > HASTA or td_min >= HOLDOUT_PRIMERA_SESION:
            continue
        # Solo cargar grupos cuyas sesiones minimas/maximas caen en rango seguro
        if td_min == td_max:
            if _es_desc_estricto(td_min):
                por_dia.setdefault(td_min, []).append(g)
        else:
            por_dia.setdefault(td_min, []).append(g)

    spread_buckets: dict[int, list[np.ndarray]] = {h: [] for h in range(24)}
    daily_feats: list[dict[str, Any]] = []
    # Para limites pasivos K40/K43 en NQ y ES
    limit_checks_5m: list[dict[str, Any]] = []
    limit_checks_15m: list[dict[str, Any]] = []
    dias_procesados = 0
    ticks_validos = 0

    for td_key in sorted(por_dia):
        t = pf.read_row_groups(
            por_dia[td_key],
            columns=["ts_utc_ns", "price_ticks", "volume", "trade_date", "outside_regular", "bid_ticks", "ask_ticks"],
        ).to_pandas()
        t = t[(~t["outside_regular"]) & (t["trade_date"] < HOLDOUT_PRIMERA_SESION)].copy()
        if len(t) == 0:
            continue
        # Filtro estricto DESC por cada fila (por si un row group mezcla meses)
        tds_u = np.unique(t["trade_date"].to_numpy(np.int64))
        desc_u = np.array([d for d in tds_u if _es_desc_estricto(int(d))], dtype=np.int64)
        if len(desc_u) == 0:
            continue
        t = t[t["trade_date"].isin(desc_u)].sort_values("ts_utc_ns", kind="stable")
        if len(t) == 0:
            continue

        ts = t["ts_utc_ns"].to_numpy(np.int64)
        px_t = t["price_ticks"].to_numpy(np.int64)
        vol = t["volume"].to_numpy(np.float64)
        bid_t = t["bid_ticks"].to_numpy(np.int64)
        ask_t = t["ask_ticks"].to_numpy(np.int64)
        tds = t["trade_date"].to_numpy(np.int64)

        ok_book = (bid_t > 0) & (ask_t >= bid_t) & (ask_t - bid_t <= 200)
        if not ok_book.any():
            continue
        ts, px_t, vol, bid_t, ask_t, tds = ts[ok_book], px_t[ok_book], vol[ok_book], bid_t[ok_book], ask_t[ok_book], tds[ok_book]
        ticks_validos += int(len(ts))

        ny_min = _ns_a_ny_min(ts)
        ny_hr = ny_min // 60
        spr_t = (ask_t - bid_t).astype(np.float32)

        # Guardar muestra acotada de spreads por hora NY (max 5000 ticks/dia/hora para memoria)
        for h in np.unique(ny_hr):
            m_h = ny_hr == h
            s_h = spr_t[m_h]
            if len(s_h) > 3000:
                step = max(1, len(s_h) // 3000)
                s_h = s_h[::step]
            spread_buckets[int(h)].append(s_h)

        # Quote-rule aggressor signed volume: +vol si px>=ask, -vol si px<=bid
        s_vol = np.where(px_t >= ask_t, vol, np.where(px_t <= bid_t, -vol, 0.0))

        # Iterar por sesion individual dentro del bloque
        for td in desc_u:
            m_d = tds == td
            if m_d.sum() < 50:
                continue
            dias_procesados += 1
            nm = ny_min[m_d]
            p = px_t[m_d] * tk
            b = bid_t[m_d] * tk
            a = ask_t[m_d] * tk
            v = vol[m_d]
            sv = s_vol[m_d]

            rec: dict[str, Any] = {
                "td": int(td),
                "range_pts": float(p.max() - p.min()),
            }

            def _win_stats(m0: int, m1: int, pfx: str) -> None:
                mw = (nm >= m0) & (nm < m1)
                if mw.sum() < 5:
                    return
                tv = float(v[mw].sum())
                rec[f"{pfx}_ofi"] = float(sv[mw].sum()) / tv if tv > 0 else 0.0
                rec[f"{pfx}_vol"] = tv
                rec[f"{pfx}_ask_end"] = float(a[mw][-1])
                rec[f"{pfx}_bid_end"] = float(b[mw][-1])
                rec[f"{pfx}_mid_end"] = 0.5 * (float(a[mw][-1]) + float(b[mw][-1]))
                rec[f"{pfx}_px_ret"] = float(p[mw][-1] - p[mw][0])

            def _px_at(target_min: int, tol: int = 5, pfx: str = "") -> None:
                mw = (nm >= target_min) & (nm < target_min + tol)
                if mw.sum() == 0:
                    return
                rec[f"{pfx}_ask"] = float(a[mw][0])
                rec[f"{pfx}_bid"] = float(b[mw][0])
                rec[f"{pfx}_mid"] = 0.5 * (float(a[mw][0]) + float(b[mw][0]))

            # Ventanas de subasta/macro
            if inst in ("NQ", "ES"):
                _win_stats(570, 575, "op5")      # 09:30-09:35 NY
                _win_stats(570, 585, "op15")     # 09:30-09:45 NY
                _win_stats(930, 950, "cl20")     # 15:30-15:50 NY
                _px_at(690, 5, "t1130")          # 11:30 NY
                _px_at(950, 3, "t1550")          # 15:50 NY
                _px_at(955, 3, "t1555")          # 15:55 NY
                _px_at(958, 2, "t1558")          # 15:58 NY
                _px_at(571, 3, "t0931")          # 09:31 NY

                # Calibracion real de limites pasivos (K40/K43) tras ruptura ORB 09:30-09:45
                m_orb = (nm >= 570) & (nm < 585)
                m_aft = (nm >= 585) & (nm < 955)
                if m_orb.sum() >= 20 and m_aft.sum() >= 20:
                    oh, ol = float(p[m_orb].max()), float(p[m_orb].min())
                    nm_a, p_a, b_a, a_a = nm[m_aft], p[m_aft], b[m_aft], a[m_aft]
                    hit_up = np.flatnonzero(p_a > oh)
                    hit_dn = np.flatnonzero(p_a < ol)
                    i_up = int(hit_up[0]) if len(hit_up) else 10**9
                    i_dn = int(hit_dn[0]) if len(hit_dn) else 10**9
                    if min(i_up, i_dn) < 10**9 and (nm_a[min(i_up, i_dn)] < 840):
                        side = 1 if i_up < i_dn else -1
                        i0 = i_up if side > 0 else i_dn
                        t_sig = int(nm_a[i0])
                        mkt_fill = float(a_a[i0]) if side > 0 else float(b_a[i0])
                        lim_px = float(b_a[i0]) if side > 0 else float(a_a[i0])
                        exit_px = float(b_a[-1]) if side > 0 else float(a_a[-1])
                        mkt_pts = side * (exit_px - mkt_fill)
                        for timeout_m, bucket_list in ((5, limit_checks_5m), (15, limit_checks_15m)):
                            mw_l = (np.arange(len(nm_a)) > i0) & (nm_a <= t_sig + timeout_m)
                            if side > 0:
                                fills = np.flatnonzero(mw_l & (a_a <= lim_px))
                            else:
                                fills = np.flatnonzero(mw_l & (b_a >= lim_px))
                            filled = len(fills) > 0
                            # Con fallback a mercado si no llena
                            fb_idx = np.flatnonzero(nm_a >= t_sig + timeout_m)
                            if filled:
                                lim_pts = side * (exit_px - lim_px)
                                fb_pts = lim_pts
                            else:
                                lim_pts = 0.0
                                if len(fb_idx):
                                    px_fb = float(a_a[fb_idx[0]]) if side > 0 else float(b_a[fb_idx[0]])
                                    fb_pts = side * (exit_px - px_fb)
                                else:
                                    fb_pts = mkt_pts
                            bucket_list.append({
                                "td": int(td), "filled": bool(filled),
                                "mkt_pts": float(mkt_pts),
                                "lim_only_pts": float(lim_pts),
                                "lim_fb_pts": float(fb_pts),
                                "mkt_pts_if_filled": float(mkt_pts) if filled else np.nan,
                                "mkt_pts_if_missed": float(mkt_pts) if not filled else np.nan,
                            })

            if inst in ("ZB", "GC", "NQ", "ES"):
                _win_stats(510, 515, "m0830")   # 08:30-08:35 NY (macro)
                _px_at(545, 5, "m0905")
                _px_at(635, 5, "m1035")
                _win_stats(780, 785, "m1300")   # 13:00-13:05 NY (subasta Tesoro)
                _px_at(815, 5, "m1335")
                _px_at(900, 5, "m1500")

            daily_feats.append(rec)

    df_d = pd.DataFrame(daily_feats).sort_values("td").reset_index(drop=True) if daily_feats else pd.DataFrame()
    rng = np.random.default_rng(20261225)
    hipotesis: list[dict[str, Any]] = []

    if len(df_d) > 30:
        # ATR20 contiguo (sin cruzar huecos > 5 dias calendario)
        ts_d = pd.to_datetime(df_d["td"].astype(str), format="%Y%m%d")
        gaps = np.r_[99, np.diff(ts_d.to_numpy()).astype("timedelta64[D]").astype(int)]
        seg_id = (gaps > 5).cumsum()
        df_d["atr20"] = df_d.groupby(seg_id)["range_pts"].transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())

        def _eval_ofi(col_ofi: str, pfx_ent: str, pfx_ext: str, mode: str, lbl: str, next_day: bool = False) -> None:
            if not all(c in df_d.columns for c in (col_ofi, f"{pfx_ent}_ask", f"{pfx_ent}_bid")):
                return
            z_ofi = df_d.groupby(seg_id)[col_ofi].transform(
                lambda s: (s - s.shift(1).rolling(20, min_periods=10).mean()) / s.shift(1).rolling(20, min_periods=10).std().replace(0, np.nan)
            )
            rows = []
            for i in range(len(df_d)):
                z = z_ofi.iloc[i]
                atr = df_d["atr20"].iloc[i]
                if not (np.isfinite(z) and np.isfinite(atr) and atr > 0 and abs(z) >= 1.0):
                    continue
                side = (1 if z > 0 else -1) * (1 if mode == "cont" else -1)
                if next_day:
                    if i + 1 >= len(df_d) or seg_id[i + 1] != seg_id[i]:
                        continue
                    ent_a = df_d.get("t0931_ask", pd.Series(dtype=float)).iloc[i + 1]
                    ent_b = df_d.get("t0931_bid", pd.Series(dtype=float)).iloc[i + 1]
                    ext_a = df_d.get("t1555_ask", pd.Series(dtype=float)).iloc[i + 1]
                    ext_b = df_d.get("t1555_bid", pd.Series(dtype=float)).iloc[i + 1]
                else:
                    if f"{pfx_ext}_ask" not in df_d.columns:
                        continue
                    ent_a = df_d[f"{pfx_ent}_ask"].iloc[i]
                    ent_b = df_d[f"{pfx_ent}_bid"].iloc[i]
                    ext_a = df_d[f"{pfx_ext}_ask"].iloc[i]
                    ext_b = df_d[f"{pfx_ext}_bid"].iloc[i]
                if not (np.isfinite(ent_a) and np.isfinite(ent_b) and np.isfinite(ext_a) and np.isfinite(ext_b)):
                    continue
                px_e = ent_a if side > 0 else ent_b
                px_x = ext_b if side > 0 else ext_a
                mid_e = 0.5 * (ent_a + ent_b)
                mid_x = 0.5 * (ext_a + ext_b)
                pts_net = side * (px_x - px_e)
                pts_gross = side * (mid_x - mid_e)
                rows.append({
                    "td": int(df_d["td"].iloc[i]),
                    "pts_net": float(pts_net),
                    "pts_gross": float(pts_gross),
                    "spr_pts": float(pts_gross - pts_net),
                    "ret_norm": float(pts_net / atr),
                })
            hipotesis.append(_resumen_trades(rows, lbl, rng))

        if inst in ("NQ", "ES"):
            df_d["op5e_ask"] = df_d.get("op5_ask_end")
            df_d["op5e_bid"] = df_d.get("op5_bid_end")
            df_d["op15e_ask"] = df_d.get("op15_ask_end")
            df_d["op15e_bid"] = df_d.get("op15_bid_end")
            df_d["cl20e_ask"] = df_d.get("cl20_ask_end")
            df_d["cl20e_bid"] = df_d.get("cl20_bid_end")
            _eval_ofi("op5_ofi", "op5e", "t1130", "cont", f"H_OP5_{inst}_CONT_1130")
            _eval_ofi("op15_ofi", "op15e", "t1555", "cont", f"H_OP15_{inst}_CONT_1555")
            _eval_ofi("cl20_ofi", "cl20e", "t1558", "cont", f"H_MOC_{inst}_DRIFT_1558")
            _eval_ofi("cl20_ofi", "cl20e", "t1555", "fade", f"H_MOC_{inst}_FADE_NEXTDAY", next_day=True)

        if inst in ("ZB", "GC", "NQ", "ES"):
            df_d["m0830e_ask"] = df_d.get("m0830_ask_end")
            df_d["m0830e_bid"] = df_d.get("m0830_bid_end")
            df_d["m1300e_ask"] = df_d.get("m1300_ask_end")
            df_d["m1300e_bid"] = df_d.get("m1300_bid_end")
            _eval_ofi("m0830_ofi", "m0830e", "m0905", "cont", f"H_0830_{inst}_CONT_30M")
            _eval_ofi("m0830_ofi", "m0830e", "m1035", "cont", f"H_0830_{inst}_CONT_120M")
            _eval_ofi("m1300_ofi", "m1300e", "m1335", "cont", f"H_1300_{inst}_CONT_30M")
            _eval_ofi("m1300_ofi", "m1300e", "m1500", "cont", f"H_1300_{inst}_CONT_120M")

    # Resumen limites pasivos
    lim_summary = {}
    for nm_l, lst in (("5m", limit_checks_5m), ("15m", limit_checks_15m)):
        if lst:
            dl = pd.DataFrame(lst)
            lim_summary[nm_l] = {
                "n_signals": int(len(dl)),
                "fill_rate": round(float(dl["filled"].mean()), 4),
                "mean_mkt_pts": round(float(dl["mkt_pts"].mean()), 3),
                "mean_lim_fb_pts": round(float(dl["lim_fb_pts"].mean()), 3),
                "mean_mkt_if_filled": round(float(dl["mkt_pts_if_filled"].mean()), 3),
                "mean_mkt_if_missed": round(float(dl["mkt_pts_if_missed"].mean()), 3),
                "delta_fb_minus_mkt": round(float((dl["lim_fb_pts"] - dl["mkt_pts"]).mean()), 3),
            }

    return {
        "inst": inst,
        "has_book": True,
        "dias_desc_procesados": int(dias_procesados),
        "ticks_validos": int(ticks_validos),
        "spreads_por_hora_ny": _resumen_spread_buckets(spread_buckets),
        "hipotesis_ofi": hipotesis,
        "calibracion_limites_pasivos": lim_summary,
    }


def main() -> int:
    print(f"=== {FAMILIA} | HOLDOUT<{HOLDOUT_PRIMERA_SESION} | edgelab_holdout={_USANDO_EDGELAB_HOLDOUT} ===", flush=True)
    targets = ["MGC", "6J", "ZB", "GC", "ES", "NQ"]
    out: dict[str, Any] = {
        "familia": FAMILIA,
        "holdout_guard": HOLDOUT_PRIMERA_SESION,
        "usando_edgelab_holdout": _USANDO_EDGELAB_HOLDOUT,
        "desde": DESDE,
        "hasta": HASTA,
        "instrumentos": {},
    }
    for inst in targets:
        matches = glob.glob(f"/kaggle/input/**/{inst}_ticks.parquet", recursive=True)
        if not matches:
            print(f"[{inst}] NO ENCONTRADO", flush=True)
            continue
        print(f"[{inst}] procesando {matches[0]} ...", flush=True)
        res = _procesar_instrumento(inst, matches[0])
        out["instrumentos"][inst] = res
        print(f"[{inst}] listo: dias={res.get('dias_desc_procesados', 0)}, ticks={res.get('ticks_validos', 0)}", flush=True)
        if res.get("hipotesis_ofi"):
            for h in res["hipotesis_ofi"]:
                print(f"   {h['id']:28s} n={h['n_ops']:4d} neto={h['mean_atr_r']:+.4f} ATR t={h['t_dia']:+.2f} p={h['p_perm_200']:.3f} pts={h['mean_pts_net']:+.3f}", flush=True)
        if res.get("calibracion_limites_pasivos"):
            for kl, vl in res["calibracion_limites_pasivos"].items():
                print(f"   LIM_{kl}: fill={vl['fill_rate']*100:.1f}% mkt={vl['mean_mkt_pts']:+.2f} lim_fb={vl['mean_lim_fb_pts']:+.2f} if_fill={vl['mean_mkt_if_filled']:+.2f} if_miss={vl['mean_mkt_if_missed']:+.2f}", flush=True)

    out_path = Path("/kaggle/working/P3_RESULTADO.json")
    out_path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"ESCRITO: {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
