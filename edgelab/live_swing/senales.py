"""Evaluador diario de señales congeladas del Núcleo 3P (`IBS_US2` + `TEMPORADA_INTL4` + `CRIPTO_COMBO`)."""
from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab import holdout
from edgelab.sdk.datos import cargar_sesiones_dukascopy_m1, cargar_sesiones_nt8


def _no_cripto() -> set[str]:
    """Acciones, metales y divisas tokenizadas que no van en el universo cripto; lista única en tools/cripto_pit_v2.py."""
    import sys
    t = str(Path(__file__).resolve().parents[2] / "tools")
    if t not in sys.path: sys.path.insert(0, t)
    from cripto_pit_v2 import TRADFI_EXCLUDE
    return set(TRADFI_EXCLUDE)


def evaluar_ibs_dia(
    close: float,
    high: float,
    low: float,
    posicion_abierta: bool = False,
    umbral_entrada: float = 0.10,
) -> tuple[str, float]:
    """Evalúa regla IBS congelada (< 0,10 o <= 0,20 entra, > 0,50 sale)."""
    rng = float(high) - float(low)
    if rng <= 0.0:
        return ("MANTENER" if posicion_abierta else "PLANO"), float("nan")
    ibs = (float(close) - float(low)) / rng
    entra = (ibs <= umbral_entrada) if umbral_entrada > 0.10 else (ibs < umbral_entrada)
    if not posicion_abierta and entra:
        return "COMPRAR", float(ibs)
    if posicion_abierta and ibs > 0.50:
        return "CERRAR", float(ibs)
    return ("MANTENER" if posicion_abierta else "PLANO"), float(ibs)


def en_ventana_temporada(fecha: dt.date) -> tuple[bool, int]:
    """Determina si el lunes de esa semana cae en la ventana [10, 45] días post-trimestre."""
    lunes = fecha - dt.timedelta(days=fecha.weekday())
    qm = (lunes.month - 1) // 3 * 3
    fin_q = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    dias = int((lunes - fin_q).days)
    activo = (10 <= dias <= 45) and (fecha.weekday() < 5)
    return activo, dias


def estado_senales_fecha(
    fecha_str: str,
    posiciones_ibs: dict[str, bool] | None = None,
    datos_dir: Path | None = None,
    parquet_dk: Path | None = None,
    incluir_ibs11: bool = False,
    primas_dir: Path | None = None,
    incluir_cripto_taker: bool = False,
    crypto_dir: Path | None = None,
) -> dict[str, Any]:
    """Calcula el estado de señales del Núcleo 3P para una fecha <= 2026-09-30 (simulación en seco)."""
    f_int = int(fecha_str.replace("-", ""))
    if holdout.es_holdout_trade_date(f_int):
        raise ValueError(f"{fecha_str} pertenece a TERMINAL sellado (>= 2026-10-01); uso exclusivo en vivo externo.")
    pos_map = posiciones_ibs or {}
    dt_obj = dt.date(f_int // 10000, f_int // 100 % 100, f_int % 100)

    ibs_estados: dict[str, Any] = {}
    for sym, etf, mic in (("YM", "DIA", "MYM"), ("RTY", "IWM", "M2K")):
        s = cargar_sesiones_nt8(sym, bloques=("DESC", "REP", "HOLDOUT"), datos_dir=datos_dir)
        s = s[s["fecha"] <= f_int]
        if s.empty:
            continue
        row = s.iloc[-1]
        accion, val_ibs = evaluar_ibs_dia(float(row["c"]), float(row["h"]), float(row["l"]), bool(pos_map.get(sym, False)))
        ibs_estados[sym] = {
            "etf": etf,
            "micro": mic,
            "fecha_sesion": int(row["fecha"]),
            "precio_ref": float(row["c"]),
            "atr20": float(row["atr"]) if np.isfinite(row["atr"]) else 0.0,
            "ibs": None if not np.isfinite(val_ibs) else round(val_ibs, 4),
            "accion": accion,
        }

    temp_act, dias_q = en_ventana_temporada(dt_obj)
    temp_specs = [
        ("DEUIDXEUR", "EWG", "FESX", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("FRAIDXEUR", "EWQ", "FESX", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("JPNIDXJPY", "EWJ/1321.T", "MNK", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220),
        ("AUSIDXAUD", "EWA/IOZ.AX", "SPI", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220),
    ]
    temp_estados: dict[str, Any] = {}
    for inst, etf, fut, tz, ap, ci, mibs, mv in temp_specs:
        s = cargar_sesiones_dukascopy_m1(inst, tz, ap, ci, mibs, min_velas=mv, bloques=("DESC", "REP", "HOLDOUT"), parquet_root=parquet_dk)
        s = s[s["fecha"] <= f_int]
        if s.empty:
            continue
        row = s.iloc[-1]
        accion = "MANTENER_LARGO" if temp_act and dt_obj.weekday() < 4 else ("CERRAR_VIERNES" if temp_act and dt_obj.weekday() == 4 else "PLANO")
        temp_estados[inst] = {
            "etf": etf,
            "futuro": fut,
            "fecha_sesion": int(row["fecha"]),
            "precio_ref": float(row["p_ibs"]),
            "atr20": float(row["atr"]) if np.isfinite(row["atr"]) else 0.0,
            "accion": accion,
        }

    out: dict[str, Any] = {
        "fecha": fecha_str,
        "ventana_temporada": {"activa": bool(temp_act), "dias_desde_trimestre": dias_q},
        "ibs_us2": ibs_estados,
        "temporada_intl4": temp_estados,
        "cripto_combo": {
            "venue": "Lighter Post-Only (0 bps) -> fallback taker 15m / Binance USDT-M",
            "regla": "50% 1D (CM4+XSMOM) + 50% 4H (CM4+XSMOM squeeze_ctrl) dollar-neutral",
            "accion": "REBALANCEO_ACTIVO",
        },
    }
    if incluir_ibs11:
        p_dir = Path(primas_dir) if primas_dir is not None else (Path(__file__).resolve().parents[2] / "data" / "fabrica_primas_prop")
        etfs11 = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "EFA", "EEM")
        ibs11_estados: dict[str, Any] = {}
        for sym in etfs11:
            fp = p_dir / f"{sym}.parquet"
            if not fp.exists():
                continue
            df = pd.read_parquet(fp).sort_values("fecha").reset_index(drop=True)
            df = df[df["fecha"] <= f_int].reset_index(drop=True)
            if len(df) < 20:
                continue
            h_a, l_a, c_a = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float)
            cp_a = np.r_[np.nan, c_a[:-1]]
            tr_a = np.where(np.isfinite(cp_a), np.maximum(h_a, cp_a) - np.minimum(l_a, cp_a), h_a - l_a)
            atr_s = pd.Series(tr_a).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
            row_e = df.iloc[-1]
            acc_e, v_ibs_e = evaluar_ibs_dia(float(row_e["c"]), float(row_e["h"]), float(row_e["l"]), bool(pos_map.get(sym, False)), umbral_entrada=0.20)
            ibs11_estados[sym] = {
                "etf": sym,
                "fecha_sesion": int(row_e["fecha"]),
                "precio_ref": float(row_e["c"]),
                "atr20": float(atr_s[-1]) if np.isfinite(atr_s[-1]) else 0.0,
                "ibs": None if not np.isfinite(v_ibs_e) else round(v_ibs_e, 4),
                "accion": acc_e,
            }
        out["ibs_sectores_11etf"] = ibs11_estados
    if incluir_cripto_taker:
        c_dir = Path(crypto_dir) if crypto_dir is not None else (Path(__file__).resolve().parents[2] / "data" / "crypto_binance_pit_4h")
        stables = {"USDCUSDT", "BUSDUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT", "EURUSDT", "AEURUSDT"} | _no_cripto()
        corte_ts = min(pd.Timestamp("2026-10-01"), pd.Timestamp(dt_obj.isoformat()) + pd.Timedelta(days=1))
        ini_ts = corte_ts - pd.Timedelta(days=35)
        scores_cr = []
        for p_pq in sorted(c_dir.glob("*_4h.parquet")):
            sym_cr = p_pq.stem.replace("_4h", "")
            if sym_cr in stables or not sym_cr.endswith("USDT"):
                continue
            df_c = pd.read_parquet(p_pq, columns=["qvol", "taker_qvol"])
            if df_c.index.tz is not None:
                df_c.index = df_c.index.tz_convert("UTC").tz_localize(None)
            df_c = df_c.loc[(df_c.index >= ini_ts) & (df_c.index < corte_ts)]
            if len(df_c) < 150:
                continue
            qv30 = float(df_c.tail(180)["qvol"].sum())
            d7 = df_c.tail(42)
            qv7 = float(d7["qvol"].sum())
            if qv30 > 0.0 and qv7 > 0.0:
                fl7 = 2.0 * (float(d7["taker_qvol"].sum()) / qv7) - 1.0
                scores_cr.append((sym_cr, qv30, fl7))
        scores_cr.sort(key=lambda x: x[1], reverse=True)
        top30 = scores_cr[:30]
        top30.sort(key=lambda x: x[2], reverse=True)
        out["cripto_taker_7d"] = {
            "fecha_corte": fecha_str,
            "n_universo_liquido": len(top30),
            "longs": [{"sym": s, "flow_7d": round(fl, 4)} for s, _, fl in top30[:6]],
            "shorts": [{"sym": s, "flow_7d": round(fl, 4)} for s, _, fl in top30[-6:]],
        }
    return out
