"""Traducción causal a EdgeLab de los indicadores Tier 1 de Aston Gill Trading (Pine v6 Lite).

Implementa en Python vectorizado / OHLCV+M1 (sin requerir datos de footprint ni repintado):
  - #21 AGT Time-of-Day RVOL Lite (`calcular_tod_rvol`)
  - Motor de Perfil de Volumen compartido (`construir_perfil_volumen`)
  - #25 AGT Value Migration Bias Lite (`calcular_value_migration_diario`)
  - #49 AGT Profile Shape Reader Lite (`calcular_profile_shape_diario`)
  - #26 AGT LAT Balance / Imbalance Map Lite (`calcular_lat_mapa_compuesto`)

Convención temporal: DataFrame M1 con índice `DatetimeIndex` naive en hora de Nueva York
(`edgelab.research.m1_intradia.leer_m1nt8`), columnas `o, h, l, c, v`. Para futuros NT8,
`ajustar_m1_k68` alinea precios continuos excluyendo saltos de empalme (K68).
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgelab.metasimu import roll_nt8 as RN
from edgelab.research import catalogo_condiciones as CC


def ajustar_m1_k68(df_m1: pd.DataFrame, sym: str) -> pd.DataFrame:
    """Agrega `fecha` operativa CME y columnas ajustadas por empalme (`o_adj..c_adj`, K68)."""
    if df_m1.empty:
        out = df_m1.copy()
        for col in ("fecha", "o_adj", "h_adj", "l_adj", "c_adj"):
            out[col] = np.nan
        return out
    idx = pd.DatetimeIndex(df_m1.index)
    fe = CC.fecha_operativa(idx)
    saltos = CC.saltos_por_empalme(df_m1, sym, RN)
    out = df_m1.copy()
    out["fecha"] = fe
    if saltos:
        u_fe = np.unique(fe)
        offs = np.zeros(len(u_fe), dtype=float)
        for f_s, salto in saltos.items():
            j = np.searchsorted(u_fe, int(f_s))
            if j < len(u_fe) and u_fe[j] == int(f_s):
                offs[:j] += float(salto)
        fmap = dict(zip(u_fe.tolist(), offs.tolist()))
        arr_offs = np.array([fmap[int(f)] for f in fe], dtype=float)
    else:
        arr_offs = np.zeros(len(df_m1), dtype=float)
    for k in ("o", "h", "l", "c"):
        out[f"{k}_adj"] = out[k].to_numpy(float) + arr_offs
    return out


def construir_perfil_volumen(
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    v: np.ndarray,
    tick_size: float = 0.25,
    row_ticks: int = 4,
    va_pct: float = 70.0,
    modo: str = "spread",
    max_rows: int = 30000,
) -> dict[str, Any]:
    """Calcula histograma Volume-at-Price, POC (desempate VWAP) y Value Area 70% por pares."""
    v = np.asarray(v, dtype=float)
    h = np.asarray(h, dtype=float)
    l = np.asarray(l, dtype=float)
    c = np.asarray(c, dtype=float)
    mask = np.isfinite(h) & np.isfinite(l) & np.isfinite(c) & np.isfinite(v) & (v > 0.0) & (h >= l)
    if not mask.any() or tick_size <= 0.0:
        return {"valid": False, "poc": np.nan, "vah": np.nan, "val": np.nan, "t_share": np.nan, "b_share": np.nan, "vol": np.empty(0), "k_min": 0, "row_size": tick_size * max(1, row_ticks)}

    h, l, c, v = h[mask], l[mask], c[mask], v[mask]
    row_size = float(max(1, int(row_ticks))) * float(tick_size)
    vwap = float(np.sum(((h + l + c) / 3.0) * v) / np.sum(v))

    if modo == "hlc3":
        typ = (h + l + c) / 3.0
        idx = np.floor((2.0 * np.round(typ / float(tick_size)) + max(1, int(row_ticks))) / (2.0 * max(1, int(row_ticks)))).astype(np.int64)
        k_min = int(idx.min())
        k_max = int(idx.max())
        n = k_max - k_min + 1
        if n > max_rows:
            return {"valid": False, "poc": np.nan, "vah": np.nan, "val": np.nan, "t_share": np.nan, "b_share": np.nan, "vol": np.empty(0), "k_min": k_min, "row_size": row_size}
        vol = np.zeros(n, dtype=float)
        np.add.at(vol, idx - k_min, v)
    else:
        lo_idx = np.floor(l / row_size + 1e-6).astype(np.int64)
        hi_idx = np.floor(h / row_size + 1e-6).astype(np.int64)
        hi_idx = np.maximum(lo_idx, hi_idx)
        k_min = int(lo_idx.min())
        k_max = int(hi_idx.max())
        n = k_max - k_min + 1
        if n > max_rows:
            return {"valid": False, "poc": np.nan, "vah": np.nan, "val": np.nan, "t_share": np.nan, "b_share": np.nan, "vol": np.empty(0), "k_min": k_min, "row_size": row_size}
        span = (hi_idx - lo_idx + 1).astype(float)
        share = v / span
        diff = np.zeros(n + 1, dtype=float)
        np.add.at(diff, lo_idx - k_min, share)
        np.add.at(diff, hi_idx - k_min + 1, -share)
        vol = np.maximum(np.cumsum(diff[:-1]), 0.0)

    total = float(vol.sum())
    if total <= 0.0:
        return {"valid": False, "poc": np.nan, "vah": np.nan, "val": np.nan, "t_share": np.nan, "b_share": np.nan, "vol": vol, "k_min": k_min, "row_size": row_size}

    vmax = float(vol.max())
    eps = 1e-9 * max(1.0, vmax)
    cand = np.flatnonzero(vol >= vmax - eps)
    if len(cand) == 1:
        p = int(cand[0])
    else:
        dists = np.abs((k_min + cand) * row_size - vwap)
        min_d = float(dists.min())
        best = cand[dists <= min_d + 1e-9]
        p = int(best[-1])  # desempate más cercano al VWAP, luego mayor precio

    target = total * (max(1.0, min(100.0, float(va_pct))) / 100.0)
    lo2 = p
    hi2 = p
    inside = float(vol[p])
    while inside < target - 1e-9 * max(1.0, total) and (lo2 > 0 or hi2 < len(vol) - 1):
        up_n = min(2, len(vol) - 1 - hi2)
        dn_n = min(2, lo2)
        up = float(vol[hi2 + 1:hi2 + 1 + up_n].sum()) if up_n > 0 else -1.0
        dn = float(vol[lo2 - dn_n:lo2].sum()) if dn_n > 0 else -1.0
        if up_n == 0:
            add_up, add_dn = False, True
        elif dn_n == 0:
            add_up, add_dn = True, False
        elif abs(up - dn) <= 1e-9:
            add_up, add_dn = True, True
        elif up > dn:
            add_up, add_dn = True, False
        else:
            add_up, add_dn = False, True
        if add_up and up_n > 0:
            hi2 += up_n
            inside += up
        if add_dn and dn_n > 0:
            lo2 -= dn_n
            inside += dn

    poc = float((k_min + p) * row_size)
    vah = float((k_min + hi2) * row_size)
    val = float((k_min + lo2) * row_size)
    sess_hi = float(h.max())
    sess_lo = float(l.min())
    rng = sess_hi - sess_lo
    if rng > 1e-9:
        centres = (k_min + np.arange(len(vol))) * row_size
        t_share = float(vol[centres > sess_lo + 2.0 * rng / 3.0 + 1e-9].sum() / total)
        b_share = float(vol[centres < sess_lo + rng / 3.0 - 1e-9].sum() / total)
    else:
        t_share, b_share = 0.0, 0.0
    return {
        "valid": True,
        "poc": poc,
        "vah": vah,
        "val": val,
        "t_share": t_share,
        "b_share": b_share,
        "vol": vol,
        "k_min": k_min,
        "row_size": row_size,
    }


def _signed_vol_m1(df_m1: pd.DataFrame, cols: tuple[str, str, str, str] = ("o", "h", "l", "c")) -> np.ndarray:
    """Delta por vela M1 (Pine `f_signedVol`): close>open -> +v, < -> -v, empate vs close[1]."""
    co, _, _, cc = cols
    o = df_m1[co].to_numpy(float)
    c = df_m1[cc].to_numpy(float)
    v = df_m1["v"].to_numpy(float) if "v" in df_m1.columns else np.ones(len(df_m1), dtype=float)
    pc = np.r_[c[0], c[:-1]] if len(c) else c
    sv = np.where(c > o, v, np.where(c < o, -v, np.where(c > pc, v, np.where(c < pc, -v, 0.0))))
    return np.nan_to_num(sv, nan=0.0)


def calcular_tod_rvol(
    df_m1: pd.DataFrame,
    tf_min: int = 15,
    sesiones: int = 10,
    min_muestras: int = 5,
    high_x: float = 2.0,
    low_x: float = 0.5,
    req_delta: bool = False,
    delta_min: float = 10.0,
    col_precios: tuple[str, str, str, str] = ("o", "h", "l", "c"),
) -> pd.DataFrame:
    """#21 AGT Time-of-Day RVOL Lite causal sobre barras M1 agregadas a `tf_min` minutos."""
    if df_m1.empty:
        return pd.DataFrame()
    co, ch, cl, cc = col_precios
    idx = pd.DatetimeIndex(df_m1.index)
    fe = df_m1["fecha"].to_numpy(np.int64) if "fecha" in df_m1.columns else CC.fecha_operativa(idx)
    sv_m1 = _signed_vol_m1(df_m1, col_precios)
    v_m1 = df_m1["v"].to_numpy(float) if "v" in df_m1.columns else np.ones(len(df_m1), dtype=float)
    slot_m1 = ((idx.hour * 60 + idx.minute) // int(tf_min)) * int(tf_min)

    tmp = pd.DataFrame({
        "ts": idx,
        "fecha": fe,
        "slot": slot_m1,
        "o": df_m1[co].to_numpy(float),
        "h": df_m1[ch].to_numpy(float),
        "l": df_m1[cl].to_numpy(float),
        "c": df_m1[cc].to_numpy(float),
        "v": np.nan_to_num(v_m1, nan=0.0),
        "sv": sv_m1,
    })
    bars = tmp.groupby(["fecha", "slot"], sort=True, as_index=False).agg(
        ts=("ts", "last"),
        o=("o", "first"),
        h=("h", "max"),
        l=("l", "min"),
        c=("c", "last"),
        vol=("v", "sum"),
        delta=("sv", "sum"),
    )
    bars["dabs"] = bars["delta"].abs()
    bars = bars.sort_values(["slot", "fecha"]).reset_index(drop=True)

    # Línea base estrictamente causal: solo las últimas `sesiones` sesiones PREVIAS del mismo reloj
    g = bars.groupby("slot", group_keys=False)
    mean_v = g["vol"].transform(lambda s: s.shift(1).rolling(int(sesiones), min_periods=int(min_muestras)).mean())
    mean_d = g["dabs"].transform(lambda s: s.shift(1).rolling(int(sesiones), min_periods=1).mean())

    valid = (bars["vol"] > 0.0) & mean_v.notna() & (mean_v > 0.0)
    rvol = np.where(valid, bars["vol"] / mean_v, np.nan)
    rdelta = np.where(valid & mean_d.notna() & (mean_d > 0.0), bars["dabs"] / mean_d, np.nan)
    delta_pct = np.where(bars["vol"] > 0.0, 100.0 * bars["delta"] / bars["vol"], np.nan)
    delta_ok = np.where(req_delta, np.isfinite(delta_pct) & (np.abs(delta_pct) >= float(delta_min)), True)

    cls = np.zeros(len(bars), dtype=np.int8)
    hi_mask = valid & (rvol >= float(high_x)) & delta_ok
    cls = np.where(hi_mask & (bars["delta"] > 0.0), 1, cls)
    cls = np.where(hi_mask & (bars["delta"] < 0.0), -1, cls)
    cls = np.where(hi_mask & (bars["delta"] == 0.0), 2, cls)
    lo_mask = valid & (~hi_mask) & (rvol <= float(low_x))
    cls = np.where(lo_mask, -9, cls)

    bars["rvol"] = rvol
    bars["rdelta"] = rdelta
    bars["delta_pct"] = delta_pct
    bars["cls"] = cls
    bars["sig_high"] = hi_mask
    bars = bars.sort_values(["fecha", "slot"]).set_index("ts")
    return bars


def _clasificar_migracion_valor(p_vah: float, p_val: float, d_vah: float, d_val: float, d_poc: float) -> int:
    """Regla exacta #25 (`f_classify`): 1..6 según relación VA/POC actual vs sesión previa."""
    if not (np.isfinite(p_vah) and np.isfinite(p_val) and np.isfinite(d_vah) and np.isfinite(d_val) and np.isfinite(d_poc)):
        return 0
    if d_val > p_vah:
        return 1
    if d_vah < p_val:
        return 6
    if d_poc > p_vah:
        return 2
    if d_poc < p_val:
        return 5
    if d_vah <= p_vah and d_val >= p_val:
        return 3
    return 4


def _clasificar_forma_perfil(
    valid: bool,
    rng: float,
    poc: float,
    vah: float,
    val: float,
    lo: float,
    t_share: float,
    b_share: float,
    avg_range: float,
    poc_hi: float = 0.60,
    poc_lo: float = 0.40,
    d_min: float = 0.30,
    d_max: float = 0.60,
    wide_mult: float = 1.0,
) -> tuple[str, float, float]:
    """Regla exacta #49 (`classify`): devuelve (`I`/`P`/`b`/`D`/`?`/`""`, `poc_pos`, `va_width`)."""
    eps = 1e-9
    if not valid or rng <= eps:
        return "", np.nan, np.nan
    poc_pos = (poc - lo) / rng
    va_w = (vah - val) / rng
    va_mid = ((vah + val) / 2.0 - lo) / rng
    thin_ok = np.isfinite(avg_range) and avg_range > 0.0 and rng >= wide_mult * avg_range - eps and va_w <= 0.35 + eps
    p_ok = poc_pos >= poc_hi - eps and va_mid >= 0.55 - eps and t_share >= 0.45 - eps
    b_ok = poc_pos <= poc_lo + eps and va_mid <= 0.45 + eps and b_share >= 0.45 - eps
    d_ok = poc_pos > poc_lo + eps and poc_pos < poc_hi - eps and va_w >= d_min - eps and va_w <= d_max + eps and abs(t_share - b_share) <= 0.15 + eps
    if thin_ok:
        return "I", float(poc_pos), float(va_w)
    if p_ok:
        return "P", float(poc_pos), float(va_w)
    if b_ok:
        return "b", float(poc_pos), float(va_w)
    if d_ok:
        return "D", float(poc_pos), float(va_w)
    return "?", float(poc_pos), float(va_w)


def perfil_rth_diario(
    df_m1: pd.DataFrame,
    tick_size: float = 0.25,
    row_ticks: int = 4,
    va_pct: float = 70.0,
    ap_min: int = 570,
    corte_min: int = 955,
    poc_hi: float = 0.60,
    poc_lo: float = 0.40,
    d_min: float = 0.30,
    d_max: float = 0.60,
    wide_mult: float = 1.0,
    avg_n: int = 10,
    col_precios: tuple[str, str, str, str] = ("o", "h", "l", "c"),
) -> pd.DataFrame:
    """Calcula perfil RTH causal hasta `corte_min` (15:55 NY) combinando #25 Value Migration y #49 Profile Shape."""
    if df_m1.empty:
        return pd.DataFrame()
    co, ch, cl, cc = col_precios
    idx = pd.DatetimeIndex(df_m1.index)
    fe = df_m1["fecha"].to_numpy(np.int64) if "fecha" in df_m1.columns else CC.fecha_operativa(idx)
    hm = (idx.hour * 60 + idx.minute).to_numpy(np.int64)
    in_rth = (hm >= int(ap_min)) & (hm <= int(corte_min))
    sub = df_m1.loc[in_rth].copy()
    sub["_fe"] = fe[in_rth]
    sub["_hm"] = hm[in_rth]
    if sub.empty:
        return pd.DataFrame()

    has_vol = "v" in sub.columns
    rows: list[dict[str, Any]] = []
    hist_ranges: list[float] = []
    prev_vah = np.nan
    prev_val = np.nan
    prev_poc = np.nan
    prev_fe: int | None = None

    for f_d, g in sub.groupby("_fe", sort=True):
        f_int = int(f_d)
        if prev_fe is not None:
            gap = (pd.Timestamp(str(f_int)) - pd.Timestamp(str(prev_fe))).days
            if gap > 5:
                # Hueco no contiguo (ej. borde DESC/REP): invalida sesión previa para evitar sesgos de meses sueltos
                prev_vah = np.nan
                prev_val = np.nan
                prev_poc = np.nan
                hist_ranges.clear()
        hv = g[ch].to_numpy(float)
        lv = g[cl].to_numpy(float)
        cv = g[cc].to_numpy(float)
        vv = g["v"].to_numpy(float) if has_vol else np.ones(len(g), dtype=float)
        r_hi = float(np.nanmax(hv))
        r_lo = float(np.nanmin(lv))
        r_rng = r_hi - r_lo
        prof = construir_perfil_volumen(hv, lv, cv, vv, tick_size=tick_size, row_ticks=row_ticks, va_pct=va_pct, modo="spread")
        avg_prev = float(np.mean(hist_ranges[-int(avg_n):])) if len(hist_ranges) >= int(avg_n) else np.nan
        shape, poc_pos, va_w = _clasificar_forma_perfil(
            bool(prof["valid"]),
            r_rng,
            prof["poc"],
            prof["vah"],
            prof["val"],
            r_lo,
            prof["t_share"],
            prof["b_share"],
            avg_prev,
            poc_hi=poc_hi,
            poc_lo=poc_lo,
            d_min=d_min,
            d_max=d_max,
            wide_mult=wide_mult,
        )
        vm_code = _clasificar_migracion_valor(prev_vah, prev_val, prof["vah"], prof["val"], prof["poc"]) if prof["valid"] else 0
        vm_dir = 1 if vm_code in (1, 2) else (-1 if vm_code in (5, 6) else 0)
        ibs_corte = float((cv[-1] - r_lo) / r_rng) if r_rng > 1e-9 else np.nan
        rows.append({
            "fecha": f_int,
            "n_velas_rth": len(g),
            "rth_h": r_hi,
            "rth_l": r_lo,
            "c_corte": float(cv[-1]),
            "ibs_corte": ibs_corte,
            "poc": prof["poc"],
            "vah": prof["vah"],
            "val": prof["val"],
            "prior_poc": prev_poc,
            "prior_vah": prev_vah,
            "prior_val": prev_val,
            "vm_code": vm_code,
            "vm_dir": vm_dir,
            "shape": shape,
            "poc_pos": poc_pos,
            "va_width": va_w,
            "t_share": prof["t_share"],
            "b_share": prof["b_share"],
            "rth_range": r_rng,
            "avg_range_prev": avg_prev,
        })
        if prof["valid"] and len(g) >= 200:
            prev_vah, prev_val, prev_poc = prof["vah"], prof["val"], prof["poc"]
            hist_ranges.append(r_rng)
        else:
            prev_vah, prev_val, prev_poc = np.nan, np.nan, np.nan
        prev_fe = f_int
    return pd.DataFrame(rows)


def calcular_value_migration_diario(
    df_m1: pd.DataFrame,
    tick_size: float = 0.25,
    row_ticks: int = 4,
    va_pct: float = 70.0,
    corte_min: int = 955,
    col_precios: tuple[str, str, str, str] = ("o", "h", "l", "c"),
) -> pd.DataFrame:
    """Wrapper #25 AGT Value Migration Bias Lite al corte `corte_min` (15:55 NY)."""
    df = perfil_rth_diario(df_m1, tick_size=tick_size, row_ticks=row_ticks, va_pct=va_pct, corte_min=corte_min, col_precios=col_precios)
    if df.empty:
        return df
    return df[["fecha", "c_corte", "ibs_corte", "poc", "vah", "val", "prior_poc", "prior_vah", "prior_val", "vm_code", "vm_dir"]].copy()


def calcular_profile_shape_diario(
    df_m1: pd.DataFrame,
    tick_size: float = 0.25,
    bin_ticks: int = 4,
    poc_hi: float = 0.60,
    poc_lo: float = 0.40,
    d_min: float = 0.30,
    d_max: float = 0.60,
    wide_mult: float = 1.0,
    avg_n: int = 10,
    corte_min: int = 955,
    col_precios: tuple[str, str, str, str] = ("o", "h", "l", "c"),
) -> pd.DataFrame:
    """Wrapper #49 AGT Profile Shape Reader Lite al corte `corte_min` (15:55 NY)."""
    df = perfil_rth_diario(
        df_m1,
        tick_size=tick_size,
        row_ticks=bin_ticks,
        poc_hi=poc_hi,
        poc_lo=poc_lo,
        d_min=d_min,
        d_max=d_max,
        wide_mult=wide_mult,
        avg_n=avg_n,
        corte_min=corte_min,
        col_precios=col_precios,
    )
    if df.empty:
        return df
    return df[["fecha", "c_corte", "ibs_corte", "poc", "vah", "val", "shape", "poc_pos", "va_width", "t_share", "b_share", "rth_range", "avg_range_prev"]].copy()


def _split_lat_rows(
    rows: np.ndarray,
    k_min: int,
    row_size: float,
    smooth: int = 5,
    high_pct: float = 50.0,
    low_pct: float = 15.0,
    min_block: int = 8,
    min_leg: int = 2,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]], float]:
    """Regla exacta #26 (`splitRows`): separa bloques de Balance y piernas de Imbalance."""
    n = len(rows)
    if n == 0 or float(rows.max()) <= 0.0:
        return [], [], np.nan
    poc_row = int(np.argmax(rows))
    poc_px = float((k_min + poc_row) * row_size)
    w = max(1, int(smooth))
    half = (w - 1) // 2
    pre = np.r_[0.0, np.cumsum(rows)]
    idx_arr = np.arange(n)
    a = np.maximum(0, idx_arr - half)
    b = np.minimum(n, idx_arr - half + w)
    sm = pre[b] - pre[a]
    mx = float(sm.max())
    if mx <= 0.0:
        return [], [], poc_px

    hi = float(high_pct) / 100.0
    lo = float(low_pct) / 100.0
    min_b = max(1, int(min_block))
    min_l = max(1, int(min_leg))

    bal_idx: list[tuple[int, int]] = []
    k = 0
    while k < n:
        if sm[k] / mx >= hi:
            e = k
            while e + 1 < n and sm[e + 1] / mx >= hi:
                e += 1
            if e - k + 1 >= min_b:
                bal_idx.append((k, e))
            k = e + 1
        else:
            k += 1

    imb_idx: list[tuple[int, int]] = []
    if len(bal_idx) > 1:
        for bi in range(len(bal_idx) - 1):
            g_from = bal_idx[bi][1] + 1
            g_to = bal_idx[bi + 1][0] - 1
            q = g_from
            while q <= g_to:
                if sm[q] / mx <= lo:
                    e2 = q
                    while e2 + 1 <= g_to and sm[e2 + 1] / mx <= lo:
                        e2 += 1
                    if e2 - q + 1 >= min_l:
                        imb_idx.append((q, e2))
                    q = e2 + 1
                else:
                    q += 1

    bal_zones = [(float((k_min + lo_i) * row_size), float((k_min + hi_i) * row_size)) for lo_i, hi_i in bal_idx]
    imb_zones = [(float((k_min + lo_i) * row_size), float((k_min + hi_i) * row_size)) for lo_i, hi_i in imb_idx]
    return bal_zones, imb_zones, poc_px


def calcular_lat_mapa_compuesto(
    df_m1: pd.DataFrame,
    tick_size: float = 0.25,
    row_ticks: int = 1,
    sesiones: int = 5,
    smooth_rows: int = 5,
    high_pct: float = 50.0,
    low_pct: float = 15.0,
    min_block_rows: int = 8,
    min_leg_rows: int = 2,
    tf_eval_min: int = 15,
    ap_min: int = 570,
    ci_min: int = 960,
    col_precios: tuple[str, str, str, str] = ("o", "h", "l", "c"),
) -> pd.DataFrame:
    """#26 AGT LAT Balance / Imbalance Map Lite congelado al inicio de cada sesión."""
    if df_m1.empty:
        return pd.DataFrame()
    co, ch, cl, cc = col_precios
    idx = pd.DatetimeIndex(df_m1.index)
    fe = df_m1["fecha"].to_numpy(np.int64) if "fecha" in df_m1.columns else CC.fecha_operativa(idx)
    hm = (idx.hour * 60 + idx.minute).to_numpy(np.int64)
    in_rth = (hm >= int(ap_min)) & (hm < int(ci_min))
    sub = df_m1.loc[in_rth].copy()
    if sub.empty:
        return pd.DataFrame()
    sub["_fe"] = fe[in_rth]
    sub["_slot"] = (hm[in_rth] // int(tf_eval_min)) * int(tf_eval_min)
    sub["_ts"] = sub.index
    has_vol = "v" in sub.columns
    row_size = float(max(1, int(row_ticks))) * float(tick_size)

    sess_hists: list[tuple[int, int, np.ndarray]] = []  # (fecha, k_min, vol_array)
    prev_fe: int | None = None
    out_rows: list[dict[str, Any]] = []

    for f_d, g in sub.groupby("_fe", sort=True):
        f_int = int(f_d)
        if prev_fe is not None:
            gap = (pd.Timestamp(str(f_int)) - pd.Timestamp(str(prev_fe))).days
            if gap > 5:
                sess_hists.clear()

        bal_zones: list[tuple[float, float]] = []
        imb_zones: list[tuple[float, float]] = []
        comp_poc = np.nan

        if len(sess_hists) >= int(sesiones):
            win = sess_hists[-int(sesiones):]
            g_min = min(x[1] for x in win)
            g_max = max(x[1] + len(x[2]) - 1 for x in win)
            span = g_max - g_min + 1
            if 1 <= span <= 50000:
                comp = np.zeros(span, dtype=float)
                for _, km, va in win:
                    s0 = km - g_min
                    comp[s0:s0 + len(va)] += va
                bal_zones, imb_zones, comp_poc = _split_lat_rows(
                    comp,
                    g_min,
                    row_size,
                    smooth=smooth_rows,
                    high_pct=high_pct,
                    low_pct=low_pct,
                    min_block=min_block_rows,
                    min_leg=min_leg_rows,
                )

        # Evalúa barras cerradas de `tf_eval_min` dentro del día con el mapa congelado
        if bal_zones or imb_zones:
            bars = g.groupby("_slot", sort=True).agg(
                ts=("_ts", "last"),
                o=(co, "first"),
                h=(ch, "max"),
                l=(cl, "min"),
                c=(cc, "last"),
            )
            closes = bars["c"].to_numpy(float)
            slots = bars.index.to_numpy(np.int64)
            tss = pd.DatetimeIndex(bars["ts"])
            for k in range(1, len(closes)):
                c_now, c_prv = float(closes[k]), float(closes[k - 1])
                ledge_up = any(c_now > z_hi and c_prv <= z_hi for _, z_hi in bal_zones)
                ledge_dn = any(c_now < z_lo and c_prv >= z_lo for z_lo, _ in bal_zones)
                enter_imb = False
                for z_lo, z_hi in imb_zones:
                    if (z_lo <= c_now <= z_hi) and not (z_lo <= c_prv <= z_hi):
                        enter_imb = True
                        break
                dir_imb = 1 if (enter_imb and c_now > c_prv) else (-1 if (enter_imb and c_now < c_prv) else 0)
                out_rows.append({
                    "ts": tss[k],
                    "fecha": f_int,
                    "slot": int(slots[k]),
                    "o": float(bars["o"].iloc[k]),
                    "h": float(bars["h"].iloc[k]),
                    "l": float(bars["l"].iloc[k]),
                    "c": c_now,
                    "c_prev": c_prv,
                    "composite_poc": comp_poc,
                    "n_bal": len(bal_zones),
                    "n_imb": len(imb_zones),
                    "sig_ledge_up": ledge_up,
                    "sig_ledge_dn": ledge_dn,
                    "sig_enter_imb_up": dir_imb == 1,
                    "sig_enter_imb_dn": dir_imb == -1,
                })

        # Al finalizar la sesión `f_int`, guarda su histograma para las siguientes sesiones
        hv = g[ch].to_numpy(float)
        lv = g[cl].to_numpy(float)
        cv = g[cc].to_numpy(float)
        vv = g["v"].to_numpy(float) if has_vol else np.ones(len(g), dtype=float)
        prof = construir_perfil_volumen(hv, lv, cv, vv, tick_size=tick_size, row_ticks=row_ticks, modo="spread", max_rows=50000)
        if prof["valid"] and len(g) >= 200:
            sess_hists.append((f_int, int(prof["k_min"]), prof["vol"]))
            if len(sess_hists) > int(sesiones):
                sess_hists = sess_hists[-int(sesiones):]
        prev_fe = f_int

    if not out_rows:
        return pd.DataFrame()
    return pd.DataFrame(out_rows).set_index("ts")


def detectar_failed_auction_va(
    df_m1: pd.DataFrame,
    tick_size: float = 0.25,
    row_ticks: int = 4,
    va_pct: float = 70.0,
    tf_eval_min: int = 15,
    break_tol: float = 0.25,
    max_bars_out: int = 6,
    dry_ratio: float = 0.80,
    dry_look: int = 10,
    ret_delta_min: float = 10.0,
    min_qual: int = 0,
    ap_min: int = 570,
    ci_min: int = 960,
    col_precios: tuple[str, str, str, str] = ("o", "h", "l", "c"),
) -> pd.DataFrame:
    """#33 AGT Failed Auction Detector Lite causal sobre VAH/VAL de la sesión RTH previa."""
    if df_m1.empty:
        return pd.DataFrame()
    co, ch, cl, cc = col_precios
    prof_d = perfil_rth_diario(
        df_m1,
        tick_size=tick_size,
        row_ticks=row_ticks,
        va_pct=va_pct,
        ap_min=ap_min,
        corte_min=ci_min - 1,
        col_precios=col_precios,
    )
    if prof_d.empty:
        return pd.DataFrame()
    p_map = prof_d.set_index("fecha")[["prior_vah", "prior_val", "prior_poc"]].to_dict("index")

    idx = pd.DatetimeIndex(df_m1.index)
    fe = df_m1["fecha"].to_numpy(np.int64) if "fecha" in df_m1.columns else CC.fecha_operativa(idx)
    hm = (idx.hour * 60 + idx.minute).to_numpy(np.int64)
    in_rth = (hm >= int(ap_min)) & (hm < int(ci_min))
    sub = df_m1.loc[in_rth].copy()
    if sub.empty:
        return pd.DataFrame()
    sub["_fe"] = fe[in_rth]
    sub["_slot"] = (hm[in_rth] // int(tf_eval_min)) * int(tf_eval_min)
    sub["_ts"] = sub.index
    sub["_sv"] = _signed_vol_m1(sub, col_precios)
    sub["_v"] = np.nan_to_num(sub["v"].to_numpy(float), nan=0.0) if "v" in sub.columns else np.ones(len(sub))

    bars = sub.groupby(["_fe", "_slot"], sort=True, as_index=False).agg(
        ts=("_ts", "last"),
        o=(co, "first"),
        h=(ch, "max"),
        l=(cl, "min"),
        c=(cc, "last"),
        vol=("_v", "sum"),
        delta=("_sv", "sum"),
    )

    events: list[dict[str, Any]] = []
    vol_hist: list[float] = []
    for f_d, g in bars.groupby("_fe", sort=True):
        f_int = int(f_d)
        ref = p_map.get(f_int)
        if not ref or not np.isfinite(ref["prior_vah"]) or not np.isfinite(ref["prior_val"]):
            for vv in g["vol"].to_numpy(float):
                if vv > 0:
                    vol_hist.append(float(vv))
                    if len(vol_hist) > int(dry_look):
                        vol_hist.pop(0)
            continue

        vah = float(ref["prior_vah"])
        val = float(ref["prior_val"])
        # Estado por borde: [active, accepted, bars, vol_sum, extreme, pre_mean]
        ex_up: dict[str, Any] = {"act": False, "acc": False, "bars": 0, "vsum": 0.0, "ext": np.nan, "pre": 0.0}
        ex_dn: dict[str, Any] = {"act": False, "acc": False, "bars": 0, "vsum": 0.0, "ext": np.nan, "pre": 0.0}

        for row in g.itertuples(index=False):
            c_val, h_val, l_val, v_val, d_val = float(row.c), float(row.h), float(row.l), float(row.vol), float(row.delta)
            d_pct = (100.0 * d_val / v_val) if v_val > 0.0 else 0.0
            pre_mean = float(np.mean(vol_hist)) if vol_hist else 0.0

            for st_d, side, c_out, c_in in (
                (ex_up, -1, c_val > vah + float(break_tol), c_val < vah),
                (ex_dn, 1, c_val < val - float(break_tol), c_val > val),
            ):
                if st_d["acc"]:
                    if c_in:
                        st_d.update({"act": False, "acc": False, "bars": 0, "vsum": 0.0, "ext": np.nan, "pre": 0.0})
                elif not st_d["act"]:
                    if c_out:
                        st_d.update({"act": True, "bars": 1, "vsum": v_val, "ext": h_val if side == -1 else l_val, "pre": pre_mean})
                else:
                    st_d["ext"] = max(float(st_d["ext"]), h_val) if side == -1 else min(float(st_d["ext"]), l_val)
                    if c_in:
                        dry_ok = st_d["bars"] > 0 and st_d["pre"] > 0.0 and (st_d["vsum"] / st_d["bars"]) <= float(dry_ratio) * st_d["pre"]
                        aggr_ok = (d_pct <= -float(ret_delta_min)) if side == -1 else (d_pct >= float(ret_delta_min))
                        n_qual = int(dry_ok) + int(aggr_ok)
                        if n_qual >= int(min_qual):
                            events.append({
                                "ts": row.ts,
                                "fecha": f_int,
                                "slot": int(row._1),
                                "dir": side,
                                "entry": c_val,
                                "extreme": float(st_d["ext"]),
                                "target_va": val if side == -1 else vah,
                                "prior_vah": vah,
                                "prior_val": val,
                                "dry_ok": dry_ok,
                                "aggr_ok": aggr_ok,
                                "n_qual": n_qual,
                            })
                        st_d.update({"act": False, "acc": False, "bars": 0, "vsum": 0.0, "ext": np.nan, "pre": 0.0})
                    else:
                        st_d["bars"] += 1
                        st_d["vsum"] += v_val
                        if st_d["bars"] > int(max_bars_out):
                            st_d["act"] = False
                            st_d["acc"] = True

            if v_val > 0.0:
                vol_hist.append(v_val)
                if len(vol_hist) > int(dry_look):
                    vol_hist.pop(0)

    if not events:
        return pd.DataFrame()
    return pd.DataFrame(events).set_index("ts")
