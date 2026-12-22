#!/usr/bin/env python3
"""Build compact daily signal payload (< 150 KB, strictly < 2026-10-01) and generate
the self-contained Kaggle kernel for Swing-to-Intraday Prop Optimization
(S2I_NEON_FED_OPCIONES). Validates the generated kernel against
edgelab.research.puerta_kernel.validar_script_kernel before writing metadata.
"""
from __future__ import annotations

import base64
import gzip
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(r"E:\EdgeLab-wt-s2i-neon-kaggle-20261221")
OUT_DIR = ROOT / "docs" / "research" / "s2i_neon_fed_opciones"
KAGGLE_DIR = OUT_DIR / "kaggle_kernel"
os.environ.setdefault("EDGELAB_DATOS", r"E:\EdgeLab-rev1206\data")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import noticias  # noqa: E402
from edgelab.calendario_fomc import anuncios  # noqa: E402
from edgelab.research.puerta_kernel import validar_script_kernel  # noqa: E402
from edgelab.sdk import opciones_qqq as OQ  # noqa: E402

CUTOFF = pd.Timestamp("2026-10-01")
CUTOFF_INT = 20261001


def _r4(v) -> float | None:
    if v is None or not np.isfinite(v):
        return None
    return round(float(v), 5)


def build_payload() -> dict:
    # 1. SPY options local GEX / Skew25 / PCR30 (2008-01-03 .. 2025-12-12)
    spy_opt_path = Path(r"E:\EdgeLab-wt-frentes-20261221\docs\research\spy_gex_local_20261221\spy_local_gex_daily.parquet")
    spy_opt = pd.read_parquet(spy_opt_path)
    spy_opt.index = pd.to_datetime(spy_opt.index).tz_localize(None)
    spy_opt = spy_opt[spy_opt.index < CUTOFF].sort_index()

    # 2. QQQ options (2011-03-23 .. 2025-12-15)
    qqq_opt = OQ.serie().copy()
    qqq_opt.index = pd.to_datetime(qqq_opt.index).tz_localize(None)
    qqq_opt = qqq_opt[qqq_opt.index < CUTOFF].sort_index()
    qqq_opt["qqq_skew25"] = qqq_opt["p25"] - qqq_opt["c25"]

    # 3. Free public CBOE vol surface (1990-01-02 .. 2026-09-30)
    vs = pd.read_parquet(r"E:\DatosNuevos_EdgeLab\cboe_vol_surface\vol_surface_daily_pre20261001.parquet")
    vs.index = pd.to_datetime(vs.index).tz_localize(None)
    vs = vs[(vs.index >= pd.Timestamp("2006-01-01")) & (vs.index < CUTOFF)].sort_index()

    # 4. Continuous SPY & QQQ daily closes (< 2026-10-01) for gap-free causal RV20
    def _rv20(path: Path) -> pd.Series:
        df = pd.read_parquet(path)
        idx = pd.to_datetime(df["fecha"].astype(int).astype(str), format="%Y%m%d")
        s = pd.Series(df["c"].to_numpy(float), index=idx).sort_index()
        s = s[s.index < CUTOFF]
        lr = np.log(s / s.shift(1))
        lr = lr.where(lr.abs() < 0.25)
        return (lr ** 2).rolling(20, min_periods=15).mean() * 252.0

    rv20_spy = _rv20(Path(r"E:\EdgeLab-rev1206\data\fabrica_primas_prop\SPY.parquet"))
    rv20_qqq = _rv20(Path(r"E:\EdgeLab-rev1206\data\fabrica_primas_prop\QQQ.parquet"))

    # Merge on union of trading dates 2006-01-01 .. 2026-09-30
    idx_all = (
        vs.index.union(spy_opt.index).union(qqq_opt.index).union(rv20_spy.index).union(rv20_qqq.index)
    )
    idx_all = idx_all[(idx_all >= pd.Timestamp("2006-01-01")) & (idx_all < CUTOFF)].sort_values()

    df = pd.DataFrame(index=idx_all)
    df["skew25"] = spy_opt["skew25"]
    df["skew25_norm"] = spy_opt["skew25"] / spy_opt["iv30"]
    df["pcr_30"] = spy_opt["pcr_30"]
    # Store GEX scaled by 1e9 for compact float representation
    df["gex_2_30"] = spy_opt["gex_2_30"] / 1e9
    df["gex_1_7"] = spy_opt["gex_1_7"] / 1e9
    df["spy_iv30"] = spy_opt["iv30"]
    df["spy_iv_ratio"] = spy_opt["iv7"] / spy_opt["iv30"]
    df["qqq_prima"] = qqq_opt["prima"]
    df["qqq_skew25"] = qqq_opt["qqq_skew25"]
    df["qqq_asim"] = qqq_opt["asimetria"]
    df["qqq_pend"] = qqq_opt["pendiente"]
    df["cboe_skew"] = vs["SKEW"]
    df["cboe_vvix"] = vs["VVIX"]
    df["cboe_vix"] = vs["VIX"]
    df["cboe_vix9d"] = vs["VIX9D"]
    df["cboe_vix3m"] = vs["VIX3M"]
    df["rv20_spy"] = rv20_spy
    df["rv20_qqq"] = rv20_qqq

    dates_int = [int(d.strftime("%Y%m%d")) for d in df.index]
    assert max(dates_int) < CUTOFF_INT, "Leakage check failed in daily table!"

    # Store as columnar dict for maximum gzip compression
    cols = {}
    for c in df.columns:
        cols[c] = [_r4(v) for v in df[c].to_numpy(float)]

    # 5. Exact Fed Calendar (< 2026-10-01)
    fomc_map = {str(k): int(v) for k, v in sorted(anuncios().items()) if int(k) < CUTOFF_INT}

    nc = noticias.cargar()
    nc = nc[nc.ts_utc < pd.Timestamp("2026-10-01", tz="UTC")]

    def _ev_dates(ev_name: str) -> dict[str, int]:
        sub = nc[nc.evento == ev_name].ts_utc.dt.tz_convert("America/New_York")
        out = {}
        for ts in sub:
            d_int = int(ts.year * 10000 + ts.month * 100 + ts.day)
            if d_int < CUTOFF_INT:
                m = int(ts.hour * 60 + ts.minute)
                # Keep earliest release minute if multiple on same day
                k = str(d_int)
                if k not in out or m < out[k]:
                    out[k] = m
        return dict(sorted(out.items()))

    fomc_min = _ev_dates("FOMC_MINUTES")
    fed_test = _ev_dates("FED_CHAIR_TESTIMONY")
    fed_jh = _ev_dates("FED_CHAIR_JACKSON_HOLE")

    payload = {
        "dates": dates_int,
        "cols": cols,
        "fomc_anuncios": fomc_map,
        "fomc_minutes": fomc_min,
        "fed_testimony": fed_test,
        "fed_jackson_hole": fed_jh,
    }
    return payload


KERNEL_TEMPLATE = r'''#!/usr/bin/env python3
"""Kaggle Massive Structured Sweep: Swing-to-Intraday Prop Optimization (DESC ONLY).

Family: S2I_NEON_FED_OPCIONES
Partition: HOLDOUT-A5 strictly DESC only (< 2026-10-01). Zero access to REP, HOLDOUT, EMBARGO, or TERMINAL.
Implements:
  - Exact EdgeLab A5 partition (a5_bloque) + HOLDOUT_PRIMERA_SESION = 20261001 hard gate
  - Exact K68 NT8 roll detection & roll/next-session exclusion (roll_nt8 + resumen_sesiones)
  - Exact K73 scheduled FOMC dates & exact announcement minute filtering
  - Exact EdgeLab canonical micro friction (base & adverso) + real measured hourly spreads (MEDICION.md)
  - Exact Numba port of edgelab/sdk/disparadores.py (inmediata+REENT, barrida, falla_de_rango, vwap_reclamo, vwap_toque, retroceso, giro)
  - ~400 structured trials across 6 signal/execution blocks + BH FDR q over ALL N_trials
  - Consolidated prop-ready baskets (1 R/day cap, flat < 16:40 ET, virgin-REP vs full-production)
  - Real intraday LucidFlex 50K & 150K Monte Carlo survival/payout simulation (using synchronized M1 intraday MAE, with 1.0x, 0.5x, and 0.0x Hall-2026 zero-edge controls)
"""
from __future__ import annotations

import base64
import datetime as dt
import gc
import gzip
import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

# ==============================================================================
# 1. HARD ANTI-LEAKAGE & PREREGISTRATION CONSTANTS (HOLDOUT-A5 / K68 / K73)
# ==============================================================================
FAMILIA = "S2I_NEON_FED_OPCIONES"
PREREGISTRO = "EXPLORACION_DESC_S2I_NEON_FED_OPCIONES_20261221"
HOLDOUT_PRIMERA_SESION = 20261001
HOLDOUT_APERTURA_UTC_NS = 1_790_805_600_000_000_000
A5_SEMILLA = "EdgeLab-HOLDOUT-A5-v1"
A5_REPARTO = (("DESC", 7), ("REP", 2), ("HOLDOUT", 3))
SEED = 20261221

def _find_data_dir() -> Path:
    root = Path("/kaggle/input")
    direct = root / "edgelab-nt8-m1-futuros"
    if (direct / "ES_M1_nonadj_utc.parquet").exists():
        return direct
    for p in root.rglob("ES_M1_nonadj_utc.parquet"):
        return p.parent
    raise FileNotFoundError(f"ES_M1_nonadj_utc.parquet not found under {root}; entries: {list(root.rglob('*'))[:20]}")


DATA_DIR = Path("/kaggle/input/edgelab-nt8-m1-futuros")
OUT_DIR = Path("/kaggle/working")

_A5_CACHE: dict[int, dict[int, str]] = {}


def a5_meses(anio: int) -> dict[int, str]:
    anio = int(anio)
    if anio in _A5_CACHE:
        return _A5_CACHE[anio]
    sem = int.from_bytes(hashlib.sha256(f"{A5_SEMILLA}:{anio}".encode()).digest()[:8], "little")
    perm = np.random.default_rng(sem).permutation(np.arange(1, 13))
    out, i = {}, 0
    for nombre, k in A5_REPARTO:
        for m in perm[i:i + k]:
            out[int(m)] = nombre
        i += k
    _A5_CACHE[anio] = out
    return out


def _dia_habil(td: int, paso: int) -> int:
    d = dt.date(td // 10000, td // 100 % 100, td % 100) + dt.timedelta(days=paso)
    while d.weekday() >= 5:
        d += dt.timedelta(days=paso)
    return int(d.strftime("%Y%m%d"))


def a5_bloque(trade_date) -> str:
    td = int(str(trade_date).replace("-", "")[:8])
    if td >= HOLDOUT_PRIMERA_SESION:
        return "TERMINAL"
    b = a5_meses(td // 10000)[td // 100 % 100]
    if b != "HOLDOUT":
        for v in (_dia_habil(td, 1), _dia_habil(td, -1)):
            if v < HOLDOUT_PRIMERA_SESION and a5_meses(v // 10000)[v // 100 % 100] == "HOLDOUT":
                return "EMBARGO"
    return b


# ==============================================================================
# 2. EMBEDDED COMPACT DAILY SIGNAL PAYLOAD (STRICTLY < 2026-10-01)
# ==============================================================================
PAYLOAD_B64 = "__PAYLOAD_B64__"


def load_payload() -> tuple[pd.DataFrame, dict[int, int], dict[int, int], dict[int, int], dict[int, int]]:
    raw = json.loads(gzip.decompress(base64.b64decode(PAYLOAD_B64)).decode("utf-8"))
    dates = np.array(raw["dates"], dtype=np.int64)
    assert int(dates.max()) < HOLDOUT_PRIMERA_SESION, "Payload leakage detected!"
    idx = pd.to_datetime(dates.astype(str), format="%Y%m%d")
    df = pd.DataFrame({k: np.array([np.nan if v is None else float(v) for v in vals], dtype=np.float64)
                       for k, vals in raw["cols"].items()}, index=idx)
    fomc_an = {int(k): int(v) for k, v in raw["fomc_anuncios"].items() if int(k) < HOLDOUT_PRIMERA_SESION}
    fomc_min = {int(k): int(v) for k, v in raw["fomc_minutes"].items() if int(k) < HOLDOUT_PRIMERA_SESION}
    fed_test = {int(k): int(v) for k, v in raw["fed_testimony"].items() if int(k) < HOLDOUT_PRIMERA_SESION}
    fed_jh = {int(k): int(v) for k, v in raw["fed_jackson_hole"].items() if int(k) < HOLDOUT_PRIMERA_SESION}
    return df, fomc_an, fomc_min, fed_test, fed_jh


# ==============================================================================
# 3. CANONICAL COSTS & REAL HOURLY SPREADS (costos_canonicos.json + MEDICION.md)
# ==============================================================================
MICRO_MAP = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "EMD": "EMD", "ZN": "ZN", "ZB": "ZB", "GC": "MGC"}
TICK_SIZE = {"ES": 0.25, "NQ": 0.25, "YM": 1.0, "RTY": 0.1, "EMD": 0.1, "ZN": 0.015625, "ZB": 0.03125, "GC": 0.1}
FRIC_BASE_PTS = {
    "ES": 1.155, "NQ": 1.9775, "YM": 7.49, "RTY": 0.5761,
    "EMD": 0.6266, "ZN": 0.049495, "ZB": 0.09651, "GC": 0.692,
}
FRIC_ADV_PTS = {
    "ES": 1.655, "NQ": 2.4775, "YM": 9.49, "RTY": 0.7761,
    "EMD": 0.8266, "ZN": 0.080745, "ZB": 0.15901, "GC": 0.892,
}
# Reference canonical RTH spread (ticks) used as baseline inside FRIC_BASE_PTS
CANON_SPREAD_TICKS = {"ES": 1.09, "NQ": 3.03, "YM": 1.69, "RTY": 1.76, "EMD": 3.89, "ZN": 1.00, "ZB": 1.00, "GC": 2.72}


def spread_hora_ticks(sym: str, m_ny: int) -> float:
    """Measured spread (ticks) by NY session minute (m_ny in [-360, 1020]), from MEDICION.md."""
    if sym == "ES":
        if m_ny < -240: return 1.182      # 18:00-20:00
        if m_ny < 180: return 1.160       # 20:00-03:00
        if m_ny < 500: return 1.140       # 03:00-08:20
        if m_ny < 570: return 1.120       # 08:20-09:30
        if m_ny < 960: return 1.086       # 09:30-16:00
        return 1.242                       # 16:00-16:35
    if sym == "NQ":
        if m_ny < -240: return 6.695
        if m_ny < 180: return 6.000
        if m_ny < 500: return 5.281
        if m_ny < 570: return 4.400
        if m_ny < 960: return 3.560
        return 5.528
    if sym == "YM":
        if m_ny < -240: return 3.269
        if m_ny < 180: return 2.950
        if m_ny < 500: return 2.667
        if m_ny < 570: return 2.200
        if m_ny < 960: return 1.727
        return 2.384
    if sym == "RTY":
        if m_ny < -240: return 3.560      # conservative +1.80t overnight
        if m_ny < 180: return 3.200
        if m_ny < 500: return 2.860
        if m_ny < 570: return 2.360
        if m_ny < 960: return 1.760
        return 2.460
    if sym == "EMD":
        if m_ny < -240: return 6.890      # conservative +3.00t overnight
        if m_ny < 180: return 6.200
        if m_ny < 500: return 5.890
        if m_ny < 570: return 4.890
        if m_ny < 960: return 3.890
        return 5.000
    if sym in ("ZN", "ZB"):
        return 1.20 if m_ny < 500 else 1.00
    if sym == "GC":
        return 3.40 if m_ny < 500 else 2.72
    return CANON_SPREAD_TICKS[sym]


def fric_real_pts(sym: str, m_in: int, m_out: int) -> float:
    """Real hourly RT friction (pts): canonical base + extra half-spread at entry & exit hours."""
    sp_rt = 0.5 * (spread_hora_ticks(sym, m_in) + spread_hora_ticks(sym, m_out))
    extra_t = max(0.0, sp_rt - CANON_SPREAD_TICKS[sym])
    return FRIC_BASE_PTS[sym] + extra_t * TICK_SIZE[sym]


# ==============================================================================
# 4. EXACT K68 ROLL DETECTION & SESSION MATRIX BUILDER (STRICTLY DESC ONLY!)
# ==============================================================================
M0, COLUMNAS_MIN = -360, 1380
TRIMESTRAL = (3, 6, 9, 12)
ROLL_CAL = {
    **{s: (TRIMESTRAL, (4, 18)) for s in ("ES", "NQ", "YM", "RTY", "EMD")},
    **{s: ((2, 5, 8, 11), (18, 31)) for s in ("ZB", "ZN")},
    "GC": ((1, 3, 5, 7, 9, 11), (18, 31)),
}
K_MEDIANA = 4.0


def minuto(hhmm: str) -> int:
    m = int(hhmm[:2]) * 60 + int(hhmm[3:])
    return m - 1440 if m >= 1080 else m


def fecha_operativa(idx: pd.DatetimeIndex) -> np.ndarray:
    t = idx + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy(np.int64)


def _reaperturas(D: pd.DataFrame, pausa_min: int = 30) -> pd.DataFrame:
    t = D.index
    dt_arr = np.diff(t.values)
    i = np.flatnonzero(dt_arr >= np.timedelta64(pausa_min, "m")) + 1
    horas = dt_arr[i - 1] / np.timedelta64(1, "h")
    salto = D["o"].to_numpy()[i] - D["c"].to_numpy()[i - 1]
    ti = pd.DatetimeIndex(t[i])
    min_arr = ti.hour * 60 + ti.minute
    habitual = pd.Series(min_arr[horas < 3]).groupby(ti.year[horas < 3]).agg(lambda x: x.mode().iloc[0])
    hab = habitual.reindex(ti.year).ffill().bfill().to_numpy()
    fuera = np.abs(((min_arr - hab + 720) % 1440) - 720) >= 120
    tipo = np.where(horas < 3, "corta", np.where(fuera & (horas >= 4), "anomala", np.where(horas >= 22, "larga", "otra")))
    return pd.DataFrame({"i": i, "salto": salto, "horas": horas, "tipo": tipo}, index=t[i])


def saltos_por_empalme(M: pd.DataFrame, sym: str) -> dict[int, float]:
    meses, (d0, d1) = ROLL_CAL[sym]
    r = _reaperturas(M)
    r = r[r["horas"] < 96]
    larga = r["tipo"] == "larga"
    med = float(np.median(np.abs(r.loc[larga, "salto"]))) if larga.any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v["tipo"] == "anomala") | ((v["tipo"] == "larga") & (v["salto"].abs() >= K_MEDIANA * (med or 1e-12)))]
    out: dict[int, float] = {}
    for t, s in zip(pd.DatetimeIndex(sosp.index), sosp["salto"].to_numpy(float)):
        fe = int(fecha_operativa(pd.DatetimeIndex([t]))[0])
        if abs(s) > abs(out.get(fe, 0.0)):
            out[fe] = s
    return out


class Mercado:
    def __init__(self, sym: str, ses, contigua, empalme, O, H, L, C, V, c16, atr20, ibs_prev):
        self.sym = sym
        self.ses = ses
        self.contigua = contigua
        self.empalme = empalme
        self.O = O
        self.H = H
        self.L = L
        self.C = C
        self.V = V
        self.c16 = c16
        self.atr20 = atr20
        self.ibs_prev = ibs_prev
        self.limpia = contigua & ~empalme & ~np.r_[False, empalme[:-1]]

    def col(self, m: int) -> int:
        return m - M0

    def previo(self, x: np.ndarray) -> np.ndarray:
        y = np.full(len(x), np.nan)
        y[1:] = np.asarray(x, float)[:-1]
        y[~self.contigua] = np.nan
        return y


def load_mercado_desc(sym: str) -> Mercado:
    p = DATA_DIR / f"{sym}_M1_nonadj_utc.parquet"
    D = pd.read_parquet(p)
    t = pd.DatetimeIndex(D.index if "datetime" not in D else D["datetime"]).astype("datetime64[ns]")
    # HARD GATE 1: drop anything >= HOLDOUT_APERTURA_UTC_NS
    ok = t.asi8 < HOLDOUT_APERTURA_UTC_NS
    D, t = D[ok], t[ok]
    ny = t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    M = pd.DataFrame(dict(
        o=D["open"].to_numpy(float), h=D["high"].to_numpy(float),
        l=D["low"].to_numpy(float), c=D["close"].to_numpy(float),
        v=D["volume"].to_numpy(float),
    ), index=ny)
    del D, t, ny
    fe = fecha_operativa(M.index)
    u_fe = np.unique(fe)
    bl = {int(x): a5_bloque(int(x)) for x in u_fe}
    # HARD GATE 2: STRICTLY DESC ONLY!
    keep = np.array([bl[int(x)] == "DESC" for x in fe], dtype=bool)
    M = M[keep].sort_index()
    del fe, keep

    saltos = saltos_por_empalme(M, sym)
    idx = pd.DatetimeIndex(M.index)
    f = fecha_operativa(idx)
    m_raw = (idx.hour * 60 + idx.minute).to_numpy(np.int64)
    m_ses = np.where(m_raw >= 1080, m_raw - 1440, m_raw)

    # Session summary for contigua, empalme, c16
    hasta16 = (m_raw >= 1080) | (m_raw <= 960)
    ses_u = np.unique(f)
    n = len(ses_u)
    assert int(ses_u.max()) < HOLDOUT_PRIMERA_SESION
    for sf in ses_u:
        assert a5_bloque(int(sf)) == "DESC"

    empalme = np.zeros(n, dtype=bool)
    offs = np.zeros(n, dtype=np.float64)
    for fe_s, salto in saltos.items():
        j = int(np.searchsorted(ses_u, int(fe_s)))
        if j < n and ses_u[j] == int(fe_s):
            offs[:j] += float(salto)
            empalme[j] = True

    def _d(x: int) -> dt.date:
        return dt.date(x // 10000, x // 100 % 100, x % 100)

    dias_diff = np.array([(_d(int(b)) - _d(int(a))).days for a, b in zip(ses_u[:-1], ses_u[1:])])
    contigua = np.r_[False, dias_diff <= 5]

    # Build [n, 1380] session matrices
    ok_c = (m_ses - M0 >= 0) & (m_ses - M0 < COLUMNAS_MIN)
    ii = np.searchsorted(ses_u, f[ok_c])
    jj = (m_ses - M0)[ok_c]
    O = np.full((n, COLUMNAS_MIN), np.nan, dtype=np.float64)
    H = np.full((n, COLUMNAS_MIN), np.nan, dtype=np.float64)
    L = np.full((n, COLUMNAS_MIN), np.nan, dtype=np.float64)
    C = np.full((n, COLUMNAS_MIN), np.nan, dtype=np.float64)
    V = np.full((n, COLUMNAS_MIN), np.nan, dtype=np.float64)
    O[ii, jj] = M["o"].to_numpy(float)[ok_c]
    H[ii, jj] = M["h"].to_numpy(float)[ok_c]
    L[ii, jj] = M["l"].to_numpy(float)[ok_c]
    C[ii, jj] = M["c"].to_numpy(float)[ok_c]
    V[ii, jj] = M["v"].to_numpy(float)[ok_c]

    # c16 (back-adjusted for continuous returns, matching resumen_sesiones)
    s_c16 = pd.Series(M["c"].to_numpy(float)[hasta16], index=f[hasta16]).groupby(level=0).last()
    rth_ok = pd.Series(np.ones(len(M)), index=f)[(m_raw > 570) & (m_raw <= 960)].groupby(level=0).size()
    c16 = s_c16.reindex(ses_u).to_numpy(float) + offs
    c16[~np.isin(ses_u, rth_ok.index.to_numpy())] = np.nan

    # Exact EdgeLab ATR20: RTH [09:30, 15:56) range, rolling 20 mean shifted by 1
    s_rth = slice(570 - M0, 956 - M0)
    H_rth, L_rth = H[:, s_rth], L[:, s_rth]
    hay_rth = np.isfinite(H_rth).any(1)
    h_r = np.where(hay_rth, np.max(np.where(np.isfinite(H_rth), H_rth, -np.inf), 1), np.nan)
    l_r = np.where(hay_rth, np.min(np.where(np.isfinite(L_rth), L_rth, np.inf), 1), np.nan)
    atr20 = pd.Series(np.where(h_r > l_r, h_r - l_r, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy(float)

    # Exact EdgeLab IBS10 (previous session RTH [09:30, 15:55), close = open at 15:55..16:00)
    s_ibs = slice(570 - M0, 955 - M0)
    H_i, L_i = H[:, s_ibs], L[:, s_ibs]
    hay_i = np.isfinite(H_i).any(1)
    hi_i = np.where(hay_i, np.max(np.where(np.isfinite(H_i), H_i, -np.inf), 1), np.nan)
    lo_i = np.where(hay_i, np.min(np.where(np.isfinite(L_i), L_i, np.inf), 1), np.nan)
    W_o = O[:, 955 - M0:961 - M0]
    ok_o = np.isfinite(W_o)
    c_1555 = np.where(ok_o.any(1), W_o[np.arange(n), ok_o.argmax(1)], np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        ibs_today = np.where(hi_i > lo_i, (c_1555 - lo_i) / (hi_i - lo_i), np.nan)
    ibs_prev = np.full(n, np.nan)
    ibs_prev[1:] = ibs_today[:-1]
    ibs_prev[~contigua] = np.nan

    del M
    gc.collect()
    return Mercado(sym, ses_u, contigua, empalme, O, H, L, C, V, c16, atr20, ibs_prev)


# ==============================================================================
# 5. NUMBA DISPARADORES & EXECUTION ENGINE (PORT OF edgelab/sdk/disparadores.py)
# ==============================================================================
@njit(cache=False)
def _extremo(X: np.ndarray, n: int, signo: float) -> np.ndarray:
    f, c = X.shape
    Y = np.full((f, c), np.nan)
    cola = np.empty(c, np.int64)
    for i in range(f):
        a = 0
        b = 0
        for j in range(c):
            while a < b and cola[a] <= j - n:
                a += 1
            if np.isfinite(X[i, j]):
                while a < b and signo * X[i, cola[b - 1]] <= signo * X[i, j]:
                    b -= 1
                cola[b] = j
                b += 1
            if a < b:
                Y[i, j] = X[i, cola[a]]
    return Y


@njit(cache=False)
def _llenar(X: np.ndarray) -> np.ndarray:
    Y = X.copy()
    for i in range(X.shape[0]):
        for j in range(1, X.shape[1]):
            if not np.isfinite(Y[i, j]):
                Y[i, j] = Y[i, j - 1]
    return Y


def _atras(X: np.ndarray, k: int) -> np.ndarray:
    Y = np.full(X.shape, np.nan)
    Y[:, k:] = X[:, :-k]
    return Y


def _nuevo(x: np.ndarray) -> np.ndarray:
    y = x.copy()
    y[:, 1:] &= ~x[:, :-1]
    return y


def _vwap(H: np.ndarray, L: np.ndarray, C: np.ndarray, V: np.ndarray) -> np.ndarray:
    v = np.nan_to_num(V)
    t = np.nan_to_num((H + L + C) / 3.0)
    a = np.cumsum(v, 1)
    return np.where(a > 0, np.cumsum(v * t, 1) / np.where(a > 0, a, 1.0), np.nan)


def compute_trigger(name: str, M: Mercado, i0: int, w: int, params: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    O, H, L, C, V = M.O[:, :w], M.H[:, :w], M.L[:, :w], M.C[:, :w], M.V[:, :w]
    u = M.atr20[:, None]
    if name == "inmediata":
        d = np.zeros(C.shape, dtype=np.bool_)
        d[:, i0:] = True
        return d, C - u
    Cf = _llenar(C)
    if name == "retroceso":
        atr = float(params.get("atr", 0.25))
        Y = np.full(H.shape, np.nan)
        Y[:, i0:] = np.maximum.accumulate(np.where(np.isfinite(H[:, i0:]), H[:, i0:], -np.inf), axis=1)
        ref = np.where(np.isfinite(Y), Y, np.nan)
        return _nuevo(Cf <= ref - atr * u), Cf - atr * u
    if name == "giro":
        atr = float(params.get("atr", 0.25))
        velas = int(params.get("velas", 5))
        mem = int(params.get("memoria", 60))
        piso = _extremo(L, mem, -1.0)
        cayo = _extremo(H, mem, 1.0) - _extremo(L, velas * 2, -1.0) >= atr * u
        return _nuevo(cayo & (Cf > _atras(_extremo(H, velas, 1.0), 1))), piso
    if name == "barrida":
        mem = int(params.get("memoria", 120))
        esp = int(params.get("espera", 15))
        atr_min = float(params.get("atr_min", 0.0))
        nivel = _atras(_extremo(L, mem, -1.0), esp)
        piso = _extremo(L, esp, -1.0)
        return _nuevo((piso < nivel - atr_min * u) & (Cf > nivel)), piso
    if name == "falla_de_rango":
        rango = int(params.get("rango", 30))
        esp = int(params.get("espera", 60))
        b_seg = L[:, i0:i0 + rango]
        ok = np.isfinite(b_seg).any(1)
        base = np.where(ok, np.min(np.where(np.isfinite(b_seg), b_seg, np.inf), 1), np.nan)[:, None]
        piso = _extremo(L, esp, -1.0)
        d = (piso < base) & (Cf > base)
        d[:, :i0 + rango] = False
        return _nuevo(d), piso
    if name == "vwap_reclamo":
        ma = int(params.get("minutos_abajo", 30))
        atr = float(params.get("atr", 0.0))
        vw = _vwap(H, L, C, V)
        diff = np.where(np.isfinite(C), Cf - vw, np.nan)
        abajo = _extremo(diff, ma, 1.0)
        lejos = _extremo(diff, ma, -1.0)
        return _nuevo((Cf > vw) & (_atras(abajo, 1) < 0.0) & (_atras(lejos, 1) <= -atr * u)), _extremo(L, ma, -1.0)
    if name == "vwap_toque":
        atr = float(params.get("atr", 0.25))
        vw = _vwap(H, L, C, V)
        return _nuevo(Cf <= vw - atr * u), Cf - atr * u
    raise ValueError(f"Unknown trigger: {name}")


@njit(cache=False)
def sim_direct_numba(
    O: np.ndarray, L: np.ndarray, u: np.ndarray,
    i0: int, i1: int, tol: int, stop_atr: float,
    fric_base: float, fric_real: float, fric_adv: float,
    valid_in: np.ndarray,
):
    """Direct entry at i0 (first valid bar within tol), exit at i1 (open, within tol).
    Returns per-session arrays: valid, bruto_R, cost_base_R, cost_real_R, cost_adv_R, mae_R, stop_hit,
    AND an intraday min equity array (min_eq_R, realized-to-date + unrealized low, which equals -mae_R for 1-shot)."""
    n = O.shape[0]
    ok_out = np.zeros(n, np.bool_)
    bruto = np.zeros(n, np.float64)
    cb = np.zeros(n, np.float64)
    cr = np.zeros(n, np.float64)
    ca = np.zeros(n, np.float64)
    mae = np.zeros(n, np.float64)
    hit = np.zeros(n, np.bool_)
    for i in range(n):
        if not valid_in[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        # Find entry bar in [i0, min(i0+tol, i1)]
        e = -1
        lim_e = min(i0 + tol, i1)
        for j in range(i0, lim_e + 1):
            if np.isfinite(O[i, j]):
                e = j
                break
        if e < 0:
            continue
        # Find exit bar in [i1, min(i1+tol, cols-1)]
        fin = -1
        lim_x = min(i1 + tol, O.shape[1] - 1)
        for j in range(i1, lim_x + 1):
            if np.isfinite(O[i, j]):
                fin = j
                break
        if fin < 0 or fin <= e:
            continue
        pe = O[i, e]
        px = O[i, fin]
        riesgo = u[i] * (stop_atr if stop_atr > 0.0 else 1.0)
        sp = pe - riesgo
        sale = px
        toca = False
        peor = pe
        for m in range(e, fin):
            lm = L[i, m]
            if not np.isfinite(lm):
                continue
            if lm < peor:
                peor = lm
            if stop_atr > 0.0 and lm <= sp:
                if m > e and np.isfinite(O[i, m]) and O[i, m] < sp:
                    sale = O[i, m]
                else:
                    sale = sp
                toca = True
                break
        ok_out[i] = True
        bruto[i] = (sale - pe) / riesgo
        cb[i] = fric_base / riesgo
        cr[i] = fric_real / riesgo
        ca[i] = fric_adv / riesgo
        mae[i] = max(0.0, (pe - peor) / riesgo) if not toca else max(0.0, (pe - sale) / riesgo)
        hit[i] = toca
    return ok_out, bruto, cb, cr, ca, mae, hit


@njit(cache=False)
def sim_trigger_numba(
    D: np.ndarray, S: np.ndarray, O: np.ndarray, L: np.ndarray, u: np.ndarray,
    i0: int, i1: int, tol: int, stop_atr: float, estructural: bool,
    tope: int, enfriamiento: int,
    fric_base: float, fric_real: float, fric_adv: float,
    valid_in: np.ndarray,
):
    """Multi-shot trigger / blind re-entry engine matching edgelab/sdk/disparadores.py::ejecutar.
    Tracks exact cumulative intraday minimum equity (cum_min_R) across all shots in the session!"""
    n = O.shape[0]
    ok_out = np.zeros(n, np.bool_)
    bruto = np.zeros(n, np.float64)
    cb = np.zeros(n, np.float64)
    cr = np.zeros(n, np.float64)
    ca = np.zeros(n, np.float64)
    mae = np.zeros(n, np.float64)       # worst cumulative intraday drawdown in R (>=0)
    hit = np.zeros(n, np.bool_)
    shots = np.zeros(n, np.int64)
    for i in range(n):
        if not valid_in[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        # Find exit bar in [i1, min(i1+tol, cols-1)]
        fin = -1
        lim_x = min(i1 + tol, O.shape[1] - 1)
        for j in range(i1, lim_x + 1):
            if np.isfinite(O[i, j]):
                fin = j
                break
        if fin < 0 or fin <= i0:
            continue
        px = O[i, fin]
        j = i0
        k = 0
        cum_bruto = 0.0
        cum_cb = 0.0
        cum_cr = 0.0
        cum_ca = 0.0
        cum_min_eq = 0.0
        any_hit = False
        while j < fin and k < tope:
            if not D[i, j]:
                j += 1
                continue
            e = j + 1
            while e < fin and not np.isfinite(O[i, e]):
                e += 1
            if e >= fin or e > j + 15:
                j += 1
                continue
            pe = O[i, e]
            if estructural:
                riesgo = pe - S[i, j]
                if not np.isfinite(riesgo) or riesgo > 1.5 * u[i]:
                    j += 1
                    continue
                if riesgo < 0.05 * u[i]:
                    riesgo = 0.05 * u[i]
            else:
                riesgo = u[i] * (stop_atr if stop_atr > 0.0 else 1.0)
            hay_stop = estructural or (stop_atr > 0.0)
            sp = pe - riesgo
            sale = px
            x = fin
            toca = False
            peor = pe
            for m in range(e, fin):
                lm = L[i, m]
                if not np.isfinite(lm):
                    continue
                if lm < peor:
                    peor = lm
                if hay_stop and lm <= sp:
                    if m > e and np.isfinite(O[i, m]) and O[i, m] < sp:
                        sale = O[i, m]
                    else:
                        sale = sp
                    x = m
                    toca = True
                    break
            shot_mae = (pe - sale) / riesgo if toca else (pe - peor) / riesgo
            # Worst equity reached during this shot (after prior realized PnL & costs)
            eq_low = (cum_bruto - cum_cr) - shot_mae - (fric_real / riesgo)
            if eq_low < cum_min_eq:
                cum_min_eq = eq_low
            cum_bruto += (sale - pe) / riesgo
            cum_cb += fric_base / riesgo
            cum_cr += fric_real / riesgo
            cum_ca += fric_adv / riesgo
            if toca:
                any_hit = True
            k += 1
            j = max(x + enfriamiento, j + 1)
        if k > 0:
            ok_out[i] = True
            bruto[i] = cum_bruto
            cb[i] = cum_cb
            cr[i] = cum_cr
            ca[i] = cum_ca
            mae[i] = max(0.0, -cum_min_eq)
            hit[i] = any_hit
            shots[i] = k
    return ok_out, bruto, cb, cr, ca, mae, hit, shots


@njit(cache=False)
def sim_m1_equity_curve_numba(
    O: np.ndarray, L: np.ndarray, C: np.ndarray, u: np.ndarray,
    i0: int, i1: int, tol: int, stop_atr: float, fric_real: float, active_mask: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Build exact synchronized M1 intraday equity low curve [n_active, 1380] for basket MAE aggregation!
    Returns (end_R, low_curve_R) for active sessions."""
    n = O.shape[0]
    cols = O.shape[1]
    end_R = np.zeros(n, np.float64)
    low_curve = np.zeros((n, cols), np.float64)
    executed = np.zeros(n, np.bool_)
    for i in range(n):
        if not active_mask[i] or not np.isfinite(u[i]) or u[i] <= 0.0:
            continue
        e = -1
        for j in range(i0, min(i0 + tol, i1) + 1):
            if np.isfinite(O[i, j]):
                e = j
                break
        if e < 0:
            continue
        fin = -1
        for j in range(i1, min(i1 + tol, cols - 1) + 1):
            if np.isfinite(O[i, j]):
                fin = j
                break
        if fin < 0 or fin <= e:
            continue
        executed[i] = True
        pe = O[i, e]
        px = O[i, fin]
        riesgo = u[i] * (stop_atr if stop_atr > 0.0 else 1.0)
        sp = pe - riesgo
        cost_r = fric_real / riesgo
        stopped = False
        realized = 0.0
        for m in range(e, fin):
            if stopped:
                low_curve[i, m] = realized
                continue
            lm = L[i, m]
            if not np.isfinite(lm):
                low_curve[i, m] = low_curve[i, m - 1] if m > e else -cost_r
                continue
            if stop_atr > 0.0 and lm <= sp:
                sale = O[i, m] if (m > e and np.isfinite(O[i, m]) and O[i, m] < sp) else sp
                realized = (sale - pe) / riesgo - cost_r
                low_curve[i, m] = realized
                stopped = True
            else:
                low_curve[i, m] = (lm - pe) / riesgo - cost_r
        if not stopped:
            realized = (px - pe) / riesgo - cost_r
        for m in range(fin, cols):
            low_curve[i, m] = realized
        end_R[i] = realized
    return end_R, low_curve, executed


# ==============================================================================
# 6. STATISTICAL EVALUATION ENGINE (PLACEBO, BOOTSTRAP, NO3, SIN_IBS, BH FDR)
# ==============================================================================
def bh_fdr(ps: list[float], q: float = 0.10) -> tuple[list[bool], list[float]]:
    k = len(ps)
    if k == 0:
        return [], []
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    qv = np.empty_like(q_ord)
    qv[ord_i] = q_ord
    return (qv <= q).tolist(), qv.tolist()


@njit(cache=False)
def _boot_p_and_sh(m: np.ndarray, reps_p: int, reps_sh: int, bloque: int, seed: int):
    n = len(m)
    if n < 3:
        return 1.0, 0.0, 0.0, 0.0
    mu = 0.0
    for i in range(n):
        mu += m[i]
    mu /= n
    var = 0.0
    for i in range(n):
        d = m[i] - mu
        var += d * d
    sd = math.sqrt(var / (n - 1))
    if sd <= 1e-12:
        return 1.0, 0.0, 0.0, 0.0
    sh_obs = mu / sd * math.sqrt(12.0)

    np.random.seed(seed)
    ge = 0
    for _ in range(reps_p):
        s = 0.0
        for _j in range(n):
            idx = np.random.randint(n)
            s += (m[idx] - mu)
        if s / n >= mu:
            ge += 1
    p_boot = (ge + 1.0) / (reps_p + 1.0)

    sh_arr = np.empty(reps_sh, np.float64)
    p_jump = 1.0 / bloque
    for r in range(reps_sh):
        i = np.random.randint(n)
        s = 0.0
        s2 = 0.0
        for _j in range(n):
            v = m[i]
            s += v
            s2 += v * v
            if np.random.random() < p_jump:
                i = np.random.randint(n)
            else:
                i = (i + 1) % n
        mr = s / n
        vr = (s2 - n * mr * mr) / (n - 1)
        sh_arr[r] = 0.0 if vr <= 1e-12 else (mr / math.sqrt(vr) * math.sqrt(12.0))
    sh_arr.sort()
    lo = sh_arr[int(0.05 * reps_sh)]
    hi = sh_arr[int(0.95 * reps_sh)]
    return p_boot, sh_obs, lo, hi


@njit(cache=False)
def _placebo_circular(R_mat: np.ndarray, hay_mat: np.ndarray, E_mat: np.ndarray, obs_mean: float, reps: int, seed: int) -> float:
    n_days, n_mkt = R_mat.shape
    if n_days < 30:
        return 1.0
    np.random.seed(seed)
    ge = 0
    for _ in range(reps):
        k = np.random.randint(10, n_days - 10)
        tot = 0.0
        cnt = 0
        for i in range(n_days):
            si = (i - k) % n_days
            for j in range(n_mkt):
                if E_mat[si, j] and hay_mat[i, j]:
                    tot += R_mat[i, j]
                    cnt += 1
        if cnt > 0 and (tot / cnt) >= obs_mean:
            ge += 1
    return (1.0 + ge) / (reps + 1.0)


def _mdd(arr: np.ndarray) -> float:
    if len(arr) == 0:
        return 0.0
    eq = np.cumsum(arr)
    peak = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    return float(np.max(peak - eq))


def _sharpe_simple(m: np.ndarray) -> float:
    if len(m) < 3:
        return 0.0
    sd = float(np.std(m, ddof=1))
    return 0.0 if sd <= 1e-12 else float(np.mean(m) / sd * math.sqrt(12.0))


# ==============================================================================
# 7. REAL INTRADAY LUCIDFLEX 50K & 150K MONTE CARLO SIMULATOR
# ==============================================================================
LUCID_PLANS = {
    "50K": dict(objetivo=3000.0, mll=2000.0, dll=1200.0, dia_min=150.0, tope=2000.0, fee_vault=95.20, fee_list=192.0, fee_nodll_extra=7.0),
    "150K": dict(objetivo=9000.0, mll=4500.0, dll=2700.0, dia_min=250.0, tope=3000.0, fee_vault=260.40, fee_list=410.0, fee_nodll_extra=24.5),
}


@njit(cache=False)
def _sim_lucid_intraday(
    pnl_usd: np.ndarray, min_usd: np.ndarray,
    N: int, seed: int, objetivo: float, mll: float, dll: float,
    dia_min: float, tope: float, cons: float, max_dias: int, block_len: int,
):
    """Faithful to prop_trayectoria.py + lucid_guia.py:
    Checks INTRADAY floor breach (bal + min_usd <= piso) BEFORE EOD PnL!
    If dll > 0 and min_usd <= -dll, day cuts at -dll (pause mode; breach if bal - dll <= piso).
    Eval: EOD trailing locks at +$100 once peak >= mll + 100; passes when bal >= objetivo and best_day <= cons * bal.
    Funded: EOD trailing locks at +$100; payout when >=5 days >= dia_min, bal > base, min(tope, 0.5*bal) >= 500 (wait for >= tope policy); 90% split; 5 payouts -> live.
    """
    np.random.seed(seed)
    L = len(pnl_usd)
    pasa = np.zeros(N, np.float64)
    quema_e = np.zeros(N, np.float64)
    de = np.zeros(N, np.float64)
    npg = np.zeros(N, np.float64)
    cob = np.zeros(N, np.float64)
    df = np.zeros(N, np.float64)
    quema_f = np.zeros(N, np.float64)
    t_first_pay = np.full(N, -1.0, np.float64)

    for k in range(N):
        pos = np.random.randint(L)
        paso = 0
        # --- EVAL ---
        bal = 0.0
        piso = -mll
        maxc = 0.0
        mayor = 0.0
        d = 0
        ok = False
        blown = False
        while d < max_dias:
            if paso % block_len == 0:
                pos = np.random.randint(L)
            idx = (pos + paso % block_len) % L
            paso += 1
            p = pnl_usd[idx]
            lo = min_usd[idx]
            d += 1
            # Intraday floor breach check FIRST (exact prop_trayectoria.py primer_limite logic)
            if bal + lo <= piso:
                blown = True
                break
            if dll > 0.0 and lo <= -dll:
                p = -dll
                if bal + p <= piso:
                    blown = True
                    break
            bal += p
            if p > mayor:
                mayor = p
            if bal <= piso:
                blown = True
                break
            if bal > maxc:
                maxc = bal
            npiso = maxc - mll
            if npiso > 100.0:
                npiso = 100.0
            if npiso > piso:
                piso = npiso
            if bal >= objetivo and mayor <= cons * bal:
                ok = True
                break
        de[k] = d
        if blown:
            quema_e[k] = 1.0
        if not ok:
            continue
        pasa[k] = 1.0

        # --- FUNDED ---
        bal = 0.0
        piso = -mll
        maxc = 0.0
        c0 = 0.0
        dok = 0
        f = 0
        n = 0
        tot = 0.0
        while f < max_dias and n < 5:
            if paso % block_len == 0:
                pos = np.random.randint(L)
            idx = (pos + paso % block_len) % L
            paso += 1
            p = pnl_usd[idx]
            lo = min_usd[idx]
            f += 1
            if bal + lo <= piso:
                quema_f[k] = 1.0
                break
            if dll > 0.0 and lo <= -dll:
                p = -dll
                if bal + p <= piso:
                    quema_f[k] = 1.0
                    break
            bal += p
            if p >= dia_min:
                dok += 1
            if bal <= piso:
                quema_f[k] = 1.0
                break
            if bal > maxc:
                maxc = bal
            if piso < 100.0:
                if maxc >= mll + 100.0:
                    piso = 100.0
                elif maxc - mll > piso:
                    piso = maxc - mll
            monto = 0.5 * bal
            if monto > tope:
                monto = tope
            # Policy: request payout once 5 green days + profit > base + >= 500 (or >= tope)
            if dok >= 5 and bal > c0 and monto >= 500.0 and (monto >= tope or bal >= 2.0 * tope):
                tot += 0.9 * monto
                bal -= monto
                if t_first_pay[k] < 0:
                    t_first_pay[k] = d + f
                n += 1
                piso = 100.0
                c0 = bal
                dok = 0
        npg[k] = n
        cob[k] = tot
        df[k] = f
    return pasa, quema_e, de, npg, cob, df, quema_f, t_first_pay


def run_lucid_eval(
    day_R: np.ndarray, day_min_R: np.ndarray, plan_key: str, r_usd: float,
    use_dll: bool, mu_scale: float, N: int = 8000, seed: int = SEED,
) -> dict[str, Any]:
    pl = LUCID_PLANS[plan_key]
    active = (day_R != 0.0) | (day_min_R != 0.0)
    mu_act = float(day_R[active].mean()) if active.any() else 0.0
    shift = (mu_scale - 1.0) * mu_act
    # Shift ONLY active trading days so inactive days stay exact 0.0!
    adj_R = np.where(active, day_R + shift, 0.0)
    adj_min = np.where(active, np.minimum(day_min_R + shift, adj_R), 0.0)
    adj_min = np.minimum(adj_min, 0.0)

    pnl_usd = adj_R * r_usd
    min_usd = adj_min * r_usd
    dll = pl["dll"] if use_dll else 0.0
    fee_v = pl["fee_vault"] + (0.0 if use_dll else pl["fee_nodll_extra"])
    fee_l = pl["fee_list"]

    pasa, quema_e, de, npg, cob, df, quema_f, t1 = _sim_lucid_intraday(
        pnl_usd, min_usd, N, seed, pl["objetivo"], pl["mll"], dll,
        pl["dia_min"], pl["tope"], 0.50, 504, 5,
    )
    p_pass = float(pasa.mean())
    c1 = npg > 0
    return dict(
        plan=plan_key, r_usd=r_usd, dll=use_dll, mu_scale=mu_scale,
        p_pass=round(p_pass, 4),
        p_blow_eval=round(float(quema_e.mean()), 4),
        p_payout=round(float(c1.mean()), 4),
        p_payout_12m=round(float((c1 & (t1 <= 252)).mean()), 4),
        p_payout_given_pass=round(float(c1[pasa > 0].mean()), 4) if p_pass > 0 else 0.0,
        p_blow_funded_given_pass=round(float(quema_f[pasa > 0].mean()), 4) if p_pass > 0 else 0.0,
        p_live=round(float((npg == 5).mean()), 4),
        avg_payout_usd=round(float(cob.mean()), 1),
        ev_vault_usd=round(float(cob.mean() - fee_v), 1),
        ev_list_usd=round(float(cob.mean() - fee_l), 1),
        med_days_pass=round(float(np.median(de[pasa > 0])), 1) if p_pass > 0 else None,
        med_days_1st_pay=round(float(np.median(t1[c1])), 1) if c1.any() else None,
        worst_day_usd=round(float(pnl_usd.min()), 1),
        worst_intraday_usd=round(float(min_usd.min()), 1),
    )


# ==============================================================================
# 8. CAUSAL DAILY SIGNAL BUILDER (STRICTLY D-1 CLOSE -> SESSION D)
# ==============================================================================
def rolling_pct_causal(series: pd.Series, window: int = 252, min_p: int = 126) -> pd.Series:
    """Strictly causal rolling percentile: fraction of prior `window` valid values strictly < current value."""
    arr = series.to_numpy(float)
    out = np.full(len(arr), np.nan, dtype=np.float64)
    v = np.flatnonzero(np.isfinite(arr))
    z = arr[v]
    for i in range(min_p, len(v)):
        lo = max(0, i - window)
        out[v[i]] = (z[lo:i] < z[i]).mean()
    return pd.Series(out, index=series.index)


def align_prev_close(ses: np.ndarray, s: pd.Series, max_days: int = 4) -> np.ndarray:
    """Exact replica of edgelab.sdk.senales._de_la_vispera."""
    s = s.dropna()
    if len(s) == 0:
        return np.full(len(ses), np.nan)
    t = pd.to_datetime(ses.astype(str), format="%Y%m%d").to_numpy()
    idx_np = s.index.to_numpy()
    k = np.searchsorted(idx_np, t, side="left") - 1
    k_clip = np.maximum(k, 0)
    v = np.where(k >= 0, s.to_numpy(float)[k_clip], np.nan)
    d = (t - idx_np[k_clip]) / np.timedelta64(1, "D")
    return np.where(d <= max_days, v, np.nan)


def build_daily_features(daily_df: pd.DataFrame) -> dict[str, pd.Series]:
    cboe = pd.read_parquet(DATA_DIR / "cboe_volatility_daily.parquet")
    cboe.index = pd.to_datetime(cboe.index).tz_localize(None)
    cboe = cboe[cboe.index < pd.Timestamp("2026-10-01")].sort_index()

    df = daily_df.copy()
    df["vxn"] = cboe["vxn_close"].reindex(df.index)
    df["vix_c"] = cboe["vix_close"].reindex(df.index)
    df["vix9d_c"] = cboe["vix9d_close"].reindex(df.index)
    df["vxd_c"] = cboe["vxd_close"].reindex(df.index)
    df["rvx_c"] = cboe["rvx_close"].reindex(df.index)

    # Derived continuous features (strictly D-1)
    df["cboe_skew_x_vix"] = (df["cboe_skew"] - 100.0) * df["cboe_vix"]
    df["cboe_skew_x_vix9d"] = (df["cboe_skew"] - 100.0) * df["cboe_vix9d"]
    df["prima_vxn_pub"] = (df["vxn"] / 100.0) ** 2 - df["rv20_qqq"]
    df["prima_vix_pub"] = (df["cboe_vix"] / 100.0) ** 2 - df["rv20_spy"]
    df["spy_prima_opt"] = df["spy_iv30"] ** 2 - df["rv20_spy"]
    df["vix9d_over_vix"] = df["cboe_vix9d"] / df["cboe_vix"]
    df["vxn_over_vix"] = df["vxn"] / df["cboe_vix"]

    # Causal rolling 252d percentiles on full continuous pre-Oct-2026 series
    feat: dict[str, pd.Series] = {}
    pct_cols = [
        "skew25", "skew25_norm", "pcr_30", "spy_iv_ratio", "spy_prima_opt",
        "qqq_prima", "qqq_skew25", "qqq_asim", "qqq_pend",
        "cboe_skew", "cboe_vvix", "cboe_vix", "vxn",
        "cboe_skew_x_vix", "cboe_skew_x_vix9d",
        "prima_vxn_pub", "prima_vix_pub",
        "vix9d_over_vix", "vxn_over_vix",
    ]
    for col in pct_cols:
        feat[f"p_{col}"] = rolling_pct_causal(df[col], 252, 126)

    # Composites of percentiles
    feat["comp_skew_pcr"] = 0.5 * feat["p_skew25"] + 0.5 * feat["p_pcr_30"]
    feat["comp_cboe_skvix_vvix"] = 0.5 * feat["p_cboe_skew_x_vix"] + 0.5 * feat["p_cboe_vvix"]
    feat["comp_cboe_sk_vix"] = 0.5 * feat["p_cboe_skew"] + 0.5 * feat["p_cboe_vix"]
    feat["comp_pub_vxn_skvix"] = 0.5 * feat["p_prima_vxn_pub"] + 0.5 * feat["p_cboe_skew_x_vix"]
    feat["gex_2_30"] = df["gex_2_30"]
    feat["gex_1_7"] = df["gex_1_7"]
    feat["spy_iv_ratio_raw"] = df["spy_iv_ratio"]

    # C2_VZ per index (z6 average of index IV and VIX9D)
    def _z6(s: pd.Series) -> pd.Series:
        return (s - s.rolling(6).mean()) / s.rolling(6).std()

    for sym, col in (("ES", "vix_c"), ("NQ", "vxn"), ("YM", "vxd_c"), ("RTY", "rvx_c"), ("EMD", "vix_c")):
        a, b = df[col], df["vix9d_c"]
        ok = a.notna() & b.notna()
        feat[f"c2vz_{sym}"] = (0.5 * (_z6(a[ok]) + _z6(b[ok]))).reindex(df.index)
    return feat


def signal_mask_for_market(
    sig_name: str, M: Mercado, feat: dict[str, pd.Series],
    fomc_an: dict[int, int], fomc_min: dict[int, int], fed_test: dict[int, int], fed_jh: dict[int, int],
    m_out: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Returns (active, valid) boolean arrays over M.ses."""
    n = len(M.ses)
    ones = np.ones(n, dtype=np.bool_)

    # --- Baselines ---
    if sig_name == "IBS10":
        v = np.isfinite(M.ibs_prev)
        return (M.ibs_prev < 0.10) & v, v
    if sig_name == "IBS10_GEX_NEG":
        g = align_prev_close(M.ses, feat["gex_2_30"])
        v = np.isfinite(M.ibs_prev) & np.isfinite(g)
        return (M.ibs_prev < 0.10) & (g < 0.0) & v, v
    if sig_name == "C2_VZ":
        x = align_prev_close(M.ses, feat.get(f"c2vz_{M.sym}", feat["c2vz_ES"]))
        v = np.isfinite(x)
        return (x < -1.0) & v, v

    # --- Fed Calendar (K73 exact!) ---
    if sig_name == "PRE_FOMC":
        # K73: only FOMC days where exit minute < announcement minute
        valid_fomc = {f for f, am in fomc_an.items() if m_out < am}
        all_fomc = set(fomc_an.keys())
        act = np.isin(M.ses, list(valid_fomc))
        # Exclude FOMC days where exit >= announcement from valid pool too (same as fichas.py s.hasta)
        bad_fomc = np.isin(M.ses, list(all_fomc - valid_fomc))
        return act, ~bad_fomc
    if sig_name == "FOMC_MIN":
        return np.isin(M.ses, list(fomc_min.keys())), ones
    if sig_name == "FED_TEST":
        return np.isin(M.ses, list(fed_test.keys())), ones
    if sig_name == "FED_NUEVAS":
        u = set(fomc_min.keys()) | set(fed_test.keys())
        return np.isin(M.ses, list(u)), ones
    if sig_name == "FED_UNIFICADA":
        valid_fomc = {f for f, am in fomc_an.items() if m_out < am}
        u = valid_fomc | set(fomc_min.keys()) | set(fed_test.keys())
        return np.isin(M.ses, list(u)), ones
    if sig_name == "FED_UNIFICADA_JH":
        valid_fomc = {f for f, am in fomc_an.items() if m_out < am}
        u = valid_fomc | set(fomc_min.keys()) | set(fed_test.keys()) | set(fed_jh.keys())
        return np.isin(M.ses, list(u)), ones

    # --- Percentile-based continuous signals ---
    # Format: "<KEY>_P<75|80|85>" or special confluences
    for pct_tag, thr in (("_P70", 0.70), ("_P75", 0.75), ("_P80", 0.80), ("_P85", 0.85)):
        if sig_name.endswith(pct_tag):
            base = sig_name[:-len(pct_tag)]
            key_map = {
                "SPY_SKEW25": "p_skew25",
                "SPY_SKEW25_NORM": "p_skew25_norm",
                "SPY_PCR30": "p_pcr_30",
                "SPY_PRIMA": "p_spy_prima_opt",
                "SPY_IV_RATIO": "p_spy_iv_ratio",
                "PRIMA_QQQ": "p_qqq_prima",
                "QQQ_SKEW25": "p_qqq_skew25",
                "QQQ_ASIM": "p_qqq_asim",
                "QQQ_PEND": "p_qqq_pend",
                "CBOE_SKEW": "p_cboe_skew",
                "CBOE_VVIX": "p_cboe_vvix",
                "CBOE_VIX": "p_cboe_vix",
                "CBOE_VXN": "p_vxn",
                "CBOE_SKEW_X_VIX": "p_cboe_skew_x_vix",
                "CBOE_SKEW_X_VIX9D": "p_cboe_skew_x_vix9d",
                "PRIMA_VXN_PUB": "p_prima_vxn_pub",
                "PRIMA_VIX_PUB": "p_prima_vix_pub",
                "CBOE_VIX9D_VIX": "p_vix9d_over_vix",
                "CBOE_VXN_VIX": "p_vxn_over_vix",
                "COMP_SKEW_PCR": "comp_skew_pcr",
                "COMP_CBOE_SKVIX_VVIX": "comp_cboe_skvix_vvix",
                "COMP_CBOE_SK_VIX": "comp_cboe_sk_vix",
                "COMP_PUB_VXN_SKVIX": "comp_pub_vxn_skvix",
            }
            if base in key_map:
                x = align_prev_close(M.ses, feat[key_map[base]])
                v = np.isfinite(x)
                return (x >= thr) & v, v

    # --- Confluences & Unions ---
    if sig_name == "SKEW25_GEX_NEG":
        x = align_prev_close(M.ses, feat["p_skew25"])
        g = align_prev_close(M.ses, feat["gex_2_30"])
        v = np.isfinite(x) & np.isfinite(g)
        return (x >= 0.80) & (g < 0.0) & v, v
    if sig_name == "SKEW25_GEX_POS":
        x = align_prev_close(M.ses, feat["p_skew25"])
        g = align_prev_close(M.ses, feat["gex_2_30"])
        v = np.isfinite(x) & np.isfinite(g)
        return (x >= 0.80) & (g > 0.0) & v, v
    if sig_name == "SKEW25_GEX17_NEG":
        x = align_prev_close(M.ses, feat["p_skew25"])
        g = align_prev_close(M.ses, feat["gex_1_7"])
        v = np.isfinite(x) & np.isfinite(g)
        return (x >= 0.80) & (g < 0.0) & v, v
    if sig_name == "PCR30_GEX_NEG":
        x = align_prev_close(M.ses, feat["p_pcr_30"])
        g = align_prev_close(M.ses, feat["gex_2_30"])
        v = np.isfinite(x) & np.isfinite(g)
        return (x >= 0.80) & (g < 0.0) & v, v
    if sig_name == "PRIMA_QQQ_GEX_NEG":
        x = align_prev_close(M.ses, feat["p_qqq_prima"])
        g = align_prev_close(M.ses, feat["gex_2_30"])
        v = np.isfinite(x) & np.isfinite(g)
        return (x >= 0.80) & (g < 0.0) & v, v
    if sig_name == "SKEW25_IV_INV":
        x = align_prev_close(M.ses, feat["p_skew25"])
        r = align_prev_close(M.ses, feat["spy_iv_ratio_raw"])
        v = np.isfinite(x) & np.isfinite(r)
        return (x >= 0.75) & (r > 1.0) & v, v
    if sig_name == "SKEW25_AND_PCR30_P70":
        x = align_prev_close(M.ses, feat["p_skew25"])
        y = align_prev_close(M.ses, feat["p_pcr_30"])
        v = np.isfinite(x) & np.isfinite(y)
        return (x >= 0.70) & (y >= 0.70) & v, v
    if sig_name == "SKEW25_OR_PCR30_P80":
        x = align_prev_close(M.ses, feat["p_skew25"])
        y = align_prev_close(M.ses, feat["p_pcr_30"])
        v = np.isfinite(x) | np.isfinite(y)
        return ((np.nan_to_num(x, nan=-1.0) >= 0.80) | (np.nan_to_num(y, nan=-1.0) >= 0.80)) & v, v
    if sig_name == "OPT_TRIO_UNION_P80":
        x = align_prev_close(M.ses, feat["p_skew25"])
        y = align_prev_close(M.ses, feat["p_pcr_30"])
        z = align_prev_close(M.ses, feat["p_qqq_prima"])
        v = np.isfinite(x) | np.isfinite(y) | np.isfinite(z)
        act = (np.nan_to_num(x, nan=-1.0) >= 0.80) | (np.nan_to_num(y, nan=-1.0) >= 0.80) | (np.nan_to_num(z, nan=-1.0) >= 0.80)
        return act & v, v
    if sig_name == "PUB_DUO_UNION_P80":
        x = align_prev_close(M.ses, feat["p_prima_vxn_pub"])
        y = align_prev_close(M.ses, feat["p_cboe_skew_x_vix"])
        v = np.isfinite(x) | np.isfinite(y)
        act = (np.nan_to_num(x, nan=-1.0) >= 0.80) | (np.nan_to_num(y, nan=-1.0) >= 0.80)
        return act & v, v

    raise ValueError(f"Unknown signal: {sig_name}")


# ==============================================================================
# 9. TRIAL EVALUATOR (SUPPORTS DIRECT, SPLIT-EXEC, REENT & DISPARADORES)
# ==============================================================================
def eval_trial(
    tid: str, block: str, sig: str, markets: list[str],
    win_map: dict[str, tuple[str, str]],  # sym -> (hhmm_in, hhmm_out)
    weights: dict[str, float],
    stop_atr: float, trigger_cfg: dict[str, Any] | None,
    mercados: dict[str, Mercado], feat: dict[str, pd.Series],
    fomc_an, fomc_min, fed_test, fed_jh,
    ibs_days_set: set[int],
    trigger_cache: dict[tuple, tuple[np.ndarray, np.ndarray]],
) -> tuple[dict[str, Any], pd.DataFrame]:
    """Evaluates one trial across `markets`, computing EVERY Phase-3 statistical & prop metric."""
    rows = []
    for sym in markets:
        M = mercados[sym]
        h_in, h_out = win_map[sym]
        m_in, m_out = minuto(h_in), minuto(h_out)
        i0, i1 = M.col(m_in), M.col(m_out)
        act, val_sig = signal_mask_for_market(sig, M, feat, fomc_an, fomc_min, fed_test, fed_jh, m_out)
        val_all = val_sig & M.limpia

        fb = FRIC_BASE_PTS[sym]
        fr = fric_real_pts(sym, m_in, m_out)
        fa = FRIC_ADV_PTS[sym]

        if trigger_cfg is None:
            ok, br, cb, cr, ca, mae, hit = sim_direct_numba(
                M.O, M.L, M.atr20, i0, i1, 15, float(stop_atr), fb, fr, fa, val_all,
            )
            shots = np.where(ok, 1, 0)
        else:
            tname = trigger_cfg["name"]
            tpar = trigger_cfg.get("params", {})
            est = bool(trigger_cfg.get("estructural", False))
            tope = int(trigger_cfg.get("tope", 1))
            enf = int(trigger_cfg.get("enfriamiento", 0))
            w_end = min(i1 + 16, COLUMNAS_MIN)
            ckey = (sym, tname, i0, w_end, tuple(sorted(tpar.items())))
            if ckey not in trigger_cache:
                trigger_cache[ckey] = compute_trigger(tname, M, i0, w_end, tpar)
            D_arr, S_arr = trigger_cache[ckey]
            ok, br, cb, cr, ca, mae, hit, shots = sim_trigger_numba(
                np.ascontiguousarray(D_arr), np.ascontiguousarray(S_arr),
                M.O, M.L, M.atr20, i0, i1, 15, 0.0 if est else float(stop_atr),
                est, tope, enf, fb, fr, fa, val_all,
            )

        idx_ok = np.flatnonzero(ok)
        if len(idx_ok) == 0:
            continue
        w_sym = float(weights[sym])
        rows.append(pd.DataFrame({
            "fecha": M.ses[idx_ok],
            "mercado": sym,
            "w": w_sym,
            "evento": act[idx_ok],
            "bruto": br[idx_ok],
            "cb": cb[idx_ok],
            "cr": cr[idx_ok],
            "R_base": br[idx_ok] - cb[idx_ok],
            "R_real": br[idx_ok] - cr[idx_ok],
            "R_adv": br[idx_ok] - ca[idx_ok],
            "mae": mae[idx_ok],
            "stop": hit[idx_ok],
            "shots": shots[idx_ok],
        }))

    if not rows:
        return dict(id=tid, block=block, sig=sig, ops=0, status="EMPTY"), pd.DataFrame()
    O = pd.concat(rows, ignore_index=True)
    E = O[O["evento"]].copy()
    if len(E) < 20:
        return dict(id=tid, block=block, sig=sig, ops=int(len(E)), dias=int(E["fecha"].nunique()), status="FEW_OPS"), E

    # Calendar of all valid months across the tested universe
    m_all = np.unique(O["fecha"].to_numpy(np.int64) // 100)
    n_months = len(m_all)

    # Weighted daily PnL (sum_m w_m * R_m, where sum_m w_m = 1.0 -> strict 1 R/day portfolio budget)
    E["wRb"] = E["w"] * E["R_base"]
    E["wRr"] = E["w"] * E["R_real"]
    E["wMae"] = E["w"] * E["mae"]

    day_b = E.groupby("fecha")["wRb"].sum()
    day_r = E.groupby("fecha")["wRr"].sum()
    day_mae = E.groupby("fecha")["wMae"].sum()  # conservative upper bound of simultaneous MAE

    mb = day_b.groupby(day_b.index // 100).sum().reindex(m_all, fill_value=0.0).to_numpy(float)
    mr = day_r.groupby(day_r.index // 100).sum().reindex(m_all, fill_value=0.0).to_numpy(float)

    p_base, sh_base, ic_lo_b, ic_hi_b = _boot_p_and_sh(mb, 3000, 1000, 3, SEED)
    p_real, sh_real, ic_lo_r, ic_hi_r = _boot_p_and_sh(mr, 3000, 1000, 3, SEED + 1)

    # no3: Sharpe dropping 3 best months
    if len(mr) > 6:
        top3 = np.argsort(mr)[-3:]
        mask_no3 = np.ones(len(mr), dtype=bool)
        mask_no3[top3] = False
        sh_no3 = _sharpe_simple(mr[mask_no3])
        r_mes_no3 = float(mr[mask_no3].mean())
    else:
        sh_no3, r_mes_no3 = 0.0, 0.0

    # Eras (neto_real & 2022-2026 monthly Sharpe)
    eras = {}
    for nm, a, b in (("2008_13", 20080101, 20131231), ("2014_17", 20140101, 20171231),
                     ("2018_21", 20180101, 20211231), ("2022_26", 20220101, 20261231)):
        sub = E[(E["fecha"] >= a) & (E["fecha"] <= b)]
        eras[nm] = round(float(sub["R_real"].mean()), 4) if len(sub) >= 5 else None
    m22_mask = m_all >= 202201
    sh_22 = _sharpe_simple(mr[m22_mask]) if m22_mask.sum() >= 6 else None
    r_mes_22 = float(mr[m22_mask].mean()) if m22_mask.sum() >= 6 else None

    # Incremental value excluding IBS10 days
    es_ibs = E["fecha"].isin(ibs_days_set)
    n_days_sig = int(E["fecha"].nunique())
    n_days_ov = int(E.loc[es_ibs, "fecha"].nunique())
    ov_ibs = n_days_ov / max(n_days_sig, 1)
    E_noibs = E[~es_ibs]
    if len(E_noibs) >= 15:
        d_noibs = E_noibs.groupby("fecha")["wRr"].sum()
        m_noibs = d_noibs.groupby(d_noibs.index // 100).sum().reindex(m_all, fill_value=0.0).to_numpy(float)
        neto_sin_ibs = round(float(E_noibs["R_real"].mean()), 4)
        sh_sin_ibs = round(_sharpe_simple(m_noibs), 2)
    else:
        neto_sin_ibs, sh_sin_ibs = None, None

    # Calendar circular-shift placebo (500 reps on R_real)
    R_piv = O.pivot(index="fecha", columns="mercado", values="R_real")
    E_piv = O.pivot(index="fecha", columns="mercado", values="evento")
    R_mat = np.ascontiguousarray(R_piv.fillna(0.0).to_numpy(np.float64))
    hay_mat = np.ascontiguousarray(R_piv.notna().to_numpy(np.bool_))
    E_mat = np.ascontiguousarray((E_piv == True).to_numpy(np.bool_))  # noqa: E712
    obs_real = float(E["R_real"].mean())
    p_placebo = _placebo_circular(R_mat, hay_mat, E_mat, obs_real, 500, SEED + 2)

    # Non-signal days control
    N_df = O[~O["evento"]]
    sin_senal = round(float(N_df["R_real"].mean()), 4) if len(N_df) >= 20 else None

    # Per-market breakdown
    por_m = {k: round(float(g["R_real"].mean()), 4) for k, g in E.groupby("mercado")}
    mkts_pos = f"{sum(v > 0 for v in por_m.values())}/{len(markets)}"

    # Prop survival tail metrics
    worst_mae_R = float(day_mae.max())
    p99_mae_R = float(np.quantile(day_mae.to_numpy(float), 0.99))
    worst_day_R = float(day_r.min())
    worst_month_R = float(mr.min())
    mdd_R = _mdd(day_r.to_numpy(float))

    summary = dict(
        id=tid, block=block, sig=sig, markets=markets,
        win=win_map[markets[0]] if len(set(win_map.values())) == 1 else "SPLIT",
        stop_atr=stop_atr,
        trigger=trigger_cfg["name"] if trigger_cfg else "direct",
        ops=int(len(E)),
        dias=n_days_sig,
        dias_mes=round(n_days_sig / max(n_months, 1), 2),
        bruto=round(float(E["bruto"].mean()), 4),
        costo_base=round(float(E["cb"].mean()), 4),
        costo_real=round(float(E["cr"].mean()), 4),
        neto_base=round(float(E["R_base"].mean()), 4),
        neto_real=round(obs_real, 4),
        neto_adv=round(float(E["R_adv"].mean()), 4),
        sin_senal=sin_senal,
        R_mes_base=round(float(mb.mean()), 4),
        R_mes_real=round(float(mr.mean()), 4),
        sharpe_base=round(float(sh_base), 2),
        sharpe_real=round(float(sh_real), 2),
        ic90_real=[round(float(ic_lo_r), 2), round(float(ic_hi_r), 2)],
        no3_sharpe=round(float(sh_no3), 2),
        no3_R_mes=round(float(r_mes_no3), 4),
        p_boot_base=round(float(p_base), 4),
        p_boot_real=round(float(p_real), 4),
        p_placebo=round(float(p_placebo), 4),
        eras=eras,
        sharpe_2022=round(float(sh_22), 2) if sh_22 is not None else None,
        R_mes_2022=round(float(r_mes_22), 4) if r_mes_22 is not None else None,
        ov_ibs=round(float(ov_ibs), 3),
        neto_sin_ibs=neto_sin_ibs,
        sh_sin_ibs=sh_sin_ibs,
        stops_pct=round(float(E["stop"].mean()), 3),
        avg_shots=round(float(E["shots"].mean()), 2),
        worst_mae_R=round(worst_mae_R, 3),
        p99_mae_R=round(p99_mae_R, 3),
        worst_day_R=round(worst_day_R, 3),
        worst_month_R=round(worst_month_R, 3),
        mdd_R=round(mdd_R, 3),
        mercados_pos=mkts_pos,
        por_mercado=por_m,
    )
    return summary, E


# ==============================================================================
# 10. MAIN MASSIVE STRUCTURED SWEEP (~380-450 TRIALS) + BASKETS + LUCIDFLEX MC
# ==============================================================================
def main():
    global DATA_DIR
    t0 = time.time()
    DATA_DIR = _find_data_dir()
    print(f"[{FAMILIA}] Loading daily payload & M1 futures from {DATA_DIR} (STRICTLY A5 DESC ONLY)...", flush=True)
    daily_df, fomc_an, fomc_min, fed_test, fed_jh = load_payload()
    feat = build_daily_features(daily_df)

    syms = ["ES", "NQ", "YM", "RTY", "EMD", "ZN", "ZB", "GC"]
    mercados: dict[str, Mercado] = {}
    for sym in syms:
        mercados[sym] = load_mercado_desc(sym)
        print(f"  Loaded {sym}: {len(mercados[sym].ses)} DESC sessions ({mercados[sym].ses[0]}..{mercados[sym].ses[-1]})", flush=True)
    print(f"Data loaded in {time.time() - t0:.1f}s", flush=True)

    # Identify IBS10 days across 4 main indices for incremental value control
    ibs_days: set[int] = set()
    for sym in ("ES", "NQ", "YM", "RTY"):
        M = mercados[sym]
        act = np.isfinite(M.ibs_prev) & (M.ibs_prev < 0.10) & M.limpia
        ibs_days.update(int(x) for x in M.ses[act])

    # Helper to construct trial specs
    U4 = ["ES", "NQ", "YM", "RTY"]
    U3 = ["ES", "NQ", "YM"]
    U2 = ["ES", "NQ"]
    U2Y = ["ES", "YM"]
    U1 = ["ES"]
    U5 = ["ES", "NQ", "YM", "RTY", "EMD"]
    URATES = ["ZN", "ZB"]
    UGC = ["GC"]

    def eq_w(mkts):
        return {m: 1.0 / len(mkts) for m in mkts}

    def same_win(mkts, a, b):
        return {m: (a, b) for m in mkts}

    specs: list[tuple] = []

    def add(tid, blk, sig, mkts, wmap, wts, stop, trig=None):
        specs.append((tid, blk, sig, mkts, wmap, wts, stop, trig))

    # --- BLOCK 1: Exact Baselines & Replication Check (12 trials) ---
    add("B1_IBS10_4I_1830_1635_S15", "B1_BASE", "IBS10", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)
    add("B1_IBS10_4I_1830_1635_SIN", "B1_BASE", "IBS10", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 0.0)
    add("B1_IBS10_3I_1830_1555_S15", "B1_BASE", "IBS10", U3, same_win(U3, "18:30", "15:55"), eq_w(U3), 1.5)
    add("B1_IBS10_4I_0930_1555_SIN", "B1_BASE", "IBS10", U4, same_win(U4, "09:30", "15:55"), eq_w(U4), 0.0)
    add("B1_IBS10_GEXNEG_4I_1830_1635_S15", "B1_BASE", "IBS10_GEX_NEG", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)
    add("B1_IBS10_GEXNEG_4I_1830_1635_SIN", "B1_BASE", "IBS10_GEX_NEG", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 0.0)
    add("B1_IBS10_GEXNEG_4I_0930_1555_SIN", "B1_BASE", "IBS10_GEX_NEG", U4, same_win(U4, "09:30", "15:55"), eq_w(U4), 0.0)
    add("B1_C2VZ_4I_1830_1635_S10", "B1_BASE", "C2_VZ", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.0)
    add("B1_PREFOMC_4I_1830_1355_S15", "B1_BASE", "PRE_FOMC", U4, same_win(U4, "18:30", "13:55"), eq_w(U4), 1.5)
    add("B1_SKEW25_4I_1830_1635_S15", "B1_BASE", "SPY_SKEW25_P80", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)
    add("B1_PCR30_4I_1830_1635_S15", "B1_BASE", "SPY_PCR30_P80", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)
    add("B1_PRIMAQQQ_4I_1830_1635_S15", "B1_BASE", "PRIMA_QQQ_P80", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)

    # --- BLOCK 2: Fed Calendar Deep Timing, Stop, Universe & Cross-Asset (~84 trials) ---
    for sig in ("PRE_FOMC", "FOMC_MIN"):
        for w_in in ("18:30", "20:00", "03:00", "08:30", "09:30"):
            for st in (0.0, 1.5, 1.0):
                st_lbl = "SIN" if st == 0 else f"S{int(st*10)}"
                add(f"B2_{sig}_4I_{w_in.replace(':','')}_1355_{st_lbl}", "B2_FED", sig, U4, same_win(U4, w_in, "13:55"), eq_w(U4), st)
        # Universe checks at best expected windows
        w_best = "18:30" if sig == "PRE_FOMC" else "09:30"
        for unm, um in (("3I", U3), ("ESNQ", U2), ("ES", U1), ("5I", U5), ("RATES", URATES), ("GC", UGC)):
            add(f"B2_{sig}_{unm}_{w_best.replace(':','')}_1355_S15", "B2_FED", sig, um, same_win(um, w_best, "13:55"), eq_w(um), 1.5)
    # Extra FOMC_MINUTES full-day windows (does it keep drifting after 14:00?)
    for w_in, w_out in (("18:30", "16:35"), ("09:30", "15:55"), ("09:30", "16:35"), ("18:30", "15:55")):
        add(f"B2_FOMC_MIN_4I_{w_in.replace(':','')}_{w_out.replace(':','')}_S15", "B2_FED", "FOMC_MIN", U4, same_win(U4, w_in, w_out), eq_w(U4), 1.5)
    # FED_CHAIR_TESTIMONY timing & stops
    for w_in, w_out in (("18:30", "09:55"), ("18:30", "15:55"), ("18:30", "16:35"), ("20:00", "16:35"),
                        ("03:00", "15:55"), ("03:00", "16:35"), ("08:30", "15:55"), ("09:30", "15:55"), ("10:05", "15:55")):
        for st in (1.5, 1.0):
            add(f"B2_FED_TEST_4I_{w_in.replace(':','')}_{w_out.replace(':','')}_S{int(st*10)}", "B2_FED", "FED_TEST", U4, same_win(U4, w_in, w_out), eq_w(U4), st)
    add("B2_FED_TEST_4I_1830_1635_SIN", "B2_FED", "FED_TEST", U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 0.0)
    for unm, um in (("3I", U3), ("ESNQ", U2), ("ES", U1), ("5I", U5), ("RATES", URATES), ("GC", UGC)):
        add(f"B2_FED_TEST_{unm}_1830_1555_S15", "B2_FED", "FED_TEST", um, same_win(um, "18:30", "15:55"), eq_w(um), 1.5)
    # Unified Fed combos (virgin & full)
    for sig in ("FED_NUEVAS", "FED_UNIFICADA", "FED_UNIFICADA_JH"):
        for w_in, w_out in (("18:30", "13:55"), ("03:00", "13:55"), ("09:30", "13:55")):
            for unm, um in (("4I", U4), ("3I", U3)):
                add(f"B2_{sig}_{unm}_{w_in.replace(':','')}_{w_out.replace(':','')}_S15", "B2_FED", sig, um, same_win(um, w_in, w_out), eq_w(um), 1.5)

    # --- BLOCK 3: SPY & QQQ Options Decomposition, Plateaus & Untapped Features (~88 trials) ---
    opt_sigs = [
        "SPY_SKEW25", "SPY_SKEW25_NORM", "SPY_PCR30", "PRIMA_QQQ",
        "QQQ_SKEW25", "QQQ_ASIM", "SPY_PRIMA", "SPY_IV_RATIO", "COMP_SKEW_PCR",
    ]
    for base in opt_sigs:
        for pct in ("P75", "P80", "P85"):
            sig = f"{base}_{pct}"
            add(f"B3_{sig}_4I_1830_1635_S15", "B3_OPT", sig, U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)
            add(f"B3_{sig}_3I_1830_1555_S15", "B3_OPT", sig, U3, same_win(U3, "18:30", "15:55"), eq_w(U3), 1.5)
            if pct == "P80":
                add(f"B3_{sig}_4I_1830_1635_SIN", "B3_OPT", sig, U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 0.0)
                add(f"B3_{sig}_3I_1830_1555_S10", "B3_OPT", sig, U3, same_win(U3, "18:30", "15:55"), eq_w(U3), 1.0)
    # Confluences & Unions (GEX local, IV inversion, Skew+PCR)
    for sig in ("SKEW25_GEX_NEG", "SKEW25_GEX_POS", "SKEW25_GEX17_NEG", "PCR30_GEX_NEG",
                "PRIMA_QQQ_GEX_NEG", "SKEW25_IV_INV", "SKEW25_AND_PCR30_P70",
                "SKEW25_OR_PCR30_P80", "OPT_TRIO_UNION_P80"):
        add(f"B3_{sig}_4I_1830_1635_S15", "B3_OPT", sig, U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)
        add(f"B3_{sig}_3I_1830_1555_S15", "B3_OPT", sig, U3, same_win(U3, "18:30", "15:55"), eq_w(U3), 1.5)
    # Cross-asset check on Rates & Gold for SPY_SKEW25 & SPY_PCR30
    for sig in ("SPY_SKEW25_P80", "SPY_PCR30_P80"):
        for unm, um in (("RATES", URATES), ("GC", UGC)):
            add(f"B3_{sig}_{unm}_1830_1555_S15", "B3_OPT", sig, um, same_win(um, "18:30", "15:55"), eq_w(um), 1.5)

    # --- BLOCK 4: CRITICAL LIVE-FEED SOLVER — Free Public CBOE Daily Proxies (~76 trials) ---
    pub_sigs = [
        "CBOE_SKEW", "CBOE_SKEW_X_VIX", "CBOE_SKEW_X_VIX9D",
        "CBOE_VVIX", "CBOE_VIX", "CBOE_VXN",
        "PRIMA_VXN_PUB", "PRIMA_VIX_PUB",
        "COMP_CBOE_SKVIX_VVIX", "COMP_CBOE_SK_VIX", "COMP_PUB_VXN_SKVIX",
    ]
    for base in pub_sigs:
        for pct in ("P75", "P80", "P85"):
            sig = f"{base}_{pct}"
            add(f"B4_{sig}_4I_1830_1635_S15", "B4_PUBLIC", sig, U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)
            add(f"B4_{sig}_3I_1830_1555_S15", "B4_PUBLIC", sig, U3, same_win(U3, "18:30", "15:55"), eq_w(U3), 1.5)
        # Also test S1.0 and RTH 09:30->15:55 at P80
        sig80 = f"{base}_P80"
        add(f"B4_{sig80}_3I_1830_1555_S10", "B4_PUBLIC", sig80, U3, same_win(U3, "18:30", "15:55"), eq_w(U3), 1.0)
        add(f"B4_{sig80}_3I_0930_1555_S10", "B4_PUBLIC", sig80, U3, same_win(U3, "09:30", "15:55"), eq_w(U3), 1.0)
    for sig in ("CBOE_VIX9D_VIX_P80", "CBOE_VXN_VIX_P80", "PUB_DUO_UNION_P80"):
        add(f"B4_{sig}_4I_1830_1635_S15", "B4_PUBLIC", sig, U4, same_win(U4, "18:30", "16:35"), eq_w(U4), 1.5)
        add(f"B4_{sig}_3I_1830_1555_S15", "B4_PUBLIC", sig, U3, same_win(U3, "18:30", "15:55"), eq_w(U3), 1.5)

    # --- BLOCK 5: Entry/Exit Timing & Spread-Aware Staggered Execution (~84 trials) ---
    timing_sigs = ["SPY_SKEW25_P80", "SPY_PCR30_P80", "PRIMA_QQQ_P80", "PRIMA_VXN_PUB_P80", "CBOE_SKEW_X_VIX_P80", "CBOE_VVIX_P80"]
    for sig in timing_sigs:
        for w_in, w_out in (("18:30", "15:55"), ("20:00", "15:55"), ("20:00", "16:35"),
                            ("03:00", "15:55"), ("03:00", "16:35"), ("08:30", "15:55"),
                            ("09:30", "15:55"), ("09:30", "16:35")):
            add(f"B5_{sig}_3I_{w_in.replace(':','')}_{w_out.replace(':','')}_S15", "B5_TIMING", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.5)
        # Universe & Spread-Aware Split-Entry Executions!
        add(f"B5_{sig}_ES_1830_1555_S15", "B5_TIMING", sig, U1, same_win(U1, "18:30", "15:55"), eq_w(U1), 1.5)
        add(f"B5_{sig}_ESYM_1830_1555_S15", "B5_TIMING", sig, U2Y, same_win(U2Y, "18:30", "15:55"), eq_w(U2Y), 1.5)
        add(f"B5_{sig}_ESNQ_1830_1555_S15", "B5_TIMING", sig, U2, same_win(U2, "18:30", "15:55"), eq_w(U2), 1.5)
        add(f"B5_{sig}_5I_1830_1555_S15", "B5_TIMING", sig, U5, same_win(U5, "18:30", "15:55"), eq_w(U5), 1.5)
        # Split 1: ES enters 18:30, NQ enters 09:30 (avoiding 6.70t overnight NQ spread!)
        add(f"B5_{sig}_SPLIT_ES1830_NQ0930_S15", "B5_TIMING", sig, U2,
            {"ES": ("18:30", "15:55"), "NQ": ("09:30", "15:55")}, {"ES": 0.5, "NQ": 0.5}, 1.5)
        # Split 2: ES+YM enter 18:30, NQ enters 09:30
        add(f"B5_{sig}_SPLIT_ESYM1830_NQ0930_S15", "B5_TIMING", sig, U3,
            {"ES": ("18:30", "15:55"), "YM": ("18:30", "15:55"), "NQ": ("09:30", "15:55")},
            {"ES": 0.4, "YM": 0.3, "NQ": 0.3}, 1.5)
        # Split 3: ES enters 18:30, NQ+YM enter 03:00 (London)
        add(f"B5_{sig}_SPLIT_ES1830_NQYM0300_S15", "B5_TIMING", sig, U3,
            {"ES": ("18:30", "15:55"), "YM": ("03:00", "15:55"), "NQ": ("03:00", "15:55")},
            {"ES": 0.5, "YM": 0.25, "NQ": 0.25}, 1.5)
        # Weighted ES-heavy 18:30
        add(f"B5_{sig}_WGT_ES50_YM25_NQ25_1830_1555_S15", "B5_TIMING", sig, U3,
            same_win(U3, "18:30", "15:55"), {"ES": 0.5, "YM": 0.25, "NQ": 0.25}, 1.5)

    # --- BLOCK 6: Stops, Blind Re-Entry (REENT) & Causal disparadores.py (~90 trials) ---
    exec_sigs = [
        ("SPY_SKEW25_P80", "18:30", "15:55"),
        ("SPY_PCR30_P80", "18:30", "15:55"),
        ("PRIMA_QQQ_P80", "18:30", "15:55"),
        ("PRIMA_VXN_PUB_P80", "18:30", "15:55"),
        ("CBOE_SKEW_X_VIX_P80", "18:30", "15:55"),
        ("PRE_FOMC", "18:30", "13:55"),
        ("FOMC_MIN", "09:30", "13:55"),
        ("FED_TEST", "18:30", "15:55"),
    ]
    for sig, w_in, w_out in exec_sigs:
        # Stop sweep: S0.75, S1.0, S2.0, SIN
        for st in (0.75, 1.0, 2.0, 0.0):
            lbl = "SIN" if st == 0 else f"S{int(round(st*100))}"
            add(f"B6_{sig}_3I_{lbl}", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), st)
        # Blind re-entry (inmediata)
        add(f"B6_{sig}_3I_REENT_S10_0m_K2", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="inmediata", tope=2, enfriamiento=0))
        add(f"B6_{sig}_3I_REENT_S10_0m_K3", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="inmediata", tope=3, enfriamiento=0))
        add(f"B6_{sig}_3I_REENT_S10_15m_K3", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="inmediata", tope=3, enfriamiento=15))
        add(f"B6_{sig}_3I_REENT_S10_30m_K3", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="inmediata", tope=3, enfriamiento=30))
        add(f"B6_{sig}_3I_REENT_S075_15m_K3", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 0.75,
            dict(name="inmediata", tope=3, enfriamiento=15))
        # Causal disparadores.py
        add(f"B6_{sig}_3I_DISP_BARRIDA_S10", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="barrida", params={"memoria": 120, "espera": 15}, tope=2, enfriamiento=15))
        add(f"B6_{sig}_3I_DISP_FALLARANGO_S10", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="falla_de_rango", params={"rango": 30, "espera": 60}, tope=2, enfriamiento=15))
        add(f"B6_{sig}_3I_DISP_VWAPREC_S10", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="vwap_reclamo", params={"minutos_abajo": 30, "atr": 0.0}, tope=2, enfriamiento=15))
        add(f"B6_{sig}_3I_DISP_VWAPTOQ_S10", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="vwap_toque", params={"atr": 0.25}, tope=2, enfriamiento=15))
        add(f"B6_{sig}_3I_DISP_RETROC_S10", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="retroceso", params={"atr": 0.25}, tope=2, enfriamiento=15))
        add(f"B6_{sig}_3I_DISP_GIRO_S10", "B6_EXEC", sig, U3, same_win(U3, w_in, w_out), eq_w(U3), 1.0,
            dict(name="giro", params={"atr": 0.25, "velas": 5, "memoria": 60}, tope=2, enfriamiento=15))

    print(f"Total structured trials to run: {len(specs)}", flush=True)
    trigger_cache: dict[tuple, tuple[np.ndarray, np.ndarray]] = {}
    results: list[dict[str, Any]] = []
    saved_ops: dict[str, pd.DataFrame] = {}

    t_sweep = time.time()
    for idx_s, (tid, blk, sig, mkts, wmap, wts, stop, trig) in enumerate(specs, 1):
        res, E_df = eval_trial(
            tid, blk, sig, mkts, wmap, wts, stop, trig,
            mercados, feat, fomc_an, fomc_min, fed_test, fed_jh, ibs_days, trigger_cache,
        )
        results.append(res)
        # Save key legs for basket assembly & correlation matrix
        if tid in (
            "B1_IBS10_4I_1830_1635_S15", "B1_IBS10_3I_1830_1555_S15", "B1_IBS10_4I_1830_1635_SIN",
            "B1_C2VZ_4I_1830_1635_S10", "B1_PREFOMC_4I_1830_1355_S15",
            "B2_PRE_FOMC_3I_1830_1355_S15", "B2_FOMC_MIN_4I_0930_1355_S15", "B2_FOMC_MIN_3I_0930_1355_S15",
            "B2_FOMC_MIN_4I_0930_1355_S10", "B2_FED_TEST_4I_1830_1635_S15", "B2_FED_TEST_3I_1830_1555_S15",
            "B1_SKEW25_4I_1830_1635_S15", "B3_SPY_SKEW25_P80_3I_1830_1555_S15",
            "B1_PCR30_4I_1830_1635_S15", "B3_SPY_PCR30_P80_3I_1830_1555_S15",
            "B1_PRIMAQQQ_4I_1830_1635_S15", "B3_PRIMA_QQQ_P80_3I_1830_1555_S15",
            "B4_PRIMA_VXN_PUB_P80_3I_1830_1555_S15", "B4_CBOE_SKEW_X_VIX_P80_3I_1830_1555_S15",
            "B4_CBOE_VVIX_P80_3I_1830_1555_S15", "B4_CBOE_SKEW_P80_3I_1830_1555_S15",
            "B4_COMP_CBOE_SKVIX_VVIX_P80_3I_1830_1555_S15", "B4_COMP_PUB_VXN_SKVIX_P80_3I_1830_1555_S15",
            "B3_COMP_SKEW_PCR_P80_3I_1830_1555_S15",
            "B5_SPY_SKEW25_P80_SPLIT_ESYM1830_NQ0930_S15", "B5_SPY_PCR30_P80_SPLIT_ESYM1830_NQ0930_S15",
            "B5_PRIMA_QQQ_P80_SPLIT_ESYM1830_NQ0930_S15", "B5_PRIMA_VXN_PUB_P80_SPLIT_ESYM1830_NQ0930_S15",
            "B6_SPY_SKEW25_P80_3I_REENT_S10_0m_K3", "B6_SPY_SKEW25_P80_3I_SIN",
        ):
            saved_ops[tid] = E_df
        if idx_s % 50 == 0 or idx_s == len(specs):
            print(f"  Completed {idx_s}/{len(specs)} trials in {time.time() - t_sweep:.1f}s", flush=True)

    # Apply Benjamini-Hochberg FDR across ALL valid trials (strict N_trials control!)
    valid_idx = [i for i, r in enumerate(results) if "p_boot_real" in r]
    p_real_all = [results[i]["p_boot_real"] for i in valid_idx]
    p_base_all = [results[i]["p_boot_base"] for i in valid_idx]
    p_plac_all = [results[i]["p_placebo"] for i in valid_idx]
    _, q_real = bh_fdr(p_real_all, 0.10)
    _, q_base = bh_fdr(p_base_all, 0.10)
    _, q_plac = bh_fdr(p_plac_all, 0.10)
    for idx_r, qr, qb, qp in zip(valid_idx, q_real, q_base, q_plac):
        results[idx_r]["q_fdr_real"] = round(float(qr), 4)
        results[idx_r]["q_fdr_base"] = round(float(qb), 4)
        results[idx_r]["q_fdr_placebo"] = round(float(qp), 4)

    # ==========================================================================
    # BLOCK 7: CONSOLIDATED PROP-READY BASKETS (STRICT 1 R/DAY CAP, FLAT <16:40)
    # + SYNCHRONIZED M1 INTRADAY MAE CURVES + LUCIDFLEX 50K & 150K MONTE CARLO
    # ==========================================================================
    print("\nBuilding consolidated prop baskets & exact synchronized M1 intraday MAE...", flush=True)
    all_desc_dates = np.array(sorted(set(mercados["ES"].ses.tolist())), dtype=np.int64)
    all_months = np.unique(all_desc_dates // 100)

    def build_basket_exact_m1(name: str, leg_specs: list[dict[str, Any]], virgin_rep: bool, public_feed: bool):
        """Each leg = {sig, markets, win_map, stop_atr}.
        Strict 1 R/day cap: on any day where K legs fire on a given market (or multiple markets),
        total daily risk budget across ALL active (leg, market) positions is normalized to exactly 1.0 R!
        Computes exact synchronized minute-by-minute intraday equity curve to capture simultaneous MAE!
        """
        # Map date -> list of (end_R, low_curve_1380) across active (leg, market) pairs
        date_to_pos: dict[int, int] = {int(d): i for i, d in enumerate(all_desc_dates)}
        n_d = len(all_desc_dates)
        # Accumulate active legs per day
        day_sum_end = np.zeros(n_d, dtype=np.float64)
        day_sum_curve = np.zeros((n_d, COLUMNAS_MIN), dtype=np.float64)
        day_count = np.zeros(n_d, dtype=np.float64)

        for leg in leg_specs:
            sig = leg["sig"]
            mkts = leg["markets"]
            wmap = leg["win_map"]
            st = float(leg["stop_atr"])
            for sym in mkts:
                M = mercados[sym]
                h_in, h_out = wmap[sym]
                m_in, m_out = minuto(h_in), minuto(h_out)
                i0, i1 = M.col(m_in), M.col(m_out)
                act, val_sig = signal_mask_for_market(sig, M, feat, fomc_an, fomc_min, fed_test, fed_jh, m_out)
                mask = act & val_sig & M.limpia
                if not mask.any():
                    continue
                fr = fric_real_pts(sym, m_in, m_out)
                end_r, low_c, exec_m = sim_m1_equity_curve_numba(M.O, M.L, M.C, M.atr20, i0, i1, 15, st, fr, mask)
                # Map into common date grid (only genuinely executed trades!)
                for k_i in np.flatnonzero(exec_m):
                    d_int = int(M.ses[k_i])
                    if d_int not in date_to_pos:
                        continue
                    p_idx = date_to_pos[d_int]
                    day_sum_end[p_idx] += end_r[k_i]
                    day_sum_curve[p_idx] += low_c[k_i]
                    day_count[p_idx] += 1.0

        active_days = day_count > 0
        # Normalize each active day to strict 1.0 R/day total risk!
        # Wait: if only 1 of 3 markets traded on a day, dividing by day_count gives full 1.0 R on active positions;
        # matching EdgeLab's "1 R/day split across active legs/markets"
        day_net = np.where(active_days, day_sum_end / np.where(active_days, day_count, 1.0), 0.0)
        day_min_curve = np.zeros(n_d, dtype=np.float64)
        for p_idx in np.flatnonzero(active_days):
            c_norm = day_sum_curve[p_idx] / day_count[p_idx]
            day_min_curve[p_idx] = min(0.0, float(c_norm.min()), float(day_net[p_idx]))

        # Monthly aggregation
        mm = pd.Series(day_net, index=all_desc_dates).groupby(all_desc_dates // 100).sum().reindex(all_months, fill_value=0.0).to_numpy(float)
        p_b, sh_b, ic_lo, ic_hi = _boot_p_and_sh(mm, 4000, 1500, 3, SEED + 10)
        top3 = np.argsort(mm)[-3:]
        mask_no3 = np.ones(len(mm), dtype=bool)
        mask_no3[top3] = False
        sh_no3 = _sharpe_simple(mm[mask_no3])
        m22 = mm[all_months >= 202201]
        sh_22 = _sharpe_simple(m22) if len(m22) >= 6 else None
        r22 = float(m22.mean()) if len(m22) >= 6 else None

        # Era breakdown
        eras_b = {}
        for nm, a, b in (("2008_13", 20080101, 20131231), ("2014_17", 20140101, 20171231),
                         ("2018_21", 20180101, 20211231), ("2022_26", 20220101, 20261231)):
            sel = active_days & (all_desc_dates >= a) & (all_desc_dates <= b)
            eras_b[nm] = round(float(day_net[sel].mean()), 4) if sel.sum() >= 5 else None

        # Run LucidFlex 50K & 150K intraday Monte Carlo (1.0x, 0.5x, 0.0x!)
        lucid = {}
        for plan_k, r_grid in (("50K", (300.0, 450.0, 600.0)), ("150K", (675.0, 1000.0, 1350.0))):
            for r_usd in r_grid:
                for use_dll in (True, False):
                    if r_usd not in (450.0, 1000.0) and not use_dll:
                        continue
                    for mu_s in (1.0, 0.5, 0.0):
                        k_l = f"{plan_k}|R{int(r_usd)}|{'DLL' if use_dll else 'noDLL'}|mu{mu_s:.1f}"
                        lucid[k_l] = run_lucid_eval(day_net, day_min_curve, plan_k, r_usd, use_dll, mu_s, N=6000, seed=SEED + 99)

        # Pick best 50K and 150K config by 0.5x shrunk EV (vault), recording zero-edge delta!
        best_50 = max((v for k, v in lucid.items() if k.startswith("50K|") and k.endswith("|mu0.5")), key=lambda x: x["ev_vault_usd"])
        best_150 = max((v for k, v in lucid.items() if k.startswith("150K|") and k.endswith("|mu0.5")), key=lambda x: x["ev_vault_usd"])
        k50_zero = f"50K|R{int(best_50['r_usd'])}|{'DLL' if best_50['dll'] else 'noDLL'}|mu0.0"
        k150_zero = f"150K|R{int(best_150['r_usd'])}|{'DLL' if best_150['dll'] else 'noDLL'}|mu0.0"

        info = dict(
            name=name, virgin_rep=virgin_rep, public_feed=public_feed,
            dias=int(active_days.sum()),
            dias_mes=round(float(active_days.sum() / len(all_months)), 2),
            neto_dia_R=round(float(day_net[active_days].mean()), 4) if active_days.any() else 0.0,
            R_mes=round(float(mm.mean()), 4),
            sharpe=round(float(sh_b), 2),
            ic90=[round(float(ic_lo), 2), round(float(ic_hi), 2)],
            no3_sharpe=round(float(sh_no3), 2),
            p_boot=round(float(p_b), 4),
            sharpe_2022=round(float(sh_22), 2) if sh_22 is not None else None,
            R_mes_2022=round(float(r22), 4) if r22 is not None else None,
            eras=eras_b,
            worst_day_R=round(float(day_net.min()), 3),
            worst_intraday_MAE_R=round(float(-day_min_curve.min()), 3),
            p99_intraday_MAE_R=round(float(np.quantile(-day_min_curve[active_days], 0.99)), 3) if active_days.any() else 0.0,
            worst_month_R=round(float(mm.min()), 3),
            mdd_R=round(_mdd(day_net), 3),
            lucid_best_50k_mu05=best_50,
            lucid_best_50k_zero_ev=lucid[k50_zero]["ev_vault_usd"],
            lucid_50k_alpha_ev=round(best_50["ev_vault_usd"] - lucid[k50_zero]["ev_vault_usd"], 1),
            lucid_best_150k_mu05=best_150,
            lucid_best_150k_zero_ev=lucid[k150_zero]["ev_vault_usd"],
            lucid_150k_alpha_ev=round(best_150["ev_vault_usd"] - lucid[k150_zero]["ev_vault_usd"], 1),
            lucid_table=lucid,
        )
        return info, day_net, day_min_curve

    # Determine best public CBOE proxy from Block 4 dynamically on DESC (for public-only basket!)
    b4_cands = [r for r in results if r.get("block") == "B4_PUBLIC" and "_3I_1830_1555_S15" in r["id"] and "_P80" in r["id"] and "sharpe_real" in r]
    b4_cands.sort(key=lambda x: x["sharpe_real"], reverse=True)
    best_pub_sig = b4_cands[0]["sig"] if b4_cands else "CBOE_SKEW_X_VIX_P80"
    print(f"Best public CBOE proxy (3I 18:30-15:55 S15 P80): {best_pub_sig} (Sh={b4_cands[0]['sharpe_real'] if b4_cands else 'NA'})", flush=True)

    w3_1555 = same_win(U3, "18:30", "15:55")
    w3_1635 = same_win(U3, "18:30", "16:35")
    w4_1635 = same_win(U4, "18:30", "16:35")
    w3_split = {"ES": ("18:30", "15:55"), "YM": ("18:30", "15:55"), "NQ": ("09:30", "15:55")}
    w3_fomc = same_win(U3, "18:30", "13:55")
    w3_fmin = same_win(U3, "09:30", "13:55")

    basket_defs = [
        ("IBS10_BASE_4I_S15", [dict(sig="IBS10", markets=U4, win_map=w4_1635, stop_atr=1.5)], False, True),
        ("IBS10_BASE_4I_SINSTOP", [dict(sig="IBS10", markets=U4, win_map=w4_1635, stop_atr=0.0)], False, True),
        ("FED_VIRGIN_3I_S15", [
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
        ], True, True),
        ("FED_UNIFICADA_3I_S15", [
            dict(sig="PRE_FOMC", markets=U3, win_map=w3_fomc, stop_atr=1.5),
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
        ], False, True),
        ("VIRGIN_OPT2_FED_3I_1555_S15", [
            dict(sig="SPY_SKEW25_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="SPY_PCR30_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
        ], True, False),
        ("VIRGIN_OPT3_FED_3I_1555_S15", [
            dict(sig="SPY_SKEW25_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="SPY_PCR30_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="PRIMA_QQQ_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
        ], True, False),
        ("VIRGIN_OPT3_FED_SPLIT_S15", [
            dict(sig="SPY_SKEW25_P80", markets=U3, win_map=w3_split, stop_atr=1.5),
            dict(sig="SPY_PCR30_P80", markets=U3, win_map=w3_split, stop_atr=1.5),
            dict(sig="PRIMA_QQQ_P80", markets=U3, win_map=w3_split, stop_atr=1.5),
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_split, stop_atr=1.5),
        ], True, False),
        ("VIRGIN_PUBLIC_ONLY_3I_1555_S15", [
            dict(sig="PRIMA_VXN_PUB_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig=best_pub_sig, markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
        ], True, True),
        ("PROD_FULL_OPT_3I_1555_S15", [
            dict(sig="IBS10", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="PRE_FOMC", markets=U3, win_map=w3_fomc, stop_atr=1.5),
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="SPY_SKEW25_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="PRIMA_QQQ_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
        ], False, False),
        ("PROD_FULL_OPT_SINSTOP", [
            dict(sig="IBS10", markets=U3, win_map=w3_1555, stop_atr=0.0),
            dict(sig="PRE_FOMC", markets=U3, win_map=w3_fomc, stop_atr=0.0),
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=0.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=0.0),
            dict(sig="SPY_SKEW25_P80", markets=U3, win_map=w3_1555, stop_atr=0.0),
            dict(sig="PRIMA_QQQ_P80", markets=U3, win_map=w3_1555, stop_atr=0.0),
        ], False, False),
        ("PROD_FULL_PUBLIC_3I_1555_S15", [
            dict(sig="IBS10", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="PRE_FOMC", markets=U3, win_map=w3_fomc, stop_atr=1.5),
            dict(sig="FOMC_MIN", markets=U3, win_map=w3_fmin, stop_atr=1.0),
            dict(sig="FED_TEST", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig="PRIMA_VXN_PUB_P80", markets=U3, win_map=w3_1555, stop_atr=1.5),
            dict(sig=best_pub_sig, markets=U3, win_map=w3_1555, stop_atr=1.5),
        ], False, True),
    ]

    baskets_out = {}
    daily_export = pd.DataFrame({"fecha": all_desc_dates})
    for bname, blegs, v_rep, p_feed in basket_defs:
        binfo, d_net, d_min = build_basket_exact_m1(bname, blegs, v_rep, p_feed)
        baskets_out[bname] = binfo
        daily_export[f"{bname}_net"] = np.round(d_net, 5)
        daily_export[f"{bname}_min"] = np.round(d_min, 5)
        print(
            f"  BASKET {bname:30s} d/m={binfo['dias_mes']:4.2f} R/m={binfo['R_mes']:+.3f} "
            f"Sh={binfo['sharpe']:+.2f} no3={binfo['no3_sharpe']:+.2f} 22+={binfo['sharpe_2022']} "
            f"MAE={binfo['worst_intraday_MAE_R']:.2f}R | L50(0.5x)=${binfo['lucid_best_50k_mu05']['ev_vault_usd']:+.0f} "
            f"(alpha=${binfo['lucid_50k_alpha_ev']:+.0f})",
            flush=True,
        )

    # Monthly correlation matrix of key individual legs
    corr_keys = [
        "B1_IBS10_3I_1830_1555_S15", "B2_PRE_FOMC_3I_1830_1355_S15",
        "B2_FOMC_MIN_3I_0930_1355_S15", "B2_FED_TEST_3I_1830_1555_S15",
        "B3_SPY_SKEW25_P80_3I_1830_1555_S15", "B3_SPY_PCR30_P80_3I_1830_1555_S15",
        "B3_PRIMA_QQQ_P80_3I_1830_1555_S15", "B4_PRIMA_VXN_PUB_P80_3I_1830_1555_S15",
        "B4_CBOE_SKEW_X_VIX_P80_3I_1830_1555_S15", "B4_CBOE_VVIX_P80_3I_1830_1555_S15",
    ]
    corr_series = {}
    for ck in corr_keys:
        if ck in saved_ops and len(saved_ops[ck]):
            e = saved_ops[ck]
            d = e.groupby("fecha")["wRr"].sum()
            corr_series[ck] = d.groupby(d.index // 100).sum().reindex(all_months, fill_value=0.0)
    corr_mat = pd.DataFrame(corr_series).corr().round(3).to_dict() if corr_series else {}

    # Save outputs
    summary_out = dict(
        familia=FAMILIA,
        preregistro=PREREGISTRO,
        bloque="DESC",
        holdout_primera_sesion=HOLDOUT_PRIMERA_SESION,
        n_trials_total=len(results),
        n_trials_valid=len(valid_idx),
        best_public_proxy_3I_1555=best_pub_sig,
        runtime_sec=round(time.time() - t0, 1),
        trials=results,
        baskets=baskets_out,
        correlation_monthly=corr_mat,
    )
    (OUT_DIR / "RESULTADOS_KAGGLE.json").write_text(json.dumps(summary_out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    # Flat CSV of trials
    flat = []
    for r in results:
        if "sharpe_real" not in r:
            continue
        row = {k: v for k, v in r.items() if k not in ("eras", "por_mercado", "ic90_real", "markets", "win")}
        row["markets"] = "+".join(r["markets"])
        row["win"] = str(r["win"])
        for ek, ev in r["eras"].items():
            row[f"era_{ek}"] = ev
        flat.append(row)
    pd.DataFrame(flat).sort_values("sharpe_real", ascending=False).to_csv(OUT_DIR / "trials_summary.csv", index=False)
    daily_export.to_csv(OUT_DIR / "baskets_daily.csv", index=False)

    print(f"\nDONE in {time.time() - t0:.1f}s! Top 15 trials by Sharpe (real hourly spread):", flush=True)
    top15 = sorted([r for r in results if "sharpe_real" in r], key=lambda x: x["sharpe_real"], reverse=True)[:15]
    for r in top15:
        print(
            f"  {r['id']:44s} d/m={r['dias_mes']:4.2f} netR={r['neto_real']:+.4f} "
            f"ShR={r['sharpe_real']:+.2f} no3={r['no3_sharpe']:+.2f} 22+={r['sharpe_2022']} "
            f"p={r['p_boot_real']:.3f} q={r['q_fdr_real']:.3f} ppl={r['p_placebo']:.3f} "
            f"sinIBS={r['sh_sin_ibs']} MAE={r['worst_mae_R']:.2f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
'''


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    KAGGLE_DIR.mkdir(parents=True, exist_ok=True)

    payload = build_payload()
    raw_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    gz_bytes = gzip.compress(raw_bytes, compresslevel=9)
    b64_str = base64.b64encode(gz_bytes).decode("ascii")
    print(f"Daily payload: {len(payload['dates'])} dates ({payload['dates'][0]}..{payload['dates'][-1]})")
    print(f"Raw JSON: {len(raw_bytes)/1024:.1f} KB -> Gzip: {len(gz_bytes)/1024:.1f} KB -> Base64: {len(b64_str)/1024:.1f} KB")
    print(f"Fed counts (<2026-10-01): FOMC={len(payload['fomc_anuncios'])}, MIN={len(payload['fomc_minutes'])}, TEST={len(payload['fed_testimony'])}, JH={len(payload['fed_jackson_hole'])}")

    code = KERNEL_TEMPLATE.replace("__PAYLOAD_B64__", b64_str)

    # HARD KAGGLE GATE: validar_script_kernel MUST return []
    errs = validar_script_kernel(code)
    print(f"validar_script_kernel errors: {errs}")
    if errs:
        raise SystemExit(f"puerta_kernel FAILED: {errs}")

    kernel_path = KAGGLE_DIR / "s2i_neon_fed_opciones_kernel.py"
    kernel_path.write_text(code, encoding="utf-8", newline="\n")

    meta = {
        "id": "nicolasbuttaro/s2i-neon-fed-opciones-20261221",
        "title": "s2i-neon-fed-opciones-20261221",
        "code_file": "s2i_neon_fed_opciones_kernel.py",
        "language": "python",
        "kernel_type": "script",
        "is_private": True,
        "enable_gpu": False,
        "enable_tpu": False,
        "enable_internet": False,
        "dataset_sources": ["nicolasbuttaro/edgelab-nt8-m1-futuros"],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": [],
    }
    (KAGGLE_DIR / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Written validated Kaggle kernel ({len(code)/1024:.1f} KB) to {kernel_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
