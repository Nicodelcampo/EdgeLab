#!/usr/bin/env python3
"""Segunda exploración derivada (2026-12-25): construida directamente sobre los hallazgos de Phase 3 (RUPTURA_PREVIA).

Estrictamente DESC (`a5_bloque == 'DESC'`, < 2026-10-01). No lee REP, HOLDOUT ni TERMINAL.
K33: spreads estimados declarados explícitamente para CL, NG, SI, HG, ZB, ZN y EMD.
K68: sesiones de cambio de contrato (roll) y la siguiente excluidas.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.metasimu import confianza_v3 as V3
from edgelab.research import diagnostico_grilla as DG
from edgelab.research import lectura_dos_preguntas as L2P
from edgelab.sdk import disparadores as DI
from edgelab.sdk import fichas as FI
from edgelab.sdk import senales as Q

STAGE_M1 = Path(r"C:\EdgeLab\m1_futuros_stage")
OUT_DIR = ROOT / "docs/research/exploracion_derivada_20261225"
OUT_DIR.mkdir(parents=True, exist_ok=True)
K33_MOTIVO = "docs/research/exploracion_derivada_20261225/EXPLORACION.md — CL, NG, SI, HG, ZB, ZN y EMD usan spread estimado (K33)"
ESTIMADOS = {"CL", "NG", "SI", "HG", "ZB", "ZN", "EMD"}


def _cargar_mercado_stage(sym: str) -> Q.Mercado:
    """Lee `<SYM>_M1_nonadj_utc.parquet` de C:\\EdgeLab\\m1_futuros_stage sin tocar data/m1nt8/."""
    fp = STAGE_M1 / f"{sym}_M1_nonadj_utc.parquet"
    D = pd.read_parquet(fp, columns=["open", "high", "low", "close", "volume"])
    idx = pd.to_datetime(D.index)
    if idx.tz is None:
        idx = idx.tz_localize("UTC")
    ny = idx.tz_convert("America/New_York").tz_localize(None)
    # Cortar estrictamente antes de HOLDOUT_PRIMERA_SESION_INT / TERMINAL
    ses = (ny + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(np.int64).to_numpy()
    keep = ses < HOLDOUT_PRIMERA_SESION_INT
    D, ny, ses = D.iloc[keep], ny[keep], ses[keep]
    dow = pd.to_datetime(ses.astype(str), format="%Y%m%d").dayofweek.to_numpy()
    keep2 = dow < 5
    D, ny, ses = D.iloc[keep2], ny[keep2], ses[keep2]

    # Filtrar estrictamente DESC A5
    u_ses = np.unique(ses)
    desc_ses = np.array([s for s in u_ses if a5_bloque(int(s)) == "DESC"], dtype=np.int64)
    in_desc = np.isin(ses, desc_ses)
    D, ny, ses = D.iloc[in_desc], ny[in_desc], ses[in_desc]

    m_raw = (ny.hour * 60 + ny.minute).to_numpy(np.int64)
    m_s = np.where(m_raw >= 1080, m_raw - 1440, m_raw) - Q.M0
    ok = (m_s >= 0) & (m_s < Q.COLUMNAS_MIN)
    D, ses, m_s = D.iloc[ok], ses[ok], m_s[ok]

    u_s = np.unique(ses)
    n_s = len(u_s)
    i_map = np.searchsorted(u_s, ses)
    O = np.full((n_s, Q.COLUMNAS_MIN), np.nan)
    H = np.full((n_s, Q.COLUMNAS_MIN), np.nan)
    L = np.full((n_s, Q.COLUMNAS_MIN), np.nan)
    C = np.full((n_s, Q.COLUMNAS_MIN), np.nan)
    V = np.full((n_s, Q.COLUMNAS_MIN), np.nan)
    O[i_map, m_s] = D["open"].to_numpy(float)
    H[i_map, m_s] = D["high"].to_numpy(float)
    L[i_map, m_s] = D["low"].to_numpy(float)
    C[i_map, m_s] = D["close"].to_numpy(float)
    V[i_map, m_s] = D["volume"].to_numpy(float)

    # Contigüidad y detección conservadora de saltos de roll (K68)
    ts_d = pd.to_datetime(u_s.astype(str), format="%Y%m%d")
    gaps = np.r_[99, np.diff(ts_d.to_numpy()).astype("timedelta64[D]").astype(int)]
    contigua = gaps <= 5
    # Empalme aproximado por salto de apertura respecto al cierre previo > 3 * mediana rango diario
    hi_s = np.nanmax(np.where(np.isfinite(H), H, -np.inf), axis=1)
    lo_s = np.nanmin(np.where(np.isfinite(L), L, np.inf), axis=1)
    rng_s = np.where(np.isfinite(hi_s) & np.isfinite(lo_s), hi_s - lo_s, np.nan)
    med_rng = np.nanmedian(rng_s) if np.isfinite(np.nanmedian(rng_s)) else 1.0
    first_o = np.full(n_s, np.nan)
    last_c = np.full(n_s, np.nan)
    for ii in range(n_s):
        vo = np.flatnonzero(np.isfinite(O[ii]))
        vc = np.flatnonzero(np.isfinite(C[ii]))
        if len(vo):
            first_o[ii] = O[ii, vo[0]]
        if len(vc):
            last_c[ii] = C[ii, vc[-1]]
    jump = np.r_[False, np.abs(first_o[1:] - last_c[:-1]) > 2.5 * med_rng]
    empalme = jump | ~np.isfinite(rng_s)

    S_df = pd.DataFrame(dict(blq="DESC", contigua=contigua, empalme=empalme, atr=np.nan), index=u_s)
    return Q.Mercado(sym=sym, ses=u_s, bloque=np.full(n_s, "DESC"), contigua=contigua, empalme=empalme, O=O, H=H, L=L, C=C, S=S_df, V=V)


def _costo_pts_k33(inst: str, escenario: str = "base") -> float:
    if inst in ESTIMADOS:
        with costos.estimados_permitidos(K33_MOTIVO):
            return float(costos.friccion_rt_puntos(inst, escenario))
    return float(costos.friccion_rt_puntos(inst, escenario))


def _contexto_nativo(
    M: Q.Mercado,
    open_min: int,
    close_min: int,
    *,
    noche_open_min: int | None = None,
    noche_thr: float = 0.1,
    memoria: int = 250,
) -> dict[str, np.ndarray]:
    """CONTEXTO_RUPTURA adaptado al rango RTH nativo [open_min, close_min] (estrictamente causal)."""
    pct = lambda x: pd.Series(x).rolling(memoria, min_periods=60).rank(pct=True).to_numpy()
    n = len(M.ses)
    t = Q.COLUMNAS_MIN // 15
    C = pd.DataFrame(M.C).ffill(axis=1).to_numpy()[:, 14::15]
    e = pd.DataFrame(C.T).ewm(span=20, adjust=False).mean().to_numpy().T
    c_start = max(0, min(t - 2, (open_min - Q.M0) // 15))
    c_end = max(c_start + 1, min(t, (close_min - Q.M0 + 14) // 15))
    H = np.where(np.isfinite(M.H), M.H, -np.inf).reshape(n, t, 15).max(2)
    L = np.where(np.isfinite(M.L), M.L, np.inf).reshape(n, t, 15).min(2)
    ayer_pct = pct(M.previo(((H[:, c_start:c_end] >= e[:, c_start:c_end]) & (L[:, c_start:c_end] <= e[:, c_start:c_end])).sum(1)))
    cboe = Q._cboe()
    vix_pct = pct(Q._de_la_vispera(M, cboe["vix_close"].dropna().pct_change()))
    u = Q.ancho_sesion(M)
    o_px = M.primera(M.O, Q.M0, 60)
    p_open = M.ultimo(open_min if noche_open_min is None else noche_open_min)
    r_noche = (p_open - o_px) / u
    k2 = (ayer_pct > 0.5).astype(int) + (vix_pct < 0.6).astype(int)
    nL = r_noche > noche_thr
    nS = r_noche < -noche_thr
    val = np.isfinite(ayer_pct) & np.isfinite(vix_pct) & np.isfinite(r_noche) & np.isfinite(u) & (u > 0)
    return dict(
        valid=val,
        c2_L=(k2 + nL.astype(int)) >= 2,
        c2_S=(k2 + nS.astype(int)) >= 2,
        c3_L=(k2 + nL.astype(int)) >= 3,
        c3_S=(k2 + nS.astype(int)) >= 3,
        k2=k2,
        r_noche=r_noche,
        u=u,
    )


def _sim_nativo(
    M: Q.Mercado,
    mask_L: np.ndarray,
    mask_S: np.ndarray,
    valid: np.ndarray,
    *,
    open_hhmm: str,
    close_hhmm: str,
    antes: int = 35,
    rangos: int = 15,
    vela: int = 5,
    hasta: int = 300,
    salida_vwap: int = 2,
    stop_atr: float = 0.20,
    stop_piso_fric_r: float | None = 0.06,
    veces: int = 1,
    disparos: int = 2,
    solo_frescas: bool = False,
    invertir: bool = False,
    size_mult_L: np.ndarray | None = None,
    size_mult_S: np.ndarray | None = None,
    usar_micro: bool = True,
    espera: int = 0,
) -> pd.DataFrame:
    a, b = Q.minuto(open_hhmm), Q.minuto(close_hhmm)
    n = len(M.ses)
    fila = np.arange(n)
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    i0, i1 = M.col(a), M.col(b)
    if i0 < 0 or i1 >= Q.COLUMNAS_MIN or i0 >= i1:
        return pd.DataFrame()
    tol = 15
    abre = np.isfinite(M.O[:, i0:min(i0 + tol, i1) + 1])
    W_fin = np.isfinite(M.O[:, i1:min(i1 + tol + 1, Q.COLUMNAS_MIN)])
    fin = i1 + W_fin.argmax(1)
    hay = abre.any(1) & W_fin.any(1)
    px = M.O[fila, np.minimum(fin, Q.COLUMNAS_MIN - 1)]
    u = Q.ancho_sesion(M)
    val = limpia & hay & np.isfinite(u) & (u > 0) & valid

    inst = Q.MICRO.get(M.sym, M.sym) if usar_micro else M.sym
    if inst in ESTIMADOS:
        c1_pts_base = _costo_pts_k33(inst, "base")
        c2_pts_base = _costo_pts_k33(inst, "adverso")
    else:
        c1_pts_base = float(FI.costo_puntos(inst, "base"))
        c2_pts_base = float(FI.costo_puntos(inst, "adverso"))

    u_eff = u.copy()
    if stop_piso_fric_r is not None and stop_atr > 0:
        min_u = (c1_pts_base / float(stop_piso_fric_r)) / float(stop_atr)
        u_eff = np.maximum(u_eff, min_u)

    w = int(fin.max()) + 1
    O, H, L, C = (X[:, :w] for X in (M.O, M.H, M.L, M.C))
    V = M.V[:, :w] if M.V is not None else np.full(O.shape, np.nan)
    D, _ = DI.ruptura_rango(DI.Sesion(O, H, L, C, V, i0, u), rangos=rangos, vela=vela, hasta=hasta, salida_vwap=0, antes=antes, veces=veces)

    # VWAP RTH re-anclado exactamente en i0 (descubrimiento Phase 3)
    X = np.zeros_like(D)
    if salida_vwap > 0:
        kb = (w - i0) // vela
        bs = slice(i0, i0 + kb * vela)
        qf = lambda A: A[:, bs].reshape(n, kb, vela)
        lle = DI._llenar(C)
        cb = lle[:, i0 + vela - 1:i0 + kb * vela:vela]
        hb = np.fmax(np.where(np.isfinite(qf(H)), qf(H), -np.inf).max(2), cb)
        lb = np.fmin(np.where(np.isfinite(qf(L)), qf(L), np.inf).min(2), cb)
        vb = np.nansum(qf(V), 2)
        col_b = i0 + vela * (np.arange(kb) + 1) - 1
        with np.errstate(invalid="ignore"):
            y = np.sign(cb - np.cumsum((hb + lb + cb) / 3.0 * vb, 1) / np.maximum(np.cumsum(vb, 1), 1.0))
        z = y.copy()
        for off in range(1, salida_vwap):
            z[:, off:] = np.where(y[:, :-off] == z[:, off:], z[:, off:], 0)
            z[:, :off] = 0
        X[:, col_b] = np.nan_to_num(z).astype(np.int8)

    if solo_frescas:
        D = D.copy()
        D[:, :i0 + 1] = 0

    Y = np.where(((D > 0) & mask_L[:, None]) | ((D < 0) & mask_S[:, None]), D, 0).astype(np.int8)
    if invertir:
        Y = (-Y).astype(np.int8)

    hasta_col = i0 + hasta if hasta else w
    x = DI.ejecutar_dos_lados(
        Y, X, np.ascontiguousarray(O), np.ascontiguousarray(H), np.ascontiguousarray(L),
        u_eff, i0, hasta_col, fin.astype(np.int64), px, val,
        float(stop_atr), 0.0, int(disparos), int(espera),
    )
    if len(x) == 0:
        return pd.DataFrame(columns=["fecha", "mercado", "lado", "bruto", "costo", "R", "R_adv", "peso"])
    ii = x[:, 0].astype(int)
    rg = x[:, 6]
    lado = x[:, 3]
    me = x[:, 1].astype(int) + Q.M0
    ms = x[:, 2].astype(int) + Q.M0
    if inst in ESTIMADOS:
        c1_pts, c2_pts = c1_pts_base, c2_pts_base
    else:
        try:
            c1_pts = FI.costo_puntos(inst, "base", me, ms)
            c2_pts = FI.costo_puntos(inst, "adverso", me, ms)
        except ValueError:
            c1_pts, c2_pts = c1_pts_base, c2_pts_base
    bruto = lado * (x[:, 5] - x[:, 4]) / rg
    mult = np.ones(len(ii))
    if size_mult_L is not None and size_mult_S is not None:
        lado_orig = -lado if invertir else lado
        mult = np.where(lado_orig > 0, size_mult_L[ii], size_mult_S[ii])
    return pd.DataFrame(dict(
        fecha=M.ses[ii], mercado=M.sym, lado=lado, bruto=bruto * mult, costo=(c1_pts / rg) * mult,
        R=(bruto - c1_pts / rg) * mult, R_adv=(bruto - c2_pts / rg) * mult, peso=mult,
    ))


def _resumen(df: pd.DataFrame, meses_tot: int) -> dict[str, Any]:
    if len(df) == 0:
        return dict(n=0, ops_mes=0.0, bruto=0.0, costo=0.0, neto=0.0, t=0.0, r_mes=0.0, t_mes=0.0, pct_mes_pos=0.0, sh=0.0, dd=0.0)
    r = df["R"].to_numpy(float)
    n = len(r)
    sd = r.std(ddof=1) if n > 1 else 0.0
    t = float(r.mean() / (sd / math.sqrt(n))) if sd > 0 else 0.0
    dm = df.assign(mes=df["fecha"].astype(str).str[:6]).groupby("mes")["R"].sum()
    n_m = max(meses_tot, len(dm))
    am = np.concatenate([dm.to_numpy(float), np.zeros(n_m - len(dm))])
    sdm = am.std(ddof=1) if n_m > 1 else 0.0
    tm = float(am.mean() / (sdm / math.sqrt(n_m))) if sdm > 0 else 0.0
    sh = float(am.mean() / sdm * math.sqrt(12.0)) if sdm > 0 else 0.0
    eq = df.groupby("fecha")["R"].sum().sort_index().cumsum()
    dd = float((eq - eq.cummax()).min()) if len(eq) else 0.0
    return dict(
        n=int(n), ops_mes=round(n / n_m, 2), bruto=round(float(df["bruto"].mean()), 4), costo=round(float(df["costo"].mean()), 4),
        neto=round(float(r.mean()), 4), t=round(t, 2), r_mes=round(float(am.mean()), 3), t_mes=round(tm, 2),
        pct_mes_pos=round(float((am > 0).mean()), 3), sh=round(sh, 3), dd=round(dd, 2), meses=int(n_m),
    )


def main() -> int:
    print("Parte 1: Transferencia multiactivo (14 futuros reales DESC)...")
    perfiles = {
        # (fuente, open_hhmm, close_hhmm, hasta_min, rth_ctx_ini, rth_ctx_fin)
        "NQ": ("nt8", "09:35", "15:55", 300, "09:30", "16:00"),
        "ES": ("nt8", "09:35", "15:55", 300, "09:30", "16:00"),
        "YM": ("nt8", "09:35", "15:55", 300, "09:30", "16:00"),
        "RTY": ("nt8", "09:35", "15:55", 300, "09:30", "16:00"),
        "EMD": ("nt8", "09:35", "15:55", 300, "09:30", "16:00"),
        "GC": ("nt8", "08:25", "16:30", 360, "08:20", "13:30"),
        "CL": ("stage", "09:05", "16:30", 360, "09:00", "14:30"),
        "NG": ("stage", "09:05", "16:30", 360, "09:00", "14:30"),
        "SI": ("stage", "08:25", "16:30", 360, "08:20", "13:30"),
        "HG": ("stage", "08:25", "16:30", 360, "08:20", "13:30"),
        "6E": ("stage", "03:05", "16:30", 600, "03:00", "16:00"),
        "6B": ("stage", "03:05", "16:30", 600, "03:00", "16:00"),
        "ZB": ("stage", "08:25", "15:00", 300, "08:20", "15:00"),
        "ZN": ("stage", "08:25", "15:00", 300, "08:20", "15:00"),
    }

    cross_res = {}
    mercados_eq = {}
    for sym, (src, oh, ch, ha, rth_i, rth_f) in perfiles.items():
        if src == "nt8":
            M = Q.cargar(sym, ("DESC",))
        else:
            fp = STAGE_M1 / f"{sym}_M1_nonadj_utc.parquet"
            if not fp.exists():
                continue
            M = _cargar_mercado_stage(sym)
        if sym in ("NQ", "ES", "YM", "RTY"):
            mercados_eq[sym] = M
        ctx = _contexto_nativo(M, Q.minuto(rth_i), Q.minuto(rth_f), noche_open_min=Q.minuto(rth_i))
        m_all = int(len(np.unique(M.ses[M.ses >= 20080101] // 100)))
        m_20 = int(len(np.unique(M.ses[M.ses >= 20200101] // 100)))
        d_cont = _sim_nativo(M, ctx["c2_L"], ctx["c2_S"], ctx["valid"], open_hhmm=oh, close_hhmm=ch, hasta=ha, antes=35, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06, invertir=False)
        d_fade = _sim_nativo(M, ctx["c2_L"], ctx["c2_S"], ctx["valid"], open_hhmm=oh, close_hhmm=ch, hasta=ha, antes=35, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06, invertir=True)
        d_fresh = _sim_nativo(M, ctx["c2_L"], ctx["c2_S"], ctx["valid"], open_hhmm=oh, close_hhmm=ch, hasta=ha, antes=35, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06, solo_frescas=True)
        cross_res[sym] = {
            "open": oh, "close": ch, "rth_ctx": f"{rth_i}-{rth_f}", "k33": sym in ESTIMADOS,
            "cont_ALL": _resumen(d_cont[d_cont["fecha"] >= 20080101], m_all),
            "cont_2020": _resumen(d_cont[d_cont["fecha"] >= 20200101], m_20),
            "fade_ALL": _resumen(d_fade[d_fade["fecha"] >= 20080101], m_all),
            "fresh_ALL": _resumen(d_fresh[d_fresh["fecha"] >= 20080101], m_all),
        }
        print(f"  {sym:4s} cont_ALL: {cross_res[sym]['cont_ALL']['neto']:+.3f} (t_m={cross_res[sym]['cont_ALL']['t_mes']:+.2f}, r_m={cross_res[sym]['cont_ALL']['r_mes']:+.2f}) | fade_ALL: {cross_res[sym]['fade_ALL']['neto']:+.3f}", flush=True)

    # Parte 2: Lógica híbrida y derivada sobre índices (NQ, ES, YM, RTY)
    print("Parte 2: Lógica derivada e híbrida sobre índices...", flush=True)
    nq = mercados_eq["NQ"]
    m_all_nq = int(len(np.unique(nq.ses[nq.ses >= 20080101] // 100)))
    m_20_nq = int(len(np.unique(nq.ses[nq.ses >= 20200101] // 100)))
    cnq = _contexto_nativo(nq, Q.minuto("09:30"), Q.minuto("16:00"), noche_open_min=Q.minuto("09:30"))
    mult_L = np.where(cnq["c3_L"], 2.0, 1.0)
    mult_S = np.where(cnq["c3_S"], 2.0, 1.0)

    derivadas: dict[str, pd.DataFrame] = {}
    derivadas["H0_NQ_delay0935_s020"] = _sim_nativo(nq, cnq["c2_L"], cnq["c2_S"], cnq["valid"], open_hhmm="09:35", close_hhmm="15:55", antes=35, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06)
    derivadas["H1_NQ_delay0935_Conv2x"] = _sim_nativo(nq, cnq["c2_L"], cnq["c2_S"], cnq["valid"], open_hhmm="09:35", close_hhmm="15:55", antes=35, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06, size_mult_L=mult_L, size_mult_S=mult_S)
    derivadas["H1b_NQ_delay0935_esp1_Conv2x"] = _sim_nativo(nq, cnq["c2_L"], cnq["c2_S"], cnq["valid"], open_hhmm="09:35", close_hhmm="15:55", antes=35, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06, size_mult_L=mult_L, size_mult_S=mult_S, espera=1)
    derivadas["H2_NQ_solo_frescas_v2"] = _sim_nativo(nq, cnq["c2_L"], cnq["c2_S"], cnq["valid"], open_hhmm="09:35", close_hhmm="15:55", antes=35, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06, solo_frescas=True, veces=2, disparos=2)
    # Plateau check alrededor de 09:35 (mismo CONTEXTO_RUPTURA canónico 09:30-16:00)
    derivadas["H3a_NQ_delay0932_s020"] = _sim_nativo(nq, cnq["c2_L"], cnq["c2_S"], cnq["valid"], open_hhmm="09:32", close_hhmm="15:55", antes=30, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06)
    derivadas["H3b_NQ_delay0940_s020"] = _sim_nativo(nq, cnq["c2_L"], cnq["c2_S"], cnq["valid"], open_hhmm="09:40", close_hhmm="15:55", antes=40, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06)
    # H4: Ventana tardía (10:30-15:55) con rango 09:30-10:30 y mismo contexto canónico (descorrelacionada de apertura)
    derivadas["H4_NQ_midday_1030_s025"] = _sim_nativo(nq, cnq["c2_L"], cnq["c2_S"], cnq["valid"], open_hhmm="10:30", close_hhmm="15:55", antes=60, rangos=60, vela=15, hasta=240, stop_atr=0.25, stop_piso_fric_r=0.06)
    # H5: Canasta ortogonal (NQ Conv2x + ES macro 08:30-09:15 + RTY delay0935)
    es = mercados_eq["ES"]
    ces = _contexto_nativo(es, Q.minuto("09:30"), Q.minuto("16:00"), noche_open_min=Q.minuto("09:30"))
    d_es_mac = _sim_nativo(es, ces["c2_L"], ces["c2_S"], ces["valid"], open_hhmm="09:35", close_hhmm="15:55", antes=65, rangos=45, vela=5, stop_atr=0.25, stop_piso_fric_r=0.06)
    rty = mercados_eq["RTY"]
    crty = _contexto_nativo(rty, Q.minuto("09:30"), Q.minuto("16:00"), noche_open_min=Q.minuto("09:30"))
    d_rty = _sim_nativo(rty, crty["c2_L"], crty["c2_S"], crty["valid"], open_hhmm="09:35", close_hhmm="15:55", antes=35, rangos=15, vela=5, stop_atr=0.20, stop_piso_fric_r=0.06)
    derivadas["H5_CANASTA_NQ_ES_RTY"] = pd.concat([
        derivadas["H1_NQ_delay0935_Conv2x"], d_es_mac, d_rty,
    ], ignore_index=True)

    # Correlación vs H0 y ORB_NQ
    ficha_orb = dict(id="ORB_NQ", senal="CONTEXTO_RUPTURA", mercados=["NQ"], ventana=["09:30", "15:55"], unidad="sesion20", stop_atr=0.4, contrato="mini", entrada=dict(disparador="ruptura_rango", disparos=2))
    df_orb = FI.operar(nq, ficha_orb, detalle=True)
    df_orb = df_orb[(df_orb["clase"] == "EVENTO") & (df_orb["fecha"] >= 20080101)]
    orb_d = df_orb.groupby("fecha")["R"].sum()

    res_hyb = {}
    monthly_all = {}
    all_meses_nq = sorted(np.unique(nq.ses[nq.ses >= 20080101] // 100).astype(str))
    for k, df in derivadas.items():
        d_all = df[df["fecha"] >= 20080101].copy()
        d_20 = df[df["fecha"] >= 20200101].copy()
        st_all = _resumen(d_all, m_all_nq)
        st_20 = _resumen(d_20, m_20_nq)
        dd = d_all.groupby("fecha")["R"].sum()
        idx_u = dd.index.union(orb_d.index)
        corr_orb = float(dd.reindex(idx_u, fill_value=0.0).corr(orb_d.reindex(idx_u, fill_value=0.0)))
        d_all["mes"] = d_all["fecha"].astype(str).str[:6]
        monthly_all[k] = d_all.groupby("mes")["R"].sum().reindex(all_meses_nq, fill_value=0.0).to_numpy()
        ret2x = max(0.0, (st_all["neto"] - st_all["costo"]) / max(st_all["neto"], 1e-6)) if st_all["neto"] > 0 else 0.0
        v3 = V3.evaluar_candidata(t_is=st_all["t_mes"], retencion_2x=ret2x, pct_anios_pos=st_all["pct_mes_pos"], timeframe="H1", archetype="TREND_BO", fric_r=st_all["costo"], m_pruebas=len(cross_res) * 4 + len(derivadas), n_eff_actual=2.0)
        res_hyb[k] = dict(ALL=st_all, y2020=st_20, corr_orb_nq=round(corr_orb, 3), v3=v3, frecuencia=DG.frecuencia(d_all, m_all_nq)["linea"], episodios=DG.episodios(d_all)["linea"])

    l2p_h = L2P.leer_familia(monthly_all, no_usados_para_elegir=False, q=0.10)
    for k in res_hyb:
        res_hyb[k]["lectura_a1"] = l2p_h[k]

    payload = dict(familia="EXPLORACION_DERIVADA_20261225", cross_asset=cross_res, hibridas=res_hyb)
    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# Segunda Exploración Derivada — Multiactivo (`14` Futuros) y Lógica Híbrida",
        "",
        "Estado: EXPLORACION — strictly `DESC` (`< 2026-10-01`). `REP` y `HOLDOUT` sellados. Derivada directamente de los hallazgos de `docs/research/ruptura_previa_mejora_20261225/EXPLORACION.md`: (1) `delay +5m` con `vela=5` y `VWAP RTH` elimina el whip de `09:31` y reduce la caída por latencia; (2) el piso de fricción `<= 0,06 R` rescata `2011–2019`; (3) el consenso `3/3` de contextos casi duplica la ganancia sin decaer `+1m`.",
        "",
        "## 1. Transferencia multiactivo (`14` futuros reales, `DESC`, `K33` declarado en `CL, NG, SI, HG, ZB, ZN, EMD`)",
        "| Mercado | Apertura / Cierre NY | `K33` | `Cont ALL` Neto (`t_m`) | `Cont ALL` R/mes | `Cont 2020+` Neto (`t_m`) | `Fade ALL` Neto (`t_m`) | `Solo Frescas` Neto (`t_m`) |",
        "| :--- | :---: | :---: | :---: | ---: | :---: | :---: | :---: |",
    ]
    for sym, d in cross_res.items():
        ca, c20, fa, fr = d["cont_ALL"], d["cont_2020"], d["fade_ALL"], d["fresh_ALL"]
        md.append(
            f"| `{sym}` | {d['open']}–{d['close']} | {'est.' if d['k33'] else 'med.'} | "
            f"{ca['neto']:+.3f} ({ca['t_mes']:+.2f}) | {ca['r_mes']:+.2f} | "
            f"{c20['neto']:+.3f} ({c20['t_mes']:+.2f}) | "
            f"{fa['neto']:+.3f} ({fa['t_mes']:+.2f}) | {fr['neto']:+.3f} ({fr['t_mes']:+.2f}) |"
        )

    md += [
        "",
        "## 2. Lógica derivada e híbrida (`NQ, ES, RTY`, `DESC`, `ALL 2008–2026`)",
        "| Variante | `ALL` ops/mes | `ALL` Neto R | `ALL` R/mes (`t_m`) | `Sh` | `MaxDD` | `2020+` R/mes (`t_m`) | Corr `ORB_NQ` | Banda V3 (`peso`) | `LECTURA-A1` |",
        "| :--- | ---: | ---: | :---: | ---: | ---: | :---: | ---: | :---: | :---: |",
    ]
    for k, d in res_hyb.items():
        sa, s20, v3, l1 = d["ALL"], d["y2020"], d["v3"], d["lectura_a1"]
        md.append(
            f"| `{k}` | {sa['ops_mes']:.1f} | {sa['neto']:+.3f} | **{sa['r_mes']:+.2f} ({sa['t_mes']:+.2f})** | {sa['sh']:+.2f} | "
            f"{sa['dd']:.1f} | {s20['r_mes']:+.2f} ({s20['t_mes']:+.2f}) | {d['corr_orb_nq']:+.2f} | `{v3['banda']}` ({v3['peso_sugerido']:.2f}) | `{l1['estado']}` |"
        )

    md += [
        "",
        "## 3. Gobernanza (K55/K56, v7, LECTURA-A1)",
        "- Diagnóstico de grilla: no aplica — exploración dirigida derivada sobre 14 mercados nativos y 8 variantes híbridas pre-definidas desde Phase 3.",
        f"- **`H1_NQ_delay0935_Conv2x`:** {res_hyb['H1_NQ_delay0935_Conv2x']['frecuencia']}",
        f"- **`H1_NQ_delay0935_Conv2x`:** {res_hyb['H1_NQ_delay0935_Conv2x']['episodios']}",
        f"- **`H5_CANASTA_NQ_ES_RTY`:** {res_hyb['H5_CANASTA_NQ_ES_RTY']['frecuencia']}",
        f"- **`H5_CANASTA_NQ_ES_RTY`:** {res_hyb['H5_CANASTA_NQ_ES_RTY']['episodios']}",
        "- Lectura en dos preguntas: Pregunta 1 = `TRIAJE` (`DESC` exploratorio; no gasta `REP` ni `HOLDOUT`). Pregunta 2 = contraste contra `ORB_NQ` y dirección `Cont` vs `Fade` por clase.",
    ]
    (OUT_DIR / "EXPLORACION.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Listo:", (OUT_DIR / "EXPLORACION.md").relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
