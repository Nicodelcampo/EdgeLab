#!/usr/bin/env python3
"""Prueba pre-registrada de 14 celdas ortogonales multi-activo y mayor frecuencia (`DESC + REP` de A5).

Familias:
  1. `TOM_TESOROS` (`ZN`, `ZB`): 3er último día hábil del mes apertura -> 1er día hábil mes siguiente cierre NY.
  2. `FTQ_VIX` (`ZN`, `ZB`, `GC`): VIX[d-1] > 1.20 * SMA20(VIX)[d-1] y >= 20 -> compra apertura 5 sesiones.
  3. `VOLCOMP_GLOBAL_M1` (`DEUIDXEUR`, `FRAIDXEUR`, `GBRIDXGBP`, `JPNIDXJPY`, `AUSIDXAUD`): z6(VIX causal K61) < -1.0 -> 3 sesiones.
  4. `TT_GLOBAL_M1` (`DEUIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`, `AUSIDXAUD`): lunes bajista <-0.25 ATR -> compra pre-cierre hasta cierre > entrada (tope 4d).

Gobernanza:
  - Sólo `DESC` y `REP` de `edgelab.holdout.a5_bloque`; nunca `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01`.
  - K68 (`roll_nt8`) excluye ventanas con empalme en `ZN`/`ZB`/`GC`.
  - K33 declarado en `PREREGISTRO.md` (`costos.estimados_permitidos`).
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402
from edgelab.metasimu import roll_nt8 as RN  # noqa: E402
from edgelab.research import catalogo_condiciones as CC, diagnostico_grilla as DG  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402

DATOS_NT8 = ROOT / "data" / "m1nt8"
PARQUET_DK = Path(r"E:\dukascopy_parquet_dev")
VIX_PATH = DATOS_NT8 / "cboe_volatility_daily.parquet"
INTL_CACHE = Path(r"E:\DatosNT8\intl_moderno_diario")
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
OUT_DIR = ROOT / "docs" / "research" / "auditoria_y_diversificacion_20261213"
SCRATCH_DIV = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\diversificacion_series.json")

SEED = 20261213
RNG = np.random.default_rng(SEED)
REPS_BOOT = 5000
REPS_PLACEBO = 400


def _bh(ps: list[float], q: float = 0.10) -> tuple[list[bool], list[float]]:
    k = len(ps)
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    qv = np.empty_like(q_ord); qv[ord_i] = q_ord
    return (qv <= q).tolist(), qv.tolist()


def _boot_p(m: np.ndarray, reps: int = REPS_BOOT) -> float:
    m = np.asarray(m, dtype=float)
    if len(m) < 3 or np.std(m, ddof=1) == 0.0:
        return 1.0
    rng = np.random.default_rng(SEED)
    b = rng.choice(m - m.mean(), size=(int(reps), len(m))).mean(1)
    return float((b >= m.mean()).mean())


def _sharpe_ic90(m: np.ndarray, reps: int = 1500, bloque: int = 3) -> tuple[float, list[float]]:
    m = np.asarray(m, dtype=float)
    n = len(m)
    if n < 3 or m.std(ddof=1) == 0.0:
        return 0.0, [0.0, 0.0]
    rng = np.random.default_rng(SEED)
    sh = []
    for _ in range(reps):
        idx = []
        i = int(rng.integers(n))
        while len(idx) < n:
            idx.append(i)
            i = int(rng.integers(n)) if rng.random() < 1.0 / bloque else (i + 1) % n
        x = m[idx]; sd = x.std(ddof=1)
        sh.append(0.0 if sd == 0.0 else float(x.mean() / sd * math.sqrt(12.0)))
    return float(m.mean() / m.std(ddof=1) * math.sqrt(12.0)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]


def _bloques(fe: np.ndarray, blq: np.ndarray) -> np.ndarray:
    dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
    bid = np.zeros(len(fe), dtype=np.int64)
    for i in range(1, len(fe)):
        bid[i] = bid[i - 1] + (1 if (blq[i] != blq[i - 1] or (dts[i] - dts[i - 1]).days > 5) else 0)
    return bid


def _cargar_vix_causal() -> pd.DataFrame:
    """Tabla VIX estrictamente < 2026-10-01 con fecha entera AAAAMMDD."""
    V = pd.read_parquet(VIX_PATH)
    V.index = pd.to_datetime(V.index)
    V = V.sort_index()
    V = V[V.index < pd.Timestamp("2026-10-01")].copy()
    vc = V["vix_close"].astype(float)
    sma20 = vc.rolling(20, min_periods=15).mean()
    m6 = vc.rolling(6, min_periods=6).mean()
    s6 = vc.rolling(6, min_periods=6).std(ddof=1)
    z6 = (vc - m6) / s6.replace(0.0, np.nan)
    fe_vix = np.array([int(d.strftime("%Y%m%d")) for d in V.index], dtype=np.int64)
    return pd.DataFrame({"fecha": fe_vix, "vc": vc.to_numpy(float), "sma20": sma20.to_numpy(float), "z6": z6.to_numpy(float)}).dropna(subset=["vc"]).reset_index(drop=True)


def _vix_previo_para_fechas(fe: np.ndarray, vdf: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Para cada fecha entera d, toma el último cierre CBOE estrictamente < d (K61 causal)."""
    vf = vdf["fecha"].to_numpy(np.int64)
    pos = np.searchsorted(vf, fe, side="left") - 1
    ok = pos >= 0
    vc = np.where(ok, vdf["vc"].to_numpy(float)[np.maximum(pos, 0)], np.nan)
    sma = np.where(ok, vdf["sma20"].to_numpy(float)[np.maximum(pos, 0)], np.nan)
    z6 = np.where(ok, vdf["z6"].to_numpy(float)[np.maximum(pos, 0)], np.nan)
    return vc, sma, z6


def _cargar_nt8_sesiones(sym: str) -> pd.DataFrame:
    D = leer_m1nt8(DATOS_NT8 / f"{sym}_M1_nonadj_utc.parquet")
    fe_m1 = CC.fecha_operativa(D.index)
    u_fe = np.unique(fe_m1)
    bad = [int(f) for f in u_fe if holdout.es_holdout_trade_date(int(f))]
    if bad:
        raise ValueError(f"{sym}: contiene TERMINAL {bad[:3]}")
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_fe}
    blq_m1 = np.array([bmap[int(f)] for f in fe_m1], dtype=object)
    M = D[np.isin(blq_m1, ["DESC", "REP"])].sort_index()
    saltos = CC.saltos_por_empalme(M, sym, RN)
    S = CC.resumen_sesiones(M, saltos)
    h, l, c = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float)
    cp = CC._previo(c)
    ok_c = S["contigua"].to_numpy(bool) & np.isfinite(cp)
    tr = np.where(ok_c, np.maximum(h, cp) - np.minimum(l, cp), h - l)
    S["atr"] = CC._previo(pd.Series(tr).rolling(CC.VENTANA_ATR, min_periods=15).mean().to_numpy())
    S["fecha"] = S.index.to_numpy(np.int64)
    S["blq"] = [bmap[int(f)] for f in S["fecha"]]
    return S.reset_index(drop=True)


def _cargar_dk_sesiones(inst: str, tz: str, ap_m: int, ci_m: int, min_ibs: int, mv: int) -> pd.DataFrame:
    D = pd.read_parquet(PARQUET_DK / inst / f"{inst}_m1.parquet")
    D = D[D["time_utc_ns"] < holdout.HOLDOUT_APERTURA_UTC_NS]
    t = pd.to_datetime(D["time_utc_ns"].to_numpy(np.int64), unit="ns", utc=True).tz_convert(tz).tz_localize(None)
    M = pd.DataFrame({
        "o": (0.5 * (D["bid_open"] + D["ask_open"])).to_numpy(float),
        "h": (0.5 * (D["bid_high"] + D["ask_high"])).to_numpy(float),
        "l": (0.5 * (D["bid_low"] + D["ask_low"])).to_numpy(float),
        "c": (0.5 * (D["bid_close"] + D["ask_close"])).to_numpy(float),
        "sp": (D["ask_close"] - D["bid_close"]).to_numpy(float),
    }, index=t).sort_index()
    f_all = (M.index.year * 10000 + M.index.month * 100 + M.index.day).to_numpy(np.int64)
    m_all = (M.index.hour * 60 + M.index.minute).to_numpy(np.int64)
    u_f = np.unique(f_all)
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_f if not holdout.es_holdout_trade_date(int(f))}
    keep = np.isin(f_all, [k for k, v in bmap.items() if v in ("DESC", "REP")]) & (m_all >= ap_m) & (m_all < ci_m)
    M = M.loc[keep].copy(); M["f"] = f_all[keep]; M["m"] = m_all[keep]
    vf = M.groupby("f")["c"].count(); vf = vf[vf >= mv].index; M = M[M["f"].isin(vf)]
    g = M.groupby("f")
    S = pd.DataFrame({
        "fecha": vf.to_numpy(np.int64),
        "o": g["o"].first().to_numpy(float), "h": g["h"].max().to_numpy(float),
        "l": g["l"].min().to_numpy(float), "c": g["c"].last().to_numpy(float),
    })
    Mibs = M[M["m"] <= min_ibs].groupby("f")
    S["p_ibs"] = Mibs["c"].last().reindex(vf).to_numpy(float)
    S["spread"] = Mibs["sp"].last().reindex(vf).to_numpy(float)
    S = S.dropna().sort_values("fecha").reset_index(drop=True)
    h, l, c = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    S["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    S["blq"] = [bmap[int(f)] for f in S["fecha"]]
    return S


def _resumir_celda(celda: str, familia: str, ops: list[dict], pool_placebo: list[float], meses_d: list[int], meses_r: list[int]) -> dict[str, Any]:
    meses_dr = sorted(set(meses_d) | set(meses_r))
    out: dict[str, Any] = {"celda": celda, "familia": familia}
    for key, bset, ms in [("DESC", {"DESC"}, meses_d), ("REP", {"REP"}, meses_r), ("DR", {"DESC", "REP"}, meses_dr)]:
        sub = [x for x in ops if x["blq"] in bset]
        if len(sub) < 6:
            out[key] = {"n": len(sub), "meses": len(ms), "ops_mes": 0.0, "R_bruto": float("nan"), "R": float("nan"),
                        "R_adverso": float("nan"), "R_mes": 0.0, "sharpe": 0.0, "ic90": [0.0, 0.0], "p_boot": 1.0,
                        "mes_serie": pd.Series(0.0, index=ms)}
            continue
        df = pd.DataFrame(sub)
        m_s = df.groupby(df["entrada"] // 100)["R"].sum().reindex(ms).fillna(0.0)
        m_arr = m_s.to_numpy(float)
        sh, ic = _sharpe_ic90(m_arr)
        out[key] = {
            "n": int(len(df)), "meses": int(len(ms)), "ops_mes": float(len(df) / max(len(ms), 1)),
            "R_bruto": float(df["R_bruto"].mean()), "R": float(df["R"].mean()), "R_adverso": float(df["R_adverso"].mean()),
            "R_mes": float(m_arr.mean()), "sharpe": sh, "ic90": ic, "p_boot": _boot_p(m_arr),
            "mes_serie": m_s,
            "episodios": DG.episodios(df[["R", "mes"]].copy(), valor="R", mes="mes")["linea"],
        }
    pm_med, p_pm = float("nan"), float("nan")
    n_dr = out["DR"]["n"]
    if n_dr >= 8 and len(pool_placebo) >= n_dr:
        arr_p = np.asarray(pool_placebo, dtype=float)
        obs = out["DR"]["R"]
        sims = np.array([RNG.choice(arr_p, size=n_dr, replace=False).mean() for _ in range(REPS_PLACEBO)])
        pm_med, p_pm = float(sims.mean()), float((sims >= obs).mean())
    out["DR"]["placebo_med"] = pm_med
    out["DR"]["p_placebo"] = p_pm
    return out


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SCRATCH_DIV.parent.mkdir(parents=True, exist_ok=True)

    vdf = _cargar_vix_causal()
    resultados: list[dict[str, Any]] = []

    with costos.estimados_permitidos(OUT_DIR / "PREREGISTRO.md"):
        fric_nt8 = {s: (costos.friccion_rt_puntos(s, "base"), costos.friccion_rt_puntos(s, "adverso")) for s in ("ZN", "ZB", "GC")}

    # --- NT8: ZN, ZB, GC ---
    nt8 = {s: _cargar_nt8_sesiones(s) for s in ("ZN", "ZB", "GC")}

    # Familia 1: TOM_TESOROS (ZN, ZB)
    for sym in ("ZN", "ZB"):
        S = nt8[sym]
        fe = S["fecha"].to_numpy(np.int64); blq = S["blq"].to_numpy(str); bid = _bloques(fe, blq)
        emp = S["empalme"].to_numpy(bool); o, c, atr = S["o"].to_numpy(float), S["c16"].to_numpy(float), S["atr"].to_numpy(float)
        fb, fa = fric_nt8[sym]
        por_mes: dict[int, list[int]] = {}
        for i, f in enumerate(fe):
            por_mes.setdefault(int(f // 100), []).append(i)
        yms = sorted(por_mes.keys())
        ops, pool = [], []
        for idx_m in range(len(yms) - 1):
            ii = por_mes[yms[idx_m]]; nxt = por_mes[yms[idx_m + 1]]
            if len(ii) < 15 or not nxt:
                continue
            d, e = ii[-3], nxt[0]
            if bid[e] == bid[d] and blq[e] == blq[d] and not emp[d : e + 1].any() and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c[e]):
                rb = (c[e] - o[d]) / atr[d]
                ops.append({"blq": blq[d], "entrada": int(fe[d]), "mes": str(int(fe[d]) // 100),
                            "R_bruto": rb, "R": rb - fb / atr[d], "R_adverso": rb - fa / atr[d]})
        for d in range(len(fe) - 4):
            e = d + 3
            if bid[e] == bid[d] and blq[e] == blq[d] and not emp[d : e + 1].any() and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c[e]):
                pool.append(((c[e] - o[d]) - fb) / atr[d])
        md = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "DESC" and np.isfinite(atr[i])})
        mr = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "REP" and np.isfinite(atr[i])})
        resultados.append(_resumir_celda(f"TOM_TESOROS__{sym}", "TOM_TESOROS", ops, pool, md, mr))

    # Familia 2: FTQ_VIX (ZN, ZB, GC)
    for sym in ("ZN", "ZB", "GC"):
        S = nt8[sym]
        fe = S["fecha"].to_numpy(np.int64); blq = S["blq"].to_numpy(str); bid = _bloques(fe, blq)
        emp = S["empalme"].to_numpy(bool); o, c, atr = S["o"].to_numpy(float), S["c16"].to_numpy(float), S["atr"].to_numpy(float)
        vc, sma, _ = _vix_previo_para_fechas(fe, vdf)
        fb, fa = fric_nt8[sym]
        ops, pool, d = [], [], 0
        while d < len(fe) - 4:
            e = d + 4
            ok_v = bid[e] == bid[d] and blq[e] == blq[d] and not emp[d : e + 1].any() and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c[e])
            if ok_v:
                pool.append(((c[e] - o[d]) - fb) / atr[d])
            if ok_v and np.isfinite(vc[d]) and np.isfinite(sma[d]) and vc[d] >= 20.0 and vc[d] > 1.20 * sma[d]:
                rb = (c[e] - o[d]) / atr[d]
                ops.append({"blq": blq[d], "entrada": int(fe[d]), "mes": str(int(fe[d]) // 100),
                            "R_bruto": rb, "R": rb - fb / atr[d], "R_adverso": rb - fa / atr[d]})
                d = e + 1
            else:
                d += 1
        md = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "DESC" and np.isfinite(atr[i])})
        mr = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "REP" and np.isfinite(atr[i])})
        resultados.append(_resumir_celda(f"FTQ_VIX__{sym}", "FTQ_VIX", ops, pool, md, mr))

    # --- Dukascopy M1 ---
    dk_specs = [
        ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320, True),
        ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320, True),
        ("GBRIDXGBP", "Europe/London", 8 * 60, 16 * 60 + 30, 16 * 60 + 25, 320, False),
        ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220, True),
        ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220, True),
    ]
    dk_data = {s[0]: (_cargar_dk_sesiones(*s[:6]), s[6]) for s in dk_specs}

    # Familia 3: VOLCOMP_GLOBAL_M1 (5 celdas)
    for inst, (S, _) in dk_data.items():
        fe = S["fecha"].to_numpy(np.int64); blq = S["blq"].to_numpy(str); bid = _bloques(fe, blq)
        o, c, atr, sp = S["o"].to_numpy(float), S["c"].to_numpy(float), S["atr"].to_numpy(float), S["spread"].to_numpy(float)
        _, _, z6 = _vix_previo_para_fechas(fe, vdf)
        ops, pool, d = [], [], 0
        while d < len(fe) - 2:
            e = d + 2
            ok_v = bid[e] == bid[d] and blq[e] == blq[d] and np.isfinite(atr[d]) and atr[d] > 0
            if ok_v:
                pool.append(((c[e] - o[d]) - sp[d]) / atr[d])
            if ok_v and np.isfinite(z6[d]) and z6[d] < -1.0:
                rb = (c[e] - o[d]) / atr[d]
                fb, fa = sp[d] / atr[d], 2.0 * sp[d] / atr[d]
                ops.append({"blq": blq[d], "entrada": int(fe[d]), "mes": str(int(fe[d]) // 100),
                            "R_bruto": rb, "R": rb - fb, "R_adverso": rb - fa})
                d = e + 1
            else:
                d += 1
        md = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "DESC" and np.isfinite(atr[i])})
        mr = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "REP" and np.isfinite(atr[i])})
        resultados.append(_resumir_celda(f"VOLCOMP_M1__{inst}", "VOLCOMP_M1", ops, pool, md, mr))

    # Familia 4: TT_GLOBAL_M1 (4 celdas)
    for inst, (S, do_tt) in dk_data.items():
        if not do_tt:
            continue
        fe = S["fecha"].to_numpy(np.int64); blq = S["blq"].to_numpy(str); bid = _bloques(fe, blq)
        o, p, atr, sp = S["o"].to_numpy(float), S["p_ibs"].to_numpy(float), S["atr"].to_numpy(float), S["spread"].to_numpy(float)
        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        ops, pool, d = [], [], 0
        for i in range(len(fe) - 1):
            e_p = next((j for j in range(i + 1, min(i + 4, len(fe) - 1) + 1) if p[j] > p[i]), min(i + 4, len(fe) - 1))
            if bid[e_p] == bid[i] and blq[e_p] == blq[i] and np.isfinite(atr[i]) and atr[i] > 0:
                pool.append(((p[e_p] - p[i]) - sp[i]) / atr[i])
        while d < len(fe) - 1:
            is_mon = (dts[d].weekday() == 0) or (dts[d].weekday() == 1 and (d == 0 or (dts[d] - dts[d - 1]).days > 2))
            if is_mon and np.isfinite(atr[d]) and atr[d] > 0 and (p[d] - o[d]) / atr[d] < -0.25:
                e = next((j for j in range(d + 1, min(d + 4, len(fe) - 1) + 1) if p[j] > p[d]), min(d + 4, len(fe) - 1))
                if bid[e] == bid[d] and blq[e] == blq[d]:
                    rb = (p[e] - p[d]) / atr[d]
                    fb, fa = sp[d] / atr[d], 2.0 * sp[d] / atr[d]
                    ops.append({"blq": blq[d], "entrada": int(fe[d]), "mes": str(int(fe[d]) // 100),
                                "R_bruto": rb, "R": rb - fb, "R_adverso": rb - fa})
                    d = e + 1; continue
            d += 1
        md = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "DESC" and np.isfinite(atr[i])})
        mr = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "REP" and np.isfinite(atr[i])})
        resultados.append(_resumir_celda(f"TT_M1__{inst}", "TT_GLOBAL_M1", ops, pool, md, mr))

    pasa_bh, q_bh = _bh([r["DR"]["p_boot"] for r in resultados], q=0.10)
    for r, pb, qb in zip(resultados, pasa_bh, q_bh):
        r["DR"]["pasa_bh"] = bool(pb); r["DR"]["q_bh"] = float(qb)

    # Canastas por familia y chequeo marginal sobre la cartera 4 pilares (DESC+REP comun 51m 2021-2026-08)
    import auditoria_forense_pilares_20261213 as AF  # noqa: E402
    us_dr = AF._datos_us4(False, ("DESC", "REP"))
    intl_dr = AF._datos_intl4_desc_rep()
    cr = pd.read_csv(SER_CRIPTO)
    cr["mes"] = cr["dt"].str.slice(0, 7).str.replace("-", "").astype(int)
    cr_dr = cr[cr["bloque"].isin(["DESC", "REP"])].groupby("mes")["combo_50_50_binance_taker"].sum().sort_index()
    m_51 = sorted(set(us_dr["ibs_m_act"].index) & set(us_dr["tmp_m_act"].index) & set(intl_dr["m_act"].index) & set(cr_dr.index))
    base_4p = pd.DataFrame({
        "IBS_US": us_dr["ibs_m_act"].reindex(m_51).fillna(0.0),
        "TEMP_US": us_dr["tmp_m_act"].reindex(m_51).fillna(0.0),
        "TEMP_INTL4": intl_dr["m_act"].reindex(m_51).fillna(0.0),
        "CRIPTO": cr_dr.reindex(m_51).fillna(0.0),
    })
    Z4 = pd.DataFrame({c: base_4p[c] / base_4p[c].std(ddof=1) for c in base_4p.columns})
    sh_base4 = AF._sharpe(Z4.mean(axis=1).to_numpy())
    neff_base4 = AF._neff(Z4.corr().to_numpy())
    eq_us = (us_dr["tmp_m_act"] + us_dr["tmp_m_ctl"]).reindex(m_51).fillna(0.0)
    tail_mask = eq_us <= float(np.quantile(eq_us, 0.20))

    familias_unicas = ("TOM_TESOROS", "FTQ_VIX", "VOLCOMP_M1", "TT_GLOBAL_M1")
    fams_res = {}
    for fam in familias_unicas:
        sub = [r for r in resultados if r["familia"] == fam]
        s_dr = pd.concat([r["DR"]["mes_serie"] for r in sub], axis=1).fillna(0.0).mean(axis=1).sort_index()
        s_d = pd.concat([r["DESC"]["mes_serie"] for r in sub], axis=1).fillna(0.0).mean(axis=1).sort_index()
        s_r = pd.concat([r["REP"]["mes_serie"] for r in sub], axis=1).fillna(0.0).mean(axis=1).sort_index()
        sh_dr, ic_dr = _sharpe_ic90(s_dr.to_numpy())
        sh_d, _ = _sharpe_ic90(s_d.to_numpy())
        sh_r, _ = _sharpe_ic90(s_r.to_numpy())
        s51 = s_dr.reindex(m_51).fillna(0.0)
        z_cand = s51 / max(float(s51.std(ddof=1)), 1e-6)
        Z5 = Z4.copy(); Z5[fam] = z_cand
        sh5 = AF._sharpe(Z5.mean(axis=1).to_numpy())
        neff5 = AF._neff(Z5.corr().to_numpy())
        corr_port = float(z_cand.corr(Z4.mean(axis=1)))
        corr_tail = float(z_cand[tail_mask].corr(eq_us[tail_mask])) if z_cand[tail_mask].std() > 0 else 0.0
        ops_m_fam = sum(r["DR"]["ops_mes"] for r in sub)
        fams_res[fam] = {
            "n_ops": int(sum(r["DR"]["n"] for r in sub)), "ops_mes": round(ops_m_fam, 2),
            "sh_desc": round(sh_d, 2), "sh_rep": round(sh_r, 2), "sh_dr": round(sh_dr, 2), "ic90": ic_dr,
            "p_boot": _boot_p(s_dr.to_numpy()),
            "corr_4p": round(corr_port, 2), "corr_cola_eq": round(corr_tail, 2),
            "d_sharpe": round(sh5 - sh_base4, 3), "d_neff": round(neff5 - neff_base4, 2),
            "serie_51": s51.to_dict(),
        }

    # Super-Cartera (4 pilares + PRIMAS_5 + sobrevivientes con sh_desc > 0 y sh_rep > 0 y d_sharpe > 0)
    sobrevivientes = [f for f, d in fams_res.items() if d["sh_desc"] > 0 and d["sh_rep"] > 0 and d["d_sharpe"] > 0]
    SCRATCH_DIV.write_text(json.dumps({
        "base_4p": {c: base_4p[c].to_dict() for c in base_4p.columns},
        "familias": fams_res,
        "sobrevivientes": sobrevivientes,
    }, indent=2), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    L = [
        "# Resultado Diversificación Ortogonal Multi-Activo y Frecuencia (`DESC + REP`, `14` pruebas)",
        "",
        f"Estado: RESULTADO EF2/EF3 (`DESC` y `REP` únicamente; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados). Pre-registro: `PREREGISTRO.md`. Tiempo: `{elapsed:.1f}s`.",
        "",
        "## 1. Resumen por familia y contribución marginal sobre la cartera 4 pilares (`51m DESC+REP`)",
        f"Base 4 pilares (`IBS_US + TEMP_US + TEMP_INTL4 + CRIPTO`): `Sharpe = {sh_base4:.2f}`, `N_eff = {neff_base4:.2f}`.",
        "",
        "| Familia | `n_ops` (`ops/m`) | `DESC Sh` | `REP Sh` | **`DR Sh` (`IC90`)** | `p_boot` | `corr 4P` | `corr cola20% Eq` | **Δ Sharpe** | **Δ N_eff** | Veredicto |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|",
    ]
    for fam in familias_unicas:
        d = fams_res[fam]
        ok = "SOBREVIVE" if fam in sobrevivientes else "NO_PASA"
        L.append(
            f"| **{fam}** | {d['n_ops']} ({d['ops_mes']:.1f}) | {d['sh_desc']:.2f} | {d['sh_rep']:.2f} | "
            f"**{d['sh_dr']:.2f}** (`[{d['ic90'][0]:+.2f}, {d['ic90'][1]:+.2f}]`) | {d['p_boot']:.4f} | "
            f"{d['corr_4p']:+.2f} | {d['corr_cola_eq']:+.2f} | **{d['d_sharpe']:+.3f}** | {d['d_neff']:+.2f} | **{ok}** |"
        )

    L += [
        "",
        "## 2. Celda por celda (`14` pruebas, `BH q = 0,10`)",
        "",
        "| Celda | `DESC R/op` (`n`) | `REP R/op` (`n`) | `DR n` (`m`) | `ops/m` | Bruto `R` | **Neto `R`** | Adv `R` | `Sh DR` | `p` (`q_BH`) | Placebo momento |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in resultados:
        d, rp, dr = r["DESC"], r["REP"], r["DR"]
        mark = " **BH**" if dr["pasa_bh"] else ""
        L.append(
            f"| **{r['celda']}**{mark} | {d['R']:+.3f} ({d['n']}) | {rp['R']:+.3f} ({rp['n']}) | {dr['n']} ({dr['meses']}) | "
            f"{dr['ops_mes']:.2f} | {dr['R_bruto']:+.3f} | **{dr['R']:+.3f}** | {dr['R_adverso']:+.3f} | "
            f"{dr['sharpe']:.2f} | {dr['p_boot']:.4f} ({dr['q_bh']:.3f}) | pm={dr['placebo_med']:+.3f} (p={dr['p_placebo']:.2f}) |"
        )

    L += [
        "",
        f"Lectura en dos preguntas: sobrevivientes con DESC>0, REP>0 y suma marginal positiva en la cartera: `{sobrevivientes}`.",
        f"Frecuencia: {sum(r['DR']['n'] for r in resultados)} ops evaluadas ({sum(r['DR']['ops_mes'] for r in resultados):.1f} ops/mes totales entre las 4 familias).",
        f"Episodios: {resultados[0]['DR'].get('episodios', 'n/a')} (TOM_TESOROS__ZN).",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_DIR / 'RESULTADO.md'} ({elapsed:.1f}s), sobrevivientes={sobrevivientes}")


if __name__ == "__main__":
    main()
